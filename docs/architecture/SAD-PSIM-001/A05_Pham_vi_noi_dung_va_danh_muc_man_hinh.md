# Giải pháp kiến trúc chi tiết — 53 biến thể và danh mục màn hình

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — 53 biến thể và danh mục màn hình |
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
| Part | 4 of 50 |
| Sections In This Part | §A.5.1 đến §A.5.6 |
| Depends On | A04 |
| Creation Order | 3 of 50 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của part | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Không đổi nội dung; đồng bộ phiên bản với cả bộ, theo PROP-FM-001 §7.4 | D-2 | — |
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
## A.5 Phạm vi nội dung: 53 biến thể và danh mục màn hình

Chương này cố định danh sách nội dung mà hệ thống phải hiển thị. Anh đã chốt phạm vi P1 + P2 + P3 ở Q3, tức 53 biến thể. Danh sách ở đây là đầu vào của ba chương về sau: C.7 viết signature cho từng biến thể, D.3 và D.4 viết phiếu đặc tả cho từng biến thể.

Nguồn của danh sách là Bảng B-2 ở Phụ lục B của SOU-PSIM-001 v0.3. Chương này không đổi danh sách đó; nó thêm quy tắc định danh, số màn hình, và nhu cầu về trace.

### A.5.1 Quy tắc định danh case, biến thể, màn hình và bước

Mọi thứ trong content plane cần một định danh ổn định, vì deep link, binding và signature đều trỏ tới chúng.

Hình A5-1 vẽ năm tầng của nội dung. Cách đọc: mỗi tầng chứa nhiều phần tử của tầng dưới; nhãn bên phải là ví dụ định danh.

**Hình A5-1 – Năm tầng định danh của nội dung**

```mermaid
flowchart TB
  G["Thế hệ<br/>4g hoặc 5g"] --> C["Case<br/>1 đến 11"]
  C --> V["Biến thể<br/>ví dụ 6a"]
  V --> S["Màn hình<br/>ví dụ completion"]
  S --> T["Bước<br/>ví dụ s22"]
  T --> P["Đường dẫn đầy đủ<br/>4g/6a/completion/s22"]
```

Theo Hình A5-1, một bước được định danh bằng đường dẫn bốn phần. Bảng A5-1 nêu quy tắc cho từng phần. Cách đọc: cột cuối là điều không được làm, để định danh không gãy về sau.

**Bảng A5-1 – Quy tắc định danh**

| Phần | Dạng viết | Quy tắc | Không được |
|---|---|---|---|
| Thế hệ | `4g`, `5g` | Chữ thường | Dùng `lte`, `nr`, `eps` |
| Case | `1` đến `11` | Số case của story; giống nhau ở hai thế hệ | Đánh số lại theo thế hệ |
| Biến thể | Số case kèm một chữ cái, ví dụ `6a` | Chữ cái lấy theo SOU-PSIM-001 Bảng B-2; chữ `a` luôn là luồng P1, trừ `1b` của 5GS cũng là P1 | Đổi chữ cái khi đổi phạm vi |
| Màn hình | Một từ tiếng Anh viết thường, ví dụ `main`, `preparation` | Biến thể có một màn hình thì dùng `main` | Dùng số thứ tự làm tên |
| Bước | `s` kèm số, ví dụ `s22` | Số theo thứ tự vẽ trên màn hình; bước chèn sau dùng hậu tố chữ, ví dụ `s22a` | Đánh số lại khi chèn bước |

Theo Bảng A5-1, định danh không mang nghĩa về phạm vi hay thứ tự viết. Một biến thể chuyển từ P3 lên P1 vẫn giữ nguyên định danh.

### A.5.2 Danh mục 24 biến thể của 4G EPS

Mục này liệt kê các biến thể của 4G EPS. Story 4G lấy từ chuỗi "LTE EMM Procedure" của Netmanias; procedure tham chiếu là TS 23.401.

Bảng A5-2 liệt kê 24 biến thể. Cách đọc: cột "Procedure" là procedure chính của TS 23.401; cột cuối là phạm vi theo SOU-PSIM-001. Số clause của TS 23.401 ở đây tôi ghi theo cấu trúc quen thuộc của spec và chưa đối chiếu trên bản Release 19; người soạn scenario cần kiểm lại.

**Bảng A5-2 – 24 biến thể của 4G EPS**

| ID | Tình huống | Procedure của TS 23.401 | Phạm vi |
|---|---|---|---|
| 1a | Bật máy lần đầu, UE dùng IMSI | Attach, clause 5.3.2.1 | P1 |
| 1c | UE dùng GUTI cũ, MME không còn context | Attach kèm Identity Request | P3 |
| 1d | UE dùng GUTI cũ, MME còn context | Attach, bỏ authentication và location update | P3 |
| 2a | UE tự rời mạng | UE-initiated Detach, clause 5.3.8.2 | P1 |
| 2b | Mạng cho UE rời mạng, báo được UE | MME-initiated Detach, explicit, clause 5.3.8.3 | P2 |
| 2c | Mạng xoá UE, không báo được UE | MME-initiated Detach, implicit | P2 |
| 2d | Thuê bao bị đổi hoặc khoá ở HSS | HSS-initiated Detach, clause 5.3.8.4 | P2 |
| 3a | UE không dùng dữ liệu một lúc | S1 Release do eNB khởi tạo, clause 5.3.5 | P1 |
| 3b | Lõi mạng chủ động giải phóng | S1 Release do MME khởi tạo | P2 |
| 4a | UE có dữ liệu uplink | UE triggered Service Request, clause 5.3.4.1 | P1 |
| 4b | Mạng có dữ liệu downlink | Network triggered Service Request, clause 5.3.4.3 | P2 |
| 5a | Hết timer định kỳ, không có dữ liệu | Periodic TAU, rồi S1 Release | P1 |
| 5b | Hết timer định kỳ, có dữ liệu chờ gửi | Periodic TAU với Active Flag | P3 |
| 6a | Handover qua lõi mạng | S1-based handover, cùng MME và S-GW, clause 5.5.1.2 | P1 |
| 6b | Handover trực tiếp giữa hai eNB | X2-based handover, cùng S-GW, clause 5.5.1.1 | P2 |
| 7a | UE rảnh, đổi cell trong TAI list | Cell reselection, TS 36.304 | P1 |
| 8a | Như 6a, rồi cập nhật vùng | S1-based handover, rồi TAU | P1 |
| 8b | Như 6b, rồi cập nhật vùng | X2-based handover, rồi TAU | P2 |
| 9a | UE rảnh, ra ngoài TAI list | Cell reselection, TAU, rồi S1 Release | P1 |
| 10a | Rời vùng phủ khi đang dùng dữ liệu | MME-initiated Detach, explicit | P1 |
| 10b | Rời vùng phủ khi đang rảnh | Các timer hết hạn, rồi implicit Detach | P2 |
| 10c | Mất sóng trước khi mạng kịp báo | S1 Release, rồi implicit Detach | P3 |
| 11a | Vào mạng ở MME mới, MME cũ còn context | Attach với GUTI cũ, Identification trên S10 | P1 |
| 11b | Vào mạng ở MME mới, không lấy được context | Attach kèm Identity Request, chạy đủ authentication | P3 |

Theo Bảng A5-2, 4G có 11 biến thể P1, 8 biến thể P2 và 5 biến thể P3. Case 7 và case 9 chỉ có một biến thể mỗi case.

### A.5.3 Danh mục 29 biến thể của 5GS, gồm nhóm RRC_INACTIVE

Mục này liệt kê các biến thể của 5GS. Anh đã chốt ở Q2 rằng 5GS kể lại cùng 11 cases. Procedure tham chiếu là TS 23.502; số clause lấy từ SOU-PSIM-001, nơi chúng đã được đối chiếu.

Bảng A5-3 liệt kê 29 biến thể. Cách đọc: dòng có ghi "RRC_INACTIVE" ở cột cuối thuộc nhóm màn hình riêng mà Anh đã chốt ở Q11.

**Bảng A5-3 – 29 biến thể của 5GS**

| ID | Tình huống | Procedure của TS 23.502 | Phạm vi |
|---|---|---|---|
| 1a | Bật máy lần đầu, UE dùng SUCI | Initial Registration, clause 4.2.2.2.2 | P1 |
| 1b | Thiết lập phiên dữ liệu đầu tiên | UE-requested PDU Session Establishment, clause 4.3.2.2.1 | P1 |
| 1c | UE dùng 5G-GUTI cũ, AMF hỏi lại danh tính | Initial Registration kèm Identity Request | P3 |
| 1d | UE dùng 5G-GUTI cũ, AMF còn context | Initial Registration, bỏ authentication | P3 |
| 2a | UE tự rời mạng | UE-initiated Deregistration, clause 4.2.2.3.2 | P1 |
| 2b | Mạng cho UE rời mạng, báo được UE | Network-initiated Deregistration do AMF, explicit, clause 4.2.2.3.3 | P2 |
| 2c | Mạng xoá UE, không báo được UE | Network-initiated Deregistration do AMF, implicit | P2 |
| 2d | Thuê bao bị đổi hoặc khoá ở UDM | Deregistration do UDM kích hoạt | P2 |
| 3a | UE không dùng dữ liệu một lúc | AN Release do NG-RAN khởi tạo, clause 4.2.6 | P1 |
| 3b | Lõi mạng chủ động giải phóng | AN Release do AMF khởi tạo | P2 |
| 3c | RAN giữ UE ở trạng thái tiết kiệm | Connection Inactive, clause 4.8.1.1 | P3, RRC_INACTIVE |
| 4a | UE có dữ liệu uplink | UE Triggered Service Request, clause 4.2.3.2 | P1 |
| 4b | Mạng có dữ liệu downlink | Network Triggered Service Request, clause 4.2.3.3 | P2 |
| 4c | UE đang RRC_INACTIVE cần gửi dữ liệu | UE Triggered Connection Resume, clause 4.8.2.2 | P3, RRC_INACTIVE |
| 4d | Mạng có dữ liệu cho UE đang RRC_INACTIVE | Network Triggered Connection Resume, clause 4.8.2.2a | P3, RRC_INACTIVE |
| 5a | Hết timer định kỳ, không có dữ liệu | Periodic Registration Update, rồi AN Release | P1 |
| 5b | Hết timer định kỳ, có dữ liệu chờ gửi | Periodic Registration Update kèm List Of PDU Sessions To Be Activated | P3 |
| 6a | Handover qua lõi mạng | N2 based handover, cùng AMF và UPF, clause 4.9.1.3 | P1 |
| 6b | Handover trực tiếp giữa hai gNB | Xn based handover, không đổi UPF, clause 4.9.1.2.2 | P2 |
| 7a | UE rảnh, đổi cell trong Registration Area | NR cell reselection ở RRC_IDLE, TS 38.304 | P1 |
| 7b | UE ở RRC_INACTIVE đổi cell | Cell reselection ở RRC_INACTIVE, có RNA Update | P3, RRC_INACTIVE |
| 8a | Như 6a, rồi cập nhật vùng | N2 based handover, rồi Mobility Registration Update | P1 |
| 8b | Như 6b, rồi cập nhật vùng | Xn based handover, rồi Mobility Registration Update | P2 |
| 9a | UE rảnh, ra ngoài Registration Area | Mobility Registration Update, rồi AN Release | P1 |
| 10a | Rời vùng phủ khi đang dùng dữ liệu | Network-initiated Deregistration, explicit | P1 |
| 10b | Rời vùng phủ khi đang rảnh | Các timer hết hạn, rồi implicit deregistration | P2 |
| 10c | Mất sóng trước khi mạng kịp báo | AN Release, rồi implicit deregistration | P3 |
| 11a | Vào mạng ở AMF mới, AMF cũ còn context | Initial Registration với 5G-GUTI, UEContextTransfer thành công; sau đó chạy lại 1b | P1 |
| 11b | Vào mạng ở AMF mới, không lấy được context | UEContextTransfer thất bại, Identity Request, chạy đủ authentication | P3 |

Theo Bảng A5-3, 5GS có 12 biến thể P1, 8 biến thể P2 và 9 biến thể P3. Bốn biến thể 3c, 4c, 4d và 7b tạo thành nhóm RRC_INACTIVE; chúng không có biến thể tương ứng ở 4G. Clause của 7b chưa được đối chiếu, như SOU-PSIM-001 đã ghi.

### A.5.4 Danh mục màn hình và phase

Một biến thể dài không vẽ vừa một màn hình. Mục này đề xuất số màn hình cho từng biến thể, để ước lượng được khối lượng soạn và khối lượng binding.

Quy tắc chia màn hình có ba điểm. Biến thể ngắn có một màn hình tên `main`. Handover chia theo phase của spec: `preparation`, `execution`, `completion`. Biến thể ghép, ví dụ handover rồi TAU, có thêm một màn hình cho procedure thứ hai.

Bảng A5-4 liệt kê số màn hình theo case. Cách đọc: mỗi ô ghi từng biến thể kèm số màn hình trong ngoặc; hai cột cuối là tổng của case đó.

**Bảng A5-4 – Số màn hình theo case và biến thể**

| Case | Biến thể 4G | Biến thể 5GS | Màn hình 4G | Màn hình 5GS |
|---|---|---|---|---|
| 1 | 1a (3), 1c (3), 1d (2) | 1a (2), 1b (1), 1c (2), 1d (1) | 8 | 6 |
| 2 | 2a, 2b, 2c, 2d (mỗi biến thể 1) | 2a, 2b, 2c, 2d (mỗi biến thể 1) | 4 | 4 |
| 3 | 3a (1), 3b (1) | 3a (1), 3b (1), 3c (1) | 2 | 3 |
| 4 | 4a (1), 4b (1) | 4a, 4b, 4c, 4d (mỗi biến thể 1) | 2 | 4 |
| 5 | 5a (1), 5b (1) | 5a (1), 5b (1) | 2 | 2 |
| 6 | 6a (3), 6b (3) | 6a (2), 6b (1) | 6 | 3 |
| 7 | 7a (1) | 7a (1), 7b (1) | 1 | 2 |
| 8 | 8a (4), 8b (4) | 8a (3), 8b (2) | 8 | 5 |
| 9 | 9a (1) | 9a (1) | 1 | 1 |
| 10 | 10a, 10b, 10c (mỗi biến thể 1) | 10a, 10b, 10c (mỗi biến thể 1) | 3 | 3 |
| 11 | 11a (3), 11b (3) | 11a (2), 11b (2) | 6 | 4 |
| Tổng | 24 biến thể | 29 biến thể | 43 | 37 |

Theo Bảng A5-4, 53 biến thể cần khoảng 80 màn hình: 43 cho 4G và 37 cho 5GS. Attach của 4G có ba màn hình: nhận diện và bảo mật, location update và tạo session, hoàn tất. Registration của 5GS có hai màn hình: xác thực và bảo mật, rồi đăng ký với UDM và policy. Con số này là đề xuất; người soạn có thể gộp hoặc tách màn hình mà không đổi định danh của biến thể.

### A.5.5 Ma trận giao diện và giao thức theo biến thể

Mục này cho biết mỗi case chạm tới giao diện nào. Ma trận quyết định ba việc: lifeline của màn hình, protocol adapter của pipeline, và điểm bắt gói cần có.

Bảng A5-5 là ma trận của 4G EPS. Cách đọc: dấu "●" nghĩa là luồng P1 của case có message trên giao diện đó; dấu "○" nghĩa là chỉ một số biến thể có.

**Bảng A5-5 – Giao diện theo case của 4G EPS**

| Case | S1-MME: S1AP và NAS-EPS | S11 và S5: GTPv2-C | S6a: Diameter | Gx: Diameter | X2: X2AP | S10: GTPv2-C | S1-U: GTP-U |
|---|---|---|---|---|---|---|---|
| 1 | ● | ● | ● | ● | | | |
| 2 | ● | ● | ○ ở 2d | ● | | | |
| 3 | ● | ● | | | | | |
| 4 | ● | ● | | | | | |
| 5 | ● | ○ ở 5b | | | | | |
| 6 | ● | ● | | | ○ ở 6b | | ● End Marker |
| 7 | | | | | | | |
| 8 | ● | ● | | | ○ ở 8b | | ● End Marker |
| 9 | ● | | | | | | |
| 10 | ● | ● | ○ | ● | | | |
| 11 | ● | ● | ● | ● | | ● ở 11a | |

Bảng A5-6 là ma trận của 5GS. Cách đọc: như Bảng A5-5; cột SBI gộp các service của AUSF, UDM, PCF, SMF và AMF.

**Bảng A5-6 – Giao diện theo case của 5GS**

| Case | N2: NGAP và NAS-5GS | SBI: HTTP/2 | N4: PFCP | Xn: XnAP | N3: GTP-U |
|---|---|---|---|---|---|
| 1 | ● | ● AUSF, UDM, PCF; thêm SMF ở 1b | ○ ở 1b | | |
| 2 | ● | ● SMF, PCF, UDM | ● | | |
| 3 | ● | ● SMF | ● | | |
| 4 | ● | ● SMF; thêm AMF ở 4b | ● | ○ ở 4c, 4d | |
| 5 | ● | ○ ở 5b | ○ ở 5b | | |
| 6 | ● | ● SMF | ● | ○ ở 6b | ● End Marker |
| 7 | | | | ○ ở 7b | |
| 8 | ● | ● SMF, UDM | ● | ○ ở 8b | ● End Marker |
| 9 | ● | ○ | | | |
| 10 | ● | ● SMF, PCF, UDM | ● | | |
| 11 | ● | ● AMF cũ, AUSF, UDM, PCF | ○ khi chạy 1b | | |

Theo Bảng A5-5 và Bảng A5-6, S1-MME và N2 có mặt ở mọi case có signalling. Đây là lý do giả định AS-02 coi hai giao diện này là mức tối thiểu của một trace. Ở 5GS, SBI có mặt ở gần như mọi case, nên việc đọc được SBI quyết định chất lượng của cả phần 5GS.

### A.5.6 Ma trận nhu cầu trace và khả năng có gói tin

Không phải bước nào trên diagram cũng có gói tin trong trace lõi. Mục này dự báo trước bước nào sẽ mang trạng thái NO_PACKET hoặc CIPHERED, để Anh không bất ngờ khi xem kết quả binding.

Bảng A5-7 phân loại bước theo khả năng có gói tin. Cách đọc: cột giữa là điều kiện để bước đó có bằng chứng; cột cuối là trạng thái binding thường gặp khi điều kiện không đạt.

**Bảng A5-7 – Khả năng có gói tin theo loại bước**

| Loại bước | Điều kiện để có bằng chứng | Trạng thái khi không đạt |
|---|---|---|
| RRC trên Uu | Có log phía UE hoặc phía RAN; trace lõi không có | NO_PACKET |
| NAS trước Security Mode | Luôn đọc được | — |
| NAS sau Security Mode | Thuật toán null, hoặc có key theo X-3 | CIPHERED |
| S1AP, NGAP | Bắt ở S1-MME hoặc N2 | NO_PACKET |
| GTPv2-C, PFCP | Bắt ở S11, S5, S10 hoặc N4 | NO_PACKET |
| Diameter | Bắt ở S6a hoặc Gx | NO_PACKET |
| SBI | Bắt từ đầu kết nối, có key log nếu dùng TLS | CIPHERED |
| X2AP, XnAP | Bắt ở phía RAN | NO_PACKET |
| End Marker trên GTP-U | Bắt ở S1-U hoặc N3 | NO_PACKET |
| Timer và hành động cục bộ | Không bao giờ có gói | NO_PACKET |

Bảng A5-8 áp dụng phân loại trên cho từng case. Cách đọc: cột giữa là các điểm bắt tối thiểu cho luồng P1; cột cuối là chỗ yếu đã biết.

**Bảng A5-8 – Điểm bắt tối thiểu và chỗ yếu theo case**

| Case | Điểm bắt tối thiểu cho luồng P1 | Chỗ yếu đã biết |
|---|---|---|
| 1 | 4G: S1-MME, S6a, S11, S5, Gx. 5GS: N2, SBI, N4 | Nhiều bước RRC; 5GS phụ thuộc SBI |
| 2 | Như case 1 | 2d hiếm gặp trong trace thật |
| 3 | 4G: S1-MME, S11. 5GS: N2, SBI, N4 | 3c gần như chỉ có RRC |
| 4 | 4G: S1-MME, S11. 5GS: N2, SBI, N4 | 4c và 4d chủ yếu là RRC và XnAP |
| 5 | S1-MME hoặc N2 | Bước chờ timer không có gói |
| 6 | Như case 4, thêm S1-U hoặc N3 | 6b cần bắt X2 hoặc Xn ở phía RAN |
| 7 | Không có | 7a không có gói nào ở lõi mạng |
| 8 | Như case 6 | Như case 6 |
| 9 | S1-MME hoặc N2 | Bước reselection không có gói |
| 10 | Như case 2 | 10b chủ yếu là timer |
| 11 | Như case 1, thêm S10 hoặc SBI giữa hai AMF | Cần trace phủ cả hai MME hoặc hai AMF |

Theo Bảng A5-7 và Bảng A5-8, có ba nhóm màn hình sẽ có ít bằng chứng dù trace tốt: case 7, biến thể 10b, và nhóm RRC_INACTIVE. Với các màn hình này, giá trị nằm ở diagram và ở tab Spec của popup, không nằm ở gói tin. Đây là hệ quả của nguyên tắc N1: bước nào cũng được vẽ, kể cả khi không có gói.

Tóm lại, chương A.5 cố định 53 biến thể, khoảng 80 màn hình, và các giao diện mà từng case cần. Chương B.1 nêu các quyết định kiến trúc được đưa ra để phục vụ phạm vi này.
