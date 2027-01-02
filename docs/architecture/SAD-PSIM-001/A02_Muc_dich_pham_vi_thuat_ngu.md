# Giải pháp kiến trúc chi tiết — Mục đích, phạm vi, thuật ngữ

## Document Control

| Field                 | Value                                                                                                |
| --------------------- | ---------------------------------------------------------------------------------------------------- |
| Document ID           | SAD-PSIM-001                                                                                         |
| Document Class        | Design                                                                                               |
| Title                 | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Mục đích, phạm vi, thuật ngữ |
| Version               | 1.30                                                                                                  |
| Status                | Approved                                                                                                |
| Date                  | 2027-01-02                                                                                           |
| Classification        | Public                                                                                               |
| Phase                 | — *(chưa xác định; dự án chưa có mô hình phase)*                                                     |
| Abstraction Level     | — *(chưa xác định; dự án chưa có khung abstraction level)*                                           |
| Owner                 | Platform Architect (Hoan)                                                                            |
| Prepared By           | Author Agent (Claude)                                                                                |
| Approver              | Platform Architect (Hoan)                                                                            |
| Writing Convention    | Tiếng Việt kỹ thuật, câu ngắn; thuật ngữ 3GPP và tên công cụ giữ nguyên tiếng Anh                    |
| Naming Convention     | Long Document Structuring Method v0.1; quy tắc tên file ở `00_Khung_quan_tri.md`                     |
| Revision Method       | patch-don't-rewrite                                                                                  |
| Part                  | 2 of 50                                                                                              |
| Sections In This Part | §A.2.1 đến §A.3.4                                                                                    |
| Depends On            | — *(part nền)*                                                                                       |
| Creation Order        | 1 of 50                                                                                              |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của part | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Thêm thuật ngữ Decode Report, Correlation Run, Detection Run; sửa Decode Manifest; dải mã AD và D | D-2 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | Mục A.2.4: nêu cách đọc nhãn "Đề xuất — chờ duyệt" sau khi cả bộ được duyệt | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | QD-1 đến QD-13 | Platform Architect (Hoan) |
| 1.2 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.3 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-005 | Platform Architect (Hoan) |
| 1.4 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-004 | Platform Architect (Hoan) |
| 1.5 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-007 | Platform Architect (Hoan) |
| 1.6 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-006 | Platform Architect (Hoan) |
| 1.7 | 2026-12-28 | Author Agent (Claude) | Bảng A3-3: cách dùng `null_decipher` khác nhau giữa 4G và 5GS | ADR-PSIM-002 | Platform Architect (Hoan) |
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
## A.2 Mục đích, phạm vi và cách đọc

Chương này cho người đọc biết bộ tài liệu dùng để làm gì, bao phủ những gì, và nên đọc theo đường nào. Mọi chương sau dựa vào các quy ước đặt ra ở đây.

### A.2.1 Mục đích và người đọc

SAD-PSIM-001 mô tả giải pháp kiến trúc chi tiết của hệ thống "4G EPS and 5GS Procedures Visualizer", gọi tắt là PSIM. Hệ thống kể lại hành trình của một UE qua 11 cases bằng sequence diagram, cho cả 4G EPS và 5GS. Khi người dùng bấm vào một message, popup hiện nội dung gói tin thật lấy từ trace.

Mục đích của bộ tài liệu là đủ chi tiết để một nhóm kỹ sư bắt đầu implement mà không phải hỏi lại về kiến trúc. Bộ tài liệu chỉ rõ technology stack, third party, mô hình dữ liệu, hợp đồng giữa các thành phần, và thuật toán của các stage khó.

Bảng A2-1 liệt kê năm nhóm người đọc và phần họ nên đọc trước. Cách đọc: cột giữa là câu hỏi nhóm đó cần trả lời, cột phải là các band nên mở đầu tiên.

**Bảng A2-1 – Người đọc và đường đọc đề xuất**

| Người đọc | Câu hỏi chính | Đọc trước |
|---|---|---|
| Owner và người duyệt | Giải pháp có đáp ứng các quyết định đã chốt không? | A.1, A.4, B.1, G.4, G.5 |
| Kỹ sư backend | Pipeline xử lý trace làm việc thế nào? | B.3 đến B.7, band C, Z.1, Z.2 |
| Kỹ sư frontend | Giao diện đọc dữ liệu gì và vẽ ra sao? | B.5, B.7, band E, Z.2 |
| Người soạn nội dung | Một scenario được viết và kiểm thế nào? | A.5, band D, Z.3 |
| Người vận hành và bảo mật | Hệ thống chạy ở đâu, ai được thấy gì? | C.9, G.1, G.2, G.3 |

Theo Bảng A2-1, không nhóm nào phải đọc cả 50 part. Band A và band B là phần chung; các band còn lại đọc theo vai trò.

Hình A2-1 vẽ tám band và quan hệ giữa chúng. Cách đọc: mũi tên đi từ band cần đọc trước tới band dựa vào nó.

**Hình A2-1 – Tám band của bộ tài liệu và thứ tự đọc**

```mermaid
flowchart LR
  A["Band A<br/>Tổng quan và yêu cầu"] --> B["Band B<br/>Kiến trúc hệ thống"]
  B --> C["Band C<br/>Evidence plane"]
  B --> D["Band D<br/>Content plane"]
  B --> E["Band E<br/>Presentation plane"]
  C --> E
  D --> E
  C --> F["Band F<br/>Phạm vi mở rộng"]
  D --> F
  E --> G["Band G<br/>Chuyển giao và vận hành"]
  F --> G
  G --> Z["Band Z<br/>Phụ lục tra cứu"]
```

Theo Hình A2-1, band B là điểm rẽ. Sau band B, ba band C, D và E có thể đọc độc lập, tuỳ vai trò của người đọc.

### A.2.2 Phạm vi trong và ngoài tài liệu

Mục này vạch ranh giới của bộ tài liệu, để người đọc không tìm ở đây thứ nằm ở nơi khác.

Bảng A2-2 chia nội dung thành hai phía. Cách đọc: cột trái là thứ bộ tài liệu này mô tả; cột phải là thứ thuộc về sản phẩm khác của dự án.

**Bảng A2-2 – Phạm vi của bộ tài liệu**

| Trong SAD-PSIM-001 | Ngoài SAD-PSIM-001 |
|---|---|
| Kiến trúc, thành phần, luồng dữ liệu | Mã nguồn của hệ thống |
| Mô hình dữ liệu, JSON Schema, hợp đồng API | File YAML đầy đủ từng bước của 53 biến thể |
| Thuật toán của pipeline: giải mã, tương quan, phát hiện, binding | Trace thật và key của nhà mạng |
| Một phiếu đặc tả cho mỗi biến thể | Văn bản và hình gốc của Netmanias |
| Khung và story đề xuất cho bảy miền mở rộng | Scenario chi tiết của bảy miền mở rộng |
| Bảo mật, triển khai, kiểm thử, lộ trình | Kế hoạch nhân sự và ngân sách |

Theo Bảng A2-2, bộ tài liệu dừng ở mức thiết kế. Nội dung từng bước của mỗi scenario là sản phẩm của giai đoạn implement, soạn theo mô hình ở chương D.1.

Hai giới hạn cần nói rõ. Thứ nhất, tôi chưa chạy công cụ nào trên trace của Anh. Thứ hai, môi trường soạn thảo dùng tshark 4.2.2, trong khi bản pin là 4.6.11, theo quyết định D-4. Mọi tên field và tham số dòng lệnh cần chạy lại trên bản pin trước khi dùng.

### A.2.3 Quan hệ với SOU-PSIM-001, RTA-PSIM-001 và ASB-PSIM-001

Bộ tài liệu này là tài liệu thứ tư của dự án. Mục này cho biết mỗi tài liệu trước góp gì.

Hình A2-2 vẽ dòng chảy từ ba tài liệu trước vào SAD-PSIM-001. Cách đọc: nhãn trên mũi tên là thứ được chuyển giao.

**Hình A2-2 – Bốn tài liệu của dự án và thứ được chuyển giao**

```mermaid
flowchart LR
  SOU["SOU-PSIM-001 v0.3<br/>Tóm lược hiểu biết"] -->|"Q1 đến Q12 và 53 biến thể"| ASB["ASB-PSIM-001 v0.2<br/>Tóm tắt giải pháp"]
  RTA["RTA-PSIM-001 v0.2<br/>Phân tích VisualEther"] -->|"sáu đề xuất ở Bảng 4"| ASB
  ASB -->|"mục lục, kế hoạch part, X-1 đến X-10"| SAD["SAD-PSIM-001 v0.2<br/>Giải pháp chi tiết"]
  SOU -->|"ánh xạ 4G sang 5GS"| SAD
  RTA -->|"khoá session và mô hình outcome"| SAD
```

Theo Hình A2-2, SAD-PSIM-001 không lặp lại lập luận của ba tài liệu trước. Nó nhận các quyết định đã chốt và viết thiết kế trên đó. Khi cần lý do của một quyết định, người đọc quay về tài liệu nguồn:

- **SOU-PSIM-001** giữ story 11 cases, bản ánh xạ sang 5GS, và danh sách 53 biến thể ở Phụ lục B.
- **RTA-PSIM-001** giữ bài học từ VisualEther: hai lớp dữ liệu, khoá bằng số frame, và giới hạn của AI.
- **ASB-PSIM-001** giữ bản tóm tắt kiến trúc, mục lục đã duyệt, và giải pháp AI qua MCP ở Phụ lục M.

### A.2.4 Nhãn bằng chứng và quy tắc propose-then-lock

Dự án theo quy tắc propose-then-lock: không nội dung nào được coi là đã chốt cho tới khi Anh duyệt rõ ràng. Mục này cho biết cách nhận ra phần đã chốt.

Mỗi phát biểu mang một trong ba nhãn:

- **Anh đã chốt.** Quyết định của Owner, có một dòng trong decision log của file band-0. Ví dụ: Q1 đến Q12, X-1 đến X-10, D-1 đến D-7.
- **Đã kiểm.** Tôi đã chạy thử trong môi trường soạn thảo, hoặc đã đối chiếu nguồn công khai. Nhãn này nói về sự thật kỹ thuật, không nói về việc Anh đã duyệt.
- **Đề xuất — chờ duyệt.** Thiết kế hoặc suy luận của tôi. Đây là nhãn mặc định: đoạn nào không ghi nhãn thì mang nhãn này.

**Cách đọc từ bản 1.0.** Anh đã duyệt toàn bộ nội dung ngày 2026-12-25. Vì vậy, nhãn "Đề xuất — chờ duyệt" trong thân 50 part đọc là "đề xuất, đã duyệt ngày 2026-12-25". Tôi giữ nguyên chữ của nhãn, để người đọc còn thấy điều gì đến từ thiết kế của tôi và điều gì đến từ quyết định của Anh. Có ba ngoại lệ, vẫn mở cho tới khi được đóng riêng: các quyết định PD ở Bảng G5-3, các điểm mở OP ở Bảng G5-2, và nội dung 3GPP của từng biến thể, là thứ phải qua lần duyệt của mục D.6.1.

Hệ quả thực tế: toàn bộ 50 part ở trạng thái Approved. Khi Anh sửa một điểm, tôi patch đúng chỗ đó và thêm một dòng vào Revision History, theo cách patch-don't-rewrite.

### A.2.5 Quy ước đánh số bảng, hình, yêu cầu và quyết định

Mục này cố định cách đánh số, để tham chiếu chéo giữa 50 file không bị gãy.

Bảng A2-3 liệt kê các loại định danh. Cách đọc: cột giữa là dạng viết kèm ví dụ, cột phải là chương định nghĩa loại đó.

**Bảng A2-3 – Các loại định danh và nơi định nghĩa**

| Loại | Dạng viết | Nơi định nghĩa |
|---|---|---|
| Bảng và hình | `Bảng C4-2`, `Hình C4-1`: mã chương, rồi số chạy trong chương | File band-0, ID registry |
| Yêu cầu chức năng | `FR-01` đến `FR-20` | A.4.3 |
| Yêu cầu chất lượng | `QR-01` đến `QR-10` | A.4.4 |
| Ràng buộc và giả định | `CR-01` đến `CR-06`; `AS-01` trở đi | A.4.5, A.4.6 |
| Nguyên tắc kiến trúc | `N1` đến `N5` | B.1.1 |
| Quyết định kiến trúc | `AD-01` đến `AD-22` | B.1.2 |
| Quyết định của Owner | `Q1` đến `Q12`; `X-1` đến `X-10`; `D-1` đến `D-7` | File band-0, decision log |
| Rủi ro và điểm mở | `R-01` trở đi; `OP-01` trở đi | G.5 |
| Biến thể | `6a`; khi cần phân biệt thế hệ thì viết `4g/6a` hoặc `5g/6a` | A.5.1 |

Theo Bảng A2-3, ID của bảng và hình đi theo chương, không theo file. Một chương bị chia thành hai file vẫn giữ một dãy số liên tục.

Tóm lại, chương A.2 đặt ba quy ước: đường đọc theo vai trò, ba nhãn bằng chứng, và cách đánh số. Chương A.3 cố định từ vựng mà các quy ước này dùng.

## A.3 Thuật ngữ, khái niệm và chữ viết tắt

Chương này cố định nghĩa của các thuật ngữ dùng trong cả bộ tài liệu. Phần lớn nhầm lẫn trong một dự án như thế này đến từ việc một từ được dùng với hai nghĩa, nên mỗi thuật ngữ chỉ có một nghĩa ở đây.

### A.3.1 Thuật ngữ của dự án: Scenario Pack, Evidence Pack, Binding và các thuật ngữ liên quan

Các thuật ngữ dưới đây do dự án đặt ra. Chúng được viết hoa và giữ nguyên tiếng Anh trong mọi chương.

Bảng A3-1 định nghĩa từng thuật ngữ. Cách đọc: cột phải là chương mô tả đầy đủ.

**Bảng A3-1 – Thuật ngữ của dự án**

| Thuật ngữ | Định nghĩa | Chương |
|---|---|---|
| Content plane | Phần nội dung do người soạn: story, bản đồ, scenario, spec catalog | B.3.1, band D |
| Evidence plane | Phần xử lý trace để sinh bằng chứng cho từng bước | B.3.2, band C |
| Presentation plane | Phần giao diện web và giao diện cho AI client | B.3.3, band E |
| Scenario Pack | Bộ file YAML mô tả story, case, biến thể, màn hình và bước | D.1 |
| Variant, biến thể | Một call flow cụ thể của một case, ví dụ `4g/6a` | A.5 |
| Screen, màn hình | Một sequence diagram; một biến thể có một hoặc nhiều màn hình | A.5.4 |
| Step, bước | Một phần tử của màn hình: message, action, timer, state, note hoặc tunnel | D.1.4 |
| Message Spec Catalog | Kho cấu trúc message theo spec; mỗi mục là một Spec Entry | D.5 |
| Trace | Một file capture, hoặc nhiều file đã gộp, được định danh bằng hash | C.2 |
| Trace Vault | Kho giữ trace gốc; không ai sửa file trong kho | C.1.5 |
| Key Store | Kho giữ key NAS và key log, có mã hoá | C.3.9 |
| Decode Manifest | Bản ghi mọi đầu vào của một lần giải mã: trace, công cụ, tham số, key đã gán | C.1.4 |
| Decode Report | Kết quả của một lần giải mã: thuật toán đã tìm thấy, số message đã mở, số đo chất lượng | C.1.4 |
| Message Index | Bảng mọi PDU của một trace; mỗi dòng là một Message Record | C.5 |
| Message key | Khoá của một PDU: số frame kèm chỉ số con, ví dụ `1532.0` | B.5.2 |
| Topology Map | Bảng ánh xạ địa chỉ sang tên node | C.2.3 |
| UE Context | Tập định danh của một UE trong một trace, sau khi tương quan | C.6 |
| UE Timeline | Dãy Message Record của một UE, xếp theo thời gian | C.6.6 |
| Correlation Run, lần tương quan | Một lần chạy stage S5 trên một Decode Manifest, với một bộ luật cụ thể | B.5.4 |
| Detection Run, lần phát hiện | Một lần chạy stage S6 trên một lần tương quan, với một bộ signature cụ thể | B.5.4 |
| Procedure Instance | Một lần chạy của một biến thể, tìm thấy trong UE Timeline | C.7 |
| Outcome | Kết quả của một Procedure Instance, dạng `category::reason` | C.7.8 |
| Binding | Liên kết từ một bước tới không, một hoặc nhiều Message Record | C.8 |
| Evidence Pack | Gói bất biến gồm binding, chi tiết message và chú thích của một Procedure Instance | C.8.6 |
| Annotation | Lời chú thích gắn với một bước hoặc một frame | C.8.4 |
| Deviation Report | Danh sách sai lệch giữa một Procedure Instance và scenario kỳ vọng | C.11 |
| Privacy profile | Chế độ `raw` hoặc `pseudonymized` của một Evidence Pack | C.9.3 |
| Extension Pack | Gói mở rộng cho một miền của Q10 | F.1 |
| Viewer, Studio, Live | Ba bề mặt của ứng dụng web | band E |

Bảng A3-1 có hai cặp dễ nhầm. Scenario Pack là nội dung soạn sẵn, còn Evidence Pack sinh từ trace; hai thứ này không bao giờ trộn vào nhau. Procedure Instance là thứ quan sát được trong trace, còn biến thể là thứ được mong đợi theo spec.

Bốn trạng thái của Binding được dùng ở mọi band, nên được nêu ngay tại đây:

- **BOUND**: bước khớp đúng một PDU.
- **BOUND_MULTI**: bước khớp nhiều PDU, ví dụ message gửi lại.
- **NO_PACKET**: trace không có gói cho bước này. Popup hiện "No packet", theo Q5.
- **CIPHERED**: có frame nhưng payload không đọc được. Popup hiện "Ciphered", theo X-2.

### A.3.2 Thuật ngữ 3GPP của 4G EPS và 5GS dùng trong tài liệu

Bộ tài liệu dùng thuật ngữ của 3GPP theo đúng spec. Mục này chỉ đặt các cặp tương ứng cạnh nhau, vì story 5GS kể lại story 4G.

Bảng A3-2 đặt khái niệm của 4G EPS cạnh khái niệm gần nhất của 5GS. Cách đọc: hai cột giữa không phải lúc nào cũng tương đương một-một; cột cuối ghi khác biệt cần nhớ.

**Bảng A3-2 – Cặp khái niệm của 4G EPS và 5GS**

| Chủ đề | 4G EPS | 5GS | Khác biệt cần nhớ |
|---|---|---|---|
| Node điều khiển truy nhập | MME | AMF | AMF không quản lý session |
| Quản lý session | MME, S-GW, P-GW | SMF | 5GS tách đăng ký khỏi session |
| User plane | S-GW, P-GW | UPF | N4 dùng PFCP |
| Thuê bao và xác thực | HSS | UDM, AUSF, UDR | Qua SBI, không qua Diameter |
| Policy | PCRF | PCF | AM, SM và UE policy |
| Trạm gốc | eNB | gNB, trong NG-RAN | |
| Trạng thái đăng ký | EMM-DEREGISTERED, EMM-REGISTERED | RM-DEREGISTERED, RM-REGISTERED | |
| Trạng thái kết nối | ECM-IDLE, ECM-CONNECTED | CM-IDLE, CM-CONNECTED | 5GS có thêm RRC_INACTIVE |
| Định danh thuê bao | IMSI | SUPI, và SUCI khi che | SUCI đổi theo mỗi lần gửi |
| Định danh tạm | GUTI | 5G-GUTI | |
| Vùng đăng ký | TAI list | Registration Area | |
| Phiên dữ liệu | PDN connection, EPS bearer | PDU Session, QoS Flow | |
| Giao diện RAN và lõi | S1-MME dùng S1AP | N2 dùng NGAP | |
| Giao diện giữa trạm | X2 dùng X2AP | Xn dùng XnAP | |
| NAS | NAS-EPS: EMM và ESM | NAS-5GS: 5GMM và 5GSM | |
| Timer đăng ký định kỳ | T3412 | T3512 | |

Theo Bảng A3-2, khác biệt lớn nhất nằm ở dòng thứ hai: 5GS tách Registration khỏi PDU Session Establishment. Vì vậy case 1 và case 11 của 5GS có thêm biến thể 1b.

### A.3.3 Thuật ngữ công cụ: tshark, sharkd, key log, Decode Manifest

Mục này định nghĩa các thuật ngữ của Wireshark và của việc giải mã, vì band C dùng chúng liên tục.

Bảng A3-3 liệt kê các thuật ngữ. Cách đọc: cột phải cho biết thuật ngữ đó được dùng vào việc gì trong PSIM.

**Bảng A3-3 – Thuật ngữ công cụ**

| Thuật ngữ | Định nghĩa | Vai trò trong PSIM |
|---|---|---|
| tshark | Bản dòng lệnh của Wireshark | Index pass: xuất field của mọi frame |
| sharkd | Daemon của Wireshark, nhận lệnh dạng JSON | Detail pass: xuất cây giao thức và byte của một frame |
| Dissector | Phần của Wireshark giải mã một giao thức | Nguồn của mọi tên field |
| Field | Một giá trị đã giải mã, có tên dạng `gtpv2.message_type` | Dùng trong matcher và signature |
| Display filter | Biểu thức lọc trên field | Cú pháp của step matcher |
| Preference | Tham số cấu hình của một dissector | Được ghi vào Decode Manifest |
| Profile | Một thư mục cấu hình của Wireshark | Được pin cùng image |
| PCAPNG | Định dạng capture có block mở rộng | Định dạng của trace dẫn xuất |
| Key log | File chứa secret của các phiên TLS | Giải mã SBI |
| Data source | Một vùng byte mà Wireshark tạo thêm cho một frame, ví dụ byte đã reassemble hoặc đã decrypt | Tab Hex của popup |
| Reassembly | Việc ghép các mảnh của một PDU | Lý do Detail pass không cắt file |
| HPACK | Cách nén header của HTTP/2, có trạng thái theo kết nối | Giới hạn khi trace bắt giữa chừng |
| `null_decipher` | Preference cho phép dissector NAS đọc payload khi thuật toán là null | Tắt cho 4G; bật cho 5GS kèm một luật của adapter; xem C.3.2 và C.3.4 |
| Ciphering | Mã hoá của NAS, bằng EEA hoặc NEA | Xử lý ở stage Decipher |

Theo Bảng A3-3, PSIM dùng Wireshark ở hai chế độ khác nhau cho hai việc khác nhau. Sự phân chia này là quyết định AD-04 ở chương B.1.

### A.3.4 Chữ viết tắt

Bảng A3-4 liệt kê các chữ viết tắt dùng nhiều. Cách đọc: chữ viết tắt của 3GPP giữ nghĩa theo spec; bảng chỉ ghi dạng đầy đủ.

**Bảng A3-4 – Chữ viết tắt**

| Viết tắt | Dạng đầy đủ |
|---|---|
| AMF, SMF, UPF | Access and Mobility Management Function, Session Management Function, User Plane Function |
| AUSF, UDM, UDR | Authentication Server Function, Unified Data Management, Unified Data Repository |
| PCF, NRF, NSSF, SCP | Policy Control Function, Network Repository Function, Network Slice Selection Function, Service Communication Proxy |
| MME, S-GW, P-GW | Mobility Management Entity, Serving Gateway, PDN Gateway |
| HSS, PCRF | Home Subscriber Server, Policy and Charging Rules Function |
| NAS, RRC | Non-Access Stratum, Radio Resource Control |
| S1AP, NGAP, X2AP, XnAP | Các giao thức application part của S1, NG, X2 và Xn |
| GTPv2-C, GTP-U, PFCP | GPRS Tunnelling Protocol control plane version 2, user plane, Packet Forwarding Control Protocol |
| SBI | Service Based Interface |
| TEID, SEID | Tunnel Endpoint Identifier, Session Endpoint Identifier |
| TAU, TAI | Tracking Area Update, Tracking Area Identity |
| IE | Information Element |
| PDU | Protocol Data Unit |
| EEA, NEA | Thuật toán ciphering của EPS và của 5GS |
| MCP | Model Context Protocol |
| OIDC | OpenID Connect |
| ASB, SAD, SOU, RTA | Bốn loại tài liệu của dự án: Architecture Solution Brief, Solution Architecture Document, Statement of Understanding, Reference Tool Analysis |
| FR, QR, CR, AS, AD | Yêu cầu chức năng, yêu cầu chất lượng, ràng buộc, giả định, quyết định kiến trúc |

Theo Bảng A3-4, tài liệu không đặt chữ viết tắt mới cho khái niệm của 3GPP. Chữ viết tắt mới chỉ dùng cho định danh trong tài liệu.

Tóm lại, chương A.3 cố định từ vựng ở bốn nhóm. Chương A.4 dùng từ vựng này để viết yêu cầu và ràng buộc.
