# Giải pháp kiến trúc chi tiết — Yêu cầu và ràng buộc

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Yêu cầu và ràng buộc |
| Version | 1.30 |
| Status | Approved |
| Date | 2027-01-02 |
| Classification | Public |
| Phase | — *(chưa xác định; dự án chưa có mô hình phase)* |
| Abstraction Level | — *(chưa xác định; dự án chưa có khung abstraction level)* |
| Owner | Platform Architect (Hoan) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan) |
| Writing Convention | Tiếng Việt kỹ thuật, câu ngắn; thuật ngữ 3GPP và tên công cụ giữ nguyên tiếng Anh |
| Naming Convention | Long Document Structuring Method v0.1; quy tắc tên file ở `00_Khung_quan_tri.md` |
| Revision Method | patch-don't-rewrite |
| Part | 3 of 50 |
| Sections In This Part | §A.4.1 đến §A.4.7 |
| Depends On | A02 |
| Creation Order | 2 of 50 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của part | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Dải mã trong Hình A4-1: AD-22, D-1 đến D-7; không đổi yêu cầu nào | D-2 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản khi phê duyệt; nội dung part này không đổi | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | QD-1 đến QD-13 | Platform Architect (Hoan) |
| 1.2 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.3 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-005 | Platform Architect (Hoan) |
| 1.4 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-004 | Platform Architect (Hoan) |
| 1.5 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-007 | Platform Architect (Hoan) |
| 1.6 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-006 | Platform Architect (Hoan) |
| 1.7 | 2026-12-28 | Author Agent (Claude) | Bảng A4-2: `null_decipher` tắt cho 4G, bật cho 5GS kèm luật ở mục C.3.4 | ADR-PSIM-002 | Platform Architect (Hoan) |
| 1.8 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-009 | Platform Architect (Hoan) |
| 1.9 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-010 | Platform Architect (Hoan) |
| 1.10 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-003 | Platform Architect (Hoan) |
| 1.11 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-012 | Platform Architect (Hoan) |
| 1.12 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-008 | Platform Architect (Hoan) |
| 1.13 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013, T-1 | Platform Architect (Hoan) |
| 1.14 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013 | Platform Architect (Hoan) |
| 1.15 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-014 | Platform Architect (Hoan) |
| 1.16 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-015 | Platform Architect (Hoan) |
| 1.17 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.18 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Cổng G0 | Platform Architect (Hoan) |
| 1.19 | 2026-12-29 | Author Agent (Claude) | FR-20: công thức cho biến thể mà lab làm được | K-07, K-09, K-10 | Platform Architect (Hoan) |
| 1.20 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-016, 017, 019, 020, 024, 025 | Platform Architect (Hoan) |
| 1.21 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## A.4 Yêu cầu và ràng buộc kiến trúc

Chương này chuyển các quyết định của Anh thành yêu cầu có mã số. Mọi quyết định kiến trúc ở chương B.1, và mọi chương thiết kế về sau, đều truy được về một dòng ở đây.

Hình A4-1 vẽ chuỗi truy vết của bộ tài liệu. Cách đọc: đi từ trái sang phải; mỗi mũi tên nghĩa là "sinh ra".

**Hình A4-1 – Chuỗi truy vết từ quyết định tới chương thiết kế**

```mermaid
flowchart LR
  D1["Quyết định của Owner<br/>Q1 đến Q12, X-1 đến X-10, D-1 đến D-7"] --> R1["Yêu cầu<br/>FR, QR"]
  D2["Đề xuất đã duyệt<br/>RTA-PSIM-001 Bảng 4"] --> R1
  D1 --> R2["Ràng buộc và giả định<br/>CR, AS"]
  R1 --> AD["Quyết định kiến trúc<br/>AD-01 đến AD-22"]
  R2 --> AD
  AD --> CH["Chương thiết kế<br/>band B đến band G"]
  CH --> TS["Tiêu chí nghiệm thu<br/>chương G.3"]
```

Theo Hình A4-1, không yêu cầu nào tự sinh ra: mỗi yêu cầu có một quyết định đứng sau. Các mục A.4.1 và A.4.2 liệt kê các quyết định đó; các mục còn lại liệt kê thứ chúng sinh ra. Nhóm D-1 đến D-7 đến từ báo cáo review REV-PSIM-001. Chúng không sinh yêu cầu mới; chúng chỉnh cách thiết kế và kế hoạch đáp ứng các yêu cầu đã có, nên không có dòng riêng trong Bảng A4-1.

### A.4.1 Các quyết định đầu vào Q1 đến Q12

Mục này ghi lại các quyết định của Anh và yêu cầu mà mỗi quyết định sinh ra. Tất cả các dòng mang nhãn **Anh đã chốt**; ngày và nguồn nằm ở decision log của file band-0.

Bảng A4-1 liệt kê Q1 đến Q12 cùng mười điểm X. Cách đọc: cột phải là mã yêu cầu hoặc ràng buộc được định nghĩa ở các mục sau.

**Bảng A4-1 – Quyết định đầu vào và yêu cầu sinh ra**

| ID | Giá trị đã chốt | Sinh ra |
|---|---|---|
| Q1 | Trực quan hoá và replay, không phải emulator | Phạm vi của cả hệ thống; AS-01 |
| Q2 | 5GS kể lại cùng 11 cases | FR-01 |
| Q3 | P1 + P2 + P3: 53 biến thể | FR-02, FR-03 |
| Q4 | Popup có cây IE, hex và cấu trúc theo spec | FR-05 |
| Q5 | Bước không có gói hiện "No packet" | FR-06 |
| Q6 | Tự nhận diện hai kiểu đầu vào | FR-07, FR-08, FR-09, FR-10 |
| Q7 | NAS null hoặc có key; SBI có TLS và key log | FR-12, FR-13 |
| Q8 | Trace đầu vào không ẩn danh | CR-03, QR-05 |
| Q9 | Trace 5G SA thật; thiếu thì dùng trace lab | FR-20 |
| Q10 | Thêm bảy miền nội dung và live capture | FR-16, FR-17 |
| Q11 | RRC_INACTIVE có màn hình riêng | FR-04 |
| Q12 | Áp dụng hai quy ước tài liệu | CR-05 |
| X-1 | Evidence Pack mặc định `pseudonymized` | FR-14, QR-05 |
| X-2 | Thêm trạng thái "Ciphered" | FR-06 |
| X-3 | Key NAS ở ba mức | FR-12 |
| X-4 | Story của bảy miền do tôi đề xuất, Anh duyệt | FR-16 |
| X-5 | Stack ở Bảng 3 của ASB-PSIM-001; chạy on-prem | CR-01, QR-07 |
| X-6 | AI qua MCP server stdio, từ R2 | FR-18 |
| X-7 | Giữ mã PSIM và hai Document ID | CR-05 |
| X-8 | Chọn model theo loại trace | FR-18, QR-05 |
| X-9 | Failure: reject và timeout của 11 cases | FR-10 |
| X-10 | Chưa làm panel AI trong Studio | Giới hạn của FR-18 |

Theo Bảng A4-1, Q6 và Q7 sinh ra nhiều yêu cầu nhất. Đó là lý do band C, phần xử lý trace, là band dài nhất.

### A.4.2 Các đề xuất đã duyệt từ Bảng 4 của RTA-PSIM-001 và điểm cần hoà giải

Anh đã đồng ý sáu đề xuất ở Bảng 4 của RTA-PSIM-001. Hai trong số đó khác với câu trả lời của Anh ở Bảng 3 của SOU-PSIM-001. Mục này ghi cách hai nguồn được hoà giải, sau khi Anh duyệt X-1 và X-2.

Bảng A4-2 đặt hai nguồn cạnh nhau. Cách đọc: cột cuối là giá trị có hiệu lực trong bộ tài liệu này.

**Bảng A4-2 – Hoà giải giữa hai nguồn quyết định**

| Chủ đề | Trả lời ở SOU-PSIM-001 | Đề xuất đã duyệt ở RTA-PSIM-001 | Giá trị có hiệu lực |
|---|---|---|---|
| Popup | Cây IE, hex và cấu trúc theo spec | Cây IE kèm số frame; hex là tuỳ chọn | Ba tab luôn có; số frame hiện ở đầu popup |
| Bước không có gói | Hiện "No packet" | Ghi "không có trong trace" hoặc "đã mã hoá" | Hai trạng thái: NO_PACKET và CIPHERED, theo X-2 |
| Cách chia trace | Tự nhận diện cả hai kiểu | Một trace nhỏ cho mỗi case; giải mã trước | Nhận cả hai kiểu; sau khi phát hiện, mỗi Procedure Instance có một Evidence Pack nhỏ, giải mã trước |
| NAS | Hỗ trợ null và có key | Không bật `null_decipher` mặc định; kiểm thuật toán trước | Xử lý theo từng message ở stage Decipher. `null_decipher` tắt cho 4G. Cho 5GS nó được bật, chỉ để Wireshark đọc NAS message container, kèm luật ở mục C.3.4 |
| Ẩn danh | Trace không ẩn danh | Ẩn danh trước khi trích xuất; không gửi định danh cho model bên ngoài | Trace đầu vào thô; Evidence Pack mặc định `pseudonymized`, theo X-1 |
| Trace 5G SA | Có trace thật; thiếu thì dùng trace lab | Flow free5GC là mẫu tham chiếu cho case 1 và 2 | Trace thật là nguồn chính; trace lab bù chỗ thiếu |

Theo Bảng A4-2, không còn mâu thuẫn nào giữa hai nguồn. Ở mỗi dòng, giá trị có hiệu lực giữ được ý của cả hai.

### A.4.3 Yêu cầu chức năng FR

Mục này liệt kê những gì hệ thống phải làm được. Mỗi yêu cầu có một tiêu chí kiểm ngắn; chương G.3 biến các tiêu chí này thành kiểm thử nghiệm thu.

Bảng A4-3 liệt kê hai mươi yêu cầu chức năng. Cách đọc: cột "Nguồn" là quyết định ở Bảng A4-1; cột cuối là điều quan sát được khi yêu cầu được đáp ứng.

**Bảng A4-3 – Yêu cầu chức năng**

| ID | Yêu cầu | Nguồn | Tiêu chí kiểm |
|---|---|---|---|
| FR-01 | Home hiện bản đồ hai thành phố với 11 cases, cho 4G và cho 5GS, có công tắc chuyển | Q2 | Bấm số case nào cũng mở được |
| FR-02 | Người dùng chọn được một trong 53 biến thể | Q3 | Mỗi biến thể có một deep link |
| FR-03 | Mỗi biến thể có ít nhất một màn hình sequence diagram | Q3 | Màn hình vẽ đủ lifeline và bước của scenario |
| FR-04 | Bốn biến thể RRC_INACTIVE có màn hình riêng | Q11 | 3c, 4c, 4d, 7b mở được từ Home |
| FR-05 | Popup có ba tab: Decoded, Hex và Spec | Q4 | Bấm một node của cây thì vùng byte được tô |
| FR-06 | Bước không có gói hiện "No packet"; bước có gói nhưng không đọc được hiện "Ciphered" | Q5, X-2 | Hai trạng thái nhìn khác nhau trên diagram |
| FR-07 | Hệ thống nhận PCAP và PCAPNG, kể cả nhiều file bắt ở nhiều điểm | Q6 | Một trace gộp có một hash duy nhất |
| FR-08 | Hệ thống tự nhận biết trace là "một PCAP mỗi case" hay "trace dài" | Q6 | Người tải trace không phải khai kiểu |
| FR-09 | Hệ thống gom message của cùng một UE qua mọi giao diện | Q6 | Một UE có một UE Timeline |
| FR-10 | Hệ thống tìm Procedure Instance, nhận ra biến thể và gán outcome | Q6, X-9 | Mỗi instance có biến thể, outcome và điểm tin cậy |
| FR-11 | Hệ thống gán bước vào frame; Reviewer sửa và duyệt được | RTA-T4 | Binding có người duyệt và thời điểm duyệt |
| FR-12 | NAS đọc được với EEA0 hoặc NEA0, và với EEA1 đến EEA3, NEA1 đến NEA3 khi có key ở một trong ba mức | Q7, X-3 | Message sau Security Mode hiện đủ cây IE |
| FR-13 | SBI đọc được khi có TLS và key log | Q7 | Lời gọi SBI hiện method, path và JSON |
| FR-14 | Kết quả được xuất bản thành Evidence Pack bất biến, có privacy profile | X-1 | Pack mặc định không chứa định danh thật |
| FR-15 | Studio cho phép tải trace, khai key, chọn instance, sửa binding, viết chú thích và xuất bản | Q6, Q7 | Một người làm trọn quy trình mà không dùng dòng lệnh |
| FR-16 | Bảy miền của Q10 thêm được bằng Extension Pack | Q10, X-4 | Thêm một miền không sửa mã lõi |
| FR-17 | Hệ thống bắt gói trực tiếp và hiện timeline gần thời gian thực | Q10 | Message mới hiện sau vài giây |
| FR-18 | AI client phân tích issue qua MCP server `psim mcp` | X-6, X-8, X-10 | Một phiên chẩn đoán chạy trọn bằng tool |
| FR-19 | Mọi màn hình và mọi bước có deep link ổn định | RTA-T4 | Dán link vào trình duyệt thì mở đúng bước |
| FR-20 | Có công thức tạo trace lab cho biến thể mà lab làm được | Q9 | Mỗi biến thể có một công thức ở Z.4, hoặc có lý do vì sao chưa có ở Bảng Z4-10 |

Theo Bảng A4-3, sáu yêu cầu FR-07 đến FR-12 thuộc về pipeline. Chúng không nhìn thấy trên giao diện, nhưng quyết định việc popup có dữ liệu hay không.

### A.4.4 Yêu cầu chất lượng QR: hiệu năng, bảo mật, khả năng tái lập, khả năng mở rộng

Mục này nêu các thuộc tính chất lượng. Các con số là mục tiêu đề xuất; R0 sẽ đo lại và chỉnh.

Bảng A4-4 liệt kê mười yêu cầu chất lượng. Cách đọc: cột "Mục tiêu" là thứ đo được; cột cuối là chương đáp ứng.

**Bảng A4-4 – Yêu cầu chất lượng**

| ID | Thuộc tính | Mục tiêu đề xuất | Chương |
|---|---|---|---|
| QR-01 | Thời gian mở popup | Dưới 300 ms ở phân vị 95, trong mạng nội bộ | B.7, E.4 |
| QR-02 | Thông lượng pipeline | Trace 1 GB qua Index pass trong 10 phút trên máy chủ 8 nhân | C.4.6 |
| QR-03 | Khả năng tái lập | Cùng trace và cùng Decode Manifest cho ra Evidence Pack giống nhau từng byte | C.1.3, C.1.4 |
| QR-04 | Bảo mật | Mọi thao tác trên trace và key cần vai trò phù hợp và có audit log | G.1 |
| QR-05 | Riêng tư | Định danh thuê bao không rời Trace Vault, trừ khi pack ở chế độ `raw` | C.9 |
| QR-06 | Khả năng mở rộng | Thêm một giao thức hoặc một miền chỉ bằng file cấu hình và nội dung | C.5, F.1 |
| QR-07 | Vận hành | Chạy đủ trên một máy chủ on-prem cho R0 đến R2 | G.2 |
| QR-08 | Truy vết spec | Mỗi bước dạng message dẫn tới một clause của spec | D.1.6, D.6.4 |
| QR-09 | Accessibility | Diagram dùng được bằng bàn phím; trạng thái không chỉ phân biệt bằng màu | E.1.5, E.3.6 |
| QR-10 | An toàn khi nâng cấp | Đổi bản Wireshark phải qua kiểm thử hồi quy trên golden trace | B.6.6, G.3.2 |

Theo Bảng A4-4, QR-03 và QR-10 đi thành cặp. Kết quả chỉ tái lập được khi bản Wireshark được pin, và việc đổi bản pin phải có kiểm thử.

### A.4.5 Ràng buộc: pháp lý, licence, hạ tầng, dữ liệu

Ràng buộc là thứ kiến trúc không được chọn. Mục này liệt kê chúng để các chương sau không phải lập luận lại.

Bảng A4-5 liệt kê sáu ràng buộc. Cách đọc: cột cuối là hệ quả trực tiếp lên thiết kế.

**Bảng A4-5 – Ràng buộc**

| ID | Ràng buộc | Nguồn | Hệ quả |
|---|---|---|---|
| CR-01 | Hệ thống chạy on-prem; pipeline không có đường ra internet | X-5, Q8 | Mọi phụ thuộc phải cài được ngoại tuyến |
| CR-02 | Wireshark và CryptoMobile theo GPL | Licence của third party | Hai thành phần này chạy ở tiến trình riêng |
| CR-03 | Trace đầu vào chứa định danh thuê bao thật | Q8 | Cần Trace Vault, phân quyền và privacy profile |
| CR-04 | Spec của 3GPP và tài liệu của Netmanias có bản quyền | Luật bản quyền | Nội dung được soạn lại và dẫn nguồn; không chép |
| CR-05 | Tài liệu dự án theo PROP-FM-001 và Long Document Structuring Method | Q12, X-7 | Cấu trúc của bộ tài liệu này |
| CR-06 | Dissector của Wireshark có thể chậm hơn Release 19 | Dữ kiện ở SOU-PSIM-001 Mục 7 | Popup phải hiện được field chưa giải mã ở dạng byte |

Theo Bảng A4-5, CR-02 và CR-03 định hình ranh giới giữa các tiến trình và giữa các kho dữ liệu. Về CR-02 và CR-04, tôi không phải luật sư; đây là cách bố trí kỹ thuật, và cần pháp chế của Anh xác nhận.

### A.4.6 Giả định và điểm mở

Giả định là điều tôi coi là đúng để viết thiết kế, nhưng chưa được kiểm trên dữ liệu của Anh. Nếu một giả định sai, chương phụ thuộc vào nó phải được xem lại.

Bảng A4-6 liệt kê các giả định. Cách đọc: cột cuối là chương bị ảnh hưởng nếu giả định sai.

**Bảng A4-6 – Giả định**

| ID | Giả định | Nếu sai thì ảnh hưởng |
|---|---|---|
| AS-01 | Mọi message đều đến từ trace; hệ thống không sinh signalling | Toàn bộ kiến trúc |
| AS-02 | Trace lõi có ít nhất S1-MME cho 4G và N2 cho 5GS | C.6, C.7 |
| AS-03 | Trace SBI dùng để giải mã được bắt từ đầu kết nối TLS | C.3.6, C.3.7 |
| AS-04 | Key NAS được cung cấp ở một trong ba mức của X-3 | C.3.3, C.3.4 |
| AS-05 | Story gốc chỉ có một PLMN; hai PLMN chỉ xuất hiện ở miền roaming | D.2, F.3 |
| AS-06 | Người dùng là kỹ sư và học viên nội bộ, số lượng nhỏ | G.2.3 |
| AS-07 | Một trace dài có dung lượng tới vài chục GB | C.2.5, C.4.6 |
| AS-08 | Đồng hồ của các điểm bắt lệch nhau không quá vài giây, và độ lệch là hằng số trong một trace | C.2.2 |
| AS-09 | RRC trên Uu không có trong trace lõi | A.5.6, D.3, D.4 |

Theo Bảng A4-6, AS-03 và AS-04 là hai giả định rủi ro nhất, vì chúng phụ thuộc cách trace đã được bắt. Điểm mở và rủi ro tương ứng được theo dõi ở chương G.5.

### A.4.7 Ma trận truy vết từ yêu cầu sang chương

Mục này cho biết mỗi yêu cầu được đáp ứng ở đâu. Người duyệt dùng nó để kiểm rằng không yêu cầu nào bị bỏ sót.

Bảng A4-7 nối từng yêu cầu chức năng với quyết định kiến trúc và chương thiết kế. Cách đọc: cột giữa là mã AD ở chương B.1; cột cuối là chương thiết kế chính.

**Bảng A4-7 – Truy vết từ yêu cầu chức năng sang chương**

| Yêu cầu | Quyết định kiến trúc | Chương thiết kế chính |
|---|---|---|
| FR-01, FR-02 | AD-01, AD-11 | D.2, E.2 |
| FR-03, FR-04 | AD-01, AD-11 | D.1, D.3, D.4, E.3 |
| FR-05 | AD-04, AD-10 | C.4, D.5, E.4 |
| FR-06 | AD-09 | B.5.3, C.8.3, E.4.6 |
| FR-07, FR-08 | AD-02, AD-03 | C.1, C.2, C.7.6 |
| FR-09 | AD-07 | C.5, C.6 |
| FR-10 | AD-08 | C.7, Z.3 |
| FR-11 | AD-08, AD-09 | C.8, E.5 |
| FR-12 | AD-05 | C.3.2 đến C.3.5 |
| FR-13 | AD-06 | C.3.6, C.3.7 |
| FR-14 | AD-03, AD-12, AD-13 | C.8.6, C.9 |
| FR-15 | AD-12 | E.5 |
| FR-16 | AD-15 | band F |
| FR-17 | AD-16 | C.10, E.6 |
| FR-18 | AD-17, AD-18 | C.11, E.7 |
| FR-19 | AD-12 | B.7.5, E.1.2 |
| FR-20 | — | Z.4 |

Theo Bảng A4-7, mỗi yêu cầu chức năng có ít nhất một chương thiết kế. Yêu cầu chất lượng đã có cột "Chương" ở Bảng A4-4, nên không lặp lại ở đây.

Tóm lại, chương A.4 đặt ra hai mươi yêu cầu chức năng, mười yêu cầu chất lượng, sáu ràng buộc và chín giả định. Chương A.5 mô tả phần nội dung mà các yêu cầu FR-01 đến FR-04 nói tới: 53 biến thể.
