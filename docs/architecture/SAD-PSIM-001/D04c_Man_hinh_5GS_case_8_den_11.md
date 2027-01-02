# Giải pháp kiến trúc chi tiết — Màn hình 5GS, case 8 đến 11

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Màn hình 5GS, case 8 đến 11 |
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
| Part | 28 of 50 |
| Sections In This Part | §D.4.9 đến §D.4.12 |
| Depends On | D04b |
| Creation Order | 31 of 50 |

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
| 1.13 | 2026-12-28 | Author Agent (Claude) | Đoạn sau Bảng D4-23 và Bảng D4-27: theo thứ tự mới của Bảng D4-8 | ADR-PSIM-013, T-1 | Platform Architect (Hoan) |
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
| 1.26 | 2026-12-31 | Author Agent (Claude) | Bảng D4-20 có `s3a`; Bảng D4-21 có `s4a`; Bảng D4-23: vị trí của Deregistration Accept | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Bảng D4-24 đến D4-26: các bước của 11a theo nội dung đã duyệt; hai giả định của story | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## D.4 Đặc tả màn hình 5GS: 29 biến thể (tiếp theo)

Part này kết thúc chương D.4 với các case 8 đến 11, gồm 8 biến thể, và một mục tổng kết cho cả 29 biến thể ở cuối. Nó dùng mẫu phiếu ở Bảng D3-1, ký hiệu ở Bảng D3-2, và ghi chú "x2" ở Bảng D4-1. Mức tin cậy giống các part trước: **Đề xuất — chờ duyệt**, cần đối chiếu với TS 23.502 khi soạn file YAML.

Bốn case của part này dùng lại nhiều nhất các bước đã đặc tả. Case 8 là case 6 cộng một lần cập nhật vùng. Case 9 là một lần cập nhật vùng cộng một AN Release. Case 10 dùng lại case 2 và case 3. Case 11 là case 1 với phần đầu khác. Vì vậy part này ngắn hơn hai part trước, và phần lớn bảng là bảng thay đổi.

Hình D4-5 tóm tắt cách 8 biến thể được phân biệt. Cách đọc: giống Hình D3-1.

**Hình D4-5 – Câu hỏi phân biệt các biến thể 5GS của case 8 đến 11**

```mermaid
flowchart LR
  C8{"Case 8: handover nào đứng trước việc cập nhật vùng?"}
  C9["Case 9: một biến thể, 9a"]
  C10{"Case 10: UE đang ở trạng thái nào khi rời vùng phủ?"}
  C11{"Case 11: AMF mới có lấy được context từ AMF cũ không?"}
  V8A["8a: N2 handover"]
  V8B["8b: Xn handover"]
  V10A["10a: connected, mạng báo được"]
  V10B["10b: idle"]
  V10C["10c: connected, mất sóng trước"]
  V11A["11a: có"]
  V11B["11b: không"]
  C8 --> V8A
  C8 --> V8B
  C10 --> V10A
  C10 --> V10B
  C10 --> V10C
  C11 --> V11A
  C11 --> V11B
```

Theo Hình D4-5, các câu hỏi giống hệt 4G ở Hình D3-2, với AMF thay cho MME. Đây là phần của story mà hai thế hệ song song nhất.

### D.4.9 Case 8: 8a, 8b

Case 8 là handover đưa UE ra khỏi Registration Area. Sau handover, UE chạy Mobility Registration Update trong khi vẫn connected. Trạng thái trước và sau là `connected`.

**Biến thể 8a.** Phạm vi P1. Có ba màn hình: `preparation` và `execution` của 6a, theo Bảng D4-16 và Bảng D4-17, rồi màn hình `registration`. **Biến thể 8b.** Phạm vi P2. Có hai màn hình: `main` của 6b, theo Bảng D4-18, rồi màn hình `registration`.

Các màn hình handover được chép từ 6a và 6b, với nhãn `same_as`, như ở 4G. Phần khớp message không đổi. Chỉ lời về vùng của cell mới và về tên biến thể b được viết lại. Bảng D4-20 liệt kê các bước của màn hình `registration`, dùng chung cho hai biến thể. Lifeline: `ue`, `target_gnb`, `amf`, `pcf`.

**Bảng D4-20 – Biến thể 5g/8a và 5g/8b, màn hình registration**

| Bước | Loại | Từ và tới | Giao diện | Nội dung | Ghi chú |
|---|---|---|---|---|---|
| s1 | A | ue | — | Thấy mã vùng của cell mới không thuộc Registration Area | |
| s2 | M | ue → amf | N1 | Registration Request | Loại là mobility; đi trong Uplink NAS Transport |
| s3 | M | amf → pcf | SBI | Npcf_AMPolicyControl_Update, request | tc: khi PCF đã đăng ký nhận thay đổi vị trí |
| s3a | M | pcf → amf | SBI | Npcf_AMPolicyControl_Update, response | tc |
| s4 | M | amf → ue | N1 | Registration Accept | Mang Registration Area mới |
| s5 | M | ue → amf | N1 | Registration Complete | tc: chỉ khi có 5G-GUTI mới |
| s6 | S | ue | — | Giữ nguyên CM-CONNECTED; Registration Area đã đổi | |

Theo Bảng D4-20, màn hình này khớp với màn hình `tau` của 4G ở Bảng D3-20, thêm một bước tuỳ chọn tới PCF. Như ở 4G, không có Initial UE Message và không có việc giải phóng ở cuối, vì UE đang connected. Màn hình này đứng sau việc dọn trạm nguồn, nhưng Registration Request có thể đến trước lệnh dọn đó.

Ba loại đăng ký của 5GS xuất hiện ở ba chỗ của story: initial ở case 1 và 11, periodic ở case 5, mobility ở case 8 và 9. Cùng một message Registration Request, với một trường khác nhau, mở ra ba luồng. Lời giải thích của bước s2 nên nói điều đó, và trỏ tới hai case kia.

Nhu cầu trace của case 8: như case 6. Màn hình `registration` chỉ cần N2.

### D.4.10 Case 9: 9a

Case 9 là việc UE đang idle đổi cell và ra khỏi Registration Area. Có một biến thể, 9a, phạm vi P1, với một màn hình `main`. Trạng thái trước và sau là `idle`. Lifeline: `ue`, `gnb`, `amf`, `pcf`.

Bảng D4-21 liệt kê các bước.

**Bảng D4-21 – Biến thể 5g/9a, màn hình main**

| Bước | Loại | Từ và tới | Giao diện | Nội dung | Ghi chú |
|---|---|---|---|---|---|
| s1 | A | ue | — | Chọn lại cell; mã vùng không thuộc Registration Area | |
| s2 | M | ue → gnb | Uu | RRC Setup | kq |
| s3 | M | ue → amf | N1 | Registration Request | Loại là mobility; mang 5G-GUTI |
| s4 | M | gnb → amf | N2 | Initial UE Message | Mang s3; từ gNB mới |
| s4a | S | ue | — | CM-CONNECTED, trong chốc lát | |
| s5 | M | amf → ue | N1 | Authentication Request và Response | tc |
| s6 | M | amf → pcf | SBI | Npcf_AMPolicyControl_Update | x2; tc |
| s7 | M | amf → ue | N1 | Registration Accept | Mang Registration Area mới |
| s8 | M | ue → amf | N1 | Registration Complete | tc |
| s9 | M | amf → gnb | N2 | UE Context Release Command | |
| s10 | M | gnb → ue | Uu | RRC Release | kq |
| s11 | M | gnb → amf | N2 | UE Context Release Complete | |
| s12 | S | ue | — | CM-IDLE; Registration Area đã đổi | |

Theo Bảng D4-21, 9a có cùng hình dạng với 5a ở Bảng D4-14, và với 9a của 4G ở Bảng D3-21. Ba bảng đó, đặt cạnh nhau, là cùng một luồng với ba nguyên nhân: timer, di chuyển trong 5GS, và di chuyển trong 4G. Không có lời gọi tới UDM, vì AMF không đổi.

So với màn hình `registration` của case 8, luồng này dài hơn ở hai đầu, đúng như quan hệ giữa case 9 và case 8 của 4G.

Trong story, case 9 của 5GS có thêm một ý mà 4G không có. Nếu UE đang ở nhánh inactive, việc ra khỏi Registration Area cũng là ra khỏi RNA, theo Hình D4-4. Khi đó UE chạy Mobility Registration Update, không chạy RNA Update. Màn hình của 9a có một step `note` nói điều này; story không cần một biến thể riêng cho nó.

Nhu cầu trace của case 9: N2 là đủ.

### D.4.11 Case 10: 10a, 10b, 10c

Case 10 là việc UE rời vùng phủ. Kết quả là mạng xoá đăng ký: trạng thái sau là `off`. Ba biến thể song song với 4G. Mỗi biến thể có một màn hình `main`.

**Biến thể 10b.** UE đang idle khi ra khỏi vùng phủ. Phạm vi P2. Như ở chương D.3, tôi mô tả biến thể này trước. Lifeline: `ue`, `gnb`, `amf`, `smf`, `upf`, `pcf`, `udm`. Bảng D4-22 liệt kê các bước.

**Bảng D4-22 – Biến thể 5g/10b, màn hình main**

| Bước | Loại | Từ và tới | Giao diện | Nội dung | Ghi chú |
|---|---|---|---|---|---|
| s1 | A | ue | — | Ra khỏi vùng phủ khi đang idle | |
| s2 | T | ue | — | T3512 hết hạn; UE không đăng ký lại được | |
| s3 | T | amf | — | Mobile Reachable timer hết hạn | |
| s4 | T | amf | — | Implicit Deregistration timer hết hạn | |
| s5 | A | amf | — | Quyết định implicit deregistration | |
| s6 | M | amf → smf | SBI | Nsmf_PDUSession_ReleaseSMContext, request | Một lần cho mỗi phiên |
| s7 | M | smf → upf | N4 | PFCP Session Deletion | x2 |
| s8 | M | smf → amf | SBI | Nsmf_PDUSession_ReleaseSMContext, response | |
| s9 | M | smf → pcf | SBI | Npcf_SMPolicyControl_Delete | x2 |
| s10 | M | smf → udm | SBI | Nudm_SDM_Unsubscribe và Nudm_UECM_Deregistration | x2 cho mỗi operation; tc |
| s11 | M | amf → pcf | SBI | Npcf_AMPolicyControl_Delete | x2 |
| s12 | M | amf → udm | SBI | Nudm_SDM_Unsubscribe và Nudm_UECM_Deregistration | x2 cho mỗi operation; tc |
| s13 | S | amf | — | RM-DEREGISTERED tại AMF | |

Theo Bảng D4-22, phần có gói, từ s6 đến s12, là phần lõi của biến thể 2c ở Bảng D4-7. Như ở 4G, hai biến thể không phân biệt được bằng trace. Mọi bước có gói nằm trên SBI và N4; với một trace chỉ có N2, biến thể này không để lại dấu vết.

Bảng D4-23 nêu hai biến thể còn lại.

**Bảng D4-23 – Biến thể 5g/10a và 5g/10c**

| Biến thể | Tình huống | Luồng |
|---|---|---|
| 10a, P1 | UE đang connected; mạng quyết định xoá đăng ký khi còn báo được, ví dụ theo lệnh của người vận hành | Như 2b ở Bảng D4-7, nhưng Deregistration Accept ở ngay sau Request: một step `action` tại `amf`, Deregistration Request do mạng gửi, Deregistration Accept, giải phóng phiên, giải phóng kết nối |
| 10c, P3 | UE đang connected và mất sóng đột ngột | Hai phần. Phần đầu như 3a ở Bảng D4-8, với cause là mất kết nối vô tuyến, và không có RRC Release tới UE. Phần sau như s3 đến s13 của Bảng D4-22 |

Theo Bảng D4-23, cách dùng lại giống 4G ở Bảng D3-23, trừ vị trí của câu trả lời ở 10a: 4G vẽ Detach Accept sau khi xoá phiên. Phần đầu của 10c có một chi tiết riêng của 5GS: sau AN Release, UPF giữ dữ liệu downlink, theo bước s6 của Bảng D4-8. Nếu có dữ liệu tới trong lúc chờ timer, mạng sẽ thử paging và không có trả lời. Một step `note` nêu khả năng đó; nó là một ví dụ về kết cục `timeout` của họ Service Request, theo X-9.

Nhu cầu trace của case 10: N2 cho 10a và phần đầu của 10c; SBI đọc được hoặc N4 là bắt buộc cho 10b và phần sau của 10c.

### D.4.12 Case 11: 11a, 11b

Case 11 là việc UE bật lại ở thành phố khác, với 5G-GUTI do AMF của City 1 cấp. Nó là một Initial Registration tại một AMF mới. Trạng thái đi từ `off` sang `connected`. Sau đó UE thiết lập phiên dữ liệu, như 1b, với SMF và UPF của City 2.

**Biến thể 11a.** AMF cũ còn context và chuyển nó cho AMF mới. Phạm vi P1. Có hai màn hình: `context` và `registration`. Lifeline: `ue`, `gnb`, `new_amf`, `old_amf`, `udm`, `pcf`.

Bảng D4-24 liệt kê các bước của màn hình `context`.

**Bảng D4-24 – Biến thể 5g/11a, màn hình context**

| Bước | Loại | Từ và tới | Giao diện | Nội dung | Ghi chú |
|---|---|---|---|---|---|
| s1 | M | ue → gnb | Uu | RRC Setup | kq |
| s2 | M | ue → new_amf | N1 | Registration Request | Loại là initial; mang 5G-GUTI cũ; được bảo vệ toàn vẹn |
| s3 | M | gnb → new_amf | N2 | Initial UE Message | Mang s2 |
| s4 | A | new_amf | — | Tìm AMF cũ từ 5G-GUTI | Có thể hỏi NRF |
| s5 | M | new_amf → old_amf | SBI | Namf_Communication_UEContextTransfer, request | Mang nguyên message Registration Request |
| s6 | A | old_amf | — | Kiểm toàn vẹn của Registration Request | |
| s7 | M | old_amf → new_amf | SBI | Namf_Communication_UEContextTransfer, response | Mang SUPI và ngữ cảnh bảo mật |
| s8 | M | new_amf → ue | N1 | Authentication Request | tc |
| s8a | M | ue → new_amf | N1 | Authentication Response | tc |
| s9 | M | new_amf → ue | N1 | Security Mode Command | tc: khi AMF mới đổi thuật toán |
| s9a | M | ue → new_amf | N1 | Security Mode Complete | tc |
| s10 | M | new_amf → old_amf | SBI | Namf_Communication_RegistrationStatusUpdate, request | Báo việc chuyển context đã xong |
| s10a | M | old_amf → new_amf | SBI | Namf_Communication_RegistrationStatusUpdate, response | |

Theo Bảng D4-24, operation UEContextTransfer đóng vai của cặp Identification trên S10 của 4G, ở Bảng D3-24. Nó là dấu hiệu của case 11, theo Bảng C7-3, và là đường nối của stage Correlate khi UE đổi AMF, theo Bảng C6-4. Điểm khác với 4G: nó đi trên SBI, nên chỉ thấy được khi SBI đọc được. Với một trace có TLS và không có key log, case 11 không phân biệt được với case 1 ở biến thể 1c hoặc 1d.

Bảng D4-25 nêu phần khác của màn hình `registration` so với 1a.

**Bảng D4-25 – Biến thể 5g/11a, màn hình registration, thay đổi so với 1a**

| Vị trí | Thay đổi |
|---|---|
| Mọi bước | `amf` thành `new_amf` |
| Sau `s2a`, response của s2 | Thêm `s2b` và `s2c`: request và response của thông báo huỷ đăng ký, từ `udm` tới `old_amf`; tc |
| Sau `s2c` | Thêm `s2d` và `s2e`: request và response của Nudm_SDM_Unsubscribe, từ `old_amf` tới `udm`; tc |
| Sau `s2e` | Thêm `s2f` và `s2g`: request và response của Npcf_AMPolicyControl_Delete, từ `old_amf` tới `pcf`; tc |
| Sau `s2g` | Thêm `s2h`: step `action` tại `old_amf`, xoá context của UE |
| s7 | Registration Accept mang 5G-GUTI mới, do AMF mới cấp |

Theo Bảng D4-25, UDM làm việc mà HSS làm ở 4G: khi AMF mới đăng ký, UDM báo cho AMF cũ. Sáu bước `s2b` đến `s2g` là tuỳ chọn, vì chúng chỉ có khi UDM còn ghi AMF cũ. Thông báo ở `s2b` là cùng loại notification với bước đầu của biến thể 2d, ở Bảng D4-7, với lý do khác.

Lời kể của case cần cùng hai giả định như ở 4G. Lệnh rời mạng ở case 10 cho phép UE vào lại, nên UE còn giữ số tạm. AMF cũ còn giữ context một thời gian sau case 10. Và nó cần nói thêm một điều: sau 11a, story chạy lại 1b để UE có phiên dữ liệu ở City 2. Bảng A5-3 đã ghi điều đó. Trên Home, hotspot của case 11 ở chế độ 5GS mở ra hai chặng, như hotspot của case 1.

**Biến thể 11b.** AMF mới không lấy được context. Phạm vi P3. Hai màn hình như 11a. Bảng D4-26 nêu phần khác so với 11a.

**Bảng D4-26 – Biến thể 5g/11b, thay đổi so với 11a**

| Màn hình | Vị trí | Thay đổi |
|---|---|---|
| `context` | s7 | Response của UEContextTransfer mang mã lỗi của HTTP, không mang context |
| `context` | Sau s7 | Thêm Identity Request, từ `new_amf` tới `ue`, và Identity Response mang SUCI |
| `context` | Sau đó | Thêm các bước xác thực qua AUSF và UDM, như s4 đến s10 của Bảng D4-2 |
| `context` | s8 đến s9a | Xác thực và Security Mode không còn là tuỳ chọn |
| `context` | s10, s10a | Không có: không có gì để báo cho AMF cũ |
| `registration` | `s2b` đến `s2h` | Như 11a: `s2b` đến `s2g` chỉ có khi UDM còn ghi AMF cũ |

Theo Bảng D4-26, 11b là 11a bị trượt ở bước lấy context, rồi đi tiếp như 1c. Response lỗi ở s7 không kết thúc procedure; failure signature đánh dấu nó là `final: false`, như với Identification Response của 4G ở mục D.3.12.

Nhu cầu trace của case 11: N2 của City 2; SBI đọc được, thấy được cả lời gọi giữa hai AMF và lời gọi tới UDM. Đây là case đòi hỏi nhiều nhất về trace trong cả 5GS.

**Tổng kết chương.** Ba part của chương D.4 đã đặc tả 29 biến thể. Hình D4-6 đặt số màn hình của hai thế hệ cạnh nhau, theo case. Cách đọc: với mỗi case, cột thứ nhất là 4G và cột thứ hai là 5GS; số liệu lấy từ Bảng A5-4.

**Hình D4-6 – Số màn hình theo case, 4G và 5GS**

```mermaid
xychart-beta
  title "Số màn hình theo case: cột trước là 4G, cột sau là 5GS"
  x-axis "Case" ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11"]
  y-axis "Số màn hình" 0 --> 9
  bar [8, 4, 2, 2, 2, 6, 1, 8, 1, 3, 6]
  bar [6, 4, 3, 4, 2, 3, 2, 5, 1, 3, 4]
```

Theo Hình D4-6, 4G có nhiều màn hình hơn ở các case 1, 6, 8 và 11, vì Attach và handover của nó được chia thành ba màn hình. 5GS có nhiều màn hình hơn ở các case 3, 4 và 7, vì có thêm các biến thể RRC_INACTIVE. Tổng là 43 và 37.

Bảng D4-27 tổng kết những khác biệt về nội dung mà chương này làm lộ ra. Cách đọc: mỗi dòng là một bài học mà chế độ so sánh ở mục E.3.7 nên cho thấy.

**Bảng D4-27 – Khác biệt chính giữa 4G và 5GS qua 11 case**

| Chủ đề | 4G | 5GS | Thấy rõ nhất ở |
|---|---|---|---|
| Đăng ký và phiên | Một procedure: Attach tạo luôn phiên mặc định | Hai procedure: Registration, rồi PDU Session Establishment | Case 1 |
| Xác thực | MME hỏi thẳng HSS | AMF hỏi AUSF, AUSF hỏi UDM; danh tính được che bằng SUCI | Case 1 |
| Quản lý phiên | MME giữ thông tin của phiên | AMF chuyển tiếp; SMF giữ; mỗi thay đổi là một lời gọi UpdateSMContext | Case 4 và 6 |
| Thứ tự khi giải phóng | Luôn đóng user plane trước, rồi giải phóng kết nối | Như 4G khi gNB xin giải phóng và nêu danh sách phiên; ngược lại khi AMF khởi đầu | Case 3, 3b |
| Báo có dữ liệu downlink | S-GW báo MME | UPF báo SMF, SMF báo AMF | Case 4 |
| Trạng thái tiết kiệm | Chỉ có idle | Idle, và inactive do RAN quản lý | Case 3, 4 và 7 |
| Cập nhật vùng | Procedure riêng: TAU | Cùng procedure Registration, với loại khác | Case 5, 8 và 9 |
| Chuyển context giữa hai node | Message trên S10 | Service operation giữa hai AMF | Case 11 |
| Khả năng quan sát | Mọi giao diện lõi đọc được nếu được bắt | SBI cần key log khi có TLS | Mọi case |

Theo Bảng D4-27, dòng cuối là một khác biệt về việc làm sản phẩm, không phải về giao thức. Một trace 4G có đủ giao diện cho các màn hình gần đầy. Một trace 5GS cần thêm một điều kiện, và khi thiếu, phần giữa của hầu hết màn hình ở trạng thái CIPHERED. Phụ lục Z.4 nêu cách tạo trace lab để tránh điều đó.

Tóm lại, chương D.4 chốt bộ khung của 29 biến thể 5GS: 37 màn hình, song song với 4G theo 11 case, với hai loại nhánh mới là PDU Session Establishment và RRC_INACTIVE. Cùng với chương D.3, nó cho 53 biến thể và 80 màn hình, là đầu vào của Phụ lục Z.3, nơi mỗi biến thể có một signature.
