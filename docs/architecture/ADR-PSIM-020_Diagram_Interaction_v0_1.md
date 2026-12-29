# ADR-PSIM-020 Tương tác trên sequence diagram

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-020 |
| Version | 0.1 |
| Status | Proposed |
| Date | 2026-12-29 |
| Work package | R1-18a (`PSIM-149`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), chưa duyệt |
| Bản vá của SAD | Bản kế tiếp sau SAD-PSIM-001 bản 1.18, chỉ sau khi Owner duyệt |

## 1. Bối cảnh

R1-18a thêm phím tắt, zoom, kéo, chọn bước và tải trước, theo mục E.3.6 và E.1.4 của SAD-PSIM-001 bản 1.18. Khi viết mã, có tám điểm mà SAD để ngỏ, hoặc hai chỗ của SAD nói khác nhau. Tài liệu này ghi tám điểm đó để Owner duyệt hoặc đổi. Chưa điểm nào được coi là đã chốt.

Cách tìm ra: tôi viết mã theo chữ của SAD, rồi đi hết `4g/3a` và `5g/3a` chỉ bằng bàn phím, trên cửa sổ rộng và cửa sổ hẹp. Mỗi chỗ phải chọn thành một điểm ở đây.

Hình 1 vẽ nơi giữ tiêu điểm, vì đây là phần khó nhất. Tiêu điểm là phần tử đang nhận phím. Cách đọc: mỗi mũi tên là một phím; mã KB là điểm ở Bảng 1.

```mermaid
flowchart LR
    D["Tiêu điểm ở bước trên diagram, popup mở bên cạnh"]
    T["Tiêu điểm ở tiêu đề popup"]
    X["Tiêu điểm ở bước, popup đã đóng"]
    D -->|"Mũi tên lên, xuống: KB-1"| D
    D -->|"Enter"| T
    T -->|"Mũi tên lên, xuống: KB-2"| D
    T -->|"Escape"| X
    D -->|"Escape"| X
```

**Hình 1 - Tiêu điểm khi đọc một procedure bằng bàn phím**

Theo Hình 1, mũi tên lên và xuống luôn đi tiếp được, dù tiêu điểm ở diagram hay ở tiêu đề popup. Vì vậy người xem giữ popup mở và đọc từng message, đúng ý của mục E.3.6.

## 2. Đề xuất

Bảng 1 nêu tám điểm. Cách đọc: cột "SAD nói" là chữ của bản 1.18; cột "Mã đang làm" là đề xuất; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Tám điểm chờ duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| KB-1 | Mục E.3.6: giữ popup mở và bấm mũi tên xuống. ADR-PSIM-015: popup nhận tiêu điểm khi mở | Khi bước được chọn bằng mũi tên, Home hoặc End, tiêu điểm ở lại bước đó. Enter đưa tiêu điểm vào popup. Bấm chuột và mở link thì như cũ | Dễ |
| KB-2 | Mục E.3.6: phím chỉ có tác dụng khi tiêu điểm nằm trên diagram | Có một ngoại lệ: mũi tên lên và xuống cũng chạy khi tiêu điểm ở tiêu đề popup. Trên cửa sổ hẹp, popup phủ trang, nên đây là cách duy nhất để đi tiếp | Dễ |
| KB-3 | Mục E.3.6: zoom quanh vị trí con trỏ. Không nói thao tác nào | Ctrl và con lăn, hoặc chụm hai ngón trên touchpad. Chỉ con lăn thì cuộn như thường | Dễ |
| KB-4 | Mục E.3.6: kéo bằng chuột hoặc bằng hai ngón tay | Chuột kéo hình. Touchpad và màn hình cảm ứng dùng phép cuộn có sẵn của trình duyệt. Chưa có chụm hai ngón riêng cho diagram trên màn hình cảm ứng | Dễ |
| KB-5 | Mục E.3.6: ba nút của mức phóng. Không nói mức lúc mở và giới hạn | Mở ở kích thước thật, như trước. Hai mức "vừa" tự theo khung khi popup mở hoặc cửa sổ đổi. Giới hạn từ 10 đến 400 phần trăm. Khung của diagram luôn rộng hết chỗ có, để không đổi cỡ khi zoom | Dễ |
| KB-6 | Mục E.1.4: tải trước khi con trỏ dừng trên một bước | "Dừng" là 100 ms. Bước nhận tiêu điểm thì tải ngay. Con trỏ lướt qua thì không tải | Dễ |
| KB-7 | Bảng E3-5: phím L chuyển sang danh sách. Không nói phím nào chạy trong danh sách | Các phím chọn bước, đổi màn hình, Enter, Escape và L cũng chạy trong danh sách. Nếu không, L chỉ đi được một chiều | Dễ |
| KB-8 | Mục E.3.6 còn có ô tìm, ba bộ lọc, và khung nhỏ khi rê chuột. IMP-PSIM-001 bản 1.4 không gán chúng cho work package nào | Chưa làm. Đề xuất thêm chúng vào R1-18b, cùng phím dấu gạch chéo | Phải sửa Bảng 47 của IMP |

Theo Bảng 1, hai điểm đáng đọc kỹ là KB-2 và KB-8. KB-2 nới một câu của SAD. KB-8 là một phần của E.3.6 chưa có chủ, nên nó sẽ bị sót nếu không có quyết định.

## 3. Các phương án khác

Bảng 2 so phương án của các điểm có lựa chọn thật. Cách đọc: cột cuối nêu lý do tôi không đề xuất phương án đó.

**Bảng 2 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| KB-1 | Popup luôn nhận tiêu điểm khi mở | Mỗi lần gặp bước không phải message, popup đóng và tiêu điểm nhảy qua lại. Phím zoom và L cũng ngừng chạy |
| KB-3 | Con lăn luôn zoom | Người xem không cuộn được trang khi con trỏ ở trên hình |
| KB-4 | Tự xử lý mọi cử chỉ chạm | Nhiều mã hơn, và mất phép cuộn có quán tính của trình duyệt. Máy văn phòng là máy đích của Bảng E1-4 |
| KB-5 | Mở ở mức vừa bề ngang | Hình ngắn như 3a bị phóng to, và chữ mỗi màn hình một cỡ |

Theo Bảng 2, KB-3 và KB-5 là chuyện thói quen, và đổi mỗi điểm chỉ chạm một chỗ của mã.

## 4. Giới hạn đã biết

Zoom đổi cỡ của hình trong khung cuộn, không chạy lại layout. Khi hình nhỏ hơn khung thì khung không cuộn được, nên điểm dưới con trỏ tạm lệch. Khi hình đủ lớn, điểm đó trở lại dưới con trỏ, nếu con trỏ chưa dời chỗ.

Phím P thuộc R1-18b, vì gập phase nằm ở đó. Phím mũi tên trái và phải đã có mã và có phép thử với dữ liệu ghép, vì nội dung thật chưa có biến thể nhiều màn hình.

## 5. Hệ quả

Khi Owner duyệt, SAD được vá ở hai part: E01 (mục E.1.4, thời gian dừng; Bảng E1-5, tiêu điểm) và E03 (mục E.3.6). Nếu KB-8 được duyệt, IMP-PSIM-001 được vá ở Bảng 47. Trước lúc đó, SAD và IMP giữ nguyên.

Không có thư viện mới. Mã JavaScript của Viewer là 147 KB sau nén, trên ngân sách 250 KB.
