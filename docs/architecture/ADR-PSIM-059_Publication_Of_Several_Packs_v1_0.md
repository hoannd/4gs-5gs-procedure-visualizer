# ADR-PSIM-059 Xuất bản nhiều Evidence Pack: pack mặc định, gỡ pack và kích hoạt nội dung

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-059 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-30 |
| Work package | R1-12c (`PSIM-121`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả sáu điểm ngày 2026-12-30 |
| Bản vá của SAD | Chưa làm; văn bản ở Mục 6 |
| Nguồn | SAD-PSIM-001 bản 1.22, mục B.5.3, B.7.2, B.7.4, C.8.6, E.5.6 và G.2.1; ADR-PSIM-014 |

## 1. Bối cảnh

Trước work package này, `psim publish` đủ dùng cho một pack của mỗi biến thể. R1 cần nhiều pack: từ nhiều trace, và với nhiều outcome. SAD đã nêu bố cục và thứ tự ghi, nhưng để ngỏ sáu điểm về cách các pack ảnh hưởng nhau. Tài liệu này nêu cách mã đang làm ở sáu điểm đó.

Người xem chỉ thấy pack qua hai file con trỏ: `evidence/index.json` và `current.json`. Vì vậy mọi quyết định dưới đây là quyết định về hai file đó.

Hình 1 vẽ bốn lệnh và phần dữ liệu mà mỗi lệnh đổi. Cách đọc: mũi tên đi từ lệnh tới thứ nó ghi.

**Hình 1 - Bốn lệnh và dữ liệu mà chúng đổi**

```mermaid
flowchart LR
    PUB["psim publish"] --> FILES["Thư mục của pack trong publish"]
    PUB --> INDEX["evidence/index.json"]
    WD["psim pack withdraw"] --> INDEX
    WD --> FILES
    DEF["psim pack set-default"] --> INDEX
    ACT["psim content activate"] --> CUR["current.json: content_rev"]
    INDEX --> VER["current.json: evidence_version"]
```

Theo Hình 1, ba lệnh đầu đổi danh sách pack, và chỉ `psim content activate` đổi nội dung mà người xem thấy.

## 2. Quyết định

Bảng 1 nêu sáu điểm. Cách đọc: cột "SAD nói" là điều có ở SAD 1.22; cột "Mã đang làm" là quyết định mà Owner đã duyệt ngày 2026-12-30.

**Bảng 1 - Sáu quyết định**

| Mã | SAD nói | Mã đang làm |
|---|---|---|
| J-1 | Xuất bản ghi `current.json` sau cùng. Kích hoạt nội dung là một lệnh riêng | `psim publish` chỉ đặt `content_rev` ở lần xuất bản đầu tiên. Sau đó chỉ `psim content activate <content_rev>` đổi nó |
| J-2 | Reviewer chọn có đặt pack mới làm mặc định hay không | Pack mới không thay một pack mặc định đang có outcome `success`, trừ khi có `--make-default`. Bảng 2 nêu đủ các trường hợp |
| J-3 | Pack cũ thành `superseded` khi có pack mới | Khi pack mới bị gỡ, pack cũ mà nó đã thay trở lại `published`. Nếu pack bị gỡ là mặc định thì pack cũ thành mặc định |
| J-4 | Gỡ pack là xoá khỏi chỉ mục và khỏi thư mục publish | Ghi hai con trỏ trước, rồi xoá file, rồi đổi catalog. Binding của pack bị gỡ có trạng thái `superseded`. Không xuất bản lại được cùng bộ binding đó |
| J-5 | Không nêu hai lệnh chạy cùng lúc | Mỗi lúc chỉ một lệnh được đổi thư mục publish. Lệnh sau chờ lệnh trước. Người xem không phải chờ |
| J-6 | Kiểm đủ file trước khi đổi con trỏ | `psim content activate` đọc mọi biến thể và mọi Spec Entry của bản build. Thiếu một file, hoặc bản build có đuôi `-dirty`, thì lệnh từ chối |

Theo Bảng 1, J-1 và J-2 đổi hành vi của lệnh đang có. J-3 và J-4 là hành vi mới mà người duyệt sẽ thấy. Hai điểm còn lại chỉ bảo vệ dữ liệu.

Bảng 2 nêu pack nào là mặc định sau mỗi việc. Cách đọc: tìm việc ở cột đầu và tình trạng ở cột giữa.

**Bảng 2 - Luật chọn pack mặc định**

| Việc | Tình trạng | Pack mặc định sau đó |
|---|---|---|
| Xuất bản | Biến thể chưa có pack | Pack mới |
| Xuất bản | Pack mới thay chính pack mặc định, vì cùng một lần chạy | Pack mới |
| Xuất bản | Mặc định có outcome lỗi, pack mới là `success` | Pack mới |
| Xuất bản | Mọi trường hợp khác | Không đổi, trừ khi có `--make-default` |
| Gỡ | Pack bị gỡ không phải mặc định | Không đổi |
| Gỡ | Pack bị gỡ là mặc định, và nó đã thay một pack cũ | Pack cũ đó |
| Gỡ | Pack bị gỡ là mặc định, không có pack cũ | Pack `success` mới nhất; không có thì pack mới nhất; không còn pack thì biến thể không có bằng chứng |

Theo Bảng 2, lựa chọn của người duyệt chỉ mất khi pack được chọn bị thay hoặc bị gỡ. `psim pack set-default` từ chối một pack `superseded`, vì đã có bản mới hơn của cùng lần chạy.

Lý do của các điểm khó thấy:

- **J-1.** Trước đây mỗi lần xuất bản đặt `content_rev` theo pack. Với nhiều pack, xuất bản một pack được bind với nội dung cũ sẽ đưa mọi người xem về nội dung cũ. Web vẫn nối binding với bước bằng step id, nên pack của một bản nội dung khác vẫn mở được. Khi hai bản khác nhau, `psim publish` in một dòng nhắc.
- **J-2.** Với luật cũ, pack `success` nào mới nhất cũng thành mặc định. Người duyệt chọn một pack để dạy học, rồi mất lựa chọn đó khi có thêm một trace.
- **J-3.** `superseded` nghĩa là "đã có bản mới". Khi bản mới không còn, câu đó sai. Pack cũ cũng đã được một người duyệt. Lệnh gỡ in ra pack mà biến thể đang hiện, để người gỡ thấy ngay và gỡ tiếp nếu cần.

Kèm theo có tuỳ chọn `--label` của `psim publish`, theo mục E.5.6. Nhãn dài tối đa 80 ký tự và hiện cho mọi người xem.

## 3. Kết quả khi lệnh bị ngắt

Mục này nêu phép thử của điều kiện nghiệm thu: ngắt giữa lúc ghi thì người xem vẫn thấy bản cũ đủ file.

Phép thử `it_publication.py` dùng ổ đĩa và PostgreSQL thật. Nó dừng lệnh trước từng bước ghi, lần lượt từ bước đầu tới bước cuối. Sau mỗi lần dừng, nó đọc thư mục publish như web: hai con trỏ, mọi biến thể, và mọi file của mọi pack kèm mã băm. Hình 2 vẽ thứ tự ghi của lệnh gỡ. Cách đọc: đi từ trên xuống.

**Hình 2 - Thứ tự ghi khi gỡ một pack**

```mermaid
sequenceDiagram
    participant W as psim pack withdraw
    participant R as Thư mục publish
    participant K as Catalog
    W->>R: Giữ khoá
    W->>R: Ghi index.json không còn pack
    W->>R: Ghi current.json
    W->>R: Xoá thư mục của pack
    W->>K: Pack cũ trở lại published
    W->>K: Pack bị gỡ thành withdrawn
```

Theo Hình 2, trước khi file bị xoá thì không con trỏ nào còn chỉ tới chúng. Phép thử đạt ở mọi điểm dừng của ba lệnh `publish`, `withdraw` và `activate`: người xem thấy trọn bản cũ hoặc trọn bản mới. Chạy lại cùng lệnh thì lệnh đi tiếp tới kết quả đúng, cả ở catalog.

## 4. Các phương án khác

Bảng 3 nêu các phương án không chọn. Cách đọc: mỗi dòng là một phương án cho một điểm của Bảng 1.

**Bảng 3 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| J-1 | Mỗi lần xuất bản kích hoạt nội dung của pack | Một pack cũ kéo mọi người xem về nội dung cũ |
| J-2 | Pack `success` mới nhất luôn là mặc định | Mất lựa chọn của người duyệt mà không ai biết |
| J-3 | Sau khi gỡ, biến thể không có pack mặc định | Người học mất bằng chứng, dù còn một pack đã được duyệt |
| J-4 | Cho xuất bản lại pack đã gỡ bằng cùng lệnh | Một pack bị gỡ vì lộ dữ liệu có thể quay lại do chạy lại một script |
| J-5 | Khoá trong PostgreSQL | `set-default` và `activate` chỉ đổi file; khoá file cho phép chúng chạy khi database dừng |
| J-6 | Chỉ kiểm thư mục có tồn tại | Bản chép lên máy chủ có thể dừng giữa chừng |

Theo Bảng 3, các phương án khác thường ít mã hơn, nhưng để người xem thấy một thay đổi mà không ai chủ ý làm.

## 5. Hệ quả và giới hạn

Phần này nêu điều các work package sau cần biết.

- **Quyền và audit.** Bốn lệnh này chưa kiểm vai và chưa ghi audit. R1-14a và R1-14b làm phần đó.
- **Gỡ nhầm.** Pack đã gỡ không xuất bản lại được với cùng instance và cùng `content_rev`. Cần bind lại với một bản nội dung khác. R1-14a có thể thêm `publish` theo mã pack.
- **Nhãn.** Bộ lọc riêng tư chưa quét nhãn. R1-13d cần quét cả trường `label` của `index.json`.
- **Trình duyệt đang mở.** Người đang xem một pack vừa bị gỡ sẽ gặp lỗi khi mở popup chưa tải, cho tới khi tải lại trang.
- **`install.sh --content`.** Tuỳ chọn này vẫn thay cả danh sách pack và không dùng khoá. Máy đã tự xuất bản pack thì chép `scenario/` và `spec/`, rồi dùng `psim content activate`.
- **Khoá.** Khoá là file `.locks/publish` trong thư mục dữ liệu. Nó chỉ có tác dụng khi mọi lệnh chạy trên cùng một máy chủ, đúng với cách triển khai hiện nay.

Không giới hạn nào ở trên làm người xem thấy một pack thiếu file.

## 6. Văn bản cần đổi trong SAD

Bảng 4 nêu các câu cần đổi, để người viết bản vá SAD chép vào khi ADR được duyệt. Cách đọc: "Thêm" nghĩa là giữ câu cũ và viết câu mới ngay sau nó.

**Bảng 4 - Câu cần đổi trong SAD**

| Điểm | Vị trí | Đổi thành |
|---|---|---|
| J-1 | Mục B.7.4, sau đoạn "Theo Hình B7-2" | Thêm: "Xuất bản một pack giữ nguyên `content_rev` của `current.json`, trừ lần xuất bản đầu tiên. Lệnh `psim content activate` đổi nó, sau khi đọc đủ mọi file của bản build." |
| J-2 | Mục C.8.6, đoạn "Xuất bản" | Thêm: "Pack mới thành mặc định khi biến thể chưa có pack, khi nó thay chính pack mặc định, hoặc khi nó là `success` và pack mặc định thì không. Trường hợp khác cần người duyệt yêu cầu." |
| J-3 | Mục C.8.6, đoạn "Gỡ một pack" | Thêm: "Pack cũ mà nó đã thay trở lại `published`." |
| J-3 | Hình B5-2 | Thêm mũi tên từ `superseded` về `published`: "pack mới bị gỡ" |
| J-4 | Mục C.8.6, đoạn "Gỡ một pack" | Đổi "`superseded` hoặc bị rút" thành "`withdrawn`". Thêm: "Hai con trỏ được ghi trước khi file bị xoá. Bộ binding của pack đã gỡ không xuất bản lại được." |
| J-4 | Hình B5-2 | Đổi nhãn "có pack mới thay thế" thành "có pack mới thay thế, hoặc pack bị gỡ" |
| J-5 | Mục B.7.4, sau đoạn "Theo Hình B7-2" | Thêm: "Mỗi lúc chỉ một lệnh đổi thư mục publish; lệnh khác chờ." |
| J-6 | Mục G.2.1, "Đường của nội dung" | Đổi "được kích hoạt bằng một lệnh" thành "được kích hoạt bằng `psim content activate <content_rev>`" |

Theo Bảng 4, hai câu và một nhãn cũ bị đổi; các dòng khác chỉ thêm. Lược đồ ở Phụ lục Z.2 không đổi.
