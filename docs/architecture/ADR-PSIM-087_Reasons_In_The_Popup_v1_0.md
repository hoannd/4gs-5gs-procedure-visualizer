# ADR-PSIM-087 Câu lý do của No packet và Ciphered

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-087 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-31 |
| Work package | R1-19b (`PSIM-155`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả sáu điểm ngày 2026-12-31 |
| Bản vá của SAD | Văn bản ở Bảng 4; gom vào bản SAD kế tiếp, không sửa SAD ở pull request này |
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

Theo Bảng 3, hai việc đầu đều đổi golden, nên có thể làm cùng một lần. Chúng hợp với pull request sẽ thêm trường `wireshark` của ADR-PSIM-085.

## 5. Hệ quả

Bảng 4 cho văn bản cần đổi trong SAD. Cách đọc: tìm chỗ ở cột thứ hai trong bản 1.25, rồi làm theo cột cuối.

**Bảng 4 - Văn bản cần đổi trong SAD**

| Mã | Chỗ | Văn bản mới |
|---|---|---|
| CR-1 | E04, mục E.4.6, sau Bảng E4-6 | Thêm: "Khi biến thể chưa có pack, bước không quan sát được dùng câu của `not_observable`; bước khác dùng câu của `no_evidence`." |
| CR-2 | E04, mục E.4.6, sau câu của CR-1 | Thêm: "Trang của một biến thể không có signature nói rằng không trace nào có nó." |
| CR-3 | E04, Bảng E4-6, dòng `role_conflict`, và sau bảng | Thêm tên lifeline vào cuối câu. Thêm: "Giá trị không có trong bảng là lời của người duyệt, và popup hiện nguyên lời đó." |
| CR-4 | E04, Bảng E4-7, dòng "Decoded", cột SBI | Thêm: "Khi pack chưa có tóm tắt của kết nối, tab chỉ nêu hai đầu." |
| CR-5 | E04, Bảng E4-7, dòng "Hex", cột NAS | Thêm: "Vùng này là byte của node có `quality` là `ciphered`." |
| CR-6 | E04, mục E.4.7, đoạn "Message lồng nhau" | Thêm: "Câu lý do cũng bị ẩn." |

Theo Bảng 4, mọi đổi nằm ở part E04. Dòng CR-4 được bỏ khi pack có tóm tắt của kết nối.
