# ADR-PSIM-068 Sao lưu hằng ngày

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-068 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-31 |
| Work package | R1-04a (`PSIM-91`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả tám điểm ngày 2026-12-31 |
| Bản vá của SAD | Chưa làm; văn bản ở Mục 6 |
| Nguồn | SAD-PSIM-001 bản 1.23, mục G.1.4, G.2.2 và G.2.4; ADR-PSIM-016, 026, 054, 064 |

## 1. Bối cảnh

PSIM chạy trên một máy chủ. Khi máy đó hỏng, mọi trace, pack và quyết định duyệt mất theo. SAD mục G.2.4 đòi một lệnh chạy hằng ngày chép bốn loại dữ liệu: PostgreSQL, pack, trace, và cấu hình của Keycloak. Mục tiêu đã chốt ở cổng G0 (PD-12): mất tối đa một ngày dữ liệu. SAD để ngỏ tám điểm về cách làm. Tài liệu này nêu cách mã đang làm ở tám điểm đó.

Hình 1 vẽ một lần sao lưu. Cách đọc: đi từ trên xuống; hai hộp đầu chạy trong một container có công cụ của PostgreSQL, và phần còn lại là lệnh `psim backup`.

**Hình 1 - Thứ tự của một lần sao lưu**

```mermaid
flowchart TD
    START["docker compose run --rm backup"] --> ANCHOR["Đọc điểm neo của audit log"]
    ANCHOR --> DUMP["Xuất cơ sở dữ liệu psim và keycloak"]
    DUMP --> READY{"Bản xuất đủ?"}
    READY -->|"Không"| STOP["Dừng, không có bản sao lưu mới"]
    READY -->|"Có"| CHECK["Kiểm audit log bằng điểm neo của lần trước"]
    CHECK --> EVENT["Ghi audit event"]
    EVENT --> COPY["Chép file mới của vault và packs"]
    COPY --> RECORD["Ghi biên bản"]
    RECORD --> ROTATE["Xoá bản đã hết hạn"]
```

Theo Hình 1, cơ sở dữ liệu được xuất trước, rồi mới chép file. Vì vậy bản xuất chỉ trỏ tới file đã có trong bản sao lưu. Ngoại lệ duy nhất là trace bị xoá đúng lúc đó.

## 2. Quyết định

Bảng 1 nêu tám điểm. Cách đọc: cột "SAD nói" là điều có ở SAD 1.23; cột "Mã đang làm" là quyết định mà Owner đã duyệt ngày 2026-12-31.

**Bảng 1 - Tám quyết định**

| Mã | SAD nói | Mã đang làm |
|---|---|---|
| B-1 | Một lệnh `psim backup` | Người vận hành gõ một lệnh Compose. Lệnh đó chạy hai container: một container dùng image của PostgreSQL để xuất dữ liệu, rồi một container chạy `psim backup` |
| B-2 | Biên bản có điểm neo | Điểm neo được đọc ngay trước khi xuất. Mỗi lần chạy còn so audit log với điểm neo của lần trước |
| B-3 | Chỉ chép file mới | Mọi bản sao lưu dùng chung một bản chép của mỗi file. Biên bản liệt kê mọi file, và đánh dấu file mới |
| B-4 | Giữ 30 bản ngày và 12 bản tháng | Lệnh tự xoá bản cũ, sau khi bản mới đã xong. Chỉ đếm những ngày và tháng có bản sao lưu |
| B-5 | Cấu hình Keycloak: xuất khi có thay đổi | Xuất cả cơ sở dữ liệu của Keycloak mỗi ngày, cùng lúc với cơ sở dữ liệu chính |
| B-6 | Không nêu | Khi thấy điều lạ, ví dụ audit log bị sửa, lệnh vẫn làm xong bản sao lưu, ghi điều đó vào biên bản, và trả mã lỗi 1 |
| B-7 | Không nêu ai chạy và có ghi audit không | Vai Admin. Mỗi lần chạy ghi một audit event `back_up_data` |
| B-8 | Không nêu nơi đặt | `PSIM_BACKUP_DIR` chỉ nơi đặt. Mặc định là `daily-backup/` trong thư mục cài đặt, và lệnh cảnh báo khi nơi đó cùng đĩa với dữ liệu |

Theo Bảng 1, B-4 là điểm duy nhất xoá dữ liệu. B-8 cần một việc của người vận hành: gắn một đĩa khác.

Lý do của các điểm khó thấy:

- **B-1.** Công cụ xuất phải có phiên bản không thấp hơn máy chủ PostgreSQL. Image của PostgreSQL luôn có đúng phiên bản đó. Đưa công cụ này vào image của worker thì mỗi lần nâng cấp phải giữ hai phiên bản khớp nhau.
- **B-2.** Nếu đọc điểm neo sau khi xuất, nó có thể trỏ tới một sự kiện mà bản xuất không có. Khi đó, phép kiểm sau phục hồi sẽ báo sai. Điểm neo của hôm nay cũng không nói được gì về hôm nay, vì nó đến từ chính log đó. Chỉ điểm neo cũ mới lộ ra việc cắt đuôi log hoặc viết lại log.
- **B-4.** Nếu lệnh không xoá bản cũ, một trace đã xoá bằng `psim trace purge` sẽ nằm mãi trong bản sao lưu. Đếm theo ngày có bản sao lưu thì một thời gian dài không chạy không làm mất bản nào. Nếu có một biên bản không đọc được, lệnh không xoá gì.
- **B-6.** Một audit log bị sửa là lúc cần bản sao lưu nhất. Dừng ở đó sẽ làm mất luôn bản sao của ngày hôm đó.

## 3. Những gì không được sao lưu

Mục này nêu các phần bị bỏ, vì người phục hồi cần biết trước. Bảng 2 liệt kê chúng. Cách đọc: cột "Sau khi phục hồi" là việc phải làm.

**Bảng 2 - Dữ liệu không có trong bản sao lưu**

| Dữ liệu | Lý do | Sau khi phục hồi |
|---|---|---|
| `data/keys/` | SAD để sao lưu Key Store cho R2 | Nhập lại key log TLS của trace lab |
| `data/keys/pseudonyms/` | ADR-PSIM-054 cấm: ai có bí mật thì tìm lại được IMSI thật | Pack mới của trace cũ có giá trị giả khác pack cũ |
| `data/evidence/`, `data/publish/` | Tính lại được | Chạy lại pipeline, và dựng lại từ pack và gói nội dung |
| `psim.env`, `secrets/` | Cấu hình ở Git của tổ chức; mật khẩu không được nằm cùng dữ liệu | Lấy `psim.env` từ Git, và tạo mật khẩu mới |
| File đang tải lên | Chưa thành trace | Tải lên lại |

Theo Bảng 2, không dòng nào làm mất bằng chứng gốc hay quyết định duyệt. Container `backup` chỉ thấy `vault` và `packs`, và chỉ đọc. Vì vậy nó không thể chép key do nhầm.

## 4. Các phương án khác

Bảng 3 nêu các phương án không chọn. Cách đọc: mỗi dòng là một phương án cho một điểm của Bảng 1.

**Bảng 3 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| B-1 | Đưa `pg_dump` vào image của worker | Thêm một thành phần bên thứ ba, và hai phiên bản phải khớp nhau |
| B-1 | Một script trên máy chủ, như `upgrade.sh` | Logic của biên bản và của việc xoá nằm trong script, khó kiểm hơn |
| B-3 | Mỗi bản sao lưu là một thư mục đủ mọi file | Đĩa đầy gấp nhiều lần, vì trace lớn và không bao giờ đổi |
| B-4 | Không tự xoá, để người vận hành xoá | Trace đã xoá không bao giờ thật sự mất |
| B-5 | Dùng lệnh xuất của Keycloak | Phải nhớ chạy sau mỗi thay đổi, và cần thêm một tiến trình Keycloak |
| B-8 | Bắt buộc đặt `PSIM_BACKUP_DIR` | Compose sẽ từ chối mọi lệnh khác cho tới khi có giá trị này |

Theo Bảng 3, các phương án khác hoặc thêm thứ phải bảo trì, hoặc để lại dữ liệu quá lâu.

## 5. Hệ quả và giới hạn

Phần này nêu điều người vận hành và R1-04b cần biết.

- **Chưa phục hồi được bằng một lệnh.** `psim restore` và cảnh báo sau 26 giờ thuộc R1-04b. Trước đó, bản sao lưu chưa được chứng minh là dùng được.
- **Không mã hoá.** Bản sao lưu có trace thật và pack `raw`. SAD đòi mã hoá ở đích, nên đĩa của bản sao lưu phải được mã hoá.
- **Biên bản phải ra khỏi máy.** Lệnh in tên bản sao lưu và điểm neo ra một dòng. PSIM không tự gửi dòng đó đi. Nếu nó chỉ nằm trên cùng máy chủ, người quản trị vẫn sửa được cả hai.
- **File hỏng mà cỡ không đổi.** Lệnh so cỡ của file cũ, và không tính lại mã băm mỗi ngày. `psim restore` sẽ kiểm mã băm.
- **Trace đã xoá.** Nó còn trong bản sao lưu cho tới khi bản cuối có nó hết hạn, tối đa khoảng 12 tháng với giá trị mặc định.
- **Lịch chạy.** PSIM không có bộ hẹn giờ. `deploy/README.md` có mẫu cho cron.

Giới hạn quan trọng nhất là dòng đầu: bản cài đặt chưa được nhận trace thật cho tới khi một lần phục hồi thử đạt.

## 6. Văn bản cần đổi trong SAD

Bảng 4 nêu các câu cần đổi, để người viết bản vá SAD chép vào. Cách đọc: "Thêm" nghĩa là giữ câu cũ và viết câu mới ngay sau nó.

**Bảng 4 - Câu cần đổi trong SAD**

| Điểm | Vị trí | Đổi thành |
|---|---|---|
| B-1 | Bảng G2-2 | Thêm hai dòng: `backup-database`, image PostgreSQL, và `backup`, image `psim-worker`, chỉ đọc `vault` và `packs`; cả hai chỉ chạy khi được gọi |
| B-2 | Mục G.2.4, đoạn "Biên bản sao lưu và điểm neo audit" | Thêm: "Điểm neo được đọc trước khi xuất cơ sở dữ liệu. Mỗi lần chạy so audit log với điểm neo của lần trước." |
| B-3 | Cùng đoạn | Đổi "danh sách file mới" thành "danh sách mọi file, có đánh dấu file mới" |
| B-4, B-8 | Bảng G2-3 | Thêm `PSIM_BACKUP_DIR`, `PSIM_RETENTION_BACKUP_DAYS` (30) và `PSIM_RETENTION_BACKUP_MONTHS` (12) |
| B-4 | Bảng G2-4, dòng "Bản sao lưu" | Cột "Sau đó": "Lệnh sao lưu tự xoá; chỉ đếm ngày và tháng có bản sao lưu" |
| B-5 | Bảng G2-6, dòng "Cấu hình của Keycloak" | Cột "Sao lưu": "Hằng ngày, bản xuất đầy đủ của cơ sở dữ liệu `keycloak`" |
| B-6 | Mục G.2.4, cùng đoạn với B-2 | Thêm: "Lỗi của audit log không chặn bản sao lưu; lệnh trả mã 1 và biên bản nêu lỗi." |
| B-7 | Bảng E5-6 và Bảng G1-4 | Thêm nhóm "Vận hành" với `back_up_data`; thêm dòng "Sao lưu dữ liệu": Admin "Có", bốn vai kia "Không" |

Theo Bảng 4, chỉ B-3 và B-5 đổi điều SAD đang nói. Các dòng còn lại thêm chi tiết.
