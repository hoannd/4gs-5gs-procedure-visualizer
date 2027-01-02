# Giải pháp kiến trúc chi tiết — Nguyên tắc và quyết định kiến trúc

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Nguyên tắc và quyết định kiến trúc |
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
| Part | 5 of 50 |
| Sections In This Part | §B.1.1 đến §B.1.4 |
| Depends On | A04 |
| Creation Order | 4 of 50 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của part | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Thêm AD-19 đến AD-22 vào Bảng B1-2 và Hình B1-1 | D-2: K-01 đến K-05 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản khi phê duyệt; nội dung part này không đổi | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | QD-1 đến QD-13 | Platform Architect (Hoan) |
| 1.2 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.3 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-005 | Platform Architect (Hoan) |
| 1.4 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-004 | Platform Architect (Hoan) |
| 1.5 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-007 | Platform Architect (Hoan) |
| 1.6 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-006 | Platform Architect (Hoan) |
| 1.7 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-002 | Platform Architect (Hoan) |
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
| 1.19 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | K-07, K-09, K-10 | Platform Architect (Hoan) |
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
## B.1 Nguyên tắc và quyết định kiến trúc

Chương này ghi lại các quyết định định hình toàn bộ hệ thống, cùng lý do của chúng. Người đọc các band sau sẽ gặp lại các mã `N` và `AD` ở đây mỗi khi một thiết kế chi tiết cần được giải thích.

Mọi nội dung trong chương là **Đề xuất — chờ duyệt**, trừ những dòng dẫn trực tiếp một quyết định của Anh. Bản 0.2 thêm bốn quyết định, từ AD-19 tới AD-22. Hướng của cả bốn **Anh đã chốt** ở quyết định D-2; cách làm cụ thể là đề xuất.

### B.1.1 Nguyên tắc kiến trúc N1 đến N5

Nguyên tắc là điều không đổi khi chi tiết thay đổi. Năm nguyên tắc dưới đây đã có trong ASB-PSIM-001; mục này nêu thêm lý do và hệ quả của từng nguyên tắc.

Bảng B1-1 liệt kê năm nguyên tắc. Cách đọc: cột "Vì sao" là lý do; cột cuối là điều nguyên tắc cấm.

**Bảng B1-1 – Năm nguyên tắc kiến trúc**

| Mã | Nguyên tắc | Vì sao | Điều bị cấm |
|---|---|---|---|
| N1 | Diagram là nội dung, trace là bằng chứng | Nhiều bước không bao giờ có gói: RRC, timer, hành động cục bộ. Diagram chạy theo trace sẽ thiếu các bước này | Sinh diagram từ trace |
| N2 | Giải mã một lần ở server | Key phải ở server; trace có thể rất lớn; kết quả phải giống nhau cho mọi người xem | Giải mã trong trình duyệt, hoặc giải mã lại mỗi lần mở popup |
| N3 | Tái lập được | Người review cần biết một cây IE được sinh bằng bản Wireshark nào, với preference nào | Giải mã mà không ghi Decode Manifest |
| N4 | Máy đề xuất, người duyệt | Phát hiện và binding trên trace thật có sai số; chú thích của AI cũng vậy | Xuất bản kết quả chưa có người duyệt |
| N5 | Lõi không biết giao thức | Anh đã đưa bảy miền mở rộng vào phạm vi ở Q10; mỗi miền thêm giao thức mới | Viết tên giao thức vào mã của lõi |

Theo Bảng B1-1, N1 và N4 nói về vai trò của con người: người soạn quyết định diagram, người duyệt quyết định bằng chứng. N2, N3 và N5 nói về cách máy làm việc.

Hình B1-1 nối năm nguyên tắc với các quyết định kiến trúc ở mục B.1.2. Cách đọc: mỗi mũi tên nghĩa là "dẫn tới".

**Hình B1-1 – Từ nguyên tắc tới quyết định kiến trúc**

```mermaid
flowchart LR
  N1["N1 Diagram là nội dung"] --> A1["AD-01 AD-09 AD-11"]
  N2["N2 Giải mã một lần ở server"] --> A2["AD-02 AD-03 AD-04 AD-05 AD-06 AD-12"]
  N3["N3 Tái lập được"] --> A3["AD-02 AD-03 AD-13 AD-19 AD-20 AD-21"]
  N4["N4 Máy đề xuất, người duyệt"] --> A4["AD-07 AD-08 AD-17"]
  N5["N5 Lõi không biết giao thức"] --> A5["AD-10 AD-14 AD-15 AD-16 AD-22"]
  A4 --> A6["AD-18 chọn model theo loại trace"]
```

Theo Hình B1-1, N2 và N3 sinh ra nhiều quyết định nhất. Điều này phản ánh thực tế: phần khó của dự án là giải mã trace cho đúng và cho ra cùng một kết quả ở mọi lần chạy, không phải vẽ diagram.

### B.1.2 Sổ quyết định kiến trúc, từ AD-01: bối cảnh, lựa chọn, hệ quả

Mục này là sổ quyết định của bộ tài liệu. Mỗi quyết định có bối cảnh, lựa chọn và hệ quả. Chương chi tiết của mỗi quyết định được ghi ở cột cuối.

Bảng B1-2 liệt kê hai mươi hai quyết định. Cách đọc: cột "Bối cảnh" là vấn đề cần giải; cột "Hệ quả" là điều hệ thống phải chấp nhận khi chọn như vậy.

**Bảng B1-2 – Sổ quyết định kiến trúc**

| Mã | Bối cảnh | Lựa chọn | Hệ quả | Chương |
|---|---|---|---|---|
| AD-01 | Diagram cần cả bước không có gói | Diagram soạn sẵn trong Scenario Pack; trace chỉ gắn vào từng bước | Cần một bước binding giữa hai dòng dữ liệu | D.1, C.8 |
| AD-02 | Kết quả giải mã phụ thuộc bản Wireshark | Wireshark chạy ở server, pin một bản trong container | Nâng bản phải qua kiểm thử hồi quy | C.4.1, B.6.6 |
| AD-03 | Popup phải mở nhanh và giống nhau cho mọi người | Giải mã một lần; kết quả là Evidence Pack bất biến | Đổi scenario hoặc đổi bản pin thì phải sinh pack mới | C.8.6 |
| AD-04 | Trace dài có hàng triệu frame, nhưng popup chỉ cần vài trăm frame | Hai lượt: Index pass bằng tshark cho mọi frame; Detail pass bằng sharkd cho frame đã bind | Hai cách gọi Wireshark phải dùng cùng một profile | C.4.3, C.4.4 |
| AD-05 | Wireshark không giải mã được ciphering của NAS | Công cụ riêng `nas-decipher` xử lý từng message và ghi vào PCAPNG dẫn xuất | Cần key theo X-3; cần kho key | C.3.2 đến C.3.5 |
| AD-06 | SBI có thể chạy TLS | Giải mã bằng key log; không đặt proxy ở giữa | Trace bắt giữa chừng kết nối không đọc được | C.3.6, C.3.7 |
| AD-07 | Một trace thật chứa nhiều UE trên nhiều giao diện | Dựng identity graph theo thời gian cho từng UE | Sai một luật liên kết sẽ gộp nhầm hai UE; cần kiểm thử kỹ | C.6 |
| AD-08 | Phải nhận ra 53 biến thể và các kết cục lỗi | Signature khai báo bằng YAML; bộ so khớp dùng chung | Người soạn signature cần hiểu cả spec lẫn field của Wireshark | C.7, Z.3 |
| AD-09 | Bước có thể có một gói, nhiều gói, không có gói, hoặc gói không đọc được | Bốn trạng thái binding, kèm cờ chất lượng giải mã | Giao diện phải vẽ bốn kiểu khác nhau | B.5.3, C.8.3 |
| AD-10 | Popup cần cấu trúc theo spec, theo Q4 | Message Spec Catalog sinh từ bảng IE của NAS, module ASN.1 và OpenAPI | Catalog có release baseline riêng, có thể lệch với dissector | D.5 |
| AD-11 | Màn hình Scenario cần tương tác và trang trí theo trạng thái | Renderer sequence diagram tự viết bằng SVG trong React | Đây là phần frontend tốn công nhất | E.3 |
| AD-12 | Người xem nhiều, người ghi ít | Viewer đọc file tĩnh; chỉ Studio cần backend | Xuất bản là một bước tường minh | B.7.4, E.1.6 |
| AD-13 | Trace chứa định danh thật; Anh đã chốt X-1 | Mỗi Evidence Pack có privacy profile; mặc định `pseudonymized` | Tab Hex phải che byte theo vùng của field | C.9 |
| AD-14 | Cần ít thành phần phải vận hành | Backend Python theo hexagonal architecture; PostgreSQL là dịch vụ có trạng thái duy nhất, gánh cả job queue | Thông lượng queue bị giới hạn; đủ cho quy mô này | B.4, B.6 |
| AD-15 | Bảy miền của Q10 thêm giao thức và story | Extension Pack: adapter, signature, scenario và spec entry là dữ liệu | Lõi phải giữ được tính tổng quát | F.1 |
| AD-16 | Live capture đòi xử lý theo từng đoạn | Mọi stage chạy được tăng dần trên một cửa sổ frame | Tương quan phải giữ trạng thái giữa các đoạn | C.10 |
| AD-17 | Anh đã chốt việc nối AI ở X-6 | MCP server stdio `psim mcp`; ứng dụng không gọi model; sai lệch do ứng dụng tính | Cần deviation engine và privacy gate | C.11, E.7 |
| AD-18 | Tool result có thể rời mạng nội bộ; Anh đã chốt X-8 | Chọn model theo loại trace: trace mạng thật dùng model cục bộ | Cần gắn nhãn loại trace ngay khi ingest | E.7.6 |
| AD-19 | Công cụ gộp ghi tên hệ điều hành và phiên bản của nó vào file, nên hash của file đổi theo máy | `trace_id` là hash của dãy gói tin, không phải hash của file; thứ tự gộp cố định | Phải đọc lại cả file sau khi gộp để tính hash; hash của file được giữ riêng để kiểm file còn nguyên | B.5.6, C.2.2 |
| AD-20 | Decode Manifest vừa là đầu vào vừa chứa kết quả, và chứa chính mã của nó | `manifest_id` là hash của khối `inputs`; kết quả nằm ở `decode-report.json`; mỗi nhóm cấu hình có mã hash riêng | Có ba file thay cho một; người đọc phải biết file nào là đầu vào | B.5.6, C.1.4 |
| AD-21 | Chạy lại Correlate hoặc Detect ghi đè kết quả cũ, và mã đếm `pi-42` có ở mọi trace | Mỗi lần chạy có `correlation_rev` hoặc `detection_rev`; `ue_id` và `instance_id` mang mã đó nên duy nhất trong cả hệ thống | Mã dài hơn; cần dọn các lần chạy cũ | B.5.2, B.5.4, C.6.6, C.7.7 |
| AD-22 | Nhiều file YAML do người soạn chưa có lược đồ, nên hai người viết hai kiểu | Mọi loại file mà một stage hoặc lệnh build đọc đều có JSON Schema ở Phụ lục Z.2; ví dụ trong tài liệu là phép thử của lược đồ | Phụ lục Z.2 dài hơn; đổi cú pháp phải đổi lược đồ trước | Z.2 |

Theo Bảng B1-2, có ba quyết định kéo theo nhiều việc nhất: AD-04, AD-05 và AD-07. Ba chương tương ứng, C.4, C.3 và C.6, cũng là nơi cần Anh review kỹ nhất trong band C.

Ba quyết định cần giải thích thêm, vì chúng khác với thói quen thông thường.

**Về AD-04.** Cách đơn giản nhất là xuất toàn bộ trace thành JSON một lần. Cách đó không dùng được với trace dài: cây đầy đủ của một frame SBI có thể tới hàng chục kilobyte, nên một triệu frame cho ra hàng chục gigabyte. Hai lượt giải quyết việc này. Index pass chỉ lấy vài chục field mỗi frame. Detail pass lấy cây đầy đủ, nhưng chỉ cho frame đã được bind vào một bước.

**Về AD-12.** Viewer không gọi API khi xem. Nó tải file JSON đã xuất bản, giống một trang static. Hệ quả tốt là Viewer không cần quyền truy cập trace hay key, nên bề mặt tấn công nhỏ. Hệ quả phải chấp nhận là dữ liệu mới chỉ xuất hiện sau khi có người bấm xuất bản.

**Về AD-21.** Có hai cách làm cho mã của instance duy nhất. Cách thứ nhất là ghép `manifest_id` vào mã. Cách đó không đủ: hai lần phát hiện trên cùng một manifest, với hai bộ signature, vẫn cho hai instance khác nhau mang cùng một mã. Cách được chọn ghép `detection_rev`. Mã này đã chứa `manifest_id` ở trong chuỗi băm, nên hai manifest khác nhau luôn cho hai mã khác nhau. AD-21 áp cùng cách cho `ue_id`, vì chạy lại Correlate cũng ghi đè theo đúng kiểu đó.

### B.1.3 Phương án đã xem xét và loại: diagram chạy theo trace, giải mã trong trình duyệt, giải mã theo yêu cầu, vẽ bằng Mermaid hoặc PlantUML

Một quyết định chỉ rõ ràng khi biết nó đã thắng phương án nào. Mục này ghi bốn phương án tôi đã cân nhắc và loại.

Bảng B1-3 liệt kê bốn phương án. Cách đọc: cột "Ưu điểm" là lý do phương án đáng xét; cột "Lý do loại" dẫn về một nguyên tắc hoặc một yêu cầu.

**Bảng B1-3 – Phương án đã loại**

| Phương án | Ưu điểm | Lý do loại | Vi phạm |
|---|---|---|---|
| Diagram chạy theo trace, như VisualEther | Không cần soạn nội dung; luôn khớp với trace | Bước không có gói thì không được vẽ; diagram thay đổi theo từng trace; không dạy được flow chuẩn | N1, FR-06 |
| Giải mã trong trình duyệt bằng Wiregasm | Không cần backend giải mã | Key phải gửi xuống trình duyệt; trace lớn không tải nổi; Wiregasm chỉ cài một phần API của sharkd | N2, QR-04 |
| Giải mã theo yêu cầu: mở popup thì gọi sharkd | Không cần lưu kết quả | Thời gian mở popup phụ thuộc kích thước trace; Viewer phải có quyền đọc trace; kết quả đổi khi đổi bản Wireshark | N2, N3, QR-01 |
| Vẽ màn hình Scenario bằng Mermaid hoặc PlantUML | Có sẵn; cú pháp quen thuộc | Không có badge trạng thái, dải bearer, ẩn hiện lifeline; khó gắn deep link và trạng thái binding vào từng message | FR-03, FR-06, FR-19 |

Theo Bảng B1-3, cả bốn phương án đều rẻ hơn lúc đầu và đắt hơn về sau. Riêng Mermaid vẫn được dùng trong tài liệu của dự án; nó chỉ không được dùng để vẽ màn hình Scenario của ứng dụng.

Một phương án thứ năm không bị loại hẳn: Wiregasm cho một bản Viewer ngoại tuyến, dùng với trace lab không có key. Phương án này nằm ngoài R0 đến R5.

### B.1.4 Đánh đổi và nợ kỹ thuật được chấp nhận

Mọi kiến trúc đều trả giá ở đâu đó. Mục này nêu rõ những chỗ thiết kế chấp nhận yếu hơn, để không ai coi đó là sơ sót.

Bảng B1-4 liệt kê các đánh đổi. Cách đọc: cột "Điều kiện xem lại" cho biết khi nào quyết định cần được mở lại.

**Bảng B1-4 – Đánh đổi và nợ kỹ thuật được chấp nhận**

| Đánh đổi | Được gì | Mất gì | Điều kiện xem lại |
|---|---|---|---|
| Một máy chủ, PostgreSQL gánh cả queue | Vận hành đơn giản | Không mở rộng ngang; một điểm lỗi | Khi nhiều nhóm cùng tải trace, hoặc khi live capture chạy liên tục |
| Evidence Pack bất biến | Tái lập được; Viewer đơn giản | Tốn dung lượng; sửa nhỏ cũng phải sinh pack mới | Khi dung lượng Evidence Store vượt ngưỡng ở G.2.3 |
| Signature viết tay cho từng biến thể | Kiểm soát được; đọc được | Tốn công soạn; phải cập nhật khi spec đổi | Khi số biến thể vượt xa 53 |
| Renderer tự viết | Đáp ứng đủ yêu cầu giao diện | Phải tự bảo trì thuật toán layout | Khi có thư viện đáp ứng được Bảng B1-3 |
| Spec Catalog tách khỏi dissector | Tab Spec không phụ thuộc Wireshark | Hai nguồn có thể lệch release | Xem quy tắc ghép ở D.5.7 |
| AI chỉ qua MCP, không có panel trong Studio | Ứng dụng không giữ API key của model | Người dùng cần một AI client riêng | Khi Anh mở lại X-10 |
| Pseudonymize ở lớp dẫn xuất, không ở PCAP | Giải mã vẫn dùng được định danh thật | Trace Vault vẫn chứa dữ liệu nhạy cảm | Không xem lại; đây là hệ quả của CR-03 |

Theo Bảng B1-4, phần lớn nợ kỹ thuật đến từ lựa chọn "đơn giản trước". Lựa chọn này phù hợp với giả định AS-06: người dùng là nhóm nội bộ, số lượng nhỏ.

Tóm lại, chương B.1 đặt năm nguyên tắc, hai mươi hai quyết định, bốn phương án đã loại và bảy đánh đổi. Chương B.2 và B.3 cho thấy các quyết định này tạo thành những thành phần nào.
