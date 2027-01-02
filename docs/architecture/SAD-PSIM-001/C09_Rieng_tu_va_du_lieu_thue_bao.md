# Giải pháp kiến trúc chi tiết — Riêng tư và dữ liệu thuê bao

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Riêng tư và dữ liệu thuê bao |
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
| Part | 19 of 50 |
| Sections In This Part | §C.9.1 đến §C.9.5 |
| Depends On | C05, C08 |
| Creation Order | 35 of 50 |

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
| 1.15 | 2026-12-28 | Author Agent (Claude) | Mục C.9.3: ngoại lệ có hạn cho pack `raw` của trace lab | ADR-PSIM-014 | Platform Architect (Hoan) |
| 1.16 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-015 | Platform Architect (Hoan) |
| 1.17 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.18 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Cổng G0 | Platform Architect (Hoan) |
| 1.19 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | K-07, K-09, K-10 | Platform Architect (Hoan) |
| 1.20 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-016, 017, 019, 020, 024, 025 | Platform Architect (Hoan) |
| 1.21 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | Bảng C9-7 mới; field, trạm và key trong Bảng C9-1 và C9-2; dải địa chỉ mặc định; nơi giữ bí mật của trace ở R1 | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | Bảng C9-8 mới; dòng loại D ở Bảng C9-2; quy tắc của hai lớp lọc và của việc dịch thời gian; hết ngoại lệ cho pack `raw`; ba cách giữ log | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Mục C.9.3: một bộ binding chỉ có một pack đang mở | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | Mục C.9.4: cách che khối `original` | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Mục C.9.2: tên server của kết nối TLS | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## C.9 Riêng tư và dữ liệu thuê bao

Chương này mô tả cách hệ thống xử lý dữ liệu của thuê bao. Anh đã chốt ở Q8 rằng trace đầu vào không được ẩn danh. Anh đã duyệt X-1: Evidence Pack mặc định ở chế độ `pseudonymized`, và chế độ `raw` chỉ dành cho vai được phép. Hai quyết định đó đặt ra bài toán của chương: trace thật đi vào, và thứ đi ra không được mang danh tính của người dùng mạng.

Chương thực thi quyết định AD-13, yêu cầu QR-05 và ràng buộc CR-03. Nó định nghĩa một thành phần, gọi là privacy filter, đứng ở mọi lối ra của evidence plane. Các chương khác đã nhắc tới nó: bước 3 của việc đóng pack ở mục C.8.6, privacy gate của MCP server ở mục E.7.4, và sự kiện của chế độ live ở mục B.7.7.

Chương có năm mục. Hai mục đầu phân loại dữ liệu và liệt kê định danh. Mục thứ ba định nghĩa hai chế độ. Mục thứ tư nêu cách thay định danh. Mục cuối nêu quy tắc cho từng lối ra, trong đó có AI.

Một lưu ý về phạm vi. Chương này là thiết kế kỹ thuật. Nó không phải là ý kiến pháp lý về bảo vệ dữ liệu cá nhân. Dữ liệu đã thay định danh vẫn có thể là dữ liệu cá nhân theo luật, khi người giữ nó còn cách nối lại với người thật. Việc đối chiếu với quy định áp dụng cho tổ chức của Anh là việc cần Anh hoặc bộ phận pháp lý làm; tôi ghi nó vào mục G.5.4.

### C.9.1 Phân loại dữ liệu trong trace

Một trace signalling chứa nhiều loại dữ liệu có mức nhạy cảm khác nhau. Mục này phân loại chúng, vì mỗi loại cần một cách xử lý.

Bảng C9-1 nêu bảy loại. Cách đọc: cột "Trong pack `pseudonymized`" là hành vi mặc định; cột "Trong pack `raw`" là hành vi khi Reviewer chọn chế độ đó.

**Bảng C9-1 – Bảy loại dữ liệu trong trace**

| Loại | Ví dụ | Trong pack `pseudonymized` | Trong pack `raw` |
|---|---|---|---|
| A. Định danh thuê bao | IMSI, SUPI, MSISDN, IMEI | Thay bằng giá trị giả | Giữ |
| B. Định danh tạm và địa chỉ của UE | GUTI, TMSI, địa chỉ IP của UE | Thay bằng giá trị giả | Giữ |
| C. Vị trí | Mã cell, với 5GS là NR cell identity; mã eNB và mã gNB | Thay mã cell và mã trạm; giữ mã vùng và PLMN | Giữ |
| D. Nội dung liên lạc | Payload user plane; SMS trong NAS; dữ liệu người dùng trong container | Xoá | Xoá |
| E. Dữ liệu của mạng | Địa chỉ IP và tên của node; cấu hình | Thay địa chỉ bằng tên node | Giữ |
| F. Key | KASME trong câu trả lời của HSS; key trong câu trả lời của AUSF; key của trạm trong Initial Context Setup; K và OPc trong câu trả lời của UDR | Xoá | Xoá |
| G. Thời gian tuyệt đối | Thời điểm của từng frame | Dịch đi một khoảng; giữ khoảng cách giữa các frame | Giữ |

Theo Bảng C9-1, hai loại bị xoá ở cả hai chế độ: nội dung liên lạc, và key. Chế độ `raw` không có nghĩa là mọi thứ. Nó có nghĩa là danh tính và vị trí được giữ, cho người có lý do chính đáng để thấy.

Loại F cần được nhấn mạnh, vì nó dễ bị bỏ sót. Mục C.3.9 đặt quy tắc rằng key không bao giờ nằm trong Evidence Pack. Nhưng một số message của chính procedure mang key ở dạng rõ: câu trả lời xác thực của HSS trên S6a mang KASME; câu trả lời của AUSF mang key cho AMF; message thiết lập context trên S1AP và NGAP mang key của trạm. Nếu các message đó được bind, cây IE của chúng sẽ đưa key vào pack. Privacy filter vì vậy xoá các trường này ở mọi chế độ. Đây là điểm mà chương này bổ sung cho mục C.3.9. RAND, AUTN, RES và XRES được giữ.

Loại D đã được xử lý phần lớn ở stage Ingest: gói G-PDU của user plane bị bỏ trước khi trace được lưu, theo mục C.2.2. Phần còn lại là nội dung đi trong signalling: tin nhắn SMS mang trong NAS, và dữ liệu người dùng đi trong container của control plane. Privacy filter thay phần giá trị của các IE đó bằng một dấu "đã xoá", và giữ độ dài.

### C.9.2 Danh mục định danh cần bảo vệ

Mục này liệt kê cụ thể các định danh thuộc loại A, B và C, nội dung thuộc loại D, các key thuộc loại F, nơi chúng xuất hiện, và giá trị giả trông ra sao.

Bảng C9-2 là danh mục. Cách đọc: cột "Xuất hiện ở" dùng các field của Phụ lục Z.1 làm ví dụ, không liệt kê hết; cột "Giá trị giả" nêu phần nào được giữ để giá trị vẫn có nghĩa với người đọc.

**Bảng C9-2 – Danh mục định danh và cách thay**

| Định danh | Xuất hiện ở | Giá trị giả |
|---|---|---|
| IMSI, SUPI | `e212.imsi`, gồm cả ở PFCP; `e212.assoc.imsi`; `diameter.User-Name`; path và body của SBI | Giữ MCC và MNC; thay phần còn lại bằng chữ số; cùng độ dài |
| MSISDN, GPSI | `e164.msisdn`; `diameter.Subscription-Id-Data` | Giữ mã quốc gia; thay phần còn lại; cùng độ dài |
| IMEI, IMEISV, PEI | `gtpv2.mei`; `gsm_a.imeisv`; `nas-5gs.mm.imeisv`; `pfcp.user_id.imei`; `diameter.IMEI`; `s1ap.Masked_IMEISV`; `ngap.MaskedIMEISV` | Thay toàn bộ bằng chữ số; cùng độ dài; IMEISV đã che một phần thì thay theo IMEISV giả, và giữ bốn số đã che |
| SUCI có che | `nas-5gs.mm.suci.scheme_output` | Thay phần đầu ra của scheme bằng byte giả; giữ scheme và PLMN |
| GUTI, 5G-GUTI, TMSI | `nas-eps.emm.m_tmsi`; `s1ap.m_TMSI`; `nas-5gs.5g_tmsi`; `ngap.fiveG_TMSI`; `3gpp.tmsi` | Thay phần TMSI; giữ định danh của MME hoặc AMF |
| Địa chỉ IP của UE | `gtpv2.pdn_addr_and_prefix.ipv4`; `diameter.Framed-IP-Address`; `pfcp.ue_ip_addr_ipv4`; `nas-5gs.sm.pdu_addr_inf_ipv4` | Thay bằng địa chỉ trong một dải dành riêng do Admin cấu hình; mặc định `248.0.0.0/5` và `2001:db8::/32` |
| Mã cell, mã eNB và mã gNB | `gtpv2.ecgi_eci`; `ngap.NRCellIdentity`; `s1ap.CellIdentity`; `lte-rrc.cellIdentity`; `nrCellId` trong JSON; `s1ap.macroENB_ID`; `ngap.gNB_ID` | Thay bằng mã giả; cùng độ dài; hai cell của một trạm giữ chung mã trạm giả |
| Địa chỉ IP của node | Header IP; F-TEID; địa chỉ lớp truyền tải trong S1AP và NGAP | Thay bằng địa chỉ giả, một địa chỉ cho mỗi node; mặc định trong dải `240.0.0.0/5` và `3fff::/20`; tóm tắt hiện tên node |
| Tên máy của node | `diameter.Origin-Host`; `http2.headers.authority`; SNI của TLS | Thay bằng tên giả cùng độ dài, giữ dấu chấm |
| URI có định danh | Path của SBI, ở `http2.headers.path` và `http2.headers.location`; địa chỉ callback, ở `callbackReference`, `deregCallbackUri`, `notificationUri` và `monitoredResourceUris` của JSON; URI của SIP ở Extension Pack | Thay phần định danh bên trong; giữ cấu trúc của URI |
| Số rút ra từ định danh, để tính lúc paging | `s1ap.UEIdentityIndexValue`; `ngap.uEIdentityIndexValue` | Ghi đè bằng một mẫu cố định |
| Nội dung liên lạc, loại D | `nas-eps.emm.nas_msg_cont`; `nas-eps.esm.user_data_cont`; `gsm_a.rp.tpdu`; `gsm_sms`; `gsm_sms_ud`; `gsm_sms.sms_text`; `gsm_sms.sms_body` | Xoá cùng các node con, ở mọi chế độ |
| K và OPc của SIM | `encPermanentKey` và `encOpcKey` trong câu trả lời của UDR | Xoá, ở mọi chế độ |
| Key của phiên | `diameter.KASME`; `kausf` và `kseaf` trong JSON; `s1ap.SecurityKey`; `ngap.SecurityKey` | Xoá, ở mọi chế độ |
| Key trong handover và khi đổi MME | `s1ap.nextHopParameter`; `ngap.nextHopNH`; `gtpv2.mm_context_kasme`; `gtpv2.mm_context_nh` | Xoá, ở mọi chế độ |

Theo Bảng C9-2, mỗi giá trị giả giữ lại phần không chỉ ra một người: PLMN của IMSI, định danh MME trong GUTI, cấu trúc của URI. Người xem vẫn đọc được message như một message thật: một IMSI vẫn có 15 chữ số và vẫn thuộc đúng mạng.

Tên server của một kết nối TLS được thay như tên của một node. Popup vì vậy hiện cùng một tên giả ở tóm tắt của kết nối và ở trong message.

Ba loại giá trị không có trong bảng, vì chúng không được thay:

- **TEID, SEID và các mã phiên.** Chúng do mạng cấp, đổi theo phiên, và không chỉ ra người nào khi đứng riêng. Chúng cũng là thứ người xem cần để theo một phiên qua các message. Chúng được giữ.
- **PLMN, mã vùng, APN, DNN và realm của Diameter.** Chúng mô tả mạng, không mô tả thuê bao. Chúng được giữ theo mặc định. Admin có thể khai một danh sách APN hoặc DNN cần thay, cho trường hợp tên của chúng chỉ ra một khách hàng doanh nghiệp.
- **Cause, timer, thuật toán, năng lực của UE.** Chúng là nội dung kỹ thuật của procedure.

Quyết định về mã vùng là một đánh đổi. Mã vùng cho biết UE ở khu vực nào, ở mức thô. Tôi đề xuất giữ nó, vì các case 8, 9 và 11 của story xoay quanh việc đổi vùng, và một mã vùng giả sẽ làm mất nghĩa của bằng chứng. Mã cell thì được thay, vì nó chỉ vị trí ở mức mịn hơn nhiều.

### C.9.3 Chế độ raw và chế độ pseudonymized

Mục này định nghĩa hai chế độ, và nơi privacy filter chạy.

Bảng C9-3 so sánh hai chế độ. Cách đọc: mỗi dòng là một khía cạnh.

**Bảng C9-3 – So sánh chế độ raw và chế độ pseudonymized**

| Khía cạnh | `pseudonymized` | `raw` |
|---|---|---|
| Là mặc định | Có, theo X-1 | Không |
| Ai chọn | Không ai phải chọn | Reviewer có vai được phép, kèm lý do ghi vào audit |
| Loại A, B, C, E, G | Thay, theo Bảng C9-1 | Giữ |
| Loại D và F | Xoá | Xoá. Pack `raw` cũng được quét để tìm key |
| Nằm ở đâu sau khi xuất bản | Static publish root | Chỉ trong Evidence Store; phục vụ qua API có kiểm vai |
| Ai xem được | Mọi Viewer | Vai được phép, đã đăng nhập |
| Vào gói mang đi | Có | Không |
| Bộ đệm của trình duyệt | Bình thường | Không lưu |
| Đi tới AI qua MCP | Theo quy tắc của trace, ở mục C.9.5 | Không bao giờ; MCP luôn áp privacy filter |

Theo Bảng C9-3, hai chế độ khác nhau cả ở nội dung lẫn ở đường đi. Một pack `raw` không bao giờ rời Evidence Store dưới dạng file tĩnh. Mục B.7.2 đã nêu đường phục vụ của nó.

**Hết ngoại lệ cho pack `raw`.** Ngoại lệ cho pack `raw` của trace lab đã hết từ R1-13d. `psim review approve` lọc mọi pack trước khi đóng, và `psim publish` quét nhãn của pack. Khi danh sách còn pack `raw` của bản cũ, `psim publish` từ chối cho tới khi pack đó được gỡ. Pack của trace `real` bị từ chối cho tới khi R1-24a xong.

Một bộ binding chỉ có một pack đang mở, và pack đó ở một chế độ, theo ADR-PSIM-065. Pack `pseudonymized` cho mọi người; pack `raw` cho nhóm điều tra sự cố cần đối chiếu với hệ thống khác bằng IMSI thật. Muốn đổi chế độ, Reviewer trả lại bộ binding, hoặc gỡ pack đã xuất bản; sau đó bộ này được gửi và duyệt lại. Một instance chỉ có hai pack đang mở khi nó có hai bộ binding, mỗi bộ theo một `content_rev`.

Privacy filter là một thành phần duy nhất, thuộc context Publication, dùng ở năm chỗ. Hình C9-1 vẽ các chỗ đó. Cách đọc: bên trái là dữ liệu thật; mọi mũi tên đi sang phải đều qua filter.

**Hình C9-1 – Privacy filter đứng ở mọi lối ra**

```mermaid
flowchart LR
  subgraph IN["Bên trong: dữ liệu thật"]
    TV["Trace Vault"]
    MI["Message Index và UE Context"]
    MD["Message Detail từ sharkd"]
    AN["Chú thích đang soạn"]
  end
  PF["Privacy filter<br/>luật theo field, quét giá trị, dừng khi nghi ngờ"]
  subgraph OUT["Lối ra"]
    P1["Evidence Pack pseudonymized"]
    P2["Evidence Pack raw<br/>chỉ xoá loại D và F"]
    P3["Kết quả tool của MCP"]
    P4["Sự kiện của Live"]
    P5["Log và thông báo lỗi"]
  end
  MD --> PF
  MI --> PF
  AN --> PF
  PF --> P1
  PF --> P2
  PF --> P3
  PF --> P4
  PF --> P5
  TV -.->|"không có lối ra, trừ khi Trace Custodian tải về"| OUT
```

Theo Hình C9-1, Studio là nơi duy nhất thấy dữ liệu trước filter, và chỉ Trace Custodian cùng Reviewer vào được Studio. Trace Vault không nối với lối ra nào; file trace chỉ rời hệ thống khi Trace Custodian tải về, qua một endpoint có ghi audit.

Privacy filter chạy trước khi dữ liệu rời Evidence Store, không chạy ở trình duyệt. Một pack `pseudonymized` không chứa giá trị thật ở bất kỳ đâu, kể cả ở dạng ẩn. Không có cách nào để giao diện "bật" lại giá trị thật từ một pack như vậy.

### C.9.4 Ánh xạ xác định và che byte trong tab Hex

Mục này nêu cách một giá trị thật thành một giá trị giả, và cách điều đó được áp lên cả nhãn của cây IE lẫn byte của tab Hex.

**Ánh xạ xác định.** Giá trị giả không được chọn ngẫu nhiên từng lần. Cùng một IMSI phải thành cùng một IMSI giả ở mọi message của pack, nếu không người xem không theo được một UE qua procedure. Hình C9-2 vẽ cách tính. Cách đọc: đi từ trái sang phải.

**Hình C9-2 – Tính giá trị giả của một định danh**

```mermaid
flowchart LR
  V["Giá trị thật<br/>ví dụ một IMSI"]
  T["Loại định danh"]
  S["Bí mật của trace<br/>không nằm trong pack"]
  H["Hàm băm có khoá"]
  F["Định dạng lại: giữ phần cố định,<br/>lấy chữ số từ kết quả băm, cùng độ dài"]
  P["Giá trị giả"]
  V --> H
  T --> H
  S --> H
  H --> F
  F --> P
```

Theo Hình C9-2, ánh xạ có ba tính chất. Nó xác định: cùng đầu vào cho cùng đầu ra, nên mọi pack của cùng một trace dùng cùng giá trị giả cho cùng một UE. Nó tách theo trace: mỗi trace có một bí mật riêng, nên cùng một thuê bao ở hai trace có hai giá trị giả khác nhau, và hai pack từ hai trace không nối được với nhau. Nó không cần bảng tra: pack không chứa ánh xạ, và không file nào ngoài bí mật của trace giữ được cách đảo ngược.

Bảng C9-7 nêu quy tắc cho từng loại định danh. Cách đọc: "Dạng chung" là đầu vào của hàm băm có khoá, HMAC-SHA256; hai field có cùng dạng chung sẽ có cùng giá trị giả.

**Bảng C9-7 – Quy tắc thay cho từng loại định danh**

| Loại | Dạng chung | Phần giữ | Phần thay |
|---|---|---|---|
| IMSI, SUPI, MSIN, SUCI không che | Toàn bộ chữ số của IMSI | MCC và MNC | Mọi chữ số của MSIN |
| SUCI có che | Byte đầu ra của scheme | Scheme, PLMN, routing indicator | Đầu ra của scheme |
| MSISDN, GPSI | Số E.164 đầy đủ | Mã quốc gia | Phần còn lại |
| IMEI, IMEISV, PEI | 14 chữ số đầu | Không giữ gì | Mọi chữ số; số kiểm tra của IMEI được tính lại |
| M-TMSI, 5G-TMSI | Số 32 bit | MME hoặc AMF trong GUTI | 32 bit |
| Mã cell, mã trạm | Dãy bit của mã | Độ dài | Mọi bit, theo cách giữ phần đầu chung |
| Địa chỉ IP của UE | Địa chỉ | Không giữ gì | Cả địa chỉ, trong dải ở Bảng C9-2 |
| Địa chỉ IP của node | Địa chỉ | Không giữ gì | Cả địa chỉ, trong dải ở Bảng C9-2 |

Theo Bảng C9-7, một IMEI 15 số và một IMEISV 16 số của cùng một máy cho cùng 14 số giả đầu. Người xem vẫn thấy đó là một thiết bị. Ba quy tắc cần giải thích thêm:

- **MNC dài hai hay ba chữ số.** PSIM lấy độ dài này từ PLMN mà tshark đọc được trong trace, và dùng một độ dài cho mỗi PLMN. Khi không biết, nó coi MNC có hai chữ số. Khi đó chữ số thứ ba bị thay, và không chữ số nào của thuê bao bị lộ.
- **Giữ phần đầu chung của mã cell.** Mỗi bit giả phụ thuộc vào các bit thật đứng trước nó. Vì vậy PSIM không cần biết mã gNB dài bao nhiêu bit.
- **Hai giá trị thật cho cùng một giá trị giả.** Trường hợp này rất hiếm trong một pack, vì một pack chỉ có vài định danh. Khi nó xảy ra trong một pack, S9 phải dừng.

Bí mật của trace được xoá cùng trace, ở trạng thái `purged` của Hình C1-2. Sau đó không ai, kể cả Admin, tính lại được giá trị giả từ giá trị thật. Các pack `pseudonymized` đã xuất bản còn lại, và từ đó chúng không còn nối được với trace. Ở R1, bí mật là một file quyền 0600 ở `/data/keys/pseudonyms/`, chưa mã hoá. Từ R2, nó nằm trong Key Store. Trace mất bí mật thì không có pack nào được đóng, cho tới khi lệnh `psim key renew-pseudonyms <trace_id> --reason=<lý do>` tạo một bí mật khác. Lệnh này từ chối khi trace còn bí mật.

**Áp lên Message Detail.** Một message detail có hai nơi chứa giá trị: nhãn của các node, và byte của các data source. Cả hai phải được xử lý, và phải khớp nhau. Bảng C9-4 nêu cách xử lý. Cách đọc: mỗi dòng là một nơi; cột cuối là dấu vết để lại cho giao diện.

**Bảng C9-4 – Xử lý giá trị trong Message Detail**

| Nơi | Cách xử lý | Dấu vết cho giao diện |
|---|---|---|
| Nhãn của node có field thuộc danh mục | Thay phần giá trị trong nhãn bằng giá trị giả | Node có `masked` là `true` |
| Byte của node đó, khi mã hoá của giá trị đã biết và độ dài giữ nguyên | Ghi đè bằng giá trị giả ở cùng cách mã hoá | Vùng byte có trong `privacy.masked` |
| Byte của node đó, trong các trường hợp khác | Ghi đè bằng một mẫu cố định | Như trên |
| Nhãn của node cha có chép giá trị của con | Thay cùng giá trị giả. Giá trị dài được thay ở mọi nhãn của message; số ngắn chỉ ở các node quanh nó | — |
| Tóm tắt của frame: địa chỉ hai đầu | Thay bằng tên node | — |
| Byte mà không node nào của message mô tả | Ghi đè bằng mẫu cố định | Vùng byte có trong `privacy.masked` |
| Mọi nơi khác | Không đổi; rồi được quét, theo Hình C9-3 | — |

Theo Bảng C9-4, khi có thể, byte được ghi đè bằng chính giá trị giả, không bằng số không. Một IMSI trong GTPv2-C được mã hoá theo kiểu mỗi chữ số một nửa byte; giá trị giả được mã hoá theo đúng kiểu đó và ghi vào đúng chỗ. Nhờ vậy tab Hex và tab Decoded vẫn khớp nhau: người xem chọn node IMSI và thấy đúng các byte của IMSI giả. Tab Hex vẽ hoa văn riêng trên vùng đã ghi đè, theo Bảng E4-3, để không ai nhầm đó là byte của trace.

Mẫu cố định là `*` ở byte và `[removed]` ở nhãn. Một giá trị có thể nằm ở nhiều khối byte. Bộ lọc sửa mọi bản chép; khi vùng gốc có dạng khác, như header đã nén, cả vùng bị che. Khối `original` không có node nào. Mỗi byte của nó theo byte cùng vị trí ở khối `deciphered`; byte mà S3 đã sửa bị che khi message che byte đó.

**Hai lớp bảo vệ.** Thay theo danh mục field là lớp thứ nhất. Nó có một điểm yếu: nó chỉ biết các field đã được liệt kê. Một bản Wireshark mới có thể thêm một field mới mang IMSI, và danh mục chưa kịp có nó. Vì vậy filter có lớp thứ hai, độc lập với danh mục. Hình C9-3 vẽ cả hai lớp. Cách đọc: đi từ trên xuống.

**Hình C9-3 – Hai lớp của privacy filter**

```mermaid
flowchart TD
  A["Message Detail thật, và UE Context của instance"]
  B["Lớp 1: thay theo danh mục field"]
  C["Lấy mọi định danh thật của UE Context từ identity graph"]
  D["Sinh các dạng của từng định danh, theo Bảng C9-8: văn bản và byte"]
  E["Lớp 2: quét mọi nhãn và mọi byte còn lại để tìm các dạng đó"]
  Q{"Tìm thấy?"}
  OK["Ghi vào pack"]
  STOP["Dừng: không đóng pack. Báo node và field chứa giá trị, để bổ sung danh mục"]
  A --> B
  A --> C
  C --> D
  B --> E
  D --> E
  E --> Q
  Q -->|"Không"| OK
  Q -->|"Có"| STOP
```

Theo Hình C9-3, lớp thứ hai dùng một lợi thế của kiến trúc: stage Correlate đã biết mọi định danh của UE, theo Bảng C6-6. Filter không phải đoán cái gì trông giống một IMSI; nó tìm đúng các giá trị thật của UE này, ở mọi cách mã hoá thường gặp. Khi tìm thấy một giá trị thật ở chỗ danh mục không phủ, filter không cố sửa. Nó dừng, và pack không được tạo. Một pack thiếu tốt hơn một pack rò. Thông báo nêu field, loại, message và vị trí, không nêu giá trị.

Filter cũng tìm các giá trị mà lớp một đã thay, địa chỉ hai đầu của message, và số dài của các UE khác trong trace.

Bảng C9-8 nêu các dạng mà lớp thứ hai tìm. Cách đọc: cột "Văn bản" áp dụng cho nhãn và chú thích; cột "Byte" áp dụng cho các data source.

**Bảng C9-8 – Các dạng mà lớp thứ hai tìm**

| Loại | Văn bản | Byte |
|---|---|---|
| IMSI, SUPI | Đủ chữ số; riêng phần MSIN | Nửa byte, đúng thứ tự và đảo; số nguyên nhị phân |
| MSISDN | Đủ chữ số; chín số cuối | Nửa byte, đúng thứ tự và đảo |
| IMEI, IMEISV | 14 số đầu; dạng đã che bốn số | Nửa byte, đúng thứ tự và đảo; dạng đã che |
| M-TMSI, 5G-TMSI | Thập phân, thập lục phân | Dãy 32 bit, ở mọi vị trí bit |
| Mã cell | Thập phân, thập lục phân, hình vẽ các bit | Dãy bit, ở mọi vị trí bit |
| Địa chỉ IP | Dạng thường; với IPv6 có cả dạng đủ và phần đầu 64 bit | 4 byte, 16 byte, hoặc 8 byte đầu |
| Tên máy của node | Không phân biệt chữ hoa | Dạng của DNS |
| Key, SUCI có che | Thập lục phân | Các byte |

Theo Bảng C9-8, mỗi giá trị có hai tới sáu dạng. Bộ quét cũng mở các đoạn Base64 và các đoạn thập lục phân trong văn bản, rồi tìm các dạng byte ở trong. Một giá trị có quá ít thông tin chỉ được tìm ở dạng rõ nghĩa trong văn bản.

Lớp thứ hai cũng chạy trên chú thích, vì chú thích là văn bản tự do. Đây là phép kiểm mà annotation editor dùng, ở mục E.5.5. Lớp hai cũng quét nhãn của pack, tên người soạn và người duyệt, tên node và lý do của binding. Lớp hai không tìm được một key mà danh mục không biết.

Danh mục field là dữ liệu, ở `content/adapters/`, cùng nơi với adapter. File là `content/adapters/privacy.yaml`. CI cũng kiểm rằng mọi định danh của adapter có trong danh mục. CI kiểm rằng mọi field của danh mục tồn tại trong bản Wireshark được pin, như với adapter ở Hình Z1-1. Mỗi lần lớp thứ hai dừng một pack là một mục việc: bổ sung danh mục.

**Thời gian.** Ở chế độ `pseudonymized`, mọi thời điểm tuyệt đối của một pack được dịch đi cùng một khoảng, tính từ bí mật của trace. Khoảng cách giữa các message được giữ nguyên tới nano giây, nên độ trễ và thứ tự không đổi. Thời điểm gốc không suy lại được từ pack. Khoảng dịch tròn giây, từ một tới mười năm về quá khứ. Giờ trong field, header, Session-Id và UUID được dịch cùng khoảng đó.

### C.9.5 Quy tắc xuất dữ liệu và quy tắc về AI

Mục này gom mọi lối mà dữ liệu dẫn xuất từ trace có thể rời hệ thống, và nêu quy tắc cho từng lối. Phần cuối nêu quy tắc về AI, theo X-8.

Bảng C9-5 liệt kê các lối ra. Cách đọc: cột "Quy tắc" là điều thiết kế bảo đảm; cột "Nơi định nghĩa" trỏ tới mục mô tả chi tiết.

**Bảng C9-5 – Lối ra của dữ liệu và quy tắc**

| Lối ra | Quy tắc | Nơi định nghĩa |
|---|---|---|
| Static publish | Chỉ pack `pseudonymized` | B.7.2 |
| API cho pack `raw` | Kiểm vai ở mọi lời gọi; không cho trình duyệt lưu; ghi audit khi mở | B.7.2, E.1.3 |
| Gói mang đi | Chỉ pack `pseudonymized`; lệnh từ chối khi có pack `raw` được chọn. Tên người chuẩn bị và người duyệt đi theo pack | B.7.4 |
| Hình xuất từ diagram | Không có giá trị nào từ trace; tên node thật bị bỏ khi nguồn là pack `raw` | E.3.8 |
| Sao chép từ popup | Pack `pseudonymized`: tự do. Pack `raw`: được, có nhắc | E.4.8 |
| Deep link | Chỉ chứa mã của hệ thống | B.7.5 |
| Sự kiện của Live | Dùng mã UE Context; không mang định danh | B.7.7 |
| Log của ứng dụng | Dùng `trace_id`, mã UE Context và message key; không ghi giá trị của field. Proxy thay giá trị của tham số `identifier` | B.4.5 |
| Thông báo lỗi | Không chứa định danh, key hay đường dẫn đầy đủ | B.7.6 |
| Audit log | Ghi ai làm gì với đối tượng nào, bằng mã | E.5.6 |
| Kết quả tool của MCP | Luôn qua privacy filter; không trả hex theo mặc định; không bao giờ trả key | E.7.4 |
| Tải trace về | Chỉ Trace Custodian của trace đó; ghi audit | E.5.6 |

Theo Bảng C9-5, có đúng hai lối mà dữ liệu thật rời hệ thống: API của pack `raw`, và việc tải trace về. Cả hai đòi vai cụ thể, và cả hai để lại dấu vết. Mọi lối khác chỉ mang dữ liệu đã qua filter, hoặc không mang dữ liệu của trace.

Log đáng được nói thêm, vì đây là nơi rò thường gặp nhất trong thực tế. Lập trình viên hay ghi "đang xử lý IMSI nào đó" khi gỡ lỗi. Quy tắc ở mục B.4.5 cấm điều đó, và được giữ bằng ba cách: một kiểm tra tĩnh tìm các lời gọi log có tham số là giá trị của field; một kiểm thử chạy pipeline trên golden trace rồi quét log bằng lớp thứ hai của Hình C9-3; và cách thứ ba là lúc ghi log: một số đứng riêng có từ 11 chữ số bị thay bằng `<number>`.

**Quy tắc về AI.** Anh đã duyệt X-8: model được chọn theo loại trace. MCP server là đường duy nhất đưa dữ liệu dẫn xuất từ trace tới một model, và model nằm ngoài ứng dụng, theo AD-17. Privacy filter bảo đảm định danh không đi qua. Nhưng phần còn lại vẫn đi: loại message, cause, thời gian tương đối, PLMN, mã vùng, DNN. Với một trace mạng thật, phần còn lại đó vẫn là thông tin về mạng của Anh.

Bảng C9-6 nêu quy tắc. Cách đọc: `trace_class` được đặt khi tải trace, theo mục E.5.1, và không đổi được.

**Bảng C9-6 – Quy tắc chọn model theo loại trace**

| `trace_class` | Model cục bộ | Model cloud |
|---|---|---|
| `lab` | Được | Được |
| `real` | Được | Không, trừ khi Trace Custodian của trace đó cho phép riêng; việc cho phép được ghi audit, kèm lý do |

Theo Bảng C9-6, mặc định an toàn là: trace thật không đi tới model bên ngoài.

Có một giới hạn kỹ thuật mà tôi cần nói thẳng. Ứng dụng không gọi model, nên nó không tự biết AI client đang dùng model nào. Nó không kiểm được bằng kỹ thuật rằng một phiên MCP đang nối với model cục bộ. Quy tắc ở Bảng C9-6 vì vậy được thực thi bằng ba biện pháp không hoàn toàn kỹ thuật:

- **Khai khi khởi chạy.** `psim mcp` nhận một tham số nói model của phiên là cục bộ hay cloud. Tham số nằm trong cấu hình mà Admin cấp cho từng AI client. Một phiên khai là cloud không mở được trace `real` chưa được cho phép.
- **Audit.** Mỗi phiên và mỗi lời gọi tool được ghi, với người dùng, trace và giá trị đã khai.
- **Quy định nội bộ.** Việc khai đúng là trách nhiệm của người dùng và của Admin, như với mọi công cụ khác chạm vào trace.

Mục E.7.6 mô tả cấu hình. Điểm cần nhớ ở đây là mức bảo đảm: privacy filter là bảo đảm kỹ thuật; quy tắc chọn model là bảo đảm về quy trình.

Ba điều MCP server không làm, ở mọi cấu hình: không trả key; không trả nội dung thuộc loại D; và không đọc Trace Vault. Chúng là hệ quả của Hình C9-1: MCP server đứng sau privacy filter, và không có đường nào vòng qua.

Tóm lại, hệ thống nhận trace thật và chỉ cho ra dữ liệu đã thay định danh, trừ hai lối có kiểm soát. Privacy filter thay theo danh mục, quét lại bằng chính các định danh của UE, và dừng khi nghi ngờ. Giá trị giả là xác định trong một trace và không nối được giữa các trace. Với AI, định danh được chặn bằng kỹ thuật, còn việc chọn model được giữ bằng quy trình. Chương C.11 tiếp theo, theo thứ tự tạo, mô tả deviation engine: phần tính sai lệch mà AI và popup cùng dùng.
