# Giải pháp kiến trúc chi tiết — Tương quan UE

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Tương quan UE |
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
| Part | 16 of 50 |
| Sections In This Part | §C.6.1 đến §C.6.6 |
| Depends On | C05 |
| Creation Order | 15 of 50 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của part | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Đầu ra theo `correlation_rev`; `ue_id` duy nhất toàn cục; luật có lược đồ | D-2: K-01, K-02, K-05 | — |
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
| 1.15 | 2026-12-28 | Author Agent (Claude) | Mục C.6.2: hai luật nằm trong mã; mục C.6.3: phạm vi của R0 | ADR-PSIM-014 | Platform Architect (Hoan) |
| 1.16 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-015 | Platform Architect (Hoan) |
| 1.17 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.18 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Cổng G0 | Platform Architect (Hoan) |
| 1.19 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | K-07, K-09, K-10 | Platform Architect (Hoan) |
| 1.20 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-016, 017, 019, 020, 024, 025 | Platform Architect (Hoan) |
| 1.21 | 2026-12-30 | Author Agent (Claude) | Luật nối, luật kết thúc, luật cấp; mâu thuẫn; tương quan 5GS qua SBI và PFCP | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | Đổi MME, đổi AMF, message nhiều UE; điều kiện của lượt hai; timeline của node | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## C.6 Tương quan UE xuyên giao diện

Chương này mô tả stage S5, Correlate. Stage này trả lời một câu hỏi: trong hàng triệu message của một trace, message nào thuộc về cùng một UE? Câu trả lời là điều kiện cho mọi thứ phía sau. Một procedure như Attach đi qua năm giao diện, và không có định danh nào xuất hiện trên cả năm.

Chương thực thi quyết định AD-07: dùng một identity graph, tức một đồ thị nối các định danh của cùng một UE. Cách làm này lấy ý từ cách VisualEther ghép flow, đã phân tích ở RTA-PSIM-001, và mở rộng nó cho nhiều giao diện.

Chương có sáu mục. Hai mục đầu nêu dữ liệu: các loại định danh và các luật nối chúng. Mục thứ ba nêu thuật toán. Hai mục tiếp xử lý các trường hợp khó và phần riêng của 5GC. Mục cuối nêu đầu ra.

Về phương pháp: chương này là thiết kế, chưa được chạy trên trace. Các luật ở Bảng C6-3 và Bảng C6-5 dựa trên hiểu biết của tôi về các procedure trong TS 23.401 và TS 23.502. Chúng cần được thử trên trace thật ở R1; mục G.3.3 nêu cách đo độ chính xác.

### C.6.1 Phân loại định danh của 4G và 5GS

Mỗi giao diện gọi UE bằng một tên khác. Mục này xếp các tên đó thành nhóm, vì mỗi nhóm cần cách xử lý riêng.

Một định danh trong hệ thống có bốn thành phần: loại, giá trị, phạm vi và khoảng thời gian có hiệu lực. Phạm vi cho biết giá trị là duy nhất ở đâu. Ví dụ, một TEID chỉ có nghĩa cùng với địa chỉ IP của node đã cấp nó. Hai TEID bằng nhau ở hai node khác nhau là hai định danh khác nhau.

Bảng C6-1 phân loại định danh của 4G. Cách đọc: cột "Phạm vi" là thứ phải đi kèm giá trị để định danh là duy nhất; cột "Hiệu lực" cho biết định danh sống bao lâu.

**Bảng C6-1 – Định danh của 4G EPS**

| Nhóm | Định danh | Phạm vi | Hiệu lực | Thấy ở |
|---|---|---|---|---|
| Lâu dài | IMSI, IMEI, MSISDN | Toàn cục | Cả trace | NAS, S11, S5, S6a, Gx |
| Tạm thời | GUTI; S-TMSI là phần cuối của GUTI | PLMN và MME | Tới khi cấp lại | NAS, S1AP |
| Kết nối | MME UE S1AP ID | MME | Một kết nối S1 của UE | S1AP |
| Kết nối | eNB UE S1AP ID | eNB | Một kết nối S1 của UE | S1AP |
| Kết nối | UE X2AP ID, cũ và mới | Từng eNB | Một lần handover | X2AP |
| Phiên | TEID control plane | Địa chỉ của node cấp | Một phiên PDN | S11, S5, S10 |
| Phiên | Diameter Session-Id | Toàn cục | Một phiên Diameter | Gx, Rx |
| Phiên | EPS bearer ID | Một UE | Một bearer | NAS, S1AP, S11 |
| User plane | TEID user plane | Địa chỉ của node cấp | Một bearer trên một chặng | S1AP, S11, GTP-U |
| User plane | Địa chỉ IP của UE | APN | Một phiên PDN | NAS, S11, Gx |

Theo Bảng C6-1, không nhóm nào đủ một mình. Định danh lâu dài chỉ xuất hiện ở vài message. Định danh kết nối xuất hiện ở mọi message S1AP nhưng đổi sau mỗi lần UE về idle. Việc tương quan là nối các nhóm này lại theo thời gian.

Bảng C6-2 phân loại định danh của 5GS. Cách đọc: giống Bảng C6-1; cột cuối nêu định danh tương ứng của 4G.

**Bảng C6-2 – Định danh của 5GS**

| Nhóm | Định danh | Phạm vi | Thấy ở | Tương ứng 4G |
|---|---|---|---|---|
| Lâu dài | SUPI, PEI, GPSI | Toàn cục | SBI; NAS khi SUCI dùng null scheme | IMSI, IMEI, MSISDN |
| Che giấu | SUCI | Toàn cục; đổi mỗi lần gửi khi có che | NAS, SBI tới AUSF và UDM | Không có |
| Tạm thời | 5G-GUTI; 5G-S-TMSI | PLMN và AMF | NAS, NGAP | GUTI, S-TMSI |
| Kết nối | AMF UE NGAP ID, RAN UE NGAP ID | AMF; gNB | NGAP | Cặp ID của S1AP |
| Kết nối | NG-RAN node UE XnAP ID | Từng gNB | XnAP | UE X2AP ID |
| Kết nối | I-RNTI | Vùng RAN | XnAP | Không có |
| Phiên | PDU session ID | Một UE | NAS, NGAP, SBI | EPS bearer ID mặc định |
| Phiên | SM context reference; UE context ID | SMF; AMF | SBI | TEID control plane |
| Phiên | SEID | Địa chỉ của node cấp | PFCP | TEID của Sx, khi có CUPS |
| User plane | TEID của N3; địa chỉ IP của UE | Địa chỉ của node cấp; DNN | NGAP, PFCP, NAS | TEID của S1-U; địa chỉ IP |

Theo Bảng C6-2, 5GS có hai khó khăn mới. SUCI có thể che danh tính thuê bao trên giao diện vô tuyến. Và SBI dùng định danh ở dạng chuỗi trong URI, không phải số trong header. Mục C.6.5 xử lý cả hai.

Một nhóm không có trong hai bảng: số thứ tự giao dịch, như sequence number của GTPv2. Nó ghép request với response nhưng không phải định danh của UE. Nó nằm ở trường `txn` của Message Record, không nằm ở `ids`.

### C.6.2 Luật liên kết định danh

Một luật liên kết nói rằng hai định danh thuộc cùng một UE, và nêu căn cứ. Mục này nêu các loại luật. Luật là dữ liệu khai báo, nằm ở `content/adapters/correlation/`, cùng nơi với adapter.

Bảng C6-3 liệt kê năm loại luật. Cách đọc: cột "Độ mạnh" cho biết liên kết chắc tới đâu; thuật toán ở mục C.6.3 dùng giá trị này.

**Bảng C6-3 – Các loại luật liên kết**

| Loại | Phát biểu | Ví dụ | Độ mạnh |
|---|---|---|---|
| Cùng message | Các định danh trong cùng một message, hoặc trong message và PDU lồng của nó, thuộc cùng một UE | Initial UE Message mang eNB UE S1AP ID và, trong NAS, IMSI hoặc GUTI | Mạnh |
| Request và response | Định danh trong response thuộc cùng UE với định danh trong request có cùng `txn`. Chỉ áp dụng cho message ngoài cùng | Create Session Response mang TEID của S-GW; request mang IMSI | Mạnh |
| Địa chỉ hoá | TEID hoặc SEID ở header là định danh mà bên nhận đã cấp trước đó | Modify Bearer Request có TEID ở header bằng TEID mà S-GW đã cấp | Mạnh |
| Cùng giá trị qua hai giao diện | Một định danh user plane xuất hiện ở hai giao thức, với cùng giá trị và cùng phạm vi | TEID của S1-U trong S1AP bằng TEID trong Modify Bearer Request | Mạnh |
| Kề nhau về thời gian | Hai message không có định danh chung, nhưng theo procedure thì message sau là hệ quả của message trước | Một truy vấn tới NRF nằm giữa request và response của một UE | Yếu |

Hai loại đầu nằm trong mã của stage Correlate, không nằm ở `content/`. Chúng chỉ dùng cấu trúc chung của Message Record, là message lồng nhau và `txn` với hai đầu đảo chiều, nên không cần tên giao thức nào. Ba loại sau là dữ liệu khai báo. Điều này theo ADR-PSIM-014, điểm U-2.

Theo Bảng C6-3, bốn loại đầu dựa trên giá trị, và một loại dựa trên thời gian. Loại thứ năm chỉ được dùng khi không có căn cứ nào khác, và liên kết của nó được đánh dấu riêng. Luật có `permanent: true` nói rằng giá trị là tên của một thuê bao. Hai giá trị khác nhau là hai thuê bao. Các luật như vậy có chung một đầu thành một nhóm. Luật `shared_value` chỉ nối khi trace có cả hai đầu của luật. Luật `addressed` có thể nêu `roles`, để chỉ đọc định danh có vai đó hoặc không có vai. Định danh thiếu phạm vi không được dùng để nối, trừ khi luật chỉ so giá trị.

Ví dụ dưới đây là ba luật ở dạng khai báo, theo lược đồ ở mục Z.2.7. Luật đầu nối S1AP với GTPv2-C qua TEID của S1-U. Luật thứ hai nêu khi nào một định danh hết hiệu lực.

```yaml
- rule: s1u-teid-s1ap-to-s11
  kind: shared_value
  left:  {adapter: s1ap,  id: s1u_teid, in: [s1ap.InitialContextSetupResponse, s1ap.ERABSetupResponse]}
  right: {adapter: gtpv2, id: fteid, role: s1u_enb, in: [gtpv2.ModifyBearerRequest]}
  match: [value, address]
  strength: strong

- rule: s1ap-context-released
  kind: expire
  on: s1ap.UEContextReleaseComplete
  expire: [mme_ue_s1ap_id, enb_ue_s1ap_id]
  after: 1s

- rule: guti-reallocated
  kind: replace
  on: [nas-eps.AttachComplete, nas-eps.TrackingAreaUpdateComplete]
  id: m_tmsi
```

Ví dụ cho thấy ba trong bốn động từ của ngôn ngữ luật: nối, kết thúc và thay thế. Động từ thứ tư là cấp (`assign`): message cấp một số cho một UE, và UE khác đang giữ số đó mất nó. Luật kết thúc chỉ áp dụng cho các giá trị có trong message kết thúc và trong request của nó. Luật kết thúc và luật thay thế quan trọng ngang luật nối. Không có chúng, một định danh được tái dùng sẽ nối nhầm hai UE.

Hình C6-1 vẽ identity graph của một UE sau một lần Attach. Cách đọc: mỗi ô là một định danh; mỗi cạnh là một liên kết, với nhãn là message làm căn cứ.

**Hình C6-1 – Identity graph của một UE sau Attach**

```mermaid
flowchart LR
  IMSI["IMSI"]
  ENB["eNB UE S1AP ID<br/>phạm vi eNB-A"]
  MME["MME UE S1AP ID<br/>phạm vi MME-1"]
  GUTI["GUTI"]
  T11M["TEID S11 của MME"]
  T11S["TEID S11 của S-GW"]
  T5["TEID S5 của P-GW"]
  SID["Gx Session-Id"]
  IP["Địa chỉ IP của UE"]
  TU["TEID S1-U của S-GW"]
  IMSI ---|"Initial UE Message và Attach Request"| ENB
  ENB ---|"Downlink NAS Transport"| MME
  IMSI ---|"Create Session Request"| T11M
  T11M ---|"Create Session Response"| T11S
  T11S ---|"Create Session Response"| T5
  IMSI ---|"Gx CCR"| SID
  SID ---|"Gx CCR"| IP
  T11S ---|"Create Session Response"| TU
  TU ---|"Initial Context Setup Request"| MME
  MME ---|"Attach Accept"| GUTI
```

Theo Hình C6-1, có nhiều đường nối hai định danh bất kỳ. Ví dụ, cặp ID của S1AP nối với phiên GTP qua IMSI, và cũng qua TEID của S1-U. Sự dư thừa này có ích: khi NAS bị mã hoá và không thấy GUTI, đường qua TEID vẫn còn.

### C.6.3 Thuật toán identity graph theo thời gian

Mục này nêu cách dựng đồ thị. Điểm khác với một đồ thị thường là thời gian: một định danh chỉ thuộc về một UE trong một khoảng, và sau đó có thể thuộc về UE khác.

Thuật toán duyệt Message Index một lần, theo thứ tự thời gian. Nó giữ một bảng: mỗi định danh đang có hiệu lực trỏ tới một UE Context. Hình C6-2 vẽ việc xử lý một message. Cách đọc: đi từ trên xuống.

**Hình C6-2 – Xử lý một message trong stage Correlate**

```mermaid
flowchart TD
  M["Message kế tiếp, theo thời gian"]
  X["Áp luật kết thúc và luật thay thế của message này"]
  L["Lấy các định danh của message và của PDU lồng"]
  Q{"Bao nhiêu UE Context đang giữ các định danh này?"}
  N["Tạo UE Context mới"]
  A["Gán message cho UE Context đó"]
  C{"Hai context có định danh lâu dài khác nhau?"}
  MG["Gộp các context, ghi sự kiện gộp và frame làm căn cứ"]
  CF["Không gộp, ghi xung đột, gán theo liên kết mạnh nhất"]
  R["Đăng ký các định danh mới của message vào context"]
  M --> X
  X --> L
  L --> Q
  Q -->|"Không có"| N
  Q -->|"Một"| A
  Q -->|"Nhiều"| C
  C -->|"Không"| MG
  C -->|"Có"| CF
  N --> R
  A --> R
  MG --> R
  CF --> R
```

Theo Hình C6-2, có ba kết quả cho một message: mở một UE Context mới, vào một context đã có, hoặc làm hai context nhập làm một. Trường hợp thứ ba là bình thường. Ví dụ, Initial UE Message mở một context từ phía S1AP, và Create Session Request mở một context từ phía S11; khi một message mang định danh của cả hai, chúng được gộp.

Năm tính chất của thuật toán:

- **Một lượt.** Mỗi message được xử lý một lần. Việc gộp dùng cấu trúc union-find, nên chi phí gần như tuyến tính theo số message.
- **Xác định.** Message được duyệt theo `ts`, rồi `frame`, rồi `sub`. Số thứ tự của UE Context được cấp theo message đầu tiên của nó. Cùng Message Index và cùng bộ luật cho cùng kết quả. Đây là điều kiện của khoá cache ở Bảng C1-2.
- **Có căn cứ.** Mỗi liên kết ghi message key đã tạo ra nó, và loại luật. Studio hiện được vì sao hai message thuộc cùng một UE.
- **Không gộp khi mâu thuẫn.** Hai context có hai IMSI khác nhau không bao giờ được gộp. Một xung đột như vậy là dấu hiệu của luật sai hoặc của định danh bị tái dùng mà luật kết thúc chưa bắt được. Nó được ghi lại và hiện cho Trace Custodian. Sau mâu thuẫn, định danh thuộc về UE có message mới nhất. Mỗi cặp UE và mỗi luật được đếm một lần.
- **Liên kết yếu đi sau.** Luật kề nhau về thời gian được áp ở một lượt thứ hai, sau khi mọi liên kết mạnh đã xong. Nó chỉ gán message còn mồ côi, và không bao giờ gộp hai context. Lượt hai chỉ chạy khi trace có một UE. Luật `adjacent` phải nêu tên message ở `on`.

Message không có định danh nào của UE, ví dụ S1 Setup hoặc heartbeat của PFCP, không thuộc UE Context nào. Chúng được gán cho node, và hiện ở một timeline riêng của node. Timeline này được dựng khi đọc, từ các dòng có `ue` rỗng. Message chỉ có định danh mà không luật nào đọc cũng không thuộc UE Context nào, và được đếm là mồ côi.

Giả định AS-08 coi độ lệch đồng hồ giữa các điểm bắt là hằng số và đã được chỉnh ở stage S1. Nếu phần lệch còn lại lớn hơn khoảng cách giữa một request và response của nó, thứ tự duyệt có thể sai. Thuật toán chịu được điều này với luật nối, vì luật nối không phụ thuộc thứ tự. Nó không chịu được với luật kết thúc. Vì vậy luật kết thúc có một khoảng trễ nhỏ: định danh chỉ hết hiệu lực sau message kết thúc một khoảng thời gian cấu hình được. Khoảng này là trường `after` của luật; giá trị hiện dùng là 1 giây.

### C.6.4 Trường hợp khó: tái dùng TEID, đổi GUTI, handover, đổi MME hoặc AMF

Thuật toán ở mục C.6.3 đơn giản. Độ khó nằm ở các tình huống mà định danh thay đổi. Mục này nêu từng tình huống và luật xử lý.

Bảng C6-4 liệt kê các tình huống. Cách đọc: cột "Đường nối" là liên kết giữ cho UE Context không bị đứt.

**Bảng C6-4 – Tình huống khó của tương quan và cách xử lý**

| Tình huống | Vấn đề | Đường nối |
|---|---|---|
| UE về idle rồi quay lại | Cặp ID của S1AP hoặc NGAP đổi hoàn toàn | S-TMSI trong Initial UE Message nối với GUTI đã biết; hoặc TEID của S1-U trong Initial Context Setup nối với phiên GTP |
| GUTI được cấp trong message bị mã hoá | Không biết GUTI mới, nên lần quay lại sau không nối được qua S-TMSI | TEID của S1-U; với 5GS: TEID của N3 và PDU session ID |
| GUTI được cấp lại | GUTI cũ có thể được cấp cho UE khác | Luật thay thế: GUTI cũ hết hiệu lực khi message cấp GUTI mới được xác nhận |
| TEID được tái dùng | Cùng giá trị, cùng node, hai phiên khác nhau | Luật kết thúc khi phiên bị xoá; một lần cấp mới luôn mở khoảng hiệu lực mới. TEID của S11 chỉ đổi chủ khi được cấp lại, vì mọi kết nối PDN của UE dùng chung nó |
| Handover X2 hoặc Xn | eNB mới cấp ID mới | Path Switch Request mang ID của MME đã biết; với Xn, mang ID của AMF đã biết |
| Handover S1 hoặc N2 | Kết nối phía đích mở trước khi UE đến | Handover Request mang TEID uplink của S-GW hoặc UPF, là TEID đã biết của phiên; End Marker nối theo TEID và địa chỉ của bên nhận |
| Đổi MME | MME mới cấp ID và TEID mới | Forward Relocation Request hoặc Context Response trên S10 mang IMSI; GUTI đầy đủ trong TAU Request nối kết nối S1 mới với S10 |
| Đổi AMF | AMF mới cấp ID mới | Message chuyển UE context trên SBI mang SUPI; 5G-GUTI trong Registration Request nối kết nối N2 mới với message đó |
| Đổi S-GW | TEID của S11 và S5 đổi | Create Session Request tới S-GW mới mang IMSI và TEID của P-GW đã biết |
| Hai UE dùng lại cùng địa chỉ IP | Địa chỉ được cấp lại sau khi phiên cũ đóng | Địa chỉ IP của UE có phạm vi là phiên; hết hiệu lực khi phiên bị xoá |
| Message chứa nhiều UE | Một message Reset liệt kê nhiều kết nối | Adapter đánh dấu message là nhiều UE; luật "cùng message" không áp dụng. Message không thuộc UE nào, nhưng vẫn kết thúc các số mà nó liệt kê |

Theo Bảng C6-4, TEID user plane là đường nối bền nhất của 4G. Nó tồn tại suốt đời của bearer, không bị mã hoá, và xuất hiện ở cả S1AP lẫn GTPv2-C. Vì vậy adapter của S1AP và NGAP phải lấy TEID kèm địa chỉ, như Bảng C5-3 và Bảng C5-4.

Dòng thứ hai của bảng có một hệ quả cho trace bị mã hoá NAS. Khi không có key, GUTI không đọc được, và tương quan phải dựa hoàn toàn vào các giao diện khác. Nếu trace chỉ có S1-MME và NAS bị mã hoá, các lần hoạt động của cùng một UE sẽ thành các UE Context riêng. Studio hiện điều này, và Trace Custodian có thể nối tay hai context; thao tác nối tay được ghi như một liên kết với căn cứ là tên người nối.

Trường hợp handover S1 cần thêm một lưu ý. Có một khoảng thời gian UE có hai kết nối S1: một ở eNB nguồn, một ở eNB đích. Cả hai thuộc cùng một UE Context. Message Record không ghi vai "nguồn" hay "đích"; stage Bind gán vai theo thứ tự xuất hiện trong Procedure Instance, như mục C.5.5 đã nêu.

### C.6.5 Tương quan SBI và PFCP

5GC đặt ra hai bài toán riêng. SBI không có một header định danh cố định. Và phần lớn message của một procedure nằm giữa các network function, xa giao diện vô tuyến. Mục này nêu các đường nối.

Hình C6-3 vẽ chuỗi nối của 5GS, từ giao diện vô tuyến tới user plane. Cách đọc: mỗi ô là một nhóm message; nhãn trên cạnh là định danh chung.

**Hình C6-3 – Chuỗi nối định danh của 5GS**

```mermaid
flowchart LR
  NG["NGAP<br/>cặp ID của UE"]
  NAS["NAS-5GS<br/>SUCI, 5G-GUTI, PDU session ID"]
  AU["SBI tới AUSF và UDM<br/>SUCI rồi SUPI"]
  AMF["SBI của AMF<br/>SUPI trong path"]
  SMF["SBI của SMF<br/>SUPI, PDU session ID, SM context"]
  PF["PFCP<br/>SEID, địa chỉ IP của UE, TEID của N3"]
  NG ---|"cùng message"| NAS
  NAS ---|"chuỗi SUCI bằng nhau"| AU
  AU ---|"response trả SUPI"| AMF
  AMF ---|"SUPI"| SMF
  SMF ---|"địa chỉ IP của UE, hoặc kề nhau về thời gian"| PF
  PF ---|"TEID của N3 kèm địa chỉ"| NG
  NAS ---|"địa chỉ IP của UE trong PDU Session Establishment Accept"| PF
```

Theo Hình C6-3, chuỗi tạo thành một vòng kín. NGAP nối với PFCP theo hai đường: qua SBI, và trực tiếp qua TEID của N3. Khi SBI không đọc được vì TLS, đường trực tiếp vẫn nối được giao diện vô tuyến với user plane.

Bảng C6-5 nêu các nguồn định danh trên SBI và PFCP. Cách đọc: cột "Lấy từ" là nơi adapter tìm giá trị, theo mục C.5.3.

**Bảng C6-5 – Nguồn định danh trên SBI và PFCP**

| Định danh | Lấy từ | Ghi chú |
|---|---|---|
| SUPI | Tham số trong path, ví dụ sau tên service của UDM; thuộc tính `supi` trong body; NAS, khi SUCI dùng null scheme | Nguồn chính trên SBI |
| SUCI | Thuộc tính `supiOrSuci` trong request tới AUSF | Adapter của NAS dựng cùng chuỗi này từ các field của SUCI, để so bằng. Trường `template` của adapter khai cách ghép |
| SUPI sau xác thực | Thuộc tính `supi` trong response của AUSF | Nối SUCI với SUPI |
| SM context | Header `Location` của response tạo SM context; rồi tham số trong path của các request sau | Phạm vi là SMF |
| PDU session ID | Thuộc tính `pduSessionId` | Phạm vi là một UE; chỉ dùng cùng SUPI |
| Thông tin tương quan | Header `3gpp-Sbi-Correlation-Info`, khi network function có gửi | Mang định danh của UE cho request không có định danh nào khác. Chỉ phần `imsi-` được đọc |
| Địa chỉ callback | Thuộc tính chứa URI trong request đăng ký. Loại định danh là `callback_uri`; `role` là tên notification. Địa chỉ của một node thì không lưu | Nối notification với đăng ký của nó, theo mục C.5.4. Đăng ký mới với cùng địa chỉ lấy nó cho UE mới |
| SEID của hai phía | IE F-SEID trong request và response thiết lập phiên PFCP | Phạm vi là địa chỉ của node cấp |
| Địa chỉ IP của UE | `pfcp.ue_ip_addr_ipv4`; `nas-5gs.sm.pdu_addr_inf_ipv4`; thuộc tính `ipv4Address` trên SBI | Nối PFCP với NAS và SBI. Lần cấp mới lấy địa chỉ cho UE mới |
| TEID của N3 | `pfcp.f_teid.teid` kèm địa chỉ; `ngap.gTP_TEID` kèm địa chỉ | Nối PFCP với NGAP |

Theo Bảng C6-5, response trên SBI không cần định danh riêng: nó thuộc cùng UE với request của nó, theo luật "request và response". Tương tự, phần NAS nằm trong multipart thuộc cùng UE với message SBI chứa nó. Sau idle, 5G-S-TMSI trong NGAP nối với 5G-GUTI mà AMF đã cấp trong NAS.

Ba giới hạn cần nói rõ:

- **SUCI có che.** Khi SUCI dùng một scheme có che, chuỗi SUCI trong NAS và trong request tới AUSF vẫn bằng nhau, nên chuỗi nối không đứt. Nó chỉ đứt khi SBI tới AUSF không có trong trace hoặc không đọc được. Khi đó UE Context có 5G-GUTI và cặp ID của NGAP, nhưng không có SUPI.
- **Request không mang định danh.** Một số request không nói về UE nào, ví dụ truy vấn tới NRF để tìm một SMF. Trong trace một UE, luật kề nhau về thời gian gán chúng cho UE đó. Trong trace nhiều UE, chúng không được gán, và các bước tương ứng của scenario ở trạng thái NO_PACKET hoặc do Trace Custodian bind tay.
- **PFCP không mang định danh thuê bao.** Message thiết lập phiên PFCP thường không có SUPI. Liên kết mạnh tới UE chỉ có sau khi địa chỉ IP hoặc TEID xuất hiện ở giao diện khác. Trước thời điểm đó, phiên PFCP là một context riêng; nó được gộp vào UE Context khi liên kết xuất hiện. Đây là một ví dụ của việc gộp ở Hình C6-2.

Với 4G có tách control plane và user plane, giao diện Sx dùng PFCP theo cùng cách. Luật của PFCP vì vậy dùng chung cho cả hai thế hệ; chỉ khác tên node.

### C.6.6 UE Timeline và lọc trace nhiều thuê bao

Mục này nêu đầu ra của stage Correlate, và cách người dùng làm việc với nó trong một trace có nhiều thuê bao.

Stage ghi hai bảng, ở dạng Parquet, vào thư mục `correlate/<correlation_rev>/` theo cây ở mục B.5.5. Cạnh hai bảng là `correlation.json`, ghi đầu vào và số đếm của lần chạy. Đổi luật liên kết, hoặc nối và tách UE bằng tay, cho một `correlation_rev` mới, tức một thư mục mới; kết quả cũ không bị ghi đè. Bảng C6-6 nêu nội dung của hai bảng. Cách đọc: mỗi dòng là một cột của bảng.

**Bảng C6-6 – Đầu ra của stage Correlate**

| Bảng | Cột | Ý nghĩa |
|---|---|---|
| `contexts.parquet` | `ue` | Mã của UE Context, dạng `ue-<cr12>-<n>`, theo Bảng B5-3 |
| | `identifiers` | Danh sách định danh: loại, giá trị, phạm vi, thời điểm bắt đầu và kết thúc hiệu lực, message key làm căn cứ. Một số được cấp hai lần cho cùng UE có hai dòng |
| | `first_ts`, `last_ts` | Khoảng thời gian có message |
| | `interfaces` | Các giao diện có message của UE này, kèm số message |
| | `merged_from`, `conflicts` | Lịch sử gộp; các xung đột đã ghi |
| `timeline.parquet` | `frame`, `sub` | Message key |
| | `ue` | UE Context mà message thuộc về; rỗng với message của node |
| | `link` | Loại luật đã gán message: một trong năm loại ở Bảng C6-3, hoặc `manual` |
| | `strength` | `strong` hoặc `weak` |

Theo Bảng C6-6, UE Timeline không sao chép Message Record. Nó chỉ thêm ba cột vào message key. Truy vấn đầu tiên ở mục C.5.6 cho thấy cách hai bảng được nối.

Cột `interfaces` có một công dụng riêng. Nó cho biết, với một UE, trace có những giao diện nào. Stage Detect dùng nó để biết bước nào của scenario có thể có gói, theo ma trận ở mục A.5.6. Studio dùng nó để cảnh báo sớm: ví dụ, UE này không có message nào trên S11, nên mọi bước trên S11 sẽ là NO_PACKET.

**Làm việc với trace nhiều thuê bao.** Một trace dài từ mạng thật có thể chứa hàng nghìn UE Context. Studio cho Trace Custodian ba cách thu hẹp:

- **Tìm theo định danh.** Nhập một IMSI, SUPI, MSISDN, GUTI hoặc địa chỉ IP. Hệ thống tìm trong `identifiers` và trả về UE Context chứa nó.
- **Lọc theo độ phủ.** Chỉ hiện các UE có message trên một tập giao diện, ví dụ cả S1-MME, S11 và S6a. Đây là cách tìm UE có trace đủ để minh hoạ một case.
- **Lọc theo procedure.** Sau stage Detect, chỉ hiện các UE có Procedure Instance của một biến thể. Mục C.7.6 mô tả.

Hệ thống không cắt trace theo UE. File trong Trace Vault giữ nguyên. Việc lọc chỉ diễn ra ở mức Message Index, nên đổi UE không đòi chạy lại stage nào.

**Riêng tư.** UE Context chứa định danh thật của thuê bao. Nó chỉ nằm trong Evidence Store, và chỉ Trace Custodian cùng Reviewer đọc được. Khi một Evidence Pack được xuất bản ở chế độ `pseudonymized`, các định danh được thay thế theo chương C.9. MCP server áp cùng quy tắc, ở mục E.7.4.

**Chất lượng.** Hai số đo cho biết tương quan tốt tới đâu trên một trace: tỉ lệ message có định danh mà không vào UE Context nào có định danh lâu dài, và số xung đột. Cả hai được ghi vào `correlation.json` và hiện trong Studio. Chúng không nằm trong Decode Manifest, vì chúng là kết quả và chỉ có sau S5. Mục G.3.3 dùng chúng, cùng với golden trace, để đo độ chính xác.

Tóm lại, stage Correlate nối các định danh theo luật khai báo, có tính tới thời gian hiệu lực, và ghi căn cứ cho từng liên kết. Kết quả là một timeline cho mỗi UE, xuyên mọi giao diện có trong trace. Chương C.7 tiếp theo đọc timeline đó để nhận ra procedure.
