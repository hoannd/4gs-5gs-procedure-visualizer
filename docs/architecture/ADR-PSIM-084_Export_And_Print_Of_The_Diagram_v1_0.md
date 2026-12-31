# ADR-PSIM-084 Xuất và in diagram

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-084 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-31 |
| Work package | R1-18e (`PSIM-153`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả sáu điểm ngày 2026-12-31 |
| Bản vá của SAD | Văn bản ở Bảng 4; gom vào bản SAD kế tiếp, không sửa SAD ở pull request này |
| Nguồn | SAD-PSIM-001 bản 1.25, mục E.1.4, E.1.5 và E.3.8; ADR-PSIM-061; ADR-PSIM-076; ADR-PSIM-078 |

## 1. Bối cảnh

R1-18e cho người xem mang diagram ra khỏi ứng dụng: thành file SVG hoặc PNG, và lên giấy. Work package này cũng kiểm hai yêu cầu chung của web là tiếp cận và hiệu năng. Mục E.3.8 đã nêu các tuỳ chọn, nhưng để ngỏ sáu điểm. Tài liệu này ghi sáu điểm đó, cách mã đang làm, và lý do. Owner đã duyệt cả sáu điểm ngày 2026-12-31.

Cách tìm ra: tôi viết mã theo chữ của SAD, rồi xuất và in ba màn hình thật của `4g/3a`, `5g/3a` và `5g/1a`. Tôi mở file SVG bằng trình duyệt và bằng một chương trình khác, là `rsvg-convert`. Mỗi chỗ phải chọn thành một điểm ở đây.

Hình 1 vẽ hai đường ra của diagram. Cách đọc: đi từ trên xuống; mã EX là điểm ở Bảng 1.

```mermaid
flowchart TD
    A["Màn hình đang xem"] --> B{"Có lớp trạng thái, và pack đã ẩn danh?"}
    B -->|"Có"| C["Giữ tên node thật: EX-2"]
    B -->|"Không"| D["Bỏ tên node thật: EX-2"]
    C --> E{"File hay giấy?"}
    D --> E
    E -->|"File"| F["Ghi màu và nét vào từng phần tử: EX-1, EX-3"]
    F --> G["SVG, hoặc PNG vẽ từ SVG: EX-4"]
    E -->|"Giấy"| H["Bản in chỉ có trong lúc in: EX-5"]
    H --> I["Hình vẽ ngắt theo phase, rồi danh sách bước: EX-5"]
```

**Hình 1 - Hai đường ra của diagram**

Theo Hình 1, câu hỏi về riêng tư đứng trước mọi việc khác. Vì vậy file và giấy theo cùng một luật về tên node.

## 2. Quyết định

Bảng 1 nêu sáu điểm. Cách đọc: cột "SAD nói" là ý của bản 1.25; cột "Mã đang làm" là điều đã duyệt. Cả sáu điểm chỉ nằm ở web, nên đổi về sau không chạm dữ liệu.

**Bảng 1 - Sáu điểm đã duyệt**

| Mã | SAD nói | Mã đang làm |
|---|---|---|
| EX-1 | Mục E.3.8: kiểu dáng được nhúng vào file | Màu, nét và cỡ chữ được ghi vào từng phần tử, không có khối style. Viền của chữ là một chữ thứ hai nằm dưới. Nhiều chương trình văn phòng không hiểu biến của CSS |
| EX-2 | Mục E.3.8: bỏ tên node thật khi xuất từ pack `raw`, trừ khi người xuất có vai được phép và chọn giữ | Pack `raw` luôn bị bỏ tên node, không có ngoại lệ. Khi tắt lớp trạng thái, file cũng không có tên node và mã pack, vì không còn gì lấy từ pack |
| EX-3 | Mục E.3.8: đen trên trắng, trừ khi chọn giữ màu | "Giữ màu" luôn dùng theme sáng, kể cả khi trang đang ở theme tối. Bước đang chọn, kết quả tìm và bộ lọc không có trong file và trên giấy |
| EX-4 | Bảng E3-6: PNG ở độ phân giải chọn được | Ba cỡ: 1, 2 và 3 lần kích thước thật. File tên `4g-3a-main.svg`. Khi trình duyệt không tạo được file, trang báo và gợi ý chọn SVG hoặc cỡ nhỏ hơn |
| EX-5 | Mục E.3.8: mở mọi phase, thêm danh sách, lặp hàng tên lifeline, ngắt ở ranh giới của phase | Bản in được tạo khi trình duyệt bắt đầu in, cả khi dùng lệnh in của trình duyệt. Phase dài hơn một trang được ngắt giữa hai bước. Lifeline và nhóm giữ như đang hiện. Giấy luôn đen trên trắng, và có nguồn gốc ở cuối |
| EX-6 | Không nói về màn hình so sánh | Màn hình so sánh không có xuất và in. Link "Mở riêng hình này" đưa người xem về màn hình có hai việc đó, như CM-6 của ADR-PSIM-078 |

Theo Bảng 1, điểm đáng đọc kỹ nhất là EX-2, vì nó chặt hơn SAD. Mọi file xuất ra từ ứng dụng đều không có tên node thật của một pack `raw`, dù ai xuất.

## 3. Các phương án khác

Bảng 2 so các điểm có lựa chọn thật. Cách đọc: cột cuối nêu lý do không chọn phương án đó.

**Bảng 2 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| EX-1 | Nhúng cả file style vào SVG | File ngắn hơn, nhưng chỉ trình duyệt mới hiện đúng màu |
| EX-2 | Hỏi vai của người xuất rồi cho giữ tên node của pack `raw` | Cần một quyền mới và một dòng audit cho mỗi lần xuất. Chưa ai cần việc này |
| EX-5 | Luôn giữ sẵn bản in trong trang | Trang có gấp ba số phần tử, và chậm hơn cho mọi người xem |
| EX-6 | Xuất cả hai bên của màn hình so sánh thành một hình | Hình rộng gấp đôi, chữ khó đọc trên một trang tài liệu |

Theo Bảng 2, lý do chung là file phải đúng ở nơi nó được dán vào, và không mang theo điều người xem không định chia sẻ.

## 4. Số đo và kiểm tiếp cận

Mục này ghi kết quả của hai yêu cầu chung, để biết ngân sách còn bao nhiêu. Bảng 3 nêu từng phép đo. Cách đọc: cột "Mức" là giới hạn của SAD; mọi số đo lấy ngày 2026-12-31 trên máy cloud, bằng Chromium.

**Bảng 3 - Số đo của R1-18e**

| Hạng mục | Mức | Kết quả | Phép kiểm |
|---|---|---|---|
| JavaScript của Viewer, sau nén | 250 KB | 177 KB | `make web-check` |
| Màn hình 60 bước, từ lúc có dữ liệu | 500 mili giây | 32 đến 47 mili giây, mười lần mở | `make e2e-viewer` |
| Tương phản của chữ, nét và biểu tượng | 4,5 cho chữ; 3 cho nét | Đạt ở theme sáng, theme tối và bản in | `make web-check` |
| Cửa sổ 1280 pixel phóng 200 và 400 phần trăm | Trang không cuộn ngang | Đạt, sau khi sửa dạng danh sách | `make e2e-viewer` |

Theo Bảng 3, ngân sách còn rộng. Chưa có biến thể nào dài 60 bước, nên phép đo lặp lại các bước của `4g/3a`. Máy cloud nhanh hơn một máy văn phòng, nhưng khoảng cách tới mức là hơn mười lần.

Tôi cũng chạy một lần công cụ axe trên bảy trang, ở hai theme. Nó tìm ra hai điều. Thứ nhất, vùng byte trong popup cuộn được nhưng không nhận tiêu điểm; tôi đã sửa. Thứ hai, luật `label-content-name-mismatch` báo tên của mỗi bước, vì tên có thêm hai đầu ở giữa số bước và tên message. Tôi giữ nguyên, vì tên đó vẫn chứa đủ tên message và theo đúng Bảng E1-5. Đưa axe vào phép thử là việc của R1-22b.

## 5. Giới hạn đã biết

Có ba giới hạn. Thứ nhất, chữ trong SVG dùng phông của máy mở file, nên trên máy khác một dòng có thể dài hơn chỗ của nó một chút; PNG không có điều này. Thứ hai, tôi chưa thử file trong Word, vì máy cloud không có. Thứ ba, khi xuất mọi màn hình, trình duyệt có thể hỏi quyền tải nhiều file ở lần đầu.

## 6. Hệ quả

Bảng 4 cho văn bản cần đổi trong SAD. Cách đọc: tìm chỗ ở cột thứ hai trong bản 1.25, rồi làm theo cột cuối.

**Bảng 4 - Văn bản cần đổi trong SAD**

| Mã | Chỗ | Văn bản mới |
|---|---|---|
| EX-1 | E03, mục E.3.8, câu "Ba chỉnh sửa khi xuất" | Đổi "kiểu dáng được nhúng vào file" thành "màu, nét và cỡ chữ được ghi vào từng phần tử" |
| EX-2 | E03, mục E.3.8, đoạn "Dữ liệu trong hình xuất" | Đổi ", trừ khi người xuất có vai được phép và chọn giữ" thành ", và khi xuất không có lớp trạng thái" |
| EX-3 | E03, mục E.3.8, sau Bảng E3-6 | Thêm: "Giữ màu dùng theme sáng. Bước đang chọn, kết quả tìm và bộ lọc không có trong hình xuất." |
| EX-4 | E03, Bảng E3-6, dòng "Định dạng" | "SVG; hoặc PNG ở 1, 2 hoặc 3 lần kích thước thật" |
| EX-5 | E03, mục E.3.8, đoạn "In" | Thêm: "Phase dài hơn một trang được ngắt giữa hai bước. Lifeline và nhóm giữ như đang hiện." |
| EX-6 | E03, mục E.3.8, cuối mục | Thêm: "Màn hình so sánh không có xuất và in." |

Theo Bảng 4, mọi thay đổi nằm ở mục E.3.8, và không đổi lược đồ nào.
