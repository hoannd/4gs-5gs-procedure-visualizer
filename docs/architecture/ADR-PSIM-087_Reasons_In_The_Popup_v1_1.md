# ADR-PSIM-087 Câu lý do của No packet và Ciphered

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-087 |
| Version | 1.1 |
| Status | Proposed (CR-1 đến CR-6 đã duyệt ở bản 1.0; CR-7 đến CR-10 chờ duyệt) |
| Date | 2026-12-31 |
| Work package | R1-19b (`PSIM-155`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt CR-1 đến CR-6 ngày 2026-12-31; chưa duyệt CR-7 đến CR-10 |
| Bản vá của SAD | Văn bản ở Bảng 5. CR-1 đến CR-6 đã vào SAD 1.26; CR-7 đến CR-10 vào bản SAD sau đó, khi được duyệt |
| Thay đổi của bản 1.1 | Thêm Mục 5 với bốn điểm CR-7 đến CR-10, bù hai giới hạn đầu của Bảng 3 |
| Nguồn | SAD-PSIM-001 bản 1.25, mục C.3.10 và E.4.6; ADR-PSIM-052; ADR-PSIM-056; ADR-PSIM-079; ADR-PSIM-080 |

## 1. Bối cảnh

Khi một bước không có message đọc được, người xem cần biết vì sao. R1-19b hiện một câu cho mỗi mã lý do của Bảng E4-6, và mở sẵn tab có ích nhất. SAD đã cho câu của từng mã và luật chọn tab. Tài liệu này ghi sáu điểm mà SAD để ngỏ, cách mã đang làm, và lý do. Owner đã duyệt cả sáu điểm ngày 2026-12-31.

Cách tìm ra: tôi viết mã theo chữ của SAD, rồi thử từng mã trên một pack thật của lab, trong trình duyệt. Lab chỉ có vài mã, nên phép thử đổi lý do trong `bindings.json` của pack đó. Message NAS còn mã hoá lấy từ kết quả golden của trace `long/4g/nas-ciphered`.

Hình 1 vẽ cách popup chọn câu và tab. Cách đọc: đi từ trên xuống; mã CR là điểm ở Bảng 1.

```mermaid
flowchart TD
    A["Mở một bước, link không nêu tab"] --> B{"Biến thể có pack?"}
    B -->|"Không"| C{"Trace mạng lõi có thể có message này?"}
    C -->|"Có"| D["Câu của no_evidence, mở Spec"]
    C -->|"Không"| E["Câu của not_observable, mở Spec: CR-1"]
    B -->|"Có"| F{"Trạng thái của bước?"}
    F -->|"NO_PACKET"| G["Câu theo mã, mở Spec"]
    F -->|"CIPHERED"| H{"Có frame để chỉ?"}
    H -->|"Có"| I["Câu theo mã, mở Decoded: CR-5"]
    H -->|"Không"| J["Câu theo mã, mở Decoded không có cây: CR-4"]
    F -->|"BOUND hoặc BOUND_MULTI"| K["Không có câu, mở Decoded"]
```

**Hình 1 - Cách popup chọn câu lý do và tab**

Theo Hình 1, mọi bước không có message đọc được đều có một câu. Khi link có tên tab và tab đó dùng được, popup mở tab đó.

## 2. Quyết định

Bảng 1 nêu sáu điểm. Cách đọc: cột "SAD nói" là ý của bản 1.25; cột "Mã đang làm" là điều đã duyệt. Cả sáu điểm chỉ nằm ở web, nên đổi về sau đều dễ.

**Bảng 1 - Sáu điểm đã duyệt**

| Mã | SAD nói | Mã đang làm |
|---|---|---|
| CR-1 | Bảng E4-6: chưa có pack thì dùng câu của `no_evidence` | Bước trên giao diện vô tuyến dùng câu của `not_observable`, cả khi chưa có pack. Trace mạng lõi không bao giờ có message đó |
| CR-2 | Trang của biến thể chưa có pack nói "chưa có trace" | Biến thể không có signature, như 7a, có câu riêng: mạng lõi không nhận message nào, nên không trace nào có nó. ADR-PSIM-080 đã đề xuất việc này |
| CR-3 | `reason` là một mã của Bảng E4-6 | Người duyệt có thể ghi lý do bằng lời. Popup hiện nguyên lời đó. Câu của `role_conflict` nêu thêm tên lifeline |
| CR-4 | Bảng E4-7: với SBI, tab Decoded có hai đầu, tên server, phiên bản TLS, số record và kích thước | Tab Decoded chỉ có hai đầu và một câu giải thích. Pack chưa mang bốn giá trị còn lại |
| CR-5 | Bảng E4-7: vùng mã hoá ở tab Hex có hoa văn riêng; tab Spec không kèm giá trị | Hoa văn là các chấm, vẽ ở byte của node mà S8 ghi là `ciphered`. Hôm nay S8 chỉ ghi điều đó cho NAS của 5GS |
| CR-6 | Không nói câu lý do ở đâu khi mở message bao ngoài | Câu bị ẩn, vì nó nói về message của bước. Đây là cùng một luật với SM-4 của ADR-PSIM-079 |

Theo Bảng 1, hai điểm đáng đọc kỹ nhất là CR-4 và CR-5. Ở hai điểm này, popup hiện ít hơn SAD, vì dữ liệu của pack chưa đủ. Mục 4 nêu cách bù.

## 3. Các phương án khác

Bảng 2 so các điểm có lựa chọn thật. Cách đọc: cột cuối nêu lý do không chọn phương án đó.

**Bảng 2 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| CR-1 | Dùng `no_evidence` cho mọi bước | Người xem sẽ chờ một trace không bao giờ có |
| CR-2 | Thêm một trường vào lược đồ của nội dung | Lệnh build đã báo lỗi khi một biến thể có bước quan sát được mà thiếu signature, nên thiếu signature là đủ để biết |
| CR-4 | Thêm bốn giá trị vào pack ngay ở work package này | Đổi lược đồ của pack và kết quả golden; việc đó cần Owner cho phép riêng |
| CR-5 | Web tự tìm vùng mã hoá theo tên field | Tên field chỉ được nằm trong `content/` |

Theo Bảng 2, các lựa chọn cùng một hướng: nói đúng điều đã biết, và không đổi dữ liệu.

## 4. Giới hạn đã biết

Bảng 3 nêu ba giới hạn. Cách đọc: cột cuối là việc cần làm để bỏ giới hạn đó.

**Bảng 3 - Giới hạn**

| Giới hạn | Người xem thấy gì | Việc cần làm |
|---|---|---|
| Pack không có tóm tắt của kết nối TLS | Chỉ có hai đầu và lý do | Thêm bốn giá trị vào pack, và ghi lại golden |
| S8 không ghi `ciphered` cho phần mã hoá của NAS 4G | Tab Hex của message 4G không có chấm; node "Ciphered message" vẫn có trong cây | Sửa S8, và ghi lại golden |
| `make lab-evidence` không có pack nào có NAS mã hoá, vì các bước này cần một người xác nhận | Không ảnh hưởng người xem; phép thử dùng kết quả golden | Không cần |

Theo Bảng 3, hai việc đầu đều đổi golden, nên làm cùng một lần, ở một pull request riêng. Mục 5 nêu cách làm.

## 5. Bù hai giới hạn đầu

Mục này thêm ở bản 1.1. Nó nêu cách pack có tóm tắt của kết nối TLS, và cách message NAS của 4G có vùng mã hoá ở tab Hex. Bốn điểm dưới đây chờ Owner duyệt.

Hình 2 vẽ đường đi của tóm tắt TLS. Cách đọc: mỗi ô là một stage; chữ trên mũi tên là dữ liệu mà stage sau nhận.

```mermaid
flowchart LR
    A["S2 Probe"] -->|"số record và số byte của mỗi đợt hoạt động"| B["S7 Bind"]
    B -->|"kết nối của bước, có tên server thật"| C["S9 duyệt pack"]
    C -->|"tên server giả"| D["bindings.json"]
    D --> E["Popup, tab Decoded"]
```

**Hình 2 - Đường đi của tóm tắt kết nối TLS**

Theo Hình 2, tên server thật không ra khỏi máy chủ khi pack có chế độ `pseudonymized`.

Bảng 4 nêu bốn điểm. Cách đọc: cột "SAD nói" là ý của bản 1.25; cột "Mã đang làm" là điều chờ duyệt; cột cuối là phương án không chọn.

**Bảng 4 - Bốn điểm chờ duyệt**

| Mã | SAD nói | Mã đang làm | Phương án không chọn |
|---|---|---|---|
| CR-7 | Bảng E4-7: số record và kích thước trong khoảng thời gian của instance | S2 đếm record và byte cho mỗi đợt hoạt động của kết nối. S7 cộng các đợt có phần chung với procedure. Popup nói rõ rằng số này có thể gồm message của việc khác | Ghi thời điểm của từng record: đúng hơn, nhưng báo cáo của trace lớn dài thêm một dòng cho mỗi record |
| CR-8 | Bảng C3-13: hai đầu của kết nối | Mỗi bước gán theo khoảng thời gian có `hidden_connections` trong `bindings.json`: mọi kết nối hợp với bước. Hai đầu là tên node của Topology Map, không phải địa chỉ | Chỉ ghi kết nối đầu tiên: người xem tưởng chỉ có một |
| CR-9 | Mục C.9 không nói về tên server của TLS | Pack `pseudonymized` hiện tên giả, cùng một tên giả với tên đó trong message. Pack `raw` giữ tên thật. Catalog giữ tên thật để duyệt lại được | Bỏ tên server: mất một thông tin mà Bảng E4-7 đòi |
| CR-10 | Bảng E4-7: vùng của payload mã hoá có hoa văn riêng | `dissection.yaml` nêu node mà Wireshark tạo cho phần mã hoá của NAS 4G; S8 ghi `quality` của node đó là `ciphered` | Web tìm theo tên field: tên field chỉ được nằm trong `content/` |

Theo Bảng 4, điểm đáng đọc kỹ nhất là CR-7. Khi hai network function giữ một kết nối hoạt động liên tục, một đợt có thể dài hơn procedure nhiều, và con số khi đó là mức trên.

Ba hệ quả kỹ thuật đi cùng bốn điểm này. Phiên bản của engine giải mã lên 11, nên `manifest_id` và mọi mã tính từ nó đổi. Cơ sở dữ liệu có thêm một cột, ở migration 0013. S2 nay cũng thấy một frame có số record rõ bằng số record mã hoá; bản trước bỏ sót frame đó.

## 6. Hệ quả

Bảng 5 cho văn bản cần đổi trong SAD. Cách đọc: tìm chỗ ở cột thứ hai trong bản 1.25, rồi làm theo cột cuối.

**Bảng 5 - Văn bản cần đổi trong SAD**

| Mã | Chỗ | Văn bản mới |
|---|---|---|
| CR-1 | E04, mục E.4.6, sau Bảng E4-6 | Thêm: "Khi biến thể chưa có pack, bước không quan sát được dùng câu của `not_observable`; bước khác dùng câu của `no_evidence`." |
| CR-2 | E04, mục E.4.6, sau câu của CR-1 | Thêm: "Trang của một biến thể không có signature nói rằng không trace nào có nó." |
| CR-3 | E04, Bảng E4-6, dòng `role_conflict`, và sau bảng | Thêm tên lifeline vào cuối câu. Thêm: "Giá trị không có trong bảng là lời của người duyệt, và popup hiện nguyên lời đó." |
| CR-4 | E04, Bảng E4-7, dòng "Decoded", cột SBI | Thêm: "Pack cũ không có tóm tắt của kết nối; khi đó tab chỉ nêu hai đầu." |
| CR-5 | E04, Bảng E4-7, dòng "Hex", cột NAS | Thêm: "Vùng này là byte của node có `quality` là `ciphered`." |
| CR-6 | E04, mục E.4.7, đoạn "Message lồng nhau" | Thêm: "Câu lý do cũng bị ẩn." |

| CR-7 | E04, Bảng E4-7, dòng "Decoded", cột SBI; Z02, `tls.activity` | Đổi "trong khoảng thời gian của instance" thành "trong các đợt hoạt động có phần chung với instance". Thêm `records` và `size` vào `activity` |
| CR-8 | Z02, `bindings_json` | Thêm `hidden_connections`, với `client`, `server`, `server_name`, `version`, `records`, `size` |
| CR-9 | C09, mục C.9.2 | Thêm: "Tên server của một kết nối TLS được thay như tên của một node." |
| CR-10 | C04, mục C.4.5 | Thêm: "`content_field` nêu node của phần không đọc được; S8 ghi `quality` của nó là `ciphered`." |

Theo Bảng 5, CR-1 đến CR-6 chỉ đổi part E04. Bốn dòng cuối chỉ vào SAD sau khi Owner duyệt.
