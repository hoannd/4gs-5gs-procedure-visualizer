# Giải pháp kiến trúc chi tiết — Lộ trình và WBS

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Lộ trình và WBS |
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
| Part | 44 of 50 |
| Sections In This Part | §G.4.1 đến §G.4.5 |
| Depends On | G02, G03, F05 |
| Creation Order | 47 of 50 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của part | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Thêm N6 và E20, đổi các tổng; cổng G0 thêm việc theo D-4 và D-7; bỏ ràng buộc hai người hiểu 3GPP; sửa số hạng mục của R0 từ chín thành mười một | D-4 đến D-7 | — |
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
| 1.12 | 2026-12-28 | Author Agent (Claude) | Phạm vi của P2 và P3: bốn phần của renderer chuyển sang P3 | ADR-PSIM-008 | Platform Architect (Hoan) |
| 1.13 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013, T-1 | Platform Architect (Hoan) |
| 1.14 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013 | Platform Architect (Hoan) |
| 1.15 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-014 | Platform Architect (Hoan) |
| 1.16 | 2026-12-29 | Author Agent (Claude) | Bảng WBS: P5 nhận dạng văn bản của body JSON | ADR-PSIM-015 | Platform Architect (Hoan) |
| 1.17 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.18 | 2026-12-29 | Author Agent (Claude) | Mục G.4.1: kết quả của cổng G0 | Cổng G0 | Platform Architect (Hoan) |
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
## G.4 Lộ trình và work breakdown

Chương này xếp mọi thứ các chương trước mô tả vào một trình tự làm, và ước lượng khối lượng. Nó trả lời ba câu hỏi của người lập kế hoạch: làm gì trước, cần những ai, và lớn cỡ nào.

Trình tự không được chọn tự do. Sáu release R0 đến R5 đã nằm trong Bảng 6 của ASB-PSIM-001, mà Anh đã duyệt cùng mục lục. Chương này giữ nguyên sáu release đó, và thêm phần chi tiết: mỗi release gồm những hạng mục nào, hạng mục nào chờ hạng mục nào, và chỗ nào chờ một thứ nằm ngoài tay nhóm phát triển.

Về mức tin cậy của con số, tôi nói trước. Mọi ước lượng trong chương là **Đề xuất — chờ duyệt**, và là ước lượng ở mức bậc độ lớn. Tôi không biết quy mô và năng lực của nhóm sẽ làm việc này. Phương pháp ước lượng được nêu rõ ở mục G.4.5 để Anh thay giả định của tôi bằng số của Anh. Chương này không nêu ngày lịch nào: ngày bắt đầu và nhịp làm việc là quyết định của Anh.

Chương có năm mục: các release; cấu trúc phân rã công việc; phụ thuộc và đường găng; vai trò và năng lực; và ước lượng.

### G.4.1 Các release R0 đến R5

Mục này nêu mục đích của từng release, và lý do của thứ tự.

Bảng G4-1 mở rộng Bảng 6 của ASB-PSIM-001. Cách đọc: cột "Trả lời câu hỏi" nêu điều mà release đó chứng minh; tiêu chí nghiệm thu chi tiết nằm ở Bảng G3-8.

**Bảng G4-1 – Sáu release và mục đích của chúng**

| Release | Nội dung chính | Trả lời câu hỏi |
|---|---|---|
| R0 | Bộ khung đi được: biến thể 3a của hai thế hệ, từ trace lab tới popup ba tab, qua đủ chín stage | Các giả định kỹ thuật có đúng không: tshark và sharkd làm được việc được giao, với hiệu năng chấp nhận được |
| R1 | 23 biến thể P1; đủ adapter của 4G và 5GS; tương quan, phát hiện, bind; privacy filter; Home, renderer và popup đầy đủ; static publish | Sản phẩm có dùng được cho người học không: đi hết story mười một case, với bằng chứng |
| R2 | Đủ 53 biến thể; NAS có key; RRC_INACTIVE; Studio đầy đủ; outcome, deviation engine, `psim mcp`; gia cố bảo mật và vận hành | Sản phẩm có dùng được cho người phân tích không: trace thật, key thật, kết cục lỗi, nhiều người dùng |
| R3 | Live capture; pack `n26` và `nsa` | Pipeline có chạy tăng dần không; khung Extension Pack có giữ được lời hứa không |
| R4 | Pack `roaming`, `slicing`, `non3gpp` | Khung mở rộng có chịu được miền có nhiều node và nhiều lớp bảo mật không |
| R5 | Pack `ims` và `charging` | Khung mở rộng có chịu được một tầng báo hiệu thứ hai không |

Theo Bảng G4-1, mỗi release trả lời một câu hỏi mà release sau dựa vào. Thứ tự vì vậy không đảo được ở ba chỗ đầu. R0 phải đi trước việc biên soạn hàng loạt: nếu một giả định về tshark sai, cách đặt `msg_type` hoặc cách đánh message key có thể đổi, và mọi scenario đã viết phải sửa theo. R1 phải đi trước R2, vì các biến thể P2 và P3 là biến tấu của P1. Từ R3 trở đi, thứ tự mềm hơn: live capture và các pack độc lập với nhau, và Anh có thể đổi chỗ chúng theo nhu cầu.

Hình G4-1 vẽ các release cùng các cổng quyết định giữa chúng. Cách đọc: hình thoi là điểm mà Anh quyết định trước khi release kế bắt đầu.

**Hình G4-1 – Sáu release và các cổng quyết định**

```mermaid
flowchart LR
  R0["R0<br/>Bộ khung đi được"]
  G0{"Số đo của R0 đạt?<br/>QR-02 giữ hay sửa<br/>Wireshark 5.0 hay giữ 4.6.11<br/>Work package của R1 được duyệt"}
  R1["R1<br/>Story P1 có bằng chứng"]
  G1{"Công biên soạn thật so với ước lượng?<br/>Số đo độ chính xác đầu tiên"}
  R2["R2<br/>Đủ 53 biến thể, Studio, AI"]
  G2{"Duyệt story của pack nào?<br/>Thứ tự R3 đến R5"}
  R3["R3<br/>Live, n26, nsa"]
  R4["R4<br/>roaming, slicing, non3gpp"]
  R5["R5<br/>ims, charging"]
  R0 --> G0
  G0 --> R1
  R1 --> G1
  G1 --> R2
  R2 --> G2
  G2 --> R3
  G2 --> R4
  G2 --> R5
```

Theo Hình G4-1, có ba cổng. Cổng sau R0 xét các số đo của Bảng C4-6: nếu mục tiêu QR-02 không đạt, cách chia dải hoặc chính mục tiêu được sửa trước khi R1 đầu tư vào nó. Cổng này còn hai việc, theo hai quyết định Anh đã chốt. Theo D-4, nó xét việc đổi từ Wireshark 4.6.11 sang dòng 5.0. Theo D-7, bộ work package của R1 trong IMP-PSIM-001 phải được viết xong, bằng số đo thật của R0, để Anh duyệt ở chính cổng này. Cổng sau R1 xét hai con số thật đầu tiên của dự án: công để soạn một biến thể, và độ chính xác của phát hiện và bind; cả hai chỉnh lại kế hoạch của R2. Cổng sau R2 là nơi X-4 được thực hiện: Anh duyệt story của từng pack, và chỉ pack có story đã duyệt mới được biên soạn.

**Kết quả của cổng G0.** Anh đóng cổng này ngày 2026-12-29. R0 đạt; QR-02 giữ mức 10 phút cho 1 GB và phải đạt trong R1; Wireshark giữ 4.6.11; 97 work package của R1 đã được duyệt. R1 chỉ bắt đầu khi Anh cho phép riêng.

### G.4.2 WBS theo mặt phẳng

Mục này phân rã công việc thành các hạng mục, xếp theo ba mặt phẳng của kiến trúc và bốn nhóm cắt ngang.

Bảng G4-2 liệt kê 56 hạng mục. Hai hạng mục N6 và E20 được thêm ở bản 0.2, theo quyết định D-5 và D-6; chúng là **Đề xuất — chờ duyệt**. Cách đọc: cột "Cỡ" dùng thang S, M, L, XL của mục G.4.5; cột "Tháng công" là giá trị của cỡ đó, hoặc con số lấy từ một ước lượng riêng; cột "Nguồn" trỏ tới chương mô tả hạng mục.

**Bảng G4-2 – Cấu trúc phân rã công việc**

| Mã | Hạng mục | Nhóm | Release | Cỡ | Tháng công | Nguồn |
|---|---|---|---|---|---|---|
| N1 | Monorepo, CI, build image, pin Wireshark, khung Compose | Nền tảng | R0 | M | 1,5 | B.4.3, B.6.2 |
| N2 | Khung hexagonal: port, hàng đợi job, lược đồ cơ sở dữ liệu, kho file | Nền tảng | R0 | M | 1,5 | B.4.2, B.5.5 |
| N3 | Đăng nhập OIDC, vai, hàm chính sách, audit log cơ bản | Nền tảng | R1 | M | 1,5 | G.1.2 |
| N4 | Key Store với mã hoá lai, chuỗi hash của audit, gia cố container, công cụ sao lưu và phục hồi đầy đủ | Nền tảng | R2 | L | 3,0 | G.1.3 đến G.1.5, G.2.4 |
| N5 | Giám sát, trang trạng thái, công cụ nâng cấp và kiểm nhất quán | Nền tảng | R2 | M | 1,5 | G.2.5, G.2.6 |
| N6 | Sao lưu và phục hồi mức tối thiểu, đủ để R1 chạy ở production | Nền tảng | R1 | S | 0,5 | G.2.4 |
| E1 | S1 Ingest và S2 Probe, bản tối thiểu | Evidence | R0 | S | 0,5 | C.2 |
| E2 | S1 và S2 đầy đủ: gộp, lệch đồng hồ, Topology Map, tự nhận kiểu đầu vào | Evidence | R1 | M | 1,5 | C.2 |
| E3 | Dissection engine cơ bản: Index pass, Detail pass qua sharkd, frame nhiều PDU | Evidence | R0 | M | 1,5 | C.4 |
| E4 | Dissection engine cho trace lớn: hai làn, chia dải, số đo | Evidence | R1 | M | 1,5 | C.4.6 |
| E5 | Adapter cho biến thể 3a của hai thế hệ | Evidence | R0 | M | 1,5 | C.5 |
| E6 | Adapter còn lại của 4G và 5GS; bảng operation của SBI | Evidence | R1 | L | 3,0 | C.5, Z.1 |
| E7 | TLS với key log; HTTP/2: HPACK thiếu, multipart | Evidence | R1 | M | 1,5 | C.3.6, C.3.7 |
| E8 | NAS với EEA0 và NEA0: đổi nhãn, trace dẫn xuất | Evidence | R1 | S | 0,5 | C.3.3 đến C.3.5 |
| E9 | Correlate: identity graph, luật, UE Timeline | Evidence | R1 | L | 3,0 | C.6 |
| E10 | Detect: ngôn ngữ signature, matcher, discriminator, điểm tin cậy | Evidence | R1 | L | 3,0 | C.7.1 đến C.7.7 |
| E11 | Bind tự động và đóng Evidence Pack, bản tối thiểu | Evidence | R0 | S | 0,5 | C.8 |
| E12 | Bind đầy đủ: sáu pha, pack, chỉ mục, static publish | Evidence | R1 | M | 1,5 | C.8, B.7.4 |
| E13 | Privacy filter: danh mục, bí danh, quét giá trị, che byte | Evidence | R1 | L | 3,0 | C.9 |
| E14 | NAS có key: ba mức key, pycrate và CryptoMobile, Key Store | Evidence | R2 | L | 3,0 | C.3.3, C.3.4, C.3.9 |
| E15 | Outcome và failure signature | Evidence | R2 | M | 1,5 | C.7.8, C.7.9 |
| E16 | Ghi đè, review đầy đủ với danh sách kiểm, bind lại | Evidence | R2 | M | 1,5 | C.8.4 đến C.8.7 |
| E17 | Deviation engine và so hai instance | Evidence | R2 | M | 1,5 | C.11 |
| E18 | Tổng quát hoá của lõi cho Extension Pack | Evidence | R2 | M | 1,5 | Bảng F1-4 |
| E19 | Live: Capture Agent, pipeline tăng dần, kênh sự kiện | Evidence | R3 | XL | 5,0 | C.10 |
| E20 | Duyệt và xuất bản mức tối thiểu: một admin, trạng thái duyệt, audit event kèm `self_approved` | Evidence | R1 | S | 0,5 | C.8.5, G.1.2 |
| C1 | Công cụ của DSL: lược đồ, validate, build, xem thử | Content | R0 | M | 1,5 | D.1.7 |
| C2 | Bốn bộ sinh của Message Spec Catalog; ghép IE với field | Content | R1 | L | 3,0 | D.5 |
| C3 | Biên soạn 23 biến thể P1, gồm signature và Spec Entry | Content | R1 | — | 2,6 | D.6.5 |
| C4 | Biên soạn 30 biến thể P2 và P3 | Content | R2 | — | 2,6 | D.6.5 |
| C5 | Golden trace, nhãn và pack bằng chứng cho P1 | Content | R1 | M | 1,5 | G.3.2, Z.4 |
| C6 | Golden trace, nhãn và pack bằng chứng cho P2, P3 và kết cục lỗi | Content | R2 | L | 3,0 | G.3.2, G.3.3 |
| P1 | Khung frontend: route, lớp dữ liệu, chế độ static | Presentation | R0 | M | 1,5 | E.1 |
| P2 | Renderer cơ bản: layout, mũi tên, trạng thái binding, khung và tiêu đề của phase | Presentation | R0 | M | 1,5 | E.3.1 đến E.3.4 |
| P3 | Renderer đầy đủ: gập phase, gập nhóm, bộ chọn pack, dải outcome, lớp sai lệch, tương tác, so sánh, xuất hình, tiếp cận | Presentation | R1 | L | 3,0 | E.3.2 và E.3.4, phần còn lại; E.3.5 đến E.3.8 |
| P4 | Popup cơ bản: ba tab | Presentation | R0 | M | 1,5 | E.4.1 đến E.4.3 |
| P5 | Popup đầy đủ: nhiều data source, No packet, Ciphered, nhiều frame, dạng văn bản của body JSON | Presentation | R1 | M | 1,5 | E.4.4 đến E.4.8; phần body JSON của E.4.2 |
| P6 | Home: bản đồ, story, công tắc 4G và 5GS | Presentation | R1 | M | 1,5 | E.2, D.2 |
| P7 | Studio tối thiểu: tải trace, chạy pipeline, chọn instance, xuất bản | Presentation | R1 | M | 1,5 | E.5 |
| P8 | Studio đầy đủ: nhập key, binding editor, chú thích, review, audit | Presentation | R2 | L | 3,0 | E.5 |
| P9 | Trạng thái RRC_INACTIVE trên bản đồ và trên diagram | Presentation | R2 | S | 0,5 | D.2.5 |
| P10 | Màn hình Live | Presentation | R3 | M | 1,5 | E.6 |
| A1 | MCP server: mười một tool, privacy gate, prompt, token, kiểm thử | AI | R2 | M | 1,5 | E.7 |
| T1 | Khung kiểm thử, phép thử tái lập | Kiểm thử | R0 | S | 0,5 | G.3.1 |
| T2 | Hồi quy trên golden trace; phép thử bất biến; đầu cuối | Kiểm thử | R1 | M | 1,5 | G.3.2, G.3.5 |
| T3 | Đo độ chính xác; kiểm thử Studio; kiểm ma trận quyền | Kiểm thử | R2 | M | 1,5 | G.3.3 |
| X1 | Pack `n26`: luật ánh xạ GUTI, dẫn xuất key qua ranh giới hệ | Mở rộng | R3 | M | 1,5 | F.2 |
| X2 | Pack `nsa` | Mở rộng | R3 | S | 0,5 | F.2.4 |
| X3 | Biên soạn 7 biến thể của `n26` và `nsa` | Mở rộng | R3 | — | 1,1 | F.2 |
| X4 | Pack `roaming`: chuỗi node trung gian, thuộc tính PLMN, bản đồ hai PLMN | Mở rộng | R4 | M | 1,5 | F.3 |
| X5 | Pack `slicing` | Mở rộng | R4 | S | 0,5 | F.3.4 |
| X6 | Pack `non3gpp`: ba adapter, bước tách NAS | Mở rộng | R4 | L | 3,0 | F.4 |
| X7 | Biên soạn 16 biến thể của ba pack R4 | Mở rộng | R4 | — | 2,5 | F.3, F.4 |
| X8 | Pack `ims`: adapter SIP, key của ESP trên Gm, ngữ cảnh cuộc gọi | Mở rộng | R5 | L | 3,0 | F.5 |
| X9 | Pack `charging`: quan hệ `extends`, luật tương quan | Mở rộng | R5 | M | 1,5 | F.6 |
| X10 | Biên soạn 18 biến thể của hai pack R5 | Mở rộng | R5 | — | 2,8 | F.5, F.6 |

Theo Bảng G4-2, có bốn điều đáng thấy. Evidence plane là nhóm lớn nhất, và phần lớn của nó rơi vào R1: đó là lúc các adapter, tương quan, phát hiện và privacy filter phải cùng có mặt. Nhiều thành phần xuất hiện hai lần, một lần ở dạng tối thiểu trong R0 và một lần ở dạng đầy đủ sau đó; đây là hệ quả của việc làm bộ khung đi được trước. Và việc biên soạn nội dung, tức các hạng mục C3, C4, X3, X7 và X10, có con số riêng, không theo thang cỡ, vì mục D.6.5 đã ước lượng nó từ số bước.

Điều thứ tư là lý do của hai hạng mục mới. R1 xuất bản pack, mà bản 0.1 đặt toàn bộ phần duyệt ở R2; và R1 chạy ở production, mà bản 0.1 đặt toàn bộ phần sao lưu ở R2. E20 và N6 kéo phần tối thiểu của hai việc đó về R1. Một hệ quả còn lại: Key Store thuộc N4, ở R2. Vì vậy ở R1, bản production chỉ nhận key log của trace lab. Trace thật có SBI qua TLS chờ tới R2, khớp với thời điểm của OW-05.

Hình G4-2 vẽ cơ cấu của tổng khối lượng theo nhóm. Cách đọc: mỗi phần là tổng tháng công của một nhóm qua cả sáu release.

**Hình G4-2 – Cơ cấu khối lượng theo nhóm, tính bằng tháng công**

```mermaid
pie showData
  title Khối lượng theo nhóm
  "Nền tảng" : 9.5
  "Evidence" : 37.0
  "Content" : 14.2
  "Presentation" : 17.0
  "AI" : 1.5
  "Kiểm thử" : 3.5
  "Mở rộng" : 17.9
```

Theo Hình G4-2, phần mềm của ba mặt phẳng lõi chiếm phần lớn. Nhưng hình này dễ gây hiểu sai ở một điểm: nó xếp mọi việc biên soạn của pack lõi vào nhóm Content cùng với công cụ. Tính riêng, việc biên soạn 53 biến thể là 5,2 tháng công, và việc biên soạn 41 biến thể của bảy pack là 6,4 tháng công. Đó là công của người hiểu 3GPP, không phải của lập trình viên, và nó không thay được bằng cách thêm lập trình viên.

### G.4.3 Phụ thuộc và đường găng

Mục này nêu hạng mục nào chờ hạng mục nào, và chuỗi nào quyết định thời điểm xong của ba release đầu.

Hình G4-3 vẽ các phụ thuộc chính của R0 đến R2. Cách đọc: mũi tên nghĩa là "phải có trước"; ô viền đứt là thứ đến từ ngoài nhóm phát triển.

**Hình G4-3 – Phụ thuộc chính của R0 đến R2**

```mermaid
flowchart LR
  PIN["Pin bản Wireshark"]
  DIS["Dissection engine"]
  ADP["Adapter"]
  COR["Correlate"]
  DET["Detect"]
  BND["Bind và Evidence Pack"]
  PRV["Privacy filter"]
  PUB["Static publish"]
  DSL["Công cụ của DSL"]
  AUT["Biên soạn biến thể"]
  SIG["Signature"]
  CAT["Message Spec Catalog"]
  REN["Renderer và popup"]
  GOLD["Golden trace và nhãn"]
  ACC["Nghiệm thu của release"]
  TR["Trace thật và trace lab"]:::ext
  KEY["Key NAS và key log"]:::ext
  DEC["Quyết định ở mục G.5.3"]:::ext
  PIN --> DIS
  DIS --> ADP
  ADP --> COR
  COR --> DET
  DET --> BND
  BND --> PRV
  PRV --> PUB
  DSL --> AUT
  ADP --> SIG
  AUT --> SIG
  SIG --> DET
  AUT --> BND
  CAT --> REN
  DSL --> REN
  BND --> REN
  TR --> GOLD
  KEY --> GOLD
  GOLD --> DET
  GOLD --> ACC
  PUB --> ACC
  REN --> ACC
  DEC --> PUB
  DEC --> CAT
  classDef ext stroke-dasharray: 5 5
```

Theo Hình G4-3, có hai chuỗi dài chạy song song, và chúng chỉ gặp nhau ở Bind.

Chuỗi thứ nhất là của bằng chứng: pin Wireshark, dissection engine, adapter, Correlate, Detect, Bind, privacy filter, static publish. Mỗi mắt xích dùng đầu ra của mắt xích trước, nên chuỗi này không rút ngắn được bằng cách làm song song. Nó là đường găng của phần mềm ở R1.

Chuỗi thứ hai là của nội dung: công cụ của DSL, rồi biên soạn. Nó bắt đầu được ngay sau R0, không chờ pipeline, vì một scenario vẽ được và duyệt được khi chưa có trace nào. Đây là lý do thiết kế tách nội dung khỏi bằng chứng ở AD-01, và nó có giá trị thực tế cho kế hoạch: người biên soạn và lập trình viên làm việc cùng lúc suốt R1.

Hai chuỗi gặp nhau khi một biến thể được bind với một trace. Từ điểm đó, đường găng thật của R1 và R2 thường không còn là phần mềm. Nó là ba ô viền đứt của hình. Bảng G4-3 nêu các phụ thuộc bên ngoài đó. Cách đọc: cột "Chặn cái gì" nêu hạng mục không tiến được khi thiếu.

**Bảng G4-3 – Phụ thuộc bên ngoài**

| Phụ thuộc | Cần từ | Chặn cái gì | Cần trước |
|---|---|---|---|
| Lab của Phụ lục Z.4 | Nhóm, cùng hạ tầng của Anh | Golden trace đầu tiên | Giữa R0 |
| Trace thật của các biến thể P1 | Anh, theo Q9 | Pack bằng chứng của R1; số đo độ chính xác | Đầu R1 |
| Trace cho các chỗ trống của lab | Anh | Pack của các biến thể đó ở R2 | Đầu R2 |
| Key NAS và key log của trace thật | Anh | Hạng mục E14; pack có NAS mã hoá | Đầu R2 |
| Máy chủ, IdP, kho Git, đích sao lưu | Anh | Bản cài đặt đầu tiên; hạng mục N6 của R1 | Cuối R0 |
| Quyết định về bản quyền của catalog | Anh, theo mục G.5.3 | Xuất bản tab Spec | Trước khi R1 xuất bản |
| Quyết định về quyền xem | Anh, theo mục G.5.3 | Xuất bản pack từ trace thật | Trước khi R1 xuất bản |
| AI client và model được chọn | Anh | Phép đo với model thật của hạng mục A1 | Giữa R2 |
| Duyệt story của từng pack | Anh, theo X-4 | Biên soạn của pack đó | Trước release của pack |
| Trace của các miền mở rộng | Anh | Pack bằng chứng của R3 đến R5 | Trước release của pack |

Theo Bảng G4-3, phần lớn các dòng là về trace. Kinh nghiệm chung của các dự án phân tích giao thức là: lấy được trace phù hợp, với đúng giao diện và đúng key, mất nhiều thời gian chờ hơn thời gian làm. Tôi đề xuất bắt đầu việc xin trace thật ngay từ R0, song song với lab, và theo dõi nó như một hạng mục có người chịu trách nhiệm.

Thiết kế đã có sẵn một cách sống với việc trace đến chậm. Một biến thể có nội dung đã duyệt và qua phép bind thử trên trace lab được coi là "xong, chờ trace", theo mục G.3.6. Release không bị giữ lại vì vài biến thể chưa có trace thật; nó ghi rõ danh sách đó.

### G.4.4 Vai trò và năng lực cần có

Mục này nêu nhóm làm việc cần những năng lực nào. Đây là vai trong nhóm phát triển; chúng khác năm vai của người dùng ở Bảng B2-1.

Bảng G4-4 nêu các vai. Cách đọc: cột "Cần nhất ở" cho biết release mà vai đó là điểm nghẽn.

**Bảng G4-4 – Vai trò trong nhóm phát triển**

| Vai | Năng lực | Việc chính | Cần nhất ở |
|---|---|---|---|
| Kiến trúc sư kỹ thuật | Hiểu cả pipeline, mô hình dữ liệu và giao thức | Giữ các hợp đồng giữa ba mặt phẳng; xét thay đổi thiết kế | R0, và mỗi cổng |
| Kỹ sư giải mã | Wireshark ở mức dòng lệnh và preference; pycrate; đọc được trace bằng mắt | Dissection engine, adapter, `nas-decipher`, TLS | R0, R1 |
| Kỹ sư backend | Python, PostgreSQL, xử lý dữ liệu | Correlate, Detect, Bind, privacy filter, API, MCP | R1, R2 |
| Kỹ sư frontend | TypeScript, React, SVG | Renderer, popup, Home, Studio, Live | R1, R2 |
| Người biên soạn nội dung | Hiểu sâu procedure của 4G và 5GS; viết rõ, ngắn | Scenario, signature, Spec Entry | R1, R2, và mỗi pack |
| Người giữ trace và lab | Dựng lab; bắt gói; biết lấy key | Golden trace, nhãn, pack bằng chứng | R1, R2 |
| Chuyên gia duyệt | Kinh nghiệm vận hành mạng lõi; theo D-5, là đúng một admin | Duyệt nội dung; duyệt binding; dán nhãn mù | Mọi release, bán thời gian |
| Kỹ sư kiểm thử | Tự động hoá kiểm thử | Hồi quy, bất biến, đầu cuối | R1 trở đi |
| Vận hành và bảo mật | Docker, sao lưu, gia cố | Triển khai, Key Store, audit | R2 |

Theo Bảng G4-4, hai vai khó tìm nhất không phải là vai lập trình. Kỹ sư giải mã cần một kết hợp hiếm: hiểu giao thức di động và hiểu cách Wireshark thật sự cư xử. Các chương C.3 và C.4 cho thấy nhiều quyết định thiết kế đến từ việc chạy thử, không đến từ tài liệu. Người biên soạn nội dung cần một kết hợp hiếm khác: hiểu procedure tới mức IE, và viết được hai câu giải thích mà người học hiểu.

Một người có thể giữ nhiều vai, nhất là ở nhóm nhỏ. Bản 0.1 có một ràng buộc: người duyệt khác người làm, nên nhóm cần ít nhất hai người hiểu 3GPP. Quyết định D-5 đã bỏ ràng buộc đó: chỉ một admin duyệt nội dung và duyệt pack. Cái giá là hai rủi ro. Một lỗi hiểu spec của admin không có người thứ hai bắt được. Và mọi việc duyệt chờ đúng một người. Rủi ro R-21 ở mục G.5.1 ghi cả hai, cùng các biện pháp bù.

Vai chuyên gia duyệt và vai người biên soạn cũng là hai vai khó thuê ngoài nhất, vì chúng cần hiểu chính mạng của Anh. Tôi đề xuất xác định sớm ai trong tổ chức giữ hai vai đó, và dành giờ làm việc thật cho admin duyệt.

### G.4.5 Ước lượng khối lượng

Mục này cho con số, và quan trọng hơn, cho cách con số được dựng, để Anh sửa được.

**Phương pháp.** Mỗi hạng mục của Bảng G4-2 được gán một cỡ. Thang cỡ có bốn mức, tính bằng tháng công của một người: S là 0,5; M là 1,5; L là 3; XL là 5. Cỡ là phán đoán của tôi về độ lớn tương đối, dựa trên mức chi tiết mà các chương thiết kế đã lộ ra. Năm hạng mục biên soạn không dùng thang: chúng lấy con số của mục D.6.5 cho pack lõi, là khoảng 820 giờ cho 53 biến thể, và một giả định cho các pack, là 25 giờ cho mỗi biến thể. Giả định thứ hai cao hơn mức trung bình của pack lõi, vì biến thể của pack có giao thức mới, Spec Entry viết tay, và story riêng. Một tháng công được tính là 160 giờ.

Bảng G4-5 cộng các hạng mục theo nhóm và theo release. Cách đọc: các ô là tháng công; con số được tính từ Bảng G4-2, không ước lượng riêng.

**Bảng G4-5 – Khối lượng theo nhóm và theo release, tính bằng tháng công**

| Nhóm | R0 | R1 | R2 | R3 | R4 | R5 | Tổng |
|---|---|---|---|---|---|---|---|
| Nền tảng | 3,0 | 2,0 | 4,5 | — | — | — | 9,5 |
| Evidence | 4,0 | 19,0 | 9,0 | 5,0 | — | — | 37,0 |
| Content | 1,5 | 7,1 | 5,6 | — | — | — | 14,2 |
| Presentation | 4,5 | 7,5 | 3,5 | 1,5 | — | — | 17,0 |
| AI | — | — | 1,5 | — | — | — | 1,5 |
| Kiểm thử | 0,5 | 1,5 | 1,5 | — | — | — | 3,5 |
| Mở rộng | — | — | — | 3,1 | 7,5 | 7,3 | 17,9 |
| **Tổng** | **13,5** | **37,1** | **25,6** | **9,6** | **7,5** | **7,3** | **100,6** |

Theo Bảng G4-5, ba release đầu, tức sản phẩm lõi, là khoảng 76,2 tháng công. Bản 0.1 ghi 75,2; phần tăng thêm là N6 và E20. Ba release sau, tức live capture và bảy pack, là khoảng 24,4 tháng công. R1 là release lớn nhất, đúng với việc nó là nơi hai chuỗi của Hình G4-3 phải cùng xong.

**Khoảng bất định.** Một ước lượng theo cỡ, làm trước khi có dòng mã nào, thường sai tới một nửa theo cả hai chiều. Bảng G4-6 đặt khoảng đó cạnh con số. Cách đọc: cột cuối đổi khối lượng thành thời gian với một giả định về nhóm; giả định đó là của tôi, để minh hoạ.

**Bảng G4-6 – Khoảng bất định và thời gian minh hoạ**

| Release | Tháng công | Khoảng, trừ và cộng một nửa | Số tháng, với nhóm sáu người toàn thời gian |
|---|---|---|---|
| R0 | 13,5 | 6,8 đến 20,2 | Khoảng 2,2 |
| R1 | 37,1 | 18,6 đến 55,6 | Khoảng 6,2 |
| R2 | 25,6 | 12,8 đến 38,4 | Khoảng 4,3 |
| R3 | 9,6 | 4,8 đến 14,4 | Khoảng 1,6 |
| R4 | 7,5 | 3,8 đến 11,2 | Khoảng 1,2 |
| R5 | 7,3 | 3,6 đến 10,9 | Khoảng 1,2 |

Theo Bảng G4-6, với một nhóm sáu người, sản phẩm lõi cần khoảng 12,7 tháng, và phần mở rộng thêm khoảng 4,1 tháng. Ba lưu ý khi đọc cột cuối:

- **Sáu người là một giả định, không phải một đề xuất.** Con số chia đều che mất việc các vai không thay được cho nhau. Thêm lập trình viên không làm việc biên soạn nhanh hơn.
- **Đường găng không chia được.** Chuỗi bằng chứng của Hình G4-3 là tuần tự. R1 có thể không ngắn được dưới một mức nào đó, dù nhóm lớn tới đâu.
- **Thời gian chờ không có trong bảng.** Chờ trace, chờ key, chờ quyết định: các dòng của Bảng G4-3 cộng thêm vào lịch, không vào tháng công.

**Thứ không có trong ước lượng.** Bốn khoản nằm ngoài các bảng trên: công của Anh và của các chuyên gia duyệt; công dựng và giữ hạ tầng của tổ chức, tức IdP, Git và sao lưu; công vận hành sau khi triển khai; và các biến thể mà Anh thêm khi duyệt story của pack.

**Cách làm con số tốt lên.** Ước lượng này nên được thay, không nên được tin. Có ba thời điểm để thay nó, khớp với ba cổng của Hình G4-1. Sau R0, nhóm có tốc độ thật trên mười một hạng mục đầu, đủ để chỉnh thang cỡ. Sau ba biến thể đầu của R1, mục D.6.5 có công biên soạn thật. Và khi story của một pack được duyệt, số biến thể của pack đó thôi là giả định.

Tóm lại, lộ trình giữ sáu release đã duyệt, với ba cổng quyết định giữa chúng. Công việc gồm 56 hạng mục, khoảng 100,6 tháng công ở mức bậc độ lớn, trong đó sản phẩm lõi chiếm khoảng ba phần tư. Hai chuỗi, bằng chứng và nội dung, chạy song song và gặp nhau ở Bind; sau điểm đó, thứ quyết định lịch thường là trace, key và quyết định, không phải mã. Chương G.5 tiếp theo gom chính các thứ đó lại: rủi ro, điểm mở, và những gì đang chờ Anh.
