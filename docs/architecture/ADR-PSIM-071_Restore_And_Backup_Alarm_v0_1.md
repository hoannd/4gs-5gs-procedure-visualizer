# ADR-PSIM-071 Phục hồi từ bản sao lưu và cảnh báo sau 26 giờ

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-071 |
| Version | 0.1 |
| Status | Proposed |
| Date | 2026-12-31 |
| Work package | R1-04b (`PSIM-92`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), chưa duyệt |
| Bản vá của SAD | Chưa làm; văn bản ở Mục 6 |
| Nguồn | SAD-PSIM-001 bản 1.23, mục G.1.4, G.2.4 và G.2.6; ADR-PSIM-026, 054, 059, 068 |

## 1. Bối cảnh

ADR-PSIM-068 làm bản sao lưu hằng ngày. Bản sao lưu đó chưa được chứng minh là dùng được, vì chưa có lệnh phục hồi. SAD mục G.2.4 đòi thêm ba thứ ở R1: lệnh `psim restore`, một lần phục hồi thử trên máy trống, và một cảnh báo khi 26 giờ trôi qua mà không có bản sao lưu mới. SAD cho thứ tự các bước ở Hình G2-2, nhưng để ngỏ tám điểm về cách làm. Tài liệu này nêu cách mã đang làm ở tám điểm đó, để Owner duyệt hoặc sửa.

Hình 1 vẽ một lần phục hồi. Cách đọc: đi từ trên xuống; trước hộp "Nạp cơ sở dữ liệu psim", mọi bước đều chạy lại được.

**Hình 1 - Thứ tự của một lần phục hồi**

```mermaid
flowchart TD
    START["restore.sh trên máy mới"] --> EMPTY{"Cơ sở dữ liệu psim còn trống?"}
    EMPTY -->|"Không"| REFUSE["Dừng, không đổi gì"]
    EMPTY -->|"Có"| DUMP{"Bản xuất đúng mã băm?"}
    DUMP -->|"Không"| OLDER["Dừng, chọn bản sao lưu khác"]
    DUMP -->|"Có"| COPY["Chép vault và packs, tính mã băm từng file"]
    COPY --> KEYCLOAK["Nạp cơ sở dữ liệu keycloak"]
    KEYCLOAK --> PSIM["Nạp cơ sở dữ liệu psim"]
    PSIM --> MIGRATE["Chạy migration"]
    MIGRATE --> CHECK["So file, catalog và audit log với biên bản"]
    CHECK --> PUBLISH["Dựng lại danh sách pack cho người xem"]
    PUBLISH --> FAULT{"Có điểm lạ?"}
    FAULT -->|"Có"| STAY["Nêu từng điểm, chưa mở PSIM"]
    FAULT -->|"Không"| OPEN["Khởi động và chạy smoke.sh"]
```

Theo Hình 1, cơ sở dữ liệu `psim` được nạp sau cùng, trong một giao dịch. Nếu máy tắt giữa chừng, cơ sở dữ liệu đó vẫn trống, và người vận hành chạy lại đúng lệnh cũ.

## 2. Quyết định đề xuất

Bảng 1 nêu tám điểm. Cách đọc: cột "SAD nói" là điều có ở SAD 1.23; cột "Mã đang làm" là điều chờ Owner duyệt.

**Bảng 1 - Tám điểm chờ duyệt**

| Mã | SAD nói | Mã đang làm |
|---|---|---|
| P-1 | Một lệnh `psim restore` | Người vận hành gõ một lệnh, `scripts/restore.sh` của gói phát hành. Script gọi `psim restore files`, nạp hai cơ sở dữ liệu, rồi gọi `psim restore check` |
| P-2 | Không nêu | Lệnh không bao giờ ghi đè một cơ sở dữ liệu PSIM đã có dữ liệu. Người dùng của Keycloak trên máy mới thì bị thay bằng người dùng trong bản sao lưu |
| P-3 | File thiếu hoặc audit log lệch thì dừng | Lệnh chạy hết các phép kiểm, nêu mọi điểm lạ một lần, và không mở PSIM. Người vận hành sửa rồi kiểm lại, hoặc tự mở |
| P-4 | Điểm neo cuối | So với điểm neo trong biên bản, và với điểm neo của nơi ngoài máy chủ khi có `--anchor` |
| P-5 | `/data/publish` không bắt buộc sao lưu | Biên bản sao lưu giữ thêm hai file nhỏ: danh sách pack và nội dung đang dùng |
| P-6 | Không nêu | Hai audit event mới: `restore_data`, chỉ vai Admin, và `close_backup`, ghi khi một bản sao lưu đã xong |
| P-7 | 26 giờ ở mục G.2.4, 36 giờ ở Bảng G2-7 | 26 giờ |
| P-8 | Không nêu cảnh báo đi đâu | Worker kiểm mỗi giờ và ghi một dòng lỗi vào log. Lệnh `psim backup-age` trả mã 1, để hệ thống giám sát hỏi. PSIM không tự gửi mail |

Theo Bảng 1, P-5 sửa một chỗ thiếu của ADR-PSIM-068, và P-7 chọn một trong hai số mà SAD đang ghi. Các điểm còn lại thêm chi tiết.

Lý do của các điểm khó thấy:

- **P-1.** Công cụ nạp phải khớp phiên bản với máy chủ PostgreSQL, nên nó chạy trong container của PostgreSQL. Đó là cùng lý do với điểm B-1 của ADR-PSIM-068.
- **P-2.** Gõ nhầm lệnh này trên máy đang chạy là lỗi đắt nhất. Lệnh nhận ra dữ liệu bằng một audit event hoặc một trace bất kỳ.
- **P-3.** Dừng ở file thiếu đầu tiên thì người vận hành phải chạy nhiều lần mới biết hết. Có hai ngoại lệ làm lệnh dừng ngay, trước khi đổi gì: bản xuất cơ sở dữ liệu bị hỏng, và biên bản mới nhất không đọc được.
- **P-4.** Ai sửa được bản sao lưu cũng sửa được điểm neo nằm trong đó. Chỉ điểm neo ở nơi khác mới lộ ra việc này.
- **P-5.** Nhãn của pack, pack mặc định và bản nội dung đang dùng chỉ nằm ở `data/publish/`. Cơ sở dữ liệu không có chúng. Thiếu chúng thì người xem thấy một danh sách khác, và không ai biết vì sao.
- **P-8.** Tuổi được tính từ `close_backup` cuối cùng. Khi chưa có lần nào, nó được tính từ sự kiện đầu tiên của audit log, nên một máy mới cũng bị nhắc sau 26 giờ.

## 3. Phép thử

Phép thử của work package có hai phần. Bảng 2 nêu phép thử cho từng phần. Cách đọc: cột "Chứng minh" là điều đúng khi lệnh đạt.

**Bảng 2 - Phép thử**

| Lệnh | Chứng minh |
|---|---|
| `make test-restore` | Một máy giả lập có trace và một pack đã xuất bản kèm nhãn thì bị xoá. Máy thứ hai chỉ có gói phát hành và đĩa sao lưu. Sau `restore.sh`, mọi file và năm bảng chính giống máy cũ, rồi phép thử khói và phép thử bằng trình duyệt đạt |
| `test_backup_alarm.py` | Đồng hồ giả ở giờ 25 không báo; ở giờ 27 có một dòng lỗi |
| `test_restore.py`, `it_backup_command.py` | File hỏng, file thiếu, audit log bị cắt, và dữ liệu của máy khác đều bị nêu ra |

Theo Bảng 2, phần phục hồi được thử trên gói phát hành thật, không có Internet. Nó chưa được thử trên một máy chủ vật lý; việc đó thuộc lần diễn tập trên staging.

## 4. Các phương án khác

Bảng 3 nêu các phương án không chọn. Cách đọc: mỗi dòng là một phương án cho một điểm của Bảng 1.

**Bảng 3 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| P-1 | Chỉ viết các bước vào runbook | Người vận hành làm việc này rất hiếm, vào lúc gấp. Nhiều bước tay thì dễ sai |
| P-2 | Có tuỳ chọn ghi đè | Một tuỳ chọn như vậy sẽ được chép vào ghi chú, rồi chạy nhầm máy |
| P-3 | Mở PSIM và chỉ cảnh báo | Người dùng làm việc trên dữ liệu thiếu, và lần phục hồi sau sẽ mất việc của họ |
| P-5 | Sao lưu cả `data/publish/` | Phần lớn là bản sao của pack và của gói nội dung |
| P-8 | PSIM gửi mail | Cần máy chủ mail và một mật khẩu nữa. Tổ chức thường đã có hệ thống giám sát |

Theo Bảng 3, các phương án khác hoặc thêm việc tay lúc gấp, hoặc thêm thứ phải bảo trì.

## 5. Hệ quả và giới hạn

Phần này nêu điều người vận hành cần biết. GUIDE-PSIM-002 biến chúng thành các bước.

- **Cùng tên máy.** Keycloak giữ địa chỉ của máy cũ trong dữ liệu của nó. Máy mới phải dùng cùng tên.
- **Mật khẩu quản trị Keycloak là mật khẩu cũ.** Mật khẩu mới do `install.sh` tạo không có tác dụng sau khi phục hồi.
- **Trace đã xoá có thể trở lại.** Trace bị xoá sau lần sao lưu đó sẽ có lại trên máy mới. Phải xoá nó một lần nữa.
- **Không có trong bản sao lưu.** Key log TLS, bí mật của giá trị giả, kết quả của pipeline, bản build nội dung, `psim.env` và `secrets/`. Mục 3 của ADR-PSIM-068 nêu lý do.
- **Bản nội dung cũ.** Pack làm từ một bản nội dung cũ chỉ hiện lại khi người vận hành chép bản build đó từ gói phát hành của nó.
- **Phiên bản.** Bản sao lưu của một phiên bản mới không nạp được vào phiên bản cũ hơn. Chiều ngược lại thì được, nhờ migration.
- **Cảnh báo cần người đọc.** Dòng lỗi trong log không tới ai nếu không có hệ thống nào đọc log. Worker dừng thì cũng không có dòng đó, nên hệ thống giám sát nên gọi `psim backup-age`.

Giới hạn quan trọng nhất là dòng cuối: một cảnh báo không ai đọc thì không bảo vệ gì.

## 6. Văn bản cần đổi trong SAD

Bảng 4 nêu các câu cần đổi, để người viết bản vá SAD chép vào sau khi tài liệu này được duyệt. Cách đọc: "Thêm" nghĩa là giữ câu cũ và viết câu mới ngay sau nó.

**Bảng 4 - Câu cần đổi trong SAD**

| Điểm | Vị trí | Đổi thành |
|---|---|---|
| P-1 | Bảng G2-2 | Thêm một dòng: `restore`, image `psim-worker`, đọc bản sao lưu và ghi `/data`; chỉ chạy khi được gọi |
| P-1, P-2 | Mục G.2.4, sau Hình G2-2 | Thêm: "Script `restore.sh` làm các bước này. Nó chỉ nạp vào một cơ sở dữ liệu trống." |
| P-3 | Hình G2-2 | Hộp X và Y: "Nêu mọi điểm lạ, chưa mở lại"; thêm đường từ hai hộp đó về hộp F với nhãn "Sau khi sửa" |
| P-4 | Mục G.2.4, đoạn "Biên bản sao lưu và điểm neo audit" | Thêm: "Khi phục hồi, chuỗi được so với cả điểm neo giữ ở ngoài máy chủ." |
| P-5 | Bảng G2-6, dòng `/data/publish` | Cột "Sao lưu": "Chỉ `index.json` và `current.json`, nằm trong biên bản" |
| P-6 | Bảng E5-6 và Bảng G1-4 | Nhóm "Vận hành": thêm `close_backup` và `restore_data`; thêm dòng "Phục hồi dữ liệu": Admin "Có", bốn vai kia "Không" |
| P-7 | Bảng G2-7, dòng "Tuổi của bản sao lưu cuối" | "Trên 26 giờ" |
| P-8 | Mục G.2.4, dòng về cảnh báo | Thêm: "Worker ghi cảnh báo vào log mỗi giờ; `psim backup-age` trả mã 1 cho hệ thống giám sát." |

Theo Bảng 4, P-3, P-5 và P-7 đổi điều SAD đang nói. Các dòng còn lại thêm chi tiết.
