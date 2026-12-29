# ADR-PSIM-017 Vai và hàm chính sách về quyền

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-017 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-29 |
| Work package | R1-03a (`PSIM-86`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả năm điểm ngày 2026-12-29 |
| Bản vá của SAD | SAD-PSIM-001 bản 1.20, gom chung cho đợt 1 của R1; văn bản ở Bảng 4 |
| Nguồn | SAD-PSIM-001 bản 1.18, mục G.1.2; IMP-PSIM-001 bản 1.4, Bảng 42 |

## 1. Bối cảnh

Mục G.1.2 của SAD nêu năm vai, ma trận quyền ở Bảng G1-4, và luật theo từng trace. Mục đó đòi một hàm chính sách duy nhất, nhận ba tham số: ai, làm gì, trên đối tượng nào. R1-03a viết hàm này. Khi viết, có năm điểm mà SAD để ngỏ. Tài liệu này ghi năm điểm đó. Owner đã duyệt cả năm điểm ngày 2026-12-29.

Cách tìm ra: tôi viết mã theo chữ của SAD, rồi viết phép thử đọc thẳng Bảng G1-4 từ file của SAD. Mỗi chỗ phải chọn thành một điểm ở đây.

Hình 1 vẽ đường đi của một câu hỏi về quyền. Cách đọc: đi từ trên xuống; mã P là điểm ở Bảng 1.

```mermaid
flowchart TD
    U["Use case gọi authorize"] --> R{"Có vai nào được làm việc này, và đạt điều kiện về trace?"}
    R -->|"Có"| OK["Trả về vai đã dùng, cho audit. P-4"]
    R -->|"Không"| S{"Là trace real, và người này không có trong danh sách?"}
    S -->|"Có"| H["Báo như trace không tồn tại, mã 404. P-3"]
    S -->|"Không"| D["Từ chối, mã 403"]
```

**Hình 1 - Đường đi của một câu hỏi về quyền**

Hình 1 cho thấy hàm có ba kết quả. Cả hai kết quả từ chối dùng chung một lớp lỗi gốc, nên R1-03b bắt được mọi lần từ chối để ghi audit.

## 2. Quyết định

Bảng 1 nêu năm điểm. Cách đọc: cột "Mã đang làm" là điều đã duyệt; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Năm điểm đã duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| P-1 | Bảng của mục B.4 đặt quyền ở context Access. Luật import lại cấm context này gọi context khác | Hàm `authorize` nằm ở `psim_core/model/access.py`, nên use case của mọi context gọi được | Dễ |
| P-2 | Bảng G1-4 ghi "với trace của mình". Luật về danh sách ghi mọi Trace Custodian thấy trace `lab` | "Của mình" nghĩa là có tên trong danh sách Trace Custodian của trace, kể cả trace `lab`. Người khác thấy trace `lab`, nhưng không tải file gốc về, không gán key và không mở pack `raw` của nó | Dễ |
| P-3 | Bảng B7-7: 404 khi người gọi không được biết tài nguyên tồn tại; 403 khi vai không đủ | Trace `real` ngoài danh sách của người gọi cho 404, giống hệt trace không tồn tại, dù vai là gì. Mọi trường hợp khác cho 403 | Dễ |
| P-4 | Một người có nhiều vai; audit ghi vai đã dùng. Không nói chọn vai nào khi hai vai cùng được phép | Lấy vai đứng trước theo thứ tự cột của Bảng G1-4 | Dễ, nhưng dòng audit cũ không đổi |
| P-5 | Ô không có điều kiện, như chạy pipeline, sửa binding và duyệt pack, chỉ ghi "Có" | Người đó còn phải thấy được trace, theo luật về danh sách. Với trace `real`, Reviewer cũng phải có tên trong danh sách mới duyệt được pack | Dễ |

Theo Bảng 1, điểm đáng đọc kỹ nhất là P-2 và P-5, vì chúng quyết định ai làm được gì trên một trace. Ba điểm còn lại là cách làm.

## 3. Phạm vi của R1

Bảng G1-4 có mười bốn dòng. Bảng 2 xếp các dòng theo release. Cách đọc: một dòng ngoài R1 chưa có trong mã, nên chưa ai được làm việc đó.

**Bảng 2 - Các dòng của Bảng G1-4 theo release**

| Release | Dòng |
|---|---|
| R1, đã có trong mã | Mười dòng: xem pack `pseudonymized`, xem pack `raw`, sửa Scenario Pack, tải trace lên và chạy pipeline, tải trace gốc về, key, binding, duyệt và xuất bản, chọn `raw`, đọc audit |
| R2 | Mở phiên MCP; cho phép model cloud; cấp token MCP và quản lý cấu hình |
| R3 | Mở phiên Live |

Theo Bảng 2, dòng về key thuộc R1 vì R1 nhận key log của trace lab. Phần "quản lý cấu hình" đi cùng token MCP ở R2: ở R1, cấu hình là biến môi trường trên máy chủ, không có thao tác nào trong ứng dụng. Phép thử so tên của cả mười bốn dòng với SAD, nên một dòng mới trong SAD sẽ làm phép thử báo lỗi.

## 4. Phương án khác

Bảng 3 nêu phương án khác của các điểm có lựa chọn thật.

**Bảng 3 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| P-1 | Một port, có mã thật ở context Access, được đưa vào từng use case | Thêm một tham số cho mọi use case. Có port thì một adapter có thể đưa vào luật khác, trong khi SAD đòi đúng một hàm |
| P-2 | Trace `lab` là "của mình" với mọi Trace Custodian | Ít thao tác hơn cho trace lab. Nhưng hai loại trace theo hai luật, và trace lab có thể chứa key log |
| P-3 | Luôn trả 403 | Người ngoài danh sách biết được một trace thật có tồn tại |

Theo Bảng 3, P-2 là điểm có phương án khác gần ngang sức nhất. Khi chỉ có một Trace Custodian, hai phương án cho cùng kết quả.

## 5. Phần chưa làm

Hàm đã có, nhưng chưa use case nào gọi nó, vì API chưa biết người gọi là ai. Các phần sau thuộc work package khác:

- **R1-03b:** ghi audit event cho mỗi lần từ chối.
- **R1-03c:** đọc vai từ token, lưu danh sách người của trace, và gọi `authorize` trong các use case. Cho tới khi đó, API vẫn chỉ nhận trace `lab`.
- **R1-14b:** chỉ một tài khoản Reviewer, công tắc `PSIM_FOUR_EYES`, và lý do bắt buộc khi chọn `raw`.

## 6. Văn bản cần vá trong SAD

Các bản vá SAD của đợt 1 đi chung trong bản 1.20, nên pull request này không sửa SAD. Bảng 4 ghi đủ văn bản để người làm bản 1.20 chép vào. Cách đọc: cột "Chỗ" chỉ mục và câu hiện có trong bản 1.18; cột "Văn bản mới" là câu cần thêm hoặc thay.

**Bảng 4 - Văn bản cần vá trong SAD**

| Mã | Chỗ | Cách đổi | Văn bản mới |
|---|---|---|---|
| P-1 | B.4.2, ngay sau đoạn "Mười port ở cột "Chung" được nhiều context dùng" | Thêm một đoạn | Hàm chính sách về quyền cũng được mọi context dùng. Vì vậy nó nằm ở `psim_core/model/access.py`, không nằm trong context Access và Audit. Context đó vẫn giữ key và audit log. Lý do nằm ở ADR-PSIM-017, điểm P-1. |
| P-2 | G.1.2, luật "Danh sách của trace" | Thêm vào cuối luật | "Trace của mình" ở Bảng G1-4 là trace có tên người đó trong danh sách Trace Custodian, kể cả trace `lab`. Người khác thấy trace `lab`, nhưng không tải file gốc về, không gán key, và không mở pack `raw` của nó. |
| P-3 | G.1.2, đoạn "Nơi kiểm quyền", trước câu "Mọi lần từ chối đều sinh một audit event" | Thêm hai câu | Khi một trace `real` không có người gọi trong danh sách, câu trả lời giống hệt trace không tồn tại, với mã 404 theo Bảng B7-7. Mọi lần từ chối khác dùng mã 403. |
| P-4 | G.1.2, đoạn sau Bảng G1-4, sau câu "audit ghi vai nào đã được dùng cho từng thao tác" | Thêm một câu | Khi nhiều vai cùng cho phép, audit ghi vai đứng trước theo thứ tự cột của Bảng G1-4. |
| P-5 | G.1.2, luật "Danh sách của trace", sau phần của P-2 | Thêm hai câu | Mọi thao tác trên một trace đòi người gọi thấy được trace đó, kể cả khi ô của Bảng G1-4 chỉ ghi "Có". Vì vậy Reviewer phải có tên trong danh sách của một trace `real` mới duyệt được pack của nó. |

Theo Bảng 4, bản vá chạm hai part: B04 và G01. Không bảng nào của SAD đổi, nên phép thử đọc Bảng G1-4 vẫn đạt sau khi vá.
