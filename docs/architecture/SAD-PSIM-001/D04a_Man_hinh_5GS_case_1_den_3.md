# Giải pháp kiến trúc chi tiết — Màn hình 5GS, case 1 đến 3

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Màn hình 5GS, case 1 đến 3 |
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
| Part | 26 of 50 |
| Sections In This Part | §D.4.1 đến §D.4.4 |
| Depends On | D01, A05, D03a |
| Creation Order | 29 of 50 |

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
| 1.13 | 2026-12-28 | Author Agent (Claude) | Bảng D4-8, Hình D4-2 và Bảng D4-9: thứ tự của AN Release theo TS 23.502, clause 4.2.6 | ADR-PSIM-013, T-1 | Platform Architect (Hoan) |
| 1.14 | 2026-12-28 | Author Agent (Claude) | Bảng D4-1: `multi: true` cho mỗi phiên PDU | ADR-PSIM-013 | Platform Architect (Hoan) |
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
| 1.25 | 2026-12-31 | Author Agent (Claude) | Case 1: bỏ lifeline `nrf`; SMF ghi mình ở UDM sau s16; hai bước cùng `match` | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## D.4 Đặc tả màn hình 5GS: 29 biến thể

Chương này đặc tả nội dung của 29 biến thể 5GS, theo cùng cách chương D.3 làm cho 4G. Anh đã chốt ở Q2 rằng 5GS kể lại cùng 11 case; vì vậy chương đi theo cùng thứ tự case, và mỗi biến thể được đặt cạnh biến thể 4G tương ứng khi có.

Chương được chia thành ba part. Part này gồm điểm khác của phiếu 5GS và các case 1 đến 3, tức 11 biến thể. Hai part sau gồm các case 4 đến 7 và 8 đến 11.

Mức tin cậy của nội dung giống chương D.3. Các luồng được viết từ hiểu biết của tôi về TS 23.502. Chúng có nhãn **Đề xuất — chờ duyệt** và phải được đối chiếu với spec khi soạn file YAML. Điều đã kiểm là tên message của NGAP, NAS-5GS và PFCP: chúng có mã trong Bảng Z1-14. Tên service operation của SBI chưa được đối chiếu với file OpenAPI của Release 19; việc đó thuộc pipeline ở mục D.5.4.

### D.4.1 Điểm khác của phiếu 5GS so với 4G

Phiếu của 5GS dùng mẫu ở Bảng D3-1 và ký hiệu ở Bảng D3-2. Mục này nêu những chỗ mà 5GC buộc phiếu phải khác.

Khác biệt lớn nhất là giao diện dịch vụ. Trong 4G, mỗi message có một tên riêng. Trong 5GC, các network function gọi nhau bằng service operation trên HTTP/2; mỗi lần gọi là một request và một response. Bảng D4-1 nêu các điểm khác. Cách đọc: cột "Hệ quả cho phiếu" là cách bảng bước của chương này ghi.

**Bảng D4-1 – Điểm khác của phiếu 5GS so với 4G**

| Điểm | 4G | 5GS | Hệ quả cho phiếu |
|---|---|---|---|
| Message giữa các node lõi | Message có tên riêng, trên GTPv2-C và Diameter | Service operation trên SBI | Cột "Nội dung" ghi tên operation; cột "Giao diện" ghi `SBI` |
| Request và response | Hai message, hai dòng | Một operation có hai nửa | Một dòng có ghi chú "x2" là hai step: request, rồi response. Khi có bước khác chen giữa hai nửa, phiếu ghi hai dòng riêng |
| Quản lý phiên | Nằm trong MME, S-GW, P-GW | Tách sang SMF; AMF chỉ chuyển tiếp | Một message session management có hai chặng: N1 tới AMF, rồi SBI tới SMF |
| User plane | S-GW và P-GW, điều khiển bằng GTPv2-C | UPF, điều khiển bằng PFCP trên N4 | Dòng N4 cũng dùng "x2" |
| Tìm node | Cấu hình tĩnh hoặc DNS | Hỏi NRF | Lời của step chọn node nêu việc hỏi NRF; màn hình không có lifeline `nrf` |
| Trạng thái | EMM, ECM, RRC | RM, CM, RRC; thêm RRC_INACTIVE | Step loại `state` dùng khoá của 5GS ở Bảng D1-6 |
| Số màn hình | 43 | 37 | Registration có hai màn hình thay cho ba của Attach; N2 handover có hai thay cho ba |

Theo Bảng D4-1, ghi chú "x2" là ký hiệu mới của chương này. Nó giữ cho bảng bước ngắn mà không mất thông tin: Content Author tách mỗi dòng "x2" thành hai step khi soạn YAML. Tên chuẩn của hai step theo mục C.5.3: `sbi.<Operation>` và `sbi.<Operation>.response`. Khi một UE có nhiều phiên PDU, mỗi phiên có một lượt riêng; các step đó có `multi: true`, và diagram vẫn vẽ một lượt.

Có một hệ quả cho việc giải mã cần nhắc lại ở đây. Các bước trên SBI chỉ có gói đọc được khi SBI không có TLS, hoặc có key log, theo mục C.3.6. Với một trace mạng thật không có key log, mọi dòng `SBI` trong các bảng dưới đây sẽ ở trạng thái CIPHERED hoặc NO_PACKET. Các dòng N1, N2 và N4 không bị ảnh hưởng.

Hình D4-1 tóm tắt cách 11 biến thể của part này được phân biệt. Cách đọc: giống Hình D3-1.

**Hình D4-1 – Câu hỏi phân biệt các biến thể 5GS của case 1 đến 3**

```mermaid
flowchart LR
  C1{"Case 1, đăng ký: UE gửi định danh gì, và AMF còn context không?"}
  C1B["1b: thiết lập phiên dữ liệu, là procedure riêng"]
  C2{"Case 2: ai khởi đầu, và UE có được báo không?"}
  C3{"Case 3: ai khởi đầu, và UE về trạng thái nào?"}
  V1A["1a: SUCI"]
  V1C["1c: 5G-GUTI, AMF hỏi lại danh tính"]
  V1D["1d: 5G-GUTI, AMF còn context"]
  V2A["2a: UE khởi đầu"]
  V2B["2b: AMF khởi đầu, có báo UE"]
  V2C["2c: AMF khởi đầu, không báo UE"]
  V2D["2d: UDM khởi đầu"]
  V3A["3a: NG-RAN, về idle"]
  V3B["3b: AMF, về idle"]
  V3C["3c: NG-RAN, về inactive"]
  C1 --> V1A
  C1 --> V1C
  C1 --> V1D
  C1 --> C1B
  C2 --> V2A
  C2 --> V2B
  C2 --> V2C
  C2 --> V2D
  C3 --> V3A
  C3 --> V3B
  C3 --> V3C
```

Theo Hình D4-1, case 1 của 5GS có một nhánh không có ở 4G: 1b. Ở 4G, phiên dữ liệu đầu tiên được tạo bên trong Attach. Ở 5GS, đăng ký và thiết lập phiên là hai procedure. Case 3 cũng có một nhánh mới, 3c, là nhánh RRC_INACTIVE.

### D.4.2 Case 1: 1a, 1b, 1c, 1d

Case 1 là lần bật máy đầu tiên. Ở 5GS nó gồm hai việc nối tiếp: đăng ký, rồi thiết lập phiên dữ liệu. Story đi qua cả 1a và 1b; cả hai có phạm vi P1.

**Biến thể 1a.** Initial Registration, UE gửi SUCI. Trạng thái đi từ `off` sang `connected`. Có hai màn hình: `security` và `registration`. Lifeline: `ue`, `gnb`, `amf`, `ausf`, `udm` và `pcf`. Lời của step nêu việc hỏi NRF.

Bảng D4-2 liệt kê các bước của màn hình `security`.

**Bảng D4-2 – Biến thể 5g/1a, màn hình security**

| Bước | Loại | Từ và tới | Giao diện | Nội dung | Ghi chú |
|---|---|---|---|---|---|
| s1 | M | ue → gnb | Uu | RRC Setup | kq |
| s2 | M | ue → amf | N1 | Registration Request | Loại là initial; mang SUCI |
| s3 | M | gnb → amf | N2 | Initial UE Message | Mang s2 |
| s4 | A | amf | — | Chọn AUSF | Có thể hỏi NRF |
| s5 | M | amf → ausf | SBI | Nausf_UEAuthentication_Authenticate, request | Mang SUCI và tên mạng phục vụ |
| s6 | M | ausf → udm | SBI | Nudm_UEAuthentication_Get | x2; UDM giải SUCI thành SUPI và sinh vector |
| s7 | M | ausf → amf | SBI | Nausf_UEAuthentication_Authenticate, response | Mang RAND và AUTN |
| s8 | M | amf → ue | N1 | Authentication Request | |
| s9 | M | ue → amf | N1 | Authentication Response | |
| s10 | M | amf → ausf | SBI | Nausf_UEAuthentication_Authenticate, xác nhận | x2; response mang SUPI và key |
| s11 | M | amf → ue | N1 | Security Mode Command | Chọn thuật toán |
| s12 | M | ue → amf | N1 | Security Mode Complete | Mang Registration Request đầy đủ trong NAS message container |

Theo Bảng D4-2, xác thực của 5GS có thêm một node so với 4G: AUSF đứng giữa AMF và UDM. Ba bước s5, s6 và s7 là chỗ ký hiệu "x2" không áp dụng được cho operation ngoài, vì lời gọi tới UDM chen giữa request và response của nó. Hai bước s5 và s10 có cùng `match`; Bind phân biệt chúng theo thứ tự. Bước s10 là nơi SUCI được nối với SUPI trong identity graph, theo Bảng C6-5. Bước s12 là trường hợp NAS message container của mục C.3.4.

Bảng D4-3 liệt kê các bước của màn hình `registration`.

**Bảng D4-3 – Biến thể 5g/1a, màn hình registration**

| Bước | Loại | Từ và tới | Giao diện | Nội dung | Ghi chú |
|---|---|---|---|---|---|
| s1 | A | amf | — | Chọn UDM | Có thể hỏi NRF |
| s2 | M | amf → udm | SBI | Nudm_UECM_Registration | x2; AMF ghi mình là AMF phục vụ |
| s3 | M | amf → udm | SBI | Nudm_SDM_Get | x2; có thể lặp cho từng loại dữ liệu thuê bao |
| s4 | M | amf → udm | SBI | Nudm_SDM_Subscribe | x2 |
| s5 | M | amf → pcf | SBI | Npcf_AMPolicyControl_Create | x2 |
| s6 | M | amf → gnb | N2 | Initial Context Setup Request | Mang s7 |
| s7 | M | amf → ue | N1 | Registration Accept | Mang 5G-GUTI, Registration Area và timer T3512 |
| s8 | M | gnb → ue | Uu | AS Security Mode Command và RRC Reconfiguration | kq |
| s9 | M | gnb → amf | N2 | Initial Context Setup Response | |
| s10 | M | ue → amf | N1 | Registration Complete | |
| s11 | S | ue | — | RM-REGISTERED, CM-CONNECTED | |

Theo Bảng D4-3, màn hình này ứng với màn hình `session` của 4G ở phần cập nhật vị trí, nhưng không có việc tạo phiên. Hai màn hình của 1a có 23 dòng; sau khi tách các dòng "x2", chúng thành 29 step. So với Attach của 4G, đăng ký của 5GS ngắn hơn trên giao diện vô tuyến và dài hơn giữa các node lõi.

**Biến thể 1b.** UE-requested PDU Session Establishment. Trạng thái trước và sau đều là `connected`; điều thay đổi là UE có một phiên dữ liệu. Có một màn hình `main`. Lifeline: `ue`, `gnb`, `amf`, `smf`, `upf`, `udm` và `pcf`. Lời của step nêu việc hỏi NRF.

Bảng D4-4 liệt kê các bước.

**Bảng D4-4 – Biến thể 5g/1b, màn hình main**

| Bước | Loại | Từ và tới | Giao diện | Nội dung | Ghi chú |
|---|---|---|---|---|---|
| s1 | M | ue → amf | N1 | PDU Session Establishment Request | Đi trong UL NAS Transport; mang PDU session ID, DNN và S-NSSAI |
| s2 | A | amf | — | Chọn SMF | Có thể hỏi NRF |
| s3 | M | amf → smf | SBI | Nsmf_PDUSession_CreateSMContext, request | Mang message của s1 ở phần nhị phân |
| s4 | M | smf → udm | SBI | Nudm_SDM_Get, Nudm_SDM_Subscribe | x2 cho mỗi operation |
| s5 | M | smf → amf | SBI | Nsmf_PDUSession_CreateSMContext, response | Mang địa chỉ của SM context |
| s6 | M | smf → pcf | SBI | Npcf_SMPolicyControl_Create | x2 |
| s7 | A | smf | — | Chọn UPF; cấp địa chỉ IP cho UE | |
| s8 | M | smf → upf | N4 | PFCP Session Establishment Request | |
| s9 | M | upf → smf | N4 | PFCP Session Establishment Response | Mang TEID uplink của UPF |
| s10 | M | smf → amf | SBI | Namf_Communication_N1N2MessageTransfer | x2; mang thông tin cho gNB và message của s12 |
| s11 | M | amf → gnb | N2 | PDU Session Resource Setup Request | Mang s12 |
| s12 | M | amf → ue | N1 | PDU Session Establishment Accept | Đi trong DL NAS Transport; mang địa chỉ IP |
| s13 | M | gnb → ue | Uu | RRC Reconfiguration | kq |
| s14 | M | gnb → amf | N2 | PDU Session Resource Setup Response | Mang TEID downlink của gNB |
| s15 | M | amf → smf | SBI | Nsmf_PDUSession_UpdateSMContext, request | Chuyển TEID của gNB cho SMF |
| s16 | M | smf → upf | N4 | PFCP Session Modification | x2; UPF bắt đầu chuyển dữ liệu downlink |
| s16b | M | smf → udm | SBI | Nudm_UECM_Registration | x2, là `s16b` và `s16c`; SMF ghi mình là SMF phục vụ của phiên |
| s17 | M | smf → amf | SBI | Nsmf_PDUSession_UpdateSMContext, response | |
| s18 | U | gnb, upf | — | Tunnel N3 được thiết lập | |

Theo Bảng D4-4, 1b là biến thể tốt nhất để thấy vai trò chuyển tiếp của AMF. Message của UE ở s1 tới SMF qua s3. Câu trả lời của SMF đi ngược lại qua s10, s11 và s12. AMF không đọc nội dung của hai message session management; nó chỉ chuyển. Bước s3 và s10 là hai chỗ có multipart, theo mục C.3.7: phần nhị phân của chúng là message NAS ở dạng không mã hoá.

Biến thể 1b không có biến thể tương ứng ở 4G. Trường `counterpart` của nó để trống ở mức biến thể. Ở mức bước, các bước s3 đến s9 có thể trỏ tới các bước tạo phiên của màn hình `session` trong 4g/1a, để chế độ so sánh của mục E.3.7 nối được hai nơi.

**Biến thể 1c và 1d.** Hai biến thể này song song với 1c và 1d của 4G. Bảng D4-5 nêu phần khác so với 1a. Cách đọc: so với Bảng D4-2 và Bảng D4-3.

**Bảng D4-5 – Biến thể 5g/1c và 5g/1d, thay đổi so với 1a**

| Biến thể | Tình huống | Thay đổi |
|---|---|---|
| 1c, P3 | UE gửi 5G-GUTI cũ; AMF không có context | Ở `security`: s2 mang 5G-GUTI. Sau s3, thêm Identity Request, từ `amf` tới `ue`, và Identity Response mang SUCI. Phần còn lại không đổi. Hai màn hình |
| 1d, P3 | UE gửi 5G-GUTI cũ; AMF còn context và ngữ cảnh bảo mật | Không có màn hình `security`. Registration Request được bảo vệ toàn vẹn; thêm một step `action` tại `amf`: kiểm toàn vẹn thành công. Các bước với AUSF và các bước Security Mode không có. Các bước với UDM và PCF thành tuỳ chọn. Một màn hình, tên `main` |

Theo Bảng D4-5, dấu hiệu của hai biến thể giống ở 4G: 1c có cặp Identity; 1d không có xác thực. Ở 5GS, dấu hiệu của 1d kiểm được trên N1 mà không cần SBI, vì Authentication Request là message NAS. Nó là một trong số ít dấu hiệu của 5GS không phụ thuộc việc đọc được SBI.

Nhu cầu trace của case 1: N2 cho mọi biến thể; SBI đọc được để hai phần ba số bước của 1a và 1b có gói; N4 cho ba bước của 1b.

### D.4.3 Case 2: 2a, 2b, 2c, 2d

Case 2 là việc rời mạng: UE về `off`, và mọi phiên dữ liệu bị giải phóng. Bốn biến thể song song với bốn biến thể của 4G. Mỗi biến thể có một màn hình `main`. Lifeline: `ue`, `gnb`, `amf`, `smf`, `upf`, `pcf`, `udm`.

**Biến thể 2a.** UE-initiated Deregistration. Phạm vi P1. Bảng D4-6 liệt kê các bước.

**Bảng D4-6 – Biến thể 5g/2a, màn hình main**

| Bước | Loại | Từ và tới | Giao diện | Nội dung | Ghi chú |
|---|---|---|---|---|---|
| s1 | M | ue → amf | N1 | Deregistration Request | Do UE gửi; mang cờ switch off |
| s2 | M | amf → smf | SBI | Nsmf_PDUSession_ReleaseSMContext, request | Một lần cho mỗi phiên |
| s3 | M | smf → upf | N4 | PFCP Session Deletion | x2 |
| s4 | M | smf → amf | SBI | Nsmf_PDUSession_ReleaseSMContext, response | |
| s5 | M | smf → pcf | SBI | Npcf_SMPolicyControl_Delete | x2 |
| s6 | M | smf → udm | SBI | Nudm_SDM_Unsubscribe và Nudm_UECM_Deregistration | x2 cho mỗi operation; tc |
| s7 | M | amf → pcf | SBI | Npcf_AMPolicyControl_Delete | x2 |
| s8 | M | amf → ue | N1 | Deregistration Accept | tc: không gửi khi UE báo switch off |
| s9 | M | amf → gnb | N2 | UE Context Release Command | |
| s10 | M | gnb → ue | Uu | RRC Release | kq |
| s11 | M | gnb → amf | N2 | UE Context Release Complete | |
| s12 | U | gnb, upf | — | Tunnel N3 bị giải phóng | |
| s13 | S | ue | — | RM-DEREGISTERED | |

Theo Bảng D4-6, hình dạng của luồng giống 4G ở Bảng D3-8: yêu cầu của UE, xoá phiên ở lõi, trả lời, giải phóng kết nối. Phần xoá phiên được phân tán hơn: mỗi network function tự đóng phần của mình với PCF và UDM. Bước s2 đến s6 lặp lại cho mỗi phiên dữ liệu của UE; các step tương ứng cần `multi`.

**Biến thể 2b, 2c và 2d.** Bảng D4-7 nêu phần khác so với 2a.

**Bảng D4-7 – Biến thể 5g/2b, 2c, 2d, thay đổi so với 2a**

| Biến thể | Tình huống | Thay đổi |
|---|---|---|
| 2b, P2 | AMF chủ động, và báo được UE | s1 đổi chiều và đổi loại: Deregistration Request do mạng gửi. s8 đổi chiều: Deregistration Accept từ `ue`, không còn là tuỳ chọn. Thêm ở đầu một step `action` tại `amf` |
| 2c, P2 | AMF xoá UE mà không báo | Bỏ s1 và s8. Bỏ s9 đến s11 khi UE đang idle. Thêm ở đầu một step `action` tại `amf`. Trạng thái trước là `idle` |
| 2d, P2 | Thuê bao bị rút ở UDM | Như 2b, và thêm ở đầu: thông báo huỷ đăng ký từ `udm` tới `amf`, là một notification của Nudm_UECM, x2. Thêm trước phần giải phóng: Nudm_SDM_Unsubscribe từ `amf` tới `udm`, x2 |

Theo Bảng D4-7, bước đầu của 2d là một notification. Mục C.5.4 đã nêu khó khăn của loại message này: path của nó là địa chỉ callback do AMF đăng ký từ trước, không theo mẫu. Adapter chỉ đặt tên được nó khi trace có lần đăng ký ở bước s2 của Bảng D4-3, hoặc khi message có header callback.

Hai loại message NAS của 2a và 2b có mã khác nhau, 69 và 71 theo Bảng Z1-14, nên chiều của Deregistration Request đọc được từ loại message, không chỉ từ chiều của gói.

Nhu cầu trace của case 2: N2 cho 2a, 2b và 2d; SBI đọc được, hoặc ít nhất N4, là bắt buộc cho 2c; SBI đọc được là bắt buộc cho 2d.

### D.4.4 Case 3: 3a, 3b, 3c

Case 3 là việc giải phóng kết nối khi UE không dùng dữ liệu. Ở 5GS có hai kết quả có thể: UE về `idle`, như ở 4G; hoặc UE về `inactive`, là nhánh RRC_INACTIVE. Mỗi biến thể có một màn hình `main`. Lifeline: `ue`, `gnb`, `amf`, `smf`, `upf`.

**Biến thể 3a.** AN Release do NG-RAN khởi đầu. Phạm vi P1. Trạng thái đi từ `connected` sang `idle`. Bảng D4-8 liệt kê các bước.

**Bảng D4-8 – Biến thể 5g/3a, màn hình main**

| Bước | Loại | Từ và tới | Giao diện | Nội dung | Ghi chú |
|---|---|---|---|---|---|
| s1 | A | gnb | — | Phát hiện UE không hoạt động | |
| s2 | M | gnb → amf | N2 | UE Context Release Request | Cause là user inactivity; mang danh sách phiên đang có tunnel |
| s3 | M | amf → smf | SBI | Nsmf_PDUSession_UpdateSMContext, request | Một lượt cho mỗi phiên; yêu cầu tắt user plane |
| s4 | M | smf → upf | N4 | PFCP Session Modification Request | Bỏ thông tin tunnel của gNB, bật buffer |
| s5 | M | upf → smf | N4 | PFCP Session Modification Response | |
| s6 | U | gnb, upf | — | Tunnel N3 bị giải phóng; UPF giữ dữ liệu downlink | |
| s7 | M | smf → amf | SBI | Nsmf_PDUSession_UpdateSMContext, response | |
| s8 | M | amf → gnb | N2 | UE Context Release Command | |
| s9 | M | gnb → ue | Uu | RRC Release | kq |
| s10 | M | gnb → amf | N2 | UE Context Release Complete | |
| s11 | S | ue | — | CM-IDLE, RRC_IDLE | |

Theo Bảng D4-8, s3 đến s7 đứng trước s8. TS 23.502, clause 4.2.6, bước 5, nêu thứ tự này cho trường hợp request của gNB mang danh sách phiên PDU đang có user plane. Khi không có danh sách, AMF ra lệnh cho gNB trước, rồi mới gọi SMF.

5GS vì vậy làm cùng việc với 4G, theo cùng thứ tự, nhưng qua nhiều node hơn. Hình D4-2 đặt hai luồng cạnh nhau. Cách đọc: cột trái là 4g/3a ở mục D.1.8; cột phải là 5g/3a.

**Hình D4-2 – Thứ tự giải phóng ở 4g/3a và 5g/3a**

```mermaid
flowchart TD
  subgraph G4["4G: S1 Release"]
    A1["eNB xin giải phóng"]
    A2["MME báo S-GW bỏ đường tới eNB"]
    A3["MME ra lệnh cho eNB giải phóng"]
    A4["eNB xác nhận"]
    A1 --> A2
    A2 --> A3
    A3 --> A4
  end
  subgraph G5["5GS: AN Release"]
    B1["gNB xin giải phóng"]
    B2["AMF báo SMF, rồi SMF báo UPF bỏ đường tới gNB"]
    B3["AMF ra lệnh cho gNB giải phóng"]
    B4["gNB xác nhận"]
    B1 --> B2
    B2 --> B3
    B3 --> B4
  end
```

Theo Hình D4-2, cả hai thế hệ đóng user plane trước, rồi mới giải phóng kết nối vô tuyến. Khác biệt nằm ở số lời gọi: 4G có một cặp message giữa MME và S-GW; 5GS có hai cặp, vì việc quản lý phiên được tách khỏi AMF. Các cặp `counterpart` của hai biến thể không bắt chéo nhau, nên chế độ so sánh ở mục E.3.7 đặt mỗi cặp trên một hàng chung.

**Biến thể 3b và 3c.** Bảng D4-9 nêu hai biến thể còn lại.

**Bảng D4-9 – Biến thể 5g/3b và 5g/3c**

| Biến thể | Tình huống | Luồng |
|---|---|---|
| 3b, P2 | AMF khởi đầu việc giải phóng | Như 3a, với ba thay đổi: step `action` ở s1 chuyển sang `amf`; không có s2; nhóm s8 đến s10 đứng trước nhóm s3 đến s7, vì AMF không nhận danh sách phiên từ gNB |
| 3c, P3, RRC_INACTIVE | NG-RAN giữ context của UE và đưa UE về trạng thái tiết kiệm | Luồng riêng, bốn bước: step `action` tại `gnb`, quyết định dùng RRC_INACTIVE; RRC Release kèm cấu hình tạm ngưng, từ `gnb` tới `ue`, kq; RRC Inactive Transition Report, từ `gnb` tới `amf` trên N2, tc; step `state` tại `ue`: RRC_INACTIVE, vẫn CM-CONNECTED |

Theo Bảng D4-9, 3c gần như vô hình với mạng lõi. Kết nối N2 và tunnel N3 được giữ nguyên; AMF và UPF vẫn coi UE là connected. Message duy nhất trên mạng lõi là báo cáo chuyển trạng thái, và nó chỉ được gửi khi AMF đã yêu cầu báo cáo từ trước. Màn hình của 3c nên có một step `note` phủ `amf`, `smf` và `upf`, nói rằng ba node này không thay đổi gì. So với Bảng D4-8, điều không xảy ra ở 3c chính là nội dung của bài học: không có s2 đến s8, và không có s10.

Màn hình của 3c cũng cần nêu điều kiện: gNB chỉ dùng RRC_INACTIVE khi AMF đã gửi thông tin hỗ trợ trong Initial Context Setup Request, ở bước s6 của Bảng D4-3. Một step `note` ở đầu màn hình nhắc lại điều đó và trỏ về bước ấy.

Nhu cầu trace của case 3: N2 cho 3a và 3b; SBI đọc được và N4 cho s3 đến s7; với 3c, N2 cùng điều kiện mạng có bật báo cáo chuyển trạng thái.

Tóm lại, part này nêu điểm khác của phiếu 5GS, với ký hiệu "x2" cho service operation, và đặc tả 11 biến thể của ba case đầu. So với 4G, luồng của 5GS có nhiều bước hơn giữa các node lõi, có thứ tự khác ở vài chỗ, và có hai nhánh mới: 1b và 3c. Part tiếp theo đặc tả các case 4 đến 7.
