# ADR-PSIM-078 Màn hình so sánh 4G và 5GS

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-078 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-31 |
| Work package | R1-18d (`PSIM-152`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả sáu điểm ngày 2026-12-31 |
| Bản vá của SAD | Văn bản ở Bảng 3; gom vào bản SAD kế tiếp, không sửa SAD ở pull request này |
| Nguồn | SAD-PSIM-001 bản 1.25, mục D.2.2, D.6.3, E.1.2 và E.3.7; ADR-PSIM-069; ADR-PSIM-073 |

## 1. Bối cảnh

R1-18d đặt diagram của 4G và của 5GS cạnh nhau, và đặt hai bước tương ứng trên cùng một hàng. Người xem thấy ngay thế hệ nào thêm bước, bỏ bước hoặc đổi thứ tự. Mục E.3.7 đã nêu cách căn hàng, nhưng để ngỏ sáu điểm. Tài liệu này ghi sáu điểm đó, cách mã đang làm, và lý do. Owner đã duyệt cả sáu điểm ngày 2026-12-31.

Cách tìm ra: tôi viết mã theo chữ của SAD, rồi chạy nó trên nội dung thật của sáu cặp biến thể đang có: 1a, 2a, 3a, 4a, 5a và 9a. Mỗi chỗ phải chọn thành một điểm ở đây.

Hình 1 vẽ cách trang chọn chỗ cho một bước. Cách đọc: đi từ trên xuống; mỗi hình thoi là một câu hỏi, và mã CM là điểm ở Bảng 1.

```mermaid
flowchart TD
    A["Mọi màn hình của biến thể thành một danh sách bước: CM-1"] --> B{"Bước có cặp ở bên kia?"}
    B -->|"Không"| C["Nằm giữa hai hàng chung, không có vạch"]
    B -->|"Có, một bên nêu là đủ: CM-3"| D{"Cặp bắt chéo một cặp đã giữ?"}
    D -->|"Không"| E["Hai bước cùng hàng, vạch ngang nối ở giữa: CM-4"]
    D -->|"Có"| F["Mỗi bước ở chỗ của bên mình, vạch chéo đứt nét: CM-4"]
```

**Hình 1 - Cách chọn chỗ cho một bước trong màn hình so sánh**

Theo Hình 1, một bước không bao giờ bị giấu vì không có cặp. Nó vẫn ở đúng thứ tự của bên mình, và việc thiếu vạch nối cho biết bên kia không có bước đó.

## 2. Quyết định

Bảng 1 nêu sáu điểm. Cách đọc: cột "SAD nói" là ý của bản 1.25; cột "Mã đang làm" là điều đã duyệt. Cả sáu điểm chỉ nằm ở web, nên đổi về sau không chạm dữ liệu.

**Bảng 1 - Sáu điểm đã duyệt**

| Mã | SAD nói | Mã đang làm |
|---|---|---|
| CM-1 | Bảng E1-2: `/c/<variant>`, không có màn hình. Không nói về biến thể có nhiều màn hình | Trang nối mọi màn hình của biến thể từ trên xuống. Tiêu đề phase có thêm tên màn hình khi biến thể có từ hai màn hình |
| CM-2 | Bảng E1-2: tham số `step` | `step` là khoá đầy đủ, ví dụ `5g/4a/main/s7`, vì cả hai bên đều có bước `s7`. Biến thể trong đường dẫn chỉ quyết định bên nào hiện trên cửa sổ hẹp |
| CM-3 | Hình E3-3: hai bước trỏ tới nhau | Một bên trỏ là đủ. `4g/1a` là cặp của cả `5g/1a` và `5g/1b`, mà một bước chỉ có một `counterpart`, nên các bước của `4g/1a` để trống trường này |
| CM-4 | Hình E3-3: chỉ cặp bắt chéo có đường nối | Cặp cùng hàng cũng có vạch ngang. Khi có nhiều tập cặp lớn bằng nhau, tập có cặp đứng trước ở bên 4G được giữ. Bước nằm trong phase đã gập không tính vào việc căn hàng |
| CM-5 | Mục E.3.7: chọn đồng bộ, và nút chuyển popup sang bước tương ứng | Thêm phím mũi tên trái và phải để sang bước tương ứng. Mũi tên lên và xuống ở lại một bên. Nút chuyển nằm ở đầu popup |
| CM-6 | Không nói về pack và các công cụ khác | Mỗi bên dùng pack mặc định. Trang có mức phóng và gập phase. Trang không có ô tìm, bộ lọc, ẩn lifeline, bộ chọn pack và dạng danh sách; link "Mở riêng hình này" đưa người xem về màn hình có đủ các công cụ đó |

Theo Bảng 1, điểm đáng đọc kỹ nhất là CM-3. Nếu đòi cả hai bên trỏ tới nhau, màn hình so sánh của case 1 không có cặp nào, dù `5g/1a` đã nêu 17 cặp.

## 3. Các phương án khác

Bảng 2 so các điểm có lựa chọn thật. Cách đọc: cột cuối nêu lý do không chọn phương án đó.

**Bảng 2 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| CM-1 | So từng màn hình một | `4g/1a` có ba màn hình và `5g/1a` có hai. Màn hình `registration` của 5GS ứng với cả `session` và `completion` của 4G |
| CM-2 | Giữ `step=s7`, và lấy bên từ đường dẫn | `s7` cũng trùng giữa các màn hình của một biến thể, nên vẫn phải thêm tên màn hình |
| CM-3 | Cho `counterpart` nhận nhiều giá trị | Phải đổi DSL, lược đồ và nội dung đã duyệt, chỉ để ghi điều mà bên 5GS đã nói |
| CM-4 | Không vẽ vạch cho cặp cùng hàng | Hai bước không có cặp có thể tình cờ nằm ngang nhau. Người xem sẽ tưởng chúng tương ứng |

Theo Bảng 2, lý do chung là không để hình nói điều mà nội dung không nói, và không sửa nội dung đã duyệt khi chưa cần.

## 4. Giới hạn đã biết

Có ba giới hạn. Thứ nhất, `5g/1b` không có `counterpart` ở mức biến thể, nên không có màn hình so sánh. Vì vậy phần tạo phiên của `4g/1a` đứng một mình khi so với `5g/1a`. Thứ hai, thứ tự lifeline lấy từ nội dung, không từ Bảng D2-3, vì bảng đó chưa có trong file dữ liệu nào. Sáu cặp hiện nay đều đã để MME và AMF ở cột thứ ba. Thứ ba, hai diagram trong một cửa sổ có chữ nhỏ hơn, nhất là khi popup đang mở; người xem có thể phóng to.

## 5. Hệ quả

Bảng 3 cho văn bản cần đổi trong SAD. Cách đọc: tìm chỗ ở cột thứ hai trong bản 1.25, rồi làm theo cột cuối.

**Bảng 3 - Văn bản cần đổi trong SAD**

| Mã | Chỗ | Văn bản mới |
|---|---|---|
| CM-1 | E03, mục E.3.7, sau câu "Nó có route riêng" | Thêm: "Mọi màn hình của biến thể được nối từ trên xuống thành một diagram." |
| CM-2 | E01, Bảng E1-2, dòng `/c/<variant>` | Đổi `step` thành "`step`, là khoá đầy đủ của bước, ví dụ `5g/4a/main/s7`" |
| CM-3 | E03, Hình E3-3, ô B | "Lấy các cặp bước mà ít nhất một bên có counterpart trỏ tới bên kia" |
| CM-3 | D06, Bảng D6-3, dòng "Tương ứng" | Thêm: "Trừ bước có hai bước cùng trỏ tới nó từ hai biến thể, như 4g/1a." |
| CM-4 | E03, mục E.3.7, sau Hình E3-3 | Thêm: "Cặp cùng hàng có vạch ngang, và cặp bắt chéo có vạch chéo đứt nét. Bước trong phase đã gập không tính vào việc căn hàng." |
| CM-5 | E03, mục E.3.7, ý "Chọn đồng bộ" | Thêm: "Mũi tên trái và phải sang bước tương ứng ở bên kia." |
| CM-6 | E03, mục E.3.7, sau ba hành vi | Thêm: "Mỗi bên dùng pack mặc định. Trang chỉ có mức phóng và gập phase; các công cụ khác ở màn hình Scenario của từng bên." |

Theo Bảng 3, thay đổi nằm ở ba part của SAD, và không đổi lược đồ nào.
