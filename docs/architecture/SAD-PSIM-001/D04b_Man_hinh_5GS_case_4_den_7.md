# Giải pháp kiến trúc chi tiết — Màn hình 5GS, case 4 đến 7

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Màn hình 5GS, case 4 đến 7 |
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
| Part | 27 of 50 |
| Sections In This Part | §D.4.5 đến §D.4.8 |
| Depends On | D04a |
| Creation Order | 30 of 50 |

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
| 1.21 | 2026-12-30 | Author Agent (Claude) | Bảng của 5g/4a theo nội dung đã duyệt | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | Các bước của 5a, 6a và 7a theo nội dung đã duyệt | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## D.4 Đặc tả màn hình 5GS: 29 biến thể (tiếp theo)

Part này tiếp tục chương D.4 với các case 4 đến 7, gồm 10 biến thể. Trong đó có ba biến thể của nhóm RRC_INACTIVE: 4c, 4d và 7b. Part dùng mẫu phiếu ở Bảng D3-1, ký hiệu ở Bảng D3-2, và ghi chú "x2" ở Bảng D4-1.

Mức tin cậy giống các part trước, với một lưu ý thêm cho nhóm RRC_INACTIVE. SOU-PSIM-001 đã ghi rằng clause của các procedure này chưa được đối chiếu. Phần của chúng ở đây vì vậy là phần kém chắc nhất của chương, và cần được Content Author đọc lại với TS 23.502 và TS 38.300 trước tiên.

Hình D4-3 tóm tắt cách 10 biến thể được phân biệt. Cách đọc: giống Hình D3-1.

**Hình D4-3 – Câu hỏi phân biệt các biến thể 5GS của case 4 đến 7**

```mermaid
flowchart LR
  C4{"Case 4: UE đang idle hay inactive, và ai có dữ liệu?"}
  C5{"Case 5: UE có phiên cần kích hoạt không?"}
  C6{"Case 6: handover đi đường nào?"}
  C7{"Case 7: UE đang idle hay inactive?"}
  V4A["4a: idle, UE có dữ liệu"]
  V4B["4b: idle, mạng có dữ liệu"]
  V4C["4c: inactive, UE có dữ liệu"]
  V4D["4d: inactive, mạng có dữ liệu"]
  V5A["5a: không, rồi AN Release"]
  V5B["5b: có, UE ở lại connected"]
  V6A["6a: qua AMF, N2 handover"]
  V6B["6b: trực tiếp, Xn handover"]
  V7A["7a: idle, không có signalling lõi"]
  V7B["7b: inactive, có RNA Update"]
  C4 --> V4A
  C4 --> V4B
  C4 --> V4C
  C4 --> V4D
  C5 --> V5A
  C5 --> V5B
  C6 --> V6A
  C6 --> V6B
  C7 --> V7A
  C7 --> V7B
```

Theo Hình D4-3, case 4 của 5GS có bốn biến thể, xếp thành một bảng hai nhân hai: trạng thái của UE, và phía có dữ liệu. Hai biến thể ở hàng inactive không có tương ứng ở 4G.

### D.4.5 Case 4: 4a, 4b, 4c, 4d

Case 4 là việc UE quay lại hoạt động. Kết quả của cả bốn biến thể là `connected`. Mỗi biến thể có một màn hình `main`.

**Biến thể 4a.** UE Triggered Service Request, từ trạng thái `idle`. Phạm vi P1. Lifeline: `ue`, `gnb`, `amf`, `smf`, `upf`. Bảng D4-10 liệt kê các bước.

**Bảng D4-10 – Biến thể 5g/4a, màn hình main**

| Bước | Loại | Từ và tới | Giao diện | Nội dung | Ghi chú |
|---|---|---|---|---|---|
| s1 | A | ue | — | Có dữ liệu uplink cần gửi | |
| s2 | M | ue → gnb | Uu | RRC Setup | kq |
| s3 | M | ue → amf | N1 | Service Request | Mang 5G-S-TMSI và danh sách phiên cần kích hoạt |
| s4 | M | gnb → amf | N2 | Initial UE Message | Mang s3 |
| s5 | M | amf → smf | SBI | Nsmf_PDUSession_UpdateSMContext, request | Yêu cầu kích hoạt user plane của phiên |
| s6 | M | smf → amf | SBI | Nsmf_PDUSession_UpdateSMContext, response | Mang thông tin cho gNB: QoS và TEID uplink của UPF |
| s7 | M | amf → gnb | N2 | Initial Context Setup Request | Mang s8 và thông tin từ s6 |
| s8 | M | amf → ue | N1 | Service Accept | |
| s9 | M | gnb → ue | Uu | AS Security Mode Command và RRC Reconfiguration | kq |
| s10 | M | gnb → amf | N2 | Initial Context Setup Response | Mang TEID downlink của gNB |
| s11 | M | amf → smf | SBI | Nsmf_PDUSession_UpdateSMContext, request | Chuyển TEID của gNB |
| s12 | M | smf → upf | N4 | PFCP Session Modification Request | UPF chuyển từ buffer sang forward |
| s12a | M | upf → smf | N4 | PFCP Session Modification Response | |
| s13 | M | smf → amf | SBI | Nsmf_PDUSession_UpdateSMContext, response | |
| s14 | U | gnb, upf | — | Tunnel N3 được thiết lập lại | |
| s15 | S | ue | — | CM-CONNECTED, RRC_CONNECTED | |

Theo Bảng D4-10, có hai điểm khác với 4G ở Bảng D3-11. Thứ nhất, Service Request của 5GS có message trả lời ở tầng NAS, là Service Accept. Thứ hai, operation UpdateSMContext được gọi hai lần: lần đầu để lấy thông tin tunnel phía lõi, lần sau để giao thông tin tunnel phía gNB. Hai lần gọi có cùng tên; stage Bind phân biệt chúng, vì hai step khác nhau ở `where`.

Bước s12 là discriminator ở tầng N4 đã nêu ở Bảng Z1-12: cờ forward của Apply Action được bật.

**Biến thể 4b.** Network Triggered Service Request. Phạm vi P2. Luồng là 4a, với một phần đứng trước. Bảng D4-11 nêu phần thêm.

**Bảng D4-11 – Biến thể 5g/4b, các bước đứng trước luồng của 4a**

| Bước | Loại | Từ và tới | Giao diện | Nội dung | Ghi chú |
|---|---|---|---|---|---|
| s1 | A | upf | — | Dữ liệu downlink tới; UPF giữ lại | Thay cho s1 của 4a |
| s1a | M | upf → smf | N4 | PFCP Session Report Request | Báo có dữ liệu downlink |
| s1b | M | smf → upf | N4 | PFCP Session Report Response | |
| s1c | M | smf → amf | SBI | Namf_Communication_N1N2MessageTransfer | x2; response báo AMF đang tìm UE |
| s1d | M | amf → gnb | N2 | Paging | Gửi tới mọi gNB của Registration Area |
| s1e | M | gnb → ue | Uu | Paging | kq |
| s2 đến s15 | — | — | — | Như 4a | |
| s16 | U | upf, gnb | — | UPF gửi dữ liệu đã giữ | Thêm ở cuối |

Theo Bảng D4-11, chuỗi báo tin của 5GS dài hơn 4G một chặng. Ở 4G, S-GW báo thẳng MME. Ở 5GS, UPF báo SMF trên N4, rồi SMF báo AMF trên SBI. Bước s1d cần `multi`, như Paging của 4G ở Bảng D3-12.

**Biến thể 4c và 4d.** Hai biến thể này thuộc nhóm RRC_INACTIVE. UE không ở `idle`; nó ở `inactive`, và với mạng lõi nó vẫn là connected. Việc quay lại vì vậy là việc của RAN. Phạm vi P3. Lifeline: `ue`, `gnb`, `old_gnb`, `amf`, `smf`, `upf`. Vai `old_gnb` là gNB đã đưa UE về inactive; nó chỉ khác `gnb` khi UE đã di chuyển.

Bảng D4-12 liệt kê các bước của 4c, UE Triggered Connection Resume.

**Bảng D4-12 – Biến thể 5g/4c, màn hình main**

| Bước | Loại | Từ và tới | Giao diện | Nội dung | Ghi chú |
|---|---|---|---|---|---|
| s1 | A | ue | — | Có dữ liệu uplink cần gửi | |
| s2 | M | ue → gnb | Uu | RRC Resume Request | kq; mang I-RNTI |
| s3 | M | gnb → old_gnb | Xn | Retrieve UE Context Request | tc: chỉ khi UE resume ở gNB khác |
| s4 | M | old_gnb → gnb | Xn | Retrieve UE Context Response | tc |
| s5 | M | gnb → ue | Uu | RRC Resume | kq |
| s6 | M | ue → gnb | Uu | RRC Resume Complete | kq |
| s7 | M | gnb → amf | N2 | Path Switch Request | tc: chỉ khi UE resume ở gNB khác |
| s8 | M | amf → smf | SBI | Nsmf_PDUSession_UpdateSMContext | x2; tc |
| s9 | M | smf → upf | N4 | PFCP Session Modification | x2; tc; đổi đường downlink sang gNB mới |
| s10 | M | amf → gnb | N2 | Path Switch Request Acknowledge | tc |
| s11 | M | gnb → old_gnb | Xn | UE Context Release | tc |
| s12 | M | gnb → amf | N2 | RRC Inactive Transition Report | tc; trạng thái là connected |
| s13 | S | ue | — | RRC_CONNECTED | |

Theo Bảng D4-12, mọi bước quan sát được trên mạng lõi đều là tuỳ chọn. Có hai trường hợp. Khi UE resume ở chính gNB cũ, chỉ có ba message RRC, và mạng lõi thấy nhiều nhất một báo cáo ở s12. Khi UE resume ở gNB khác, gNB mới lấy context qua Xn và đổi đường qua N2, bằng đúng các message của Xn handover ở mục D.4.7. Màn hình vẽ trường hợp thứ hai, vì nó có nhiều điều để xem; một step `note` ở đầu nêu trường hợp thứ nhất.

So sánh 4c với 4a ở Bảng D4-10 cho thấy lợi ích của RRC_INACTIVE: không có Initial UE Message, không có Initial Context Setup, và không có lời gọi nào tới SMF khi UE không đổi gNB.

Bảng D4-13 nêu phần khác của 4d so với 4c.

**Bảng D4-13 – Biến thể 5g/4d, thay đổi so với 4c**

| Vị trí | Thay đổi |
|---|---|
| s1 | Step `action` chuyển sang `upf`: dữ liệu downlink tới. UPF gửi thẳng tới `old_gnb` qua tunnel N3 còn giữ; không có bước nào trên N4 |
| Sau s1 | Thêm `s1a`: step `action` tại `old_gnb`, giữ dữ liệu và bắt đầu RAN paging |
| Sau `s1a` | Thêm `s1b`: RAN Paging, từ `old_gnb` tới các gNB khác của RNA trên Xn; tc; cần `multi` |
| Sau `s1b` | Thêm `s1c`: Paging trên Uu, tới `ue`; kq |
| s2 đến s13 | Như 4c |
| Cuối | Thêm một step `tunnel`: dữ liệu đã giữ được gửi tới UE |

Theo Bảng D4-13, điểm đáng chú ý của 4d là điều không xảy ra. So với 4b ở Bảng D4-11, không có PFCP Session Report, không có N1N2 Message Transfer, và không có Paging trên N2. Mạng lõi không biết UE cần được tìm; RAN tự paging trong vùng RNA. Trên bản đồ Home, đây là lý do vùng RNA được vẽ, theo Bảng D2-6.

Nhu cầu trace của case 4: N2 cho 4a và 4b; SBI đọc được và N4 cho phần giữa; N4 là bắt buộc để phân biệt 4b. Với 4c và 4d: Xn, hoặc N2 khi UE đổi gNB, hoặc mạng có bật báo cáo chuyển trạng thái. Không có ba điều kiện đó, hai biến thể này không có gói nào.

### D.4.6 Case 5: 5a, 5b

Case 5 là việc UE đang idle đăng ký lại định kỳ. Nó song song với Periodic TAU của 4G. Ở 5GS, không có procedure riêng: nó là procedure Registration, với loại đăng ký là periodic.

**Biến thể 5a.** UE không có phiên cần kích hoạt. Phạm vi P1. Trạng thái trước và sau là `idle`. Có một màn hình `main`. Lifeline: `ue`, `gnb`, `amf`. Bảng D4-14 liệt kê các bước.

**Bảng D4-14 – Biến thể 5g/5a, màn hình main**

| Bước | Loại | Từ và tới | Giao diện | Nội dung | Ghi chú |
|---|---|---|---|---|---|
| s1 | T | ue | — | Timer T3512 hết hạn | |
| s2 | M | ue → gnb | Uu | RRC Setup | kq |
| s3 | M | ue → amf | N1 | Registration Request | Loại là periodic; mang 5G-GUTI |
| s4 | M | gnb → amf | N2 | Initial UE Message | Mang s3 |
| s5 | S | ue | — | CM-CONNECTED, trong chốc lát | |
| s6 | M | amf → ue | N1 | Registration Accept | Đi trong Downlink NAS Transport |
| s7 | M | ue → amf | N1 | Registration Complete | tc: chỉ khi có 5G-GUTI mới |
| s9 | M | amf → gnb | N2 | UE Context Release Command | |
| s10 | M | gnb → ue | Uu | RRC Release | kq |
| s11 | M | gnb → amf | N2 | UE Context Release Complete | |
| s12 | S | ue | — | CM-IDLE, RRC_IDLE | |
| s12a | T | ue | — | Timer T3512 chạy lại từ đầu | Khi UE về idle |

Theo Bảng D4-14, 5a của 5GS khớp từng dòng với 5a của 4G ở Bảng D3-13. Đây là cặp biến thể giống nhau nhất giữa hai thế hệ, và là ví dụ tốt nhất cho chế độ so sánh: mọi bước có `counterpart`, và không cặp nào bắt chéo. Không có lời gọi nào tới UDM, vì AMF không đổi.

**Biến thể 5b.** UE có dữ liệu chờ, nên gửi kèm danh sách phiên cần kích hoạt. Phạm vi P3. UE ở lại `connected`. Bảng D4-15 nêu phần khác so với 5a.

**Bảng D4-15 – Biến thể 5g/5b, thay đổi so với 5a**

| Vị trí | Thay đổi |
|---|---|
| s3 | Registration Request mang Uplink data status, liệt kê phiên cần kích hoạt |
| Sau s4 | Thêm các bước kích hoạt user plane như s5 đến s13 của 4a ở Bảng D4-10 |
| s6 | Registration Accept đi trong Initial Context Setup Request, thay cho Service Accept của 4a |
| s9 đến s12a | Không có |
| Trạng thái sau | `connected` |

Theo Bảng D4-15, 5b là một Registration có phần thân của một Service Request. Dấu hiệu của nó là sự có mặt của Uplink data status trong Registration Request, theo Bảng C7-3. IE này nằm trong phần được mã hoá của message khi UE có ngữ cảnh bảo mật; khi không có key, dấu hiệu thay thế là các bước kích hoạt user plane đi sau.

Như ở 4G, cạnh của 5b trên đồ thị ở Hình D2-5 phải được khai như một ngoại lệ có chủ ý trong `story.yaml`.

Nhu cầu trace của case 5: N2 là đủ cho 5a; thêm SBI đọc được và N4 cho 5b.

### D.4.7 Case 6: 6a, 6b

Case 6 là handover trong Registration Area, khi UE đang dùng dữ liệu. Trạng thái trước và sau là `connected`. Hai biến thể song song với 4G: qua lõi, hoặc trực tiếp giữa hai trạm.

**Biến thể 6a.** N2 based handover, cùng AMF và cùng UPF. Phạm vi P1. Có hai màn hình: `preparation` và `execution`. Lifeline: `ue`, `source_gnb`, `target_gnb`, `amf`, `smf`, `upf`.

Bảng D4-16 liệt kê các bước của màn hình `preparation`.

**Bảng D4-16 – Biến thể 5g/6a, màn hình preparation**

| Bước | Loại | Từ và tới | Giao diện | Nội dung | Ghi chú |
|---|---|---|---|---|---|
| s1 | M | ue → source_gnb | Uu | Measurement Report | kq |
| s2 | A | source_gnb | — | Quyết định handover qua N2 | |
| s3 | M | source_gnb → amf | N2 | Handover Required | Mang container từ nguồn tới đích và danh sách phiên |
| s4 | M | amf → smf | SBI | Nsmf_PDUSession_UpdateSMContext, request | |
| s4a | M | smf → amf | SBI | Nsmf_PDUSession_UpdateSMContext, response | SMF trả thông tin tunnel phía lõi cho đích |
| s5 | M | amf → target_gnb | N2 | Handover Request | Mang ngữ cảnh bảo mật và thông tin của từng phiên |
| s6 | A | target_gnb | — | Cấp tài nguyên vô tuyến | |
| s7 | M | target_gnb → amf | N2 | Handover Request Acknowledge | Mang TEID của đích và container từ đích tới nguồn |
| s8 | M | amf → smf | SBI | Nsmf_PDUSession_UpdateSMContext, request | Chuyển câu trả lời của đích |
| s9 | M | smf → upf | N4 | PFCP Session Modification Request | tc: dựng tunnel chuyển tiếp gián tiếp |
| s9a | M | upf → smf | N4 | PFCP Session Modification Response | tc |
| s10 | M | smf → amf | SBI | Nsmf_PDUSession_UpdateSMContext, response | |

Theo Bảng D4-16, so với 4G ở Bảng D3-15, AMF phải hỏi SMF hai lần trong giai đoạn chuẩn bị: trước khi gửi Handover Request, và sau khi nhận Acknowledge. Ở 4G, MME tự có thông tin của phiên. Đây lại là hệ quả của việc tách quản lý phiên khỏi quản lý di động.

Bảng D4-17 liệt kê các bước của màn hình `execution`. Màn hình này gom hai giai đoạn mà 4G chia thành hai màn hình.

**Bảng D4-17 – Biến thể 5g/6a, màn hình execution**

| Bước | Loại | Từ và tới | Giao diện | Nội dung | Ghi chú |
|---|---|---|---|---|---|
| s1 | M | amf → source_gnb | N2 | Handover Command | |
| s2 | M | source_gnb → ue | Uu | RRC Reconfiguration, lệnh handover | kq |
| s3 | M | source_gnb → amf | N2 | Uplink RAN Status Transfer | tc |
| s4 | M | amf → target_gnb | N2 | Downlink RAN Status Transfer | tc |
| s5 | U | source_gnb, target_gnb | — | Dữ liệu downlink được chuyển tiếp | |
| s6 | M | ue → target_gnb | Uu | RRC Reconfiguration Complete | kq |
| s7 | M | target_gnb → amf | N2 | Handover Notify | |
| s8 | M | amf → smf | SBI | Nsmf_PDUSession_UpdateSMContext, request | Báo handover đã xong |
| s9 | M | smf → upf | N4 | PFCP Session Modification Request | Đổi đường downlink; yêu cầu gửi End Marker |
| s9a | M | upf → smf | N4 | PFCP Session Modification Response | |
| s10 | M | upf → source_gnb | N3 | End Marker | |
| s11 | M | smf → amf | SBI | Nsmf_PDUSession_UpdateSMContext, response | |
| s12 | U | target_gnb, upf | — | Tunnel N3 đi tới gNB đích | |
| s13 | M | amf → source_gnb | N2 | UE Context Release Command | |
| s14 | M | source_gnb → amf | N2 | UE Context Release Complete | |
| s15 | M | smf → upf | N4 | PFCP Session Modification Request | tc: gỡ tunnel chuyển tiếp |
| s15a | M | upf → smf | N4 | PFCP Session Modification Response | tc |
| s15b | U | source_gnb, target_gnb | — | Đường chuyển tiếp không còn | |

Theo Bảng D4-17, màn hình có ba phase tự nhiên: chuyển UE, từ s1 đến s6; đổi đường, từ s7 đến s12; và dọn nguồn, từ s13 đến s15b. Hai phase sau ứng với màn hình `completion` của 4G. Bảng A5-4 đã chốt hai màn hình cho biến thể này; nếu khi soạn thấy màn hình `execution` quá dài, Content Author tách nó mà không đổi mã của biến thể.

Bước s9 mang cờ yêu cầu gửi End Marker, là discriminator của PFCP ở mục C.5.3. Bước s10 là End Marker trên N3. Bước s15 dùng Session Modification, không dùng Session Deletion: UPF không đổi, nên phiên N4 của phiên PDU còn được dùng, và SMF chỉ gỡ các luật chuyển tiếp.

**Biến thể 6b.** Xn based handover, không đổi UPF. Phạm vi P2. Có một màn hình `main`. Lifeline như 6a. Bảng D4-18 liệt kê các bước.

**Bảng D4-18 – Biến thể 5g/6b, màn hình main**

| Bước | Loại | Từ và tới | Giao diện | Nội dung | Ghi chú |
|---|---|---|---|---|---|
| s1 | M | ue → source_gnb | Uu | Measurement Report | kq |
| s2 | M | source_gnb → target_gnb | Xn | Handover Request | |
| s3 | M | target_gnb → source_gnb | Xn | Handover Request Acknowledge | |
| s4 | M | source_gnb → ue | Uu | RRC Reconfiguration, lệnh handover | kq |
| s5 | M | source_gnb → target_gnb | Xn | SN Status Transfer | |
| s6 | U | source_gnb, target_gnb | — | Dữ liệu được chuyển tiếp qua Xn | |
| s7 | M | ue → target_gnb | Uu | RRC Reconfiguration Complete | kq |
| s8 | M | target_gnb → amf | N2 | Path Switch Request | Mang TEID downlink của gNB đích |
| s9 | M | amf → smf | SBI | Nsmf_PDUSession_UpdateSMContext, request | |
| s10 | M | smf → upf | N4 | PFCP Session Modification | x2; đổi đường downlink |
| s11 | M | upf → source_gnb | N3 | End Marker | |
| s12 | M | smf → amf | SBI | Nsmf_PDUSession_UpdateSMContext, response | |
| s13 | M | amf → target_gnb | N2 | Path Switch Request Acknowledge | |
| s14 | M | target_gnb → source_gnb | Xn | UE Context Release | |

Theo Bảng D4-18, 6b của 5GS có một màn hình, còn 6b của 4G có ba, theo Bảng D3-18. Nội dung thì gần như giống nhau. Số màn hình khác nhau là một lựa chọn trình bày ở Bảng A5-4, không phải khác biệt về giao thức. Trong chế độ so sánh, ba màn hình của 4G được ghép lại để đặt cạnh một màn hình của 5GS; mục E.3.7 căn hàng theo bước, nên điều này không gây khó.

Các bước s8 đến s13 là đúng các bước mà 4c dùng khi UE resume ở gNB khác, theo Bảng D4-12. Chúng mang `same_as` trỏ về đây.

Nhu cầu trace của case 6: N2 cho cả hai; SBI đọc được và N4 để thấy việc đổi đường; N3 nếu muốn có End Marker; Xn để nửa đầu của 6b có gói.

### D.4.8 Case 7: 7a, 7b

Case 7 là việc UE không ở connected đổi cell, và cell mới vẫn thuộc Registration Area. Hai biến thể ứng với hai trạng thái mà UE có thể đang ở.

**Biến thể 7a.** UE đang `idle`. Phạm vi P1. Luồng giống 7a của 4G ở Bảng D3-19, với tên của 5GS: UE đo, chọn lại cell, đọc thông tin hệ thống, thấy mã vùng thuộc Registration Area, và không báo cho ai. Lifeline: `ue`, `gnb`, `amf`; `gnb` là cell mới. Màn hình có sáu bước như Bảng D3-19, gồm step `note` s4a tại `amf`; không bước nào có gói trên mạng lõi. Bước s3 chưa có Spec Entry. Biến thể này không có signature.

**Biến thể 7b.** UE đang `inactive`. Phạm vi P3, nhóm RRC_INACTIVE. Khi đổi cell, UE so cell mới với vùng RNA, không phải với Registration Area. Nếu cell mới nằm ngoài RNA, UE phải báo cho RAN, bằng một RNA Update. Trạng thái trước và sau đều là `inactive`. Có một màn hình `main`. Lifeline: `ue`, `gnb`, `old_gnb`, `amf`, `smf`, `upf`.

Hình D4-4 vẽ ba vùng lồng nhau mà case này dựa vào. Cách đọc: vùng trong nằm trong vùng ngoài; mỗi vùng ứng với một loại cập nhật.

**Hình D4-4 – Ba vùng lồng nhau và loại cập nhật khi UE ra khỏi mỗi vùng**

```mermaid
flowchart TD
  subgraph RA["Registration Area: ra khỏi thì Mobility Registration Update, case 9"]
    subgraph RNA["RNA: UE inactive ra khỏi thì RNA Update, biến thể 7b"]
      CELL["Một cell: đổi cell bên trong RNA thì không báo gì"]
    end
    OUT["Cell khác trong Registration Area, ngoài RNA"]
  end
  CELL --> OUT
```

Theo Hình D4-4, RNA là vùng nhỏ hơn, do RAN quản lý, nằm trong Registration Area do AMF quản lý. Một UE inactive đi từ gNB-2 sang gNB-3 trên bản đồ ở mục D.2.5 ra khỏi RNA nhưng vẫn trong Registration Area. Đó là tình huống của 7b.

Bảng D4-19 liệt kê các bước.

**Bảng D4-19 – Biến thể 5g/7b, màn hình main**

| Bước | Loại | Từ và tới | Giao diện | Nội dung | Ghi chú |
|---|---|---|---|---|---|
| s1 | A | ue | — | Chọn lại cell; cell mới nằm ngoài RNA | |
| s2 | M | ue → gnb | Uu | RRC Resume Request | kq; nguyên nhân là RNA Update |
| s3 | M | gnb → old_gnb | Xn | Retrieve UE Context Request | Nguyên nhân là RNA Update |
| s4 | M | old_gnb → gnb | Xn | Retrieve UE Context Response | Khi gNB cũ chuyển context sang gNB mới |
| s5 | M | gnb → amf | N2 | Path Switch Request | Khi context đã chuyển |
| s6 | M | amf → smf | SBI | Nsmf_PDUSession_UpdateSMContext | x2 |
| s7 | M | smf → upf | N4 | PFCP Session Modification | x2 |
| s8 | M | amf → gnb | N2 | Path Switch Request Acknowledge | |
| s9 | M | gnb → ue | Uu | RRC Release kèm cấu hình tạm ngưng | kq; UE về lại inactive, với RNA mới |
| s10 | M | gnb → old_gnb | Xn | UE Context Release | |
| s11 | S | ue | — | Vẫn RRC_INACTIVE; RNA đã đổi | |

Theo Bảng D4-19, 7b gần giống 4c ở Bảng D4-12, với một khác biệt ở cuối: gNB không đưa UE lên connected, mà cho nó về lại inactive ngay. Signature phân biệt hai biến thể bằng nguyên nhân trong Retrieve UE Context Request, và bằng việc không có báo cáo chuyển sang connected.

Có một nhánh mà màn hình không vẽ: gNB cũ có thể giữ context và từ chối chuyển, khi đó không có các bước s5 đến s8. Một step `note` nêu nhánh này. Tôi chọn vẽ nhánh có chuyển context vì nó chạm tới mạng lõi, nên có cơ hội có gói.

So với 7a, 7b cho thấy cái giá của RRC_INACTIVE: UE quay lại nhanh hơn, nhưng phải báo vị trí ở mức mịn hơn khi di chuyển.

Nhu cầu trace của case 7: không có với 7a; Xn và N2 với 7b, cùng SBI đọc được và N4 cho hai bước ở giữa.

Tóm lại, part này đặc tả 10 biến thể của bốn case, bằng 10 bảng. Ba biến thể RRC_INACTIVE dùng lại các bước của Xn handover, và được định nghĩa chủ yếu bằng điều không xảy ra ở mạng lõi. Part tiếp theo đặc tả các case 8 đến 11, và tổng kết chương.
