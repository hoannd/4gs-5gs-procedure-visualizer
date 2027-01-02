# Giải pháp kiến trúc chi tiết — Dissection engine

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Dissection engine |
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
| Part | 14 of 50 |
| Sections In This Part | §C.4.1 đến §C.4.7 |
| Depends On | C01 |
| Creation Order | 10 of 50 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của part | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Bản pin 4.6.11; mã manifest theo định dạng mới | D-4; D-2: K-03 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản khi phê duyệt; nội dung part này không đổi | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-25 | Author Agent (Claude) | Tên hai port decode | QD-9 | Platform Architect (Hoan) |
| 1.2 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.3 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-005 | Platform Architect (Hoan) |
| 1.4 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-004 | Platform Architect (Hoan) |
| 1.5 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-007 | Platform Architect (Hoan) |
| 1.6 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-006 | Platform Architect (Hoan) |
| 1.7 | 2026-12-28 | Author Agent (Claude) | Bảng C4-2: `nas-5gs.null_decipher` là TRUE, `gtp.dissect_tpdu_as` là `None`; mục C.4.3: số đo mới của `-2` | ADR-PSIM-002 | Platform Architect (Hoan) |
| 1.8 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-009 | Platform Architect (Hoan) |
| 1.9 | 2026-12-28 | Author Agent (Claude) | Mục C.4.1 và C.4.2: thư mục profile tạm cho tshark và sharkd; mục C.4.3 và C.4.5: đếm PDU bằng field loại message, `dissection.yaml`; Bảng C4-4: HTTP/2 và NGAP trong SBI | ADR-PSIM-010 | Platform Architect (Hoan) |
| 1.10 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-003 | Platform Architect (Hoan) |
| 1.11 | 2026-12-28 | Author Agent (Claude) | Hình C4-1: worker dừng khi thiếu một field hoặc không nhận một preference; mục C.4.1: S4 và S8 từ chối manifest của bản khác; mục C.4.5: `parent_frame`; Bảng C4-7: expert info mức Error đặt cờ `malformed` | ADR-PSIM-012 | Platform Architect (Hoan) |
| 1.12 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-008 | Platform Architect (Hoan) |
| 1.13 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013, T-1 | Platform Architect (Hoan) |
| 1.14 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013 | Platform Architect (Hoan) |
| 1.15 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-014 | Platform Architect (Hoan) |
| 1.16 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-015 | Platform Architect (Hoan) |
| 1.17 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.18 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Cổng G0 | Platform Architect (Hoan) |
| 1.19 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | K-07, K-09, K-10 | Platform Architect (Hoan) |
| 1.20 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-016, 017, 019, 020, 024, 025 | Platform Architect (Hoan) |
| 1.21 | 2026-12-30 | Author Agent (Claude) | Ba mức tách PDU, lượt cấu trúc, cách chia trace thành nhiều phần, file cắt cho Detail pass | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | Khi nào S2 đọc nguyên trace; hai dòng của Bảng C4-5 | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | Mục C.4.4: ba trường `note`, `fragments`, `bodies`, và hai khoá mới của `dissection.yaml` | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Mục C.4.5: khoá `content_field` của `dissection.yaml` | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## C.4 Dissection engine: tshark và sharkd

Chương này mô tả phần lõi của evidence plane: cách hệ thống gọi Wireshark để giải mã. Nó thực thi hai quyết định AD-02 và AD-04. AD-02 đặt việc giải mã ở server, trên một bản Wireshark được pin. AD-04 chia việc giải mã thành hai lượt: Index pass cho cả trace và Detail pass cho các frame được dùng.

Chương có bảy mục. Hai mục đầu nói về cấu hình. Ba mục giữa nói về hai lượt giải mã và về frame chứa nhiều PDU. Hai mục cuối nói về hiệu năng và về giới hạn của dissector.

Về phương pháp: các câu có nhãn **Đã kiểm** trong chương này được kiểm bằng tshark và sharkd 4.2.2 trong môi trường soạn thảo, với một trace tổng hợp. Bản pin của dự án ở R0 là 4.6.11, theo quyết định D-4. Vì vậy mọi kết quả phải được chạy lại trên bản pin ở R0; Bảng C4-6 liệt kê các số đo cần lấy.

### C.4.1 Image Wireshark được pin và profile

Kết quả giải mã phụ thuộc vào ba thứ: bản Wireshark, cấu hình của nó, và file đầu vào. Mục này cố định hai thứ đầu.

**Image.** Wireshark chỉ có trong image `psim-worker`. Image chứa các công cụ dòng lệnh: tshark, sharkd, editcap, mergecap và capinfos. Nó không chứa giao diện đồ hoạ. Bản Wireshark được ghi trong Decode Manifest bằng số phiên bản đầy đủ và SHA-256 của gói mã nguồn, như Bảng C1-3. Digest của image đi vào `run.json`: nó cần cho việc chạy lại, nhưng nó đổi ở mỗi lần build nên không được là một phần của `manifest_id`.

**Profile.** Wireshark đọc cấu hình từ một thư mục profile. Hệ thống dùng một profile tên `psim`. Nguồn của profile nằm trong Git, tại `content/adapters/wireshark-profile/`, và được chép vào image khi build. Profile gồm ba file:

- `preferences`: các preference khác mặc định, theo Bảng C4-2.
- `decode_as_entries`: các luật Decode As chung, ví dụ cổng SBI thường dùng trong lab.
- `disabled_protos`: các dissector bị tắt vì không cần và dễ nhận nhầm payload.

**Đã kiểm** trên 4.2.2: tshark và sharkd đều nhận tham số `-C <config profile>`; thư viện của Wireshark đọc biến môi trường `WIRESHARK_CONFIG_DIR`. Ở mỗi lần chạy, adapter tạo một thư mục cấu hình tạm và đặt biến này trỏ tới đó, để không phụ thuộc thư mục home của người chạy.

Cấu hình có hai lớp. Lớp nền là profile `psim`, giống nhau cho mọi trace. Lớp theo trace lấy từ Decode Manifest: đường dẫn key log, các cổng không chuẩn.

**Đã kiểm** trên bản pin 4.6.11: sharkd không có tham số `-o` và `-d`, chỉ có `-C`. Vì vậy hệ thống không truyền lớp theo trace qua dòng lệnh. Adapter chép ba file của profile vào thư mục tạm, rồi thêm lớp theo trace vào bản chép đó. File gốc của profile không bị sửa. tshark và sharkd đọc cùng một nội dung, nên hai lượt giải mã nhìn mỗi frame theo cùng một cách.

File `decode_as_entries` cần tên ngắn của giao thức, ví dụ `HTTP2`. Wireshark bỏ qua một tên sai mà không báo lỗi, nên adapter tra tên ngắn bằng `tshark -G protocols` và từ chối một giao thức không có thật.

Bảng C4-1 nêu cách từng công cụ được gọi. Cách đọc: cột "Tham số cố định" là các tham số mà adapter luôn truyền.

**Bảng C4-1 – Cách gọi các công cụ của Wireshark**

| Công cụ | Dùng ở stage | Tham số cố định | Ghi chú |
|---|---|---|---|
| capinfos | S1 | `-T -M`, `-H` | Chỉ đọc header và đếm gói |
| editcap | S1, S4 | `-t` để chỉnh thời gian; `-r` để lấy dải frame | Không dùng `-d` |
| mergecap | S1 | `-w`, ghi PCAPNG | Gộp theo thời gian |
| tshark | S2, S4 | `-r`, `-n`, `-2`, `-C psim`, `-T fields` | Không phân giải tên; hai lượt đọc |
| sharkd | S8 | `-C psim`, giao tiếp qua stdio | Một tiến trình cho một trace và một manifest |

Theo Bảng C4-1, tshark luôn chạy với `-n` và `-2`. Tham số `-n` tắt phân giải tên, để kết quả không phụ thuộc DNS hay file hosts. Tham số `-2` cho tshark đọc trace hai lượt; mục C.4.3 giải thích lý do.

Ba điều kiện môi trường nữa được cố định: múi giờ là UTC, locale là `C`, và tiến trình chạy bằng một user không có quyền root. Hệ thống chỉ dùng `frame.time_epoch` làm thời gian, nên múi giờ không ảnh hưởng dữ liệu; việc cố định chỉ để nhãn trong cây IE giống nhau giữa các máy.

Khi khởi động, worker tự kiểm hai điều. Hình C4-1 vẽ phép kiểm đó. Cách đọc: một nhánh "Không" bất kỳ làm worker dừng.

**Hình C4-1 – Tự kiểm của worker khi khởi động**

```mermaid
flowchart TD
  A["Worker khởi động"]
  B{"Mọi field trong adapter có trong tshark -G fields?"}
  C{"Mọi preference của profile có đúng giá trị trong tshark -G currentprefs?"}
  OK["Nhận job"]
  NO["Dừng và ghi lỗi cấu hình"]
  A --> B
  B -->|"Có"| C
  B -->|"Không"| NO
  C -->|"Có"| OK
  C -->|"Không"| NO
```

Theo Hình C4-1, phép kiểm thứ nhất bắt một loại lỗi khó thấy: tên field bị đổi giữa hai bản Wireshark. Khi đó tshark vẫn chạy và chỉ trả cột rỗng. Phép kiểm này cũng chạy trong CI, mỗi khi adapter hoặc bản pin thay đổi.

Phiên bản được kiểm ở từng lần chạy, không ở lúc khởi động. S4 và S8 so Decode Manifest với những gì đang có: bản Wireshark, và `adapter_rev` của bộ adapter. Khi một trong hai khác, stage từ chối manifest. Nếu không, kết quả của bản này sẽ nằm dưới mã của bản kia.

### C.4.2 Preference theo giao thức

Mặc định của Wireshark được chọn cho người xem bằng mắt. Một số mặc định không hợp với pipeline tự động. Mục này liệt kê các preference mà profile `psim` đặt tường minh.

Bảng C4-2 nêu các preference đó. Cách đọc: cột "Mặc định" là giá trị **Đã kiểm** trên 4.2.2 bằng `tshark -G defaultprefs`; cột "Giá trị PSIM" là đề xuất.

**Bảng C4-2 – Preference được profile psim đặt tường minh**

| Preference | Mặc định | Giá trị PSIM | Lý do |
|---|---|---|---|
| `nas-eps.null_decipher` | TRUE | FALSE | Không để Wireshark đoán payload có phải plain hay không; chi tiết ở mục C.3.2 |
| `nas-5gs.null_decipher` | FALSE | TRUE | Bản pin chỉ đọc NAS message container khi preference này bật; phải đi kèm luật ở mục C.3.4 |
| `nas-eps.dissect_plain` | FALSE | FALSE | Giữ mặc định; ghi tường minh |
| `sctp.association_index` | FALSE | TRUE | Cần field `sctp.assoc_index` để gom chunk theo association |
| `sctp.reassembly` | TRUE | TRUE | Ghép message S1AP hoặc NGAP bị chia mảnh |
| `sctp.tsn_analysis` | TRUE | TRUE | Nhận ra chunk gửi lại, để không tạo message trùng |
| `tcp.desegment_tcp_streams` | TRUE | TRUE | Ghép PDU nằm trên nhiều segment |
| `tcp.reassemble_out_of_order` | FALSE | TRUE | Trace gộp từ nhiều điểm bắt có thể có segment sai thứ tự |
| `tls.desegment_ssl_records` | TRUE | TRUE | Ghép TLS record |
| `tls.desegment_ssl_application_data` | TRUE | TRUE | Ghép dữ liệu HTTP/2 nằm trên nhiều record |
| `diameter.desegment` | TRUE | TRUE | Ghép message Diameter trên TCP |
| `ip.defragment` | TRUE | TRUE | Ghép IP fragment |
| `gtp.dissect_tpdu_as` | TPDU Heuristic | None | Payload của người dùng không thuộc phạm vi; giảm công giải mã và giảm dữ liệu cá nhân |
| `pfcp.track_pfcp_session` | FALSE | FALSE | Hệ thống tự tương quan ở stage S5 |
| `gtp.track_gtp_session` | FALSE | FALSE | Như trên |
| `s1ap.dissect_container`, `ngap.dissect_container` | TRUE | TRUE | Giải mã transparent container trong các message handover |

Theo Bảng C4-2, chỉ năm preference đổi so với mặc định: `nas-eps.null_decipher`, `nas-5gs.null_decipher`, `sctp.association_index`, `tcp.reassemble_out_of_order` và `gtp.dissect_tpdu_as`. Các dòng còn lại được ghi tường minh. Lý do: mặc định có thể đổi giữa các bản, và một giá trị ghi tường minh thì không đổi theo.

Giá trị `None` của `gtp.dissect_tpdu_as` nghĩa là không giải mã T-PDU. **Đã kiểm** trên bản pin 4.6.11, ở R0-03: tên giá trị này đúng, và mọi giá trị ở cột "Mặc định" không đổi so với 4.2.2.

Bảng C4-2 áp cho trace dẫn xuất, là trace mà S4 và S8 đọc. Stage Probe đọc trace trước khi giải mã, khi chưa có header nào được đổi nhãn. Vì vậy S2 tắt cả hai preference `null_decipher`, bằng giá trị ghi trong `probe.yaml`. Khi S3 đọc lại trace đã gộp, nó bật cả hai preference, để đọc định danh tạm trong message của ngữ cảnh null.

Ba preference được đặt theo trace, không nằm trong profile:

- `tls.keylog_file`: đường dẫn tới key log, do stage Decipher cấp. Mục C.3.6 mô tả.
- Các luật Decode As cho cổng SBI và cổng Diameter không chuẩn, ghi vào `decode_as_entries` của lần chạy.
- Bảng key của IKEv2 và ESP, cho các Extension Pack non-3GPP access và IMS. Mục C.3.8 mô tả.

Hai tiến trình tshark và sharkd của cùng một Decode Manifest phải nhận cùng một bộ preference. Adapter sinh các file của profile từ manifest bằng một hàm duy nhất, dùng chung cho cả hai port `ForDecodingMessageRecords` và `ForDecodingMessageDetails`.

### C.4.3 Index pass

Index pass đọc cả trace và ghi một dòng cho mỗi PDU. Nó là stage S4. Mục tiêu là rẻ: chỉ lấy các field cần cho tương quan, phát hiện và binding, không lấy cả cây IE.

Hình C4-2 vẽ luồng dữ liệu của Index pass. Cách đọc: đi từ trái sang phải; nhánh dưới chỉ chạy khi có frame chứa nhiều PDU.

**Hình C4-2 – Luồng dữ liệu của Index pass**

```mermaid
flowchart LR
  T["Trace dẫn xuất"] --> F["tshark -T fields<br/>danh sách field từ adapter"]
  F --> R["Dòng thô: một dòng mỗi frame"]
  R --> AD["Protocol adapter"]
  AD --> MR["Message Record"]
  MR --> PQ[("Parquet: Message Index")]
  R --> M{"Frame có nhiều PDU mà adapter không tự tách được?"}
  M -->|"Có"| S["Lượt cấu trúc: tshark -T pdml cho các frame đó"]
  S --> AD
  M -->|"Không"| AD
```

Theo Hình C4-2, tshark chỉ làm một việc: xuất field. Mọi hiểu biết về giao thức nằm trong protocol adapter, là dữ liệu cấu hình ở `content/adapters/`. Chương C.5 mô tả các adapter.

Lệnh của lượt chính có dạng sau. Danh sách `-e` là hợp của các field mà các adapter khai.

```bash
tshark -r derived.pcapng -n -2 -C psim \
  -T fields -E header=y -E separator=/t -E quote=n \
  -E occurrence=a -E aggregator=$'\x1f' \
  -e frame.number -e frame.time_epoch -e frame.interface_id \
  -e frame.protocols -e ip.src -e ip.dst \
  -e sctp.assoc_index -e s1ap.procedureCode -e s1ap.S1AP_PDU \
  -e s1ap.MME_UE_S1AP_ID -e s1ap.ENB_UE_S1AP_ID \
  -e nas-eps.security_header_type -e nas-eps.nas_msg_emm_type
```

Bốn lựa chọn trong lệnh cần giải thích.

**Hai lượt đọc.** Tham số `-2` cho tshark đọc trace một lượt trước khi xuất. Nhờ vậy các field cần biết tương lai được điền, ví dụ số frame chứa phần ghép xong của một PDU. Lý do quan trọng hơn là tính nhất quán: sharkd nạp cả trace rồi mới giải mã từng frame, nên Detail pass luôn ở chế độ "đã đọc hết". Dùng `-2` giữ cho Index pass và Detail pass nhìn frame theo cùng một cách. **Đã kiểm** trên bản pin 4.6.11, ở máy cloud, với một trace tổng hợp gồm 150 000 frame GTPv2 giống nhau: `-2` chậm hơn khoảng 37 phần trăm so với một lượt. Hệ thống vẫn dùng `-2`, vì lý do là tính đúng. R0-15 đo lại trên trace lớn.

**Mọi lần xuất hiện.** `-E occurrence=a` xuất mọi giá trị của một field trong frame, không chỉ giá trị đầu. Điều này cần cho frame có nhiều PDU.

**Ký tự nối.** Các giá trị của cùng một field được nối bằng ký tự điều khiển U+001F. Dấu phẩy và dấu chấm phẩy không dùng được: Session-Id của Diameter chứa dấu chấm phẩy. **Đã kiểm** trên 4.2.2: tshark nhận ký tự này làm aggregator.

**Field `frame.protocols`.** Field này liệt kê các giao thức của frame theo thứ tự. **Đã kiểm**: với một frame có hai DATA chunk, giá trị là `eth:ethertype:ip:sctp:s1ap:nas-eps:s1ap:nas-eps`. Số lần lặp không đủ để đếm PDU. **Đã kiểm** trên bản pin 4.6.11: một PDU NGAP cho giá trị có `ngap:ngap`. Vì vậy hệ thống đếm số giá trị của field loại message, ví dụ `ngap.procedureCode`; mục C.4.5 mô tả.

Worker đọc đầu ra của tshark theo dòng, không chờ tshark kết thúc. Mỗi dòng đi qua adapter và thành một hoặc nhiều Message Record. Các bản ghi được ghi vào Parquet theo từng nhóm dòng. Nếu tshark kết thúc với mã lỗi, toàn bộ kết quả của lượt đó bị bỏ, theo quy tắc ghi nguyên tử ở mục C.1.2.

Index pass không lấy cây IE vì lý do kích thước. **Đã kiểm** trên 5 000 frame GTPv2 nhỏ: đầu ra `-T pdml` là 66 MB, còn đầu ra `-T fields` với năm field là 0,14 MB. Tỉ lệ này là lý do của AD-04.

### C.4.4 Detail pass

Detail pass lấy cây IE đầy đủ và byte gốc, cho các frame đã được bind. Nó là stage S8. Kết quả là dữ liệu của popup: tab Decoded và tab Hex.

Detail pass dùng sharkd. sharkd là tiến trình của Wireshark dành cho chương trình khác gọi: nó nạp một file, rồi trả lời các yêu cầu dạng JSON. Tôi chọn sharkd thay cho `tshark -T pdml` vì ba lý do:

- **Có vị trí byte.** Mỗi node của cây có offset và độ dài. Đây là dữ liệu cần cho việc tô vùng byte hai chiều ở tab Hex.
- **Có mọi data source.** Khi một PDU được ghép từ nhiều frame, hoặc được giải mã TLS, sharkd trả thêm các khối byte đã ghép hoặc đã giải mã.
- **Rẻ theo từng frame.** Sau khi nạp file, mỗi yêu cầu chỉ giải mã lại một frame. Studio cũng dùng cùng phiên này khi Trace Custodian muốn xem một frame chưa bind.

Hình C4-3 vẽ một phiên sharkd. Cách đọc: thời gian đi từ trên xuống.

**Hình C4-3 – Một phiên sharkd của Detail pass**

```mermaid
sequenceDiagram
  participant W as Worker
  participant S as sharkd
  participant E as Evidence Store
  W->>S: khởi động với profile psim và preference của manifest
  W->>S: load file trace dẫn xuất
  S-->>W: status OK
  loop mỗi frame đã bind
    W->>S: frame, với proto và bytes
    S-->>W: tree, bytes, và ds nếu có
    W->>W: cắt cây theo chỉ số con, chuẩn hoá
    W->>E: ghi message detail
  end
  W->>S: đóng phiên
```

Theo Hình C4-3, một phiên phục vụ mọi frame của một trace. Bước `load` tốn thời gian ngang một lượt giải mã cả trace; các bước `frame` sau đó thì nhanh. Vì vậy Detail pass gom mọi frame cần giải mã của một trace vào một phiên. Từ 1 triệu frame, phiên nạp một file cắt, theo mục C.4.6.

Ví dụ dưới đây là một yêu cầu `frame` và phần đầu của câu trả lời, rút gọn. **Đã kiểm** trên sharkd 4.2.2.

```json
{"jsonrpc":"2.0","id":3,"method":"frame","params":{"frame":1,"proto":true,"bytes":true}}
```

```json
{"jsonrpc":"2.0","id":3,"result":{
  "tree":[
    {"l":"Frame 1: 90 bytes on wire (720 bits), 90 bytes captured (720 bits)",
     "h":[0,90],"t":"proto","f":"frame","fn":"frame","n":[
       {"l":"Frame Number: 1","f":"frame.number == 1","fn":"frame.number"}
     ]}
  ],
  "bytes":"AvwAAAAFAvwAAAABCABFAABMAAEAAECEZisKAAAB…",
  "fol":[]
}}
```

Bảng C4-3 nêu ý nghĩa các khoá và cách hệ thống dùng chúng. Cách đọc: cột "Dùng cho" là trường tương ứng trong message detail.

**Bảng C4-3 – Các khoá trong câu trả lời frame của sharkd**

| Khoá | Ý nghĩa | Dùng cho |
|---|---|---|
| `tree` | Danh sách node gốc, mỗi giao thức một node | Cây IE |
| `l` | Nhãn hiển thị của node | Dòng chữ trong tab Decoded |
| `h` | Cặp offset và độ dài, tính theo byte | Tô vùng byte ở tab Hex |
| `t` | Loại node; giá trị `proto` đánh dấu một giao thức | Tìm ranh giới PDU |
| `f`, `fn` | Biểu thức lọc và tên field | Ghép IE với Spec Entry; sao chép filter |
| `n` | Danh sách node con | Cấu trúc cây |
| `g` | Node do Wireshark sinh ra, không có trong byte | Hiển thị mờ hơn |
| `bytes` | Byte của frame, mã hoá base64 | Tab Hex |
| `ds` | Các data source bổ sung | Tab Hex khi có dữ liệu ghép hoặc đã giải mã |

Theo Bảng C4-3, worker không trả nguyên câu trả lời của sharkd cho trình duyệt. Nó chuyển sang một lược đồ riêng, gọi là message detail, ở Phụ lục Z.2.5. Lý do: tên khoá của sharkd có thể đổi giữa các bản, còn Evidence Pack phải đọc được lâu dài.

Việc chuẩn hoá gồm bốn bước:

1. Tìm các node giao thức thuộc PDU có chỉ số con được bind, theo quy tắc ở mục C.4.5.
2. Giữ cây của PDU đó, kèm các node của tầng dưới ở dạng thu gọn: địa chỉ, cổng, thời gian.
3. Gắn mỗi node với data source mà offset của nó tham chiếu tới.
4. Ghi cờ chất lượng: node có lỗi giải mã, node không được nhận ra.

Message detail có thêm ba trường được phép vắng. `note` của một khối byte là ghi chú của S3 về frame đó. `fragments` của một khối đã ghép nêu số frame, vị trí và độ dài của từng mảnh; mảnh có thêm chỗ của nó trong frame đang xem, khi byte của mảnh xuất hiện đúng một lần ở đó. `bodies` nêu vị trí và định dạng của mỗi body mà người đọc được như văn bản. Tên field để tìm mảnh và body nằm ở hai khoá `fragment_fields` và `text_bodies` của `dissection.yaml`, không nằm trong mã.

Khi sharkd lỗi hoặc không trả lời trong thời gian cho phép, worker khởi động lại phiên và thử lại một lần. Nếu vẫn lỗi, frame đó được ghi với `decode_quality` là `partial` và một thông báo lỗi; các frame khác vẫn được xử lý.

Detail pass ghi dữ liệu thật của trace. Privacy profile được áp sau, ở stage S9; chương C.9 mô tả.

### C.4.5 Frame chứa nhiều PDU và chỉ số con

Message key có dạng `<frame>.<sub>`, theo Bảng B5-3. Mục này định nghĩa `sub`, và nêu cách tìm nó.

Một frame thường chứa nhiều hơn một PDU. Bảng C4-4 liệt kê các nguyên nhân. Cách đọc: cột "Bản ghi riêng" cho biết PDU bên trong có thành một Message Record riêng hay không.

**Bảng C4-4 – Các trường hợp một frame chứa nhiều PDU**

| Trường hợp | Ví dụ | Bản ghi riêng |
|---|---|---|
| Nhiều DATA chunk SCTP trong một gói | Hai message S1AP trong một frame | Có |
| NAS nằm trong S1AP hoặc NGAP | Attach Request trong Initial UE Message | Có |
| Session management nằm trong mobility management | PDN Connectivity Request trong Attach Request; PDU Session Establishment Request trong UL NAS Transport | Có |
| NAS message container của 5GS | Registration Request đầy đủ nằm trong Security Mode Complete | Có |
| Nhiều frame HTTP/2 trong một segment TCP | HEADERS và DATA của một request | Có, mỗi frame HTTP/2 một PDU |
| NGAP nằm trong thân của message SBI | N2 SM information giữa AMF và SMF | Có; không có `ngap.procedureCode` |
| Nhiều message Diameter trong một segment | Hai answer liên tiếp | Có |
| Message GTPv2 đi kèm message khác | Create Bearer Request đi kèm Create Session Response | Có |
| Transparent container | RRC container trong Handover Required | Không; là IE của message ngoài |

Theo Bảng C4-4, quy tắc chung là: mỗi message mà một bước của scenario có thể trỏ tới thì có bản ghi riêng. Transparent container không có bước riêng trong scenario, nên nó ở lại bên trong message chứa nó. HEADERS và DATA của một request HTTP/2 là hai PDU, và chúng có thể nằm ở hai frame khác nhau. Việc gộp chúng thành một message là việc của adapter, vì nó cần trạng thái của cả stream.

**Định nghĩa.** `sub` là thứ tự của PDU trong cây giải mã của frame, đếm từ 0, theo thứ tự duyệt từ trên xuống và từ ngoài vào trong. Mỗi bản ghi có thêm trường `parent_sub`, trỏ tới PDU chứa nó. Khi PDU đó nằm ở frame khác, bản ghi có thêm `parent_frame`; trường hợp này chỉ xảy ra với phần NAS hoặc NGAP trong thân của một message SBI. Hình C4-4 minh hoạ bằng một frame có hai DATA chunk.

**Hình C4-4 – Chỉ số con trong một frame có hai DATA chunk**

```mermaid
flowchart TD
  FR["Frame 1532"]
  C1["DATA chunk thứ nhất"]
  C2["DATA chunk thứ hai"]
  A["1532.0 – S1AP Downlink NAS Transport"]
  B["1532.1 – NAS-EPS Attach Accept<br/>parent_sub 0"]
  C["1532.2 – NAS-EPS Activate Default EPS Bearer Context Request<br/>parent_sub 1"]
  D["1532.3 – S1AP UE Context Release Command"]
  FR --> C1
  FR --> C2
  C1 --> A
  A --> B
  B --> C
  C2 --> D
```

Theo Hình C4-4, bốn bước khác nhau của scenario có thể trỏ tới bốn message key của cùng một frame. Popup của mỗi bước hiện đúng cây của PDU đó, và tô đúng vùng byte của nó.

**Vấn đề căn hàng.** Lượt `-T fields` xuất mỗi field thành một danh sách giá trị. Khi một field vắng ở một PDU, danh sách ngắn đi và không còn biết giá trị nào thuộc PDU nào. **Đã kiểm**: với frame có hai chunk, trong đó chỉ chunk đầu có NAS plain, `s1ap.procedureCode` cho hai giá trị, còn `nas-eps.nas_msg_emm_type` chỉ cho một.

Adapter xử lý theo ba mức:

- **Frame đơn giản.** Mỗi giao thức có đúng một PDU: field loại message của nó có không quá một giá trị, và frame không có lỗi giải mã. Adapter tự gán chỉ số con theo thứ tự lồng nhau. Phần lớn frame thuộc loại này. Một PDU NAS 5GS có header đã mã hoá cũng thuộc loại này, vì mọi thứ sau header bị bỏ.
- **Frame chia được.** Frame có nhiều PDU của một giao thức có luật trong `content/adapters/frame-lists.yaml`, hiện là HTTP/2. Luật nêu mỗi field thuộc loại PDU nào, và phần thân thuộc PDU nào. Khi số giá trị khớp với số PDU, adapter gán từng giá trị mà không cần cây.
- **Frame nhiều PDU.** Một giao thức có hai PDU trở lên, hoặc danh sách field không đủ để biết giá trị nào thuộc PDU nào. Khi frame cũng không khớp luật chia, adapter đánh dấu frame, và lượt cấu trúc xử lý.

Luật tách PDU nằm ở một file, `content/adapters/dissection.yaml`. File này nêu các giao thức có chỉ số con, field loại message, field của message nằm trong message khác, và giá trị header nghĩa là ciphered. `content_field` nêu node của phần không đọc được; S8 ghi `quality` của nó là `ciphered`. Index pass và Detail pass dùng chung file này và chung một hàm tách, nên hai lượt luôn cho cùng chỉ số con.

**Lượt cấu trúc.** Lượt này gọi tshark lần hai, với `-T pdml`. Khi các frame đã đánh dấu gộp thành tối đa 5 000 dải liên tiếp, một display filter chọn đúng các frame đó. Trên mức này, tshark ghi mọi cây, và adapter bỏ các frame thừa. Lượt này tắt dissector của SCTP, TCP hoặc UDP khi không frame đã đánh dấu nào dùng tầng đó. **Đã kiểm**: PDML lặp lại phần tử `proto` cho từng PDU và ghi vị trí byte của từng phần tử, nên việc tách là chắc chắn. Lượt này phải đọc cả trace, vì trạng thái ghép mảnh cần các frame trước đó. Nó chỉ chạy khi trace có frame được đánh dấu.

**Tính ổn định.** Chỉ số con phụ thuộc vào cách dissector tách frame. Vì vậy message key chỉ có nghĩa trong một Decode Manifest. Binding không cần ghi riêng `manifest_id`: nó thuộc một `instance_id`, và mã đó dẫn tới đúng một manifest, theo mục B.5.2. Khi trace được giải mã lại, stage Bind đối chiếu message cũ với message mới theo số frame, giao thức, loại message và vị trí byte; mục C.8.7 mô tả.

### C.4.6 Hiệu năng với trace lớn

Yêu cầu QR-02 đặt mục tiêu: Index pass của một trace signalling 1 GB xong trong 10 phút trên 8 nhân. Mục này nêu các biện pháp, và nói rõ điều gì đã đo, điều gì chưa.

tshark chạy một luồng. Vì vậy cách duy nhất để dùng nhiều nhân là chạy nhiều tiến trình. Hình C4-5 vẽ cách chia. Cách đọc: mỗi hộp ở hàng giữa là một tiến trình tshark.

**Hình C4-5 – Chia Index pass thành nhiều tiến trình**

```mermaid
flowchart TD
  T["Trace dẫn xuất"]
  L1["Làn TCP: phần 1 đến m,<br/>mỗi kết nối nằm trọn trong một phần"]
  CUT["Đọc header của từng frame, ghi các file tạm"]
  L2["Làn SCTP và UDP: dải 1"]
  L3["Làn SCTP và UDP: dải 2"]
  L4["Làn SCTP và UDP: dải n"]
  MG["Ghép kết quả, đổi số frame, bỏ phần chồng lấn"]
  PQ[("Message Index")]
  T --> CUT
  CUT --> L1
  CUT --> L2
  CUT --> L3
  CUT --> L4
  L1 --> MG
  L2 --> MG
  L3 --> MG
  L4 --> MG
  MG --> PQ
```

Theo Hình C4-5, trace được chia theo hai chiều. Chiều thứ nhất là giao thức truyền tải. Chiều thứ hai là dải frame, chỉ áp cho làn SCTP và UDP. Bốn điểm cần giải thích.

**Vì sao làn TCP không bị cắt.** TLS, HPACK và việc ghép PDU đều giữ trạng thái theo kết nối. Một kết nối SBI có thể sống suốt cả trace. Làn TCP vì vậy được chia theo kết nối, không theo dải frame. Khi hai máy có mảnh IP của TCP, mọi kết nối giữa hai máy đó nằm chung một phần, vì mảnh IP không có cổng. Số `tcp.stream` được đánh lại theo frame đầu của từng kết nối.

**Vì sao phải cắt file.** Một display filter theo số frame không giảm công giải mã, vì tshark vẫn giải mã mọi frame trước khi lọc. **Đã kiểm**: trên trace thử, thêm filter chọn 5 000 frame đầu chỉ giảm thời gian từ 2,9 giây xuống 2,5 giây. Cắt file thì chỉ tốn công đọc file.

**Số frame.** Dải thứ k bắt đầu ở frame `a` của trace gốc. Mỗi phần giữ một bảng số frame của trace gốc, nên message key không phụ thuộc cách chia. Mỗi dải bắt đầu bằng ba nhóm frame trước nó: 1 000 frame của làn ngay trước dải, để ghép mảnh; frame đầu tiên của mỗi DATA chunk được gửi lại trong dải, vì dissector chỉ đọc nội dung ở lần gửi đầu; và mười frame có dữ liệu đầu tiên của mỗi association trong dải, vì chúng cho biết loại node vô tuyến. Bản ghi của các frame này bị bỏ.

**Tunnel.** Khi một dải có TCP hoặc SCTP nằm trong UDP, hệ thống bỏ kết quả chia và đọc nguyên trace bằng một tiến trình. S2 còn đọc nguyên trace khi một kết nối TCP có mặt ở hai phần, hoặc khi một association SCTP có mặt cả trong và ngoài tunnel.

Một hệ quả: `sctp.assoc_index` do mỗi tiến trình tự đánh số, nên không dùng được làm định danh cho cả trace. Bước ghép đổi nó thành một định danh tính từ địa chỉ và cổng của hai đầu.

Detail pass có một giới hạn khác: bộ nhớ. sharkd nạp cả trace và giữ trạng thái của mọi kết nối. Với trace từ 1 triệu frame, Detail pass dùng một file cắt riêng cho mỗi Procedure Instance. File này gồm các frame SCTP và UDP trong khoảng thời gian của instance, thêm 1 000 frame ở mỗi đầu và các frame mở đầu của association, và mọi frame của các kết nối TCP có message được bind. Worker tự chọn danh sách frame, nên nó giữ được bảng đổi số frame, và sửa cả số frame trong nhãn. Khi message TCP nằm trong tunnel UDP, phiên nạp cả trace.

Bảng C4-5 tóm tắt các biện pháp. Cách đọc: cột "Trạng thái" phân biệt điều đã thử trong môi trường soạn thảo và điều mới là thiết kế.

**Bảng C4-5 – Biện pháp hiệu năng của dissection engine**

| Biện pháp | Tác dụng | Trạng thái |
|---|---|---|
| Lọc user plane ở S1 | Giảm số frame phải giải mã | Thiết kế |
| Chỉ lấy field cần dùng ở Index pass | Đầu ra nhỏ hơn PDML hàng trăm lần | Đã kiểm tỉ lệ trên trace thử |
| Hai làn theo giao thức truyền tải | Hai tiến trình song song | Đã đo trên trace tổng hợp 200 MB, ADR-PSIM-037 |
| Cắt làn SCTP và UDP theo dải frame | Dùng hết số nhân | Đã đo trên trace tổng hợp 1 GB ở S2 và S4, ADR-PSIM-037 và ADR-PSIM-053 |
| File cắt riêng cho Detail pass | Giới hạn bộ nhớ của sharkd | Đã đo trên trace tổng hợp 1 GB, ADR-PSIM-039 |
| S3 chỉ đọc frame SCTP | Giới hạn bộ nhớ của tshark ở S3 | Đã đo trên trace tổng hợp 1 GB, ADR-PSIM-049 |
| Giới hạn số tiến trình Wireshark đồng thời | Tránh hết bộ nhớ | Đã đo trên trace tổng hợp 1 GB, ADR-PSIM-039 |

Theo Bảng C4-5, chưa biện pháp nào được đo trên trace thật. Trace thử chỉ gồm các frame GTPv2 nhỏ và giống nhau; message S1AP, NGAP và HTTP/2 tốn công giải mã hơn. Vì vậy các con số ở mục này chỉ dùng để so sánh hai cách làm, không dùng để dự đoán thời gian.

Bảng C4-6 liệt kê các số đo cần lấy ở R0, trên bản pin và trên trace của Anh. Cách đọc: mỗi số đo trả lời một câu hỏi thiết kế.

**Bảng C4-6 – Số đo cần lấy ở R0**

| Số đo | Câu hỏi được trả lời |
|---|---|
| Số frame mỗi giây của Index pass, theo từng giao thức | Mục tiêu của QR-02 có đạt không; cần bao nhiêu dải |
| Bộ nhớ của tshark với `-2`, theo triệu frame | Kích thước dải tối đa |
| Thời gian `load` và bộ nhớ của sharkd, theo triệu frame | Khi nào phải dùng file cắt riêng |
| Tỉ lệ frame nhiều PDU trong trace thật | Lượt cấu trúc tốn bao nhiêu |
| Thời gian một yêu cầu `frame` của sharkd | Studio có xem frame trực tiếp được không |

Theo Bảng C4-6, kết quả đo có thể làm đổi mục tiêu của QR-02 hoặc đổi cách chia. Khi đó tôi sẽ đề xuất bản sửa của mục này, và Anh duyệt.

### C.4.7 Khoảng cách giữa dissector và Release 19

Ràng buộc CR-06 ghi nhận rằng dissector của Wireshark không phủ hết Release 19. Mục này nêu khoảng cách có dạng gì, và hệ thống xử lý ra sao.

Dissector của các giao thức ASN.1, như S1AP và NGAP, được sinh từ file ASN.1 của một phiên bản spec. Dissector của NAS, GTPv2 và PFCP được viết tay theo từng IE. Trong cả hai trường hợp, một IE mới hơn bản mà dissector theo sẽ không được đọc tên. Message chứa nó thường vẫn được giải mã, vì các giao thức này cho phép bỏ qua IE không biết.

Bảng C4-7 nêu các dạng khoảng cách. Cách đọc: cột "Xử lý" là hành vi của pipeline và popup.

**Bảng C4-7 – Dạng khoảng cách của dissector và cách xử lý**

| Dạng | Biểu hiện trong cây | Xử lý |
|---|---|---|
| IE mới trong giao thức ASN.1 | Node với ID không có tên, giá trị là dãy byte | Giữ node; đặt `decode_quality` là `partial`; tab Spec vẫn hiện tên IE theo catalog |
| IE mới trong NAS, GTPv2, PFCP | Node "unknown" kèm byte | Như trên |
| Loại message mới | Chỉ có header, phần còn lại là byte | Adapter gán `msg_type` theo mã số; popup hiện tab Hex và tab Spec |
| AVP mới của Diameter | AVP không có tên | Thêm vào từ điển Diameter trong profile; đây là dữ liệu, không phải mã |
| Thuộc tính JSON mới trên SBI | Không có vấn đề: JSON được đọc tổng quát | Tab Spec dựa vào OpenAPI của Release 19 |
| Lỗi giải mã | Node `_ws.malformed`, hoặc expert info mức Error | Đặt `decode_quality` là `partial` và cờ `malformed`, ở cả Index pass và Detail pass; ghi vào báo cáo độ phủ |

Theo Bảng C4-7, popup không bao giờ giấu phần không đọc được. Tab Decoded hiện đúng thứ Wireshark đọc được. Tab Spec, sinh từ Message Spec Catalog ở chương D.5, hiện cấu trúc theo Release 19. Người xem thấy cả hai và thấy chỗ lệch.

Hệ thống đo khoảng cách bằng một báo cáo độ phủ. Detail pass đếm, cho từng loại message, số node thuộc ba nhóm: node lỗi, node không có tên, và node là expert info. **Đã kiểm** trên 4.2.2: các field `_ws.malformed`, `_ws.expert.severity` và `_ws.expert.group` tồn tại. Báo cáo này là đầu vào của quyết định nâng bản pin, theo quy trình ở Hình B6-3.

Ba điều hệ thống không làm:

- Không sửa mã của dissector trong image. Một bản Wireshark tự vá sẽ phá tính tái lập, và làm việc nâng cấp khó hơn.
- Không tự viết bộ giải mã thay Wireshark cho các IE còn thiếu.
- Không ẩn message có IE không đọc được.

Phiên bản spec mà từng dissector theo sẽ được lập thành bảng ở R0, từ mã nguồn của bản pin, và đặt vào Phụ lục Z.1.

Tóm lại, dissection engine gồm một image được pin, một profile tường minh, một lượt Index rẻ cho cả trace và một lượt Detail đầy đủ cho các frame được dùng. Message key nối hai lượt đó. Chương C.3 tiếp theo mô tả việc giải mã bảo mật, là bước tạo ra trace dẫn xuất mà engine này đọc.
