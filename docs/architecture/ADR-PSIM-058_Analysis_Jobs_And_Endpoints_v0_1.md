# ADR-PSIM-058 Chạy S3 đến S6 và đọc kết quả qua API

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-058 |
| Version | 0.1 |
| Status | Proposed |
| Date | 2026-12-30 |
| Work package | R1-21a (`PSIM-161`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), chưa duyệt |
| Bản vá của SAD | Chưa làm; văn bản ở Mục 6 |
| Nguồn | SAD-PSIM-001 bản 1.22, mục B.4.4, B.7.3, C.1.2, C.6.6, C.7.6, E.5.6; ADR-PSIM-026, 027, 032, 035, 048 |

## 1. Bối cảnh

Trước R1-21a, API chỉ nhận trace và chạy S1, S2. Người dùng phải dùng lệnh `psim` để đi tiếp. Nay worker chạy cả S3 đến S6, và API cho đọc kết quả. Tài liệu này nêu sáu điểm mà SAD để ngỏ hoặc nói khác, để Owner duyệt.

Hình 1 vẽ chuỗi job sau khi một người gửi Topology Map. Cách đọc: đi từ trái sang phải; mỗi hộp là một job, và job trước tự xếp job sau vào hàng đợi.

**Hình 1 - Chuỗi job của một Decode Manifest**

```mermaid
flowchart LR
  POST["POST manifests: node, key, luật cổng"] --> S2["S2 Probe với key đã chọn"]
  S2 --> S3["S3 Decipher: manifest_id"]
  S3 --> S4["S4 Index"]
  S4 --> S5["S5 Correlate: correlation_rev"]
  S5 --> S6["S6 Detect: detection_rev"]
  S6 --> STOP["Dừng: một người chọn instance"]
```

Theo Hình 1, client chỉ gọi một lần, rồi đi theo `next_job_id` của từng job. Khi một job lỗi, không job nào chạy tiếp.

## 2. Quyết định

Bảng 1 nêu sáu điểm chờ duyệt. Cách đọc: cột "SAD nói" là điều có ở SAD 1.22; cột "Mã đang làm" là đề xuất; cột cuối là lý do ngắn nhất.

**Bảng 1 - Sáu điểm chờ duyệt**

| Mã | SAD nói | Mã đang làm | Lý do |
|---|---|---|---|
| J-1 | `POST /traces/{id}/manifests` chạy S3 đến S6 | Chuỗi bắt đầu bằng S2, với đúng key đã chọn | S3 cần một báo cáo Probe có cùng key và cùng phiên bản. Khi báo cáo đã có, S2 trả lời ngay |
| J-2 | `GET /traces/{id}/probe`, không nêu cách tìm báo cáo | Worker ghi tên báo cáo mới nhất vào bảng mới `trace_probe`. Câu trả lời có thêm bản nháp Topology Map | Tên file là hash của phiên bản Wireshark và luật, mà API không biết |
| J-3 | Trace Custodian chạy pipeline; không nói riêng về key | Dùng key thì phải có tên trong danh sách của trace, kể cả trace lab | Đúng quyền "gán key" của Bảng G1-4 |
| J-4 | Audit ghi "Tạo Decode Manifest" | Ghi lúc người dùng gửi yêu cầu, trên trace, kèm `topology_rev` và mã key | `manifest_id` chưa có ở lúc đó. Yêu cầu bị lỗi về sau vẫn có dấu vết |
| J-5 | Lọc UE theo định danh bằng `GET` | Giữ `GET`, và proxy thay giá trị của `identifier` bằng `REDACTED` trong log | Không định danh nào được vào log (Bảng C9-5) |
| J-6 | Bảng B7-3 có `POST /instances`, tạo instance bằng tay | Chưa làm ở R1-21a | Chưa có use case hay lệnh `psim` nào cho việc này. IMP chưa giao nó cho work package nào |

Theo Bảng 1, J-1 và J-6 khác với SAD. J-2 thêm một bảng vào database. Ba điểm còn lại làm rõ điều SAD để ngỏ.

Mười endpoint mới nằm ở Bảng 2. Cách đọc: "TC" là Trace Custodian, "RV" là Reviewer; vai khác nhận 403 và một audit event.

**Bảng 2 - Endpoint của R1-21a**

| Endpoint | Vai | Trả về |
|---|---|---|
| `GET /traces/{id}/probe` | TC | Báo cáo Probe và bản nháp Topology Map |
| `POST /traces/{id}/manifests` | TC | Job đầu của chuỗi ở Hình 1 |
| `GET /manifests/{id}` | TC | Manifest, lần tương quan và lần phát hiện hiện hành |
| `GET /manifests/{id}/report` | TC | Decode Report |
| `POST /manifests/{id}/correlations` | TC | Job của S5; S6 chạy theo |
| `POST /manifests/{id}/detections` | TC | Job của S6 |
| `GET /manifests/{id}/ues` | TC, RV | UE; lọc theo định danh, interface, thời gian |
| `GET /ues/{id}/timeline` | TC, RV | Message của một UE, bỏ bản sao; lọc theo interface, thời gian |
| `GET /manifests/{id}/instances` | TC, RV | Kiểu đầu vào, đề xuất và instance; lọc theo biến thể, outcome, điểm tin cậy |
| `GET /instances/{id}` | TC, RV | Một instance |

Theo Bảng 2, ba danh sách phân trang bằng con trỏ, mặc định 100 mục và tối đa 500. Với một trace thật mà người gọi không được thấy, câu trả lời giống hệt câu trả lời cho một mã không tồn tại.

## 3. Kết quả kiểm

`make e2e` tải trace `lab/4g/3a` qua API, gửi Topology Map, và đi hết chuỗi job. Sau đó phép thử chạy lại S1 đến S6 bằng `psim` trong một thư mục trống, rồi so hai kết quả.

Bảng 3 nêu điều được so. Cách đọc: mỗi dòng là một phần của kết quả.

**Bảng 3 - So API với `psim` trên `lab/4g/3a`**

| Phần | Kết quả |
|---|---|
| `trace_id`, `manifest_id`, `correlation_rev`, `detection_rev` | Giống nhau |
| Hai instance (1a, 3a): mã, thứ hạng, outcome, điểm, số message | Giống nhau |
| Instance đề xuất | Giống nhau |

Theo Bảng 3, API không có luật riêng nào so với lệnh `psim`. Phép thử này cũng tìm ra một lỗi: image của worker thiếu `content/signatures/`, nên S6 không chạy được trong container. Lỗi đã được sửa, và worker nay kiểm các file này ngay khi khởi động.

## 4. Các phương án khác

Bảng 4 nêu các phương án không chọn. Cách đọc: mỗi dòng là một phương án cho một điểm của Bảng 1.

**Bảng 4 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| J-1 | Bắt đầu bằng S3, và báo lỗi khi chưa có báo cáo Probe đúng key | Người dùng của API không có cách nào chạy S2 với key |
| J-2 | API tự tính tên file | API phải biết phiên bản Wireshark và có `content/adapters/` |
| J-2 | Client gửi mã của báo cáo | Người mở lại trace vào hôm sau không còn mã đó |
| J-5 | Tìm UE bằng `POST` | Lệch với SAD, và một lần đọc trông như một lần ghi |

Theo Bảng 4, các phương án khác đều đẩy việc sang client hoặc cho API biết nhiều hơn mức nó cần.

## 5. Hệ quả và giới hạn

Phần này nêu điều các work package sau cần biết.

- **Quyền đọc của API.** Container `api` nay đọc được `data/evidence`, chỉ đọc, đúng Bảng B4-4. Nó vẫn không thấy trace gốc và key.
- **Nâng cấp.** Migration 0007 tạo bảng `trace_probe`. Trace cũ chưa có dòng nào, nên `GET /traces/{id}/probe` trả 404 cho tới khi S2 chạy lại.
- **Log.** Thư viện hàng đợi ghi tham số của job vào log của worker, gồm người dùng và địa chỉ node. PSIM nay thay phần đó bằng số của job.
- **Thứ hạng.** API không thấy nội dung đã xuất bản, theo Bảng B4-4. Vì vậy thứ hạng không tính "số bước dự kiến", giống `psim detect` khi không có `--content-rev`.
- **Luật cổng sai.** Một luật `decode_as` viết sai chỉ bị báo ở job S3, sau khi S2 xong.
- **Việc cho R1-21c.** Chưa có endpoint liệt kê trace và manifest, và chưa có `GET` hay `PUT` cho Topology Map đang sửa.
- **Việc chưa có chủ.** `POST /instances` (J-6). Đề xuất: đưa vào R1-21b.

Tóm lại, R1-21b và R1-21c có đủ dữ liệu của S2 đến S6 qua API, trừ hai việc nêu ở cuối danh sách.

## 6. Văn bản cần đổi trong SAD

Bảng 5 nêu các câu cần đổi khi ADR này được duyệt. Cách đọc: "Thêm" nghĩa là giữ câu cũ và viết câu mới ngay sau nó.

**Bảng 5 - Câu cần đổi trong SAD**

| Điểm | Vị trí | Đổi thành |
|---|---|---|
| J-1 | Bảng B7-3, dòng "Giải mã" | "POST chạy S2 với key đã chọn, rồi S3 đến S6, và trả một job" |
| J-1 | Mục C.1.2 | Thêm: "Chuỗi dừng sau S2 khi chưa có Topology Map, và dừng sau S6." |
| J-2 | Bảng B5-7 | Thêm bảng `trace_probe`: "tên của báo cáo Probe và của bản nháp Topology Map mới nhất, theo trace" |
| J-2 | Bảng B7-3, dòng "Giải mã" | Thêm: "`GET /traces/{id}/probe` trả cả bản nháp Topology Map" |
| J-3 | Mục E.5.6 | Thêm: "Dùng key trong một job đòi quyền gán key của trace đó." |
| J-4 | Bảng E5-6, dòng "Giải mã" | Thêm: "sự kiện được ghi khi yêu cầu được gửi, trên trace" |
| J-5 | Bảng C9-5, dòng "Log của ứng dụng" | Thêm: "Proxy thay giá trị của tham số `identifier`" |
| J-6 | Bảng B7-3, dòng "Instance" | Ghi work package làm `POST /instances` |

Theo Bảng 5, bản vá chỉ thêm hoặc làm rõ câu, và không đổi lược đồ file nào.
