# ADR-PSIM-060 Studio: tải trace, đọc báo cáo Probe và sửa Topology Map

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-060 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-30 |
| Work package | R1-21c (`PSIM-163`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả bảy điểm ngày 2026-12-31 |
| Bản vá của SAD | Chưa làm; văn bản ở Mục 6 |
| Nguồn | SAD-PSIM-001 bản 1.22, mục B.5.4, B.7.3, B.7.7, C.2.1, C.2.3, E.1.2, E.5.1, G.1.2; ADR-PSIM-027, 032, 034, 058 |

## 1. Bối cảnh

Trước R1-21c, một người chỉ tải được trace bằng cách tự gọi API. Nay Studio có hai màn hình: danh sách trace kèm biểu mẫu tải, và trang của một trace. Tài liệu này nêu bảy điểm mà SAD để ngỏ hoặc nói khác.

Hình 1 vẽ việc tải một file khi mạng bị ngắt. Cách đọc: đi từ trên xuống; mỗi mũi tên là một request hoặc một câu trả lời.

**Hình 1 - Tải tiếp sau khi ngắt mạng**

```mermaid
sequenceDiagram
  participant W as Studio
  participant A as API
  W->>A: POST uploads, tên, kích thước, SHA-256
  A-->>W: upload_id
  W->>A: PATCH phần 1, Upload-Offset 0
  A-->>W: received 4 MiB
  Note over W,A: Mạng bị ngắt khi gửi phần 2
  W->>W: Chờ mạng, giữ upload_id
  W->>A: GET uploads, đã nhận tới đâu
  A-->>W: received 4 MiB
  W->>A: PATCH phần 2, Upload-Offset 4 MiB
  A-->>W: received 8 MiB
```

Theo Hình 1, chỉ API biết đã nhận tới đâu. Studio luôn hỏi lại sau một lần ngắt, nên không phần nào bị gửi thừa hoặc thiếu.

## 2. Quyết định

Bảng 1 nêu bảy điểm đã duyệt. Cách đọc: cột "SAD nói" là điều có ở SAD 1.22; cột "Mã đang làm" là quyết định mà Owner đã duyệt ngày 2026-12-31; cột cuối là lý do ngắn nhất.

**Bảng 1 - Bảy điểm đã duyệt**

| Mã | SAD nói | Mã đang làm | Lý do |
|---|---|---|---|
| T-1 | Studio không có endpoint riêng. Bảng B7-3 không có cách liệt kê manifest của một trace và không cho biết vai của người gọi | Thêm `GET /me` và `GET /traces/{id}/manifests` | Mục E.5.1 đòi danh sách manifest. Chỉ API biết đọc vai trong token |
| T-2 | Topology Map được sửa trước khi có manifest; không nói lưu ở đâu | Bảng mới `trace_topology`, một dòng cho mỗi trace. Người lưu sau cùng thắng. Mỗi lần lưu có một audit event `save_topology` | Manifest vẫn giữ bản của riêng nó, nên lần sửa không đổi kết quả cũ |
| T-3 | Không nói về hai node có cùng địa chỉ | API từ chối bản đồ đó, khi lưu và khi giải mã | Trước đây node sau đè node trước, và không ai thấy |
| T-4 | Tiến độ đi qua kênh sự kiện, mục B.7.7 | Studio hỏi `GET /jobs/{id}` mỗi 1,5 giây, rồi đi theo `next_job_id` | Kênh sự kiện chưa có, và chưa work package nào của R1 làm nó |
| T-5 | Độ lệch đồng hồ sửa được ngay ở báo cáo Probe | Chỉ khai được lúc tải. Báo cáo chỉ hiện | S1 đã đổi thời gian của gói. Sửa về sau tạo ra một trace khác |
| T-6 | Trang của trace liệt kê mọi lần chạy S5 và S6, và có nút "phát hiện lại" | Chỉ hiện lần hiện hành trong dòng của manifest. Phần còn lại chuyển sang R1-21d | Phần này thuộc màn hình chọn instance |
| T-7 | Không nói cách tính SHA-256 trong trình duyệt | Thêm gói `@noble/hashes` 2.5.1, giấy phép MIT, không kéo theo gói nào | Web Crypto phải giữ cả file trong bộ nhớ, và một trace có thể lớn 1 GB |

Theo Bảng 1, T-4, T-5 và T-6 làm ít hơn SAD. Bốn điểm còn lại thêm điều SAD chưa nêu.

Bảng 2 nêu các endpoint mới. Cách đọc: "TC" là Trace Custodian, "RV" là Reviewer.

**Bảng 2 - Endpoint của R1-21c**

| Endpoint | Vai | Trả về |
|---|---|---|
| `GET /me` | Mọi người có token | Tên và vai của người gọi |
| `GET /traces` | TC, RV | Các trace mà người gọi được thấy, mới tải nhất trước |
| `GET /traces/{id}/topology` | TC | Bản đồ được lưu gần nhất, hoặc rỗng |
| `PUT /traces/{id}/topology` | TC | Bản đồ vừa lưu |
| `GET /traces/{id}/manifests` | TC | Các manifest, mới nhất trước, kèm số message đã giải mã và còn mã hoá |
| `GET /traces/{id}/probe` | TC | Thêm `ingest`: báo cáo của S1. Bản nháp có thêm `known_types`: các loại node mà luật biết |

Theo Bảng 2, danh sách trace không cho biết có trace nào bị ẩn. Link "Studio" trên đầu trang chỉ hiện với Trace Custodian. Đó là để tiện dùng; việc bảo vệ nằm ở API.

## 3. Kết quả kiểm

`make e2e-studio` chạy trình duyệt thật trên PSIM của `make up`. Phép thử độn trace `lab/4g/3a` lên khoảng 15 MB, để file có bốn phần. Bảng 3 nêu điều được kiểm. Cách đọc: mỗi dòng là một điều kiện của phép thử.

**Bảng 3 - Phép thử của R1-21c**

| Bước | Điều kiện | Kết quả |
|---|---|---|
| Ngắt mạng ở phần thứ hai | Studio báo mất kết nối, và thanh tiến độ đứng ở 4 MiB | Đạt |
| Nối lại mạng | Có một `POST /uploads` duy nhất; API nhận mỗi phần đúng một lần | Đạt |
| Giải mã, đổi tên node MME, giải mã lại | Danh sách có thêm đúng một manifest, với mã khác | Đạt |

Theo Bảng 3, cả hai điều kiện nghiệm thu của IMP đều đạt. R1-22c sẽ đưa phép thử này vào CI.

## 4. Các phương án khác

Bảng 4 nêu các phương án không chọn. Cách đọc: mỗi dòng là một phương án cho một điểm của Bảng 1.

**Bảng 4 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| T-1 | Web tự đọc vai trong token | Tên của claim là cấu hình của máy chủ, web không biết |
| T-2 | Chỉ giữ bản đồ đang sửa trong trình duyệt | Mất khi tải lại trang, và người khác không thấy |
| T-2 | Từ chối khi người khác đã lưu trước | Một trace thường chỉ có một người sửa. Có thể thêm sau |
| T-4 | Làm kênh sự kiện ngay | Lớn hơn work package này, và cần thêm luật ở proxy |
| T-7 | Tự viết SHA-256 | Mã mật mã tự viết khó tin hơn một gói đã được soát |

Theo Bảng 4, các phương án khác hoặc làm mất việc của người dùng, hoặc vượt quá phạm vi của R1-21c.

## 5. Hệ quả và giới hạn

Phần này nêu điều các work package sau cần biết.

- **Tải lại trang.** Việc tải tiếp sống trong trang đang mở. Đóng hoặc tải lại trang thì phải tải file từ đầu; Studio hỏi trước khi rời trang. Tiến độ của job thì vẫn còn sau khi tải lại.
- **Một lần tải là một trace.** Biểu mẫu không hỏi các file có cùng phiên bắt không. Nó nói rõ rằng mọi file của một lần tải được gộp lại.
- **Trace thật.** Lựa chọn `real` có trên biểu mẫu nhưng bị khoá, vì API từ chối trace thật tới R1-24a. R1-24a phải mở khoá ở `UploadForm.tsx`.
- **Key.** Studio chưa nhập key và chưa khai thuật toán NAS. Lần giải mã sau dùng lại key và luật cổng của manifest mới nhất.
- **Dự báo.** Tỉ lệ tính trên message NAS có tiêu đề "đã mã hoá", vì báo cáo Probe không đếm message rõ. Thuật toán số 0 được tính là đọc được.
- **Khi chưa có bản xuất bản.** Studio vẫn mở được trên máy chủ mới, nơi các trang xem còn báo lỗi.
- **Cỡ của Viewer.** Studio nằm trong một file JavaScript riêng, khoảng 18 KB sau khi nén, và người xem không tải nó.
- **Nâng cấp.** Migration 0008 tạo bảng `trace_topology`.

Tóm lại, một Trace Custodian nay đi được từ file bắt tới manifest mà không cần dòng lệnh. Bước còn thiếu là chọn instance và xuất bản, ở R1-21d.

## 6. Văn bản cần đổi trong SAD

Bảng 5 nêu các câu cần đổi ở bản SAD sau. Cách đọc: "Thêm" nghĩa là giữ câu cũ và viết câu mới ngay sau nó.

**Bảng 5 - Câu cần đổi trong SAD**

| Điểm | Vị trí | Đổi thành |
|---|---|---|
| T-1 | Bảng B7-3 | Thêm `GET /me` và `GET /traces/{id}/manifests` |
| T-2 | Bảng B5-7 | Thêm bảng `trace_topology`: "Topology Map được lưu gần nhất, theo trace" |
| T-2 | Bảng E5-6 | Thêm dòng "Lưu Topology Map", trên trace, kèm `topology_rev` |
| T-3 | Mục C.2.3 | Thêm: "Một địa chỉ thuộc nhiều nhất một node." |
| T-4 | Mục E.5.1, đoạn "Tải" | Thêm: "Khi chưa có kênh sự kiện, Studio hỏi trạng thái của job theo chu kỳ." |
| T-5 | Bảng E5-2, dòng "Cảnh báo về file" | Đổi hành động thành: "Không có; độ lệch được khai lúc tải" |
| T-6 | Mục E.5.1, đoạn cuối | Thêm: "Phần này thuộc R1-21d." |
| T-7 | Bảng B6-2 và B6-3 | Thêm `@noble/hashes` 2.5.1, licence MIT |

Theo Bảng 5, bản vá không đổi lược đồ file nào.
