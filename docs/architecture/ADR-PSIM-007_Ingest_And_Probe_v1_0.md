# ADR-PSIM-007 Stage Ingest và stage Probe

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-007 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-28 |
| Work package | R0-07 (`PSIM-15`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả tám điểm ngày 2026-12-28 |
| Bản vá của SAD | SAD-PSIM-001 bản 1.5 |

## 1. Bối cảnh

R0-07 viết bản tối thiểu của S1 Ingest và S2 Probe, theo mục C.2, C.3.2, C.3.6 và E.5.1 của SAD-PSIM-001 bản 1.3. Khi viết mã, có tám điểm mà SAD chưa nêu, hoặc nêu ở hai chỗ không khớp nhau. Tài liệu này ghi tám điểm đó. Owner đã duyệt cả tám điểm ngày 2026-12-28.

Cách tìm ra các điểm: tôi viết mã theo đúng chữ của SAD, chạy trên hai trace 3a, và ghi lại mỗi chỗ phải chọn. Mỗi lựa chọn đã có trong mã và có test. Cột "SAD nói" ở Bảng 1 trích bản 1.3, trước khi được vá. Số ADR-PSIM-006 dành cho R0-12, đang chạy song song.

## 2. Quyết định

Hình 1 vẽ S1, S2 và phần nối sang S3. Cách đọc: đi từ trái sang phải; ô bo tròn là file cấu hình; ô hình trụ là kết quả được lưu.

```mermaid
flowchart LR
    F["File tải lên, kèm tên điểm bắt"] --> S1["S1 Ingest"]
    R(["content/adapters/probe.yaml"]) --> S1
    R --> S2["S2 Probe"]
    S1 --> V[("merged.pcapng và ingest-report.json")]
    S1 --> C[("Bản ghi trace trong PostgreSQL")]
    V --> S2
    S2 --> P[("probe-report.json")]
    P --> S3["S3 Decipher"]
```

**Hình 1 - Dữ liệu đi qua S1 và S2**

Theo Hình 1, cả hai stage dùng chung một file luật, và S3 đọc báo cáo của S2. Bảng 1 nêu tám điểm. Cách đọc: cột "SAD nói" là chữ hiện có; cột "Mã đang làm" là quyết định; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Tám điểm đã duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| G-1 | Tên giao thức và tên field chỉ ở `content/`. Không nêu file nào giữ các tên mà S1 và S2 cần | Một file mới, `content/adapters/probe.yaml`: luật lọc user plane, các giao thức signalling, field của Bảng C3-2, field của TLS. Vì file nằm trong `content/adapters/`, `adapter_rev` đã bao gồm nó | Dễ |
| G-2 | Bảng C1-2: khoá của S2 gồm `trace_id`, bản Wireshark, key log | Thêm hash của file luật và `engine_rev`. Thiếu hai thứ này thì sửa luật hay sửa mã vẫn nhận lại báo cáo cũ | Dễ |
| G-3 | Mục B.5.5: không có chỗ cho kết quả của S1 và S2 | `evidence/<trace_id>/ingest-report.json` và `evidence/<trace_id>/probe/<khoá>/probe-report.json` | Dễ trong R0 |
| G-4 | Bảng C1-4: Decode Report có phần NAS và TLS, lấy từ Probe | S3 chép hai phần này từ báo cáo Probe. Chưa có báo cáo thì S3 dừng và nhắc chạy `psim probe` | Dễ |
| G-5 | Bảng B4-2: mười bốn port, không port nào cho S1 và S2 | Thêm `ForMergingCaptures` trong `intake` và `ForDecodingProbeFrames` trong `decoding` | Khó hơn khi có nhiều mã dùng |
| G-6 | Bảng C1-2: đổi tên điểm bắt thì thành trace khác. Bảng B5-8: `trace_id` không gồm tên điểm bắt | Giữ công thức của Bảng B5-8. Nếu catalog đã có cùng dãy gói với tên điểm bắt khác hoặc `trace_class` khác, S1 từ chối và nói rõ lý do | Khó: đổi công thức thì đổi mọi `trace_id` |
| G-7 | Mục C.3.6: S1 tách key nằm trong file PCAPNG, rồi chuyển vào Key Store | Chưa có Key Store, nên S1 từ chối file có key và chỉ cách bỏ key. Key không vào Trace Vault | Dễ; làm khi có Key Store |
| G-8 | Bảng C2-1, bước 4: S1 xem một nghìn gói đầu để tìm giao thức signalling | Bỏ bước này ở S1. S2 chạy ngay sau, đọc cả trace và cho câu trả lời đầy đủ hơn | Dễ |

Theo Bảng 1, điểm đáng đọc kỹ nhất là G-6, vì công thức `trace_id` rất khó đổi khi đã có dữ liệu. SAD bản 1.5 sửa Bảng B4-2, Bảng B5-8, Bảng C1-1, Bảng C1-2, Bảng C2-1, cây ở mục B.5.5 và mục Z.2.10. Mục C.3.6 không cần sửa, vì G-7 chỉ là tạm thời.

## 3. Các phương án khác

Bảng 2 nêu phương án đã xét cho ba điểm có nhiều hơn một cách làm hợp lý.

**Bảng 2 - Phương án khác cho G-1, G-4 và G-6**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| G-1 | Viết tên field trong adapter tshark | Trái với luật "tên field chỉ nằm trong `content/`"; thêm một giao thức phải sửa mã |
| G-4 | S3 tự chạy Probe khi chưa có báo cáo | Một stage sẽ làm việc của stage khác, và Trace Custodian không được xem báo cáo trước khi giải mã, trái với mục E.5.1 |
| G-6 | Đưa tên điểm bắt vào `trace_id` | Đổi công thức đã duyệt; cùng một dãy gói sẽ thành hai trace chỉ vì một lỗi gõ |

Theo Bảng 2, các lựa chọn đều giữ nguyên luật đã duyệt của SAD. Chỗ duy nhất hai luật của SAD mâu thuẫn là G-6, và mã theo luật ở mục B.5.6, là nơi định nghĩa công thức.

## 4. Kết quả trên trace 3a

Bảng 3 so kết quả của `psim probe` với bảng kiểm của R0-04. Cách đọc: "khớp" nghĩa là số frame và số message bằng nhau. Bảng kiểm vẫn là bản nháp, chờ Owner xác nhận; `make test-component` lặp lại phép so này.

**Bảng 3 - Báo cáo Probe trên hai trace 3a**

| Trace | Giao thức | Cổng | Frame | Message | So với bảng kiểm |
|---|---|---|---|---|---|
| 4G | S1AP | SCTP 36412 | 18 | 18 | Khớp |
| 4G | GTPv2-C | UDP 2123 | 8 | 8 | Khớp |
| 4G | Diameter | SCTP 3868 | 30 | 30 | Khớp |
| 4G | PFCP | UDP 8805 | 119 | 119 | Khớp |
| 5GS | NGAP | SCTP 38412 | 16 | 17 | Khớp |
| 5GS | PFCP | UDP 8805 | 29 | 29 | Khớp |
| 5GS | HTTP/2 | TCP 7777 | 471 | 589 | Khớp |

Theo Bảng 3, cả bảy dòng khớp. Thuật toán NAS cũng khớp phiếu bàn giao: EEA0 và EIA2 ở 4G, NEA0 và NIA2 ở 5GS.

Có một hệ quả cho R0-08 và R0-09. S1 bỏ gói user plane trước khi đánh số, nên số frame trong `merged.pcapng` nhỏ hơn số frame trong bảng kiểm. Ở 4G, S1 bỏ 16 gói, và frame 371 thành 355. Ở 5GS, S1 bỏ 8 gói, và frame 820 thành 812. Phép so với bảng kiểm phải đọc file gốc, hoặc đổi số frame.

## 5. Giới hạn của bản này

Bảng 4 nêu những gì bản tối thiểu chưa làm. Cách đọc: cột cuối là work package sẽ làm, theo PLAN-PSIM-001.

**Bảng 4 - Giới hạn và nơi xử lý**

| Giới hạn | Hệ quả | Xử lý ở |
|---|---|---|
| Không chỉnh lệch đồng hồ; không gợi ý Topology Map | File từ hai máy có thể sai thứ tự; người dùng tự viết Topology Map | R1-05 |
| Khi một gói user plane bị chia mảnh IP, S1 chỉ bỏ mảnh cuối | Mảnh đầu, có dữ liệu của người dùng, còn lại trong Trace Vault. Đã thấy trên gói tự tạo; trace lab không có gói này | Đề xuất R1-05, trước khi nhận trace thật |
| Một frame có NAS của hai UE thì không gán được cho UE nào | Báo cáo đếm riêng các message này, không đoán | Đề xuất R1-05, dùng cách tách PDU của R0-08 |
| Security Mode Command bị gửi lại, hoặc bắt được ở hai điểm, mở thêm một ngữ cảnh | Báo cáo có thể thừa một dòng NAS | Đề xuất R1-05 |
| TLS chỉ được thử với frame giả; chưa có phiên bản TLS | Trace lab chạy SBI không có TLS | R1-07 |
| Bản ghi trace không có tên người tải | Mục C.1.5 yêu cầu tên này để kiểm quyền xoá | Đề xuất R1-03, cùng đăng nhập |

Theo Bảng 4, giới hạn quan trọng nhất là mảnh IP, vì nó chạm tới dữ liệu cá nhân. Nó phải được xử lý trước khi hệ thống nhận trace thật.

## 6. Hệ quả

Mã của R0-07 không đổi. SAD-PSIM-001 bản 1.5 vá các chỗ nêu ở mục 2. R0-08 dùng lại phần chạy công cụ Wireshark ở `psim_adapters/wireshark/` và lệnh `make test-component`, vốn được dự kiến ở R0-08 nhưng cần có từ bước này. Image của worker có thêm biến `PSIM_WIRESHARK_SHA256`, là SHA-256 của gói mã nguồn Wireshark; Probe ghi giá trị này vào báo cáo, vì tshark chỉ cho biết số phiên bản.
