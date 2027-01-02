# Giải pháp kiến trúc chi tiết — Danh mục field tshark

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Danh mục field tshark |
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
| Part | 46 of 50 |
| Sections In This Part | §Z.1.1 đến §Z.1.4 |
| Depends On | C05 |
| Creation Order | 14 of 50 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của part | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Bản pin 4.6.11; đã kiểm 352 tên field trên bản pin; không đổi danh mục | D-4 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản khi phê duyệt; nội dung part này không đổi | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | QD-1 đến QD-13 | Platform Architect (Hoan) |
| 1.2 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.3 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-005 | Platform Architect (Hoan) |
| 1.4 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-004 | Platform Architect (Hoan) |
| 1.5 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-007 | Platform Architect (Hoan) |
| 1.6 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-006 | Platform Architect (Hoan) |
| 1.7 | 2026-12-28 | Author Agent (Claude) | 325 tên field thay cho 322; hai tên hiển thị ở Bảng Z1-2; ghi chú về tiền tố `ike` của dòng 5.0 sau Bảng Z1-16; kết quả so trên bản pin | ADR-PSIM-002 | Platform Architect (Hoan) |
| 1.8 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-009 | Platform Architect (Hoan) |
| 1.9 | 2026-12-28 | Author Agent (Claude) | Dòng `frame.protocols`: không dùng để đếm PDU | ADR-PSIM-010 | Platform Architect (Hoan) |
| 1.10 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-003 | Platform Architect (Hoan) |
| 1.11 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-012 | Platform Architect (Hoan) |
| 1.12 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-008 | Platform Architect (Hoan) |
| 1.13 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013, T-1 | Platform Architect (Hoan) |
| 1.14 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013 | Platform Architect (Hoan) |
| 1.15 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-014 | Platform Architect (Hoan) |
| 1.16 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-015 | Platform Architect (Hoan) |
| 1.17 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.18 | 2026-12-29 | Author Agent (Claude) | Ghi chú dưới Bảng Z1-16: giữ 4.6.11 nên tiền tố `isakmp` còn đúng | Cổng G0 | Platform Architect (Hoan) |
| 1.19 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | K-07, K-09, K-10 | Platform Architect (Hoan) |
| 1.20 | 2026-12-30 | Author Agent (Claude) | Ba tên field của NAS nằm trong danh sách bearer và PDU session | ADR-PSIM-016, 017, 019, 020, 024, 025 | Platform Architect (Hoan) |
| 1.21 | 2026-12-30 | Author Agent (Claude) | Hai mươi field mới, kiểm trên bản pin 4.6.11 | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | Ba mươi field mới, kiểm trên bản pin 4.6.11; giá trị "Riêng tư" ở Bảng Z1-1 | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## Z.1 Danh mục field tshark theo giao thức

Phụ lục này liệt kê các field của Wireshark mà protocol adapter dùng. Nó phục vụ ba việc: viết adapter, viết signature, và kiểm tra khi nâng bản Wireshark. Chương C.5 mô tả cách các field này thành Message Record; phụ lục này chỉ là danh mục.

Phụ lục có bốn mục. Mục đầu nêu cách danh mục được sinh và kiểm. Hai mục tiếp liệt kê field của 4G và của 5GS. Mục cuối nêu danh sách khởi đầu cho các miền mở rộng.

Một điều cần nói rõ ngay: mọi bảng trong phụ lục này được sinh bằng script từ tshark 4.2.2, là bản có trong môi trường soạn thảo. Bản pin của dự án là 4.6.11. Danh mục vì vậy là bản nháp có căn cứ, không phải bản cuối. **Đã kiểm** ngày 2026-12-25 trên tshark 4.6.11 build từ mã nguồn: cả 325 tên field của phụ lục này đều còn và giữ nguyên kiểu, và mọi mã ở các bảng giá trị đều khớp. Con số 322 ở các bản trước bỏ sót ba tên bắt đầu bằng `_ws`. Bản 1.20 thêm ba tên cho NAS nằm trong danh sách, bản 1.21 thêm hai mươi tên, và bản 1.22 thêm ba mươi tên, nên phụ lục nay có 378 tên. Các tên thêm này lấy từ `tshark -G fields` của bản 4.6.11. Hai tên hiển thị ở Bảng Z1-2 được sửa theo bản pin. Kết quả đầy đủ nằm ở TST-PSIM-001. Mục Z.1.1 nêu cách sinh lại trên bản pin.

### Z.1.1 Cách sinh danh mục từ bản Wireshark được pin

Tên field của Wireshark không phải là một giao diện ổn định. Một field có thể đổi tên hoặc biến mất giữa hai bản. Vì vậy danh mục không được viết tay; nó được sinh từ chính bản Wireshark đang dùng.

Hình Z1-1 vẽ quy trình. Cách đọc: đi từ trái sang phải; bước kiểm ở giữa chạy trong CI.

**Hình Z1-1 – Quy trình sinh và kiểm danh mục field**

```mermaid
flowchart LR
  IMG["Image psim-worker<br/>bản Wireshark được pin"]
  G1["tshark -G fields"]
  G2["tshark -G values"]
  AD["Các file adapter<br/>trong content/adapters"]
  CK{"Mọi field và mọi mã trong adapter đều tồn tại?"}
  CAT["Danh mục: field, kiểu, tên, cách dùng"]
  ERR["Dừng build và nêu tên field thiếu"]
  IMG --> G1
  IMG --> G2
  G1 --> CK
  G2 --> CK
  AD --> CK
  CK -->|"Có"| CAT
  CK -->|"Không"| ERR
```

Theo Hình Z1-1, có hai nguồn. Lệnh `tshark -G fields` in mọi field mà bản Wireshark biết: tên hiển thị, tên viết tắt dùng trong filter, kiểu dữ liệu và giao thức chứa nó. Lệnh `tshark -G values` in bảng giá trị của các field kiểu liệt kê, ví dụ mã procedure của S1AP. **Đã kiểm**: trên 4.2.2, lệnh đầu in khoảng 250 nghìn dòng, và cả hai lệnh chạy không cần file trace.

Bảng Z1-1 giải thích cột "Dùng cho" của các bảng trong phụ lục. Cách đọc: mỗi giá trị ứng với một phần của adapter, như ví dụ ở mục C.5.2.

**Bảng Z1-1 – Ý nghĩa của cột Dùng cho**

| Giá trị | Field được dùng để | Trường của Message Record |
|---|---|---|
| Khoá loại message | Xác định `msg_type` | `msg_type`, `msg_code`, `kind` |
| Định danh | Nối message với UE, phiên hoặc tunnel | `ids` |
| Giao dịch | Ghép request với response | `txn` |
| Cause | Biết kết quả | `cause`, `cause_class` |
| Thuộc tính | Phân biệt biến thể; phần có ghi "discriminator" được signature dùng | `attrs` |
| PDU lồng | Tìm message nằm bên trong | `parent_sub` của bản ghi con |
| Probe | Tìm thuật toán và điều kiện giải mã, ở stage S2 | Không vào Message Record |
| Mạng, kết nối, topology | Tìm hai đầu của message | `src_ip`, `conn_id`, `src_node` và các trường tương tự |
| Bản trùng, gửi lại | Áp dụng Bảng C5-2 | `dup_of`, `retrans_of`, `flags` |
| Chất lượng | Đặt cờ chất lượng | `decode_quality`, `flags` |
| Riêng tư | Thay hoặc xoá giá trị khi đóng pack, theo Bảng C9-2 | Không vào Message Record |

Theo Bảng Z1-1, một field có thể có nhiều cách dùng. Ví dụ, security header type của NAS vừa là khoá để nhận ra Service Request, vừa là đầu vào của Probe.

Ba quy tắc của danh mục:

- **Sinh lại khi đổi bản pin.** Quy trình nâng cấp ở Hình B6-3 có một bước sinh lại danh mục và so với bản cũ. Field biến mất là lỗi chặn. Field đổi kiểu là cảnh báo.
- **Không dùng field chưa có trong danh mục.** Một adapter hoặc signature tham chiếu một field ngoài danh mục thì không qua được CI.
- **Field nhạy cảm được đánh dấu.** Field chứa key, ví dụ `diameter.KASME`, chỉ được Probe đọc khi Trace Custodian yêu cầu. Nó không bao giờ đi vào Message Index.

### Z.1.2 Field của 4G

Mục này liệt kê field cho các giao thức của 4G EPS, theo thứ tự của Bảng C5-3. Trước đó là một bảng field chung, dùng cho mọi giao thức của cả hai thế hệ.

Bảng Z1-2 liệt kê các field chung về frame và về tầng truyền tải. Cách đọc: cột "Tên trong Wireshark" là tên hiển thị mà Wireshark đặt; cột "Kiểu" là kiểu dữ liệu, bỏ tiền tố `FT_`.

**Bảng Z1-2 – Field chung về frame và tầng truyền tải**

| Field | Kiểu | Tên trong Wireshark | Dùng cho |
|---|---|---|---|
| `frame.number` | UINT32 | Frame Number | Khoá: số frame |
| `frame.time_epoch` | ABSOLUTE_TIME | Epoch Arrival Time | Thời gian |
| `frame.len` | UINT32 | Frame Length | Kích thước |
| `frame.cap_len` | UINT32 | Capture Length | Chất lượng: gói bị cắt |
| `frame.protocols` | STRING | Protocols in frame | Biết giao thức nào có trong frame; không dùng để đếm PDU |
| `frame.interface_id` | UINT32 | Interface id | Điểm bắt |
| `ip.src` | IPv4 | Source Address | Mạng |
| `ip.dst` | IPv4 | Destination Address | Mạng |
| `ipv6.src` | IPv6 | Source Address | Mạng |
| `ipv6.dst` | IPv6 | Destination Address | Mạng |
| `sctp.srcport` | UINT16 | Source port | Mạng |
| `sctp.dstport` | UINT16 | Destination port | Mạng |
| `sctp.assoc_index` | UINT16 | Association index | Kết nối |
| `sctp.verification_tag` | UINT32 | Verification tag | Bản trùng |
| `sctp.data_tsn` | UINT32 | Transmission sequence number (relative) | Bản trùng |
| `sctp.data_payload_proto_id` | UINT32 | Payload protocol identifier | Nhận diện giao thức |
| `sctp.retransmission` | FRAMENUM | This TSN is a retransmission of one in frame | Gửi lại |
| `sctp.reassembled_in` | FRAMENUM | Reassembled Message in frame | Ghép mảnh |
| `udp.srcport` | UINT16 | Source Port | Mạng |
| `udp.dstport` | UINT16 | Destination Port | Mạng |
| `tcp.stream` | UINT32 | Stream index | Kết nối; giao dịch của SBI |
| `tcp.srcport` | UINT16 | Source Port | Mạng |
| `tcp.dstport` | UINT16 | Destination Port | Mạng |
| `tcp.seq_raw` | UINT32 | Sequence Number (raw) | Bản trùng |
| `tcp.len` | UINT32 | TCP Segment Len | Bản trùng |
| `tcp.analysis.retransmission` | NONE | This frame is a (suspected) retransmission | Gửi lại |
| `_ws.malformed` | protocol | Malformed Packet | Chất lượng |
| `_ws.expert.severity` | UINT32 | Severity level | Chất lượng |
| `_ws.expert.group` | UINT32 | Group | Chất lượng |

Theo Bảng Z1-2, `sctp.assoc_index` chỉ có giá trị khi preference `sctp.association_index` được bật, như Bảng C4-2. Các field về bản trùng và gửi lại phục vụ Bảng C5-2.

Bảng Z1-3 liệt kê field của S1AP.

**Bảng Z1-3 – Field của S1AP**

| Field | Kiểu | Tên trong Wireshark | Dùng cho |
|---|---|---|---|
| `s1ap.procedureCode` | UINT32 | procedureCode | Khoá loại message |
| `s1ap.S1AP_PDU` | UINT32 | S1AP-PDU | Khoá loại message |
| `s1ap.MME_UE_S1AP_ID` | UINT32 | MME-UE-S1AP-ID | Định danh |
| `s1ap.ENB_UE_S1AP_ID` | UINT32 | ENB-UE-S1AP-ID | Định danh |
| `s1ap.m_TMSI` | UINT32 | m-TMSI | Định danh |
| `s1ap.mMEC` | UINT8 | mMEC | Định danh |
| `s1ap.iMSI` | BYTES | iMSI | Định danh, trong Paging |
| `s1ap.gTP_TEID` | BYTES | gTP-TEID | Định danh của S1-U |
| `s1ap.transportLayerAddressIPv4` | IPv4 | transportLayerAddress(IPv4) | Định danh của S1-U |
| `s1ap.transportLayerAddress` | BYTES | transportLayerAddress | Định danh của S1-U |
| `s1ap.dL_gTP_TEID` | BYTES | dL-gTP-TEID | Định danh của tunnel chuyển dữ liệu khi handover |
| `s1ap.dL_transportLayerAddress` | BYTES | dL-transportLayerAddress | Định danh của tunnel chuyển dữ liệu khi handover |
| `s1ap.uL_GTP_TEID` | BYTES | uL-GTP-TEID | Định danh của tunnel chuyển dữ liệu khi handover |
| `s1ap.uL_TransportLayerAddress` | BYTES | uL-TransportLayerAddress | Định danh của tunnel chuyển dữ liệu khi handover |
| `s1ap.e_RAB_ID` | UINT32 | e-RAB-ID | Định danh |
| `s1ap.NAS_PDU` | BYTES | NAS-PDU | PDU lồng; đầu vào của Probe |
| `s1ap.nAS_PDU` | BYTES | nAS-PDU | PDU lồng trong danh sách bearer; đầu vào của Decipher |
| `s1ap.radioNetwork` | UINT32 | radioNetwork | Cause |
| `s1ap.transport` | UINT32 | transport | Cause |
| `s1ap.nas` | UINT32 | nas | Cause |
| `s1ap.protocol` | UINT32 | protocol | Cause |
| `s1ap.misc` | UINT32 | misc | Cause |
| `s1ap.HandoverType` | UINT32 | HandoverType | Thuộc tính |
| `s1ap.RRC_Establishment_Cause` | UINT32 | RRC-Establishment-Cause | Thuộc tính |
| `s1ap.tAC` | UINT16 | tAC | Thuộc tính |
| `s1ap.CSFallbackIndicator` | UINT32 | CSFallbackIndicator | Thuộc tính |
| `s1ap.Direct_Forwarding_Path_Availability` | UINT32 | Direct-Forwarding-Path-Availability | Thuộc tính |
| `s1ap.id` | UINT32 | id | Chất lượng: IE không đọc được |
| `s1ap.CellIdentity` | UINT32 | cell-ID | Riêng tư |
| `s1ap.macroENB_ID` | BYTES | macroENB-ID | Riêng tư |
| `lte-rrc.cellIdentity` | BYTES | cellIdentity | Riêng tư |
| `s1ap.Masked_IMEISV` | BYTES | Masked-IMEISV | Riêng tư |
| `s1ap.UEIdentityIndexValue` | BYTES | UEIdentityIndexValue | Riêng tư |
| `s1ap.SecurityKey` | BYTES | SecurityKey | Riêng tư: key |
| `s1ap.nextHopParameter` | BYTES | nextHopParameter | Riêng tư: key |

Theo Bảng Z1-3, năm field cause ứng với năm nhóm cause của S1AP. Một message chỉ mang một nhóm; adapter ghi tên nhóm và giá trị vào `cause`.

Bảng Z1-4 liệt kê field của NAS-EPS. Một số field có tiền tố `gsm_a` hoặc `e212`, vì dissector của NAS-EPS dùng lại các phần chung với 2G và 3G.

**Bảng Z1-4 – Field của NAS-EPS**

| Field | Kiểu | Tên trong Wireshark | Dùng cho |
|---|---|---|---|
| `nas-eps.security_header_type` | UINT8 | Security header type | Khoá; Probe |
| `nas-eps.seq_no` | UINT8 | Sequence number | Probe |
| `nas-eps.nas_msg_emm_type` | UINT8 | NAS EPS Mobility Management Message Type | Khoá loại message |
| `nas-eps.nas_msg_esm_type` | UINT8 | NAS EPS session management messages | Khoá loại message |
| `e212.imsi` | STRING | IMSI | Định danh |
| `e212.mcc` | STRING | Mobile Country Code (MCC) | Định danh; phần của SUCI ở 5GS |
| `e212.mnc` | STRING | Mobile Network Code (MNC) | Định danh; phần của SUCI ở 5GS |
| `nas-eps.emm.type_of_id` | UINT8 | Type of identity | Thuộc tính |
| `nas-eps.emm.m_tmsi` | UINT32 | M-TMSI | Định danh |
| `nas-eps.emm.mme_grp_id` | UINT16 | MME Group ID | Định danh |
| `nas-eps.emm.mme_code` | UINT8 | MME Code | Định danh |
| `gsm_a.imeisv` | STRING | IMEISV | Định danh |
| `nas-eps.bearer_id` | UINT8 | EPS bearer identity | Định danh |
| `nas-eps.esm.linked_bearer_id` | UINT8 | Linked EPS bearer identity | Định danh |
| `nas-eps.esm.proc_trans_id` | UINT8 | Procedure transaction identity | Giao dịch |
| `gsm_a.gm.sm.apn` | STRING | APN | Thuộc tính |
| `nas-eps.emm.cause` | UINT8 | Cause | Cause |
| `nas-eps.esm.cause` | UINT8 | Cause | Cause |
| `nas-eps.emm.eps_att_type` | UINT8 | EPS attach type | Thuộc tính: discriminator |
| `nas-eps.emm.EPS_attach_result` | UINT8 | Attach result | Thuộc tính |
| `nas-eps.emm.update_type_value` | UINT8 | EPS update type value | Thuộc tính: discriminator |
| `nas-eps.emm.eps_update_result_value` | UINT8 | EPS update result value | Thuộc tính |
| `nas-eps.emm.detach_type_ul` | UINT8 | Detach Type | Thuộc tính: discriminator |
| `nas-eps.emm.detach_type_dl` | UINT8 | Detach Type | Thuộc tính: discriminator |
| `nas-eps.emm.switch_off` | UINT8 | Switch off | Thuộc tính: discriminator |
| `nas-eps.emm.service_type` | UINT8 | Service type | Thuộc tính: discriminator |
| `nas-eps.emm.active_flg` | BOOLEAN | Active flag | Thuộc tính |
| `nas-eps.esm_pdn_type` | UINT8 | PDN type | Thuộc tính |
| `nas-eps.esm.pdn_ipv4` | IPv4 | PDN IPv4 | Định danh |
| `nas-eps.esm_request_type` | UINT8 | Request type | Thuộc tính |
| `nas-eps.emm.toc` | UINT8 | Type of ciphering algorithm | Probe |
| `nas-eps.emm.toi` | UINT8 | Type of integrity protection algorithm | Probe |
| `nas-eps.emm.nas_key_set_id` | UINT8 | NAS key set identifier | Probe |
| `gsm_a.dtap.rand` | BYTES | RAND value | Probe |
| `gsm_a.dtap.autn` | BYTES | AUTN value | Probe |
| `e212.gummei.mcc` | STRING | Mobile Country Code (MCC) | Định danh, phần PLMN của GUTI |
| `e212.gummei.mnc` | STRING | Mobile Network Code (MNC) | Định danh, phần PLMN của GUTI |
| `nas-eps.extraneous_data` | NONE | Extraneous Data, dissector bug or later version spec (report to wireshark.org) | Chất lượng: IE không đọc được |
| `e212.assoc.imsi` | STRING | Association IMSI | Riêng tư |
| `3gpp.tmsi` | UINT32 | TMSI/P-TMSI/M-TMSI/5G-TMSI | Riêng tư |

Theo Bảng Z1-4, nhóm thuộc tính có ghi "discriminator" là nhóm quan trọng nhất cho stage Detect. Ví dụ, `nas-eps.emm.switch_off` phân biệt hai biến thể detach.

Bảng Z1-5 liệt kê field của GTPv2-C. IMSI của GTPv2-C dùng field `e212.imsi`, đã có ở Bảng Z1-4.

**Bảng Z1-5 – Field của GTPv2-C**

| Field | Kiểu | Tên trong Wireshark | Dùng cho |
|---|---|---|---|
| `gtpv2.message_type` | UINT8 | Message Type | Khoá loại message |
| `gtpv2.teid` | UINT32 | Tunnel Endpoint Identifier | Định danh |
| `gtpv2.seq` | UINT24 | Sequence Number | Giao dịch |
| `gtpv2.cause` | UINT8 | Cause | Cause |
| `gtpv2.cause_off_ie_t` | UINT8 | Type of the offending IE | Cause |
| `gtpv2.f_teid_gre_key` | UINT32 | TEID/GRE Key | Định danh |
| `gtpv2.f_teid_ipv4` | IPv4 | F-TEID IPv4 | Định danh |
| `gtpv2.f_teid_interface_type` | UINT8 | Interface Type | Vai trò của định danh; giao diện |
| `e164.msisdn` | STRING | E.164 number (MSISDN) | Định danh |
| `gtpv2.mei` | STRING | MEI(Mobile Equipment Identity) | Định danh |
| `gtpv2.ebi` | UINT8 | EPS Bearer ID (EBI) | Định danh |
| `gtpv2.pdn_addr_and_prefix.ipv4` | IPv4 | PDN Address and Prefix(IPv4) | Định danh |
| `gtpv2.apn` | STRING | APN (Access Point Name) | Thuộc tính |
| `gtpv2.rat_type` | UINT8 | RAT Type | Thuộc tính |
| `gtpv2.pdn_type` | UINT8 | PDN Type | Thuộc tính |
| `gtpv2.hi` | BOOLEAN | HI (Handover Indication) | Thuộc tính: discriminator |
| `gtpv2.oi` | BOOLEAN | OI (Operation Indication) | Thuộc tính: discriminator |
| `gtpv2.si` | BOOLEAN | SI (Scope Indication) | Thuộc tính: discriminator |
| `gtpv2.israi` | BOOLEAN | ISRAI (Idle mode Signalling Reduction Activation Indication) | Thuộc tính |
| `gtpv2.tai_tac` | UINT16 | Tracking Area Code | Thuộc tính |
| `gtpv2.ecgi_eci` | UINT32 | ECI (E-UTRAN Cell Identifier) | Thuộc tính |
| `gtpv2.p` | UINT8 | Piggybacking flag (P) | Message đi kèm |
| `gtpv2.ie_data_not_dissected` | NONE | IE data not dissected yet | Chất lượng: IE không đọc được |
| `gtpv2.mm_context_kasme` | BYTES | Kasme | Riêng tư: key |
| `gtpv2.mm_context_nh` | BYTES | NH (Next Hop) | Riêng tư: key |

Theo Bảng Z1-5, ba field của F-TEID luôn đi cùng nhau: giá trị TEID, địa chỉ, và loại giao diện. Một message có thể mang nhiều F-TEID; đây là một nguồn của vấn đề căn hàng ở mục C.4.5.

Bảng Z1-6 liệt kê field của Diameter. Tên field của AVP đến từ từ điển Diameter của Wireshark, nên giữ nguyên dấu gạch nối và chữ hoa.

**Bảng Z1-6 – Field của Diameter**

| Field | Kiểu | Tên trong Wireshark | Dùng cho |
|---|---|---|---|
| `diameter.applicationId` | UINT32 | ApplicationId | Khoá loại message; giao diện |
| `diameter.cmd.code` | UINT32 | Command Code | Khoá loại message |
| `diameter.flags.request` | BOOLEAN | Request | Khoá loại message |
| `diameter.flags.error` | BOOLEAN | Error | Cause |
| `diameter.Session-Id` | STRING | Session-Id | Định danh |
| `diameter.User-Name` | STRING | User-Name | Định danh |
| `diameter.Subscription-Id-Data` | STRING | Subscription-Id-Data | Định danh |
| `diameter.Subscription-Id-Type` | INT32 | Subscription-Id-Type | Định danh |
| `diameter.Framed-IP-Address` | BYTES | Framed-IP-Address | Định danh |
| `diameter.Framed-IP-Address.IPv4` | IPv4 | Framed-IP-Address Address | Định danh |
| `diameter.Called-Station-Id` | STRING | Called-Station-Id | Thuộc tính |
| `diameter.hopbyhopid` | UINT32 | Hop-by-Hop Identifier | Giao dịch |
| `diameter.endtoendid` | UINT32 | End-to-End Identifier | Giao dịch |
| `diameter.Result-Code` | INT32 | Result-Code | Cause |
| `diameter.Experimental-Result-Code` | INT32 | Experimental-Result-Code | Cause |
| `diameter.Origin-Host` | STRING | Origin-Host | Topology |
| `diameter.Destination-Host` | STRING | Destination-Host | Topology |
| `diameter.CC-Request-Type` | INT32 | CC-Request-Type | Thuộc tính: discriminator |
| `diameter.CC-Request-Number` | UINT32 | CC-Request-Number | Thuộc tính |
| `diameter.Cancellation-Type` | INT32 | Cancellation-Type | Thuộc tính |
| `diameter.Visited-PLMN-Id` | BYTES | Visited-PLMN-Id | Thuộc tính |
| `diameter.RAT-Type` | INT32 | RAT-Type | Thuộc tính |
| `diameter.Charging-Rule-Name` | BYTES | Charging-Rule-Name | Thuộc tính |
| `diameter.Event-Trigger` | INT32 | Event-Trigger | Thuộc tính |
| `diameter.RAND` | BYTES | RAND | Probe: ghép vector xác thực |
| `diameter.KASME` | BYTES | KASME | Probe: đề xuất key |
| `diameter.avp.code.unknown` | NONE | Unknown AVP, if you know what this is you can add it to dictionary.xml | Chất lượng: IE không đọc được |
| `diameter.IMEI` | STRING | IMEI | Riêng tư |

Theo Bảng Z1-6, hai field cuối chỉ dành cho Probe, theo mục C.3.3. Chúng được đánh dấu nhạy cảm.

Bảng Z1-7 liệt kê field của X2AP và GTP-U.

**Bảng Z1-7 – Field của X2AP và GTP-U**

| Field | Kiểu | Tên trong Wireshark | Dùng cho |
|---|---|---|---|
| `x2ap.procedureCode` | UINT32 | procedureCode | Khoá loại message |
| `x2ap.X2AP_PDU` | UINT32 | X2AP-PDU | Khoá loại message |
| `x2ap.UE_X2AP_ID` | UINT32 | UE-X2AP-ID | Định danh |
| `x2ap.new_eNB_UE_X2AP_ID` | UINT32 | new-eNB-UE-X2AP-ID | Định danh |
| `x2ap.mME_UE_S1AP_ID` | UINT32 | mME-UE-S1AP-ID | Định danh |
| `x2ap.gTP_TEID` | BYTES | gTP-TEID | Định danh |
| `x2ap.e_RAB_ID` | UINT32 | e-RAB-ID | Định danh |
| `x2ap.radioNetwork` | UINT32 | radioNetwork | Cause |
| `x2ap.transport` | UINT32 | transport | Cause |
| `x2ap.protocol` | UINT32 | protocol | Cause |
| `x2ap.misc` | UINT32 | misc | Cause |
| `gtp.message` | UINT8 | Message Type | Khoá loại message |
| `gtp.teid` | UINT32 | TEID | Định danh |
| `gtp.teid_data` | UINT32 | TEID Data I | Định danh của tunnel trong Error Indication |
| `gtp.gsn_ipv4` | IPv4 | GSN address IPv4 | Định danh của tunnel trong Error Indication |

Theo Bảng Z1-7, X2AP không có field riêng cho ID của eNB cũ; mục C.5.2 đã nêu cách xử lý.

Bảng Z1-8 liệt kê mã của các loại message mà 24 biến thể của 4G cần. Cách đọc: cột "Tên trong Wireshark" lấy từ `tshark -G values`; tên chuẩn trong `msg_type` do adapter đặt.

**Bảng Z1-8 – Mã message của 4G dùng trong 24 biến thể**

| Giao thức | Mã | Tên trong Wireshark |
|---|---|---|
| S1AP | 0 | id-HandoverPreparation |
| S1AP | 1 | id-HandoverResourceAllocation |
| S1AP | 2 | id-HandoverNotification |
| S1AP | 3 | id-PathSwitchRequest |
| S1AP | 4 | id-HandoverCancel |
| S1AP | 5 | id-E-RABSetup |
| S1AP | 7 | id-E-RABRelease |
| S1AP | 9 | id-InitialContextSetup |
| S1AP | 10 | id-Paging |
| S1AP | 11 | id-downlinkNASTransport |
| S1AP | 12 | id-initialUEMessage |
| S1AP | 13 | id-uplinkNASTransport |
| S1AP | 18 | id-UEContextReleaseRequest |
| S1AP | 21 | id-UEContextModification |
| S1AP | 22 | id-UECapabilityInfoIndication |
| S1AP | 23 | id-UEContextRelease |
| S1AP | 24 | id-eNBStatusTransfer |
| S1AP | 25 | id-MMEStatusTransfer |
| X2AP | 0 | id-handoverPreparation |
| X2AP | 1 | id-handoverCancel |
| X2AP | 4 | id-snStatusTransfer |
| X2AP | 5 | id-uEContextRelease |
| GTPv2-C | 32 | Create Session Request |
| GTPv2-C | 33 | Create Session Response |
| GTPv2-C | 34 | Modify Bearer Request |
| GTPv2-C | 35 | Modify Bearer Response |
| GTPv2-C | 36 | Delete Session Request |
| GTPv2-C | 37 | Delete Session Response |
| GTPv2-C | 95 | Create Bearer Request |
| GTPv2-C | 96 | Create Bearer Response |
| GTPv2-C | 99 | Delete Bearer Request |
| GTPv2-C | 100 | Delete Bearer Response |
| GTPv2-C | 130 | Context Request |
| GTPv2-C | 131 | Context Response |
| GTPv2-C | 132 | Context Acknowledge |
| GTPv2-C | 133 | Forward Relocation Request |
| GTPv2-C | 134 | Forward Relocation Response |
| GTPv2-C | 135 | Forward Relocation Complete Notification |
| GTPv2-C | 136 | Forward Relocation Complete Acknowledge |
| GTPv2-C | 166 | Create Indirect Data Forwarding Tunnel Request |
| GTPv2-C | 167 | Create Indirect Data Forwarding Tunnel Response |
| GTPv2-C | 168 | Delete Indirect Data Forwarding Tunnel Request |
| GTPv2-C | 169 | Delete Indirect Data Forwarding Tunnel Response |
| GTPv2-C | 170 | Release Access Bearers Request |
| GTPv2-C | 171 | Release Access Bearers Response |
| GTPv2-C | 176 | Downlink Data Notification |
| GTPv2-C | 177 | Downlink Data Notification Acknowledgement |
| GTP-U | 26 | Error indication |
| GTP-U | 254 | End Marker |
| NAS-EPS, EMM | 65 | Attach request |
| NAS-EPS, EMM | 66 | Attach accept |
| NAS-EPS, EMM | 67 | Attach complete |
| NAS-EPS, EMM | 68 | Attach reject |
| NAS-EPS, EMM | 69 | Detach request |
| NAS-EPS, EMM | 70 | Detach accept |
| NAS-EPS, EMM | 72 | Tracking area update request |
| NAS-EPS, EMM | 73 | Tracking area update accept |
| NAS-EPS, EMM | 74 | Tracking area update complete |
| NAS-EPS, EMM | 75 | Tracking area update reject |
| NAS-EPS, EMM | 76 | Extended service request |
| NAS-EPS, EMM | 78 | Service reject |
| NAS-EPS, EMM | 82 | Authentication request |
| NAS-EPS, EMM | 83 | Authentication response |
| NAS-EPS, EMM | 85 | Identity request |
| NAS-EPS, EMM | 86 | Identity response |
| NAS-EPS, EMM | 93 | Security mode command |
| NAS-EPS, EMM | 94 | Security mode complete |
| NAS-EPS, ESM | 193 | Activate default EPS bearer context request |
| NAS-EPS, ESM | 194 | Activate default EPS bearer context accept |
| NAS-EPS, ESM | 197 | Activate dedicated EPS bearer context request |
| NAS-EPS, ESM | 198 | Activate dedicated EPS bearer context accept |
| NAS-EPS, ESM | 205 | Deactivate EPS bearer context request |
| NAS-EPS, ESM | 206 | Deactivate EPS bearer context accept |
| NAS-EPS, ESM | 208 | PDN connectivity request |
| NAS-EPS, ESM | 209 | PDN connectivity reject |
| NAS-EPS, ESM | 210 | PDN disconnect request |
| NAS-EPS, ESM | 217 | ESM information request |
| NAS-EPS, ESM | 218 | ESM information response |
| Diameter, application | 16777251 | 3GPP S6a/S6d |
| Diameter, application | 16777238 | 3GPP Gx |
| Diameter, application | 16777236 | 3GPP Rx |
| Diameter, command | 316 | 3GPP-Update-Location |
| Diameter, command | 317 | 3GPP-Cancel-Location |
| Diameter, command | 318 | 3GPP-Authentication-Information |
| Diameter, command | 321 | 3GPP-Purge-UE |
| Diameter, command | 323 | 3GPP-Notify |
| Diameter, command | 272 | Credit-Control |
| Diameter, command | 258 | Re-Auth |

Theo Bảng Z1-8, với S1AP và X2AP, mã chỉ xác định procedure. Loại message cụ thể, ví dụ request hay response, còn phụ thuộc field PDU: 0 là initiating message, 1 là successful outcome, 2 là unsuccessful outcome. **Đã kiểm** ba giá trị này cho `s1ap.S1AP_PDU`.

### Z.1.3 Field của 5GS

Mục này liệt kê field cho các giao thức của 5GS, theo thứ tự của Bảng C5-4. Các field chung ở Bảng Z1-2 vẫn áp dụng.

Bảng Z1-9 liệt kê field của NGAP.

**Bảng Z1-9 – Field của NGAP**

| Field | Kiểu | Tên trong Wireshark | Dùng cho |
|---|---|---|---|
| `ngap.procedureCode` | UINT32 | procedureCode | Khoá loại message |
| `ngap.NGAP_PDU` | UINT32 | NGAP-PDU | Khoá loại message |
| `ngap.RAN_UE_NGAP_ID` | UINT32 | RAN-UE-NGAP-ID | Định danh |
| `ngap.AMF_UE_NGAP_ID` | UINT64 | AMF-UE-NGAP-ID | Định danh |
| `ngap.fiveG_TMSI` | UINT32 | fiveG-TMSI | Định danh |
| `ngap.aMFSetID` | BYTES | aMFSetID | Định danh |
| `ngap.aMFPointer` | BYTES | aMFPointer | Định danh |
| `ngap.pDUSessionID` | UINT32 | pDUSessionID | Định danh |
| `ngap.gTP_TEID` | BYTES | gTP-TEID | Định danh của N3 |
| `ngap.TransportLayerAddressIPv4` | IPv4 | TransportLayerAddress (IPv4) | Định danh của N3 |
| `ngap.NAS_PDU` | BYTES | NAS-PDU | PDU lồng; đầu vào của Probe |
| `ngap.nAS_PDU` | BYTES | nAS-PDU | PDU lồng trong danh sách PDU session; đầu vào của Decipher |
| `ngap.pDUSessionNAS_PDU` | BYTES | pDUSessionNAS-PDU | PDU lồng trong danh sách PDU session; đầu vào của Decipher |
| `ngap.radioNetwork` | UINT32 | radioNetwork | Cause |
| `ngap.transport` | UINT32 | transport | Cause |
| `ngap.nas` | UINT32 | nas | Cause |
| `ngap.protocol` | UINT32 | protocol | Cause |
| `ngap.misc` | UINT32 | misc | Cause |
| `ngap.RRCEstablishmentCause` | UINT32 | RRCEstablishmentCause | Thuộc tính |
| `ngap.HandoverType` | UINT32 | HandoverType | Thuộc tính |
| `ngap.UEContextRequest` | UINT32 | UEContextRequest | Thuộc tính |
| `ngap.RRCState` | UINT32 | RRCState | Thuộc tính: RRC_INACTIVE |
| `ngap.RRCInactiveTransitionReportRequest` | UINT32 | RRCInactiveTransitionReportRequest | Thuộc tính: RRC_INACTIVE |
| `ngap.CoreNetworkAssistanceInformationForInactive_element` | NONE | CoreNetworkAssistanceInformationForInactive | Thuộc tính: RRC_INACTIVE |
| `ngap.sST` | BYTES | sST | Thuộc tính |
| `ngap.sD` | BYTES | sD | Thuộc tính |
| `ngap.tAC` | UINT24 | tAC | Thuộc tính |
| `ngap.NRCellIdentity` | UINT40 | nRCellIdentity | Thuộc tính |
| `ngap.qosFlowIdentifier` | UINT32 | qosFlowIdentifier | Thuộc tính |
| `ngap.DirectForwardingPathAvailability` | UINT32 | DirectForwardingPathAvailability | Thuộc tính |
| `ngap.id` | UINT32 | id | Chất lượng: IE không đọc được |
| `ngap.gNB_ID` | BYTES | gNB-ID | Riêng tư |
| `ngap.MaskedIMEISV` | BYTES | MaskedIMEISV | Riêng tư |
| `ngap.uEIdentityIndexValue` | UINT32 | uEIdentityIndexValue | Riêng tư |
| `ngap.SecurityKey` | BYTES | SecurityKey | Riêng tư: key |
| `ngap.nextHopNH` | BYTES | nextHopNH | Riêng tư: key |

Theo Bảng Z1-9, ba field có ghi "RRC_INACTIVE" phục vụ các biến thể 3c, 4c, 4d và 7b, theo quyết định Q11.

Bảng Z1-10 liệt kê field của NAS-5GS.

**Bảng Z1-10 – Field của NAS-5GS**

| Field | Kiểu | Tên trong Wireshark | Dùng cho |
|---|---|---|---|
| `nas-5gs.epd` | UINT8 | Extended protocol discriminator | Khoá: 5GMM hoặc 5GSM |
| `nas-5gs.security_header_type` | UINT8 | Security header type | Khoá; Probe |
| `nas-5gs.seq_no` | UINT8 | Sequence number | Probe |
| `nas-5gs.mm.message_type` | UINT8 | Message type | Khoá loại message |
| `nas-5gs.sm.message_type` | UINT8 | Message type | Khoá loại message |
| `nas-5gs.mm.type_id` | UINT8 | Type of identity | Thuộc tính |
| `nas-5gs.mm.suci.msin` | STRING | MSIN | Định danh |
| `nas-5gs.mm.suci.scheme_id` | UINT8 | Protection scheme Id | Thuộc tính |
| `nas-5gs.mm.suci.routing_indicator` | STRING | Routing indicator | Định danh; phần của SUCI |
| `nas-5gs.mm.suci.pki` | UINT8 | Home network public key identifier | Định danh; phần của SUCI |
| `nas-5gs.mm.suci.scheme_output` | BYTES | Scheme output | Định danh; phần của SUCI |
| `nas-5gs.5g_tmsi` | UINT32 | 5G-TMSI | Định danh |
| `nas-5gs.amf_region_id` | UINT8 | AMF Region ID | Định danh |
| `nas-5gs.amf_set_id` | UINT16 | AMF Set ID | Định danh |
| `nas-5gs.amf_pointer` | UINT8 | AMF Pointer | Định danh |
| `nas-5gs.mm.imeisv` | STRING | IMEISV | Định danh |
| `nas-5gs.pdu_session_id` | UINT8 | PDU session identity | Định danh |
| `nas-5gs.sm.pdu_addr_inf_ipv4` | IPv4 | PDU address information | Định danh |
| `nas-5gs.proc_trans_id` | UINT8 | Procedure transaction identity | Giao dịch |
| `nas-5gs.mm.5gmm_cause` | UINT8 | 5GMM cause | Cause |
| `nas-5gs.sm.5gsm_cause` | UINT8 | 5GSM cause | Cause |
| `nas-5gs.mm.5gs_reg_type` | UINT8 | 5GS registration type | Thuộc tính: discriminator |
| `nas-5gs.mm.for` | BOOLEAN | Follow-On Request bit (FOR) | Thuộc tính |
| `nas-5gs.mm.reg_res.res` | UINT8 | 5GS registration result | Thuộc tính |
| `nas-5gs.mm.serv_type` | UINT8 | Service type | Thuộc tính: discriminator |
| `nas-5gs.mm.switch_off` | BOOLEAN | Switch off | Thuộc tính: discriminator |
| `nas-5gs.mm.re_reg_req` | BOOLEAN | Re-registration required | Thuộc tính |
| `nas-5gs.mm.acc_type` | UINT8 | Access type | Thuộc tính |
| `nas-5gs.mm.req_type` | UINT8 | Request type | Thuộc tính |
| `nas-5gs.mm.pld_cont_type` | UINT8 | Payload container type | PDU lồng |
| `nas-5gs.cmn.dnn` | STRING | DNN | Thuộc tính |
| `nas-5gs.mm.sst` | UINT8 | Slice/service type (SST) | Thuộc tính |
| `nas-5gs.mm.mm_sd` | UINT24 | Slice differentiator (SD) | Thuộc tính |
| `nas-5gs.sm.pdu_session_type` | UINT8 | PDU session type | Thuộc tính |
| `nas-5gs.sm.sel_sc_mode` | UINT8 | Selected SSC mode | Thuộc tính |
| `nas-5gs.pdu_ses_sts_psi_1_b1` | BOOLEAN | PSI(1) | Thuộc tính |
| `nas-5gs.ul_data_sts_psi_1_b1` | BOOLEAN | PSI(1) | Thuộc tính |
| `nas-5gs.mm.ng_ran_rcu` | BOOLEAN | NG-RAN Radio Capability Update (NG-RAN-RCU) | Thuộc tính |
| `nas-5gs.tac` | UINT24 | TAC | Thuộc tính |
| `nas-5gs.mm.nas_sec_algo_enc` | UINT8 | Type of ciphering algorithm | Probe |
| `nas-5gs.mm.nas_sec_algo_ip` | UINT8 | Type of integrity protection algorithm | Probe |
| `nas-5gs.mm.nas_key_set_id` | UINT8 | NAS key set identifier | Probe |
| `nas-5gs.mm.nas_key_set_id.h1` | UINT8 | NAS key set identifier | Probe |
| `nas-5gs.mm.abba_contents` | BYTES | ABBA Contents | Probe |
| `e212.guami.mcc` | STRING | Mobile Country Code (MCC) | Định danh, phần PLMN của 5G-GUTI |
| `e212.guami.mnc` | STRING | Mobile Network Code (MNC) | Định danh, phần PLMN của 5G-GUTI |
| `nas-5gs.extraneous_data` | NONE | Extraneous Data, dissector bug or later version spec (report to wireshark.org) | Chất lượng: IE không đọc được |

Theo Bảng Z1-10, NAS-5GS không có field IMSI. Định danh thuê bao nằm trong SUCI; khi SUCI dùng null scheme, phần MSIN đọc được ở `nas-5gs.mm.suci.msin`.

Bảng Z1-11 liệt kê field của SBI: HTTP/2, JSON, multipart và TLS.

**Bảng Z1-11 – Field của HTTP/2, JSON, multipart và TLS**

| Field | Kiểu | Tên trong Wireshark | Dùng cho |
|---|---|---|---|
| `http2.streamid` | UINT32 | Stream Identifier | Giao dịch |
| `http2.type` | UINT8 | Type | Loại frame |
| `http2.headers.method` | STRING | :method | Khoá loại message |
| `http2.headers.path` | STRING | :path | Khoá loại message |
| `http2.headers.status` | UINT16 | :status | Khoá; cause |
| `http2.headers.authority` | STRING | :authority | Topology |
| `http2.headers.content_type` | STRING | content-type | Nhận diện multipart |
| `http2.headers.content_encoding` | STRING | content-encoding | Chất lượng |
| `http2.headers.location` | STRING | location | Định danh |
| `http2.header.name` | STRING | Name | Header của 3GPP |
| `http2.header.value` | STRING | Value | Header của 3GPP |
| `http2.flags.end_stream` | BOOLEAN | End Stream | Ranh giới message |
| `http2.body.reassembled.in` | FRAMENUM | Reassembled body in frame | Frame chứa body |
| `http2.rst_stream.error` | UINT32 | Error | Cause |
| `http2.goaway.error` | UINT32 | Error | Cause |
| `http2.magic` | STRING | Magic | Nhận diện đầu kết nối |
| `json.path_with_value` | STRING | Path with value | Định danh trong body |
| `json.key` | STRING | Key | Định danh trong body |
| `json.value.string` | STRING | String value | Định danh trong body |
| `mime_multipart.header.content-type` | STRING | Content-Type | PDU lồng |
| `mime_multipart.header.content-id` | STRING | Content-Id | PDU lồng |
| `tls.handshake.type` | UINT8 | Handshake Type | Probe |
| `tls.handshake.random` | BYTES | Random | Probe |
| `tls.handshake.version` | UINT16 | Version | Probe; phiên bản của TLS 1.2 |
| `tls.handshake.extensions.supported_version` | UINT16 | Supported Version | Probe; phiên bản của TLS 1.3 |
| `tls.record.opaque_type` | UINT8 | Opaque Type | Probe; record đã mã hoá của TLS 1.3 |
| `tls.handshake.extensions_server_name` | STRING | Server Name | Probe; topology |
| `tls.record.version` | UINT16 | Version | Probe |
| `tls.record.content_type` | UINT8 | Content Type | Probe |
| `tls.app_data` | BYTES | Encrypted Application Data | Nhận diện record chưa giải mã |

Theo Bảng Z1-11, adapter của SBI dùng `tcp.stream` cùng `http2.streamid` làm khoá giao dịch. Các header riêng của 3GPP, ví dụ `3gpp-Sbi-Callback`, không có field riêng; adapter đọc chúng qua cặp `http2.header.name` và `http2.header.value`.

Bảng Z1-12 liệt kê field của PFCP.

**Bảng Z1-12 – Field của PFCP**

| Field | Kiểu | Tên trong Wireshark | Dùng cho |
|---|---|---|---|
| `pfcp.msg_type` | UINT8 | Message Type | Khoá loại message |
| `pfcp.s` | BOOLEAN | SEID (S) | Có SEID ở header |
| `pfcp.seid` | UINT64 | SEID | Định danh |
| `pfcp.seqno` | UINT24 | Sequence Number | Giao dịch |
| `pfcp.cause` | UINT8 | Cause | Cause |
| `pfcp.offending_ie` | UINT16 | Type of the offending IE | Cause |
| `pfcp.f_seid.ipv4` | IPv4 | IPv4 address | Định danh |
| `pfcp.f_teid.teid` | UINT32 | TEID | Định danh |
| `pfcp.f_teid.ipv4_addr` | IPv4 | IPv4 address | Định danh |
| `pfcp.ue_ip_addr_ipv4` | IPv4 | IPv4 address | Định danh |
| `pfcp.outer_hdr_creation.teid` | UINT32 | TEID | Định danh |
| `pfcp.outer_hdr_creation.ipv4` | IPv4 | IPv4 Address | Định danh |
| `pfcp.node_id_ipv4` | IPv4 | IPv4 | Topology |
| `pfcp.pdr_id` | UINT16 | Rule ID | Thuộc tính |
| `pfcp.far_id` | UINT32 | FAR ID | Thuộc tính |
| `pfcp.qfi_value` | UINT8 | QFI | Thuộc tính |
| `pfcp.network_instance` | STRING | Network Instance | Thuộc tính |
| `pfcp.apn_dnn` | STRING | APN/DNN | Thuộc tính |
| `pfcp.source_interface` | UINT8 | Source Interface | Thuộc tính |
| `pfcp.dst_interface` | UINT8 | Interface | Thuộc tính |
| `pfcp.apply_action.buff` | BOOLEAN | BUFF (Buffer) | Thuộc tính: discriminator |
| `pfcp.apply_action.forw` | BOOLEAN | FORW (Forward) | Thuộc tính: discriminator |
| `pfcp.apply_action.nocp` | BOOLEAN | NOCP (Notify the CP function) | Thuộc tính: discriminator |
| `pfcp.apply_action.drop` | BOOLEAN | DROP (Drop) | Thuộc tính |
| `pfcp.smreq_flags.sndem` | BOOLEAN | SNDEM (Send End Marker Packets) | Thuộc tính: discriminator |
| `pfcp.report_type.dldr` | BOOLEAN | DLDR (Downlink Data Report) | Thuộc tính: discriminator |
| `pfcp.ie_not_decoded` | NONE | IE not decoded yet(WS:IE id too large) | Chất lượng: IE không đọc được |
| `pfcp.ie_not_decoded_null` | NONE | IE not decoded yet | Chất lượng: IE không đọc được |
| `pfcp.user_id.imei` | STRING | IMEI | Riêng tư |

Theo Bảng Z1-12, các cờ của Apply Action là discriminator chính cho các bước chuyển giữa trạng thái idle và connected: bật buffer khi giải phóng kết nối, bật forward khi khôi phục.

Bảng Z1-13 liệt kê field của XnAP.

**Bảng Z1-13 – Field của XnAP**

| Field | Kiểu | Tên trong Wireshark | Dùng cho |
|---|---|---|---|
| `xnap.procedureCode` | UINT32 | procedureCode | Khoá loại message |
| `xnap.XnAP_PDU` | UINT32 | XnAP-PDU | Khoá loại message |
| `xnap.NG_RANnodeUEXnAPID` | UINT32 | NG-RANnodeUEXnAPID | Định danh |
| `xnap.i_RNTI_full` | BYTES | i-RNTI-full | Định danh: RRC_INACTIVE |
| `xnap.i_RNTI_short` | BYTES | i-RNTI-short | Định danh: RRC_INACTIVE |
| `xnap.pduSession_ID` | UINT32 | pduSession-ID | Định danh |
| `xnap.gtp_teid` | BYTES | gtp-teid | Định danh |
| `xnap.RRCResumeCause` | UINT32 | RRCResumeCause | Thuộc tính: RRC_INACTIVE |
| `xnap.radioNetwork` | UINT32 | radioNetwork | Cause |
| `xnap.transport` | UINT32 | transport | Cause |
| `xnap.protocol` | UINT32 | protocol | Cause |
| `xnap.misc` | UINT32 | misc | Cause |

Theo Bảng Z1-13, XnAP cũng dùng một field cho ID của cả hai node, giống X2AP.

Bảng Z1-14 liệt kê mã của các loại message mà 29 biến thể của 5GS cần.

**Bảng Z1-14 – Mã message của 5GS dùng trong 29 biến thể**

| Giao thức | Mã | Tên trong Wireshark |
|---|---|---|
| NGAP | 4 | id-DownlinkNASTransport |
| NGAP | 7 | id-DownlinkRANStatusTransfer |
| NGAP | 10 | id-HandoverCancel |
| NGAP | 11 | id-HandoverNotification |
| NGAP | 12 | id-HandoverPreparation |
| NGAP | 13 | id-HandoverResourceAllocation |
| NGAP | 14 | id-InitialContextSetup |
| NGAP | 15 | id-InitialUEMessage |
| NGAP | 24 | id-Paging |
| NGAP | 25 | id-PathSwitchRequest |
| NGAP | 26 | id-PDUSessionResourceModify |
| NGAP | 28 | id-PDUSessionResourceRelease |
| NGAP | 29 | id-PDUSessionResourceSetup |
| NGAP | 37 | id-RRCInactiveTransitionReport |
| NGAP | 40 | id-UEContextModification |
| NGAP | 41 | id-UEContextRelease |
| NGAP | 42 | id-UEContextReleaseRequest |
| NGAP | 44 | id-UERadioCapabilityInfoIndication |
| NGAP | 46 | id-UplinkNASTransport |
| NGAP | 49 | id-UplinkRANStatusTransfer |
| NGAP | 58 | id-UEContextResume |
| NGAP | 59 | id-UEContextSuspend |
| XnAP | 0 | id-handoverPreparation |
| XnAP | 1 | id-sNStatusTransfer |
| XnAP | 2 | id-handoverCancel |
| XnAP | 3 | id-retrieveUEContext |
| XnAP | 4 | id-rANPaging |
| XnAP | 6 | id-uEContextRelease |
| PFCP | 50 | PFCP Session Establishment Request |
| PFCP | 51 | PFCP Session Establishment Response |
| PFCP | 52 | PFCP Session Modification Request |
| PFCP | 53 | PFCP Session Modification Response |
| PFCP | 54 | PFCP Session Deletion Request |
| PFCP | 55 | PFCP Session Deletion Response |
| PFCP | 56 | PFCP Session Report Request |
| PFCP | 57 | PFCP Session Report Response |
| NAS-5GS, 5GMM | 65 | Registration request |
| NAS-5GS, 5GMM | 66 | Registration accept |
| NAS-5GS, 5GMM | 67 | Registration complete |
| NAS-5GS, 5GMM | 68 | Registration reject |
| NAS-5GS, 5GMM | 69 | Deregistration request (UE originating) |
| NAS-5GS, 5GMM | 70 | Deregistration accept (UE originating) |
| NAS-5GS, 5GMM | 71 | Deregistration request (UE terminated) |
| NAS-5GS, 5GMM | 72 | Deregistration accept (UE terminated) |
| NAS-5GS, 5GMM | 76 | Service request |
| NAS-5GS, 5GMM | 77 | Service reject |
| NAS-5GS, 5GMM | 78 | Service accept |
| NAS-5GS, 5GMM | 84 | Configuration update command |
| NAS-5GS, 5GMM | 85 | Configuration update complete |
| NAS-5GS, 5GMM | 86 | Authentication request |
| NAS-5GS, 5GMM | 87 | Authentication response |
| NAS-5GS, 5GMM | 91 | Identity request |
| NAS-5GS, 5GMM | 92 | Identity response |
| NAS-5GS, 5GMM | 93 | Security mode command |
| NAS-5GS, 5GMM | 94 | Security mode complete |
| NAS-5GS, 5GMM | 103 | UL NAS transport |
| NAS-5GS, 5GMM | 104 | DL NAS transport |
| NAS-5GS, 5GSM | 193 | PDU session establishment request |
| NAS-5GS, 5GSM | 194 | PDU session establishment accept |
| NAS-5GS, 5GSM | 195 | PDU session establishment reject |
| NAS-5GS, 5GSM | 201 | PDU session modification request |
| NAS-5GS, 5GSM | 203 | PDU session modification command |
| NAS-5GS, 5GSM | 204 | PDU session modification complete |
| NAS-5GS, 5GSM | 209 | PDU session release request |
| NAS-5GS, 5GSM | 211 | PDU session release command |
| NAS-5GS, 5GSM | 212 | PDU session release complete |

Theo Bảng Z1-14, message của SBI không có mã; chúng được nhận ra theo method và path, ở mục C.5.4. Danh sách mã trong bảng là danh sách khởi đầu; Phụ lục Z.3 xác định danh sách cuối khi viết signature cho từng biến thể.

### Z.1.4 Field của các miền mở rộng

Anh đã đưa bảy miền vào phạm vi ở Q10. Các miền này được làm ở R3 đến R5, dưới dạng Extension Pack. Mục này nêu danh sách field khởi đầu, để xác nhận sớm rằng bản Wireshark có dissector cho chúng. Adapter của các miền này chưa được thiết kế chi tiết; band F làm việc đó.

Bảng Z1-15 liệt kê field cho IMS: SIP, SDP và RTP.

**Bảng Z1-15 – Field của SIP, SDP và RTP**

| Field | Kiểu | Tên trong Wireshark | Dùng cho |
|---|---|---|---|
| `sip.Method` | STRING | Method | Khoá loại message |
| `sip.Status-Code` | UINT32 | Status-Code | Khoá; cause |
| `sip.Call-ID` | STRING | Call-ID | Định danh |
| `sip.CSeq.method` | STRING | Method | Giao dịch |
| `sip.CSeq.seq` | UINT32 | Sequence Number | Giao dịch |
| `sip.Via.branch` | STRING | Branch | Giao dịch |
| `sip.from.user` | STRING | SIP from address User Part | Định danh |
| `sip.to.user` | STRING | SIP to address User Part | Định danh |
| `sip.r-uri.user` | STRING | Request-URI User Part | Định danh |
| `sip.P-Asserted-Identity` | STRING | P-Asserted-Identity | Định danh |
| `sip.contact.uri` | STRING | Contact URI | Định danh |
| `sip.P-Access-Network-Info` | STRING | P-Access-Network-Info | Thuộc tính |
| `sip.Reason` | STRING | Reason | Cause |
| `sip.Expires` | UINT32 | Expires | Thuộc tính: discriminator |
| `sip.Event` | STRING | Event | Thuộc tính |
| `sip.Security-Client` | STRING | Security-Client | Thuộc tính |
| `sip.Security-Server` | STRING | Security-Server | Thuộc tính |
| `sip.sec_mechanism.spi_c` | UINT32 | spi-c | Định danh của IPsec |
| `sip.sec_mechanism.spi_s` | UINT32 | spi-s | Định danh của IPsec |
| `sdp.media` | STRING | Media Description, name and address (m) | Thuộc tính |
| `sdp.media.port` | UINT16 | Media Port | Định danh của luồng media |
| `sdp.connection_info.address` | STRING | Connection Address | Định danh của luồng media |
| `rtp.ssrc` | UINT32 | Synchronization Source identifier | Định danh |
| `rtp.p_type` | UINT8 | Payload type | Thuộc tính |

Theo Bảng Z1-15, SIP có đủ field cho ba việc: nhận ra message, ghép giao dịch, và tìm thuê bao. Hai field SPI nối SIP với tunnel IPsec trên Gm, ở mục F.5.3.

Bảng Z1-16 liệt kê field cho non-3GPP access: IKEv2, ESP và EAP.

**Bảng Z1-16 – Field của IKEv2, ESP và EAP**

| Field | Kiểu | Tên trong Wireshark | Dùng cho |
|---|---|---|---|
| `isakmp.ispi` | BYTES | Initiator SPI | Định danh |
| `isakmp.rspi` | BYTES | Responder SPI | Định danh |
| `isakmp.exchangetype` | UINT8 | Exchange type | Khoá loại message |
| `isakmp.messageid` | UINT32 | Message ID | Giao dịch |
| `isakmp.flags` | UINT8 | Flags | Chiều |
| `isakmp.notify.msgtype` | UINT16 | Notify Message Type | Cause |
| `esp.spi` | UINT32 | ESP SPI | Định danh |
| `esp.sequence` | UINT32 | ESP Sequence | Thứ tự |
| `eap.code` | UINT8 | Code | Khoá loại message |
| `eap.type` | UINT8 | Type | Khoá loại message |
| `eap.identity` | STRING | Identity | Định danh |

Theo Bảng Z1-16, tiền tố của IKEv2 trong Wireshark là `isakmp`, vì cùng một dissector xử lý cả hai phiên bản. Điều này đúng trên bản pin 4.6.11. **Đã kiểm** trên 5.0.1: tiền tố đổi thành `ike`. Ở cổng G0, Anh chọn giữ 4.6.11, nên bảng này còn đúng cho R1. Nếu sau này đổi sang dòng 5.0, bảng này và chương F.4 phải được sửa.

Bảng Z1-17 liệt kê field cho Diameter của Rx và charging, và một field của EN-DC.

**Bảng Z1-17 – Field của Diameter Rx, charging và EN-DC**

| Field | Kiểu | Tên trong Wireshark | Dùng cho |
|---|---|---|---|
| `diameter.Rx-Request-Type` | INT32 | Rx-Request-Type | Thuộc tính |
| `diameter.Media-Type` | INT32 | Media-Type | Thuộc tính |
| `diameter.Specific-Action` | INT32 | Specific-Action | Thuộc tính |
| `diameter.Abort-Cause` | INT32 | Abort-Cause | Cause |
| `diameter.Accounting-Record-Type` | INT32 | Accounting-Record-Type | Thuộc tính: discriminator |
| `diameter.Accounting-Record-Number` | UINT32 | Accounting-Record-Number | Thuộc tính |
| `diameter.Service-Context-Id` | STRING | Service-Context-Id | Thuộc tính |
| `diameter.Rating-Group` | UINT32 | Rating-Group | Thuộc tính |
| `diameter.Service-Identifier` | UINT32 | Service-Identifier | Thuộc tính |
| `diameter.Requested-Service-Unit` | BYTES | Requested-Service-Unit | Thuộc tính |
| `diameter.Granted-Service-Unit` | BYTES | Granted-Service-Unit | Thuộc tính |
| `diameter.Used-Service-Unit` | BYTES | Used-Service-Unit | Thuộc tính |
| `diameter.CC-Total-Octets` | UINT64 | CC-Total-Octets | Thuộc tính |
| `diameter.Final-Unit-Indication` | BYTES | Final-Unit-Indication | Thuộc tính |
| `diameter.Validity-Time` | UINT32 | Validity-Time | Thuộc tính |
| `diameter.Termination-Cause` | INT32 | Termination-Cause | Cause |
| `x2ap.SgNB_UE_X2AP_ID` | UINT32 | SgNB-UE-X2AP-ID | Định danh: EN-DC |

Theo Bảng Z1-17, charging của 4G dùng lại adapter Diameter ở Bảng Z1-6 với thêm các AVP này. Charging của 5GS đi trên SBI và dùng adapter của SBI.

Bảng Z1-18 liệt kê mã message cho N26, NSA và các application Diameter của miền mở rộng.

**Bảng Z1-18 – Mã message của các miền mở rộng**

| Giao thức | Mã | Tên trong Wireshark |
|---|---|---|
| S1AP | 50 | id-E-RABModificationIndication |
| X2AP | 27 | id-sgNBAdditionPreparation |
| X2AP | 28 | id-sgNBReconfigurationCompletion |
| X2AP | 31 | id-meNBinitiatedSgNBRelease |
| X2AP | 32 | id-sgNBinitiatedSgNBRelease |
| GTPv2-C, N26 và S10 | 128 | Identification Request |
| GTPv2-C, N26 và S10 | 129 | Identification Response |
| GTPv2-C, N26 và S10 | 133 | Forward Relocation Request |
| GTPv2-C, N26 và S10 | 134 | Forward Relocation Response |
| GTPv2-C, N26 và S10 | 135 | Forward Relocation Complete Notification |
| GTPv2-C, N26 và S10 | 136 | Forward Relocation Complete Acknowledge |
| GTPv2-C, N26 và S10 | 137 | Forward Access Context Notification |
| GTPv2-C, N26 và S10 | 139 | Relocation Cancel Request |
| Diameter, application | 16777236 | 3GPP Rx |
| Diameter, application | 4 | Diameter Credit Control Application |
| Diameter, application | 3 | Diameter Base Accounting |
| Diameter, command | 265 | AA |
| Diameter, command | 274 | Abort-Session |
| Diameter, command | 275 | Session-Termination |
| Diameter, command | 271 | Accounting |

Theo Bảng Z1-18, phần lớn message của các miền mở rộng dùng lại giao thức đã có adapter. Ba giao thức cần adapter mới là SIP, IKEv2 và EAP.

Tóm lại, phụ lục này xác nhận một điều: mọi field mà chương C.5 dựa vào đều tồn tại trong tshark 4.2.2 và trong bản pin 4.6.11. Hai mươi field thêm ở bản 1.21 chỉ được kiểm trên bản pin 4.6.11. Lệnh `make field-check` chạy lại phép so này trong CI. Chương C.6 tiếp theo dùng các field có ghi "Định danh" để tương quan UE.
