# ADR-PSIM-009 Khung ứng dụng và staging

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-009 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-28 |
| Work package | R0-16 (`PSIM-25`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả mười điểm ngày 2026-12-28 |
| Bản vá của SAD | SAD-PSIM-001 bản 1.8 |
| Bản vá của kế hoạch | IMP-PSIM-001 bản 1.2 |

## 1. Bối cảnh

R0-16 dựng khung chạy thật của PSIM: `apps/api`, `apps/worker`, ba image và file Compose, theo mục B.4.4, B.7.3, G.1.5 và G.2.2 của SAD-PSIM-001 bản 1.6. Khi viết mã, có mười điểm mà SAD chưa nêu, hoặc nêu nhưng R0 chưa làm được đúng như vậy. Tài liệu này ghi mười điểm đó. Owner đã duyệt cả mười điểm ngày 2026-12-28.

Cách tìm ra các điểm: tôi viết mã theo chữ của SAD, chạy đủ container với trace lab 3a, và ghi lại mỗi chỗ phải chọn. Mỗi lựa chọn đã có trong mã và có test, nên Owner xem được kết quả thật trước khi duyệt. Cột "SAD nói" ở Bảng 1 trích bản 1.6, trước khi được vá.

## 2. Quyết định

Phần này nêu đường đi của một trace qua REST, rồi nêu từng điểm. Hình 1 vẽ đường đi đó. Cách đọc: đi từ trên xuống; mỗi cột là một container hoặc một nơi lưu.

```mermaid
sequenceDiagram
    participant C as Client
    participant A as api
    participant V as Thư mục chờ
    participant P as PostgreSQL
    participant W as worker
    C->>A: POST /uploads với tên, kích thước, SHA-256
    A->>V: tạo chỗ chờ
    loop Mỗi phần tối đa 16 MiB
        C->>A: PATCH /uploads/id với Upload-Offset
        A->>V: ghi thêm
    end
    A->>V: kiểm SHA-256 của cả file
    C->>A: POST /traces
    A->>P: xếp job S1
    A-->>C: 202 và mã job
    P->>W: giao job S1
    W->>P: ghi trace, xếp job S2, ghi kết quả S1
    W->>V: xoá file đã nhận
    P->>W: giao job S2
    W->>P: ghi kết quả S2
    C->>A: GET /jobs/id
    A-->>C: trạng thái, kết quả, job kế tiếp
```

**Hình 1 - Một trace đi từ client tới hết S2**

Theo Hình 1, `api` không bao giờ đọc nội dung trace, và `worker` không nhận yêu cầu nào từ mạng. Bảng 1 nêu mười điểm. Cách đọc: cột "SAD nói" là chữ hiện có; cột "Mã đang làm" là quyết định; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Mười điểm đã duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| H-1 | Bảng B7-3: tải từng phần, tiếp tục được sau khi đứt. Không nêu client biết phần cuối bằng cách nào | Thêm `GET /uploads/{id}`, trả số byte đã nhận. Mỗi `PATCH` mang header `Upload-Offset`, tối đa 16 MiB. Thêm `GET /ready` cho Docker | Khó hơn khi có client |
| H-2 | Bảng B4-2 không có port cho file đang chờ; Bảng G2-2 gọi nó là "thư mục chờ của `vault`" | Port mới `ForStoringUploads`; thư mục `vault/incoming/<upload_id>/`; container `api` chỉ gắn thư mục này | Dễ |
| H-3 | `GET /jobs/{id}` trả lỗi và kết quả. Hàng đợi Procrastinate không lưu kết quả | Bảng mới `job_outcome`: mỗi job có một kết quả, hoặc một lỗi với mã ổn định | Dễ |
| H-4 | Mỗi trace một job tại một lúc. S1 chưa có `trace_id` | Mọi job S1 dùng chung một khoá, nên chạy lần lượt | Dễ |
| H-5 | Bảng B7-3: `POST /traces` chạy S1 | S1 xong thì worker tự xếp S2. Chuỗi dừng sau S2, vì người dùng chọn key và Topology Map cho S3 (mục E.5.1) | Dễ |
| H-6 | Bảng B4-5 nêu số lần thử lại, không nêu lúc worker chết giữa chừng | Mỗi phút, worker tìm job của worker đã chết và chạy lại. Sau ba lần, job dừng với mã `worker.stopped` | Dễ |
| H-7 | Mọi thao tác đòi đăng nhập. Đăng nhập thuộc R1 | Vì R0 chưa có đăng nhập, API từ chối `trace_class` là `real` với mã 422 | Bỏ khi có đăng nhập |
| H-8 | Bảng G2-2: Caddy hoặc Nginx | Caddy 2.11.9. Staging dùng HTTPS với file chứng chỉ; máy phát triển dùng HTTP trên `localhost` | Dễ |
| H-9 | IMP Hình 5: `make up` chạy các container phát triển có tự tải lại | `make up` chạy đúng image và file Compose của staging; `compose.dev.yaml` chỉ đổi cổng và bộ nhớ. Muốn tự tải lại giao diện thì dùng `make web-dev` | Dễ |
| H-10 | Bảng G2-3 chưa có tham số cho mật khẩu và tài nguyên | Thêm `PSIM_DATABASE_PASSWORD_FILE`, `PSIM_CONTENT_DIR`, `PSIM_WORKER_MEMORY`, `PSIM_WORKER_TMP_SIZE`, `PSIM_UID`, `PSIM_GID`, và lệnh `psim database migrate` chạy trước mỗi lần khởi động | Dễ |

Theo Bảng 1, hai điểm đáng đọc kỹ nhất là H-1 và H-7. H-1 là hợp đồng với client, nên đổi muộn thì tốn công. H-7 giữ cho một bản cài chưa có đăng nhập không nhận trace của mạng thật.

## 3. Các phương án khác

Bảng 2 nêu phương án đã xét cho ba điểm có nhiều hơn một cách làm hợp lý.

**Bảng 2 - Phương án khác cho H-3, H-5 và H-9**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| H-3 | Đọc lỗi từ log | Client không đọc được log, và log cố ý không chứa nội dung lỗi |
| H-5 | Client tự gọi S2 | Mỗi client phải nhớ một bước mà lần nào cũng cần |
| H-9 | Container riêng cho phát triển | Lỗi của image chỉ lộ ra ở staging. Cách đang làm đã lộ một lỗi thật: hỏi mã job nội bộ của worker làm API trả 500 |

Theo Bảng 2, các lựa chọn cùng theo một hướng: máy phát triển giống staging, và lỗi tới được tay người gửi trace.

## 4. Kết quả đã kiểm

Bảng 3 nêu ba nơi đã chạy cùng một bộ image. Cách đọc: phép thử khói gồm ba phép thử, là mở sơ đồ qua trình duyệt, chạy S1 và S2 với hai trace lab, và từ chối trace thật.

**Bảng 3 - Kết quả chạy thử**

| Nơi chạy | Cách dựng | Kết quả |
|---|---|---|
| Máy phát triển | `make up`, HTTP | Đủ bốn container khoẻ; 3 trên 3 phép thử đạt |
| Staging giả lập | `make test-staging`: một Docker server riêng, mạng không có Internet, HTTPS | Cùng digest của bốn image; 3 trên 3 phép thử đạt |
| Máy staging thật | — | Chưa chạy: dự án chưa có máy này |

Theo Bảng 3, bộ image tự đủ và cài được ở nơi không có Internet. Máy giả lập không chứng minh được hai điều: hiệu năng, và cách mạng thật của tổ chức nối tới máy.

## 5. Giới hạn của bản này

Bảng 4 nêu những gì khung này chưa làm. Cách đọc: cột cuối là nơi tôi đề xuất xử lý; "chưa xếp" nghĩa là R0-18 cần đưa nó vào một work package.

**Bảng 4 - Giới hạn và nơi xử lý**

| Giới hạn | Hệ quả | Xử lý ở |
|---|---|---|
| Worker chỉ chạy S1 và S2 | Stage khác vẫn chạy bằng lệnh `psim` | R0-08 trở đi thêm stage của mình |
| Chưa có đăng nhập, vai và audit | Chỉ đặt máy ở mạng kín, chỉ dùng trace lab | R1 |
| `api` và `worker` dùng chung một tài khoản cơ sở dữ liệu | Chưa đúng mục G.1.2 | Chưa xếp |
| Upload bị bỏ dở không tự xoá | Tốn đĩa | Chưa xếp |
| Chưa có `Idempotency-Key`, chưa giới hạn tần suất gọi, chưa kiểm đĩa còn dưới 10% | Gửi lại `POST /traces` tạo hai job; S1 chạy lần hai cho cùng `trace_id` | Chưa xếp |
| Staging gọi image bằng digest, nên Docker trên máy đó phải dùng kho image của containerd | Bản Docker cũ cần đổi một dòng cấu hình; `install.sh` báo lỗi rõ khi thiếu | Đã nêu ở `deploy/README.md` |
| `/tmp` của worker có 2 GB | Trace lớn có thể thiếu chỗ khi gộp; tăng bằng `PSIM_WORKER_TMP_SIZE` | Đo ở R0-15, R0-17 |
| Chưa có job `deploy-staging` | GitHub Actions không tới được một máy trong mạng nội bộ, và chưa có máy đó | Chờ Owner cho biết máy staging |

Theo Bảng 4, giới hạn quan trọng nhất là chưa có đăng nhập. Nó là lý do của H-7, và phải xong trước khi hệ thống nhận trace thật.

## 6. Hệ quả

Mã của R0-16 không đổi. SAD-PSIM-001 bản 1.8 sửa Bảng B4-2, Hình B4-3, mục B.4.5, cây ở mục B.5.5, Bảng B5-7, Hình và Bảng về Caddy ở chương B.6, mục B.7.3, Bảng G2-2 và Bảng G2-3. IMP-PSIM-001 bản 1.2 sửa Hình 5. Mục Z.2 của SAD không cần sửa như bản 0.1 đã dự kiến, vì mục đó chỉ nêu lược đồ của file; lược đồ của REST API nằm ở `apps/api/openapi.json`, sinh từ mã.
