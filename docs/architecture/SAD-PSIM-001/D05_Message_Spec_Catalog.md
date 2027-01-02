# Giải pháp kiến trúc chi tiết — Message Spec Catalog

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Message Spec Catalog |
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
| Part | 29 of 50 |
| Sections In This Part | §D.5.1 đến §D.5.8 |
| Depends On | D01, C04 |
| Creation Order | 22 of 50 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của part | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Không đổi nội dung; đồng bộ phiên bản với cả bộ, theo PROP-FM-001 §7.4 | D-2 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản khi phê duyệt; nội dung part này không đổi | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | QD-1 đến QD-13 | Platform Architect (Hoan) |
| 1.2 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.3 | 2026-12-28 | Author Agent (Claude) | Mục D.5.6: trong R0, Spec Entry được viết bằng tay | ADR-PSIM-005 | Platform Architect (Hoan) |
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
| 1.14 | 2026-12-28 | Author Agent (Claude) | Bảng D5-6: khoá ghép `attrs.ie_type`; đầu khoá của RRC | ADR-PSIM-013 | Platform Architect (Hoan) |
| 1.15 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-014 | Platform Architect (Hoan) |
| 1.16 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-015 | Platform Architect (Hoan) |
| 1.17 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.18 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Cổng G0 | Platform Architect (Hoan) |
| 1.19 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | K-07, K-09, K-10 | Platform Architect (Hoan) |
| 1.20 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-016, 017, 019, 020, 024, 025 | Platform Architect (Hoan) |
| 1.21 | 2026-12-30 | Author Agent (Claude) | Bộ sinh Spec Entry từ ASN.1, OpenAPI và bảng của spec; file ghi đè và cờ `reviewed` | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | Mục D.5.8: tuỳ chọn của gói mang đi bỏ mọi IE khỏi các Spec Entry | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | Mục D.5.7: khoá ghép của NAS, `match-rules.yaml`, chọn entry theo chiều, ghép lại khi S8 chạy lại; ngoại lệ của cảnh báo | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## D.5 Message Spec Catalog

Chương này mô tả Message Spec Catalog: tập dữ liệu nói mỗi loại message có cấu trúc thế nào theo spec của 3GPP. Nó là nguồn của tab thứ ba trong popup. Anh đã chốt ở Q4 rằng popup hiện ba thứ: cây IE đã giải mã, hex, và cấu trúc theo spec.

Chương thực thi quyết định AD-10: catalog được sinh từ nguồn của 3GPP, không viết tay, và tách khỏi dissector của Wireshark. Hai thứ này trả lời hai câu hỏi khác nhau. Wireshark nói message này chứa gì. Catalog nói một message loại này được phép chứa gì.

Chương có tám mục. Mục đầu nêu mục tiêu. Bốn mục tiếp nêu bốn loại nguồn, vì mỗi họ giao thức mô tả message theo một cách. Mục thứ sáu nêu pipeline sinh. Mục thứ bảy nêu cách ghép IE của spec với node của cây giải mã. Mục cuối nêu release làm chuẩn và vấn đề bản quyền, là điểm cần Anh quyết định.

Về phương pháp: phần nói về pycrate được **Đã kiểm** bằng cách chạy pycrate 0.8.1 trong môi trường soạn thảo. Phần nói về kho OpenAPI và về bản quyền của 3GPP dựa trên các trang công khai của 3GPP, có dẫn link. Phần còn lại là thiết kế. Tôi chưa chạy bộ sinh nào trên file spec thật.

### D.5.1 Mục tiêu: tab cấu trúc theo spec

Mục này nêu tab Spec dùng để làm gì, và từ đó catalog phải chứa gì.

Tab Spec phục vụ ba việc mà cây giải mã không làm được. Bảng D5-1 nêu chúng. Cách đọc: cột "Cần từ catalog" là dữ liệu tối thiểu cho việc đó.

**Bảng D5-1 – Ba việc của tab Spec**

| Việc | Ví dụ | Cần từ catalog |
|---|---|---|
| Học cấu trúc khi không có gói | Bước RRC Connection Release luôn là NO_PACKET; người xem vẫn muốn biết message có gì | Danh sách IE, kèm bắt buộc hay tuỳ chọn |
| Thấy cái vắng mặt | Một IE tuỳ chọn không có trong message này; cây giải mã không hiện nó | Danh sách đầy đủ, để so với cái có mặt |
| Truy về spec | Người xem muốn đọc định nghĩa của một IE | Số tài liệu và clause của message và của từng IE |

Theo Bảng D5-1, catalog là một danh sách có cấu trúc, không phải một bộ giải mã. Nó không cần biết cách đọc byte. Nhờ vậy nó nhỏ, sinh được từ nguồn, và không lệ thuộc Wireshark.

Catalog gồm các Spec Entry, mỗi entry cho một loại message. Khoá của entry trùng với `msg_type` ở mục C.5.1, ví dụ `s1ap.UEContextReleaseRequest`. Một step của scenario trỏ tới entry qua trường `spec`, theo Bảng D1-7. Lược đồ của entry nằm ở Phụ lục Z.2.6.

Hình D5-1 vẽ đường đi từ nguồn tới tab Spec. Cách đọc: đi từ trái sang phải; bốn nhánh bên trái là bốn loại nguồn của các mục D.5.2 đến D.5.5.

**Hình D5-1 – Từ nguồn của 3GPP tới tab Spec**

```mermaid
flowchart LR
  N["Bảng nội dung message<br/>của NAS"]
  A["Module ASN.1<br/>của S1AP, NGAP, X2AP, XnAP, RRC"]
  O["File OpenAPI<br/>của SBI"]
  T["Bảng IE của GTPv2-C và PFCP<br/>định nghĩa command của Diameter"]
  G["Bốn bộ sinh"]
  OV["File ghi đè do Content Author soạn"]
  SE["Spec Entry"]
  V["Kiểm lược đồ và so với bản trước"]
  P[("spec/REV trong static publish")]
  TAB["Tab Spec của popup"]
  N --> G
  A --> G
  O --> G
  T --> G
  G --> SE
  OV --> SE
  SE --> V
  V --> P
  P --> TAB
```

Theo Hình D5-1, có một lớp ghi đè do người soạn. Bộ sinh lấy được cấu trúc, nhưng không lấy được mọi thứ một người xem cần: tên dễ đọc, hoặc cấu trúc bên trong của một IE quan trọng. Lớp ghi đè thêm các thứ đó mà không sửa đầu ra của bộ sinh.

Về khối lượng: 53 biến thể dùng một số loại message có hạn. Bảng Z1-8 và Bảng Z1-14 đã liệt kê các mã cần thiết. Ước lượng của tôi là khoảng 250 Spec Entry cho pack lõi: khoảng 60 của NAS, 90 của các giao thức ASN.1, 50 của GTPv2-C, PFCP và Diameter, và 50 của SBI. Con số này là ước lượng thô, sẽ được thay bằng số đếm thật khi Phụ lục Z.3 chốt danh sách message.

### D.5.2 Nguồn cho NAS: TS 24.301 và TS 24.501

NAS là giao thức mà người học 3GPP đọc nhiều nhất, và cũng là giao thức khó lấy cấu trúc bằng máy nhất. Mục này nêu nguồn và cách lấy.

Spec của NAS mô tả mỗi message bằng một bảng. Mỗi dòng của bảng là một IE, với các cột: IEI, tên, kiểu kèm tham chiếu, presence, format và độ dài. Đây chính là dữ liệu mà Spec Entry cần. Khó khăn là bảng nằm trong file văn bản của spec, không có dạng máy đọc chính thức.

Có ba cách lấy. Bảng D5-2 so sánh. Cách đọc: cột "Vai trò đề xuất" là cách tôi đề nghị dùng từng nguồn.

**Bảng D5-2 – Ba cách lấy cấu trúc message của NAS**

| Cách | Ưu điểm | Nhược điểm | Vai trò đề xuất |
|---|---|---|---|
| Đọc bảng từ file văn bản của spec, đúng release làm chuẩn | Là nguồn gốc; có đủ cột; có số clause | Phải viết bộ đọc bảng; định dạng bảng có ngoại lệ | Nguồn chính |
| Lấy từ định nghĩa message của pycrate | Có sẵn ở dạng máy đọc; pycrate đã là third party của dự án | Không có số clause; không phân biệt tuỳ chọn với có điều kiện; release do pycrate quyết định | Đối chiếu |
| Soạn tay | Kiểm soát hoàn toàn | Chậm; dễ sai; khó cập nhật | Chỉ cho phần ghi đè |

Theo Bảng D5-2, hai nguồn đầu được dùng cùng nhau. Bộ sinh đọc bảng của spec, rồi so IEI, format, độ dài cố định và thứ tự các IE bắt buộc với pycrate. Mọi chỗ khác nhau được ghi vào một báo cáo. Chỗ khác nhau có thể là lỗi của bộ đọc bảng, hoặc là khác biệt thật về release; cả hai đều đáng biết.

**Đã kiểm** khả năng của pycrate 0.8.1 với Attach Request. Định nghĩa của nó liệt kê các IE theo thứ tự, mỗi IE có một lớp format và một cờ tuỳ chọn. Sáu IE đầu, trong đó có EPS attach type, EPS mobile identity, UE network capability và ESM message container, là bắt buộc. Các IE sau, bắt đầu từ Old P-TMSI signature, là tuỳ chọn. Tên lớp format, ví dụ `Type1V`, `Type4LV`, `Type6LVE`, `Type3TV` và `Type4TLV`, ứng với cột format của spec.

**Độ sâu.** Bảng của message chỉ cho mức IE. Cấu trúc bên trong của một IE, ví dụ các trường của EPS mobile identity, được spec vẽ bằng hình bố trí bit; hình không đọc được bằng máy. Vì vậy catalog có hai mức cho NAS:

- Mức IE được sinh tự động cho mọi message. Khi clause của một IE có bảng nội dung riêng, các dòng của bảng đó là con của IE.
- Mức trường con chỉ có cho các IE xuất hiện trong `key_ies` của một step, và do Content Author soạn trong file ghi đè.

Cách chia này đặt công soạn tay vào đúng chỗ người xem nhìn. Một IE không được step nào nhắc tới vẫn có tên, presence và clause; người xem theo clause để đọc phần còn lại trong spec.

Message session management lồng trong message mobility management có entry riêng, theo đúng cách Message Index tách chúng ở Bảng C4-4.

Detach request và Detach accept của EPS có một bảng cho mỗi bên bắt đầu detach. Mỗi bảng là một entry, với đuôi `.UEOriginating` hoặc `.UETerminated` sau tên message.

### D.5.3 Nguồn cho giao thức ASN.1: S1AP, NGAP, X2AP, XnAP, RRC

Với các giao thức này, nguồn máy đọc có sẵn: module ASN.1 là một phần của chính spec. Mục này nêu cách biến module thành Spec Entry.

Các giao thức S1AP, NGAP, X2AP và XnAP có cùng kiểu định nghĩa. Mỗi message là một danh sách IE; mỗi IE có một mã, một mức criticality, một presence và một kiểu. Bộ sinh biên dịch module, rồi đi qua danh sách IE của từng message.

**Đã kiểm** cách này với pycrate 0.8.1, là thư viện có sẵn các module đã biên dịch. Với UE Context Release Request của S1AP, pycrate trả về năm IE. Bảng D5-3 ghi kết quả. Cách đọc: đây là đầu ra thật của một đoạn mã ngắn, không phải chép từ spec.

**Bảng D5-3 – IE của S1AP UE Context Release Request, lấy từ module ASN.1 qua pycrate**

| Mã IE | Criticality | Presence | Kiểu |
|---|---|---|---|
| 0 | reject | mandatory | MME-UE-S1AP-ID |
| 8 | reject | mandatory | ENB-UE-S1AP-ID |
| 2 | ignore | mandatory | Cause |
| 164 | reject | optional | GWContextReleaseIndication |
| 264 | ignore | optional | SecondaryRATDataUsageReportList |

Theo Bảng D5-3, bốn cột này ứng trực tiếp với các trường `attrs.ie_id`, `attrs.criticality`, `presence` và `type` của Spec Entry. Ví dụ ở Phụ lục Z.2.6 dùng ba dòng đầu. Bộ sinh cho các giao thức ASN.1 vì vậy là bộ sinh đơn giản nhất trong bốn bộ.

Sáu điểm cần quyết định khi sinh:

- **Phiên bản của module.** pycrate mang theo module của một phiên bản spec do nó chọn. Catalog cần module của release làm chuẩn. Bộ sinh vì vậy lấy module từ file spec của đúng phiên bản, và dùng trình biên dịch ASN.1 của pycrate để biên dịch. Module có sẵn trong pycrate chỉ dùng để thử bộ sinh.
- **Độ sâu.** Một kiểu ASN.1 có thể lồng nhiều tầng. Bộ sinh mở kiểu của mỗi IE tới ba tầng, và dừng ở kiểu nguyên thuỷ. Kiểu lặp lại được mở ở mỗi nơi dùng nó.
- **Transparent container.** Một số IE chứa message của giao thức khác, ví dụ RRC container trong message handover. Entry của message ngoài chỉ ghi tên của container và trỏ tới entry của giao thức trong. `containers` trong file danh sách message ghi kiểu nào chứa message của giao thức nào; `attrs.contains` của IE mang tên giao thức đó.
- **Phần mở rộng.** IE trong phần mở rộng là con của `iE-Extensions`. Phần mở rộng rỗng và chỗ dự phòng được bỏ. Khi module ghi nội dung của một OCTET STRING, `attrs.contains` mang tên kiểu của nội dung.
- **CHOICE.** Mỗi nhánh có presence `C`, và `condition` nêu tên của CHOICE.
- **Clause.** Module không có số clause. Bộ sinh lấy clause, tên dễ đọc và chiều gửi từ heading của file Word cùng phiên bản. Khi không có đúng một heading khớp, trường đó để trống.

**RRC.** Message RRC đi trên giao diện vô tuyến, và các bước RRC của scenario có `observable: false`, theo Bảng D1-5. Chính vì chúng luôn ở trạng thái NO_PACKET, tab Spec là nội dung duy nhất của popup cho các bước đó. Catalog vì vậy có entry cho các message RRC mà scenario nhắc tới, sinh từ module ASN.1 của TS 36.331 và TS 38.331. Message RRC có cấu trúc khác: chúng không phải danh sách IE có mã, mà là một cây kiểu lồng nhau. Bộ sinh ghi chúng thành cây `children`, với `presence` lấy từ từ khoá tuỳ chọn của ASN.1.

### D.5.4 Nguồn cho SBI: OpenAPI của 3GPP

Message của SBI là JSON trên HTTP/2. 3GPP mô tả chúng bằng OpenAPI. Mục này nêu nguồn và cách dùng.

3GPP chọn OpenAPI phiên bản 3 làm ngôn ngữ mô tả API của kiến trúc dịch vụ. Phần mô tả được tách từ phụ lục của các spec thành các file YAML đứng riêng, đặt tên theo số TS và tên API, và lưu trong một kho chung trên 3GPP Forge, với một nhánh ổn định cho mỗi release. Nguồn: [bài giới thiệu của 3GPP về OpenAPI](https://www.3gpp.org/news-events/partner-news/openapis-for-the-service-based-architecture). Kho đó là [5G_APIs](https://forge.3gpp.org/rep/all/5G_APIs/-/branches), và có nhánh cho Release 19.

Đây là nguồn tốt nhất trong bốn loại: máy đọc được, chính thức, và có nhánh theo release. Bộ sinh làm bốn việc với mỗi file:

1. **Liệt kê operation.** Mỗi cặp path và method là một operation. Danh sách này cũng là đầu vào của bảng đặt tên service operation ở mục C.5.4; hai thứ dùng chung một lần đọc file.
2. **Giải tham chiếu.** Lược đồ của body thường trỏ sang file khác, nhất là file kiểu dữ liệu chung. Bộ sinh theo mọi tham chiếu cho tới khi gặp kiểu nguyên thuỷ.
3. **Dựng cây thuộc tính.** Mỗi thuộc tính của lược đồ thành một IE của entry: tên, kiểu JSON, và presence lấy từ danh sách `required`. Các từ khoá kết hợp lược đồ được trải ra thành các nhánh. Có trong `required` là `M`, còn lại là `O`. Thuộc tính chỉ bắt buộc ở một dạng của object là `C`. OpenAPI không phân biệt được tuỳ chọn với có điều kiện.
4. **Xử lý multipart.** Thuộc tính của phần JSON nằm ở mức đầu của entry; mỗi phần nhị phân là một IE. Tham số của path và query, và header của response, là IE có `attrs.in`. Phần nhị phân trỏ tới entry của NAS hoặc NGAP tương ứng.

Notification lấy từ `callbacks` của operation đã nhận địa chỉ. Tên của nó do Content Author gán, ở `content/spec-catalog/generators/openapi.yaml`.

Mỗi operation cho ít nhất hai entry: một cho request, một cho response thành công. Response lỗi dùng chung một entry, vì 3GPP dùng một kiểu chung để báo lỗi. Khoá của nó là `sbi.ProblemDetails`. Khoá của các entry khác theo cách đặt tên ở mục C.5.3, ví dụ `sbi.Nsmf_PDUSession_CreateSMContext` và `sbi.Nsmf_PDUSession_CreateSMContext.response`.

Khi một tên có nhiều path, entry có một nhánh cho mỗi path. Một nhánh là một IE có presence `C` và `attrs.branch`; nó không phải một tầng của JSON. Các nhánh của `oneOf` và `anyOf` cũng vậy.

Hai giới hạn:

- **Tên service operation không có trong OpenAPI.** File chỉ có path, method và một mã operation nội bộ. Tên theo cách gọi của spec stage 2 do Content Author gán, như mục C.5.4 đã nêu.
- **Lời mô tả không được chép.** File OpenAPI có trường mô tả cho nhiều thuộc tính. Bộ sinh không đưa các trường đó vào entry, theo mục D.5.8. Entry chỉ có tên, kiểu và presence.

Cây thuộc tính của một message SBI có thể rất sâu. Bộ sinh mở tới ba tầng, như với ASN.1; các tầng sâu hơn được ghi dưới dạng tham chiếu tới tên kiểu, và tab Spec mở chúng khi người xem bấm. Hai service của NRF chỉ mở một tầng, vì hồ sơ của network function rất lớn.

### D.5.5 Nguồn cho GTPv2-C, PFCP và Diameter

Ba giao thức này được mô tả bằng bảng, như NAS, nhưng bảng đều đặn hơn. Mục này nêu nguồn của từng giao thức.

Bảng D5-4 nêu nguồn và các cột có trong nguồn. Cách đọc: cột "Ánh xạ presence" cho biết giá trị của spec được quy về ba giá trị của Spec Entry thế nào.

**Bảng D5-4 – Nguồn của GTPv2-C, PFCP và Diameter**

| Giao thức | Nguồn | Dữ liệu có trong nguồn | Ánh xạ presence |
|---|---|---|---|
| GTPv2-C | Bảng IE của từng message trong TS 29.274 | Tên IE, presence, điều kiện, loại IE, instance | M thành M; C và CO thành C; O thành O |
| PFCP | Bảng IE của từng message trong TS 29.244 | Tên IE, presence, điều kiện, giao diện áp dụng (chưa lưu), loại IE | Như trên |
| Diameter | Định nghĩa command trong TS 29.272, TS 29.212 và TS 29.214 | Danh sách AVP theo cú pháp của Diameter: cố định, bắt buộc, tuỳ chọn, lặp | Cố định và bắt buộc thành M; tuỳ chọn thành O |

Theo Bảng D5-4, GTPv2-C và PFCP có một cột mà NAS không có: instance, hoặc giao diện áp dụng. Cùng một loại IE xuất hiện nhiều lần trong một message với ý nghĩa khác nhau. Ví dụ, một Create Session Request mang nhiều F-TEID; instance phân biệt chúng. Spec Entry giữ instance trong `attrs`, và mục D.5.7 dùng nó để ghép.

Một IE có nhiều dòng với presence khác nhau được ghi là `C`. `condition` là số của bảng có điều kiện.

Tên của một loại IE có thể khác nhau giữa bảng message và bảng mã. File danh sách message ghi từng cặp tên, và bộ sinh dừng khi gặp một tên chưa biết.

IE có cấu trúc nhóm, ví dụ Bearer Context của GTPv2-C hoặc Create PDR của PFCP, có bảng riêng trong spec. Bộ sinh ghi chúng thành `children`.

Như với NAS, pycrate là nguồn đối chiếu. **Đã kiểm** trong mã pycrate 0.8.1: mỗi message của GTPv2-C có hai bảng, một cho IE bắt buộc và một cho IE tuỳ chọn, với khoá là cặp loại IE và instance; chú thích trong mã ghi số bảng của spec. Message của PFCP có hai tập tương tự. Bộ sinh so danh sách của mình với các bảng này và báo chỗ lệch.

Với Diameter, định nghĩa command là văn bản có cú pháp chặt, nên đọc được bằng một bộ phân tích nhỏ. Định nghĩa của từng AVP, gồm mã và kiểu, đã có trong từ điển Diameter của Wireshark; **Đã kiểm**: bản 4.2.2 cài kèm các file từ điển dạng XML. Từ điển đó đặt tên cho các field `diameter.*`; bộ sinh không dùng nó. Bộ sinh dùng spec cho cả mã AVP lẫn việc AVP nào thuộc command nào.

Pack lõi chỉ cần ba application của Diameter: S6a, Gx và, cho biến thể có liên quan, Rx. Các application về charging thuộc Extension Pack, ở chương F.6.

Mã AVP lấy từ bảng AVP của ba tài liệu trên. AVP định nghĩa ở tài liệu khác lấy mã từ từ điển của pycrate. Command của base protocol nằm trong RFC 6733 và chưa có entry.

GTP-U có hai message trong catalog: End Marker và Error Indication. Chúng được viết tay từ TS 29.281.

### D.5.6 Lược đồ Spec Entry và pipeline sinh

Bốn bộ sinh cho ra cùng một loại đầu ra. Mục này nêu pipeline chung, do hai lệnh `make spec-generate` và `psim spec build` chạy.

Lược đồ của Spec Entry đã có ở Phụ lục Z.2.6. Điểm chính: mỗi IE có ba trường chung, là `name`, `presence` và `type`, và một nhóm `attrs` cho phần riêng của họ giao thức, theo Bảng Z2-3. Nhờ vậy tab Spec chỉ cần một cách vẽ cho mọi giao thức, với vài cột thay đổi theo họ.

Bảng D5-5 nêu các bước của pipeline. Cách đọc: cột "Đầu ra" là thứ bước đó để lại cho bước sau.

**Bảng D5-5 – Các bước của pipeline sinh catalog**

| Bước | Việc | Đầu ra |
|---|---|---|
| 1. Lấy nguồn | Tải file spec, module ASN.1 và file OpenAPI của đúng phiên bản ghi trong file khai nguồn | Thư mục nguồn, kèm hash của từng file |
| 2. Trích | Chạy bộ sinh của từng họ | Entry thô, mỗi message một file |
| 3. Đối chiếu | So entry thô với pycrate, nơi có | Báo cáo chỗ lệch |
| 4. Ghi đè | Áp file ghi đè: tên dễ đọc, trường con, `field_hints`, cờ `reviewed` | Entry hoàn chỉnh |
| 5. Kiểm | Kiểm theo lược đồ; kiểm rằng mọi `spec` và mọi `ie` mà Scenario Pack tham chiếu đều tồn tại | Danh sách lỗi, hoặc không có |
| 6. So với bản trước | Liệt kê entry và IE được thêm, bị bỏ, đổi presence, kiểu hoặc mã, so với một commit; và mọi ngoại lệ. Lệnh: `make spec-changes` | Báo cáo thay đổi, cho người review |
| 7. Ghi | Ghi vào `spec/<content_rev>/`, cùng một file chỉ mục | Catalog đã xuất bản |

Theo Bảng D5-5, bước 5 nối catalog với Scenario Pack. Đây là mặt còn lại của quy tắc tham chiếu ở Bảng D1-8: scenario không được trỏ tới IE không có trong catalog, và catalog không được mất một IE mà scenario đang dùng.

Bước 1 đến bước 3 cần file của 3GPP, nên chúng chạy bằng `make spec-generate` trên máy có kho spec. Kết quả nằm trong Git, ở `content/spec-catalog/generated/`. `psim spec build` làm các bước còn lại, nên CI không cần file của 3GPP.

Entry viết tay ở `content/spec-catalog/entries/` chỉ dùng cho message không có bộ sinh. Khi một message có cả hai, build báo lỗi.

Khoá của message RRC có đầu là `lte-rrc.` cho TS 36.331 và `nr-rrc.` cho TS 38.331. Một đầu chung không dùng được, vì có tên message nằm ở cả hai spec, ví dụ SecurityModeCommand.

Năm quy tắc của pipeline:

- **File khai nguồn là dữ liệu.** Một file ở `content/spec-catalog/` ghi, cho mỗi tài liệu, số TS, phiên bản chính xác và hash mong đợi. Đổi release là đổi file này và chạy lại. Danh sách message của mỗi bộ sinh cũng là dữ liệu, ở `content/spec-catalog/generators/`.
- **File ghi đè không sửa cấu trúc.** Nó thêm được tên, trường con và gợi ý. Nó không đổi được presence hay bỏ một IE. Muốn sửa cấu trúc thì phải sửa bộ sinh, hoặc ghi một ngoại lệ có lý do; ngoại lệ hiện trong báo cáo. Mỗi file ở `content/spec-catalog/overrides/<spec_key>.yaml` thuộc về một entry. Lược đồ của nó không có presence, kiểu và mã. Ngoại lệ chỉ đổi được presence, kèm lý do và nơi ghi điều kiện.
- **Cờ `reviewed` trung thực.** Một entry vừa sinh có `reviewed` là `false`. Nó thành `true` khi một người đã đối chiếu entry với spec và ghi tên trong file ghi đè. Tab Spec hiện một dấu cho entry chưa được đối chiếu, theo Phụ lục Z.2.6. File ghi đè cũng ghi hash của entry lúc đối chiếu. Khi entry đổi, cờ về `false` và build cảnh báo.
- **Chỗ lệch phải có lý do.** Mỗi chỗ lệch với pycrate có một dòng ở `content/spec-catalog/differences/`. Lệnh sinh dừng khi một chỗ lệch thiếu lý do, hoặc khi một lý do không còn chỗ lệch.
- **Không message nào bị quên.** Khi một họ message đã có entry sinh ra, mỗi message của họ đó trong adapter phải có entry; thiếu thì build báo lỗi.

Catalog dùng chung `content_rev` với Scenario Pack. Lý do: hai thứ tham chiếu nhau, và phải được xuất bản cùng nhau để không lệch.

Thư mục nguồn ở bước 1 không nằm trong Git và không được xuất bản. Nó chỉ tồn tại trên máy build. Mục D.5.8 giải thích lý do.

### D.5.7 Ghép IE trong spec với field đã giải mã

Tab Spec có ích nhất khi nó đặt giá trị thật cạnh từng IE của spec. Muốn vậy, phải biết node nào của cây giải mã ứng với IE nào của entry. Mục này nêu cách ghép. Kết quả là trường `spec_ie` của node trong Message Detail, theo Bảng Z2-2. `spec_ie` là `id` của IE ở cấp của nó. Đường đi đầy đủ là các `spec_ie` của những node bao ngoài.

Khó khăn là hai phía dùng hai bộ tên. Spec gọi IE là "MME UE S1AP ID". Wireshark gọi field là `s1ap.MME_UE_S1AP_ID`. Ghép theo tên thì dễ gãy. Cách bền hơn là ghép theo mã mà chính giao thức mang trong message. Bảng D5-6 nêu khoá ghép cho từng họ. Cách đọc: các field ở cột giữa đã được **Đã kiểm** là tồn tại trên tshark 4.2.2.

**Bảng D5-6 – Khoá ghép IE của spec với node của cây giải mã**

| Họ | Khoá ghép trong cây giải mã | Khoá tương ứng trong Spec Entry |
|---|---|---|
| S1AP, NGAP, X2AP, XnAP | Giá trị của field `id` trong node của từng IE, ví dụ `s1ap.id` và `ngap.id` | `attrs.ie_id` |
| GTPv2-C | `gtpv2.ie_type` và `gtpv2.instance` | `attrs.ie_type` và `attrs.instance`. Với MM Context, mã 103 đến 108 đều ghép với cùng một IE |
| PFCP | `pfcp.ie_type` | `attrs.ie_type` |
| Diameter | `diameter.avp.code` và `diameter.avp.vendorId` | `attrs.avp_code` và `attrs.vendor_id` |
| NAS, IE tuỳ chọn | Octet đầu tiên của node: IEI, hoặc bốn bit cao của nó khi IE dài một octet | `attrs.iei` |
| NAS, IE bắt buộc | Vị trí octet, đếm từ đầu message theo độ dài của từng IE; hai IE có thể chung một octet | Thứ tự trong `ies` |
| SBI | Đường đi trong cây JSON, từ `json.key` | Đường đi trong cây thuộc tính, bỏ qua IE có `attrs.branch` hoặc `attrs.in` |
| RRC và phần lồng sâu của ASN.1 | Tên field, theo `field_hints` | `field_hints`, `id`, hoặc `type` khi chỉ một phần của cấp đó có kiểu này |

Theo Bảng D5-6, bảy trong tám dòng ghép theo cấu trúc, không theo tên. Chỉ dòng cuối dựa vào tên: `field_hints`, `id` hoặc `type`. Với các giao thức ASN.1, gợi ý đó sinh được theo quy tắc: Wireshark đặt tên field từ tên kiểu ASN.1, đổi dấu gạch nối thành gạch dưới. Ví dụ đã kiểm: kiểu MME-UE-S1AP-ID thành field `s1ap.MME_UE_S1AP_ID`.

Tên giao thức và tên field của phép ghép nằm ở `content/spec-catalog/match-rules.yaml`. File này không thuộc `adapter_rev`: đổi nó thì S4 không chạy lại. Mã được đọc từ byte, không từ nhãn. Khi hai IE của một cấp có cùng mã, IE đứng trước trong entry được chọn.

Sau khi ghép, mỗi IE của entry rơi vào một trong năm tình trạng. Bảng D5-7 nêu chúng. Cách đọc: cột cuối là cách tab Spec hiện.

**Bảng D5-7 – Năm tình trạng của một IE sau khi ghép**

| Tình trạng | Điều kiện | Hiển thị |
|---|---|---|
| Có mặt | Ghép được với một node | Giá trị cạnh tên IE; bấm vào thì nhảy sang node ở tab Decoded |
| Vắng, tuỳ chọn | Không ghép được; presence là O hoặc C | Dòng mờ |
| Vắng, bắt buộc | Không ghép được; presence là M | Dòng có cảnh báo |
| Có mặt, dissector không đọc được | Ghép được theo mã, nhưng node có `quality` là `unknown` | Tên theo spec, kèm byte thô |
| Ngoài entry | Một node IE của cây không ghép với IE nào của entry | Liệt kê ở cuối, dưới nhóm "không có trong entry" |

Theo Bảng D5-7, dòng thứ tư là lợi ích trực tiếp của việc tách catalog khỏi dissector. Khi Wireshark gặp một IE của Release 19 mà nó chưa biết, cây giải mã chỉ hiện một mã số. Tab Spec ghép mã đó với entry và hiện được tên của IE. Mục C.4.7 đã hứa hành vi này.

Dòng thứ ba và dòng thứ năm cần được đọc cẩn thận. Một IE bắt buộc vắng mặt có thể là lỗi của message, nhưng cũng có thể là lỗi ghép, hoặc do message bị cắt. Một node ngoài entry có thể là IE của release khác. Tab Spec vì vậy trình bày chúng là điều cần xem, không phải kết luận. Deviation engine không dùng hai tình trạng này làm sai lệch; nó chỉ dùng `expect` của `key_ies`, do người soạn đặt.

Tab Spec không cảnh báo với IE nằm ở đường dẫn hoặc header, và với nửa octet mà nửa kia có mặt. Khi không node nào ghép được, entry hiện không kèm giá trị. Một node không ghép được là node IE khi nó có cùng dạng với một IE đã ghép bên cạnh: cùng tên field, và cùng field của phần tử đầu.

Việc ghép chạy ở stage S8, khi Message Detail được tạo, không chạy ở trình duyệt. Message bị mã hoá không được ghép; tab Spec khi đó hiện entry không kèm giá trị. Khi một loại message có một entry cho mỗi chiều, S8 chọn entry theo `direction` và node gửi. Khi S8 chạy lại, nó ghép lại các Message Detail đã có theo catalog hiện tại, và chỉ ghi file khi kết quả đổi.

### D.5.8 Release baseline và bản quyền nội dung

Mục này nêu hai quyết định về chính sách: catalog theo release nào, và dự án được phép làm gì với nội dung của 3GPP. Quyết định thứ hai cần ý kiến của Anh.

**Release làm chuẩn.** Catalog theo một release cho mọi tài liệu. Đề xuất là Release 19, như các chương khác đã giả định. Phiên bản chính xác của từng tài liệu được ghi trong file khai nguồn và trong trường `source` của mỗi entry. Ba hệ quả:

- Wireshark có thể theo một release cũ hơn. Chỗ lệch hiện ở tình trạng thứ tư và thứ năm của Bảng D5-7.
- Trace có thể đến từ mạng chạy release cũ hơn. Message khi đó thiếu các IE mới; chúng là tuỳ chọn, nên hiện ở dạng dòng mờ.
- Một `spec_ref` của scenario có thể ghi đè release cho một bước, theo mục D.1.6. Catalog chỉ có một release; `spec_ref` khi đó chỉ là tham chiếu văn bản.

Hỗ trợ nhiều release cùng lúc trong catalog nằm ngoài phạm vi. Lược đồ đã có trường `release`, nên việc thêm về sau không đòi đổi định dạng.

**Bản quyền.** Ràng buộc CR-04 yêu cầu tôn trọng bản quyền của 3GPP. Tôi không phải luật sư; phần dưới đây nêu thông tin công khai và các phương án, để Anh quyết định.

Thông tin công khai gồm ba điểm. Các Organizational Partner của 3GPP cùng giữ bản quyền đối với các Technical Specification và Technical Report; việc xin phép sao chép đi qua một mẫu đơn gửi bộ phận pháp lý của ETSI. Nguồn: [mẫu đơn xin phép bản quyền của 3GPP](https://www.3gpp.org/ftp/Information/3GPP-copyright-form2021.doc). Trang điều khoản sử dụng của 3GPP dẫn người muốn sao chép tiêu chuẩn tới quy trình xin phép đó. Nguồn: [điều khoản sử dụng](https://www.3gpp.org/terms-of-use). Trang hỏi đáp của 3GPP nói rằng không được cung cấp bản sao nguyên văn, hoặc bản sửa nhẹ, của mã nguồn trong spec khi chưa xin phép. Nguồn: [3GPP FAQ](https://3gpp.org/about-us/3gpp-faqs).

Điểm thứ ba chạm trực tiếp vào catalog. Module ASN.1 và file OpenAPI là mã nằm trong spec. Một Spec Entry là kết quả biến đổi của chúng. Việc biến đổi đó có cần xin phép hay không là câu hỏi pháp lý mà tôi không trả lời được.

Thiết kế giảm rủi ro bằng bốn biện pháp, bất kể câu trả lời là gì:

1. **Không lưu và không phát lại file nguồn.** Spec, module ASN.1 và file OpenAPI được tải về máy build khi sinh, và không vào Git hay static publish.
2. **Chỉ giữ sự kiện về cấu trúc.** Entry có tên IE, presence, tên kiểu, mã và số clause. Nó không có lời định nghĩa, lời mô tả, ghi chú hay hình của spec.
3. **Dẫn về nguồn.** Mỗi entry và mỗi IE mang số tài liệu và clause. Tab Spec ghi rõ nội dung dựa trên spec nào, phiên bản nào.
4. **Lời văn là của dự án.** Mọi lời giải thích, ở `label`, `why` và chú thích, do Content Author viết.

Bảng D5-8 nêu ba phương án cho Anh. Cách đọc: các phương án không loại trừ nhau; cột cuối là đề xuất của tôi.

**Bảng D5-8 – Phương án xử lý bản quyền của catalog**

| Phương án | Nội dung | Hệ quả | Đề xuất |
|---|---|---|---|
| A. Dùng nội bộ | Catalog được sinh tại chỗ và chỉ dùng trong tổ chức của Anh, theo CR-01 | Không phát tán ra ngoài; rủi ro thấp nhất trong ba phương án | Áp dụng từ R1 |
| B. Xin phép | Gửi mẫu đơn tới bộ phận pháp lý của ETSI, mô tả đúng cách dùng: trích cấu trúc message cho mục đích đào tạo | Có câu trả lời chính thức; cần thời gian | Làm song song; bắt buộc trước khi đưa catalog ra ngoài tổ chức |
| C. Thu hẹp tab Spec | Tab chỉ hiện tên message, số clause và link; không có danh sách IE | Không còn nội dung trích từ spec; mất phần lớn giá trị của tab | Phương án dự phòng nếu B bị từ chối |

Theo Bảng D5-8, gói mang đi ở mục B.7.4 là chỗ cần cẩn thận. Một gói static publish chép sang nơi khác mang theo cả catalog. Cho tới khi có kết quả của phương án B, lệnh đóng gói nên có một tuỳ chọn bỏ mọi IE khỏi các Spec Entry; tab Spec khi đó tự chuyển sang dạng của phương án C.

Cùng nguyên tắc áp cho Netmanias, theo mục D.1.6: dự án tham khảo cấu trúc 11 case và dẫn nguồn; không chép hình và lời.

Tôi ghi quyết định về phương án A, B, C vào danh sách chờ duyệt ở mục G.5.3.

Tóm lại, Message Spec Catalog được sinh từ bốn loại nguồn của 3GPP qua một pipeline có đối chiếu, có ghi đè và có so sánh với bản trước. Nó được ghép với cây giải mã theo mã của giao thức, nên hiện được cả cái vắng mặt và cái dissector chưa biết. Phần bản quyền có một quyết định mở cho Anh. Chương E.1 tiếp theo, theo thứ tự tạo, mở band E: kiến trúc của frontend, nơi dùng mọi dữ liệu mà band C và band D tạo ra.
