# ADR-PSIM-076 Bộ chọn pack và dải outcome

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-076 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-31 |
| Work package | R1-18c (`PSIM-151`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả sáu điểm ngày 2026-12-31 |
| Bản vá của SAD | Văn bản ở Bảng 3; gom vào bản SAD kế tiếp, không sửa SAD ở pull request này |
| Nguồn | SAD-PSIM-001 bản 1.24, mục B.7.5, C.7.8, C.8.6, E.1.2 và E.3.4; ADR-PSIM-059; ADR-PSIM-061 |

## 1. Bối cảnh

Một biến thể có thể có nhiều Evidence Pack, từ nhiều trace hoặc với các kết cục khác nhau. R1-18c cho người xem đổi pack ngay trên diagram. Khi procedure của pack thất bại hoặc hết giờ chờ, một dải ở đầu trang nói điều đó. SAD đã nêu hai phần này, nhưng để ngỏ năm điểm. Điểm thứ sáu là một lỗi vẽ chữ, tìm ra khi soạn nội dung của `5g/5a`: tên timer "T3512" bị ngắt thành hai dòng. Tài liệu này ghi sáu điểm đó, cách mã đang làm, và lý do. Owner đã duyệt cả sáu điểm ngày 2026-12-31.

Cách tìm ra: tôi viết mã theo chữ của SAD, rồi thử với hai pack thật của `4g/3a`, làm từ hai trace lab. Mỗi chỗ phải chọn thành một điểm ở đây.

Hình 1 vẽ điều xảy ra khi người xem chọn một pack. Cách đọc: đi từ trên xuống; mã PK là điểm ở Bảng 1.

```mermaid
flowchart TD
    A["Người xem chọn một pack trong danh sách: PK-1"] --> B{"Đó là pack mặc định?"}
    B -->|"Có"| C["Link bỏ tham số pack: PK-2"]
    B -->|"Không"| D["Link có mã của pack: PK-2"]
    C --> E["Bước và tab được giữ, node của cây IE bị bỏ: PK-3"]
    D --> E
    E --> F["Diagram ở lại, mũi tên và popup đổi theo pack: PK-4"]
    F --> G{"Outcome là failure hoặc timeout?"}
    G -->|"Có"| H["Hiện dải thông báo: PK-5"]
    G -->|"Không"| I["Không có dải"]
```

**Hình 1 - Điều xảy ra khi người xem chọn một pack**

Theo Hình 1, link luôn đổi trước, rồi trang đổi theo link. Vì vậy nút quay lại của trình duyệt đưa người xem về pack trước, và người nhận link thấy đúng pack đã chọn.

## 2. Quyết định

Bảng 1 nêu sáu điểm. Cách đọc: cột "SAD nói" là ý của bản 1.24; cột "Mã đang làm" là điều đã duyệt. Cả sáu điểm chỉ nằm ở web, nên đổi về sau đều dễ và không chạm dữ liệu.

**Bảng 1 - Sáu điểm đã duyệt**

| Mã | SAD nói | Mã đang làm |
|---|---|---|
| PK-1 | Mục E.3.4: danh sách có pack mặc định, và các pack khác kèm nhãn và outcome | Pack mặc định đứng đầu. Pack `superseded` chỉ có trong danh sách khi link đang mở nó. Pack `raw` không bao giờ có. Pack không có nhãn thì hiện mã; hai pack trùng nhãn thì hiện thêm mã. Danh sách ẩn khi chỉ có một pack để chọn |
| PK-2 | Bảng B7-5: link không có `pack` thì mở pack mặc định | Chọn pack mặc định thì link bỏ `pack`. Link ngắn đó mở pack mặc định của lúc được mở, không phải của lúc được chép |
| PK-3 | Mục E.1.2: mọi lựa chọn nằm trong URL. Không nói điều gì được giữ khi đổi pack | Giữ màn hình, bước và tab. Bỏ `ie`, vì cùng một đường trong cây của message khác có thể chỉ tới một node khác. Mỗi lần chọn là một mục trong lịch sử của trình duyệt |
| PK-4 | Mục E.3.4: chỉ lớp trạng thái đổi, diagram không đổi | Diagram và popup cũ ở lại cho tới khi đọc xong pack mới. Trong lúc đó có chữ "Đang tải…" cạnh danh sách. Mức phóng, phần đã gập và tiêu điểm được giữ |
| PK-5 | Mục E.3.4: dải nêu outcome ở dạng dễ đọc, cho `failure` và `timeout` | Dải có một câu cho mỗi loại, rồi dấu hiệu ở dạng mã, ví dụ `nas-eps.AttachReject:15`. `late` và `incomplete` không có dải; chúng chỉ hiện trong danh sách |
| PK-6 | Bảng E3-1: chỉ mũi tên nới cột. Không nói về tên timer | Một từ trong tên timer không bao giờ bị cắt; cột nới thêm khi thiếu chỗ. Trong hộp, một từ quá dài được cắt sau dấu gạch nối, gạch dưới hoặc gạch chéo, ví dụ "CM-" rồi "CONNECTED" |

Theo Bảng 1, điểm đáng đọc kỹ nhất là PK-2, vì nó quyết định một link đã gửi đi mở ra điều gì. Người muốn giữ đúng pack mặc định của hôm nay cần link đầy đủ. Nút chép link đầy đủ thuộc R1-19e.

## 3. Các phương án khác

Bảng 2 so các điểm có lựa chọn thật. Cách đọc: cột cuối nêu lý do không chọn phương án đó.

**Bảng 2 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| PK-1 | Luôn liệt kê cả pack `superseded` | Bản cũ của cùng một lần chạy dễ bị nhầm với một trace khác |
| PK-2 | Ghi mã của pack mặc định vào link | Mọi link chép từ trang sẽ dừng ở bản cũ khi có pack tốt hơn, trái với ý của link ngắn ở mục B.7.5 |
| PK-3 | Đóng popup khi đổi pack | Người xem không so được cùng một message giữa hai pack |
| PK-5 | Có dải cho cả `incomplete` | `incomplete` nghĩa là hệ thống không biết procedure kết thúc ra sao, theo mục C.7.8. Một dải cảnh báo sẽ làm người xem tin vào một lỗi không có thật |

Theo Bảng 2, các lựa chọn đều nghiêng về một hướng: giữ chỗ đang đọc, và không nói quá điều trace cho thấy.

## 4. Giới hạn đã biết

Có hai giới hạn. Thứ nhất, chưa có trace lab nào cho outcome `failure` hoặc `timeout`, vì failure signature thuộc R2. Dải thông báo vì vậy chỉ được thử bằng file của một pack thật mà phép thử đã sửa. Thứ hai, dải chưa nêu tên của mã cause, ví dụ tên của cause số 15. Mục C.7.8 muốn tra tên đó từ Message Spec Catalog, nhưng catalog chưa có danh sách giá trị của cause. Việc này nên đi cùng failure signature ở R2.

## 5. Hệ quả

Bảng 3 cho văn bản cần đổi trong SAD. Cách đọc: tìm chỗ ở cột thứ hai trong bản 1.24, rồi làm theo cột cuối.

**Bảng 3 - Văn bản cần đổi trong SAD**

| Mã | Chỗ | Văn bản mới |
|---|---|---|
| PK-1 | E03, mục E.3.4, ý "Bộ chọn pack" | Thêm: "Pack mặc định đứng đầu. Pack `superseded` chỉ có trong danh sách khi link đang mở nó. Danh sách ẩn khi chỉ có một pack để chọn." |
| PK-2, PK-3 | E03, mục E.3.4, ý "Bộ chọn pack" | Thêm: "Chọn pack thì link đổi: `pack` có mã của pack, hoặc bị bỏ khi đó là pack mặc định. Bước và tab được giữ; `ie` bị bỏ." |
| PK-4 | E03, mục E.3.4, ý "Bộ chọn pack" | Thêm: "Diagram và popup cũ ở lại cho tới khi đọc xong pack mới." |
| PK-5 | E03, mục E.3.4, ý "Bộ chọn pack" | Thêm: "Dải nêu dấu hiệu ở dạng mã. Tên của cause có ở R2, cùng failure signature. Outcome `late` và `incomplete` không có dải." |
| PK-6 | E03, mục E.3.1, sau Bảng E3-1 | Thêm: "Tên timer cũng nới cột, để không từ nào bị cắt. Từ quá dài trong hộp được cắt sau dấu gạch nối, gạch dưới hoặc gạch chéo." |

Theo Bảng 3, cả sáu điểm chỉ thêm câu vào E03. `make lab-evidence` cũng có thêm một pack thứ hai của `4g/3a`, làm từ trace `4g/one-ue`, để mọi phép thử về chọn pack chạy trên dữ liệu thật của lab.
