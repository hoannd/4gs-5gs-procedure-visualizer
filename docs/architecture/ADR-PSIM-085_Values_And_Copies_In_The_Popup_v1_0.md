# ADR-PSIM-085 Giá trị ở tab Spec, thông tin frame và sao chép

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-085 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-31 |
| Work package | R1-19e (`PSIM-158`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả tám điểm ngày 2026-12-31 |
| Bản vá của SAD | Văn bản ở Bảng 4; gom vào bản SAD kế tiếp, không sửa SAD ở pull request này |
| Nguồn | SAD-PSIM-001 bản 1.25, mục B.7.5, D.5.7, E.4.5, E.4.8 và Z.2.4; ADR-PSIM-079; ADR-PSIM-081 |

## 1. Bối cảnh

R1-19e đặt giá trị của message cạnh cấu trúc theo spec, và thêm ba phần phụ của popup: thông tin frame, chú thích của pack, và các nút chép. SAD đã nêu nội dung của từng phần, nhưng để ngỏ tám điểm. Tài liệu này ghi tám điểm đó, cách mã đang làm, và lý do. Owner đã duyệt cả tám điểm ngày 2026-12-31.

Cách tìm ra: tôi viết mã theo chữ của SAD, rồi cho phép xếp chạy trên mọi message của các trace golden. Cả 6075 node có `spec_ie` đều có dòng của mình. Không IE bắt buộc nào bị báo vắng sai. Ba phần tử được xếp vào nhóm "không có trong entry", và cả ba đúng là không có trong entry.

Hình 1 vẽ cách một dòng của tab Spec nhận tình trạng. Cách đọc: đi từ trên xuống; mã VC là điểm ở Bảng 1.

```mermaid
flowchart TD
    A["Một IE của entry"] --> B{"Message có node nào ghép được?"}
    B -->|"Không"| C["Bảng không kèm giá trị: VC-2"]
    B -->|"Có"| D{"IE này có node?"}
    D -->|"Có"| E{"Wireshark đọc được node?"}
    E -->|"Có"| F["Có mặt: giá trị là một nút"]
    E -->|"Không"| G["Không đọc được: tên và byte thô"]
    D -->|"Không"| H{"Presence là M và IE nằm trong thân message?"}
    H -->|"Không"| I["Vắng: dòng mờ"]
    H -->|"Có"| J{"Là nửa octet, và nửa kia có mặt?"}
    J -->|"Có"| K["Ghi chú, không cảnh báo: VC-2"]
    J -->|"Không"| L["Vắng, bắt buộc: có cảnh báo"]
```

**Hình 1 - Cách một dòng của tab Spec nhận tình trạng**

Theo Hình 1, tab chỉ cảnh báo khi không còn lý do nào khác cho việc IE vắng mặt. Một cảnh báo sai làm người xem mất tin vào mọi cảnh báo còn lại.

## 2. Quyết định

Bảng 1 nêu tám điểm. Cách đọc: cột "SAD nói" là ý của bản 1.25; cột "Mã đang làm" là điều đã duyệt. Bảy điểm chỉ nằm ở web. Chỉ VC-5 chạm dữ liệu.

**Bảng 1 - Tám điểm đã duyệt**

| Mã | SAD nói | Mã đang làm |
|---|---|---|
| VC-1 | Bảng E4-5: cột giá trị đứng thứ tư | Cột giá trị đứng ngay sau tên IE. Một IE lặp lại hiện ba giá trị đầu; phần còn lại mở bằng một nút. Khi IE cha vắng, các dòng con được thu lại |
| VC-2 | Bảng D5-7: vắng và presence là M thì cảnh báo | Có ba ngoại lệ. IE nằm ở đường dẫn hoặc header của SBI ghi "nằm ngoài thân message". Nửa octet mà Wireshark không hiện, khi nửa kia có mặt, chỉ có ghi chú. Message không có node nào ghép được thì bảng không kèm giá trị, và có một câu nói rõ |
| VC-3 | Bảng D5-7: node IE không ghép được thì ở nhóm "không có trong entry" | Một node được coi là IE khi nó có cùng dạng với một IE đã ghép bên cạnh: cùng tên field, và cùng field của phần tử đầu, ví dụ mã số. Web không chứa tên giao thức hay tên field nào |
| VC-4 | Mục E.4.5: nút "chỉ IE có mặt" | IE bắt buộc mà vắng vẫn ở lại bảng, vì đó là điều cần xem. Lựa chọn được nhớ cho lần sau |
| VC-5 | Bảng E4-9: phiên bản Wireshark | `pack.json` có thêm trường `wireshark`, được phép vắng. Pack cũ chỉ hiện mã Decode Manifest. Phần này làm ở pull request sau; xem Mục 4 |
| VC-6 | Mục E.4.8: chú thích hiện dưới ba tab | Web chỉ đọc `annotations.json` khi danh sách `files` của `pack.json` có file đó. Chưa pack nào có, và chưa có màn hình để viết chú thích |
| VC-7 | Bảng E4-10: link đầy đủ có pack, message, tab, node và `content_rev` | Ở Studio, khi bằng chứng chưa xuất bản, link đầy đủ là địa chỉ của trang đang mở. Link ngắn luôn là link của Viewer |
| VC-8 | Mục E.4.8: nhắc một lần trong phiên với pack `raw` | Câu nhắc hiện ở lần chép nội dung đầu tiên sau mỗi lần tải trang. Khi trang không chạy qua HTTPS, nút chép dùng cách cũ của trình duyệt |

Theo Bảng 1, hai điểm đáng đọc kỹ nhất là VC-3 và VC-5. VC-3 là một phép đoán có giới hạn, nêu ở Mục 4. VC-5 thêm một trường vào lược đồ của pack; trường này không đổi mã nào, nhưng thêm một dòng vào `evidence.json` của mỗi trace golden có pack.

## 3. Các phương án khác

Bảng 2 so các điểm có lựa chọn thật. Cách đọc: cột cuối nêu lý do không chọn phương án đó.

**Bảng 2 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| VC-1 | Giữ cột giá trị ở vị trí thứ tư | Popup rộng khoảng 40% cửa sổ, nên giá trị dễ nằm ngoài vùng nhìn thấy |
| VC-2 | Cảnh báo đúng theo chữ của Bảng D5-7 | Message đúng của lab bị báo thiếu IE, ví dụ nửa octet dự phòng của NAS |
| VC-3 | S8 đánh dấu node nào là IE | Đổi Message Detail và mọi kết quả golden, trong khi trên trace lab cách ở web đã cho kết quả đúng |
| VC-4 | Ẩn cả IE bắt buộc mà vắng | Người xem lọc bảng rồi sẽ không thấy điều cần xem |
| VC-5 | Web đọc Decode Manifest để lấy phiên bản | Decode Manifest không nằm trong pack, và Viewer không đọc dữ liệu của trace |
| VC-8 | Chỉ dùng cách chép mới của trình duyệt | Cách đó bị chặn khi trang chạy qua HTTP, như ở một máy nội bộ |

Theo Bảng 2, các lựa chọn cùng một hướng: đổi ít dữ liệu, và không để người xem đọc sai một message đúng.

## 4. Giới hạn đã biết

Bảng 3 nêu năm giới hạn. Cách đọc: cột cuối cho biết khi nào nên xem lại.

**Bảng 3 - Giới hạn**

| Giới hạn | Người xem thấy gì | Khi nào xem lại |
|---|---|---|
| VC-3 cần ít nhất một IE đã ghép có cùng dạng ở bên cạnh | Một IE lạ có dạng riêng, như IE một octet của NAS, không vào nhóm cuối. Nó vẫn có ở tab Decoded | Khi có trace mang IE của release mới hơn |
| Lab không gửi message thiếu IE bắt buộc hoặc có IE không đọc được | Hai tình trạng này được thử bằng một message thật của lab mà phép thử sửa đi | Khi có trace như vậy ở `test/golden/` |
| Cột clause là chữ, chưa là link | Người xem tự tìm clause trong tài liệu | Khi có địa chỉ ổn định cho từng clause |
| VC-5 chưa có trong mã, vì nó đổi golden. Owner chọn tách ra ngày 2026-12-31 | Thông tin frame có mã Decode Manifest, chưa có phiên bản Wireshark | Sau khi các pull request đang chờ ghi xong golden |
| Chú thích chưa có nơi viết | Phần chú thích không hiện ở pack nào | Khi có work package cho việc viết chú thích |

Theo Bảng 3, không giới hạn nào làm mất thông tin: tab Decoded luôn có đủ mọi node.

## 5. Hệ quả

Bảng 4 cho văn bản cần đổi trong SAD. Cách đọc: tìm chỗ ở cột thứ hai trong bản 1.25, rồi làm theo cột cuối.

**Bảng 4 - Văn bản cần đổi trong SAD**

| Mã | Chỗ | Văn bản mới |
|---|---|---|
| VC-1 | E04, Bảng E4-5 và đoạn sau bảng | Đưa dòng "Giá trị trong message này" lên ngay sau dòng "Tên IE". Thêm: "Một IE lặp lại hiện ba giá trị đầu; phần còn lại mở bằng một nút. Khi IE cha vắng, các dòng con được thu lại." |
| VC-2 | D05, sau Bảng D5-7 | Thêm: "Tab Spec không cảnh báo với IE nằm ở đường dẫn hoặc header, và với nửa octet mà nửa kia có mặt. Khi không node nào ghép được, entry hiện không kèm giá trị." |
| VC-3 | D05, sau Bảng D5-7 | Thêm: "Một node không ghép được là node IE khi nó có cùng dạng với một IE đã ghép bên cạnh: cùng tên field, và cùng field của phần tử đầu." |
| VC-4 | E04, mục E.4.5, gạch đầu dòng "Lọc" | Thêm: "IE bắt buộc mà vắng luôn ở lại bảng." |
| VC-5 | Z02, `pack_json` trong `evidence-pack-1.json` | Thêm vào `properties`: `"wireshark": { "type": "string" }`. Trường này được phép vắng |
| VC-6 | E04, mục E.4.8, đoạn "Chú thích" | Thêm: "Web chỉ đọc `annotations.json` khi `files` của `pack.json` có file đó." |
| VC-7 | E04, Bảng E4-10, dòng "Chép link đầy đủ" | Thêm: "Ở Studio, với bằng chứng chưa xuất bản: địa chỉ của trang đang mở" |
| VC-8 | E04, đoạn sau Bảng E4-10 | Thay "một lần trong phiên" bằng "ở lần chép nội dung đầu tiên sau mỗi lần tải trang" |

Theo Bảng 4, các đổi nằm ở ba part: D05, E04 và Z02. Dòng VC-5 chỉ vá sau khi trường đó có trong mã.
