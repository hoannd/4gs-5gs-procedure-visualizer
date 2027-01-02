# Giải pháp kiến trúc chi tiết — Signature của 53 biến thể

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Signature của 53 biến thể |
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
| Part | 48 of 50 |
| Sections In This Part | §Z.3.1 đến §Z.3.4 |
| Depends On | C07, D03b, D04c |
| Creation Order | 32 of 50 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của part | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Ví dụ theo cú pháp signature thống nhất | D-2: K-05 | — |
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
| 1.11 | 2026-12-28 | Author Agent (Claude) | Bảng Z3-3 và Bảng Z3-5: thêm tên của các message mà adapter đã có; bốn tên cho trường hợp đặc biệt | ADR-PSIM-012 | Platform Architect (Hoan) |
| 1.12 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-008 | Platform Architect (Hoan) |
| 1.13 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013, T-1 | Platform Architect (Hoan) |
| 1.14 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013 | Platform Architect (Hoan) |
| 1.15 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-014 | Platform Architect (Hoan) |
| 1.16 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-015 | Platform Architect (Hoan) |
| 1.17 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.18 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Cổng G0 | Platform Architect (Hoan) |
| 1.19 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | K-07, K-09, K-10 | Platform Architect (Hoan) |
| 1.20 | 2026-12-30 | Author Agent (Claude) | Bảng Z3-3: thêm `nas-eps.EMMInformation` | ADR-PSIM-016, 017, 019, 020, 024, 025 | Platform Architect (Hoan) |
| 1.21 | 2026-12-30 | Author Agent (Claude) | Bảy tên mới ở Bảng Z3-3; signature ghép và ba họ của nội dung đợt đầu | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | Bốn message Reset; `inside` trong ví dụ `4g/attach`; khi nào phép thử nhìn lùi không xét được | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Năm chỗ của signature: `registration`, `pdu-session-establishment`, `detach`, `deregistration` | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | Họ `5g/registration-update`; Status Transfer và Modify Bearer không còn ở cột mong đợi; năm timeout chờ R2-04 | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Message mở đầu của họ `4g/attach` phải nằm trong S1AP | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Bảng Z3-9: điều kiện mới của 1d | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## Z.3 Danh mục signature của 53 biến thể

Phụ lục này liệt kê signature cho các biến thể đã đặc tả ở chương D.3 và D.4. Chương C.7 định nghĩa ngôn ngữ signature và bộ máy so khớp; phụ lục này là nội dung cụ thể: họ nào, bắt đầu bằng message nào, phân biệt biến thể bằng gì, và thất bại ra sao.

Từ bản 0.2, mọi signature theo một cú pháp duy nhất, có lược đồ ở mục Z.2.9. Các điều kiện viết bằng lời trong những bảng dưới đây, ví dụ "khi UE đang idle", có từ khoá tương ứng ở Bảng Z2-6; mục đó cũng có họ `4g/detach` viết đầy đủ làm mẫu.

Phụ lục có bốn mục. Hai mục đầu liệt kê các họ của 4G và của 5GS, kèm sổ tên chuẩn của message. Mục thứ ba là bảng discriminator. Mục cuối là failure signature, theo quyết định X-9.

Cần nói rõ hai mức tin cậy. Mức thứ nhất là tên message. Hai bảng tên chuẩn, Bảng Z3-3 và Bảng Z3-5, được sinh bằng script và đối chiếu với `tshark -G values` của bản 4.2.2: mỗi tên chuẩn ứng với một mã có thật. Các tên thêm ở bản 1.11, bản 1.20, bản 1.21 và bản 1.22 được đối chiếu với bản pin 4.6.11. Script cũng quét mọi khối YAML của bộ tài liệu này và xác nhận rằng mọi tên message của S1AP, X2AP, NGAP, XnAP, NAS, GTPv2-C, PFCP và Diameter dùng trong đó đều có trong sổ. Đây là phần **Đã kiểm**. Mức thứ hai là cấu trúc của signature: message nào bắt buộc, khoảng thời gian bao lâu, trọng số bao nhiêu. Phần này là thiết kế, chưa chạy trên trace, và có nhãn **Đề xuất — chờ duyệt**. Nó sẽ được chỉnh ở R1, theo kết quả đo ở mục G.3.3.

Phụ lục dùng khái niệm họ procedure của mục C.7.1. Hình Z3-1 vẽ các họ của 4G và các biến thể mà chúng cho ra. Cách đọc: ô chữ nhật là họ đơn; ô bo góc là signature ghép; mũi tên đi từ họ tới biến thể hoặc tới signature ghép dùng nó.

**Hình Z3-1 – Họ procedure và biến thể của 4G**

```mermaid
flowchart LR
  AT["attach"]
  DE["detach"]
  SR["s1-release"]
  SV["service-request"]
  TA["tau"]
  HS["handover-s1"]
  HX["handover-x2"]
  C5(["tau periodic rồi s1-release"])
  C9(["tau do di chuyển rồi s1-release"])
  C8A(["handover-s1 rồi tau"])
  C8B(["handover-x2 rồi tau"])
  C10(["s1-release rồi detach ngầm"])
  AT --> V1["1a, 1c, 1d, 11a, 11b"]
  DE --> V2["2a, 2b, 2c, 2d, 10a, 10b"]
  SR --> V3["3a, 3b"]
  SV --> V4["4a, 4b"]
  TA --> V5B["5b"]
  HS --> V6A["6a"]
  HX --> V6B["6b"]
  TA --> C5
  SR --> C5
  TA --> C9
  SR --> C9
  HS --> C8A
  TA --> C8A
  HX --> C8B
  TA --> C8B
  SR --> C10
  DE --> C10
  C5 --> V5A["5a"]
  C9 --> V9A["9a"]
  C8A --> V8A["8a"]
  C8B --> V8B["8b"]
  C10 --> V10C["10c"]
```

Theo Hình Z3-1, bảy họ đơn và năm signature ghép phủ 23 trong 24 biến thể của 4G. Biến thể còn lại, 7a, không có signature, theo mục C.7.3.

### Z.3.1 Signature của 4G EPS

Mục này liệt kê bảy họ đơn của 4G, năm signature ghép, và sổ tên chuẩn của message.

Bảng Z3-1 nêu bảy họ. Cách đọc: các cột ứng với các phần của signature ở Bảng C7-1; tên message bỏ tiền tố giao thức khi không gây nhầm; "một trong" nghĩa là danh sách lựa chọn.

**Bảng Z3-1 – Bảy họ procedure của 4G**

| Họ | Bắt đầu | Bắt buộc | Mong đợi, theo giao diện | Kết thúc | Window |
|---|---|---|---|---|---|
| `4g/attach` | Attach Request, nằm trực tiếp trong Initial UE Message hoặc Uplink NAS Transport của S1AP | Attach Accept | S6a: Authentication Information và Update Location; S11: Create Session và Modify Bearer; S1-MME: Initial Context Setup | Attach Complete | 30 s |
| `4g/detach` | Một trong: Detach Request; Cancel Location Request với lý do rút thuê bao; Delete Session Request khi UE đang idle và không có message NAS đi trước | — | S11 và S5/S8: Delete Session; Gx: Credit Control loại termination | UE Context Release Complete; khi không có message đó: Detach Accept, hoặc Delete Session Response | 15 s |
| `4g/s1-release` | Một trong: UE Context Release Request; Release Access Bearers Request; UE Context Release Command | UE Context Release Command | S11: Release Access Bearers | UE Context Release Complete | 10 s |
| `4g/service-request` | Service Request | Initial Context Setup Request | S11: Modify Bearer | Initial Context Setup Response | 10 s |
| `4g/tau` | Tracking Area Update Request | Tracking Area Update Accept | S1-MME: Initial Context Setup Request, chỉ với 5b | Tracking Area Update Complete, hoặc Accept khi không có Complete | 15 s |
| `4g/handover-s1` | Handover Required | Handover Request; Handover Request Acknowledge; Handover Command | S11: Modify Bearer; S1-MME: UE Context Release ở nguồn | Handover Notify | 20 s |
| `4g/handover-x2` | Một trong: Handover Request trên X2; Path Switch Request | Path Switch Request | X2: Handover Request Acknowledge, SN Status Transfer, UE Context Release; S11: Modify Bearer | Path Switch Request Acknowledge | 10 s |

Theo Bảng Z3-1, mỗi họ có một message bắt đầu nằm trên S1-MME, trừ họ `detach` ở hai lựa chọn sau. Vì vậy một trace chỉ có S1-MME vẫn đủ để phát hiện sáu trong bảy họ. Giá trị của `window` là đề xuất; Trace Custodian ghi đè được theo trace.

Họ `detach` có lựa chọn bắt đầu khó nhất: một Delete Session Request không có message NAS đi trước. Điều kiện "UE đang idle" dùng trạng thái mà bộ máy theo dõi, theo mục C.7.3. Khi trạng thái chưa biết, lựa chọn này vẫn mở ứng viên, và điểm tin cậy giảm.

Ví dụ dưới đây là signature đầy đủ của họ `4g/attach`. Phần `variants` của nó có ở mục Z.3.3; phần `failures` ở mục Z.3.4.

```yaml
family: 4g/attach
start:
  any:
    - {ref: att_req, msg_type: nas-eps.AttachRequest, inside: [s1ap.InitialUEMessage, s1ap.UplinkNASTransport]}
required:
  - {ref: att_acc, msg_type: nas-eps.AttachAccept, inside: [s1ap.InitialContextSetupRequest], after: att_req}
expected:
  - {ref: ident_req, msg_type: gtpv2.IdentificationRequest, interface: S10}
  - {ref: ident_rsp, msg_type: gtpv2.IdentificationResponse, interface: S10, after: ident_req}
  - {ref: id_req,  msg_type: nas-eps.IdentityRequest}
  - {ref: air,     msg_type: diameter.s6a.AuthenticationInformationRequest, interface: S6a}
  - {ref: auth_req, msg_type: nas-eps.AuthenticationRequest}
  - {ref: smc,     msg_type: nas-eps.SecurityModeCommand}
  - {ref: ulr,     msg_type: diameter.s6a.UpdateLocationRequest, interface: S6a}
  - {ref: ula,     msg_type: diameter.s6a.UpdateLocationAnswer,  interface: S6a, after: ulr}
  - {ref: cs_req,  msg_type: gtpv2.CreateSessionRequest,  interface: S11}
  - {ref: cs_rsp,  msg_type: gtpv2.CreateSessionResponse, interface: S11, after: cs_req}
  - {ref: ics_req, msg_type: s1ap.InitialContextSetupRequest}
  - {ref: ics_rsp, msg_type: s1ap.InitialContextSetupResponse, after: ics_req}
  - {ref: mb_req,  msg_type: gtpv2.ModifyBearerRequest,  interface: S11, after: ics_rsp}
end:
  any:
    - {ref: att_cpl, msg_type: nas-eps.AttachComplete, after: att_acc}
window: 30s
```

`att_req` có `inside`, vì ở case 11 MME mới chép nguyên Attach Request vào Identification Request trên S10. Bản chép đó không mở một instance.

Ví dụ cho thấy tỉ lệ thường gặp: một message bắt đầu, một message bắt buộc, một message kết thúc, và nhiều message mong đợi. Các message mong đợi không quyết định việc có instance hay không; chúng nuôi điểm tin cậy và discriminator.

Một chú ý về việc mã hoá. Attach Accept và Attach Complete được gửi sau Security Mode, nên bị mã hoá khi mạng không dùng EEA0 và không có key. Khi đó hai điều kiện `att_acc` và `att_cpl` không khớp được theo loại. Bộ máy dùng quy tắc ở mục C.7.5. `att_acc` có `inside`, nên một bản ghi `nas.ciphered` nằm trong Initial Context Setup Request được tính nửa điểm. `att_cpl` là message kết thúc, và bộ máy không đoán nó. Instance vẫn được tạo, với điểm thấp hơn và với outcome là `incomplete`.

Bảng Z3-2 nêu năm signature ghép. Cách đọc: cột "Chuỗi" liệt kê các họ thành phần theo thứ tự, kèm điều kiện; cột "Khoảng cách" là `within` giữa hai thành phần.

**Bảng Z3-2 – Năm signature ghép của 4G**

| Biến thể | Chuỗi | Khoảng cách tối đa |
|---|---|---|
| 5a | `tau` với loại cập nhật là periodic và Active Flag bằng 0; rồi `s1-release` | 5 s |
| 9a | `tau` với loại cập nhật là TA updating, UE ở idle trước đó; rồi `s1-release` | 5 s |
| 8a | `handover-s1`; rồi `tau` với loại cập nhật là TA updating | 10 s |
| 8b | `handover-x2`; rồi `tau` với loại cập nhật là TA updating | 10 s |
| 10c | `s1-release` với cause là mất kết nối vô tuyến; rồi `detach` không có message NAS | 3 giờ |

Theo Bảng Z3-2, khoảng cách của 10c khác hẳn các dòng khác. Nó bằng tổng của Mobile Reachable timer và Implicit Detach timer, là hai giá trị do nhà khai thác đặt, thường tính bằng chục phút tới hàng giờ. Một trace ngắn sẽ không chứa cả hai phần; khi đó chỉ phần đầu được phát hiện, như một instance của 3a với cause khác thường.

Bảng Z3-3 là sổ tên chuẩn của các message 4G dùng trong signature và trong scenario. Cách đọc: cột "Mã" là mã procedure kèm loại PDU với S1AP và X2AP, và mã loại message với các giao thức khác; cột cuối là tên mà tshark in ra cho mã đó. Sổ cũng có tên của các message mà adapter nhận ra nhưng chưa signature nào dùng, ví dụ S1 Setup và Diameter base.

**Bảng Z3-3 – Sổ tên chuẩn của message 4G, đã đối chiếu với tshark**

| Tên chuẩn | Mã | Tên trong Wireshark |
|---|---|---|
| `s1ap.InitialUEMessage` | 12, initiating | id-initialUEMessage |
| `s1ap.DownlinkNASTransport` | 11, initiating | id-downlinkNASTransport |
| `s1ap.UplinkNASTransport` | 13, initiating | id-uplinkNASTransport |
| `s1ap.InitialContextSetupRequest` | 9, initiating | id-InitialContextSetup |
| `s1ap.InitialContextSetupResponse` | 9, successful | id-InitialContextSetup |
| `s1ap.InitialContextSetupFailure` | 9, unsuccessful | id-InitialContextSetup |
| `s1ap.UEContextReleaseRequest` | 18, initiating | id-UEContextReleaseRequest |
| `s1ap.UEContextReleaseCommand` | 23, initiating | id-UEContextRelease |
| `s1ap.UEContextReleaseComplete` | 23, successful | id-UEContextRelease |
| `s1ap.Paging` | 10, initiating | id-Paging |
| `s1ap.UECapabilityInfoIndication` | 22, initiating | id-UECapabilityInfoIndication |
| `s1ap.ERABSetupRequest` | 5, initiating | id-E-RABSetup |
| `s1ap.ERABSetupResponse` | 5, successful | id-E-RABSetup |
| `s1ap.HandoverRequired` | 0, initiating | id-HandoverPreparation |
| `s1ap.HandoverCommand` | 0, successful | id-HandoverPreparation |
| `s1ap.HandoverPreparationFailure` | 0, unsuccessful | id-HandoverPreparation |
| `s1ap.HandoverRequest` | 1, initiating | id-HandoverResourceAllocation |
| `s1ap.HandoverRequestAcknowledge` | 1, successful | id-HandoverResourceAllocation |
| `s1ap.HandoverFailure` | 1, unsuccessful | id-HandoverResourceAllocation |
| `s1ap.HandoverNotify` | 2, initiating | id-HandoverNotification |
| `s1ap.HandoverCancel` | 4, initiating | id-HandoverCancel |
| `s1ap.PathSwitchRequest` | 3, initiating | id-PathSwitchRequest |
| `s1ap.PathSwitchRequestAcknowledge` | 3, successful | id-PathSwitchRequest |
| `s1ap.PathSwitchRequestFailure` | 3, unsuccessful | id-PathSwitchRequest |
| `s1ap.ENBStatusTransfer` | 24, initiating | id-eNBStatusTransfer |
| `s1ap.MMEStatusTransfer` | 25, initiating | id-MMEStatusTransfer |
| `s1ap.HandoverCancelAcknowledge` | 4, successful | id-HandoverCancel |
| `s1ap.ERABReleaseCommand` | 7, initiating | id-E-RABRelease |
| `s1ap.ERABReleaseResponse` | 7, successful | id-E-RABRelease |
| `s1ap.S1SetupRequest` | 17, initiating | id-S1Setup |
| `s1ap.S1SetupResponse` | 17, successful | id-S1Setup |
| `s1ap.S1SetupFailure` | 17, unsuccessful | id-S1Setup |
| `s1ap.UEContextModificationRequest` | 21, initiating | id-UEContextModification |
| `s1ap.UEContextModificationResponse` | 21, successful | id-UEContextModification |
| `s1ap.UEContextModificationFailure` | 21, unsuccessful | id-UEContextModification |
| `s1ap.Reset` | 14, initiating | id-Reset |
| `s1ap.ResetAcknowledge` | 14, successful | id-Reset |
| `x2ap.HandoverRequest` | 0, initiating | id-handoverPreparation |
| `x2ap.HandoverRequestAcknowledge` | 0, successful | id-handoverPreparation |
| `x2ap.HandoverPreparationFailure` | 0, unsuccessful | id-handoverPreparation |
| `x2ap.SNStatusTransfer` | 4, initiating | id-snStatusTransfer |
| `x2ap.UEContextRelease` | 5, initiating | id-uEContextRelease |
| `x2ap.HandoverCancel` | 1, initiating | id-handoverCancel |
| `nas-eps.AttachRequest` | 65 | Attach request |
| `nas-eps.AttachAccept` | 66 | Attach accept |
| `nas-eps.AttachComplete` | 67 | Attach complete |
| `nas-eps.AttachReject` | 68 | Attach reject |
| `nas-eps.DetachRequest` | 69 | Detach request |
| `nas-eps.DetachAccept` | 70 | Detach accept |
| `nas-eps.TrackingAreaUpdateRequest` | 72 | Tracking area update request |
| `nas-eps.TrackingAreaUpdateAccept` | 73 | Tracking area update accept |
| `nas-eps.TrackingAreaUpdateComplete` | 74 | Tracking area update complete |
| `nas-eps.TrackingAreaUpdateReject` | 75 | Tracking area update reject |
| `nas-eps.ServiceReject` | 78 | Service reject |
| `nas-eps.AuthenticationRequest` | 82 | Authentication request |
| `nas-eps.AuthenticationResponse` | 83 | Authentication response |
| `nas-eps.AuthenticationReject` | 84 | Authentication reject |
| `nas-eps.AuthenticationFailure` | 92 | Authentication failure |
| `nas-eps.IdentityRequest` | 85 | Identity request |
| `nas-eps.IdentityResponse` | 86 | Identity response |
| `nas-eps.SecurityModeCommand` | 93 | Security mode command |
| `nas-eps.SecurityModeComplete` | 94 | Security mode complete |
| `nas-eps.SecurityModeReject` | 95 | Security mode reject |
| `nas-eps.GUTIReallocationCommand` | 80 | GUTI reallocation command |
| `nas-eps.EMMInformation` | 97 | EMM information |
| `nas-eps.PDNConnectivityRequest` | 208 | PDN connectivity request |
| `nas-eps.PDNConnectivityReject` | 209 | PDN connectivity reject |
| `nas-eps.ActivateDefaultEPSBearerContextRequest` | 193 | Activate default EPS bearer context request |
| `nas-eps.ActivateDefaultEPSBearerContextAccept` | 194 | Activate default EPS bearer context accept |
| `nas-eps.ESMInformationRequest` | 217 | ESM information request |
| `nas-eps.ESMInformationResponse` | 218 | ESM information response |
| `nas-eps.ExtendedServiceRequest` | 76 | Extended service request |
| `nas-eps.ActivateDedicatedEPSBearerContextRequest` | 197 | Activate dedicated EPS bearer context request |
| `nas-eps.ActivateDedicatedEPSBearerContextAccept` | 198 | Activate dedicated EPS bearer context accept |
| `nas-eps.DeactivateEPSBearerContextRequest` | 205 | Deactivate EPS bearer context request |
| `nas-eps.DeactivateEPSBearerContextAccept` | 206 | Deactivate EPS bearer context accept |
| `nas-eps.PDNDisconnectRequest` | 210 | PDN disconnect request |
| `gtpv2.CreateSessionRequest` | 32 | Create Session Request |
| `gtpv2.CreateSessionResponse` | 33 | Create Session Response |
| `gtpv2.ModifyBearerRequest` | 34 | Modify Bearer Request |
| `gtpv2.ModifyBearerResponse` | 35 | Modify Bearer Response |
| `gtpv2.DeleteSessionRequest` | 36 | Delete Session Request |
| `gtpv2.DeleteSessionResponse` | 37 | Delete Session Response |
| `gtpv2.ReleaseAccessBearersRequest` | 170 | Release Access Bearers Request |
| `gtpv2.ReleaseAccessBearersResponse` | 171 | Release Access Bearers Response |
| `gtpv2.DownlinkDataNotification` | 176 | Downlink Data Notification |
| `gtpv2.DownlinkDataNotificationAcknowledge` | 177 | Downlink Data Notification Acknowledgement |
| `gtpv2.DownlinkDataNotificationFailureIndication` | 70 | Downlink Data Notification Failure Indication |
| `gtpv2.CreateIndirectDataForwardingTunnelRequest` | 166 | Create Indirect Data Forwarding Tunnel Request |
| `gtpv2.CreateIndirectDataForwardingTunnelResponse` | 167 | Create Indirect Data Forwarding Tunnel Response |
| `gtpv2.DeleteIndirectDataForwardingTunnelRequest` | 168 | Delete Indirect Data Forwarding Tunnel Request |
| `gtpv2.DeleteIndirectDataForwardingTunnelResponse` | 169 | Delete Indirect Data Forwarding Tunnel Response |
| `gtpv2.IdentificationRequest` | 128 | Identification Request |
| `gtpv2.IdentificationResponse` | 129 | Identification Response |
| `gtpv2.EchoRequest` | 1 | Echo Request |
| `gtpv2.EchoResponse` | 2 | Echo Response |
| `gtpv2.CreateBearerRequest` | 95 | Create Bearer Request |
| `gtpv2.CreateBearerResponse` | 96 | Create Bearer Response |
| `gtpv2.DeleteBearerRequest` | 99 | Delete Bearer Request |
| `gtpv2.DeleteBearerResponse` | 100 | Delete Bearer Response |
| `gtpv2.ContextRequest` | 130 | Context Request |
| `gtpv2.ContextResponse` | 131 | Context Response |
| `gtpv2.ContextAcknowledge` | 132 | Context Acknowledge |
| `gtpv2.ForwardRelocationRequest` | 133 | Forward Relocation Request |
| `gtpv2.ForwardRelocationResponse` | 134 | Forward Relocation Response |
| `gtpv2.ForwardRelocationCompleteNotification` | 135 | Forward Relocation Complete Notification |
| `gtpv2.ForwardRelocationCompleteAcknowledge` | 136 | Forward Relocation Complete Acknowledge |
| `gtpv2.ForwardAccessContextNotification` | 137 | Forward Access Context Notification |
| `gtpv2.ForwardAccessContextAcknowledge` | 138 | Forward Access Context Acknowledge |
| `gtpv2.RelocationCancelRequest` | 139 | Relocation Cancel Request |
| `gtpv2.RelocationCancelResponse` | 140 | Relocation Cancel Response |
| `gtp.EndMarker` | 254 | End Marker |
| `gtp.ErrorIndication` | 26 | Error indication |
| `gtp.EchoRequest` | 1 | Echo request |
| `gtp.EchoResponse` | 2 | Echo response |
| `gtp.SupportedExtensionHeadersNotification` | 31 | Supported extension header notification |
| `diameter.s6a.AuthenticationInformationRequest`, `diameter.s6a.AuthenticationInformationAnswer` | 318; application 16777251 | 3GPP-Authentication-Information; 3GPP S6a/S6d |
| `diameter.s6a.UpdateLocationRequest`, `diameter.s6a.UpdateLocationAnswer` | 316; application 16777251 | 3GPP-Update-Location; 3GPP S6a/S6d |
| `diameter.s6a.CancelLocationRequest`, `diameter.s6a.CancelLocationAnswer` | 317; application 16777251 | 3GPP-Cancel-Location; 3GPP S6a/S6d |
| `diameter.s6a.PurgeUERequest`, `diameter.s6a.PurgeUEAnswer` | 321; application 16777251 | 3GPP-Purge-UE; 3GPP S6a/S6d |
| `diameter.gx.CreditControlRequest`, `diameter.gx.CreditControlAnswer` | 272; application 16777238 | Credit-Control; 3GPP Gx |
| `diameter.base.CapabilitiesExchangeRequest`, `diameter.base.CapabilitiesExchangeAnswer` | 257; application 0 | Capabilities-Exchange; Diameter Common Messages |
| `diameter.base.DeviceWatchdogRequest`, `diameter.base.DeviceWatchdogAnswer` | 280; application 0 | Device-Watchdog; Diameter Common Messages |
| `diameter.base.DisconnectPeerRequest`, `diameter.base.DisconnectPeerAnswer` | 282; application 0 | Disconnect-Peer; Diameter Common Messages |
| `diameter.s6a.NotifyRequest`, `diameter.s6a.NotifyAnswer` | 323; application 16777251 | 3GPP-Notify; 3GPP S6a/S6d |
| `diameter.gx.ReAuthRequest`, `diameter.gx.ReAuthAnswer` | 258; application 16777238 | Re-Auth; 3GPP Gx |

Theo Bảng Z3-3, tên chuẩn của S1AP và X2AP không trùng với tên procedure của Wireshark. Wireshark gọi theo procedure, ví dụ `id-HandoverPreparation`; spec và scenario gọi theo message, ví dụ Handover Required và Handover Command. Adapter ở mục C.5.2 giữ ánh xạ này. Hai tên chuẩn không có trong bảng vì không có mã riêng: `nas-eps.ServiceRequest`, được nhận ra qua security header loại 12, và `nas.ciphered`, tên chung của một message NAS còn mã hoá.

### Z.3.2 Signature của 5GS

Mục này làm cùng việc cho 5GS. Hình Z3-2 vẽ các họ. Cách đọc: giống Hình Z3-1.

**Hình Z3-2 – Họ procedure và biến thể của 5GS**

```mermaid
flowchart LR
  RG["registration"]
  RU["registration-update"]
  PS["pdu-session-establishment"]
  DR["deregistration"]
  AR["an-release"]
  IT["inactive-transition"]
  SV["service-request"]
  RS["resume"]
  HN["handover-n2"]
  HX["handover-xn"]
  C5(["registration-update periodic rồi an-release"])
  C9(["registration-update mobility rồi an-release"])
  C8A(["handover-n2 rồi registration-update mobility"])
  C8B(["handover-xn rồi registration-update mobility"])
  C10(["an-release rồi deregistration ngầm"])
  RG --> V1["1a, 1c, 1d, 11a, 11b"]
  RU --> V5B["5b"]
  PS --> V1B["1b"]
  DR --> V2["2a, 2b, 2c, 2d, 10a, 10b"]
  AR --> V3["3a, 3b"]
  IT --> V3C["3c"]
  SV --> V4["4a, 4b"]
  RS --> V4C["4c, 4d, 7b"]
  HN --> V6A["6a"]
  HX --> V6B["6b"]
  RU --> C5
  AR --> C5
  RU --> C9
  AR --> C9
  HN --> C8A
  RU --> C8A
  HX --> C8B
  RU --> C8B
  AR --> C10
  DR --> C10
  C5 --> V5A["5a"]
  C9 --> V9A["9a"]
  C8A --> V8A["8a"]
  C8B --> V8B["8b"]
  C10 --> V10C["10c"]
```

Theo Hình Z3-2, 5GS có mười họ đơn và năm signature ghép, phủ 28 trong 29 biến thể; 7a không có signature. Năm signature ghép song song từng cái với 4G. 5GS dùng một procedure cho ba loại đăng ký, và signature tách chúng thành hai họ. Họ `registration` nhận loại initial và cho năm biến thể. Họ `registration-update` nhận loại periodic và mobility, và nằm trong bốn signature ghép. Lý do là một lần cập nhật không gọi AUSF và UDM, và chỉ có thể gọi PCF. Nếu dùng chung một họ, điểm của 5a và 9a giảm vì thiếu các message đó.

Bảng Z3-4 nêu mười họ. Cách đọc: giống Bảng Z3-1; tên có tiền tố N là service operation của SBI.

**Bảng Z3-4 – Mười họ procedure của 5GS**

| Họ | Bắt đầu | Bắt buộc | Mong đợi, theo giao diện | Kết thúc | Window |
|---|---|---|---|---|---|
| `5g/registration` | Registration Request loại initial | Registration Accept | SBI: Nausf_UEAuthentication_Authenticate, Nudm_UECM_Registration, Nudm_SDM_Get, Npcf_AMPolicyControl_Create; N2: Initial Context Setup | Registration Complete, hoặc Accept khi không có Complete | 30 s |
| `5g/registration-update` | Registration Request loại periodic hoặc mobility | Registration Accept | SBI: UpdateSMContext kích hoạt user plane, chỉ với 5b | Registration Complete, hoặc Accept khi không có Complete | 30 s |
| `5g/pdu-session-establishment` | Một trong: PDU Session Establishment Request; Nsmf_PDUSession_CreateSMContext; PDU Session Resource Setup Request | PDU Session Resource Setup Request | SBI: CreateSMContext, N1N2MessageTransfer, UpdateSMContext, Npcf_SMPolicyControl_Create; N4: Session Establishment và Session Modification | PDU Session Resource Setup Response | 15 s |
| `5g/deregistration` | Một trong: Deregistration Request do UE gửi; Deregistration Request do mạng gửi; ReleaseSMContext hoặc PFCP Session Deletion khi UE đang idle và không có message NAS đi trước | — | SBI: ReleaseSMContext, Npcf_SMPolicyControl_Delete, Npcf_AMPolicyControl_Delete; N4: Session Deletion | UE Context Release Complete; khi không có message đó: Deregistration Accept, hoặc response cuối của việc giải phóng | 15 s |
| `5g/an-release` | Một trong: UE Context Release Request; UE Context Release Command | UE Context Release Command | SBI: UpdateSMContext; N4: Session Modification | UE Context Release Complete | 10 s |
| `5g/inactive-transition` | RRC Inactive Transition Report với trạng thái inactive | — | — | Chính message bắt đầu | — |
| `5g/service-request` | Service Request | Initial Context Setup Request | N1: Service Accept; SBI: UpdateSMContext, hai lần; N4: Session Modification | Initial Context Setup Response | 10 s |
| `5g/resume` | Một trong: Retrieve UE Context Request; RAN Paging; RRC Inactive Transition Report với trạng thái connected | — | Xn: Retrieve UE Context Response, UE Context Release; N2: Path Switch Request và Acknowledge | Một trong: Path Switch Request Acknowledge; UE Context Release trên Xn; báo cáo chuyển trạng thái | 10 s |
| `5g/handover-n2` | Handover Required | Handover Request; Handover Request Acknowledge; Handover Command | SBI: UpdateSMContext; N4: Session Modification; N2: UE Context Release ở nguồn | Handover Notify | 20 s |
| `5g/handover-xn` | Một trong: Handover Request trên Xn; Path Switch Request | Path Switch Request | Xn: Handover Request Acknowledge, SN Status Transfer, UE Context Release; SBI: UpdateSMContext; N4: Session Modification | Path Switch Request Acknowledge | 10 s |

Theo Bảng Z3-4, hai họ có cấu trúc khác thường. Họ `inactive-transition` chỉ có một message; instance của nó luôn có điểm tin cậy thấp, và luôn cần người xác nhận. Họ `resume` không có message bắt buộc, vì mọi message của nó là tuỳ chọn theo Bảng D4-12; nó được phát hiện khi có ít nhất một trong ba dấu hiệu bắt đầu.

Họ `resume` và họ `handover-xn` dùng chung Path Switch Request. Chúng được tách bằng `exclude`: họ `handover-xn` loại ứng viên khi có Retrieve UE Context Request đi trước trên cùng UE; họ `resume` loại ứng viên khi có Handover Request trên Xn đi trước. Khi trace không có Xn, hai họ không tách được, và instance được ghi với cả hai, để Trace Custodian chọn.

Ví dụ dưới đây là signature của họ `5g/pdu-session-establishment`. Nó cho thấy cách một họ dùng được với ba mức đọc được của trace.

```yaml
family: 5g/pdu-session-establishment
start:
  any:
    - {ref: n1_req, msg_type: nas-5gs.PDUSessionEstablishmentRequest}
    - {ref: sm_ctx, msg_type: sbi.Nsmf_PDUSession_CreateSMContext}
    - {ref: n2_req, msg_type: ngap.PDUSessionResourceSetupRequest}
required:
  - {ref: n2_req, msg_type: ngap.PDUSessionResourceSetupRequest}
expected:
  - {ref: sm_ctx,  msg_type: sbi.Nsmf_PDUSession_CreateSMContext, interface: SBI}
  - {ref: n4_est,  msg_type: pfcp.SessionEstablishmentRequest,  interface: N4}
  - {ref: n4_rsp,  msg_type: pfcp.SessionEstablishmentResponse, interface: N4, after: n4_est}
  - {ref: n1n2,    msg_type: sbi.Namf_Communication_N1N2MessageTransfer, interface: SBI}
  - {ref: n1_acc,  msg_type: nas-5gs.PDUSessionEstablishmentAccept}
  - {ref: n4_mod,  msg_type: pfcp.SessionModificationRequest, interface: N4, after: n2_rsp}
end:
  any:
    - {ref: n2_rsp, msg_type: ngap.PDUSessionResourceSetupResponse, after: n2_req}
exclude:
  - {msg_type: ngap.HandoverRequired}
window: 15s
variants:
  - {variant: 5g/1b, signature: 5g/1b, when: [{on: sm_ctx, where: {attrs.request_type: INITIAL_REQUEST}, weight: 1}]}
```

Ba lựa chọn `start` ứng với ba tình huống. Khi NAS đọc được, instance bắt đầu ở message của UE. Khi NAS bị mã hoá nhưng SBI đọc được, nó bắt đầu ở lời gọi của AMF tới SMF. Khi cả hai không đọc được, nó bắt đầu ở message N2, là message không bao giờ bị mã hoá. Trong trường hợp cuối, instance chỉ có hai message, và điểm tin cậy phản ánh điều đó.

Năm signature ghép của 5GS giống Bảng Z3-2, với tên họ của 5GS: `registration-update` thay cho `tau`, `an-release` thay cho `s1-release`, `handover-n2` và `handover-xn` thay cho hai họ handover, và `deregistration` thay cho `detach`. Điều kiện về loại cập nhật thành điều kiện về loại đăng ký: periodic cho 5a, mobility cho 8a, 8b và 9a. Khoảng cách tối đa giữ nguyên, trừ 5a và 9a là 30 giây.

Bảng Z3-5 là sổ tên chuẩn của các message 5GS có mã. Cách đọc: giống Bảng Z3-3.

**Bảng Z3-5 – Sổ tên chuẩn của message 5GS, đã đối chiếu với tshark**

| Tên chuẩn | Mã | Tên trong Wireshark |
|---|---|---|
| `ngap.InitialUEMessage` | 15, initiating | id-InitialUEMessage |
| `ngap.DownlinkNASTransport` | 4, initiating | id-DownlinkNASTransport |
| `ngap.UplinkNASTransport` | 46, initiating | id-UplinkNASTransport |
| `ngap.InitialContextSetupRequest` | 14, initiating | id-InitialContextSetup |
| `ngap.InitialContextSetupResponse` | 14, successful | id-InitialContextSetup |
| `ngap.InitialContextSetupFailure` | 14, unsuccessful | id-InitialContextSetup |
| `ngap.UEContextReleaseRequest` | 42, initiating | id-UEContextReleaseRequest |
| `ngap.UEContextReleaseCommand` | 41, initiating | id-UEContextRelease |
| `ngap.UEContextReleaseComplete` | 41, successful | id-UEContextRelease |
| `ngap.Paging` | 24, initiating | id-Paging |
| `ngap.PDUSessionResourceSetupRequest` | 29, initiating | id-PDUSessionResourceSetup |
| `ngap.PDUSessionResourceSetupResponse` | 29, successful | id-PDUSessionResourceSetup |
| `ngap.PDUSessionResourceReleaseCommand` | 28, initiating | id-PDUSessionResourceRelease |
| `ngap.PDUSessionResourceReleaseResponse` | 28, successful | id-PDUSessionResourceRelease |
| `ngap.HandoverRequired` | 12, initiating | id-HandoverPreparation |
| `ngap.HandoverCommand` | 12, successful | id-HandoverPreparation |
| `ngap.HandoverPreparationFailure` | 12, unsuccessful | id-HandoverPreparation |
| `ngap.HandoverRequest` | 13, initiating | id-HandoverResourceAllocation |
| `ngap.HandoverRequestAcknowledge` | 13, successful | id-HandoverResourceAllocation |
| `ngap.HandoverFailure` | 13, unsuccessful | id-HandoverResourceAllocation |
| `ngap.HandoverNotify` | 11, initiating | id-HandoverNotification |
| `ngap.HandoverCancel` | 10, initiating | id-HandoverCancel |
| `ngap.PathSwitchRequest` | 25, initiating | id-PathSwitchRequest |
| `ngap.PathSwitchRequestAcknowledge` | 25, successful | id-PathSwitchRequest |
| `ngap.PathSwitchRequestFailure` | 25, unsuccessful | id-PathSwitchRequest |
| `ngap.UplinkRANStatusTransfer` | 49, initiating | id-UplinkRANStatusTransfer |
| `ngap.DownlinkRANStatusTransfer` | 7, initiating | id-DownlinkRANStatusTransfer |
| `ngap.RRCInactiveTransitionReport` | 37, initiating | id-RRCInactiveTransitionReport |
| `ngap.HandoverCancelAcknowledge` | 10, successful | id-HandoverCancel |
| `ngap.NGSetupRequest` | 21, initiating | id-NGSetup |
| `ngap.NGSetupResponse` | 21, successful | id-NGSetup |
| `ngap.NGSetupFailure` | 21, unsuccessful | id-NGSetup |
| `ngap.PDUSessionResourceModifyRequest` | 26, initiating | id-PDUSessionResourceModify |
| `ngap.PDUSessionResourceModifyResponse` | 26, successful | id-PDUSessionResourceModify |
| `ngap.UEContextModificationRequest` | 40, initiating | id-UEContextModification |
| `ngap.UEContextModificationResponse` | 40, successful | id-UEContextModification |
| `ngap.UEContextModificationFailure` | 40, unsuccessful | id-UEContextModification |
| `ngap.UERadioCapabilityInfoIndication` | 44, initiating | id-UERadioCapabilityInfoIndication |
| `ngap.UEContextResumeRequest` | 58, initiating | id-UEContextResume |
| `ngap.UEContextResumeResponse` | 58, successful | id-UEContextResume |
| `ngap.UEContextResumeFailure` | 58, unsuccessful | id-UEContextResume |
| `ngap.UEContextSuspendRequest` | 59, initiating | id-UEContextSuspend |
| `ngap.UEContextSuspendResponse` | 59, successful | id-UEContextSuspend |
| `ngap.UEContextSuspendFailure` | 59, unsuccessful | id-UEContextSuspend |
| `ngap.NGReset` | 20, initiating | id-NGReset |
| `ngap.NGResetAcknowledge` | 20, successful | id-NGReset |
| `xnap.HandoverRequest` | 0, initiating | id-handoverPreparation |
| `xnap.HandoverRequestAcknowledge` | 0, successful | id-handoverPreparation |
| `xnap.HandoverPreparationFailure` | 0, unsuccessful | id-handoverPreparation |
| `xnap.SNStatusTransfer` | 1, initiating | id-sNStatusTransfer |
| `xnap.RetrieveUEContextRequest` | 3, initiating | id-retrieveUEContext |
| `xnap.RetrieveUEContextResponse` | 3, successful | id-retrieveUEContext |
| `xnap.RetrieveUEContextFailure` | 3, unsuccessful | id-retrieveUEContext |
| `xnap.RANPaging` | 4, initiating | id-rANPaging |
| `xnap.UEContextRelease` | 6, initiating | id-uEContextRelease |
| `nas-5gs.RegistrationRequest` | 65 | Registration request |
| `nas-5gs.RegistrationAccept` | 66 | Registration accept |
| `nas-5gs.RegistrationComplete` | 67 | Registration complete |
| `nas-5gs.RegistrationReject` | 68 | Registration reject |
| `nas-5gs.DeregistrationRequestUEOriginating` | 69 | Deregistration request (UE originating) |
| `nas-5gs.DeregistrationAcceptUEOriginating` | 70 | Deregistration accept (UE originating) |
| `nas-5gs.DeregistrationRequestUETerminated` | 71 | Deregistration request (UE terminated) |
| `nas-5gs.DeregistrationAcceptUETerminated` | 72 | Deregistration accept (UE terminated) |
| `nas-5gs.ServiceRequest` | 76 | Service request |
| `nas-5gs.ServiceReject` | 77 | Service reject |
| `nas-5gs.ServiceAccept` | 78 | Service accept |
| `nas-5gs.AuthenticationRequest` | 86 | Authentication request |
| `nas-5gs.AuthenticationResponse` | 87 | Authentication response |
| `nas-5gs.AuthenticationReject` | 88 | Authentication reject |
| `nas-5gs.AuthenticationFailure` | 89 | Authentication failure |
| `nas-5gs.IdentityRequest` | 91 | Identity request |
| `nas-5gs.IdentityResponse` | 92 | Identity response |
| `nas-5gs.SecurityModeCommand` | 93 | Security mode command |
| `nas-5gs.SecurityModeComplete` | 94 | Security mode complete |
| `nas-5gs.SecurityModeReject` | 95 | Security mode reject |
| `nas-5gs.ULNASTransport` | 103 | UL NAS transport |
| `nas-5gs.DLNASTransport` | 104 | DL NAS transport |
| `nas-5gs.PDUSessionEstablishmentRequest` | 193 | PDU session establishment request |
| `nas-5gs.PDUSessionEstablishmentAccept` | 194 | PDU session establishment accept |
| `nas-5gs.PDUSessionEstablishmentReject` | 195 | PDU session establishment reject |
| `nas-5gs.PDUSessionReleaseCommand` | 211 | PDU session release command |
| `nas-5gs.PDUSessionReleaseComplete` | 212 | PDU session release complete |
| `nas-5gs.ConfigurationUpdateCommand` | 84 | Configuration update command |
| `nas-5gs.ConfigurationUpdateComplete` | 85 | Configuration update complete |
| `nas-5gs.PDUSessionModificationRequest` | 201 | PDU session modification request |
| `nas-5gs.PDUSessionModificationCommand` | 203 | PDU session modification command |
| `nas-5gs.PDUSessionModificationComplete` | 204 | PDU session modification complete |
| `nas-5gs.PDUSessionReleaseRequest` | 209 | PDU session release request |
| `pfcp.SessionEstablishmentRequest` | 50 | PFCP Session Establishment Request |
| `pfcp.SessionEstablishmentResponse` | 51 | PFCP Session Establishment Response |
| `pfcp.SessionModificationRequest` | 52 | PFCP Session Modification Request |
| `pfcp.SessionModificationResponse` | 53 | PFCP Session Modification Response |
| `pfcp.SessionDeletionRequest` | 54 | PFCP Session Deletion Request |
| `pfcp.SessionDeletionResponse` | 55 | PFCP Session Deletion Response |
| `pfcp.SessionReportRequest` | 56 | PFCP Session Report Request |
| `pfcp.SessionReportResponse` | 57 | PFCP Session Report Response |
| `pfcp.HeartbeatRequest` | 1 | PFCP Heartbeat Request |
| `pfcp.HeartbeatResponse` | 2 | PFCP Heartbeat Response |
| `pfcp.AssociationSetupRequest` | 5 | PFCP Association Setup Request |
| `pfcp.AssociationSetupResponse` | 6 | PFCP Association Setup Response |
| `pfcp.AssociationUpdateRequest` | 7 | PFCP Association Update Request |
| `pfcp.AssociationUpdateResponse` | 8 | PFCP Association Update Response |
| `pfcp.AssociationReleaseRequest` | 9 | PFCP Association Release Request |
| `pfcp.AssociationReleaseResponse` | 10 | PFCP Association Release Response |
| `pfcp.NodeReportRequest` | 12 | PFCP Node Report Request |
| `pfcp.NodeReportResponse` | 13 | PFCP Node Report Response |

Theo Bảng Z3-5, NAS-5GS có hai loại message cho mỗi chiều của Deregistration, nên tên chuẩn mang cả phần "UE originating" và "UE terminated". Message của SBI không có trong bảng này, vì chúng không có mã; chúng được nhận ra theo method và path. Ba tên khác cũng không có mã, và dùng cho trường hợp đặc biệt:

- `ngap.InformationElement`: phần NGAP trong thân của một message SBI, theo mục C.5.3.
- `http2.request.unknown`: request của SBI mà HPACK không đọc được `:method` và `:path`, theo mục C.3.7.
- `<adapter>.unknown`, ví dụ `s1ap.unknown`: message có mã mà adapter chưa có. Báo cáo độ phủ đếm các message này.

Cùng với `nas.ciphered`, đây là bốn tên đặc biệt của Message Index. Một signature không nên bắt đầu bằng chúng, vì chúng không cho biết loại message.

Bảng Z3-6 liệt kê các service operation mà signature và scenario của 5GS dùng. Cách đọc: cột "Dùng ở" là biến thể đầu tiên có operation đó. Khác với Bảng Z3-5, bảng này chưa được đối chiếu với nguồn nào; tên theo hiểu biết của tôi về TS 23.502, và sẽ được đối chiếu với OpenAPI khi bảng ở mục C.5.4 được sinh.

**Bảng Z3-6 – Service operation của SBI dùng trong 29 biến thể, chưa đối chiếu**

| Service operation | Giữa | Dùng ở |
|---|---|---|
| Nausf_UEAuthentication_Authenticate | AMF và AUSF | 1a |
| Nudm_UEAuthentication_Get | AUSF và UDM | 1a |
| Nudm_UECM_Registration | AMF và UDM; SMF và UDM | 1a, 1b |
| Nudm_SDM_Get, Nudm_SDM_Subscribe, Nudm_SDM_Unsubscribe | AMF và UDM; SMF và UDM | 1a, 1b, 2a |
| Nudm_UECM_Deregistration, và notification huỷ đăng ký của Nudm_UECM | AMF hoặc SMF và UDM | 2a, 2d, 11a |
| Npcf_AMPolicyControl_Create, Update, Delete | AMF và PCF | 1a, 8a, 2a |
| Npcf_SMPolicyControl_Create, Delete | SMF và PCF | 1b, 2a |
| Nsmf_PDUSession_CreateSMContext, UpdateSMContext, ReleaseSMContext | AMF và SMF | 1b, 3a, 2a |
| Namf_Communication_N1N2MessageTransfer | SMF và AMF | 1b, 4b |
| Namf_Communication_UEContextTransfer, RegistrationStatusUpdate | AMF mới và AMF cũ | 11a |
| Nnrf_NFDiscovery | Mọi network function và NRF | Tuỳ chọn ở mọi biến thể |

Theo Bảng Z3-6, 29 biến thể dùng khoảng hai mươi service operation. Ba operation của Nsmf_PDUSession xuất hiện ở gần mọi biến thể có user plane; chúng là xương sống của các signature 5GS khi SBI đọc được.

### Z.3.3 Bảng discriminator

Mục này cho các điều kiện `when` của từng biến thể, kèm trọng số. Nó mở rộng Bảng C7-2 và Bảng C7-3 thành dạng có thể chép vào file signature.

Trọng số theo ba mức. Bảng Z3-7 nêu quy ước. Cách đọc: trọng số cao hơn cho dấu hiệu chắc hơn.

**Bảng Z3-7 – Quy ước trọng số của discriminator**

| Trọng số | Loại dấu hiệu | Ví dụ |
|---|---|---|
| 3 | Sự có mặt của một message mà chỉ biến thể này có | Identification Request trên S10 |
| 2 | Giá trị của một thuộc tính trong message đọc được | Loại cập nhật là periodic |
| 1 | Sự vắng mặt của một message; hoặc ngữ cảnh | Không có Authentication Request; UE ở idle trước đó |

Theo Bảng Z3-7, sự vắng mặt có trọng số thấp nhất. Một message vắng có thể vì procedure không gửi nó, hoặc vì trace không bắt được nó. Điều kiện vắng mặt chỉ được xét khi trace của UE có giao diện mà message đó đi trên, theo mục C.7.3.

Bảng Z3-8 nêu discriminator của 4G. Cách đọc: mỗi điều kiện có trọng số trong ngoặc; `attrs` là trường của Message Record.

**Bảng Z3-8 – Discriminator của các biến thể 4G, kèm trọng số**

| Họ | Biến thể | Điều kiện |
|---|---|---|
| attach | 1a | `attrs.id_type` của Attach Request là IMSI (2); không có Identification Request (1) |
| attach | 1c | `attrs.id_type` là GUTI (2); có Identity Request (3); không có Identification Request (1) |
| attach | 1d | `attrs.id_type` là GUTI (2); không có Authentication Request (1); không có Update Location Request (1) |
| attach | 11a | Có Identification Request (3); Identification Response có `cause_class` là accept (2) |
| attach | 11b | Có Identification Request (3); Identification Response có `cause_class` là reject (2); có Identity Request (2) |
| detach | 2a | Detach Request theo chiều uplink (3) |
| detach | 2b, 10a | Detach Request theo chiều downlink (3); không có Cancel Location Request đi trước (1) |
| detach | 2c, 10b | Không có Detach Request (1); UE ở idle trước đó (1) |
| detach | 2d | Có Cancel Location Request với lý do rút thuê bao (3) |
| s1-release | 3a | Có UE Context Release Request (3); cause là user inactivity (2) |
| s1-release | 3b | Không có UE Context Release Request (3) |
| service-request | 4a | Không có Downlink Data Notification trong 10 giây trước (1); không có Paging trong 10 giây trước (1) |
| service-request | 4b | Có Paging trong 10 giây trước (3); có Downlink Data Notification trong 10 giây trước (3) |
| tau | 5b | `attrs.update_type` là periodic (2); `attrs.active_flag` là 1 (2); có Initial Context Setup Request (2) |

Theo Bảng Z3-8, điều kiện vắng mặt ở dòng 3b có trọng số 3, khác với quy ước. Lý do: UE Context Release Request đi trên S1-MME, là giao diện mà họ này luôn có; sự vắng mặt của nó vì vậy là chắc. Các biến thể của signature ghép, là 5a, 9a, 8a, 8b và 10c, không có trong bảng: điều kiện của chúng nằm ở chuỗi, theo Bảng Z3-2. Phép thử "trong 10 giây trước" không xét được khi trace không có giao diện của phép thử, hoặc khi trace bắt đầu muộn hơn khoảng đó.

Hai cặp 2b với 10a, và 2c với 10b, có cùng điều kiện. Chúng luôn hoà điểm; instance được ghi với cả hai biến thể, theo mục C.7.3.

Bảng Z3-9 nêu discriminator của 5GS. Cách đọc: giống Bảng Z3-8.

**Bảng Z3-9 – Discriminator của các biến thể 5GS, kèm trọng số**

| Họ | Biến thể | Điều kiện |
|---|---|---|
| registration | 1a | `attrs.reg_type` là initial (2); `attrs.id_type` là SUCI (2) |
| registration | 1c | Initial (2); `attrs.id_type` là 5G-GUTI (2); có Identity Request (3); không có UEContextTransfer (1) |
| registration | 1d | Initial (2); 5G-GUTI (2); không có Authentication Request (1); không có UEContextTransfer (1) |
| registration | 11a | Initial (2); có UEContextTransfer với response thành công (3) |
| registration | 11b | Initial (2); có UEContextTransfer với response lỗi (3); có Identity Request (2) |
| registration-update | 5b | `attrs.reg_type` là periodic (2); có UpdateSMContext kích hoạt user plane (2) |
| pdu-session-establishment | 1b | `attrs.request_type` của Nsmf_PDUSession_CreateSMContext là initial request (1) |
| deregistration | 2a | Deregistration Request do UE gửi (3) |
| deregistration | 2b, 10a | Deregistration Request do mạng gửi (3); không có notification của UDM đi trước (1) |
| deregistration | 2c, 10b | Không có Deregistration Request (1); UE ở idle trước đó (1) |
| deregistration | 2d | Có notification huỷ đăng ký của UDM trong 10 giây trước (3) |
| an-release | 3a | Có UE Context Release Request (3); cause là user inactivity (2) |
| an-release | 3b | Không có UE Context Release Request (3) |
| inactive-transition | 3c | `attrs.rrc_state` là inactive (3) |
| service-request | 4a | Không có Paging trong 10 giây trước (1); không có PFCP Session Report Request trong 10 giây trước (1) |
| service-request | 4b | Có Paging trên N2 trong 10 giây trước (3); có PFCP Session Report Request hoặc N1N2MessageTransfer trong 10 giây trước (3) |
| resume | 4c | Không có RAN Paging đi trước (1); báo cáo chuyển sang connected, hoặc Path Switch Request (2) |
| resume | 4d | Có RAN Paging đi trước (3) |
| resume | 7b | Cause của Retrieve UE Context Request là RNA update (3); không có báo cáo chuyển sang connected (1) |
| handover-n2 | 6a | Có Handover Required (3) |
| handover-xn | 6b | Có Path Switch Request (3); không có Retrieve UE Context Request đi trước (1) |

Theo Bảng Z3-9, nhiều điều kiện của 5GS dựa vào message trên SBI hoặc Xn. Khi các giao diện đó không đọc được, các điều kiện này không xét được, và nhiều biến thể hoà điểm. Ví dụ: không có SBI thì 1c, 1d, 11a và 11b chỉ còn phân biệt qua Identity Request và Authentication Request trên N1; 11a và 1d khi đó giống nhau. Đây là giới hạn của trace, không phải của signature, và Studio hiện nó qua trường `alternatives` của instance. Phép thử "trong 10 giây trước" không xét được khi trace không có giao diện của phép thử, hoặc khi trace bắt đầu muộn hơn khoảng đó.

### Z.3.4 Failure signature

Mục này liệt kê kết cục lỗi của từng họ, theo ba loại ở Bảng C7-10: reject, cause và timeout. Phạm vi là X-9: lỗi của các procedure trong 11 case.

Bảng Z3-10 nêu các failure signature loại `reject` và `cause`. Cách đọc: mọi message ở cột "Reject" dẫn tới outcome `failure`, trừ khi có ghi "không kết thúc"; cột "Cause" liệt kê response mà `cause_class` là reject thì dẫn tới `failure`.

**Bảng Z3-10 – Failure signature loại reject và cause**

| Họ | Reject | Cause |
|---|---|---|
| `4g/attach` | Attach Reject; Authentication Reject; Security Mode Reject; Initial Context Setup Failure. Authentication Failure và Identification Response lỗi: không kết thúc | Create Session Response; Update Location Answer; Authentication Information Answer; Credit Control Answer |
| `4g/detach` | — | Delete Session Response |
| `4g/service-request` | Service Reject; Initial Context Setup Failure | Modify Bearer Response; Downlink Data Notification Failure Indication |
| `4g/tau` | Tracking Area Update Reject | Modify Bearer Response |
| `4g/handover-s1` | Handover Preparation Failure; Handover Failure; Handover Cancel | Modify Bearer Response |
| `4g/handover-x2` | Path Switch Request Failure; Handover Preparation Failure trên X2; Handover Cancel trên X2 | Modify Bearer Response |
| `5g/registration` | Registration Reject; Authentication Reject; Security Mode Reject; Initial Context Setup Failure. Authentication Failure và response lỗi của UEContextTransfer: không kết thúc | Response có mã trạng thái 4xx hoặc 5xx của các operation với AUSF, UDM và PCF |
| `5g/registration-update` | Registration Reject; Authentication Reject; Security Mode Reject; Initial Context Setup Failure. Authentication Failure: không kết thúc | Response lỗi của Npcf_AMPolicyControl_Update |
| `5g/pdu-session-establishment` | PDU Session Establishment Reject | Response lỗi của CreateSMContext và UpdateSMContext; PFCP Session Establishment Response; PDU Session Resource Setup Response có phiên không thiết lập được |
| `5g/deregistration` | — | Response lỗi của ReleaseSMContext; PFCP Session Deletion Response |
| `5g/service-request` | Service Reject; Initial Context Setup Failure | Response lỗi của UpdateSMContext; PFCP Session Modification Response |
| `5g/handover-n2` | Handover Preparation Failure; Handover Failure; Handover Cancel | Response lỗi của UpdateSMContext; PFCP Session Modification Response bị từ chối |
| `5g/handover-xn` | Path Switch Request Failure; Handover Preparation Failure trên Xn | Response lỗi của UpdateSMContext |
| `5g/resume` | Retrieve UE Context Failure: không kết thúc với 7b | — |

Theo Bảng Z3-10, hai họ giải phóng, là `s1-release` và `an-release`, không có dòng nào: procedure giải phóng không có message từ chối. Kết cục lỗi duy nhất của chúng là timeout.

Các message có ghi "không kết thúc" là các trường hợp mà procedure có đường đi tiếp. Authentication Failure với cause về đồng bộ dẫn tới một lần xác thực lại. Response lỗi của việc lấy context dẫn tới Identity Request, và đó chính là luồng của 11b. Chúng được ghi vào instance như sự kiện, theo mục C.7.9.

Bảng Z3-11 nêu các failure signature loại `timeout`. Cách đọc: cột "Timer" là tên timer của spec khi có; cột "Giới hạn" là giá trị khởi đầu của `limit` nhân `attempts`.

**Bảng Z3-11 – Failure signature loại timeout**

| Họ | Request chờ trả lời | Response mong đợi | Timer | Giới hạn |
|---|---|---|---|---|
| `4g/attach`, `4g/tau` | Authentication Request; Security Mode Command | Authentication Response; Security Mode Complete | T3460 | 6 s, 5 lần |
| `4g/attach` | Identity Request | Identity Response | T3470 | 6 s, 5 lần |
| `4g/attach`, `4g/tau` | Attach Accept; Tracking Area Update Accept có GUTI mới | Attach Complete; Tracking Area Update Complete | T3450 | 6 s, 5 lần |
| `4g/detach` | Detach Request do mạng gửi | Detach Accept | T3422 | 6 s, 5 lần |
| `4g/service-request` | Paging | Service Request | T3413 | Do nhà khai thác đặt |
| Mọi họ của 4G | Request của GTPv2-C | Response tương ứng | T3-RESPONSE | 3 s, 3 lần |
| `4g/handover-s1` | Handover Required | Handover Command | TS1RELOCprep | Do nhà khai thác đặt |
| `4g/handover-s1` | Handover Command | UE Context Release Command ở nguồn | TS1RELOCoverall | Do nhà khai thác đặt |
| `4g/s1-release` | UE Context Release Command | UE Context Release Complete | — | 5 s |
| `5g/registration`, `5g/registration-update` | Authentication Request; Security Mode Command | Authentication Response; Security Mode Complete | T3560 | 6 s, 5 lần |
| `5g/registration` | Identity Request | Identity Response | T3570 | 6 s, 5 lần |
| `5g/registration`, `5g/registration-update` | Registration Accept có 5G-GUTI mới | Registration Complete | T3550 | 6 s, 5 lần |
| `5g/deregistration` | Deregistration Request do mạng gửi | Deregistration Accept | T3522 | 6 s, 5 lần |
| `5g/service-request` | Paging | Service Request | T3513 | Do nhà khai thác đặt |
| Mọi họ của 5GS | Request của PFCP | Response tương ứng | T1 của PFCP | 3 s, 3 lần |
| Mọi họ của 5GS | Request của SBI | Response trên cùng stream | — | 5 s |
| `5g/handover-n2` | Handover Required | Handover Command | TNGRELOCprep | Do nhà khai thác đặt |
| `5g/an-release` | UE Context Release Command | UE Context Release Complete | — | 5 s |

Theo Bảng Z3-11, tên và giá trị mặc định của các timer NAS là theo hiểu biết của tôi về TS 24.301 và TS 24.501; chúng cần được đối chiếu trước khi dùng. Điều đã kiểm là một chi tiết nhỏ: bảng cause của NGAP trong tshark 4.2.2 có giá trị mang tên timer TNGRELOCprep hết hạn, xác nhận tên của timer đó. Các giới hạn của GTPv2-C, PFCP và SBI không có giá trị chuẩn; chúng là cấu hình của từng mạng, và file signature cho Trace Custodian ghi đè.

Năm timeout sau của Bảng Z3-11 đi cùng R2-04, nên chưa có trong file signature. Hai timeout chờ Complete khi Accept có số tạm mới: T3450 của `4g/tau` và T3550 của `5g/registration-update`. Failure signature chưa nói được điều kiện "có số tạm mới", nên mỗi 5a sẽ bị báo một timeout sai. Ba timeout còn lại có giới hạn do nhà khai thác đặt: TS1RELOCprep, TS1RELOCoverall và TNGRELOCprep.

Hai dòng Paging cần được đọc cẩn thận. Paging không có trả lời là một kết cục `timeout` của họ `service-request`, nhưng instance của nó không có Service Request để bắt đầu. Vì vậy họ `service-request` có một lựa chọn `start` phụ cho trường hợp này: một Paging mà sau `limit` không có Service Request từ UE đó. Instance như vậy thuộc biến thể 4b, với outcome `timeout::no-response`.

Tóm lại, phụ lục này cho 17 họ đơn và 10 signature ghép, phủ 51 trong 53 biến thể; hai biến thể 7a không có signature. Tên của mọi message có mã đã được đối chiếu với tshark. Cấu trúc, trọng số và giới hạn là đề xuất, chờ được thử trên trace thật ở R1. Chương D.6 tiếp theo, theo thứ tự tạo, mô tả quy trình mà Content Author dùng để soạn và kiểm duyệt cả scenario lẫn các signature này.
