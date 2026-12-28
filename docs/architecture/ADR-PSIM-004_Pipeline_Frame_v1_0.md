# ADR-PSIM-004 Khung pipeline

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-004 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-28 |
| Work package | R0-06 (`PSIM-14`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả sáu điểm ngày 2026-12-28 |
| Bản vá của SAD | SAD-PSIM-001 bản 1.4 |

## 1. Bối cảnh

R0-06 viết khung chạy chung của chín stage, theo chương C.1 của SAD-PSIM-001 bản 1.2. Khi viết mã, có sáu điểm mà SAD chưa nêu, hoặc nêu ở hai chỗ không khớp nhau. Tài liệu này ghi sáu điểm đó. Owner đã duyệt cả sáu điểm ngày 2026-12-28.

Cách tìm ra sáu điểm: tôi viết mã theo đúng chữ của SAD, và ghi lại mỗi chỗ phải chọn. Mỗi lựa chọn đã có trong mã và có test. Cột "SAD nói" ở Bảng 1 trích bản 1.2, trước khi được vá.

## 2. Quyết định

Bảng 1 nêu sáu điểm. Cách đọc: cột "SAD nói" là chữ của bản 1.2; cột "Mã đang làm" là quyết định; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Sáu điểm đã duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| F-1 | Bảng B4-3: context chỉ import model và port. Nhưng S3 đến S6 thuộc ba context, và cùng ghi `run.json` | Thêm `psim_core/pipeline/`, một lớp nằm giữa các context và port. Nó có `RunRecorder` và `StageResult` | Dễ khi còn ít stage |
| F-2 | Bảng C1-1: S3 ghi một phần của `decode-report.json`, S4 ghi phần còn lại. Mục Z.2.8: file này bắt buộc có số đếm của S4 | S3 ghi `decipher-report.json`. S4 chép nội dung đó, thêm số đếm, rồi ghi `decode-report.json` | Dễ trong R0 |
| F-3 | Mục B.4.5: thấy kết quả đã có thì bỏ qua. Không nêu dấu hiệu "đã có" | File báo cáo là file cuối cùng mà stage ghi. Có file đó nghĩa là stage đã xong | Dễ |
| F-4 | `run.json` có một `created_at`, một `image`, và thời gian của từng stage | `created_at` là lúc chạy đầu tiên. `image` là image của stage chạy gần nhất. Chỉ S3 đến S6 ghi vào đây, vì S1 và S2 chưa có manifest, còn S7 đến S9 chạy theo từng instance | Dễ |
| F-5 | Không nêu tham số của `psim decipher` | Lệnh nhận khối `inputs` của manifest và Topology Map từ hai file. Đây cũng là hai phần của gói golden trace ở mục G.3.2 | Dễ; R0-08 thêm cách tự lập khối `inputs` |
| F-6 | Không nêu nơi lấy digest của image và địa chỉ database cho CLI | Biến `PSIM_IMAGE` và `PSIM_DATABASE_URL`. Địa chỉ database không có option, vì option hiện trong danh sách tiến trình | Dễ |

Theo Bảng 1, F-1 và F-2 đổi chữ của SAD: F-1 đổi Bảng B4-3, còn F-2 đổi Bảng C1-1, cây ở mục B.5.5 và mục Z.2.8. Bốn điểm còn lại chỉ thêm chi tiết.

Hình 1 vẽ cách S3 và S4 chạy theo F-2 và F-3. Cách đọc: đi từ trên xuống; mỗi hình thoi là một lần kiểm cache.

```mermaid
flowchart TD
    A["Khối inputs và Topology Map"] --> B["Tính manifest_id"]
    B --> C{"Đã có decipher-report.json?"}
    C -->|"Có"| E{"Đã có decode-report.json?"}
    C -->|"Chưa"| D["S3 ghi manifest, topology, trace dẫn xuất, rồi decipher-report.json"]
    D --> E
    E -->|"Có"| G["Dùng kết quả cũ"]
    E -->|"Chưa"| F["S4 ghi Message Index, rồi decode-report.json"]
```

**Hình 1 - Kiểm cache của S3 và S4**

Hình 1 cho thấy một stage bị ngắt giữa chừng không để lại file báo cáo. Vì vậy lần chạy sau làm lại stage đó từ đầu.

## 3. Các phương án khác

Bảng 2 nêu phương án đã xét cho hai điểm đổi chữ của SAD.

**Bảng 2 - Phương án khác cho F-1 và F-2**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| F-1 | CLI và worker tự đo thời gian rồi ghi `run.json` | Hai nơi viết cùng một luật, và use case không biết lần nào là dùng cache |
| F-2 | Bỏ `quality` khỏi danh sách bắt buộc của Z.2.8 | File được ghi hai lần, nên người đọc không biết nó đã đủ hay chưa |
| F-2 | S3 ghi số đếm bằng 0 | Số 0 nói sai: chưa đếm khác với đếm được 0 |

Theo Bảng 2, cả hai lựa chọn đều giữ một luật: mỗi file kết quả chỉ được ghi một lần.

## 4. Giới hạn của bản này

Có hai giới hạn mà người dùng cần biết. Thứ nhất, S3 từ chối manifest có key hoặc có thuật toán khai bằng tay, vì `nas-decipher` thuộc R2. Trace không có key thì trace dẫn xuất chính là trace đã gộp, và hai tên file dùng chung dữ liệu qua một hard link. Thứ hai, danh sách NAS và TLS trong báo cáo còn rỗng, vì chúng đến từ stage Probe của R0-07. R0-07 phải nối phần này.

## 5. Hệ quả

Cách chạy của mã không đổi. SAD-PSIM-001 bản 1.4 vá các mục B.4.3, B.4.5, B.5.5, C.1.1, C.1.4, G.2.2 và Z.2.8. Lược đồ `run-records-1.json` có thêm định nghĩa `decipher_report`. Các step R0-07, R0-08, R0-09 và R0-11 dùng lại khung này: mỗi step thay một lệnh đang chờ bằng lệnh thật, và thêm stage của mình vào phép thử tái lập. Từ R0-09, hai file báo cáo nằm trong kết quả mong đợi của golden trace.
