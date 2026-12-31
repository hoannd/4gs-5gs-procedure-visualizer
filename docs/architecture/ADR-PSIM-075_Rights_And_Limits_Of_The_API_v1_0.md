# ADR-PSIM-075 Quyền và giới hạn của API

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-075 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-31 |
| Work package | R1-03e (`PSIM-90`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả tám điểm ngày 2026-12-31 |
| Bản vá của SAD | Chưa làm; văn bản ở Mục 6 |
| Nguồn | SAD-PSIM-001 bản 1.24, mục B.7.1, B.7.6, G.1.2, G.1.5 và G.2.5; ADR-PSIM-009, 026, 068, 071 |

## 1. Bối cảnh

ADR-PSIM-009 dựng khung của API và để lại năm việc cho R1: tài khoản cơ sở dữ liệu riêng, `Idempotency-Key`, xoá upload bỏ dở, giới hạn tần suất, và kiểm đĩa. SAD đã đòi cả năm việc, nhưng để ngỏ cách làm. Tài liệu này nêu cách mã đang làm.

Hình 1 vẽ đường đi của một yêu cầu tạo job. Cách đọc: đi từ trên xuống; mỗi hình thoi là một phép kiểm, và nhánh sang phải là câu trả lời khi phép kiểm không đạt.

**Hình 1 - Các phép kiểm của một yêu cầu tạo job**

```mermaid
flowchart TD
    REQ["Yêu cầu POST có token"] --> RATE{"Người này còn lượt gọi?"}
    RATE -->|"Không"| E429["429, kèm số giây phải chờ"]
    RATE -->|"Có"| KEY{"Khoá này đã có job?"}
    KEY -->|"Có, cùng nội dung"| OLD["202, trả lại job cũ"]
    KEY -->|"Có, khác nội dung"| E422["422, đòi khoá mới"]
    KEY -->|"Chưa, hoặc không có khoá"| JOBS{"Còn lượt tạo job?"}
    JOBS -->|"Không"| E429B["429, kèm số giây phải chờ"]
    JOBS -->|"Có"| ROLE{"Vai và dữ liệu hợp lệ?"}
    ROLE -->|"Không"| E4XX["403, 404, 409 hoặc 422"]
    ROLE -->|"Có"| DISK{"Đĩa còn từ 10 phần trăm?"}
    DISK -->|"Không, chỉ hỏi với trace mới"| E507["507, báo người quản trị"]
    DISK -->|"Có"| NEW["202, tạo job và ghi khoá vào job"]
```

Theo Hình 1, khoá được hỏi trước các phép kiểm còn lại. Vì vậy một yêu cầu gửi lại vẫn nhận được job cũ, kể cả khi S1 đã đọc xong và xoá upload của nó.

## 2. Quyết định

Bảng 1 nêu tám điểm. Cách đọc: cột "SAD nói" là điều có ở SAD 1.24; cột "Mã đang làm" là quyết định mà Owner đã duyệt ngày 2026-12-31.

**Bảng 1 - Tám quyết định**

| Mã | SAD nói | Mã đang làm |
|---|---|---|
| Q-1 | Mỗi container một tài khoản, quyền tối thiểu | Ba tài khoản. `psim` là chủ sở hữu, chỉ dùng cho migration, xuất dữ liệu và phục hồi. `psim_api` cho API. `psim_worker` cho worker, lệnh `psim` và lệnh sao lưu |
| Q-2 | Không nêu | `psim database migrate` tạo tài khoản, đặt mật khẩu và cấp quyền ở mỗi lần khởi động |
| Q-3 | Lệnh tạo nhận header `Idempotency-Key` | Header không bắt buộc, có ở mọi endpoint tạo job. Khoá nằm trong chính job. Cùng khoá mà khác nội dung thì trả 422 |
| Q-4 | Không nêu | Worker xoá mỗi giờ các upload không có dữ liệu mới trong 24 giờ, trừ upload của job S1 đang chờ hoặc đang chạy |
| Q-5 | `proxy` giới hạn tần suất | `api` giới hạn, theo từng người. Proxy không làm việc này |
| Q-6 | Không nêu con số | 200 yêu cầu liền nhau, rồi 20 mỗi giây. Với job mới: 30 job liền nhau, rồi 1 job mỗi 2 giây |
| Q-7 | Đĩa còn dưới 10 phần trăm thì từ chối trace mới | Kiểm ở `POST /uploads`, có tính cỡ của file, và ở `POST /traces` |
| Q-8 | Không có mã lỗi cho đĩa đầy | Trả 507 với `code` là `storage.full` |

Theo Bảng 1, chỉ Q-5 làm khác điều SAD đang ghi. Bảy điểm còn lại thêm chi tiết.

Lý do của các điểm khó thấy:

- **Q-1.** Trước đây mọi container dùng chủ sở hữu của cơ sở dữ liệu. Chủ sở hữu tắt được trigger bảo vệ audit log, nên một lỗi ở API có thể sửa được audit log. Nay cả API lẫn worker chỉ đọc và thêm được sự kiện.
- **Q-2.** Quyền không nằm trong bản sao lưu. Đặt nó ở bước `migrate` thì một máy vừa phục hồi và một bảng mới đều có đúng quyền, không cần ai nhớ.
- **Q-3.** Khoá và job được ghi trong một lần. Máy dừng giữa chừng không để lại khoá không có job, hoặc job không có khoá. Studio tự gửi khoá và gửi lại tối đa ba lần khi mất mạng.
- **Q-5.** Bản Caddy chuẩn không có phần giới hạn tần suất. Muốn có thì phải tự build Caddy với một module ngoài. Ngoài ra, proxy chỉ thấy địa chỉ IP, còn API biết người gọi là ai.
- **Q-8.** Mã 503 nói rằng chờ một lúc thì được. Đĩa đầy thì chờ không giúp gì, nên client không được tự gửi lại.

Bảng 2 nêu quyền của hai tài khoản mới. Cách đọc: mỗi dòng là một nhóm bảng; ô "Đọc" nghĩa là không ghi được gì.

**Bảng 2 - Quyền trong cơ sở dữ liệu**

| Nhóm bảng | `psim_api` | `psim_worker` |
|---|---|---|
| Audit log | Đọc, thêm | Đọc, thêm |
| Tài khoản Reviewer | Đọc, thêm | Đọc, thêm, sửa, xoá |
| Topology Map đã lưu, trạng thái duyệt | Đọc, thêm, sửa | Đọc, thêm, sửa, xoá |
| Procedure Instance | Đọc, thêm | Đọc, thêm, sửa, xoá |
| Hàng đợi job | Đọc, thêm, huỷ | Đọc, thêm, sửa, xoá |
| Trace, manifest, pack và các bảng kết quả khác | Đọc | Đọc, thêm, sửa, xoá |
| Phiên bản của migration | Đọc | Đọc |

Theo Bảng 2, không tài khoản nào sửa hoặc xoá được audit log. API cũng không đổi được trạng thái của một pack: việc đó luôn đi qua một job. Có hai quyền phụ mà bảng không ghi: PostgreSQL chỉ cho khoá một dòng khi tài khoản được sửa ít nhất một cột, nên API có quyền sửa cột mã của Procedure Instance và của lần phát hiện. Mã nguồn không sửa hai cột này.

## 3. Phép thử

Work package có hai phép kiểm. Bảng 3 nêu chúng cùng các phép thử thêm. Cách đọc: cột "Chứng minh" là điều đúng khi lệnh đạt.

**Bảng 3 - Phép thử**

| Lệnh | Chứng minh |
|---|---|
| `make test-database`, file `it_accounts.py` | Hai tài khoản không sửa, xoá, làm rỗng audit log, và không tắt được trigger. API làm được mọi việc của nó và không làm được việc khác |
| `make check`, file `test_api.py` | Gửi lại `POST /traces` với cùng khoá chỉ có một job, kể cả khi upload đã mất. Có cả 422, 429 và 507 |
| `make e2e` | Studio và API chạy trọn luồng với tài khoản mới, trên bản đang chạy; gửi lại cùng khoá nhận đúng job cũ |
| `make test-staging` | Nâng cấp và lùi phiên bản vẫn đạt |
| `make test-restore` | Máy phục hồi có đủ hai tài khoản với mật khẩu mới, rồi chạy trọn luồng |

Theo Bảng 3, quyền được thử ở ba nơi: trên cơ sở dữ liệu trống, trên bản nâng cấp và trên máy vừa phục hồi.

## 4. Các phương án khác

Bảng 4 nêu các phương án không chọn. Cách đọc: mỗi dòng là một phương án cho một điểm của Bảng 1.

**Bảng 4 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| Q-2 | Cấp quyền trong một migration | Migration chỉ chạy một lần. Máy phục hồi có bảng rồi, nên sẽ không có quyền |
| Q-3 | Một bảng riêng cho khoá | Phải xoá khoá cũ, và phải ghi hai nơi trong một giao dịch |
| Q-3 | Bắt buộc có khoá | Làm gãy các client đang có; B.7.1 chỉ cho thêm trong `v1` |
| Q-5 | Build Caddy với module giới hạn tần suất | Thêm một phần mềm phải theo dõi, và chỉ đếm theo địa chỉ IP |
| Q-6 | Để người vận hành đặt con số | Thêm bốn tham số mà chưa ai cần. Thêm sau thì không gãy gì |
| Q-8 | Dùng 503 | Client sẽ gửi lại mãi |

Theo Bảng 4, các phương án khác hoặc thêm thứ phải bảo trì, hoặc sai sau khi phục hồi.

## 5. Hệ quả và giới hạn

Phần này nêu điều người vận hành và người viết mã cần biết.

- **Chỉ một tiến trình API.** Số lượt gọi và khoá chống gửi trùng nằm trong bộ nhớ của tiến trình. SAD cũng chỉ có một bản `api` (Bảng G2-2). Muốn chạy hai bản thì phải chuyển chúng vào cơ sở dữ liệu.
- **Khởi động lại thì đếm lại.** Sau khi API khởi động lại, mọi người có đủ lượt. Khoá thì không mất.
- **Khoá sống theo job.** Khi một trace bị xoá hẳn, job và khoá của nó cũng mất.
- **Yêu cầu không có token không bị đếm.** API từ chối chúng trước. Địa chỉ mà proxy hỏi cho từng file của Viewer cũng không bị đếm.
- **Người mất vai vẫn xem lại được job của mình.** Gửi lại đúng yêu cầu cũ chỉ trả trạng thái job, không tạo việc mới.
- **Lệnh `psim ingest` không kiểm đĩa.** Người chạy lệnh ở trên máy chủ và thấy được đĩa.
- **Upload bỏ dở mất sau 24 giờ.** Người dùng phải tải lại từ đầu nếu nghỉ lâu hơn.
- **Hai file bí mật mới.** `install.sh` tự tạo `database_password_api` và `database_password_worker`, cả khi nâng cấp. Người vận hành không phải làm gì.

Giới hạn quan trọng nhất là dòng đầu: tăng số bản `api` mà không sửa mã thì hai giới hạn này hết đúng.

## 6. Văn bản cần đổi trong SAD

Bảng 5 nêu các câu cần đổi, để người viết bản vá SAD chép vào. Cách đọc: "Thêm" nghĩa là giữ câu cũ và viết câu mới ngay sau nó.

**Bảng 5 - Câu cần đổi trong SAD**

| Điểm | Vị trí | Đổi thành |
|---|---|---|
| Q-1 | Mục G.1.2, dòng "Giữa các container" | Thêm: "Chủ sở hữu của cơ sở dữ liệu chỉ dùng cho migration, xuất dữ liệu và phục hồi. Tài khoản `psim_api` và `psim_worker` không sửa được audit log." |
| Q-1 | Ví dụ Compose ở mục G.2.2 | `db_password_worker` đổi thành `database_password_worker` |
| Q-2 | Đoạn sau Bảng G2-2 | Thêm: "Lệnh này cũng tạo hai tài khoản đó và cấp quyền cho chúng." |
| Q-2 | Bảng G2-3 | Thêm hai tham số: `PSIM_DATABASE_API_PASSWORD_FILE` và `PSIM_DATABASE_WORKER_PASSWORD_FILE`, chỉ dùng cho `migrate` |
| Q-3 | Bảng B7-1, dòng "Lặp an toàn" | "Endpoint tạo job nhận header `Idempotency-Key`, 16 đến 64 ký tự. Cùng khoá và cùng nội dung thì trả job cũ" |
| Q-3 | Bảng B7-7, dòng 422 | Thêm ví dụ `idempotency.key_reused` |
| Q-4 | Mục B.7.3 | Thêm: "Upload không có dữ liệu mới trong 24 giờ thì bị xoá, trừ khi một job S1 cần nó." |
| Q-5, Q-6 | Bảng G1-7 | Dòng `proxy`: bỏ "và tần suất gọi". Dòng `api`: thêm "giới hạn tần suất theo từng người" |
| Q-7 | Bảng G2-7, dòng dung lượng trống | Thêm: "API từ chối ở `POST /uploads` và `POST /traces`" |
| Q-8 | Bảng B7-7 | Thêm dòng: 507, đĩa còn dưới 10 phần trăm, `storage.full` |

Theo Bảng 5, bản vá chạm ba chương: B.7, G.1 và G.2. Chỉ dòng `proxy` của Bảng G1-7 bỏ đi một điều SAD đang ghi.
