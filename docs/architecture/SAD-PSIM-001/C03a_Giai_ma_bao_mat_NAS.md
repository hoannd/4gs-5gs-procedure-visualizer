# Giải pháp kiến trúc chi tiết — Giải mã NAS

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Giải mã NAS |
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
| Part | 12 of 50 |
| Sections In This Part | §C.3.1 đến §C.3.5 |
| Depends On | C04 |
| Creation Order | 11 of 50 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của part | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Kết quả nhận diện NAS ghi vào Decode Report | D-2: K-03 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản khi phê duyệt; nội dung part này không đổi | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | QD-1 đến QD-13 | Platform Architect (Hoan) |
| 1.2 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.3 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-005 | Platform Architect (Hoan) |
| 1.4 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-004 | Platform Architect (Hoan) |
| 1.5 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-007 | Platform Architect (Hoan) |
| 1.6 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-006 | Platform Architect (Hoan) |
| 1.7 | 2026-12-28 | Author Agent (Claude) | Mục C.3.2 và C.3.4, Bảng C3-6: bật `nas-5gs.null_decipher`; luật cho PDU NAS-5GS còn header loại 2 hoặc 4; thêm Hình C3-6 | ADR-PSIM-002 | Platform Architect (Hoan) |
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
| 1.20 | 2026-12-30 | Author Agent (Claude) | Mục C.3.2, C.3.4 và C.3.5: S3 tự đổi nhãn NAS của ngữ cảnh null; nơi lấy byte của PDU; command gửi lại; frame có message của hai UE | ADR-PSIM-016, 017, 019, 020, 024, 025 | Platform Architect (Hoan) |
| 1.21 | 2026-12-30 | Author Agent (Claude) | Nối ngữ cảnh NAS sau idle và sau handover | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | S3 chỉ đọc frame SCTP; container không rõ ngữ cảnh được coi là đã mã hoá | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | Mục C.3.5: khi nào có khối "Original", và trường `note` | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## C.3 Giải mã bảo mật: NAS, TLS, HTTP/2 và IPsec

Chương này mô tả cách hệ thống đọc các message được bảo vệ. Anh đã chốt ở Q7 rằng hệ thống hỗ trợ mọi tình huống: NAS với EEA0 hoặc NEA0, NAS có key, SBI có TLS và có key log. Anh cũng đã duyệt X-2, thêm trạng thái CIPHERED cho message không đọc được, và X-3, nhận key NAS ở ba mức.

Chương này thực thi hai quyết định: AD-05, đặt việc giải mã NAS trong một công cụ riêng tên `nas-decipher`; và AD-06, giải mã TLS bằng key log. Hai stage liên quan là S2 Probe và S3 Decipher.

Chương được chia thành hai part. Part này gồm các mục C.3.1 đến C.3.5, về NAS. Part sau gồm các mục C.3.6 đến C.3.10, về TLS, HTTP/2, IPsec, quản lý key và trạng thái CIPHERED.

Về phương pháp: các câu có nhãn **Đã kiểm** được kiểm theo hai cách. Hành vi của Wireshark được kiểm bằng tshark 4.2.2 với các message NAS tự tạo. Chữ ký hàm của pycrate được kiểm bằng cách đọc mã của pycrate 0.8.1. Thư viện CryptoMobile không cài được trong môi trường soạn thảo, nên việc giải mã thật chưa được chạy; đây là việc của R0.

### C.3.1 Ma trận tình huống theo Q7

Mục này liệt kê mọi tình huống bảo mật mà pipeline gặp, và kết quả của từng tình huống. Nó là bản đồ cho phần còn lại của chương.

Bảng C3-1 nêu ma trận. Cách đọc: cột "Cần gì" là thứ Trace Custodian phải cung cấp; cột "Kết quả" là `cipher_state` của Message Record và trạng thái binding có thể đạt.

**Bảng C3-1 – Ma trận tình huống bảo mật**

| # | Tình huống | Cần gì | Kết quả |
|---|---|---|---|
| 1 | NAS không bảo vệ, hoặc chỉ bảo vệ toàn vẹn | Không | `plain`; BOUND |
| 2 | NAS với EEA0 hoặc NEA0 | Không | `plain`; BOUND |
| 3 | NAS với thuật toán 1 đến 3, có key | Key ở một trong ba mức | `deciphered`; BOUND |
| 4 | NAS với thuật toán 1 đến 3, không có key | Không | `ciphered`; CIPHERED |
| 5 | SBI không có TLS | Cổng của SBI, nếu không chuẩn | `plain`; BOUND |
| 6 | SBI có TLS, có key log | File key log | `deciphered`; BOUND |
| 7 | SBI có TLS, không có key log | Không | `ciphered`; CIPHERED |
| 8 | IKEv2 và ESP, có key | Bảng key của IKEv2 và ESP | `deciphered`; BOUND |
| 9 | IKEv2 và ESP, không có key | Không | `ciphered`; CIPHERED |
| 10 | Giao diện được bọc bởi IPsec của mạng lõi | Bắt gói ở phía trong tunnel | Ngoài phạm vi giải mã |

Theo Bảng C3-1, chỉ có ba kết quả: `plain`, `deciphered` và `ciphered`. Popup hiện rõ kết quả nào đang áp dụng. Tình huống 10 không phải là việc của pipeline: nếu S1AP, GTPv2-C hay Diameter đi trong một tunnel IPsec giữa hai site, điểm bắt gói phải nằm ở phía trong. Phụ lục Z.4 nêu cách đặt điểm bắt.

Một số message NAS luôn đọc được, dù có key hay không. Đó là các message gửi trước khi có ngữ cảnh bảo mật: Attach Request đầu tiên, Identity Request và Response, Authentication Request và Response, và chính Security Mode Command. Vì vậy ngay cả ở tình huống 4, phần đầu của Attach hoặc Registration vẫn ở trạng thái BOUND.

Hình C3-1 vẽ cách stage Probe và Decipher xử lý NAS cho một UE. Cách đọc: đi từ trên xuống; mỗi lá là một trong các tình huống 2, 3 và 4.

**Hình C3-1 – Quyết định về NAS cho một ngữ cảnh bảo mật**

```mermaid
flowchart TD
  A["Một ngữ cảnh bảo mật NAS"]
  B{"Biết thuật toán mã hoá?"}
  C{"Thuật toán là EEA0 hoặc NEA0?"}
  D{"Có key cho ngữ cảnh này?"}
  E{"Giải mã và kiểm tra thành công?"}
  P["Đổi nhãn security header: plain"]
  Q["Giải mã và ghi vào trace dẫn xuất: deciphered"]
  R["Giữ nguyên: ciphered"]
  G["Suy luận hoặc hỏi Trace Custodian"]
  A --> B
  B -->|"Có"| C
  B -->|"Không"| G
  G --> C
  C -->|"Có"| P
  C -->|"Không"| D
  D -->|"Không"| R
  D -->|"Có"| E
  E -->|"Có"| Q
  E -->|"Không"| R
```

Theo Hình C3-1, pipeline không bao giờ đoán nội dung. Một message chỉ được coi là đọc được khi có căn cứ: thuật toán đã biết là null, hoặc việc giải mã đã được kiểm tra. Mọi trường hợp khác ở lại trạng thái `ciphered`.

### C.3.2 Nhận diện thuật toán từ Security Mode Command

Muốn xử lý NAS, pipeline phải biết mỗi UE dùng thuật toán nào. Stage Probe tìm thông tin này trong chính trace.

**Nguồn chính.** Mạng chọn thuật toán và báo cho UE trong Security Mode Command. Message này được bảo vệ toàn vẹn nhưng không được mã hoá, nên luôn đọc được. Bảng C3-2 nêu các field mà Probe đọc. Cách đọc: tên field đã được **Đã kiểm** là tồn tại trên tshark 4.2.2.

**Bảng C3-2 – Field của Security Mode Command mà Probe đọc**

| Thông tin | Field của 4G | Field của 5GS |
|---|---|---|
| Loại message | `nas-eps.nas_msg_emm_type` | `nas-5gs.mm.message_type` |
| Thuật toán mã hoá | `nas-eps.emm.toc` | `nas-5gs.mm.nas_sec_algo_enc` |
| Thuật toán toàn vẹn | `nas-eps.emm.toi` | `nas-5gs.mm.nas_sec_algo_ip` |
| Định danh bộ key | `nas-eps.emm.nas_key_set_id` | `nas-5gs.mm.nas_key_set_id` |
| ABBA | — | `nas-5gs.mm.abba_contents` |
| UE trên giao diện vô tuyến | `s1ap.MME_UE_S1AP_ID`, `s1ap.ENB_UE_S1AP_ID` | `ngap.AMF_UE_NGAP_ID`, `ngap.RAN_UE_NGAP_ID` |

Theo Bảng C3-2, Probe gắn mỗi Security Mode Command với một UE bằng cặp định danh của S1AP hoặc NGAP. Stage Correlate chưa chạy ở thời điểm này, nên Probe chỉ dùng một liên kết tạm: mọi message NAS đi trên cùng một kết nối signalling của UE thuộc cùng một ngữ cảnh. Khi UE nối lại sau idle, S3 nối kết nối mới với ngữ cảnh cũ bằng định danh tạm: S-TMSI ở 4G, 5G-S-TMSI ở 5GS. Không có định danh khớp thì message ở lại `ciphered`. Message đầu nêu một bộ key khác thì S3 không nối. Sau handover, request đầu tiên của UE nêu số tạm và bộ key đã biết, nên nó dùng tiếp ngữ cảnh cũ. Khi một frame có message của hai UE, Probe đọc cây của riêng frame đó và chia field theo từng message S1AP hoặc NGAP. Mỗi NAS thuộc về UE của message chứa nó. Luật này được chốt ở ADR-PSIM-024, điểm N-8.

**Ngữ cảnh bảo mật NAS.** Đây là đơn vị mà chương này làm việc. Một ngữ cảnh bắt đầu ở một Security Mode Command và kéo dài tới Security Mode Command kế tiếp của cùng UE, hoặc tới cuối trace. Command gửi lại không mở ngữ cảnh mới. Một command là gửi lại khi nó có cùng thuật toán và cùng định danh bộ key với command trước, và chưa có message mã hoá nào sau command trước. Bản sao từ điểm bắt thứ hai cũng không mở ngữ cảnh mới; Probe nhận ra nó vì PDU giống từng byte. Luật này được chốt ở ADR-PSIM-024, điểm N-9. Một UE có thể có nhiều ngữ cảnh trong một trace, ví dụ sau một lần xác thực lại. Mỗi ngữ cảnh có thuật toán riêng, key riêng và bộ đếm riêng.

**Khi trace không có Security Mode Command.** Trace có thể bắt đầu sau khi UE đã attach. Khi đó Probe thử ba cách, theo thứ tự:

1. **Trace Custodian khai.** Nếu Anh biết cấu hình của mạng, thuật toán được khai trong Studio.
2. **Kiểm bằng key.** Nếu có key, `nas-decipher` thử từng thuật toán toàn vẹn và so mã MAC. Mã MAC khớp thì thuật toán và key đều đúng.
3. **Phép thử plain.** `nas-decipher` thử đọc mọi message được đánh dấu "ciphered" của UE như NAS plain, bằng pycrate. Nếu tất cả đều đọc được trọn vẹn, ngữ cảnh được coi là dùng thuật toán null.

Ba cách này được làm ở R2, cùng `nas-decipher`. Trước đó, message của ngữ cảnh không rõ thuật toán ở lại `ciphered`, và báo cáo Probe đếm chúng.

Kết quả được ghi vào Decode Report, ở nhóm `nas`, kèm nguồn: `smc`, `declared`, `verified` hoặc `inferred`. Số `deciphered` của một ngữ cảnh đếm mọi message mà S3 đã mở, gồm cả message chỉ đổi nhãn. Số `ciphered` đếm phần còn lại. Message chỉ đổi nhãn có `cipher_state` là `plain`, theo Bảng C3-1. Riêng thuật toán do người khai là một đầu vào, nên nó còn nằm trong `nas_declared` của Decode Manifest. Reviewer thấy nguồn này khi duyệt binding. Một ngữ cảnh có nguồn `inferred` được hiện kèm cảnh báo.

**Vì sao không dựa vào `null_decipher` của Wireshark.** Wireshark có sẵn preference để thử đọc payload "ciphered" như plain, một cho 4G và một cho 5GS. Pipeline không dùng nó để quyết định message nào là plain, vì ba lý do:

- Preference áp cho cả trace, còn thuật toán thì khác nhau theo UE.
- Quyết định "payload này là plain" phải có căn cứ và phải được ghi lại. Một phép đoán bên trong dissector không để lại dấu vết.
- Phép đoán có thể sai. **Đã kiểm**: với preference bật, một payload ngẫu nhiên không được giải mã, nhưng một payload có vài byte đầu giống NAS thì được giải mã thành một cây IE sai.

Thay vào đó, stage Decipher đổi nhãn security header của các message thuộc ngữ cảnh null, như mục C.3.5. Mã của S3 tự làm việc này, và không cần `nas-decipher`. Sau bước này Wireshark không cần đoán. S3 có bật `null_decipher` khi tìm định danh tạm, nhưng chỉ dùng giá trị đọc được khi Security Mode Command cho biết thuật toán là null.

Vì vậy profile `psim` tắt `nas-eps.null_decipher`, ở Bảng C4-2. Riêng `nas-5gs.null_decipher` được bật, theo ADR-PSIM-002, vì bản pin cần nó để đọc NAS message container. Mục C.3.4 nêu luật đi kèm; luật đó giữ nguyên cả ba lý do trên.

**Bộ đếm NAS COUNT.** Việc giải mã cần COUNT của từng message. COUNT gồm phần overflow và 8 bit sequence number nằm trong message. `nas-decipher` theo dõi sequence number của từng chiều và tăng overflow mỗi khi sequence number quay vòng. Khi ngữ cảnh bắt đầu trong trace, COUNT bắt đầu từ 0. Khi ngữ cảnh đã có từ trước trace, overflow chưa biết; `nas-decipher` thử các giá trị nhỏ và dùng mã MAC để xác nhận.

### C.3.3 NAS-EPS: EEA0, và EEA1 đến EEA3 khi có key

Mục này nêu cách xử lý NAS của 4G. Phần lớn nội dung cũng đúng cho 5GS; mục C.3.4 chỉ nêu điểm khác.

Mỗi message NAS được bảo vệ có một security header. Bảng C3-3 nêu các loại header và cách pipeline xử lý. Cách đọc: cột "Payload" cho biết phần sau header có bị mã hoá hay không.

**Bảng C3-3 – Security header type của NAS-EPS và cách xử lý**

| Giá trị | Ý nghĩa | Payload | Xử lý |
|---|---|---|---|
| 0 | Plain | Plain | Không làm gì |
| 1 | Bảo vệ toàn vẹn | Plain | Không làm gì |
| 2 | Bảo vệ toàn vẹn và mã hoá | Mã hoá, trừ khi EEA0 | Theo Hình C3-1 |
| 3 | Bảo vệ toàn vẹn với ngữ cảnh mới | Plain | Không làm gì; đây là Security Mode Command |
| 4 | Bảo vệ toàn vẹn và mã hoá với ngữ cảnh mới | Mã hoá, trừ khi EEA0 | Theo Hình C3-1; đây là Security Mode Complete |
| 5 | Mã hoá một phần | Một phần | Giữ `ciphered`; ngoài phạm vi của R2 |
| 12 | Header của Service Request | Plain | Không làm gì |

Theo Bảng C3-3, chỉ hai giá trị 2 và 4 cần xử lý. Các giá trị trong bảng lấy từ TS 24.301; tôi chưa đối chiếu lại với bản Release 19, và việc này thuộc danh sách kiểm ở chương D.5.

**Key ở ba mức.** Anh đã duyệt X-3: hệ thống nhận key ở ba mức. Hình C3-2 vẽ chuỗi dẫn xuất key của 4G và ba điểm nhập. Cách đọc: mũi tên là một phép dẫn xuất; ô có viền đậm là điểm mà Trace Custodian có thể nhập key.

**Hình C3-2 – Chuỗi dẫn xuất key NAS của 4G và ba mức nhập**

```mermaid
flowchart LR
  K["Mức 1: K và OPc"]:::in
  AV["RAND và AUTN<br/>từ Authentication Request"]
  CK["CK và IK"]
  SN["PLMN của mạng phục vụ"]
  KA["Mức 2: KASME"]:::in
  ALG["Thuật toán<br/>từ Security Mode Command"]
  KN["Mức 3: KNASenc và KNASint"]:::in
  K --> CK
  AV --> CK
  CK --> KA
  SN --> KA
  KA --> KN
  ALG --> KN
  classDef in stroke-width:3px
```

Theo Hình C3-2, mức càng thấp thì càng cần ít dữ liệu từ trace. Bảng C3-4 so sánh ba mức. Cách đọc: cột "Trace phải có" là điều kiện để mức đó dùng được.

**Bảng C3-4 – Ba mức nhập key NAS của 4G**

| Mức | Nhập gì | Trace phải có | Nguồn thường gặp |
|---|---|---|---|
| 1 | K và OPc của SIM | Authentication Request của đúng lần xác thực đó | SIM lab do Anh tự cấp |
| 2 | KASME | Security Mode Command, để biết thuật toán | Log của HSS hoặc MME; hoặc chính trace, xem dưới |
| 3 | KNASenc, và KNASint nếu có | Không gì thêm | Log của MME hoặc của UE |

Theo Bảng C3-4, mức 1 tiện nhất cho trace lab, vì một cặp K và OPc dùng được cho mọi lần xác thực của SIM đó. Mức 3 là mức hẹp nhất: một key chỉ mở một ngữ cảnh.

**Lấy KASME từ trace.** HSS gửi KASME cho MME trong Authentication Information Answer trên S6a. **Đã kiểm**: tshark 4.2.2 có field `diameter.KASME`, cùng với `diameter.RAND` và `diameter.AUTN`. Nếu trace có S6a, Probe ghép vector trong câu trả lời của HSS với Authentication Request có cùng RAND, và đề xuất KASME cho ngữ cảnh đó. Trace Custodian xác nhận trước khi key được dùng. Key lấy theo cách này vẫn được lưu trong Key Store và chịu mọi quy tắc ở mục C.3.9.

**Phép giải mã.** `nas-decipher` gọi pycrate cho từng message. **Đã kiểm** trong mã pycrate 0.8.1: lớp `EMMSecProtNASMessage` có hàm `decrypt` với các tham số key, chiều, thuật toán và độ lệch của sequence number; và hàm `mac_verify` với các tham số tương ứng. Chiều là 0 cho uplink và 1 cho downlink. Các hàm này chỉ có khi CryptoMobile được cài.

Chiều của message lấy từ message S1AP chứa nó. Uplink NAS Transport và Initial UE Message là uplink. Downlink NAS Transport là downlink. NAS nằm trong Initial Context Setup Request hoặc E-RAB Setup Request cũng là downlink.

**Kiểm tra sau giải mã.** Mỗi message được kiểm theo một trong hai cách. Khi có KNASint, `nas-decipher` so mã MAC; đây là phép kiểm chắc chắn. Khi không có, nó đọc kết quả bằng pycrate và yêu cầu message được đọc trọn vẹn, không dư byte. Cách kiểm được ghi cho từng message: `mac` hoặc `parse`. Một message không qua phép kiểm ở lại trạng thái `ciphered`.

**Di chuyển.** Khi UE đổi MME, hoặc chuyển giữa EPS và 5GS, key được dẫn xuất lại theo các quy tắc riêng. R2 chỉ hỗ trợ chuỗi ở Hình C3-2. Với các trường hợp di chuyển, Trace Custodian nhập key của ngữ cảnh mới ở mức 2 hoặc mức 3. Các phép dẫn xuất khi di chuyển là việc của Extension Pack N26, ở chương F.2.

### C.3.4 NAS-5GS: NEA0, NEA1 đến NEA3 khi có key, và NAS message container

NAS của 5GS theo cùng mô hình với 4G. Mục này nêu ba điểm khác: chuỗi key dài hơn, tham số bearer, và NAS message container.

**Security header.** NAS-5GS dùng các giá trị 0 đến 4 với cùng ý nghĩa như Bảng C3-3. Không có giá trị 5 và 12. Cách xử lý giữ nguyên.

**Chuỗi key.** Bảng C3-5 nêu ba mức nhập của 5GS. Cách đọc: so với Bảng C3-4, mức 1 cần thêm dữ liệu.

**Bảng C3-5 – Ba mức nhập key NAS của 5GS**

| Mức | Nhập gì | Cần thêm | Ghi chú |
|---|---|---|---|
| 1 | K và OPc | RAND và AUTN từ Authentication Request; tên mạng phục vụ; SUPI; ABBA | Chuỗi: CK và IK, KAUSF, KSEAF, KAMF, rồi key NAS |
| 2 | KAMF | Thuật toán từ Security Mode Command | Mức thường lấy được từ log của AMF |
| 3 | KNASenc, và KNASint nếu có | Không gì thêm | Một key cho một ngữ cảnh |

Theo Bảng C3-5, mức 1 của 5GS cần SUPI. Trace chỉ chứa SUCI. Khi SUCI dùng null scheme, SUPI đọc được từ trace. Khi SUCI được che, Trace Custodian phải khai SUPI, hoặc nhập key ở mức 2.

Hai giới hạn của R2 cần nói rõ. Thứ nhất, mức 1 chỉ hỗ trợ phương thức 5G AKA. Phương thức EAP-AKA' dẫn xuất KAUSF theo cách khác, và được hoãn; với mạng dùng EAP-AKA', Anh nhập key ở mức 2. Thứ hai, tương tự 4G, nếu trace có N12 đọc được thì KSEAF nằm trong câu trả lời của AUSF. Probe có thể đề xuất key từ đó, với cùng bước xác nhận như ở mục C.3.3.

**Tham số bearer.** Thuật toán của 5GS nhận thêm tham số bearer. **Đã kiểm** trong mã pycrate 0.8.1: hàm `decrypt` của lớp `FGMMSecProtNASMessage` có tham số `bearer`, với giá trị 1 cho 3GPP access và 2 cho non-3GPP access. Pipeline đặt 1 cho NAS đi qua gNB. Giá trị 2 chỉ dùng trong Extension Pack non-3GPP access, ở chương F.4.

**NAS message container.** Đây là điểm khác lớn nhất. Ở 5GS, một message khởi đầu như Registration Request chỉ mang một số IE ở dạng rõ. Message đầy đủ nằm trong một IE tên NAS message container. Có hai trường hợp:

- **UE chưa có ngữ cảnh bảo mật.** Registration Request đầu tiên chỉ có các IE rõ. Sau Security Mode Command, UE gửi lại message đầy đủ trong NAS message container của Security Mode Complete. Cả Security Mode Complete được mã hoá.
- **UE đã có ngữ cảnh bảo mật.** Registration Request hoặc Service Request có header loại 1, tức không mã hoá. Nhưng giá trị của NAS message container bên trong thì được mã hoá bằng ngữ cảnh hiện có.

Trường hợp thứ hai tạo ra một lớp mã hoá mà security header không báo. `nas-decipher` xử lý riêng: nó tìm IE này trong các message khởi đầu của một ngữ cảnh đã có, và giải mã giá trị của IE tại chỗ.

**Đã kiểm** hành vi của bản pin 4.6.11 với IE này, bằng các message tự tạo và bằng trace lab 5GS. Bản 4.2.2 luôn đọc container; bản pin chỉ đọc khi preference `nas-5gs.null_decipher` bật, hoặc khi message ngoài có header loại 0. Bảng C3-6 nêu kết quả. Cách đọc: hai cột giữa là hai giá trị của preference đó; cột cuối là hệ quả cho thiết kế.

**Bảng C3-6 – Hành vi của Wireshark 4.6.11 với NAS message container**

| Message thử | Preference tắt | Preference bật | Hệ quả |
|---|---|---|---|
| Header loại 1; container chứa NAS plain | Không đọc container | Message trong container được giải mã thành cây con; loại message xuất hiện hai lần | Phải bật preference, để Wireshark đọc container mà `nas-decipher` đã ghi bản rõ |
| Header loại 1; container chứa byte ngẫu nhiên | Không có cây con | Wireshark vẫn thử giải mã và tạo một cây con vô nghĩa | Adapter phải tự đánh dấu container là `ciphered`; Detail pass phải thay cây con này |
| Header loại 2; payload là NAS plain | Không giải mã | Giải mã như plain | Cần bước đổi nhãn ở mục C.3.5, và cần luật cho header còn loại 2 hoặc 4 |
| Header loại 1; payload là NAS plain | Giải mã bình thường | Giải mã bình thường | Bước đổi nhãn đủ để Wireshark đọc |

Theo Bảng C3-6, bật preference mang lại nội dung của container, nhưng kèm hai rủi ro.

**Rủi ro thứ nhất: message chưa được giải mã.** Dòng thứ ba cho thấy Wireshark cũng thử đọc payload của mọi message còn header loại 2 hoặc 4. Payload đó có thể là bản mã, nên cây có thể sai. Luật để chặn: **sau stage Decipher, một PDU NAS-5GS còn header loại 2 hoặc 4 là chưa giải mã; adapter và Detail pass bỏ mọi thứ Wireshark đọc được sau security header của nó.** Bản ghi của PDU đó có `cipher_state` là `ciphered`. Luật này không phải là đoán: stage Decipher đổi nhãn mọi message mà nó đã mở và có căn cứ, theo Bảng C3-7, nên nhãn còn lại cho biết message nào chưa mở.

**Rủi ro thứ hai: container chưa được giải mã.** Dòng thứ hai cho thấy, khi không có key, Wireshark vẫn vẽ một cây con cho container, và cây đó sai. Pipeline chặn rủi ro này ở hai nơi. Message Record của message bên trong được ghi với `cipher_state` là `ciphered`, dựa trên ngữ cảnh chứ không dựa trên cây. Khi S3 không biết ngữ cảnh, container được coi là đã mã hoá. Detail pass thay cây con của container bằng một node duy nhất, ghi "nội dung đã mã hoá".

Hình C3-6 vẽ cách adapter và Detail pass đọc một PDU theo hai luật trên. Cách đọc: đi từ trên xuống; chỉ nhánh cuối dùng trọn cây của Wireshark.

**Hình C3-6 – Cách đọc một PDU NAS-5GS trong trace dẫn xuất**

```mermaid
flowchart TD
  A["PDU NAS-5GS trong trace dẫn xuất"]
  B{"Header loại 2 hoặc 4?"}
  C["Ghi ciphered, bỏ mọi thứ sau security header"]
  D{"Có container, và ngữ cảnh chưa được mở?"}
  E["Thay cây con của container bằng một node: nội dung đã mã hoá"]
  F["Dùng cây của Wireshark, gồm cả message trong container"]
  A --> B
  B -->|"Có"| C
  B -->|"Không"| D
  D -->|"Có"| E
  D -->|"Không"| F
```

Theo Hình C3-6, không nhánh nào để phép thử của Wireshark quyết định một payload là plain. Quyết định đó vẫn thuộc stage Decipher, theo từng ngữ cảnh, và vẫn được ghi trong Decode Report.

Message bên trong container có bản ghi riêng trong Message Index, theo Bảng C4-4. Lý do: bước của scenario trỏ tới Registration Request đầy đủ, không trỏ tới Security Mode Complete chứa nó.

### C.3.5 Ghi NAS đã giải mã vào PCAPNG dẫn xuất

Mục này mô tả đầu ra của stage Decipher cho NAS: một file PCAPNG mới, trong đó các message NAS đã ở dạng rõ. Wireshark đọc file này như một trace bình thường.

Tôi chọn cách ghi lại trace, thay cho cách giải mã NAS ở bên ngoài rồi ghép kết quả vào cây IE, vì hai lý do. Thứ nhất, cây IE của message đã giải mã vẫn do Wireshark sinh, nên giống hệt cây của message plain; popup không cần hai bộ hiển thị. Thứ hai, Anh có thể mở file dẫn xuất bằng Wireshark trên máy mình và thấy đúng thứ hệ thống thấy.

Hình C3-3 vẽ luồng của `nas-decipher`. Cách đọc: đường nét đứt là ranh giới tiến trình, theo AD-05 và Hình B6-2.

**Hình C3-3 – Luồng của nas-decipher**

```mermaid
flowchart TD
  subgraph W["Worker"]
    P["Probe: danh sách ngữ cảnh NAS<br/>và PDU NAS của từng frame"]
    KS["Key Store"]
    M["Decode Report"]
  end
  subgraph N["Tiến trình nas-decipher"]
    R["Đọc trace đã gộp"]
    F["Tìm byte của PDU NAS trong frame"]
    D["Giải mã hoặc đổi nhãn"]
    V["Kiểm tra bằng MAC hoặc bằng parse"]
    O["Ghi trace dẫn xuất và báo cáo"]
  end
  P -->|"file công việc"| R
  KS -->|"key qua kênh riêng"| D
  R --> F
  F --> D
  D --> V
  V --> O
  O -->|"báo cáo"| M
```

Theo Hình C3-3, `nas-decipher` nhận hai đầu vào từ worker: một file công việc không chứa key, và key qua một kênh riêng. Hình này áp dụng cho ngữ cảnh có key. Với ngữ cảnh null, S3 tự đổi nhãn qua port `ForWritingDerivedTraces`, và Decode Manifest ghi `nas_decipher` là `none` khi công cụ đó không chạy. Key không bao giờ nằm trên dòng lệnh, vì dòng lệnh hiện trong danh sách tiến trình.

**Tìm byte của PDU NAS.** Khi trace có NAS, S3 đọc lại trace đã gộp để lấy byte của từng PDU, ở dạng hex. S3 chỉ cho tshark đọc các frame có SCTP ngay sau header IP đầu tiên, vì mọi message NAS mà S3 mở đều nằm trong SCTP. Khi số frame S1AP hoặc NGAP khác với báo cáo Probe, trace có message trong tunnel, và S3 đọc lại mọi frame. Byte nằm ở `s1ap.NAS_PDU` hoặc `ngap.NAS_PDU`. Với NAS trong danh sách bearer hoặc PDU session, byte nằm ở `s1ap.nAS_PDU`, `ngap.nAS_PDU` hoặc `ngap.pDUSessionNAS_PDU`. Báo cáo Probe không lưu các byte này, vì chúng có định danh thuê bao. S3 tìm đúng dãy byte đó trong frame và làm việc tại chỗ. Cách này tránh việc phải tự phân tích SCTP và S1AP. Khi một PDU NAS bị chia qua hai frame, dãy byte không tìm thấy; message đó ở lại trạng thái `ciphered` với lý do `nas_fragmented`. Trường hợp này hiếm, vì message NAS thường ngắn.

**Quy tắc ghi.** Bảng C3-7 nêu những gì stage Decipher sửa trong một frame. Cách đọc: mọi thay đổi giữ nguyên độ dài.

**Bảng C3-7 – Quy tắc sửa frame của stage Decipher**

| Trường hợp | Sửa gì | Không sửa gì |
|---|---|---|
| Ngữ cảnh null, header loại 2 hoặc 4 | Đổi loại header: 2 thành 1, 4 thành 3 | Payload, MAC, sequence number |
| Ngữ cảnh có key, header loại 2 hoặc 4 | Thay payload bằng bản rõ; đổi loại header như trên | MAC, sequence number |
| NAS message container đã mã hoá, có key | Thay giá trị của IE bằng bản rõ | Mọi phần khác |
| Không có key, hoặc kiểm tra không đạt | Không sửa | Toàn bộ frame |
| Mọi frame được sửa | Thêm một comment của PCAPNG: tên ngữ cảnh và cách kiểm | Timestamp, độ dài, thứ tự |

Theo Bảng C3-7, trace dẫn xuất có cùng số frame, cùng thứ tự và cùng độ dài từng frame với trace đã gộp. Đây là điều kiện để message key giữ nguyên qua stage Decipher, như đã nêu ở mục B.5.2.

Ba hệ quả của việc sửa byte cần được nói rõ:

- **Mã MAC không còn khớp.** MAC được tính trên bản mã. Wireshark không kiểm MAC của NAS, nên cây IE không bị ảnh hưởng. Popup ghi rõ message đã được giải mã.
- **Checksum của SCTP không còn khớp.** **Đã kiểm**: preference `sctp.checksum` mặc định là không kiểm. Profile `psim` ghi giá trị này tường minh.
- **Byte ở tab Hex là byte đã giải mã.** Để người xem vẫn thấy byte gốc, Detail pass đọc thêm frame tương ứng từ trace đã gộp và lưu nó làm một data source tên "Original". Việc này chỉ làm khi frame có ghi chú của S3 và byte khác nhau. Khối của frame khi đó có loại `deciphered`, và mang ghi chú ở trường `note`. Mục E.4.4 mô tả cách hiển thị.

**Báo cáo.** `nas-decipher` ghi một báo cáo JSON: với mỗi ngữ cảnh, thuật toán, nguồn của thuật toán, `key_id` đã dùng, số message đã giải mã và số message còn `ciphered` kèm lý do. Báo cáo thành nhóm `nas` của Decode Report, như ví dụ ở mục C.1.4. Báo cáo không chứa giá trị key và không chứa bản rõ.

**Tính tái lập.** Cùng trace đã gộp, cùng danh sách key và cùng phiên bản `nas-decipher` thì cho cùng trace dẫn xuất. Mã của trace dẫn xuất, tính trên dãy gói như `trace_id`, nằm trong Decode Report, nên mọi sai khác đều bị phát hiện.

Tóm lại, phần NAS của chương này có ba ý. Probe tìm thuật toán của từng ngữ cảnh và ghi lại căn cứ. `nas-decipher` giải mã ở ngoài Wireshark, với key ở ba mức, và kiểm tra từng message. Kết quả là một trace dẫn xuất mà Wireshark đọc như trace thường. Part tiếp theo mô tả phần còn lại của chương: TLS và HTTP/2 trên SBI, IPsec, quản lý key, và trạng thái CIPHERED.
