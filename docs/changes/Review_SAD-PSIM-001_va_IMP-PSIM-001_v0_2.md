# Review SAD-PSIM-001 và IMP-PSIM-001: mức sẵn sàng để implement

## Document Control

| Field | Value |
|---|---|
| Document ID | REV-PSIM-001 *(provisional — pending owner approval)* |
| Document Class | Analysis |
| Title | Review SAD-PSIM-001 và IMP-PSIM-001: mức sẵn sàng để implement |
| Short Name | Review kiến trúc và kế hoạch PSIM |
| Version | 0.2 |
| Status | Draft |
| Date | 2026-12-31 |
| Classification | Public |
| Phase | — *(chưa xác định; dự án chưa có mô hình phase)* |
| Abstraction Level | — *(chưa xác định; dự án chưa có khung abstraction level)* |
| Owner | Platform Architect (Hoan) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan) |
| Writing Convention | Tiếng Việt kỹ thuật, câu ngắn; thuật ngữ 3GPP và tên công cụ giữ nguyên tiếng Anh |
| Naming Convention | Bảng và hình mang tiền tố RV; phát hiện mang mã P, K; quyết định mang mã D |
| Revision Method | patch-don't-rewrite |

**Cách đọc bảng.** Khối này theo PROP-FM-001, cùng dạng với SAD-PSIM-001 và IMP-PSIM-001. Document ID là đề xuất, chưa được duyệt. Hai bảng ở phần đầu file không mang số, giống các tài liệu khác của dự án.

## Revision History

Bảng dưới đây ghi các phiên bản của báo cáo này.

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-12-25 | Author Agent (Claude) | Bản nháp đầu — review SAD-PSIM-001 v0.1 và IMP-PSIM-001 v0.1 | Yêu cầu của Owner | — |
| 0.2 | 2026-12-31 | Author Agent (Claude) | Classification là Public, vì repo ở chế độ public; nội dung không đổi | Quyết định CL-1 của SAD-PSIM-001, mở rộng cho tài liệu này | — |

Trạng thái Draft nghĩa là chưa phát hiện hay đề xuất nào dưới đây được chốt. Các điểm chờ duyệt nằm ở Bảng RV-9.

---

## Kết luận

**IMP-PSIM-001 v0.1 chưa đủ để thực hiện trọn phase implement.** Nó đủ để bắt đầu ba work package đầu, R0-01 đến R0-03, sau khi Owner duyệt I-2, I-3, I-4 và vá vài lỗi cấu hình nhỏ. Phần còn lại của R0 cần một bản vá trước khi chạy. R1 và R2 chưa có work package nào.

Ba lý do chính:

- **Phần lớn khối lượng chưa được chia việc.** Chỉ R0 có work package, tức 13,5 trong 75,2 tháng công của sản phẩm lõi, khoảng 18 phần trăm.
- **Plan được viết khi chưa có 50 part của SAD trên đĩa** (IMP mục 1.3). Vì vậy có chỗ plan nói khác SAD, và R0 có chỗ phụ thuộc vòng.
- **SAD còn bốn điểm mở về định danh dữ liệu.** Chúng phải được sửa trước khi viết lược đồ database ở R0-05, vì sửa sau sẽ phải làm lại dữ liệu.

Không phát hiện nào buộc đổi kiến trúc. SAD tách nội dung khỏi bằng chứng rõ ràng, và R0 chọn đúng việc cần thử trước. Mọi phát hiện và cách sửa trong tài liệu này là **Đề xuất, chờ duyệt**; hai tài liệu gốc chưa bị sửa.

## Phạm vi và phương pháp review

Mục này cho biết mỗi kết luận dựa trên điều gì, để người đọc biết chỗ nào chắc và chỗ nào chưa. Review dùng bốn cách: đọc, đối chiếu ID bằng script, chạy thử công cụ, và tra nguồn công khai.

Bảng RV-1 nêu mức đã đọc và đã kiểm. Cách đọc: cột cuối là giới hạn của từng cách.

**Bảng RV-1 – Phạm vi và cách kiểm**

| Cách kiểm | Đã làm | Giới hạn |
| --- | --- | --- |
| Đọc IMP | Đủ 10 part và file khung | Không có |
| Đọc SAD | 36 file đọc đủ; 9 file đọc gần đủ: A05, C04, C11, D01, E01, G02, G03, Z03, Z05; 6 file đọc lướt: A02, E06, F01, F03, F04, F05 | Band F và E.6 thuộc R3 đến R5, nên không đổi kết luận về R0 đến R2 |
| Script đối chiếu | ID của mọi bảng và hình; cú pháp của khối JSON, YAML và của 147 hình Mermaid, tất cả đều đạt | Chỉ bắt được ID thiếu, không chứng minh nội dung đúng |
| Chạy thử công cụ | `mergecap` 4.2.2 trên trace tổng hợp; bước configure của Wireshark 4.6.11 trên Ubuntu 24.04 | Chưa chạy trên trace thật; chưa build xong Wireshark |
| Tra nguồn công khai | Tài liệu Claude Code, Wireshark, PacketRusher | Chưa đối chiếu các bảng bước với TS 23.401 và TS 23.502 |

Theo Bảng RV-1, kết luận về cấu trúc và về sự nhất quán là chắc. Độ đúng của nội dung 3GPP thì chưa được review này xác nhận. Về số file: các mã trông như thiếu (A03, B03, C02, E02, F02, F06 của SAD và Mục 7 của IMP) đều nằm chung trong file đứng trước, nên **không thiếu nội dung**. Mục kế tiếp dùng các bằng chứng này để đánh giá từng release.

## Mức sẵn sàng theo release

Một release sẵn sàng khi Claude Code nhận được một work package, có đầu vào, có phép kiểm, và không phải tự quyết định thiết kế. Mục này áp tiêu chí đó cho từng release.

Hình RV-1 vẽ khối lượng của sản phẩm lõi theo release. Cách đọc: mỗi phần là số tháng công ở Bảng G4-2 của SAD; chỉ phần R0 đã được chia thành work package.

**Hình RV-1 – Tháng công của sản phẩm lõi và phần đã có work package**

```mermaid
pie showData
  title Tháng công của R0 đến R2
  "R0, đã có 15 work package" : 13.5
  "R1, chưa có work package" : 36.1
  "R2, chưa có work package" : 25.6
```

Theo Hình RV-1, 61,7 trong 75,2 tháng công chưa được chia việc. Con số này không có nghĩa là phải chia hết ngay bây giờ. Chia R1 sau khi có số đo của R0 là hợp lý, nhưng plan chưa có bước nào làm việc đó.

Bảng RV-2 nêu mức sẵn sàng. Cách đọc: cột “Còn thiếu” dẫn tới mã phát hiện ở hai mục sau.

**Bảng RV-2 – Mức sẵn sàng của từng phần**

| Phần | Hạng mục WBS | Mức sẵn sàng | Còn thiếu |
| --- | --- | --- | --- |
| R0-01 đến R0-03 | Nằm trong N1 | Sẵn sàng sau khi vá nhỏ | Duyệt I-2, I-3, I-4; P-05, P-13, P-14 |
| R0-04 đến R0-15 | 11, gồm cả N1 | Gần đủ, cần vá trước | P-01 đến P-04, P-06, P-07; K-01 đến K-05 |
| R1 | 18 | Chưa sẵn sàng | P-08 đến P-12; K-06, K-07, K-09 |
| R2 | 13 | Chưa sẵn sàng | P-08, P-10, P-11; K-08 |
| R3 đến R5 | 12 | Chưa cần đánh giá | Chờ duyệt story ở cổng G2, theo X-4 |

Theo Bảng RV-2, việc cần làm ngay là vá R0, không phải viết lại plan. Hai mục sau nêu từng phát hiện, bắt đầu với IMP.

## Phát hiện về Kế hoạch implement

Mục này nêu 16 phát hiện về IMP, xếp theo thời điểm phải sửa. Bảy phát hiện đầu chặn R0, năm phát hiện tiếp theo chặn R1 hoặc R2, bốn phát hiện cuối là nhỏ.

### Phải sửa trong R0

Bảng RV-3 nêu các phát hiện chặn R0. Cách đọc: cột “Bằng chứng” là chỗ kiểm lại được; cột cuối là cách sửa đề xuất.

**Bảng RV-3 – Phát hiện chặn R0**

| Mã | Phát hiện | Bằng chứng | Đề xuất sửa | Trước |
| --- | --- | --- | --- | --- |
| P-01 | R0-08 và R0-09 chờ lẫn nhau. R0-08 chỉ xong khi Message Index khớp `expected`, nhưng Message Record do adapter của R0-09 tạo ra | IMP Bảng 14; SAD C.5 | R0-08 kiểm field thô của tshark và sharkd; phép so Message Index chuyển sang R0-09 | R0-08 |
| P-02 | R0-10 không qua được như thứ tự đã ghi. `psim scenario validate` đòi Spec Entry, `msg_type` của adapter và signature. Spec Entry nằm ở R0-14, adapter ở R0-09, còn signature của 3a không thuộc work package nào | IMP Bảng 14; SAD Bảng D1-8 | Tách R0-10 thành công cụ DSL và nội dung 3a; thêm việc viết signature và Spec Entry của 3a | R0-10 |
| P-03 | R0 thiếu work package cho `apps/api`, `apps/worker`, khung Compose và bản staging, dù N1, Bảng 21, `make up` và `make e2e` đều cần. `STATUS.md` cũng không ai tạo | IMP Bảng 12, 14, 21; SAD Bảng G4-2, dòng N1 | Thêm một work package cho khung chạy; tạo `STATUS.md` ở R0-01 | R0-06 |
| P-04 | Phép đo ở R0-15 thiếu và sai dữ liệu. SAD thêm số đo ở C.5.6 và G.2.3, và đòi đo trên trace của Owner; QR-02 nói về trace 1 GB. R0 chỉ có hai trace 3a rất nhỏ. OP-03 không có trong plan, còn OP-04 chỉ là một dòng ghim bản | IMP Bảng 14; SAD Bảng C4-6, C.5.6, G.2.3, G.5.2 | Thêm một trace lớn, ghép từ lab hoặc trace thật; đo đủ danh sách; thêm việc đóng OP-03 và OP-04 | R0-15 |
| P-05 | Dockerfile của Wireshark không qua được bước configure. Đã chạy thử với 4.6.11: thiếu `libxml2-dev`, rồi thiếu `libspeexdsp-dev`. Có đủ hai gói thì configure đạt | IMP mục 6.1; chạy thử ngày 2026-12-25 | Thêm hai gói; thêm stage chạy; ghi danh sách thư viện vào phép kiểm của `make doctor` | R0-02 |
| P-06 | Quy tắc `trace_id` sai. IMP lấy hash ngay sau khi bắt; SAD lấy hash của `merged.pcapng`, sau khi chỉnh đồng hồ, lọc và gộp | IMP mục 9.4; SAD Bảng B5-3, C.2.2 | Sửa phiếu bàn giao: ghi hash của file gốc, gọi bằng tên khác | R0-04 |
| P-07 | Plan không nói Claude Code lấy spec 3GPP từ đâu. SAD đòi mỗi bước được đối chiếu với một bản spec trong `verification.yaml`. Trong khi đó sandbox không cho ra 3gpp.org hay etsi.org, và `curl` bị cấm | IMP mục 3.6; SAD D.5, D.6.4, G.3 | Thêm một kho spec ngoài repo có ghi phiên bản; nêu ai tải và ai đọc; kèm nguồn ASN.1 và OpenAPI cho C2 | Nội dung 3a |

Theo Bảng RV-3, phần lớn cách sửa là thêm hoặc đổi thứ tự việc. Hình RV-2 vẽ thứ tự sau khi sửa. Cách đọc: mũi tên nghĩa là phải xong trước; ô viền đậm là việc mới hoặc việc được đổi.

**Hình RV-2 – Phụ thuộc của R0 sau khi vá, đề xuất**

```mermaid
flowchart TD
  W01["R0-01 Khởi tạo repo"]
  W02["R0-02 Bản pin và image"]
  W03["R0-03 Kiểm field, OP-03 và OP-04"]:::chg
  W04["R0-04 Trace lab 3a"]
  W05["R0-05 Model và database"]
  W06["R0-06 Khung pipeline"]
  W07["R0-07 Ingest và Probe"]
  W08["R0-08 Dissection, kiểm field thô"]:::chg
  W09["R0-09 Adapter 3a, kiểm Message Index"]:::chg
  W10A["R0-10a Công cụ DSL"]:::chg
  W10B["R0-10b Scenario, signature, Spec Entry 3a"]:::chg
  W11["R0-11 Bind và Evidence Pack"]
  FE["R0-12 đến R0-14 Giao diện"]
  W16["Mới: api, worker, Compose, staging"]:::chg
  W17["Mới: trace lớn để đo"]:::chg
  W15["R0-15 Số đo và nghiệm thu"]:::chg
  G0{"Cổng G0, Owner duyệt"}
  W01 --> W02
  W02 --> W03
  W01 --> W05
  W05 --> W06
  W05 --> W10A
  W06 --> W07
  W04 --> W07
  W06 --> W16
  W07 --> W08
  W08 --> W09
  W03 --> W09
  W09 --> W10B
  W10A --> W10B
  W10A --> FE
  W10B --> W11
  W11 --> FE
  FE --> W15
  W16 --> W15
  W17 --> W15
  W15 --> G0
  classDef chg stroke-width:3px
```

Theo Hình RV-2, không còn vòng phụ thuộc, và công cụ DSL vẫn làm song song được với pipeline. R0-12 và R0-13 bắt đầu được ngay sau R0-10a; chỉ popup ở R0-14 phải chờ pack. Nên cho renderer vẽ thử thêm một màn hình handover dài, vì SAD chương E.3 nói thuật toán layout cần được thử sớm với loại màn hình đó, còn 3a thì ngắn.

### Phải sửa trước R1 hoặc R2

Bảng RV-4 nêu các phát hiện không chặn R0, nhưng cần được đóng ở cổng G0 hoặc sớm hơn. Cách đọc như Bảng RV-3.

**Bảng RV-4 – Phát hiện chặn R1 và R2**

| Mã | Phát hiện | Bằng chứng | Đề xuất sửa |
| --- | --- | --- | --- |
| P-08 | R1 có 18 hạng mục và R2 có 13 hạng mục, nhưng không hạng mục nào có work package hay điều kiện xong. Skill `/work-package` vì vậy không có gì để đọc. Plan cũng không có bước “chia R1” | IMP mục 5.4, 5.5, 3.7 | Thêm việc “viết work package của R1” ngay trước G0 và “của R2” ngay trước G1 |
| P-09 | R1 phải xuất bản pack, nhưng chức năng review hai người (E16) nằm ở R2. SAD cấm xuất bản khi chưa có người duyệt | SAD Bảng G3-8, dòng R1; Bảng G4-2, dòng E16; C.8.5 | Kéo phần duyệt tối thiểu của E16 về R1 |
| P-10 | Plan giả định một người làm, còn SAD đòi người duyệt khác người chuẩn bị. PD-08 cho phép tắt luật này, nhưng plan không nhắc | IMP GD-1; SAD G.1.2, D.6.1, PD-08 | Owner chọn: mời một người duyệt 3GPP, hoặc tắt luật và ghi tự duyệt vào audit |
| P-11 | R1 lên production lần đầu, có thể có trace thật, trong khi công cụ sao lưu và phục hồi (N4) thuộc R2 | IMP Bảng 21; SAD Bảng G4-2, PD-12 | Đưa sao lưu tối thiểu vào R1, hoặc giữ R1 ở staging |
| P-12 | Lịch quyết định thiếu nhiều mốc. IMP chỉ nêu mã PD-01, PD-02, OW-01. SAD đòi PD-04, PD-06, PD-12 và hạ tầng OW-07 trước khi R0 kết thúc. Việc của OW-04 và OW-08 đã có ở Bảng 28, nhưng không gắn mã. Hình 8 cũng thiếu mũi tên từ golden trace tới Detect | IMP Bảng 28, Hình 8; SAD Hình G5-2, Bảng G4-3, Hình G4-3 | Thêm một bảng mốc cho mọi PD và OW của R0 đến R2; nối C5 với E10 |

Theo Bảng RV-4, P-08 là lỗ hổng lớn nhất, còn P-09 và P-11 bắt nguồn từ chính WBS của SAD. Chúng nên được sửa ở cả hai tài liệu.

### Sửa nhỏ

Bảng RV-5 gom các điểm sửa nhanh. Cách đọc: mỗi dòng là một lần sửa ngắn trong đúng mục đã nêu.

**Bảng RV-5 – Điểm sửa nhỏ của IMP**

| Mã | Điểm | Đề xuất sửa |
| --- | --- | --- |
| P-13 | Cấu hình Claude Code ở mục 3.6 và 3.7. Luật `Read(./.env.*)` chặn cả `.env.example`. Mô tả hook `Stop` không nêu việc kiểm `stop_hook_active`, nên hook có thể chặn nhiều lần liên tiếp; Claude Code chỉ bỏ qua nó sau tám lần. Câu “mô tả của skill luôn được nạp” không đúng với skill có `disable-model-invocation: true` | Thêm `Read(!.env.example)` sau luật đó; cho hook thoát sớm khi `stop_hook_active` là true; sửa câu văn |
| P-14 | I-5 ghim dòng Wireshark 4.6. Bản 5.0 đã ra ngày 2026-12-02, và 4.6 hiện chỉ còn nhận bản vá bảo mật và lỗi | Ghim 4.6.11 cho R0; chạy `field-check` thêm trên 5.0.1; chọn dòng ở G0 |
| P-15 | I-9 hỏi `psim mcp` chạy ở container nào, vì cho rằng SAD mâu thuẫn. SAD nhất quán: `api`, ở Hình B4-3, Hình G2-1, Bảng B3-2 và E.7 | Đóng I-9 với giá trị `api` |
| P-16 | Profile Wireshark đặt ở `deploy/`, còn C.4.1 của SAD đặt ở `content/adapters/`. Bản thân SAD cũng có chỗ ghi `deploy/` | Chọn `content/`, vì profile đi cùng adapter |

Theo Bảng RV-5, không điểm nào khó, nhưng P-13 và P-14 chạm vào hai work package đầu tiên. Mục sau chuyển sang SAD, nơi có vài điểm phải chốt trước khi viết database.

## Phát hiện về Giải pháp kiến trúc

SAD đủ chi tiết để làm nền cho implement. Mục này nêu mười phát hiện; năm phát hiện đầu nói về định danh và lược đồ, là thứ mà mọi stage dùng chung và khó sửa về sau.

### Định danh và lược đồ

Hình RV-3 vẽ lỗi quan trọng nhất trong nhóm này. Cách đọc: đi từ trên xuống; hai lần chạy Detect với hai bộ signature ghi vào cùng một chỗ.

**Hình RV-3 – Chạy lại Detect làm binding đã duyệt trỏ sai**

```mermaid
flowchart TD
  M["Một Decode Manifest"]
  D1["Detect lần 1, signature bản cũ"]
  D2["Detect lần 2, signature bản mới"]
  S[("Cùng thư mục, cùng khoá manifest_id và instance_id")]
  B["Binding đã duyệt, trỏ tới pi-3"]
  Q{"pi-3 còn là procedure cũ không?"}
  OK["Còn: binding đúng"]
  NG["Không: binding trỏ sai mà không có cảnh báo"]
  M --> D1
  M --> D2
  D1 -->|"ghi pi-1 đến pi-9"| S
  D2 -->|"ghi đè, đánh số lại"| S
  S --> Q
  B --> Q
  Q -->|"Có"| OK
  Q -->|"Không"| NG
```

Theo Hình RV-3, mục C.7.7 hứa rằng bộ signature mới tạo ra tập instance mới, và binding cũ vẫn trỏ tới instance cũ. Khoá của bảng và tên thư mục hiện tại không giữ được lời hứa đó. Bảng RV-6 nêu lỗi này cùng bốn điểm liên quan.

**Bảng RV-6 – Phát hiện về định danh và lược đồ**

| Mã | Phát hiện | Bằng chứng | Đề xuất sửa | Trước |
| --- | --- | --- | --- | --- |
| K-01 | `instance_id` và mã UE chỉ duy nhất trong một Decode Manifest, nhưng API, đường dẫn Studio, bảng `binding` và tool MCP dùng chúng một mình | Bảng C7-8, B.5.5, Bảng E1-2, E.7 | Đưa `manifest_id` vào mã, hoặc vào mọi khoá và đường dẫn | R0-05 |
| K-02 | Chạy lại Detect ghi đè kết quả cũ, như Hình RV-3 | C.7.7, B.5.5 | Thêm `detection_rev` vào khoá và vào tên thư mục | R0-05 |
| K-03 | `manifest_id` là hash của một file chứa chính nó, `created_at`, và các số đếm chỉ có ở stage S5. `adapter_rev` chưa có định nghĩa; ví dụ trông như mã commit, nên mọi commit nội dung sẽ buộc Index lại | Bảng B5-3, C.1.4, Z.2.2 | Chỉ hash các trường đầu vào; tách phần kết quả ra file khác; `adapter_rev` là hash của thư mục adapter | R0-06 |
| K-04 | `trace_id` đổi theo máy. Đã thử: `mergecap` ghi phiên bản kernel và phiên bản của nó vào đầu file, nên cùng file nguồn cho hash khác nhau khi hai giá trị đó khác nhau | Bảng B5-3, C.2.2; chạy thử với 4.2.2 | Hash trên nội dung gói, hoặc chuẩn hoá phần đầu file trước khi hash | R0-07 |
| K-05 | Thiếu lược đồ cho signature, adapter, lifeline, topology, story, state, `verification.yaml` và Topology Map. Cú pháp `start` của signature được viết theo hai cách. Ví dụ `gtpv2/modify-bearer-request` ở B5-3 trái với mẫu của Z.2.6 | Z.2, C.7.1, Z.3.1, Z.3.2 | Viết các lược đồ này ở R0-05 và R0-10a; chọn một cú pháp | R0-10 |

Theo Bảng RV-6, K-01 đến K-04 nên thành bốn ADR, được duyệt trước R0-05. Với K-04, tôi chưa thử trên hai máy khác nhau; kết luận dựa trên các chuỗi nhìn thấy trong file đầu ra.

### Nội dung và bằng chứng

Bảng RV-7 nêu năm phát hiện còn lại. Cách đọc: các dòng này không chặn R0, nhưng quyết định chất lượng của R1 và R2.

**Bảng RV-7 – Phát hiện về nội dung và bằng chứng**

| Mã | Phát hiện | Đề xuất sửa |
| --- | --- | --- |
| K-06 | Các bảng bước ở D.3 và D.4 viết theo hiểu biết, chưa đối chiếu với TS 23.401 và TS 23.502. SAD tự nói điều này ở đầu D.3, D.4 và ở OP-08; phần RRC_INACTIVE kém chắc nhất | Coi các bảng là bản nháp; đối chiếu từng biến thể trước khi duyệt |
| K-07 | FR-20 đòi công thức lab cho mọi biến thể. Z.4 chỉ có 17 công thức cho 53 biến thể, và chưa công thức nào được chạy | Sửa FR-20 thành “mọi biến thể lab làm được”, hoặc bổ sung công thức |
| K-08 | Mọi câu “Đã kiểm” dựa trên tshark 4.2.2 và trace tổng hợp. Giải mã NAS bằng key chưa từng chạy, vì CryptoMobile không cài được | Làm OP-02 ở R0-03; thử build CryptoMobile ngay ở R0, đừng chờ R2 |
| K-09 | Story nhảy trạng thái. Theo D.2.2, case 4 kết thúc ở connected nhưng case 5 bắt đầu ở idle; tương tự giữa case 6 và 7, giữa 8 và 9. Đường X2 giữa eNB-3 và eNB-4 mà 8b cần cũng không có trên bản đồ | Thêm bước chuyển hoặc lời kể nối; thêm đường X2 và Xn |
| K-10 | Lỗi nhỏ: step của scenario không cấm trường lạ, nên gõ sai vẫn qua; E.4.6 ghi bốn lý do NO_PACKET còn bảng có năm; `NasCodec` không có trong 13 port; ba tham chiếu trỏ tới bảng và hình của tài liệu không có trong thư mục dự án (Bảng B-2, Bảng M-1, Hình M-2) | Sửa trong một lần vá |

Theo Bảng RV-7, rủi ro lớn nhất là K-06: một scenario sai spec vẫn qua mọi phép thử tự động. Chỉ một người hiểu 3GPP, có spec trong tay, chặn được nó. Vì vậy K-06 gắn với P-07 và P-10.

## Điểm mạnh nên giữ

Các bản vá không nên làm mất những phần đang tốt. Dưới đây là năm phần mà review thấy chắc, ở cả hai tài liệu:

- **Tách nội dung khỏi bằng chứng.** Một biến thể vẽ và duyệt được khi chưa có trace; trace đến chậm không giữ cả release lại.
- **Trung thực về bằng chứng.** Bốn trạng thái binding, và lý do cụ thể khi không có gói.
- **R0 thử đúng chỗ rủi ro.** Một biến thể nhỏ đi hết chín stage trước khi đầu tư vào phần lớn.
- **Ranh giới rõ.** `nas-decipher` chạy như tiến trình riêng vì GPL; trace thật có ba lớp chặn để không tới model cloud.
- **Phép kiểm khó gian lận.** `expected/` của golden trace được hook bảo vệ, và mỗi work package có một lệnh cho kết quả đạt hoặc không đạt.

Các con số chính cũng khớp khi tính lại: 53 biến thể, 80 màn hình, 26 signature, 54 hạng mục WBS và 99,6 tháng công. Vì vậy đề xuất ở mục sau là vá từng chỗ, không viết lại.

## Đề xuất vá và thứ tự làm

Mục này xếp các bản vá theo thứ tự ít phải chờ nhất. Mục tiêu là R0-01 bắt đầu được ngay, trong khi SAD và IMP được vá song song.

Hình RV-4 vẽ thứ tự đó. Cách đọc: đi từ trên xuống; hình thoi là chỗ Owner quyết định.

**Hình RV-4 – Từ hiện trạng tới lúc bắt đầu R1**

```mermaid
flowchart TD
  A{"Owner duyệt danh sách ở Bảng RV-9?"}
  B["Chạy R0-01 đến R0-03, kèm P-05, P-13, P-14"]
  C["Vá SAD lên 0.2: K-01 đến K-05"]
  D["Vá IMP lên 0.2: đối chiếu với 50 part, P-01 đến P-07"]
  E["Chạy R0-04 đến R0-15 và các việc mới"]
  F["Viết work package của R1"]
  G{"Cổng G0: số đo đạt, work package R1 được duyệt?"}
  H["Bắt đầu R1"]
  I["Sửa mục tiêu hoặc thiết kế"]
  A -->|"Duyệt"| B
  A -->|"Duyệt"| C
  C --> D
  B --> E
  D --> E
  E --> F
  F --> G
  G -->|"Có"| H
  G -->|"Không"| I
  I --> E
```

Theo Hình RV-4, SAD được vá trước IMP, vì work package phải trỏ tới định danh và lược đồ đã sửa. Bảng RV-8 nêu nội dung của từng bản vá. Cách đọc: cột “Xong khi” là phép kiểm của chính bản vá đó.

**Bảng RV-8 – Ba bản vá đề xuất**

| Bản vá | Nội dung | Xong khi |
| --- | --- | --- |
| SAD 0.2 | K-01 đến K-05 thành ADR và lược đồ; sửa WBS cho P-09 và P-11; gom K-07, K-09, K-10 | Lược đồ mới kiểm được các ví dụ của SAD; không còn ID lệch giữa B.5, C.7, E.7 và Z.2 |
| IMP 0.2 | Đối chiếu từng mục với part của SAD; P-01 đến P-07; bảng mốc PD và OW; các điểm nhỏ P-13 đến P-16 | Mỗi việc của R0 có mã, đầu vào, phép kiểm; hình phụ thuộc không có vòng |
| IMP 0.3 | Work package của R1, viết bằng số đo thật của R0 | Cả 18 hạng mục R1 có work package; mỗi work package vừa một phiên |

Theo Bảng RV-8, hai bản vá đầu là đủ để R0 chạy trọn. Bản thứ ba nên chờ số đo của R0, vì số phiên và số lần làm lại thật sẽ cho biết một work package nên lớn cỡ nào.

## Quyết định cần duyệt

Theo kỷ luật propose-then-lock, chưa nội dung nào ở trên được coi là chốt. Mục này gom các điểm cần Owner trả lời, để duyệt được trong một lần.

Bảng RV-9 nêu bảy quyết định. Cách đọc: nếu đồng ý với cột “Đề xuất”, chỉ cần trả lời mã.

**Bảng RV-9 – Quyết định chờ Owner**

| Mã | Câu hỏi | Đề xuất | Cần trước |
| --- | --- | --- | --- |
| D-1 | Duyệt I-2, I-3, I-4 của IMP để bắt đầu R0-01? | Duyệt cả ba | R0-01 |
| D-2 | Cho vá SAD lên 0.2 với K-01 đến K-05? | Có | R0-05 |
| D-3 | Cho vá IMP lên 0.2 với P-01 đến P-07 và các điểm nhỏ? | Có, sau SAD 0.2 | R0-04 |
| D-4 | Ghim Wireshark dòng nào? | 4.6.11 cho R0; xét 5.0 ở G0 | R0-02 |
| D-5 | Ai duyệt nội dung 3GPP và duyệt pack? | Mời một người thứ hai; nếu không có, tắt luật hai người và ghi rõ | G0 |
| D-6 | R1 lên production hay ở staging? | Production, kèm sao lưu tối thiểu ở R1 | G0 |
| D-7 | Chấp nhận viết work package của R1 vào cuối R0? | Có | Cuối R0 |

Theo Bảng RV-9, chỉ D-1 và D-4 chặn việc bắt đầu. D-5 nặng nhất về lâu dài, vì nó quyết định nội dung có đáng tin hay không.

## Nguồn và giới hạn

Mục này liệt kê nguồn bên ngoài của các phát hiện, để kiểm lại được. Bảng RV-10 nối mỗi nguồn với phát hiện dùng nó. Các trang được mở ngày 2026-12-25.

**Bảng RV-10 – Nguồn bên ngoài**

| Nguồn | Điều được xác nhận | Dùng ở |
| --- | --- | --- |
| [CMakeLists.txt của Wireshark 4.6.11](https://gitlab.com/wireshark/wireshark/-/raw/v4.6.11/CMakeLists.txt) | LibXml2 là bắt buộc; SpeexDSP là bắt buộc khi build sharkd | P-05 |
| [Tin phát hành Wireshark 4.6.11](https://lists.wireshark.org/archives/wireshark-announce/202612/msg00002.html) | Bản vá mới nhất của dòng 4.6, ngày 2026-12-16 | P-14 |
| [endoflife.date về Wireshark](https://endoflife.date/wireshark) | Dòng 5.0 ra ngày 2026-12-02; dòng 4.6 hết giai đoạn hỗ trợ chính cùng ngày | P-14 |
| [Hướng dẫn hook của Claude Code](https://code.claude.com/docs/en/hooks-guide) | Hook Stop bị bỏ qua sau tám lần chặn liên tiếp; cần kiểm `stop_hook_active` | P-13 |
| [Tài liệu quyền của Claude Code](https://code.claude.com/docs/en/permissions) | Luật Read theo cú pháp gitignore; dùng dấu chấm than để loại trừ | P-13 |
| [Tài liệu skill của Claude Code](https://code.claude.com/docs/en/skills) | Skill có `disable-model-invocation: true` không nạp mô tả vào ngữ cảnh | P-13 |
| [README của PacketRusher](https://github.com/hewlettpackard/packetrusher) | Có Xn handover, N2 handover và Service Request; I-13 của IMP là hợp lý | Bảng 24 của IMP |

Theo Bảng RV-10, các nguồn chỉ chống đỡ phần công cụ. Còn ba điều review này chưa làm: đối chiếu bảng bước với spec 3GPP, chạy thử trên trace thật, và build trọn image Wireshark. Hai điều đầu cần spec và trace của Owner; điều thứ ba thuộc R0-02.
