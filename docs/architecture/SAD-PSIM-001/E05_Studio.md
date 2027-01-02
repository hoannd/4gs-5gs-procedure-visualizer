# Giải pháp kiến trúc chi tiết — Studio

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Studio |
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
| Part | 34 of 50 |
| Sections In This Part | §E.5.1 đến §E.5.6 |
| Depends On | E01, C08, C03b |
| Creation Order | 26 of 50 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của part | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Danh sách các lần tương quan và phát hiện; quy tắc duyệt theo một admin | D-2: K-02; D-5 | — |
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
| 1.21 | 2026-12-30 | Author Agent (Claude) | Studio lấy bản nháp Topology Map từ S2 | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | Mục E.5.1: hỏi trạng thái của job, độ lệch đồng hồ; Bảng E5-6: ba nhóm sự kiện mới | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Mục E.5.3 đến E.5.6: phần nào thuộc R2, biến thể thay thế, ô "đã xem", trang Pack; Bảng E5-6: nhóm Vận hành | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## E.5 Studio

Chương này mô tả Studio: phần giao diện dành cho những người tạo ra bằng chứng. Viewer chỉ xem. Trace Custodian, Reviewer và Content Author làm việc ở Studio. Mọi Evidence Pack mà popup ở chương E.4 đọc đều đi qua đây.

Studio hiện thực yêu cầu FR-15, và các use case UC-04 đến UC-06 ở Bảng B2-3. Nó là mặt người dùng của pipeline ở band C: mỗi màn hình của nó ứng với một hoặc vài stage. Studio chỉ có ở chế độ online và luôn đòi đăng nhập, theo Bảng E1-6.

Chương có sáu mục, theo đúng thứ tự công việc của một trace: tải lên và khai cách giải mã; nhập key; chọn UE và instance; sửa binding; viết chú thích; xuất bản và xem lại dấu vết.

Chương này là thiết kế ở mức màn hình và hành vi. Nó không vẽ từng điểm ảnh; bố cục chi tiết sẽ được làm cùng Anh trên bản chạy thử của R1.

Hình E5-1 vẽ luồng công việc của một trace trong Studio. Cách đọc: mỗi ô là một màn hình; chữ dưới tên màn hình là stage của pipeline chạy ở đó.

**Hình E5-1 – Luồng công việc của một trace trong Studio**

```mermaid
flowchart LR
  A["Tải trace<br/>S1"]
  B["Báo cáo Probe<br/>S2"]
  C["Topology và key"]
  D["Giải mã<br/>S3 đến S6"]
  E["UE và instance"]
  F["Binding editor<br/>S7"]
  G["Review"]
  H["Xuất bản<br/>S8 và S9"]
  A --> B
  B --> C
  C --> D
  D --> E
  E --> F
  F --> G
  G --> H
  G -.->|"trả lại"| F
  D -.->|"thêm key, giải mã lại"| C
```

Theo Hình E5-1, luồng có hai vòng quay lại. Vòng thứ nhất là thêm key sau khi thấy còn message bị mã hoá. Vòng thứ hai là Reviewer trả binding về để sửa. Cả hai đều không đòi tải lại trace.

Bảng E5-1 nối mỗi màn hình với vai và nhóm endpoint của Bảng B7-3. Cách đọc: `TC` là Trace Custodian, `RV` là Reviewer.

**Bảng E5-1 – Màn hình của Studio, vai và endpoint**

| Màn hình | Vai | Nhóm endpoint | Mục |
|---|---|---|---|
| Tải trace, báo cáo Probe, topology | TC | Tải trace; Trace; Topology; Giải mã | E.5.1 |
| Key | TC | Key | E.5.2 |
| UE và instance | TC, RV | UE; Instance; Message | E.5.3 |
| Binding editor | TC | Binding | E.5.4 |
| Chú thích | TC, RV | Chú thích | E.5.5 |
| Review và xuất bản | RV | Review; Pack | E.5.6 |
| Audit | Admin | Audit | E.5.6 |

Theo Bảng E5-1, Studio không có endpoint riêng. Mọi thao tác của nó là một lời gọi tới API đã định nghĩa ở mục B.7.3, và làm được bằng CLI theo Bảng C1-1.

### E.5.1 Tải trace và khai Decode Manifest

Mục này nêu ba màn hình đầu: tải file, đọc báo cáo Probe, và khai những thứ pipeline không tự biết.

**Tải.** Trace Custodian kéo một hoặc nhiều file vào màn hình. Với mỗi lần tải, Studio hỏi ba điều, theo mục C.2.1:

- Loại trace: `real` hay `lab`. Lựa chọn này không đổi được về sau, vì nó quyết định model nào được dùng với trace, theo AD-18.
- Các file có thuộc cùng một phiên bắt không. Nếu có, chúng được gộp thành một trace.
- Tên của điểm bắt cho từng file, ví dụ "S1-MME tại MME-1". Tên này hiện trong thông tin frame của popup.

File được tải theo từng phần, tiếp tục được sau khi đứt mạng. Một thanh tiến độ hiện cho từng file. Khi xong, stage S1 chạy; Studio hiện tiến độ của nó qua kênh sự kiện ở mục B.7.7. Khi chưa có kênh sự kiện, Studio hỏi trạng thái của job theo chu kỳ.

**Báo cáo Probe.** Sau S1 và S2, Studio hiện một trang báo cáo. Mục đích của trang là cho Trace Custodian biết, trước khi chờ cả pipeline, trace này sẽ đọc được tới đâu. Bảng E5-2 nêu các phần của báo cáo. Cách đọc: cột "Hành động có thể" là điều người dùng làm được ngay tại đó.

**Bảng E5-2 – Các phần của báo cáo Probe**

| Phần | Nội dung | Hành động có thể |
|---|---|---|
| Tổng quan | Số file, số gói, khoảng thời gian, kích thước sau khi lọc user plane | — |
| Cảnh báo về file | Gói bị cắt lúc bắt; độ lệch đồng hồ đã ước lượng giữa các điểm bắt | Không có; độ lệch được khai lúc tải |
| Giao thức | Các giao thức signalling tìm thấy, kèm số message | — |
| Cổng chưa nhận ra | Cổng TCP có lưu lượng giữa các node, chưa được giải mã thành giao thức nào | Khai Decode As, ví dụ cổng của SBI |
| NAS | Một dòng cho mỗi ngữ cảnh bảo mật: thuật toán, nguồn của thuật toán, số message bị mã hoá | Khai thuật toán; gán key |
| TLS | Một dòng cho mỗi kết nối: hai đầu, tên server, phiên bản, trạng thái theo mục C.3.6 | Tải key log |
| Key đề xuất | Key tìm thấy trong chính trace, theo mục C.3.3 và C.3.4 | Xác nhận dùng |
| Dự báo | Tỉ lệ message sẽ ở trạng thái `ciphered` nếu không thêm gì | — |

Theo Bảng E5-2, dòng "dự báo" là kết luận của cả trang. Một trace có 40 phần trăm message NAS bị mã hoá và không có key sẽ cho các màn hình đầy bước CIPHERED. Trace Custodian biết điều đó ở đây, không phải sau khi bind.

**Topology.** Studio hiện bản nháp Topology Map do S2 gợi ý, theo Bảng C2-2: một bảng địa chỉ, với tên node và loại node. Trace Custodian sửa tên, sửa loại, gộp nhiều địa chỉ vào một node, và đặt nhóm. Mỗi dòng ghi lý do của gợi ý, ví dụ "nhận kết nối SCTP mang S1AP". Địa chỉ chưa có loại được xếp lên đầu.

**Khai Decode Manifest.** Từ góc nhìn của người dùng, Decode Manifest là tổng của những gì họ vừa khai: cổng, thuật toán, key được gán, và Topology Map. Màn hình cuối của bước này tóm tắt chúng, cùng phiên bản Wireshark và profile, là hai thứ người dùng không sửa được. Nút "giải mã" tạo một job chạy S3 đến S6.

Một trace có thể có nhiều Decode Manifest, theo Hình B5-1. Trang của trace liệt kê chúng, mới nhất ở trên, mỗi dòng kèm số message đã giải mã và số còn `ciphered`. Giải mã lại sau khi thêm key tạo một dòng mới; dòng cũ không mất.

**Các lần tương quan và phát hiện.** Dưới mỗi Decode Manifest, trang của trace liệt kê các lần chạy S5 và S6, theo AD-21. Mỗi dòng ghi thời điểm, `content_rev` của signature đã dùng, và số instance theo biến thể. Một dòng mang nhãn "hiện hành"; danh sách instance ở mục E.5.3 lấy từ dòng đó. Khi signature đổi, nút "phát hiện lại" tạo một dòng mới và chuyển nhãn "hiện hành" sang nó. Pack và binding set đã có vẫn trỏ tới dòng cũ, và mở được như trước. Phần này thuộc R1-21d.

### E.5.2 Nhập key và key log

Key là dữ liệu nhạy cảm nhất, theo mục C.3.9. Màn hình key được thiết kế quanh một quy tắc: giá trị đi vào, và không bao giờ đi ra.

Mỗi loại key của Bảng C3-12 có một biểu mẫu. Bảng E5-3 nêu các trường và phép kiểm tại chỗ. Cách đọc: độ dài tính bằng số chữ số hex.

**Bảng E5-3 – Biểu mẫu nhập key**

| Loại | Trường | Phép kiểm tại chỗ |
|---|---|---|
| `sim` | K; OPc; IMSI hoặc SUPI của SIM | K và OPc là hex, 32 chữ số |
| `kasme`, `kamf` | Giá trị key; ngữ cảnh bảo mật áp dụng | Hex, 64 chữ số |
| `knas` | KNASenc; KNASint, tuỳ chọn; ngữ cảnh áp dụng | Hex, 32 chữ số mỗi key |
| `tls_keylog` | File key log, tải lên hoặc dán | Mỗi dòng có nhãn hợp lệ, theo Bảng C3-8 |
| `ikev2`, `esp` | Các trường của Bảng C3-11 | Thuật toán thuộc danh sách hỗ trợ; độ dài key khớp thuật toán |

Theo Bảng E5-3, phép kiểm tại chỗ chỉ bắt lỗi gõ. Nó không nói key có đúng hay không. Việc đó cần thử trên trace.

Bốn hành vi của màn hình:

- **Chỉ ghi.** Ô nhập giá trị che ký tự như ô mật khẩu. Sau khi lưu, Studio chỉ hiện loại, phạm vi, người nhập, ngày nhập và các Decode Manifest đã dùng key. Không có nút "xem giá trị". Muốn sửa thì nhập key mới và xoá key cũ.
- **Thử key.** Sau khi gán một key NAS cho một ngữ cảnh, nút "thử" chạy `nas-decipher` trên vài message đầu của ngữ cảnh và báo kết quả: bao nhiêu message qua phép kiểm, kiểm bằng MAC hay bằng parse. Trace Custodian biết key đúng trước khi chạy giải mã cả trace.
- **Đối chiếu key log.** Sau khi tải một key log, Studio hiện số dòng, số kết nối của trace có secret trong file, và số kết nối không có. Bảng TLS của báo cáo Probe được cập nhật theo.
- **Cảnh báo phạm vi.** Gán một key loại `sim` cho một trace `real` làm hiện một cảnh báo phải xác nhận, theo mục C.3.9.

Key được đề xuất từ chính trace, ví dụ KASME trong câu trả lời của HSS, hiện ở một danh sách riêng. Mỗi dòng ghi frame chứa nó và ngữ cảnh mà nó sẽ mở. Trace Custodian bấm xác nhận từng dòng. Giá trị của key đề xuất cũng không được hiện; Studio chỉ nói rằng nó tồn tại và ở đâu.

Mọi thao tác trên màn hình này sinh audit event. Thông báo lỗi không bao giờ nhắc lại giá trị đã nhập, theo mục B.7.6.

### E.5.3 Chọn UE và Procedure Instance

Ở R1, màn hình này chưa có hai thao tác nối và tách UE bằng tay; chúng thuộc R2.

Sau khi giải mã, trace thành một tập UE Context và Procedure Instance. Mục này nêu cách Trace Custodian tìm được instance đáng dùng. Với một PCAP mỗi case, Studio bỏ qua phần lớn màn hình này và mở thẳng instance tốt nhất, theo Bảng C7-7.

**Danh sách UE.** Mỗi dòng là một UE Context: định danh chính, số message, khoảng thời gian, và các giao diện có message, hiện bằng các nhãn nhỏ. Ba cách thu hẹp của mục C.6.6 có ở đây: tìm theo định danh, lọc theo giao diện, lọc theo procedure. Xung đột của stage Correlate, nếu có, hiện ở đầu trang.

Bấm một UE mở timeline của nó: bảng message theo thời gian, với giao diện, hai node, loại message, cause và trạng thái mã hoá. Bấm một dòng mở message đó trong cùng khung popup với Viewer; dữ liệu được lấy trực tiếp từ sharkd, theo Bảng B7-3. Ở R1, dòng của timeline chưa mở popup. Cột cuối cho biết vì sao message thuộc UE này: loại luật liên kết và message làm căn cứ, theo Bảng C6-6.

Hai thao tác sửa tay có ở timeline: nối hai UE Context mà hệ thống không nối được, và tách một message khỏi UE. Cả hai được ghi như liên kết có `link` là `manual`.

**Danh sách instance.** Đây là màn hình chính của bước này. Bảng E5-4 nêu các cột. Cách đọc: mỗi cột trả lời một câu hỏi của người chọn bằng chứng.

**Bảng E5-4 – Cột của danh sách Procedure Instance**

| Cột | Câu hỏi được trả lời | Nguồn |
|---|---|---|
| Biến thể | Đây là biến thể nào? Có biến thể nào khác gần điểm không? | `variant_key`, `alternatives` |
| Outcome | Kết thúc ra sao? | `outcome` |
| Tin cậy | Hệ thống chắc tới đâu, và bị trừ điểm ở đâu? | `confidence` và bốn thành phần |
| Độ phủ | Trace có những giao diện nào mà biến thể cần? | `coverage` |
| Bước có gói, dự kiến | Màn hình sẽ có bao nhiêu popup mở được? | Ước lượng theo mục C.7.6 |
| Mã hoá | Bao nhiêu message không đọc được? | `ciphered_count` |
| UE, thời điểm, độ dài | Ở đâu trong trace? | `ue_id`, `t_start`, `t_end` |
| Đã dùng | Instance này đã có pack nào chưa? | Các pack trỏ tới nó |

Theo Bảng E5-4, danh sách được sắp theo xếp hạng ở mục C.7.6. Bộ lọc mặc định chỉ hiện mức "Chắc" và "Cần xem" của Bảng C7-6. Một bộ lọc theo outcome cho phép tìm kết cục lỗi, theo X-9: ví dụ mọi instance của họ Attach có outcome `failure`.

Bấm một instance mở trang của nó: các message mà signature đã khớp, đặt trên timeline của UE, với các message xung quanh làm ngữ cảnh. Từ đây có hai nút. Nút thứ nhất chạy stage Bind cho biến thể được chọn; nếu có biến thể thay thế, Trace Custodian chọn trước. Nút thứ hai dành cho trường hợp hệ thống không tìm ra instance: tạo một instance thủ công, bằng cách chọn một UE, một khoảng thời gian và một biến thể. Chọn một biến thể thay thế tạo một instance thủ công với cùng UE và thời gian.

### E.5.4 Binding editor

Ở R1, trang binding cho xem kết quả của stage Bind và gửi duyệt; các thao tác sửa binding ở mục này thuộc R2.

Binding editor là nơi Trace Custodian xem kết quả của stage Bind và sửa nó. Mục C.8.4 đã định nghĩa năm thao tác ghi đè. Mục này nêu màn hình thực hiện chúng.

Màn hình dùng lại màn hình Scenario của chương E.3, theo Hình E1-1. Trace Custodian thấy đúng diagram mà Viewer sẽ thấy, với đúng lớp trạng thái. Editor thêm ba khung quanh nó. Hình E5-2 vẽ bố cục. Cách đọc: khung ở giữa là màn hình Scenario; ba khung còn lại chỉ có trong Studio.

**Hình E5-2 – Bố cục của binding editor**

```mermaid
flowchart LR
  subgraph L["Bên trái"]
    W["Danh sách việc: các bước cần xem, căn cứ yếu ở trên"]
    R["Bảng vai: node thật của từng lifeline"]
  end
  subgraph C["Ở giữa"]
    D["Diagram của màn hình, với trạng thái binding"]
  end
  subgraph P["Bên phải"]
    K["Ứng viên cho bước đang chọn: các message của UE trong khoảng của instance"]
    X["Popup của message đang xem"]
  end
  subgraph B["Bên dưới"]
    U["Message chưa gán: các message của UE trong khoảng mà không bước nào nhận"]
  end
  W --> D
  D --> K
  K --> X
  U --> D
```

Theo Hình E5-2, hai khung quan trọng nhất là "ứng viên" và "message chưa gán". Khung thứ nhất trả lời: bước này có thể nhận message nào. Khung thứ hai trả lời câu ngược lại: message nào của procedure chưa có chỗ.

Khung ứng viên liệt kê các message theo thời gian. Mỗi dòng có kết quả của step matcher, theo mục C.8.1: khớp, khớp yếu, hoặc không khớp kèm phép kiểm bị trượt trong bốn phép kiểm của Bảng C8-1. Trace Custodian thấy vì sao hệ thống không tự gán một message: ví dụ loại message đúng, nhưng node gửi không phải node đã gán cho vai.

Bảng E5-5 nối năm thao tác của Bảng C8-4 với cử chỉ trên màn hình. Cách đọc: mọi thao tác đều có đường bàn phím.

**Bảng E5-5 – Thao tác ghi đè trong binding editor**

| Thao tác | Bằng chuột | Bằng bàn phím |
|---|---|---|
| Gán message cho bước | Kéo một dòng ứng viên vào mũi tên; hoặc bấm nút "gán" trên dòng | Chọn bước, chọn dòng, phím A |
| Bỏ gán | Nút "bỏ" cạnh message trong popup của bước | Phím U |
| Thêm message vào bước | Kéo vào mũi tên đã có message, giữ phím bổ trợ | Phím M |
| Chọn message chính | Kéo đổi thứ tự trong danh sách message của bước | Phím ngoặc vuông để chọn, phím Enter để đặt |
| Gán node cho vai | Chọn node trong bảng vai | Qua bảng vai |

Theo Bảng E5-5, mỗi thao tác là một lời gọi `PATCH` với một thao tác, theo mục B.7.3. Sau mỗi thao tác, server chạy lại thuật toán cho các bước chưa bị ghi đè, và diagram cập nhật. Các bước vừa đổi trạng thái nháy sáng một lần, để người dùng thấy hệ quả của việc mình vừa làm.

Bốn hỗ trợ khác:

- **Hoàn tác.** Mọi thao tác hoàn tác được, theo thứ tự ngược. Lịch sử thao tác nằm ở server, cùng với `bindingset`.
- **Lưu tự động.** Không có nút lưu. Mỗi thao tác đã là một thay đổi được lưu.
- **So với kết quả tự động.** Một nút chuyển cho thấy binding của thuật toán trước khi có ghi đè, để Reviewer biết con người đã sửa gì.
- **Dòng tóm tắt sống.** Số bước theo trạng thái ở đầu màn hình đổi theo từng thao tác.

Editor không cho sửa nội dung của scenario. Nếu Trace Custodian thấy diagram sai, ví dụ thiếu một bước mà trace nào cũng có, việc đúng là báo Content Author. Editor có một nút "báo vấn đề nội dung", tạo một ghi chú gắn với bước và biến thể.

### E.5.5 Annotation editor

Mọi phần của mục này thuộc R2; Studio của R1 chưa có chú thích.

Chú thích là lời của con người về một trace cụ thể, theo mục C.8.4. Mục này nêu cách viết chú thích, và cách xử lý bản nháp do AI đề xuất.

Trace Custodian và Reviewer viết chú thích từ ba chỗ: từ popup của một bước, cho bước đó; từ popup của một message, cho message đó; và từ trang của binding set, cho cả pack. Ô soạn nhận Markdown ở mức hạn chế: đoạn văn, danh sách, chữ đậm, mã trong dòng và link. HTML không được nhận. Một khung xem trước hiện kết quả như Viewer sẽ thấy.

**Bản nháp của AI.** Khi một người dùng AI client với MCP server, theo chương E.7, AI có thể đề xuất chú thích qua tool `propose_annotation`. Đề xuất không vào thẳng pack. Nó vào một hộp chờ của binding set. Hình E5-3 vẽ vòng đời của nó. Cách đọc: nhãn trên mũi tên là hành động của một người.

**Hình E5-3 – Vòng đời của một bản nháp chú thích do AI đề xuất**

```mermaid
stateDiagram-v2
  state "Chờ xem: origin ai_draft, status pending" as P
  state "Đã chấp nhận: có accepted_by" as A
  state "Đã bỏ" as R
  state "Trong pack đã xuất bản" as PUB
  [*] --> P : AI gọi propose_annotation
  P --> A : một người đọc và chấp nhận
  P --> A : một người sửa rồi chấp nhận
  P --> R : một người bỏ
  A --> PUB : pack được duyệt và xuất bản
  R --> [*]
  PUB --> [*]
```

Theo Hình E5-3, không có đường nào từ "chờ xem" tới "xuất bản" mà không qua một người. Lược đồ ở Phụ lục Z.2.4 chặn cùng điều đó ở mức dữ liệu: một chú thích `ai_draft` không có `accepted_by` làm pack không hợp lệ.

Hộp chờ hiện mỗi bản nháp cùng với bằng chứng mà AI đã dẫn: các message key và các mục của Deviation Report. Người xem bấm vào từng dẫn chứng để mở message. Kỷ luật này đến từ mục E.7.5: một bản nháp không có dẫn chứng thì bị từ chối ngay ở MCP server, không tới được hộp chờ.

Khi một bản nháp được sửa rồi chấp nhận, `origin` vẫn là `ai_draft`, và tên người chấp nhận được ghi. Popup hiện cả hai, theo mục E.4.8. Nguồn gốc của một nhận định không bị xoá khi nó được biên tập.

**Kiểm riêng tư.** Chú thích là văn bản tự do, nên là nơi định danh thuê bao dễ lọt ra nhất. Khi pack sẽ được đóng ở chế độ `pseudonymized`, editor kiểm văn bản của mọi chú thích với danh sách định danh của UE Context. Nếu một chú thích chứa một IMSI, một MSISDN hoặc một địa chỉ IP của UE, editor tô nó và đề nghị thay bằng giá trị giả tương ứng. Pack không được đóng khi còn chú thích chưa qua phép kiểm này. Chương C.9 mô tả phép thay thế.

### E.5.6 Xuất bản và audit

Ở R1, Studio chưa có danh sách pack cần xem lại và dòng thời gian audit của pack; hai phần này thuộc R2.

Mục cuối nêu phần của Reviewer: duyệt và xuất bản, theo quy trình ở Hình C8-2; và phần của Admin: xem lại dấu vết.

**Danh sách việc.** Reviewer có một trang liệt kê các binding set đang chờ duyệt, và các pack cần xem lại sau một thay đổi, theo mục C.8.7. Mỗi dòng ghi biến thể, người chuẩn bị, số binding có căn cứ yếu, và số bước bị ảnh hưởng với pack cần xem lại.

**Màn hình duyệt.** Đây là binding editor ở chế độ chỉ đọc, thêm danh sách kiểm của Bảng C8-5 ở bên trái. Mỗi binding có căn cứ yếu phải được mở và đánh dấu "đã xem". Ô "đã xem" chỉ bật sau khi message của bước đã mở. Nút phê duyệt chỉ bật khi mọi dòng của danh sách kiểm đã được đánh dấu. Nút trả lại đòi một nhận xét.

Quyền duyệt được kiểm ở server. Theo quyết định D-5, chỉ tài khoản admin giữ vai Reviewer thấy và dùng được nút phê duyệt. Nếu admin đó cũng là người đã chuẩn bị binding set, màn hình hiện một dòng nhắc "bạn đang duyệt pack do chính mình chuẩn bị", và audit ghi `self_approved: true`. Khi công tắc `PSIM_FOUR_EYES` được bật, trường hợp này bị từ chối với mã `review.same_person` ở Bảng B7-7.

**Chọn privacy profile.** Trước khi đóng pack, Reviewer xác nhận chế độ. Mặc định là `pseudonymized`, theo X-1. Chọn `raw` đòi hai điều: vai của Reviewer cho phép, và một dòng lý do được ghi vào audit. Với trace `real`, Studio hiện thêm một cảnh báo.

**Xem thử.** Sau khi pack được đóng, và trước khi xuất bản, Reviewer mở nó ở chế độ xem thử: đúng giao diện của Viewer, đọc từ pack vừa đóng. Đây là lúc kiểm lần cuối rằng việc che định danh đã chạy đúng: thông tin frame không có địa chỉ thật, cây IE có dấu che ở các định danh.

**Xuất bản.** Nút xuất bản chép pack sang static publish root và cập nhật chỉ mục, theo Hình B7-2. Reviewer đặt một nhãn cho pack, ví dụ "lab, luồng thành công", và chọn có đặt nó làm mặc định của biến thể hay không. Trang Pack liệt kê pack của mọi biến thể; trang của một pack có nút gỡ và nút đặt mặc định.

**Audit.** Mọi thao tác có hệ quả đều sinh audit event. Bảng E5-6 nêu các nhóm sự kiện. Cách đọc: mỗi sự kiện ghi người làm, thời điểm, và mã của đối tượng; không sự kiện nào ghi giá trị key hay định danh thuê bao.

**Bảng E5-6 – Các nhóm audit event**

| Nhóm | Sự kiện |
|---|---|
| Trace | Tải lên; xoá; tải về file gốc hoặc một frame |
| Key | Nhập; gán; dùng trong một job; xoá |
| Topology | Lưu Topology Map, trên trace, kèm `topology_rev` |
| Giải mã | Tạo Decode Manifest; khai thuật toán bằng tay; xác nhận key đề xuất; sự kiện được ghi khi yêu cầu được gửi, trên trace |
| Tương quan, phát hiện | Nối hoặc tách UE Context bằng tay; chạy lại S5 hoặc S6; đổi lần chạy hiện hành |
| Binding | Chạy bind; từng thao tác ghi đè; tạo instance thủ công |
| Chú thích | Viết; chấp nhận hoặc bỏ bản nháp của AI |
| Review | Gửi; trả lại; phê duyệt, kèm `self_approved`; chọn chế độ `raw` kèm lý do |
| Pack | Xuất bản; gỡ; đặt mặc định; đóng gói mang đi |
| Nội dung | Kích hoạt một bản nội dung, `activate_content` |
| Reviewer | Một tài khoản giữ chỗ Reviewer, `claim_reviewer_role`; đổi tài khoản đó, `change_reviewer` |
| Truy cập | Mở một pack `raw`; mở phiên MCP trên một trace |
| Vận hành | Sao lưu dữ liệu, `back_up_data`; đóng một bản sao lưu đã xong, `close_backup`; phục hồi dữ liệu, `restore_data` |

Theo Bảng E5-6, với một pack bất kỳ, chuỗi sự kiện kể lại được toàn bộ lịch sử của nó: trace nào, key nào, ai bind, ai sửa gì, ai duyệt. Trang của pack trong Studio hiện chuỗi đó như một dòng thời gian. Admin có một trang tìm kiếm trên toàn bộ audit, lọc theo người, đối tượng và loại sự kiện. Mục G.1.4 nêu cách audit log được bảo vệ khỏi sửa đổi.

Dùng key trong một job đòi quyền gán key của trace đó.

Tóm lại, Studio dẫn một trace qua sáu bước, mỗi bước là mặt người dùng của một phần pipeline. Nó cho Trace Custodian biết sớm trace đọc được tới đâu, không bao giờ trả lại giá trị key, cho thấy vì sao hệ thống gán hoặc không gán, giữ bản nháp của AI sau một cửa có người gác, và để lại dấu vết cho mọi quyết định. Chương D.3 tiếp theo, theo thứ tự tạo, quay lại nội dung: đặc tả màn hình của 24 biến thể 4G.
