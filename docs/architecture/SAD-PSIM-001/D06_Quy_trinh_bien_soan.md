# Giải pháp kiến trúc chi tiết — Quy trình biên soạn

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Quy trình biên soạn |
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
| Part | 30 of 50 |
| Sections In This Part | §D.6.1 đến §D.6.5 |
| Depends On | D01, C08 |
| Creation Order | 33 of 50 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của part | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Định nghĩa `step_hash`; một admin duyệt nội dung | D-2: K-05; D-5 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản khi phê duyệt; nội dung part này không đổi | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | QD-1 đến QD-13 | Platform Architect (Hoan) |
| 1.2 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.3 | 2026-12-28 | Author Agent (Claude) | Mục D.6.1: xem thử bằng Mermaid cho tới khi có renderer | ADR-PSIM-005 | Platform Architect (Hoan) |
| 1.4 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-004 | Platform Architect (Hoan) |
| 1.5 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-007 | Platform Architect (Hoan) |
| 1.6 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-006 | Platform Architect (Hoan) |
| 1.7 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-002 | Platform Architect (Hoan) |
| 1.8 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-009 | Platform Architect (Hoan) |
| 1.9 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-010 | Platform Architect (Hoan) |
| 1.10 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-003 | Platform Architect (Hoan) |
| 1.11 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-012 | Platform Architect (Hoan) |
| 1.12 | 2026-12-28 | Author Agent (Claude) | Mục D.6.3: ảnh chụp đổi có chủ ý thì được ghi lại trong cùng thay đổi | ADR-PSIM-008 | Platform Architect (Hoan) |
| 1.13 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013, T-1 | Platform Architect (Hoan) |
| 1.14 | 2026-12-28 | Author Agent (Claude) | Mục D.6.4: nghĩa của `verified_by` | ADR-PSIM-013 | Platform Architect (Hoan) |
| 1.15 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-014 | Platform Architect (Hoan) |
| 1.16 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-015 | Platform Architect (Hoan) |
| 1.17 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.18 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Cổng G0 | Platform Architect (Hoan) |
| 1.19 | 2026-12-29 | Author Agent (Claude) | Bảng D6-3: thêm dòng về chặng của story | K-07, K-09, K-10 | Platform Architect (Hoan) |
| 1.20 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-016, 017, 019, 020, 024, 025 | Platform Architect (Hoan) |
| 1.21 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | Ngoại lệ của phép kiểm "Tương ứng"; số họ đơn ở Bảng D6-4 | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Bảng D6-3: ba phép kiểm mới của story và bản đồ; ngoại lệ 5g/1b | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## D.6 Quy trình biên soạn và kiểm duyệt nội dung

Chương này mô tả cách nội dung được làm ra: ai viết, ai duyệt, máy kiểm gì, và mất bao nhiêu công. Các chương D.1 đến D.5 đã định nghĩa nội dung là gì. Chương này định nghĩa quy trình giữ cho nội dung đúng.

Quy trình quan trọng vì một lý do đã nêu ở mục D.1: theo AD-01, diagram là nội dung soạn sẵn, nên chất lượng của sản phẩm là chất lượng của nội dung. Một bước sai trong scenario sẽ được hiện cho mọi người xem, với vẻ đáng tin của một sản phẩm có bằng chứng từ trace.

Chương có năm mục: vai trò và luồng làm việc; quy tắc trình bày; kiểm tra tự động; truy vết tới spec; và ước lượng khối lượng. Các con số ở mục cuối là ước lượng thô, nêu để lập kế hoạch ở chương G.4.

### D.6.1 Vai trò và luồng làm việc trên Git

Nội dung là file văn bản trong Git, theo mục D.1.1. Mục này nêu cách một thay đổi đi từ ý định tới bản xuất bản.

Có ba vai tham gia. Content Author viết. Người duyệt kỹ thuật kiểm luồng so với spec. Owner duyệt việc đưa một biến thể vào bản phát hành, theo kỷ luật propose-then-lock: một biến thể chỉ được coi là đã chốt khi Anh duyệt nó.

**Anh đã chốt** ở quyết định D-5: chỉ một admin duyệt nội dung 3GPP và duyệt pack. Vì vậy vai người duyệt kỹ thuật thuộc về đúng một người, là admin; không cần một Content Author thứ hai. Admin duyệt được cả nội dung do chính mình viết. Hai việc bù cho phần kiểm chéo bị mất: mỗi bước phải được đối chiếu với spec và ghi vào `verification.yaml`, theo mục D.6.4; và phép bind thử trên golden trace, theo mục G.3.2, cho một căn cứ không phụ thuộc người viết.

Hình D6-1 vẽ luồng của một thay đổi. Cách đọc: thời gian đi từ trên xuống; CI là hệ thống chạy kiểm tra tự động.

**Hình D6-1 – Luồng của một thay đổi nội dung**

```mermaid
sequenceDiagram
  participant A as Content Author
  participant G as Git và merge request
  participant C as CI
  participant R as Admin duyệt kỹ thuật
  participant O as Owner
  A->>G: tạo nhánh, sửa file biến thể
  A->>G: mở merge request
  G->>C: chạy validate, build, lint, ảnh chụp renderer
  C-->>G: kết quả, kèm link bản xem thử
  R->>G: mở bản xem thử, đọc diagram, đối chiếu spec
  alt Cần sửa
    R->>A: nhận xét theo từng bước
    A->>G: sửa
  else Đạt
    R->>G: duyệt
    G->>G: merge, sinh content_rev mới
  end
  O->>G: duyệt đưa biến thể vào bản phát hành
  G->>C: build và xuất bản scenario và spec
```

Theo Hình D6-1, người duyệt không đọc YAML là chính. Họ đọc diagram. CI dựng một bản xem thử cho mỗi merge request: một static publish tạm, mở được bằng trình duyệt, với đúng renderer của sản phẩm. Lỗi về thứ tự bước hay về lifeline thấy ngay trên hình, và khó thấy trong văn bản.

Cho tới khi có renderer, ở work package R0-13, lệnh `psim scenario preview <biến thể>` in mỗi màn hình thành một hình Mermaid. Người soạn chạy lệnh này trên máy của mình. Bản xem thử của CI, với renderer của sản phẩm, làm sau đó.

Bảng D6-1 nêu trạng thái của một biến thể trong vòng đời nội dung. Cách đọc: cột "Viewer thấy" nối với cách màn hình Home hiện biến thể, ở mục E.2.4.

**Bảng D6-1 – Trạng thái của một biến thể về nội dung**

| Trạng thái | Điều kiện | Viewer thấy |
|---|---|---|
| Chưa có | Chưa có file | Dòng "đang soạn", không bấm được |
| Nháp | File đã merge; chưa được Owner duyệt | Tuỳ cấu hình: ẩn, hoặc hiện với nhãn "nháp" |
| Đã duyệt | Owner đã duyệt cho một bản phát hành | Hiện bình thường |
| Cần xem lại | Spec làm chuẩn đổi, hoặc một Trace Custodian báo vấn đề nội dung | Hiện bình thường; có ghi chú nội bộ trong Studio |

Theo Bảng D6-1, trạng thái về nội dung độc lập với việc có bằng chứng. Một biến thể đã duyệt có thể chưa có Evidence Pack nào; một biến thể nháp có thể đã được thử với trace trong Studio.

Ba quy tắc của luồng:

- **Một merge request cho một biến thể.** Thay đổi nhỏ và dễ duyệt. Ngoại lệ là thay đổi ở phần dùng chung, như `lifelines.yaml`.
- **Signature đi cùng scenario.** Khi một thay đổi làm đổi các message bắt buộc của một biến thể, signature của nó được sửa trong cùng merge request. Quy tắc kiểm ở Bảng D1-8 bắt trường hợp hai thứ lệch nhau.
- **Merge không phải là xuất bản.** Merge sinh một `content_rev`. Việc xuất bản `content_rev` đó là một bước riêng. Khi xuất bản, các Evidence Pack đang dùng bản cũ được bind lại, theo mục C.8.7.

Nút "báo vấn đề nội dung" của binding editor, ở mục E.5.4, tạo một mục việc trong cùng hệ thống theo dõi, gắn với file và bước. Đây là kênh phản hồi từ người thấy trace thật về người viết nội dung.

### D.6.2 Quy tắc trình bày diagram

Năm mươi ba biến thể do nhiều người viết trong nhiều tháng phải trông như một sản phẩm. Mục này nêu các quy tắc trình bày. Một phần được máy kiểm, ở mục D.6.3; phần còn lại là việc của người duyệt.

Bảng D6-2 nêu các quy tắc. Cách đọc: cột "Kiểm bằng" cho biết máy hay người chịu trách nhiệm.

**Bảng D6-2 – Quy tắc trình bày diagram**

| Chủ đề | Quy tắc | Kiểm bằng |
|---|---|---|
| Thứ tự lifeline | Từ trái sang phải: UE, RAN, quản lý di động, quản lý phiên, user plane, thuê bao, chính sách. Cùng thứ tự ở mọi biến thể của một thế hệ, và tương ứng giữa hai thế hệ theo Bảng D2-3 | Máy |
| Số lifeline | Không quá tám lifeline hiện sẵn; phần còn lại đặt `collapsed` | Máy, cảnh báo |
| Số bước | Không quá khoảng 40 bước một màn hình; dài hơn thì tách màn hình | Máy, cảnh báo |
| Tên message | Đúng tên của spec, tiếng Anh, viết hoa chữ đầu mỗi từ | Người; máy kiểm với Spec Entry |
| Nhãn của action | Bắt đầu bằng động từ; không quá một dòng | Máy kiểm độ dài |
| Phase | Hai tới năm phase một màn hình; tiêu đề nói mục đích, không nói tên message | Người |
| Message RRC | Chỉ vẽ khi cần để hiểu luồng; gom các message liền nhau thành một bước khi được | Người |
| Step loại `state` | Đặt ngay sau message làm đổi trạng thái | Người |
| Step loại `note` | Dùng ít; dành cho điều không xảy ra, hoặc điều kiện của cả màn hình | Người |
| Tên tunnel | Dùng một bộ tên cố định: `s1_bearer`, `s5_bearer`, `n3_tunnel` | Máy |
| Lời giải thích | Hai tới ba câu; nói vì sao, không nhắc lại tên IE; câu ngắn, từ đơn giản | Người |
| Bước tuỳ chọn | Đánh dấu `optional`, và lời giải thích nói khi nào nó có | Người |

Theo Bảng D6-2, quy tắc về lời giải thích là quy tắc khó kiểm nhất và quan trọng nhất. Lời giải thích tốt trả lời câu hỏi của người học: message này để làm gì ở đây. Lời giải thích kém chỉ đọc lại tên của message. Người duyệt đọc phần này kỹ nhất.

Về ngôn ngữ: lời văn của nội dung theo cùng nguyên tắc với bộ tài liệu này. Câu ngắn. Một câu một ý. Thuật ngữ của 3GPP giữ tiếng Anh; phần còn lại dùng từ thông dụng. Một danh sách thuật ngữ của dự án, lấy từ chương A.3, là nguồn duy nhất cho cách viết từng từ.

Về bản quyền: lời văn do Content Author tự viết. Không chép câu của spec, và không chép câu hay hình của tài liệu tham khảo, theo mục D.1.6 và D.5.8.

### D.6.3 Kiểm tra tự động cho Scenario Pack

Mục D.1.7 đã định nghĩa bốn lớp kiểm của lệnh `psim scenario validate`: lược đồ, tham chiếu, ngữ nghĩa và tính ổn định. Chúng là lỗi chặn. Mục này thêm các kiểm tra chạy trong CI, và nêu cả chuỗi.

Hình D6-2 vẽ chuỗi kiểm của một merge request. Cách đọc: đi từ trái sang phải; ô có viền đậm làm merge request không merge được khi trượt.

**Hình D6-2 – Chuỗi kiểm tra tự động của một merge request nội dung**

```mermaid
flowchart LR
  A["validate<br/>bốn lớp của Bảng D1-8"]:::block
  B["Kiểm ở mức story<br/>đồ thị trạng thái, mục D.2.3"]:::block
  C["spec build<br/>mọi spec và ie tồn tại"]:::block
  D["lint trình bày<br/>Bảng D6-2"]
  E["Kiểm thuật ngữ và chính tả"]
  F["Ảnh chụp renderer<br/>so với bản trước"]
  G["Báo cáo truy vết<br/>mục D.6.4"]
  H["Bản xem thử"]
  A --> B
  B --> C
  C --> D
  D --> E
  E --> F
  F --> G
  G --> H
  classDef block stroke-width:3px
```

Theo Hình D6-2, ba kiểm tra đầu là lỗi chặn; bốn kiểm tra sau cho cảnh báo và báo cáo. Bảng D6-3 nêu các kiểm tra thêm so với mục D.1.7. Cách đọc: cột "Mức" phân biệt lỗi và cảnh báo.

**Bảng D6-3 – Kiểm tra tự động thêm trong CI**

| Kiểm tra | Nội dung | Mức |
|---|---|---|
| Story | Cặp `before` và `after` của mỗi biến thể là một cạnh của đồ thị ở Hình D2-3 hoặc Hình D2-5; ngoại lệ phải được khai trong `story.yaml`, kèm lý do. Tới nay chỉ có 5g/1b | Lỗi |
| Chặng của story | `after` của một biến thể bằng `before` của biến thể kế tiếp trong `journey`; mọi biến thể trong `journey` có file (mục D.2.4) | Lỗi |
| Chỗ của UE | Mỗi case bắt đầu tại trạm mà case trước kết thúc; khi UE ở ngoài vùng phủ, nó có thể hiện ra ở bất kỳ trạm nào | Lỗi |
| Vùng của UE | Sau mỗi case, vùng của trạm nằm trong danh sách vùng của UE | Lỗi |
| Bản đồ | Mỗi case có đúng một hotspot; mỗi đường nối đúng với hai loại node ở hai đầu; đường gấp khúc và đường SBI nằm trong lưới | Lỗi |
| Tương ứng | `counterpart` đối xứng: nếu bước A trỏ tới B thì B trỏ tới A. Trừ bước có hai bước cùng trỏ tới nó từ hai biến thể, như 4g/1a | Lỗi |
| Bản chép | Hai bước nối bằng `same_as` có cùng `match`, cùng `interface`, cùng loại | Lỗi |
| Signature | Mọi `msg_type` trong signature có trong sổ tên chuẩn, ở Phụ lục Z.3 | Lỗi |
| Trình bày | Các dòng "máy" của Bảng D6-2 | Cảnh báo |
| Lời giải thích | Mỗi mục của `key_ies` có `why`; mỗi step `message` có ít nhất một câu giải thích | Cảnh báo |
| Thuật ngữ | Từ trong danh sách thuật ngữ được viết đúng; không có tên field của Wireshark trong lời văn | Cảnh báo |
| Ảnh chụp | Hình của mỗi màn hình được so với bản của nhánh chính; khác biệt được đưa vào merge request | Báo cáo |

Theo Bảng D6-3, kiểm tra ảnh chụp không phán đúng sai. Nó cho người duyệt thấy hình đã đổi thế nào, cạnh hình cũ. Khi hình đổi có chủ ý, người sửa ghi lại ảnh trong cùng thay đổi, theo Bảng G3-6. Một thay đổi ở `lifelines.yaml` có thể làm đổi hàng chục màn hình; báo cáo này cho thấy phạm vi ảnh hưởng trước khi merge.

Kiểm tra về signature đã có một dạng đầu trong bộ tài liệu này: script sinh Phụ lục Z.3 quét mọi khối YAML của tài liệu và đối chiếu tên message với sổ tên chuẩn. Cùng script đó, đưa vào CI, là kiểm tra ở dòng "Signature".

Máy không kiểm được điều quan trọng nhất: luồng có đúng với spec không. Việc đó thuộc người duyệt kỹ thuật, và thuộc mục sau.

### D.6.4 Truy vết từ bước sang clause của spec

Yêu cầu QR-08 đòi mỗi bước truy được về spec. Trường `spec_ref`, ở Bảng D1-7, mang tham chiếu. Mục này nêu cách tham chiếu được xác nhận, và cách nó được dùng khi spec thay đổi.

Một tham chiếu được viết ra chưa phải là một tham chiếu được kiểm. Bộ tài liệu này là ví dụ: các số clause trong chương D.3 và D.4 là theo hiểu biết của tôi, chưa đối chiếu. Quy trình vì vậy tách hai trạng thái. Việc xác nhận được ghi trong một file riêng, `verification.yaml`, cạnh các file biến thể. Ví dụ:

```yaml
- step: 4g/3a/main/s3
  step_hash: 4d928d7a0516
  spec: {doc: TS 23.401, version: 19.2.0, clause: 5.3.5, step: 2}
  verified_by: admin
  verified_on: "2027-01-12"
  note: Khớp. Spec ghi thêm điều kiện về abnormal release, không áp dụng cho biến thể này.
```

Trường `step_hash` là 12 ký tự hex đầu của SHA-256 của phần `match` và `spec_ref` của bước, ở dạng JSON chuẩn hoá của mục B.5.6. Giá trị trong ví dụ được tính thật từ bước s3 của file ở mục D.1.8. Trường này do lệnh `psim scenario verify` ghi, không do người gõ. Ngày được viết trong dấu nháy, để thư viện YAML không tự đổi nó sang kiểu ngày. Lược đồ của file nằm ở mục Z.2.10.

Trường `verified_by` ghi bên đã thật sự mở clause. Khi Claude là bên đó, giá trị là `Author Agent (Claude)`, và cờ `reviewed` của Spec Entry giữ `false`. Lời duyệt của admin, theo D-5, là một việc khác và không được ghi ở trường này.

File này không nằm trong lược đồ của biến thể, có chủ ý. Nội dung của một bước và việc ai đã kiểm nó là hai sự kiện khác nhau, đổi vào hai thời điểm khác nhau. Phiên bản chính xác của tài liệu được ghi ở đây, không ở `spec_ref`.

Hình D6-3 vẽ vòng đời của một tham chiếu. Cách đọc: nhãn trên mũi tên là sự kiện.

**Hình D6-3 – Vòng đời của một tham chiếu spec**

```mermaid
stateDiagram-v2
  state "Chưa đối chiếu" as U
  state "Đã đối chiếu với một phiên bản" as V
  state "Cần đối chiếu lại" as S
  [*] --> U : Content Author viết spec_ref
  U --> V : người duyệt mở spec, so từng bước, ghi vào verification.yaml
  V --> S : match hoặc spec_ref của bước bị sửa
  V --> S : release làm chuẩn đổi phiên bản của tài liệu
  S --> V : đối chiếu lại
```

Theo Hình D6-3, việc xác nhận gắn với một phiên bản của tài liệu và với nội dung của bước tại thời điểm đó. Sửa phần khớp message của một bước làm việc xác nhận hết hiệu lực. CI phát hiện điều này bằng cách tính lại hash của bước và so với `step_hash` được ghi lúc xác nhận.

Ba sản phẩm sinh từ dữ liệu này, ở mỗi lần build:

- **Báo cáo độ phủ.** Với mỗi biến thể: số bước có `spec_ref`, và số bước đã đối chiếu. Một biến thể chỉ được Owner duyệt khi mọi step `message` của nó đã được đối chiếu.
- **Chỉ mục ngược.** Từ một clause tới mọi bước tham chiếu nó. Khi một clause của spec thay đổi, chỉ mục cho biết ngay những bước nào cần xem lại.
- **Dấu trên giao diện.** Một bước chưa được đối chiếu có một dấu nhỏ trong phần chú giải của popup, tương tự dấu của Spec Entry chưa được đối chiếu ở mục E.4.5. Người xem biết mức tin cậy của điều họ đang đọc.

Việc đổi release làm chuẩn, ví dụ khi một bản mới của Release 19 ra, là một dự án nhỏ có trình tự: đổi file khai nguồn của catalog, theo mục D.5.6; chạy lại pipeline của catalog và đọc báo cáo thay đổi; đánh dấu mọi tham chiếu tới các tài liệu đã đổi là cần đối chiếu lại; rồi đối chiếu theo chỉ mục ngược, bắt đầu từ các clause có thay đổi.

### D.6.5 Ước lượng khối lượng biên soạn

Mục này ước lượng công soạn nội dung của pack lõi. Mục đích là cho chương G.4 một con số để lập kế hoạch, không phải một cam kết. Phương pháp: đếm đơn vị công việc từ các chương trước, rồi nhân với công cho mỗi đơn vị. Công cho mỗi đơn vị là phỏng đoán của tôi; nó cần được thay bằng số đo thật sau khi soạn xong vài biến thể đầu ở R1.

Bảng D6-4 nêu số đơn vị. Cách đọc: cột "Nguồn" là nơi con số được đếm.

**Bảng D6-4 – Đơn vị công việc của pack lõi**

| Đơn vị | Số lượng | Nguồn |
|---|---|---|
| Biến thể | 53: 23 ở P1, 16 ở P2, 14 ở P3 | Bảng A5-2 và Bảng A5-3 |
| Màn hình | 80 | Bảng A5-4 |
| Bước, tổng | Khoảng 1 000: khoảng 440 của 4G và 580 của 5GS | Đếm từ các bảng bước của chương D.3 và D.4, sau khi tách dòng "x2" |
| Bước viết mới | Khoảng 560 | Tổng trừ các bước chép bằng `same_as` |
| Bước chép | Khoảng 460 | Các biến thể dùng lại luồng của biến thể khác |
| Signature | 26 khi ước lượng: 16 họ đơn và 10 signature ghép. Từ bản 1.26 có 17 họ đơn | Phụ lục Z.3 |
| Spec Entry cần đối chiếu | Khoảng 250 | Mục D.5.1 |

Theo Bảng D6-4, gần một nửa số bước là bản chép. Đây là hệ quả của cách 53 biến thể được xây: các biến thể P2 và P3 phần lớn là biến tấu của biến thể P1. Con số bước là ước lượng của tôi từ các bảng đặc tả; sai số có thể tới hai mươi phần trăm.

Bảng D6-5 nêu công ước lượng. Cách đọc: cột "Công mỗi đơn vị" là giả định; cột cuối là tích.

**Bảng D6-5 – Ước lượng công biên soạn của pack lõi**

| Hạng mục | Số đơn vị | Công mỗi đơn vị | Tổng, giờ |
|---|---|---|---|
| Viết một bước mới: nhãn, lời giải thích, `key_ies`, đối chiếu spec | 560 | 0,4 giờ | 224 |
| Chỉnh một bước chép | 460 | 0,1 giờ | 46 |
| Công chung của một biến thể: tình huống, phase, trạng thái, duyệt, sửa sau duyệt | 53 | 6 giờ | 318 |
| Viết và thử một signature | 26 | 4 giờ | 104 |
| Đối chiếu một Spec Entry và viết phần ghi đè | 250 | 0,5 giờ | 125 |
| Tổng | | | Khoảng 820 |

Theo Bảng D6-5, tổng là khoảng 820 giờ, tức khoảng 100 ngày công, hay năm tháng công của một người làm toàn thời gian. Hình D6-4 vẽ cơ cấu của con số đó. Cách đọc: mỗi phần là một dòng của Bảng D6-5.

**Hình D6-4 – Cơ cấu công biên soạn của pack lõi, tính bằng giờ**

```mermaid
pie showData
  title Công biên soạn theo hạng mục
  "Công chung của biến thể" : 318
  "Viết bước mới" : 224
  "Đối chiếu Spec Entry" : 125
  "Signature" : 104
  "Chỉnh bước chép" : 46
```

Theo Hình D6-4, phần lớn nhất không phải là viết bước, mà là công chung của từng biến thể: hiểu luồng, chia phase, qua vòng duyệt. Vì vậy số biến thể quyết định khối lượng nhiều hơn số bước. Việc Anh chốt 53 biến thể ở Q3 là quyết định có ảnh hưởng lớn nhất tới con số này.

Ba lưu ý khi dùng ước lượng:

- **Không gồm bằng chứng.** Con số chỉ tính nội dung. Việc tìm trace, giải mã, bind và duyệt Evidence Pack cho từng biến thể là công riêng, ở chương G.4.
- **Không gồm Extension Pack.** Bảy miền của Q10 cần ước lượng riêng sau khi phạm vi của từng miền được Anh duyệt, theo X-4.
- **Phân bố theo phạm vi.** Biến thể P1 dài hơn và được viết mới nhiều hơn. Ước lượng của tôi là P1 chiếm khoảng một nửa tổng công, P2 khoảng ba mươi phần trăm, và P3 khoảng hai mươi phần trăm. Lộ trình đặt P1 vào R1 và phần còn lại vào R2; chương G.4 dùng tỉ lệ này.

Con số cần một người kiểm lại sớm. Đề xuất của tôi: sau khi soạn và duyệt xong ba biến thể đầu của R1, gồm một biến thể ngắn, một biến thể dài và một biến thể 5GS, đo công thật và chỉnh hai cột của Bảng D6-5.

Tóm lại, nội dung đi qua một luồng trên Git với hai vòng duyệt, một bộ quy tắc trình bày, một chuỗi kiểm tự động, và một sổ xác nhận riêng cho tham chiếu spec. Khối lượng của pack lõi ước khoảng năm tháng công, do số biến thể quyết định. Phụ lục Z.4 tiếp theo, theo thứ tự tạo, nêu cách tạo trace lab để các biến thể có bằng chứng.
