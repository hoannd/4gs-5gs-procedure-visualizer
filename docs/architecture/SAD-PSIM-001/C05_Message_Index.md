# Giải pháp kiến trúc chi tiết — Message Index

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Message Index |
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
| Part | 15 of 50 |
| Sections In This Part | §C.5.1 đến §C.5.6 |
| Depends On | C04 |
| Creation Order | 13 of 50 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của part | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Định nghĩa `adapter_rev`; adapter có lược đồ | D-2: K-03, K-05 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản khi phê duyệt; nội dung part này không đổi | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-25 | Author Agent (Claude) | Tên port `ForIndexingMessages` | QD-9 | Platform Architect (Hoan) |
| 1.2 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.3 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-005 | Platform Architect (Hoan) |
| 1.4 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-004 | Platform Architect (Hoan) |
| 1.5 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-007 | Platform Architect (Hoan) |
| 1.6 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-006 | Platform Architect (Hoan) |
| 1.7 | 2026-12-28 | Author Agent (Claude) | Mã băm của ví dụ được tính lại theo mục C.1.4 | ADR-PSIM-002 | Platform Architect (Hoan) |
| 1.8 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-009 | Platform Architect (Hoan) |
| 1.9 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-010 | Platform Architect (Hoan) |
| 1.10 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-003 | Platform Architect (Hoan) |
| 1.11 | 2026-12-28 | Author Agent (Claude) | Bảng C5-1: `parent_frame`, `body_sub`; mục C.5.2 và C.5.3: các trường mới của adapter, một bản ghi cho một message SBI, mã 307 và 308; mục C.5.5: hai đầu của NAS trong SBI; Bảng C5-6: giao diện `SBI` | ADR-PSIM-012 | Platform Architect (Hoan) |
| 1.12 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-008 | Platform Architect (Hoan) |
| 1.13 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013, T-1 | Platform Architect (Hoan) |
| 1.14 | 2026-12-28 | Author Agent (Claude) | Bảng C5-6: giao diện `Uu` | ADR-PSIM-013 | Platform Architect (Hoan) |
| 1.15 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-014 | Platform Architect (Hoan) |
| 1.16 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-015 | Platform Architect (Hoan) |
| 1.17 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.18 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Cổng G0 | Platform Architect (Hoan) |
| 1.19 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | K-07, K-09, K-10 | Platform Architect (Hoan) |
| 1.20 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-016, 017, 019, 020, 024, 025 | Platform Architect (Hoan) |
| 1.21 | 2026-12-30 | Author Agent (Claude) | Field định danh thêm ở các adapter; tên operation và notification của SBI; GTP-U | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | `cipher_reason`, nghĩa của `len`, điều kiện của bản trùng và bản gửi lại | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## C.5 Message Index

Chương này mô tả Message Index: bảng chứa mọi message signalling của một trace, ở dạng đã chuẩn hoá. Đây là đầu ra của stage S4, và là đầu vào duy nhất của ba stage sau: Correlate, Detect và Bind. Các stage đó không bao giờ gọi Wireshark.

Chương có sáu mục. Mục đầu định nghĩa bản ghi. Hai mục tiếp mô tả protocol adapter của 4G và 5GS, tức phần biến field của tshark thành bản ghi. Hai mục sau xử lý hai việc khó: đặt tên message của SBI, và gán message vào đúng node. Mục cuối nêu cách lưu và truy vấn.

Về phương pháp: mọi tên field và mọi mã message trong chương này đã được **Đã kiểm** trên tshark 4.2.2, bằng `tshark -G fields` và `tshark -G values`. Phụ lục Z.1 liệt kê đầy đủ. Tên field có thể đổi trên bản pin 4.6.11; phép tự kiểm ở Hình C4-1 phát hiện việc đó.

### C.5.1 Lược đồ bản ghi message

Một Message Record mô tả một PDU, theo định nghĩa ở mục C.4.5. Mục này nêu các trường của bản ghi và lý do của từng nhóm.

Bảng C5-1 liệt kê các trường. Cách đọc: các trường được chia theo nhóm; cột "Dùng bởi" cho biết stage nào cần trường đó. Lược đồ chính thức, ở dạng JSON Schema, nằm ở Phụ lục Z.2.3.

**Bảng C5-1 – Các trường của Message Record**

| Nhóm | Trường | Ý nghĩa | Dùng bởi |
|---|---|---|---|
| Khoá | `frame`, `sub`, `parent_frame`, `parent_sub` | Message key, và message key của message chứa nó | Mọi stage |
| Thân | `body_frame`, `body_sub` | PDU có body đã ghép của một message SBI | S8 |
| Thời gian | `ts` | Thời điểm, tính bằng nano giây từ epoch | S5, S6, S7 |
| Điểm bắt | `capture_point` | Interface của file PCAPNG mà frame đến từ | S4, khi tìm bản trùng |
| Mạng | `src_ip`, `dst_ip`, `src_port`, `dst_port`, `transport`, `conn_id` | Địa chỉ và kết nối | S5 |
| Topology | `src_node`, `dst_node`, `interface` | Node và giao diện, theo mục C.5.5 | S6, S7 |
| Message | `protocol`, `msg_type`, `msg_name`, `msg_code`, `kind` | Loại message, ở dạng chuẩn | S6, S7 |
| Định danh | `ids` | Danh sách cặp loại và giá trị, ví dụ `mme_ue_s1ap_id` và `11` | S5 |
| Giao dịch | `txn` | Khoá ghép request với response | S5, S6 |
| Kết quả | `cause`, `cause_class` | Mã cause và phân loại của nó | S6, deviation engine |
| Thuộc tính | `attrs` | Các giá trị phân biệt biến thể, ví dụ loại attach | S6 |
| Bảo mật | `cipher_state`, `cipher_reason` | `plain`, `deciphered` hoặc `ciphered`; lý do, chỉ có khi `ciphered` | S7 |
| Chất lượng | `decode_quality`, `flags` | `full` hoặc `partial`; các cờ như `malformed`, `truncated`, `hpack_missing` | S7, popup |
| Lặp | `dup_of`, `retrans_of` | Bản trùng giữa hai điểm bắt; bản gửi lại | S5, S6 |
| Kích thước | `len` | Độ dài PDU tính bằng byte, gồm PDU bên trong; với message nhiều phần là tổng các phần | Popup |

Theo Bảng C5-1, bản ghi không chứa cây IE. Nó chỉ chứa thứ cần để trả lời ba câu hỏi: message này là gì, thuộc về UE nào, và kết quả ra sao. Mọi thứ khác nằm ở Detail pass.

Năm nhóm trường cần giải thích thêm.

**`parent_frame` và `body_sub`.** Hai trường này là tuỳ chọn, và chỉ cần cho SBI. Một message SBI có thể nằm ở nhiều frame. Trường `parent_frame` có mặt khi message chứa bản ghi nằm ở frame khác; khi vắng, message đó ở cùng frame. Trường `body_sub` cho biết PDU nào của `body_frame` có body.

**`msg_type`.** Đây là tên chuẩn của loại message, có dạng `<giao thức>.<Tên>`, ví dụ `s1ap.InitialContextSetupRequest` hoặc `nas-eps.AttachRequest`. Scenario Pack và signature dùng đúng các tên này. Tên chuẩn không phụ thuộc cách Wireshark gọi message; adapter chịu trách nhiệm ánh xạ. Trường `msg_code` giữ mã gốc, để truy lại khi cần.

**`kind`.** Trường này phân loại message theo vai trò trong giao dịch: `request`, `response`, `reject`, hoặc `indication` cho message không có trả lời. Stage Detect dùng nó để nhận ra giao dịch chưa có trả lời.

**`ids`.** Mỗi phần tử có ba thành phần: loại định danh, giá trị, và vai trò khi cần. Ví dụ, một Create Session Request mang hai TEID với hai vai trò khác nhau: TEID control plane của MME cho S11, và TEID của PGW cho S5. Mục C.6.1 liệt kê các loại định danh.

**`dup_of` và `retrans_of`.** Hai trường này xử lý hai hiện tượng khác nhau, đã nêu ở mục C.2.2. Bảng C5-2 nêu cách nhận ra từng hiện tượng. Cách đọc: một bản ghi chỉ được đánh dấu khi mọi điều kiện ở cột giữa đều đúng.

**Bảng C5-2 – Nhận diện bản trùng và bản gửi lại**

| Hiện tượng | Điều kiện | Đánh dấu |
|---|---|---|
| Bản trùng giữa hai điểm bắt, trên SCTP | Khác `capture_point`; cùng địa chỉ hai đầu; cùng `sctp.verification_tag` và `sctp.data_tsn` | `dup_of` trỏ tới bản sớm hơn |
| Bản trùng giữa hai điểm bắt, trên TCP | Khác `capture_point`; cùng địa chỉ và cổng; cùng `tcp.seq_raw` và `tcp.len` | Như trên |
| Bản trùng giữa hai điểm bắt, trên UDP | Khác `capture_point`; cùng địa chỉ và cổng; cùng loại message và cùng `txn`; lệch thời gian nhỏ; lệch tối đa 1 giây | Như trên |
| Gửi lại ở tầng truyền tải | Wireshark đặt `sctp.retransmission` hoặc `tcp.analysis.retransmission` | Cờ `retrans` trong `flags`; không tạo bản ghi mới cho PDU |
| Gửi lại ở tầng ứng dụng | Cùng `capture_point`; cùng loại message, cùng `txn`, cùng hai đầu; đến sau bản đầu; cùng nội dung, cách lần gửi trước không quá 30 giây | `retrans_of` trỏ tới bản đầu |

Theo Bảng C5-2, bản trùng và bản gửi lại được giữ trong Message Index, không bị xoá. Lý do: bản gửi lại ở tầng ứng dụng là một dấu hiệu quan trọng khi phân tích sự cố. Deviation engine, ở chương C.11, đếm chúng. Còn các stage S5 đến S7 bỏ qua bản ghi có `dup_of`.

tshark không đọc bản thứ hai của một gói SCTP hoặc TCP, nên S4 tìm nó trong header của frame. Bản ghi của bản trùng chép nội dung của bản đầu.

### C.5.2 Protocol adapter của 4G: S1AP, NAS-EPS, GTPv2-C, Diameter, X2AP, GTP-U

Một protocol adapter là một file khai báo. Nó nói với Index pass ba điều: cần lấy field nào, loại message được nhận ra thế nào, và định danh nằm ở field nào. Adapter là dữ liệu, không phải mã; thêm một giao thức mới không cần sửa pipeline. Đây là cách đạt yêu cầu QR-06.

Ví dụ dưới đây là adapter của S1AP, rút gọn. Mã procedure trong ví dụ đã được **Đã kiểm** bằng `tshark -G values`.

```yaml
adapter: s1ap
transport: sctp
detect: s1ap                      # tên trong frame.protocols
message:
  key: [s1ap.procedureCode, s1ap.S1AP_PDU]   # S1AP_PDU: 0 initiating, 1 successful, 2 unsuccessful
  types:
    "12,0": {type: s1ap.InitialUEMessage,             kind: indication}
    "11,0": {type: s1ap.DownlinkNASTransport,          kind: indication}
    "13,0": {type: s1ap.UplinkNASTransport,            kind: indication}
    "9,0":  {type: s1ap.InitialContextSetupRequest,    kind: request}
    "9,1":  {type: s1ap.InitialContextSetupResponse,   kind: response}
    "9,2":  {type: s1ap.InitialContextSetupFailure,    kind: reject}
    "18,0": {type: s1ap.UEContextReleaseRequest,       kind: indication}
    "23,0": {type: s1ap.UEContextReleaseCommand,       kind: request}
    "23,1": {type: s1ap.UEContextReleaseComplete,      kind: response}
ids:
  mme_ue_s1ap_id: s1ap.MME_UE_S1AP_ID
  enb_ue_s1ap_id: s1ap.ENB_UE_S1AP_ID
  m_tmsi:         s1ap.m_TMSI
  s1u_teid:                       # hai nguồn cuối là tunnel chuyển dữ liệu khi handover
    - {field: s1ap.gTP_TEID,    with: s1ap.transportLayerAddress,    with_form: address_bytes, prefix: "0x"}
    - {field: s1ap.dL_gTP_TEID, with: s1ap.dL_transportLayerAddress, with_form: address_bytes, prefix: "0x", role: forwarding_dl}
    - {field: s1ap.uL_GTP_TEID, with: s1ap.uL_TransportLayerAddress, with_form: address_bytes, prefix: "0x", role: forwarding_ul}
cause:
  fields: [s1ap.radioNetwork, s1ap.transport, s1ap.nas, s1ap.protocol, s1ap.misc]
attrs:
  handover_type:   s1ap.HandoverType
  rrc_est_cause:   s1ap.RRC_Establishment_Cause
nested:
  - {field: s1ap.NAS_PDU, adapter: nas-eps}
direction:
  uplink:   ["12,0", "13,0"]      # dùng cho NAS bên trong
  downlink: ["11,0", "9,0"]
```

File thật của S1AP có thêm vài trường mà ví dụ bỏ qua. Ba nhóm trường sau dùng chung cho mọi adapter; mục Z.2.7 có lược đồ và Bảng Z2-5 có danh sách đầy đủ:

- **Phạm vi của định danh.** `scope` nói đầu nào đã cấp giá trị. MME và eNB đều có thể cấp ID bằng 1, nên giá trị một mình không đủ để so.
- **Cách viết của giá trị.** `prefix`, `pattern`, `roles` và `omit` đưa cùng một giá trị về cùng một cách viết. Ví dụ, Wireshark viết TEID của S1AP không có `0x`, còn TEID của GTPv2-C thì có. S5 so chuỗi, nên hai cách viết phải thành một.
- **Tên của mã cause.** `cause.names` đổi `20` thành `user-inactivity`, nên `cause` của bản ghi là `radioNetwork:user-inactivity`.

File adapter không tự ghi số phiên bản. Phiên bản của cả bộ adapter là `adapter_rev`, tính từ nội dung các file theo mục B.5.6, nên không ai phải nhớ tăng số. Lược đồ của file nằm ở mục Z.2.7.

Ví dụ cho thấy năm phần của một adapter: nhận diện message, định danh, cause, thuộc tính, và PDU lồng bên trong. Phần `direction` chỉ có ở adapter mang NAS; nó cho biết chiều của message NAS bên trong, như mục C.3.3 đã dùng. Index pass ghi chiều đó vào `attrs.direction` của bản ghi NAS, với giá trị `uplink` hoặc `downlink`, để signature dùng được.

Bảng C5-3 tóm tắt sáu adapter của 4G. Cách đọc: cột "Khoá loại message" là các field quyết định `msg_type`; cột "Định danh chính" là các field đi vào `ids`.

**Bảng C5-3 – Protocol adapter của 4G EPS**

| Adapter | Khoá loại message | Định danh chính | Giao dịch | Cause |
|---|---|---|---|---|
| S1AP | `s1ap.procedureCode`, `s1ap.S1AP_PDU` | `s1ap.MME_UE_S1AP_ID`, `s1ap.ENB_UE_S1AP_ID`, `s1ap.m_TMSI`, `s1ap.gTP_TEID`, `s1ap.dL_gTP_TEID`, `s1ap.uL_GTP_TEID`, `s1ap.e_RAB_ID` | Cặp ID của UE và mã procedure | `s1ap.radioNetwork`, `s1ap.transport`, `s1ap.nas`, `s1ap.protocol`, `s1ap.misc` |
| NAS-EPS | `nas-eps.nas_msg_emm_type` hoặc `nas-eps.nas_msg_esm_type`; `nas-eps.security_header_type` bằng 12 cho Service Request | `e212.imsi`, `nas-eps.emm.m_tmsi`, `nas-eps.emm.mme_grp_id`, `nas-eps.emm.mme_code`, `nas-eps.bearer_id`, `nas-eps.esm.pdn_ipv4` | `nas-eps.esm.proc_trans_id` cho ESM | `nas-eps.emm.cause`, `nas-eps.esm.cause` |
| GTPv2-C | `gtpv2.message_type` | `gtpv2.teid`, `gtpv2.f_teid_gre_key` kèm `gtpv2.f_teid_ipv4` và `gtpv2.f_teid_interface_type`, `e212.imsi`, `e164.msisdn`, `gtpv2.mei`, `gtpv2.ebi`, `gtpv2.pdn_addr_and_prefix.ipv4` | `gtpv2.seq` | `gtpv2.cause` |
| Diameter | `diameter.applicationId`, `diameter.cmd.code`, `diameter.flags.request` | `diameter.Session-Id`, `diameter.User-Name`, `diameter.Subscription-Id-Data`, `diameter.Framed-IP-Address.IPv4` | `diameter.hopbyhopid`, `diameter.endtoendid` | `diameter.Result-Code`, `diameter.Experimental-Result-Code` |
| X2AP | `x2ap.procedureCode`, `x2ap.X2AP_PDU` | `x2ap.UE_X2AP_ID`, `x2ap.mME_UE_S1AP_ID`, `x2ap.gTP_TEID` | Cặp ID của UE và mã procedure | `x2ap.radioNetwork`, `x2ap.transport`, `x2ap.protocol`, `x2ap.misc` |
| GTP-U | `gtp.message` | `gtp.teid`, `gtp.teid_data` kèm `gtp.gsn_ipv4` | — | — |

Theo Bảng C5-3, mỗi giao thức có cách ghép request với response riêng. GTPv2-C và Diameter có số thứ tự giao dịch. S1AP và X2AP không có, nên S4 để `txn` trống. S5 ghép chúng theo cặp ID của UE và mã procedure. NGAP và XnAP ở Bảng C5-4 cũng vậy.

Năm điểm riêng của các adapter này:

- **NAS-EPS, Service Request.** Message này không có trường loại message; nó được nhận ra qua security header loại 12, theo Bảng C3-3. Adapter có một luật riêng cho nó.
- **NAS-EPS, thuộc tính phân biệt biến thể.** Adapter lấy `nas-eps.emm.eps_att_type`, `nas-eps.emm.update_type_value`, `nas-eps.emm.detach_type_ul`, `nas-eps.emm.switch_off`, `nas-eps.emm.service_type` và `nas-eps.esm_request_type` vào `attrs`. Signature dùng chúng làm discriminator, ở mục C.7.3.
- **GTPv2-C, TEID.** TEID ở header là TEID của bên nhận. TEID của bên gửi nằm trong IE F-TEID, cùng với loại giao diện. **Đã kiểm** các giá trị của `gtpv2.f_teid_interface_type`: 10 là S11 phía MME, 11 là S11 phía S-GW, 6 và 7 là S5/S8 control plane phía S-GW và P-GW, 0 và 1 là S1-U phía eNB và S-GW. Adapter ghi loại giao diện làm vai trò của định danh. Trên S10, NAS nằm trong một message thành message con, có giao diện S10.
- **X2AP, hai ID cùng tên field.** Wireshark dùng một field `x2ap.UE_X2AP_ID` cho cả ID của eNB cũ và eNB mới. **Đã kiểm**: không có field riêng tên `Old_eNB_UE_X2AP_ID`. Adapter phân biệt theo thứ tự xuất hiện, theo cấu trúc của từng loại message; khi không chắc, frame được chuyển cho lượt cấu trúc ở mục C.4.5.
- **GTP-U.** Có tên cho năm loại message: End Marker, Error Indication, Echo Request, Echo Response và Supported Extension Headers Notification. Gói G-PDU đã bị lọc ở stage S1.

Với Diameter, adapter nhận ra giao diện qua `diameter.applicationId`: S6a, Gx, Rx, Gy và các application khác. Bảng các mã application và mã command nằm trong file adapter, và trong Phụ lục Z.1.

### C.5.3 Protocol adapter của 5GS: NGAP, NAS-5GS, HTTP/2 của SBI, PFCP, XnAP, GTP-U

Adapter của 5GS theo cùng mô hình. Mục này nêu bảng tóm tắt và các điểm khác so với 4G.

Bảng C5-4 tóm tắt các adapter. Cách đọc: giống Bảng C5-3.

**Bảng C5-4 – Protocol adapter của 5GS**

| Adapter | Khoá loại message | Định danh chính | Giao dịch | Cause |
|---|---|---|---|---|
| NGAP | `ngap.procedureCode`, `ngap.NGAP_PDU` | `ngap.RAN_UE_NGAP_ID`, `ngap.AMF_UE_NGAP_ID`, `ngap.fiveG_TMSI`, `ngap.pDUSessionID`, `ngap.gTP_TEID` | Cặp ID của UE và mã procedure | `ngap.radioNetwork`, `ngap.transport`, `ngap.nas`, `ngap.protocol`, `ngap.misc` |
| NAS-5GS | `nas-5gs.mm.message_type` hoặc `nas-5gs.sm.message_type` | `nas-5gs.mm.suci.msin`, `nas-5gs.5g_tmsi`, `nas-5gs.amf_set_id`, `nas-5gs.amf_pointer`, `nas-5gs.pdu_session_id`, `nas-5gs.sm.pdu_addr_inf_ipv4` | `nas-5gs.proc_trans_id` cho 5GSM | `nas-5gs.mm.5gmm_cause`, `nas-5gs.sm.5gsm_cause` |
| SBI | `http2.headers.method` và `http2.headers.path` cho request; `http2.headers.status` cho response | Tham số trong path; thuộc tính JSON được chọn; `http2.headers.location` | `tcp.stream` và `http2.streamid` | `http2.headers.status`; thuộc tính `cause` của ProblemDetails |
| PFCP | `pfcp.msg_type` | `pfcp.seid`, `pfcp.f_seid.ipv4`, `pfcp.f_teid.teid`, `pfcp.ue_ip_addr_ipv4` | `pfcp.seqno` | `pfcp.cause` |
| XnAP | `xnap.procedureCode`, `xnap.XnAP_PDU` | `xnap.NG_RANnodeUEXnAPID`, `xnap.i_RNTI_full`, `xnap.pduSession_ID`, `xnap.gtp_teid` | Cặp ID của UE và mã procedure | `xnap.radioNetwork`, `xnap.transport`, `xnap.protocol`, `xnap.misc` |
| GTP-U | `gtp.message` | `gtp.teid` | — | — |

Theo Bảng C5-4, bốn trong sáu adapter gần như là bản sao của adapter 4G tương ứng với tên field khác. Hai adapter cần thiết kế riêng là NAS-5GS và SBI.

**Message bị mã hoá.** Với một PDU NAS còn mã hoá, loại message là không biết. Phần `message.ciphered` của hai adapter NAS đặt tên chung cho nó: `nas.ciphered`.

**NAS-5GS.** Có ba điểm khác với NAS-EPS:

- Message session management không nằm trực tiếp trong message mobility management. Nó nằm trong payload container của UL NAS Transport hoặc DL NAS Transport. Adapter đọc `nas-5gs.mm.pld_cont_type` để biết container chứa gì, và tạo bản ghi riêng cho message bên trong.
- NAS message container tạo ra message lồng nhau có cùng loại, như Bảng C3-6 đã nêu. Adapter coi lần xuất hiện thứ hai của `nas-5gs.mm.message_type` là message bên trong container.
- Thuộc tính phân biệt biến thể gồm `nas-5gs.mm.5gs_reg_type`, `nas-5gs.mm.serv_type`, `nas-5gs.mm.switch_off`, `nas-5gs.mm.acc_type`, `nas-5gs.mm.req_type` và `nas-5gs.sm.pdu_session_type`. S-NSSAI và DNN, từ `nas-5gs.mm.sst`, `nas-5gs.mm.mm_sd` và `nas-5gs.cmn.dnn`, cũng đi vào `attrs`.

**NGAP và RRC_INACTIVE.** Anh đã chốt ở Q11 rằng RRC_INACTIVE có màn hình riêng. Trên N2, trạng thái này chỉ lộ ra qua vài dấu hiệu. Adapter của NGAP lấy `ngap.RRCState` từ RRC Inactive Transition Report, mã procedure 37, và nhận ra sự có mặt của Core Network Assistance Information trong Initial Context Setup Request. Trên Xn, adapter lấy `xnap.i_RNTI_full` từ Retrieve UE Context Request, mã procedure 3. Mục C.7.3 dùng các dấu hiệu này cho các biến thể 3c, 4c, 4d và 7b.

**PFCP.** Field `pfcp.seid` xuất hiện ở hai nơi: ở header, là SEID của bên nhận; và trong IE F-SEID, là SEID của bên gửi. Adapter coi giá trị đầu là của header. Cờ `pfcp.smreq_flags.sndem`, yêu cầu gửi End Marker, đi vào `attrs`; nó phân biệt các bước của handover.

**SBI.** Adapter của SBI khác hẳn các adapter còn lại, vì một message không nằm gọn trong một frame và không có mã loại message. Hình C5-1 vẽ cách adapter dựng một bản ghi. Cách đọc: đi từ trên xuống.

**Hình C5-1 – Dựng Message Record cho một message SBI**

```mermaid
flowchart TD
  H["Frame HEADERS của một stream"]
  Q{"Có :method?"}
  RQ["Request: lấy :method và :path"]
  RS["Response: lấy :status"]
  OP["Tra bảng service operation, mục C.5.4"]
  PAIR["Tìm request cùng tcp.stream và cùng streamid"]
  BODY["Tìm frame chứa body đã ghép"]
  IDS["Lấy định danh: tham số trong path, thuộc tính JSON, Location"]
  NEST["Tạo bản ghi con cho phần NAS hoặc NGAP trong multipart"]
  REC["Message Record: frame là frame của HEADERS"]
  H --> Q
  Q -->|"Có"| RQ
  Q -->|"Không"| RS
  RQ --> OP
  RS --> PAIR
  PAIR --> OP
  OP --> BODY
  BODY --> IDS
  IDS --> NEST
  NEST --> REC
```

Theo Hình C5-1, một message SBI có đúng một bản ghi, và message key của nó là của frame HEADERS. Các frame DATA không có bản ghi riêng; bản ghi trỏ tới chúng qua `body_frame` và `body_sub`. Phần `message.parts` của adapter khai cách ghép: field loại frame, giá trị nào bắt đầu message, giá trị nào là body, và cờ nào kết thúc.

Response lấy tên service operation từ request của nó. Vì vậy `msg_type` của response có dạng tên operation kèm hậu tố, ví dụ `sbi.Nsmf_PDUSession_CreateSMContext.response`. Trường `kind` là `response` khi mã trạng thái nằm trong `cause.accept` của adapter: 200, 201, 202, 204, 206, 307 và 308. Hai mã cuối là chuyển hướng, không phải từ chối. Với mọi mã khác, `kind` là `reject`.

Khi trace thiếu phần đầu của kết nối, HPACK không đọc được `:method` và `:path`. Request khi đó có tên `http2.request.unknown`, lấy từ phần `message.keyless`, và có cờ `hpack_missing`. Mục C.3.7 mô tả nguyên nhân.

Thuộc tính JSON không được lấy hết. Adapter chỉ khai các thuộc tính cần cho tương quan và phát hiện, ví dụ `supi` và `pduSessionId`. Mỗi thuộc tính là một dòng của `ids` hoặc `attrs`. Nó đọc field `json.path_with_value`, và `pattern` chọn đúng một đường dẫn:

```yaml
ids:
  supi: {field: json.path_with_value, pattern: "^/supi:(.+)$"}
```

Cây JSON đầy đủ chỉ có ở Detail pass.

**NGAP trong thân SBI.** Phần này là một IE, không phải một message NGAP, nên nó không có mã procedure. Adapter của NGAP đặt tên cho nó là `ngap.InformationElement`, cũng qua phần `message.keyless`. `msg_name` lấy từ mã của phần JSON quanh nó, qua `nested.elements` của adapter SBI.

### C.5.4 Đặt tên service operation của SBI

Scenario gọi message SBI bằng tên service operation, ví dụ Nsmf_PDUSession_CreateSMContext. Trace chỉ có method và path. Mục này nêu cách nối hai thứ đó.

**Bảng tra.** Adapter của SBI dùng một bảng, mỗi dòng gồm method, mẫu path và tên operation. Bảng C5-5 nêu một số dòng. Cách đọc: phần trong ngoặc nhọn là tham số; adapter lấy giá trị của nó làm định danh.

**Bảng C5-5 – Ví dụ ánh xạ từ method và path sang service operation**

| Method | Mẫu path | Service operation | Tham số thành định danh |
|---|---|---|---|
| POST | `/nausf-auth/v1/ue-authentications` | Nausf_UEAuthentication_Authenticate | — |
| PUT | `/nudm-uecm/v1/{ueId}/registrations/amf-3gpp-access` | Nudm_UECM_Registration | `ueId` |
| GET | `/nudm-sdm/v2/{supi}/am-data` | Nudm_SDM_Get | `supi` |
| POST | `/npcf-am-policy-control/v1/policies` | Npcf_AMPolicyControl_Create | — |
| POST | `/nsmf-pdusession/v1/sm-contexts` | Nsmf_PDUSession_CreateSMContext | — |
| POST | `/nsmf-pdusession/v1/sm-contexts/{smContextRef}/modify` | Nsmf_PDUSession_UpdateSMContext | `smContextRef` |
| POST | `/nsmf-pdusession/v1/sm-contexts/{smContextRef}/release` | Nsmf_PDUSession_ReleaseSMContext | `smContextRef` |
| POST | `/namf-comm/v1/ue-contexts/{ueContextId}/n1-n2-messages` | Namf_Communication_N1N2MessageTransfer | `ueContextId` |
| POST | `/npcf-smpolicycontrol/v1/sm-policies` | Npcf_SMPolicyControl_Create | — |

Theo Bảng C5-5, phần đầu của path, ví dụ `nsmf-pdusession`, xác định service; phần còn lại xác định operation. `make spec-generate` so mỗi dòng với file OpenAPI của Release 19.

**Sinh bảng.** Bảng đầy đủ không được viết tay. Nó được sinh từ các file OpenAPI của 3GPP, là cùng nguồn với Message Spec Catalog ở mục D.5.4. Mỗi file cho danh sách path và method. Tên operation theo cách gọi của TS 23.502 thì không có trong OpenAPI; Content Author gán tên một lần cho mỗi dòng, trong một file ở `content/adapters/`. Mỗi path trong OpenAPI có tên, hoặc có lý do vì sao không đặt tên, ở `content/spec-catalog/generators/openapi.yaml`. Không có cả hai thì lệnh dừng. Mỗi tên phải có trong TS 23.502, hoặc là tiêu đề một clause của spec giai đoạn 3 mà file đó nêu.

**Bốn trường hợp khó.** Bảng tra không đủ cho bốn trường hợp sau:

- **Tiền tố triển khai.** Path thật có thể có một tiền tố trước tên service. Adapter tìm đoạn đầu tiên khớp với một tên service đã biết và bỏ phần trước nó.
- **Phiên bản API.** Đoạn `v1` hoặc `v2` thay đổi theo release. Bảng tra khớp với mọi phiên bản, và ghi phiên bản thật vào `attrs`.
- **Callback và notification.** Khi một network function gửi notification, path là một địa chỉ do bên nhận tự chọn từ trước; nó không theo mẫu nào. Adapter nhận ra notification theo hai cách. Cách thứ nhất là header `3gpp-Sbi-Callback`, khi có. Cách thứ hai là học: khi một request trước đó trong trace mang một thuộc tính chứa địa chỉ callback, ví dụ `smContextStatusUri`, adapter ghi nhớ địa chỉ đó và loại notification tương ứng. Một request tới địa chỉ đã ghi nhớ được đặt tên theo loại đó. Header được đọc trước bảng tra. Địa chỉ có hiệu lực trên cả trace. Địa chỉ thuộc hai loại notification thì message giữ `sbi.unknown`.
- **Path khác spec.** Một lõi mạng có thể bỏ một phần của path. Bảng có thêm một dòng cho path đó, và `differences/openapi.yaml` ghi lý do.

Một request không khớp dòng nào nhận `msg_type` là `sbi.unknown`, với method và path giữ trong `attrs`. Nó vẫn hiện trong UE Timeline. Báo cáo độ phủ, ở mục C.4.7, đếm các request như vậy.

### C.5.5 Hướng của message và gán lifeline

Diagram vẽ mũi tên giữa các lifeline. Mục này nêu cách một bản ghi nhận hai đầu mũi tên: `src_node` và `dst_node`.

**Trường hợp thường.** Với phần lớn message, hai đầu là hai node có địa chỉ IP của frame, tra qua Topology Map ở mục C.2.3. Trường `interface` được suy ra từ giao thức và loại của hai node. Bảng C5-6 nêu các luật chính. Cách đọc: dòng đầu tiên khớp thì dùng.

**Bảng C5-6 – Luật suy ra giao diện**

| Giao thức | Hai đầu | Giao diện |
|---|---|---|
| S1AP | eNB và MME | S1-MME |
| NAS-EPS | UE và MME | NAS của 4G |
| GTPv2-C | MME và S-GW | S11 |
| GTPv2-C | S-GW và P-GW | S5/S8 |
| GTPv2-C | MME và MME | S10 |
| Diameter, application S6a | MME và HSS | S6a |
| Diameter, application Gx | P-GW và PCRF | Gx |
| X2AP | eNB và eNB | X2 |
| GTP-U | eNB và S-GW; gNB và UPF | S1-U; N3 |
| NGAP | gNB và AMF | N2 |
| NAS-5GS | UE và AMF; UE và SMF qua AMF | N1 |
| PFCP | SMF và UPF | N4 |
| XnAP | gNB và gNB | Xn |
| SBI | Hai network function | SBI |
| RRC, chỉ để vẽ | UE và eNB; UE và gNB | Uu |

Theo Bảng C5-6, dòng cuối không sinh bản ghi nào: trace mạng lõi không có RRC. `interfaces.yaml` vẫn khai `Uu`, để các bước vẽ RRC trong scenario qua được phép kiểm. Mọi message SBI có chung một giao diện là `SBI`. Tên service đã nằm trong `msg_type`, nên giao diện không lặp lại nó. Với GTPv2-C, loại node chưa đủ khi một node đóng hai vai. Khi đó adapter dùng thêm loại giao diện trong F-TEID, đã nêu ở mục C.5.2.

**NAS trong S1AP và NGAP.** Message NAS nằm trong một frame giữa eNB và MME, hoặc giữa gNB và AMF, nhưng hai đầu thật của nó là UE và node mạng lõi đó. Bản ghi của NAS vì vậy có một đầu là node ảo `ue`. Chiều được lấy từ message S1AP hoặc NGAP chứa nó. Với message session management của 5GS, đầu phía mạng là AMF trên N1; việc SMF mới là bên xử lý được thể hiện ở bước SBI tương ứng, không phải ở bản ghi NAS.

**NAS và NGAP trong thân SBI.** Luật trên không áp dụng cho phần NAS hoặc NGAP trong thân của một message SBI. Phần đó đi giữa hai network function, ví dụ AMF và SMF. Bản ghi của nó giữ hai đầu và giao diện của message SBI, và không có `attrs.direction`. Vẽ nó như một mũi tên từ UE sẽ sai với trace.

**Node đóng nhiều vai.** Một node có thể gộp nhiều chức năng, ví dụ S-GW và P-GW trên cùng một máy. Topology Map cho phép một node có nhiều loại. Khi đó message giữa hai chức năng của cùng một node không có trong trace; các bước tương ứng của scenario sẽ ở trạng thái NO_PACKET. Điều này đúng với thực tế và không phải lỗi.

**Node trung gian.** Một message có thể đi qua một node trung gian: DRA cho Diameter, SCP cho SBI. Trace khi đó có hai bản ghi cho cùng một message logic, một cho mỗi chặng. Cả hai được giữ. Stage Bind gán cả hai cho cùng một bước, và bước đó có trạng thái BOUND_MULTI. Màn hình Scenario có thể ẩn lifeline của node trung gian; mục E.3.2 mô tả.

**Vai trong scenario.** Message Index chỉ ghi tên node, ví dụ `eNB-A`. Nó không ghi vai như "source eNB" hay "target eNB". Vai thay đổi theo từng Procedure Instance: cùng một eNB là đích ở lần handover này và là nguồn ở lần sau. Việc gán vai thuộc stage Bind, ở mục C.8.2.

### C.5.6 Lưu trữ Parquet và truy vấn

Message Index được lưu ở dạng Parquet và truy vấn bằng DuckDB, theo lựa chọn ở Bảng B6-2. Mục này nêu bố cục file và các truy vấn chính.

**Bố cục.** Message Index của một trace và một Decode Manifest nằm trong một thư mục, theo cây ở mục B.5.5. Bảng C5-7 nêu các lựa chọn về lưu trữ. Cách đọc: cột "Lý do" gắn mỗi lựa chọn với một kiểu truy vấn.

**Bảng C5-7 – Lựa chọn lưu trữ của Message Index**

| Lựa chọn | Giá trị | Lý do |
|---|---|---|
| Chia file | Một file cho mỗi làn và mỗi dải của Index pass, sau khi đã đổi số frame | Ghi song song; không cần gộp file |
| Thứ tự dòng | Theo `frame`, rồi `sub` | Truy vấn theo khoảng thời gian và theo frame đọc ít nhóm dòng |
| Mã hoá | Từ điển cho `protocol`, `msg_type`, `src_node`, `dst_node`, `interface` | Các cột này có ít giá trị khác nhau |
| Nén | Zstandard | Tỉ lệ nén tốt với chi phí đọc thấp |
| Metadata của file | `schema_version`, `manifest_id`, `adapter_rev` | Tự mô tả; phát hiện file cũ |
| Cột `ids` và `attrs` | Danh sách cấu trúc | Số định danh thay đổi theo message |

Theo Bảng C5-7, Message Index là tập file chỉ ghi một lần. Không có cập nhật tại chỗ. Một lần chạy lại Index pass tạo một thư mục mới, dưới một `manifest_id` mới.

Kết quả của stage Correlate được ghi ở file riêng, không ghi vào Message Index: bảng `correlate/<correlation_rev>/timeline.parquet` nối mỗi message key với một UE Context. Cách tách này cho phép chạy lại Correlate mà không ghi lại Message Index, đúng với khoá cache ở Bảng C1-2.

**Truy vấn.** Port `ForIndexingMessages` che DuckDB sau một số thao tác cố định. Ba truy vấn dưới đây là ba thao tác dùng nhiều nhất. Truy vấn đầu lấy timeline của một UE, cho Studio:

```sql
SELECT m.frame, m.sub, m.ts, m.interface, m.src_node, m.dst_node,
       m.msg_type, m.cause, m.cipher_state
FROM read_parquet('index/part-*.parquet') AS m
JOIN read_parquet('correlate/cr-c7527bbeeec0/timeline.parquet') AS t USING (frame, sub)
WHERE t.ue = 'ue-c7527bbeeec0-3' AND m.dup_of IS NULL
ORDER BY m.ts, m.frame, m.sub;
```

Truy vấn thứ hai tìm mọi message mang một định danh, cho stage Correlate:

```sql
SELECT frame, sub, ts, msg_type
FROM read_parquet('index/part-*.parquet'), UNNEST(ids) AS i(id)
WHERE id.kind = 'gtpc_teid' AND id.value = '0x1a2b3c4d';
```

Truy vấn thứ ba đếm message theo loại, cho màn hình tổng quan của một trace:

```sql
SELECT protocol, msg_type, count(*) AS n,
       count(*) FILTER (WHERE cipher_state = 'ciphered') AS ciphered
FROM read_parquet('index/part-*.parquet')
WHERE dup_of IS NULL
GROUP BY ALL ORDER BY n DESC;
```

Cả ba truy vấn đọc trực tiếp từ file, không cần nạp dữ liệu vào một cơ sở dữ liệu. DuckDB chạy trong tiến trình của worker hoặc của API, ở chế độ chỉ đọc. **Đã kiểm**: cả ba truy vấn chạy được trên DuckDB 2.0.1, với một Message Index thử gồm bốn dòng. Chúng chưa được chạy trên dữ liệu thật; hiệu năng sẽ được đo khi có Message Index đầu tiên ở R0.

**Giới hạn.** Thiết kế này hợp với trace tới vài chục triệu message. Tôi chưa đo kích thước file và thời gian truy vấn. Hai số đo này được thêm vào danh sách của Bảng C4-6: kích thước Message Index theo triệu message, và thời gian của truy vấn timeline cho một UE.

Tóm lại, Message Index là một bảng phẳng, sinh từ field của tshark qua các adapter khai báo. Mỗi bản ghi nói message là gì, mang định danh nào, giữa hai node nào, và đọc được tới mức nào. Phụ lục Z.1 liệt kê các field mà adapter dùng. Chương C.6 tiếp theo dùng cột `ids` để nối các message của cùng một UE qua mọi giao diện.
