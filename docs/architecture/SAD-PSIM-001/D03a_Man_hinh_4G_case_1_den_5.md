# Giải pháp kiến trúc chi tiết — Màn hình 4G, case 1 đến 5

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Màn hình 4G, case 1 đến 5 |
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
| Part | 24 of 50 |
| Sections In This Part | §D.3.1 đến §D.3.6 |
| Depends On | D01, A05 |
| Creation Order | 27 of 50 |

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
| 1.21 | 2026-12-30 | Author Agent (Claude) | Bảng của 4g/1a và 4g/4a theo nội dung đã duyệt | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Bảng D3-8: thêm bước s12a | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | Bảng D3-13: T3412 chạy lại khi UE về idle, bỏ lifeline `sgw`; Bảng D3-2 có loại N | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## D.3 Đặc tả màn hình 4G EPS: 24 biến thể

Chương này đặc tả nội dung của 24 biến thể 4G: mỗi biến thể có những màn hình nào, và mỗi màn hình có những bước nào. Nó là cầu nối giữa danh mục ở chương A.5, nơi chỉ có tên của biến thể, và các file YAML mà Content Author sẽ viết theo chương D.1.

Chương được chia thành hai part. Part này gồm mẫu phiếu đặc tả và các case 1 đến 5, tức 13 biến thể. Part sau gồm các case 6 đến 11, tức 11 biến thể.

Cần nói rõ mức tin cậy của nội dung, theo quy tắc nhãn bằng chứng ở mục A.2.4. Các luồng dưới đây được viết từ hiểu biết của tôi về TS 23.401 và các spec liên quan. Tôi không có bản Release 19 của spec trong lúc soạn, và không đối chiếu được từng bước. Vì vậy mọi bảng bước trong chương này có nhãn **Đề xuất — chờ duyệt**, và phải được Content Author đối chiếu với spec khi soạn file YAML; mục D.6.4 đặt bước đó vào quy trình. Điều tôi đã kiểm là tên của loại message: mọi message của S1AP, NAS-EPS, GTPv2-C và Diameter trong các bảng đều có mã trong Bảng Z1-8.

Chương này không lặp lại ví dụ đầy đủ của biến thể 3a; ví dụ đó ở mục D.1.8.

### D.3.1 Mẫu phiếu đặc tả biến thể

Mỗi biến thể được mô tả bằng một phiếu có cùng cấu trúc. Mục này nêu cấu trúc đó và cách đọc bảng bước.

Bảng D3-1 nêu các phần của một phiếu. Cách đọc: cột "Thành trường nào của YAML" nối phiếu với lược đồ ở Phụ lục Z.2.1.

**Bảng D3-1 – Các phần của phiếu đặc tả biến thể**

| Phần của phiếu | Nội dung | Thành trường nào của YAML |
|---|---|---|
| Dòng đầu | Mã, tình huống, procedure, phạm vi | `variant`, `summary`, `spec_refs`, `scope` |
| Trạng thái | Trước và sau, theo các khoá của Bảng D2-4 | `before`, `after` |
| Màn hình | Tên các màn hình và lifeline | `screens[].key`, `screens[].lifelines` |
| Bảng bước | Các bước theo thứ tự | `screens[].steps` |
| Dấu hiệu | Điều phân biệt biến thể này với biến thể cùng họ | Signature, ở Phụ lục Z.3 |
| Nhu cầu trace | Giao diện phải được bắt để các bước có gói | Không vào YAML; dùng cho Phụ lục Z.4 |

Theo Bảng D3-1, phiếu không chứa lời giải thích từng bước và không chứa `key_ies` đầy đủ. Hai thứ đó là công soạn thảo của Content Author. Phiếu chỉ chốt bộ khung: bước nào, giữa ai với ai, trên giao diện nào.

Bảng bước dùng năm cột. Bảng D3-2 giải thích các ký hiệu. Cách đọc: đây là chú giải cho mọi bảng bước của chương D.3 và D.4.

**Bảng D3-2 – Ký hiệu trong bảng bước**

| Cột | Ký hiệu | Ý nghĩa |
|---|---|---|
| Bước | `s1`, `s2`, và tiếp theo | Step id trong màn hình; đánh số lại từ `s1` ở mỗi màn hình |
| Loại | M, A, T, S, U, N | Step loại `message`, `action`, `timer`, `state`, `tunnel`, `note` |
| Từ và tới | Khoá lifeline hoặc vai, ví dụ `ue`, `enb`, `mme` | `from` và `to`; với loại khác M, là `at` hoặc `between` |
| Giao diện | Tên giao diện theo Bảng C5-6; `Uu` cho giao diện vô tuyến | `interface` |
| Ghi chú | "kq" | Không quan sát được: `observable` là `false` |
| Ghi chú | "tc" | Tuỳ chọn: `optional` là `true` |

Theo Bảng D3-2, tên chuẩn của loại message không được ghi riêng trong bảng bước. Nó suy ra từ tên message theo quy tắc ở mục C.5.1: tiền tố giao thức, rồi tên viết liền. Ví dụ, "Create Session Request" trên S11 là `gtpv2.CreateSessionRequest`; "Update Location Request" trên S6a là `diameter.s6a.UpdateLocationRequest`.

Hai quy ước về cách vẽ, áp dụng cho mọi phiếu:

- Một message NAS được ghi là một bước từ `ue` tới `mme`, hoặc ngược lại, theo mục D.1.4. Message S1AP mang nó không phải là bước riêng, trừ khi message S1AP đó có ý nghĩa riêng trong procedure, như Initial Context Setup Request.
- Message RRC trên Uu được ghi khi nó cần cho người xem hiểu luồng. Chúng luôn có "kq".

Với biến thể khác biến thể P1 của cùng case ở vài bước, phiếu chỉ ghi phần khác, dưới dạng một bảng thay đổi. Cách này giữ cho chương ngắn và làm nổi bật đúng điều phân biệt các biến thể.

Hình D3-1 tóm tắt cách 13 biến thể của part này khác nhau. Cách đọc: đi từ trái sang phải; mỗi hình thoi là câu hỏi phân biệt các biến thể của một case, và là cơ sở của discriminator ở Bảng C7-2.

**Hình D3-1 – Câu hỏi phân biệt các biến thể của case 1 đến 5**

```mermaid
flowchart LR
  C1{"Case 1: UE gửi định danh gì, và MME còn context không?"}
  C2{"Case 2: ai khởi đầu, và UE có được báo không?"}
  C3{"Case 3: ai khởi đầu?"}
  C4{"Case 4: dữ liệu đến từ phía nào?"}
  C5{"Case 5: Active Flag có được đặt không?"}
  V1A["1a: IMSI"]
  V1C["1c: GUTI, MME mất context"]
  V1D["1d: GUTI, MME còn context"]
  V2A["2a: UE khởi đầu"]
  V2B["2b: MME khởi đầu, có báo UE"]
  V2C["2c: MME khởi đầu, không báo UE"]
  V2D["2d: HSS khởi đầu"]
  V3A["3a: eNB"]
  V3B["3b: MME"]
  V4A["4a: uplink, từ UE"]
  V4B["4b: downlink, từ mạng"]
  V5A["5a: không, rồi S1 Release"]
  V5B["5b: có, UE ở lại connected"]
  C1 --> V1A
  C1 --> V1C
  C1 --> V1D
  C2 --> V2A
  C2 --> V2B
  C2 --> V2C
  C2 --> V2D
  C3 --> V3A
  C3 --> V3B
  C4 --> V4A
  C4 --> V4B
  C5 --> V5A
  C5 --> V5B
```

Theo Hình D3-1, mỗi case có đúng một câu hỏi phân biệt. Các mục sau trả lời câu hỏi đó bằng bước cụ thể.

### D.3.2 Case 1: 1a, 1c, 1d

Case 1 là lần bật máy đầu tiên: UE từ trạng thái off thành connected, và có một phiên PDN mặc định. Đây là procedure dài nhất của 4G, vì nó chạm tới mọi node. Ba biến thể khác nhau ở cách mạng nhận ra UE.

**Biến thể 1a.** UE gửi IMSI. Mạng chạy đủ xác thực, cập nhật vị trí và tạo phiên. Phạm vi P1. Trạng thái đi từ `off` sang `connected`. Có ba màn hình: `security`, `session` và `completion`. Lifeline: `ue`, `enb`, `mme`, `sgw`, `pgw`, `hss`, `pcrf`.

Bảng D3-3 liệt kê các bước của màn hình `security`. Cách đọc: theo Bảng D3-2.

**Bảng D3-3 – Biến thể 4g/1a, màn hình security**

| Bước | Loại | Từ và tới | Giao diện | Nội dung | Ghi chú |
|---|---|---|---|---|---|
| s1 | M | ue → enb | Uu | RRC Connection Setup, ba message | kq |
| s2 | M | ue → mme | NAS | Attach Request, kèm PDN Connectivity Request | Đi trong Initial UE Message |
| s3 | M | enb → mme | S1-MME | Initial UE Message | Mang bước s2 |
| s4 | M | mme → hss | S6a | Authentication Information Request | |
| s5 | M | hss → mme | S6a | Authentication Information Answer | Mang vector xác thực |
| s6 | M | mme → ue | NAS | Authentication Request | |
| s7 | M | ue → mme | NAS | Authentication Response | |
| s8 | M | mme → ue | NAS | Security Mode Command | Chọn thuật toán; theo mục C.3.2 |
| s9 | M | ue → mme | NAS | Security Mode Complete | Từ đây NAS có thể bị mã hoá |
| s10 | M | mme → ue | NAS | ESM Information Request | tc |
| s11 | M | ue → mme | NAS | ESM Information Response | tc |

Theo Bảng D3-3, màn hình này kết thúc khi UE và MME có chung ngữ cảnh bảo mật. Bước s8 là điểm mốc cho việc giải mã: mọi message NAS sau s9 cần key nếu mạng không dùng EEA0.

Bảng D3-4 liệt kê các bước của màn hình `session`.

**Bảng D3-4 – Biến thể 4g/1a, màn hình session**

| Bước | Loại | Từ và tới | Giao diện | Nội dung | Ghi chú |
|---|---|---|---|---|---|
| s1 | M | mme → hss | S6a | Update Location Request | |
| s2 | M | hss → mme | S6a | Update Location Answer | Mang dữ liệu thuê bao |
| s3 | M | mme → sgw | S11 | Create Session Request | |
| s4 | M | sgw → pgw | S5/S8 | Create Session Request | |
| s5 | M | pgw → pcrf | Gx | Credit Control Request, loại initial | |
| s6 | M | pcrf → pgw | Gx | Credit Control Answer | Mang luật chính sách |
| s7 | A | pgw | — | Cấp địa chỉ IP cho UE | |
| s8 | M | pgw → sgw | S5/S8 | Create Session Response | |
| s9 | U | sgw, pgw | — | S5 bearer được thiết lập | |
| s10 | M | sgw → mme | S11 | Create Session Response | Mang TEID uplink của S-GW |

Theo Bảng D3-4, màn hình này là nơi các định danh của phiên được cấp. Mục C.6.2 dùng chính các message này để dựng identity graph ở Hình C6-1.

Bảng D3-5 liệt kê các bước của màn hình `completion`.

**Bảng D3-5 – Biến thể 4g/1a, màn hình completion**

| Bước | Loại | Từ và tới | Giao diện | Nội dung | Ghi chú |
|---|---|---|---|---|---|
| s1 | M | mme → enb | S1-MME | Initial Context Setup Request | Mang bước s2 |
| s2 | M | mme → ue | NAS | Attach Accept, kèm Activate Default EPS Bearer Context Request | Mang GUTI và TAI list |
| s3 | M | enb → ue | Uu | AS Security Mode Command và RRC Connection Reconfiguration | kq |
| s4 | M | enb → mme | S1-MME | UE Capability Info Indication | tc |
| s5 | M | enb → mme | S1-MME | Initial Context Setup Response | Mang TEID downlink của eNB |
| s6 | M | ue → mme | NAS | Attach Complete, kèm Activate Default EPS Bearer Context Accept | Đi trong Uplink NAS Transport |
| s7 | M | mme → sgw | S11 | Modify Bearer Request | Báo TEID của eNB cho S-GW |
| s8 | M | sgw → mme | S11 | Modify Bearer Response | |
| s9 | U | enb, sgw | — | S1 bearer được thiết lập | |
| s10 | S | ue | — | EMM-REGISTERED, ECM-CONNECTED, RRC-CONNECTED | |

Theo Bảng D3-5, ba màn hình của 1a có tổng cộng 31 bước, trong đó 25 bước là message quan sát được trên mạng lõi. Với một trace có đủ S1-MME, S6a, S11, S5 và Gx, cả 25 bước có thể ở trạng thái BOUND, nếu NAS đọc được.

**Biến thể 1c.** UE gửi GUTI cũ, nhưng MME không còn context của GUTI đó. MME phải hỏi lại danh tính. Phạm vi P3. Trạng thái và màn hình như 1a. Bảng D3-6 nêu phần khác so với 1a. Cách đọc: cột "Thay đổi" mô tả so với Bảng D3-3.

**Bảng D3-6 – Biến thể 4g/1c, thay đổi so với 1a**

| Màn hình | Vị trí | Thay đổi |
|---|---|---|
| `security` | s2 | Attach Request mang GUTI, không mang IMSI |
| `security` | Sau s3 | Thêm `s3a`: Identity Request, từ `mme` tới `ue`, loại định danh là IMSI |
| `security` | Sau `s3a` | Thêm `s3b`: Identity Response, từ `ue` tới `mme`, mang IMSI |
| `session`, `completion` | — | Không đổi |

Theo Bảng D3-6, 1c chỉ thêm hai message. Dấu hiệu của nó là cặp Identity Request và Response, cùng việc không có message nào trên S10, theo Bảng C7-2. Hai bước mới dùng hậu tố chữ, theo quy tắc ở Bảng A5-1, để các bước chung với 1a giữ cùng số.

**Biến thể 1d.** UE gửi GUTI cũ, và MME vẫn còn context cùng ngữ cảnh bảo mật. MME bỏ qua xác thực và cập nhật vị trí. Phạm vi P3. Có hai màn hình: `session` và `completion`. Bảng D3-7 nêu phần khác.

**Bảng D3-7 – Biến thể 4g/1d, thay đổi so với 1a**

| Màn hình | Vị trí | Thay đổi |
|---|---|---|
| `security` | Cả màn hình | Không có. Ba bước đầu, là RRC Connection Setup, Attach Request và Initial UE Message, chuyển sang đầu màn hình `session` |
| `session` | Attach Request | Mang GUTI; được bảo vệ toàn vẹn bằng ngữ cảnh đã có |
| `session` | Sau Initial UE Message | Thêm một step `action` tại `mme`: kiểm toàn vẹn thành công, dùng lại context |
| `session` | Update Location Request và Answer | Không có |
| `completion` | — | Không đổi |

Theo Bảng D3-7, 1d là luồng ngắn nhất của case 1. Dấu hiệu của nó là sự vắng mặt: không có Authentication Request, và không có Update Location Request trên S6a. Sự vắng mặt chỉ kiểm được khi trace có S6a; nếu không, 1d và 1a không phân biệt được ở phần này.

Nhu cầu trace của case 1: S1-MME cho mọi biến thể; thêm S6a để phân biệt 1d; thêm S11, S5 và Gx để màn hình `session` có gói.

### D.3.3 Case 2: 2a, 2b, 2c, 2d

Case 2 là việc rời mạng: UE về trạng thái `off`, và phiên PDN bị xoá. Bốn biến thể khác nhau ở bên khởi đầu, và ở việc UE có được báo hay không. Mỗi biến thể có một màn hình, tên `main`. Lifeline: `ue`, `enb`, `mme`, `sgw`, `pgw`, `pcrf`, và `hss` với 2d.

**Biến thể 2a.** UE tự rời mạng, ví dụ khi tắt máy. Phạm vi P1. Trạng thái đi từ `connected` sang `off`. Bảng D3-8 liệt kê các bước.

**Bảng D3-8 – Biến thể 4g/2a, màn hình main**

| Bước | Loại | Từ và tới | Giao diện | Nội dung | Ghi chú |
|---|---|---|---|---|---|
| s1 | M | ue → mme | NAS | Detach Request | Mang cờ switch off |
| s2 | M | mme → sgw | S11 | Delete Session Request | |
| s3 | M | sgw → pgw | S5/S8 | Delete Session Request | |
| s4 | M | pgw → pcrf | Gx | Credit Control Request, loại termination | |
| s5 | M | pcrf → pgw | Gx | Credit Control Answer | |
| s6 | M | pgw → sgw | S5/S8 | Delete Session Response | |
| s7 | U | sgw, pgw | — | S5 bearer bị giải phóng | |
| s8 | M | sgw → mme | S11 | Delete Session Response | |
| s9 | M | mme → ue | NAS | Detach Accept | tc: không gửi khi UE báo switch off |
| s10 | M | mme → enb | S1-MME | UE Context Release Command | Cause là detach |
| s11 | M | enb → ue | Uu | RRC Connection Release | kq |
| s12 | M | enb → mme | S1-MME | UE Context Release Complete | |
| s12a | U | enb, sgw | — | S1 bearer bị giải phóng | |
| s13 | S | ue | — | EMM-DEREGISTERED | |

Theo Bảng D3-8, các bước s10 đến s12 giống phần cuối của S1 Release ở biến thể 3a. Đây là trường hợp chồng lấn giữa hai họ mà Bảng C7-4 đã nêu: họ `detach` giữ các message này, và ứng viên của họ `s1-release` bị huỷ.

**Biến thể 2b, 2c và 2d.** Bảng D3-9 nêu phần khác của ba biến thể còn lại so với 2a. Cách đọc: mỗi dòng là một thay đổi; các bước không được nhắc thì giữ nguyên.

**Bảng D3-9 – Biến thể 4g/2b, 2c, 2d, thay đổi so với 2a**

| Biến thể | Tình huống | Thay đổi |
|---|---|---|
| 2b, P2 | MME chủ động cho UE rời mạng, và báo được UE | s1 đổi chiều: Detach Request từ `mme` tới `ue`, mang loại detach. s9 đổi chiều: Detach Accept từ `ue` tới `mme`, và không còn là tuỳ chọn. Thêm ở đầu một step `action` tại `mme`: quyết định detach |
| 2c, P2 | MME xoá UE mà không báo, vì không liên lạc được | Bỏ s1 và s9. Bỏ s10 đến s12 khi UE đang idle. Thêm ở đầu một step `action` tại `mme`: quyết định implicit detach. Trạng thái trước là `idle` |
| 2d, P2 | Thuê bao bị rút ở HSS | Như 2b, và thêm hai bước: ở đầu, Cancel Location Request từ `hss` tới `mme` trên S6a, với loại là rút đăng ký; trước phần giải phóng S1, Cancel Location Answer từ `mme` tới `hss` |

Theo Bảng D3-9, bốn biến thể dùng chung phần lõi: xoá phiên trên S11, S5 và Gx. Chúng khác nhau ở hai đầu của luồng. Biến thể 2c là biến thể duy nhất không có message NAS; với một trace chỉ có S1-MME, nó không để lại dấu vết nào.

Nhu cầu trace của case 2: S1-MME cho 2a, 2b và 2d; S11 là bắt buộc cho 2c; S6a là bắt buộc cho 2d.

### D.3.4 Case 3: 3a, 3b

Case 3 là việc giải phóng kết nối khi UE không dùng dữ liệu: UE từ `connected` sang `idle`, và phiên PDN được giữ. Hai biến thể khác nhau ở bên khởi đầu. Mỗi biến thể có một màn hình `main`.

**Biến thể 3a.** eNB khởi đầu. Phạm vi P1. Phiếu của nó là ví dụ đầy đủ ở mục D.1.8, với chín bước. Phần này không lặp lại.

**Biến thể 3b.** MME khởi đầu, ví dụ sau một procedure signalling mà không cần giữ kết nối. Phạm vi P2. Bảng D3-10 nêu phần khác so với ví dụ ở mục D.1.8.

**Bảng D3-10 – Biến thể 4g/3b, thay đổi so với 3a**

| Vị trí | Thay đổi |
|---|---|
| s1 | Step `action` chuyển từ `enb` sang `mme`: MME quyết định giải phóng |
| s2 | Không có: không có UE Context Release Request |
| s3, s4 | Release Access Bearers Request và Response thành tuỳ chọn: chỉ có khi S1 bearer đã được thiết lập |
| s6 | Cause của UE Context Release Command do MME tự đặt |
| Phase | Hai phase thay cho ba: giải phóng bearer, giải phóng kết nối |

Theo Bảng D3-10, dấu hiệu của 3b là sự vắng mặt của UE Context Release Request. Biến thể này thường xuất hiện như một instance con: phần cuối của 5a và 9a là một S1 Release do MME khởi đầu, theo Bảng C7-4.

Nhu cầu trace của case 3: S1-MME là đủ để nhận ra cả hai biến thể; S11 để hai bước về bearer có gói.

### D.3.5 Case 4: 4a, 4b

Case 4 là việc quay lại hoạt động: UE từ `idle` sang `connected`, và S1 bearer được dựng lại. Hai biến thể khác nhau ở nguyên nhân: UE có dữ liệu để gửi, hoặc mạng có dữ liệu cho UE. Mỗi biến thể có một màn hình `main`. Lifeline: `ue`, `enb`, `mme`, `sgw`, `pgw`.

**Biến thể 4a.** UE có dữ liệu uplink. Phạm vi P1. Bảng D3-11 liệt kê các bước.

**Bảng D3-11 – Biến thể 4g/4a, màn hình main**

| Bước | Loại | Từ và tới | Giao diện | Nội dung | Ghi chú |
|---|---|---|---|---|---|
| s1 | A | ue | — | Có dữ liệu uplink cần gửi | |
| s2 | M | ue → enb | Uu | RRC Connection Setup | kq |
| s3 | M | ue → mme | NAS | Service Request | Header loại 12; theo Bảng C3-3 |
| s4 | M | enb → mme | S1-MME | Initial UE Message | Mang s3 và S-TMSI |
| s5 | M | mme → ue | NAS | Authentication Request | tc |
| s5a | M | ue → mme | NAS | Authentication Response | tc |
| s6 | M | mme → enb | S1-MME | Initial Context Setup Request | Mang TEID uplink của S-GW |
| s7 | M | enb → ue | Uu | AS Security Mode Command và RRC Connection Reconfiguration | kq |
| s8 | M | enb → mme | S1-MME | Initial Context Setup Response | Mang TEID downlink của eNB |
| s9 | M | mme → sgw | S11 | Modify Bearer Request | |
| s10 | M | sgw → mme | S11 | Modify Bearer Response | |
| s11 | U | enb, sgw | — | S1 bearer được thiết lập lại | |
| s12 | S | ue | — | ECM-CONNECTED, RRC-CONNECTED | |

Theo Bảng D3-11, Service Request không có message trả lời ở tầng NAS. Việc S1 bearer được dựng, ở bước s6 đến s8, chính là câu trả lời. Đây là điểm mà người mới học hay hỏi, và là một chỗ tốt cho lời giải thích của Content Author. Hai bước s5 và s5a là một cặp tuỳ chọn: MME có thể bỏ qua xác thực.

**Biến thể 4b.** Mạng có dữ liệu downlink cho UE đang idle. Phạm vi P2. Luồng là 4a, với một phần đứng trước. Bảng D3-12 nêu phần thêm.

**Bảng D3-12 – Biến thể 4g/4b, các bước đứng trước luồng của 4a**

| Bước | Loại | Từ và tới | Giao diện | Nội dung | Ghi chú |
|---|---|---|---|---|---|
| s1 | A | sgw | — | Dữ liệu downlink tới; S-GW giữ lại | Thay cho s1 của 4a |
| s1a | M | sgw → mme | S11 | Downlink Data Notification | |
| s1b | M | mme → sgw | S11 | Downlink Data Notification Acknowledge | |
| s1c | M | mme → enb | S1-MME | Paging | Gửi tới mọi eNB của TAI list |
| s1d | M | enb → ue | Uu | Paging | kq |
| s2 đến s12 | — | — | — | Như 4a | |
| s13 | U | sgw, enb | — | S-GW gửi dữ liệu đã giữ | Thêm ở cuối |

Theo Bảng D3-12, dấu hiệu của 4b là cặp Downlink Data Notification và message Paging đứng trước Service Request, theo Bảng C7-2. Bước s1c có một đặc điểm cần lưu ý khi bind: Paging được gửi tới nhiều eNB, nên trace có thể có nhiều bản. Step này cần `multi`, và sẽ ở trạng thái BOUND_MULTI.

Nhu cầu trace của case 4: S1-MME cho cả hai; S11 là bắt buộc để phân biệt 4b.

### D.3.6 Case 5: 5a, 5b

Case 5 là việc UE đang idle báo định kỳ rằng nó còn đó. Trạng thái đầu và cuối đều là `idle` với 5a. Hai biến thể khác nhau ở việc UE có dữ liệu chờ gửi hay không.

**Biến thể 5a.** UE không có dữ liệu. Sau khi cập nhật xong, mạng giải phóng kết nối ngay. Phạm vi P1. Có một màn hình `main`. Lifeline: `ue`, `enb`, `mme`. Bảng D3-13 liệt kê các bước.

**Bảng D3-13 – Biến thể 4g/5a, màn hình main**

| Bước | Loại | Từ và tới | Giao diện | Nội dung | Ghi chú |
|---|---|---|---|---|---|
| s1 | T | ue | — | Timer T3412 hết hạn | |
| s2 | M | ue → enb | Uu | RRC Connection Setup | kq |
| s3 | M | ue → mme | NAS | Tracking Area Update Request | Loại là periodic; Active Flag bằng 0 |
| s4 | M | enb → mme | S1-MME | Initial UE Message | Mang s3 |
| s5 | S | ue | — | ECM-CONNECTED, trong chốc lát | |
| s6 | M | mme → ue | NAS | Tracking Area Update Accept | Có thể cấp GUTI mới |
| s7 | M | ue → mme | NAS | Tracking Area Update Complete | tc: chỉ khi có GUTI mới |
| s9 | M | mme → enb | S1-MME | UE Context Release Command | |
| s10 | M | enb → ue | Uu | RRC Connection Release | kq |
| s11 | M | enb → mme | S1-MME | UE Context Release Complete | |
| s12 | S | ue | — | ECM-IDLE, RRC-IDLE | |
| s12a | T | ue | — | Timer T3412 chạy lại từ đầu | Khi UE về idle |

Theo Bảng D3-13, 5a là một biến thể ghép, theo Bảng C7-4: một TAU, rồi một S1 Release do MME khởi đầu. Không có bước nào trên S11, vì S1 bearer không được dựng. Hai step loại `state`, ở s5 và s12, làm cho phép kiểm trạng thái ở Hình D1-2 qua được: UE sang connected rồi về idle.

Biến thể này dùng step loại `timer`, ở s1 và s12a. T3412 là lý do procedure chạy, và không có gói tin nào cho thấy nó. Timer chỉ chạy lại khi UE về idle, không phải khi UE nhận Tracking Area Update Accept. Đây là một ví dụ về giá trị của nội dung soạn sẵn so với trace thô.

**Biến thể 5b.** UE có dữ liệu chờ gửi, nên đặt Active Flag. Mạng dựng S1 bearer trong cùng procedure, và UE ở lại trạng thái `connected`. Phạm vi P3. Bảng D3-14 nêu phần khác so với 5a.

**Bảng D3-14 – Biến thể 4g/5b, thay đổi so với 5a**

| Vị trí | Thay đổi |
|---|---|
| s3 | Active Flag bằng 1 |
| s6 | Tracking Area Update Accept đi trong Initial Context Setup Request, không đi trong Downlink NAS Transport |
| Sau s6 | Thêm các bước dựng bearer như s6 đến s11 của 4a: Initial Context Setup Request và Response, Modify Bearer Request và Response, và step `tunnel` |
| s9 đến s12a | Không có: kết nối không bị giải phóng |
| Trạng thái sau | `connected` |

Theo Bảng D3-14, 5b kết thúc ở trạng thái khác với 5a. Trên đồ thị ở Hình D2-3, 5a là vòng tự nối trên idle, còn 5b là một cạnh từ idle sang connected. Story đi theo 5a; 5b là nhánh phụ. File `story.yaml` phải khai cạnh của 5b như một ngoại lệ có chủ ý, nếu không phép kiểm ở mức story sẽ báo lỗi.

Dấu hiệu của hai biến thể nằm ở một bit: Active Flag trong Tracking Area Update Request. Message này được bảo vệ toàn vẹn nhưng thường không bị mã hoá, nên dấu hiệu đọc được cả khi không có key.

Nhu cầu trace của case 5: S1-MME là đủ cho 5a; thêm S11 cho các bước dựng bearer của 5b.

Tóm lại, part này đặt mẫu phiếu và đặc tả 13 biến thể của năm case đầu, bằng 12 bảng. Bốn biến thể P1 là 1a, 2a, 4a và 5a có bảng bước đầy đủ ở đây; biến thể P1 thứ năm, 3a, có ở mục D.1.8. Tám biến thể còn lại được mô tả bằng phần khác so với biến thể P1 của cùng case. Part tiếp theo đặc tả các case 6 đến 11, là các case về di chuyển.
