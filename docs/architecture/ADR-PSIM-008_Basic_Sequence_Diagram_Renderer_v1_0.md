# ADR-PSIM-008 Renderer cơ bản của sequence diagram

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-008 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-28 |
| Work package | R0-13 (`PSIM-22`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả tám điểm ngày 2026-12-28 |
| Bản vá của SAD | SAD-PSIM-001 bản 1.12 |

## 1. Bối cảnh

R0-13 viết renderer SVG theo mục E.3.1 đến E.3.4 của SAD-PSIM-001 bản 1.3. Khi viết mã, có tám điểm mà SAD chưa nêu, hoặc nêu một điều mà dữ liệu chưa cho phép làm. Tài liệu này ghi tám điểm đó, cách mã đang làm, và lý do. Owner đã duyệt cả tám điểm ngày 2026-12-28.

Cách tìm ra tám điểm: tôi viết mã theo đúng chữ của SAD, và ghi lại mỗi chỗ phải chọn. Cột "SAD nói" ở Bảng 1 trích bản 1.3, trước khi được vá. Hai màn hình được dùng để thử: ví dụ 4g/3a, và 24 bước của handover 4g/6a ghép thành một màn hình dài.

Hình 1 vẽ đường đi từ dữ liệu tới hình. Cách đọc: đi từ trái sang phải; mã trên mũi tên là điểm ở Bảng 1.

```mermaid
flowchart LR
    S["Màn hình của biến thể"] --> G["Cột và hàng"]
    H["Lifeline đang ẩn"] -->|"V-1, V-8"| G
    M["Hàm đo chữ"] -->|"V-2"| G
    G --> L["Toạ độ của mọi phần tử"]
    L --> D["Hình SVG"]
    B["Trạng thái trong bindings.json"] -->|"V-5"| D
    L -->|"V-6"| T["Test so ảnh"]
```

**Hình 1 - Từ dữ liệu của màn hình tới hình vẽ**

Hình 1 cho thấy trạng thái binding chỉ vào ở bước vẽ. Vì vậy đổi pack không làm một bước nào đổi chỗ, đúng với mục E.3.4.

## 2. Quyết định

Bảng 1 nêu tám điểm. Cách đọc: cột "SAD nói" là chữ của bản 1.3; cột "Mã đang làm" là quyết định; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Tám điểm đã duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| V-1 | Bảng E1-5: chuyển được giữa hình và danh sách. Không nói dạng nào mở trước | Mở hình vẽ trước. Một nút chuyển sang danh sách. Dạng xem và lifeline đang ẩn được giữ khi đổi màn hình trong cùng biến thể, và mất khi rời biến thể | Dễ |
| V-2 | Bảng E3-1: nhãn của mũi tên có một hoặc hai dòng. Không nói khi nào xuống dòng | Nhãn xuống dòng ở 200 điểm ảnh. Nếu cần hơn hai dòng, cột được nới cho tới khi nhãn còn hai dòng. Mọi bước chọn được đều có số, không chỉ `message` | Dễ |
| V-3 | Mục E.3.2: message NAS có một chấm tại cột của trạm. Dữ liệu không cho biết message đi xuyên qua trạm nào, và giao diện web không được chứa tên giao thức | Chưa vẽ chấm. Thêm vào `interfaces.yaml` một trường nêu loại node được đi xuyên qua, khi soạn nội dung NAS đầu tiên | Dễ trước khi có nội dung NAS |
| V-4 | Mục E.3.2: ô đầu của lifeline có biểu tượng theo `lifelines.yaml`. File đó không có trường biểu tượng. Mục E.3.3: dải `buffering` bị chặn ở node đang giữ dữ liệu, nhưng step không nêu node nào. Hình của `modified` cũng chưa có | Ô đầu chỉ có chữ. Node giữ dữ liệu là khoá thứ hai của `between`. `modified` là dải liền có một đường ở giữa | Biểu tượng: dễ. Thứ tự của `between`: khó hơn khi đã có nhiều nội dung |
| V-5 | Mục E.3.4 lấy dòng tóm tắt từ `counts` của `pack.json`, là số của cả biến thể. Mục C.8.3 lại nói dòng đó là của màn hình | Đếm các bước của màn hình đang mở, theo C.8.3. Dòng này cũng là chú giải của các biểu tượng | Dễ |
| V-6 | Bảng G3-6 chỉ cảnh báo khi ảnh chụp đổi. Bảng G3-7 đòi ảnh ở hai theme | Ảnh đổi thì test trượt, cho tới khi người sửa ghi lại ảnh. Mỗi ảnh là một file SVG tự đứng được, và nó tự theo theme của máy, nên một file đủ cho hai theme | Dễ |
| V-7 | WBS giao mục E.3.1 đến E.3.4 cho renderer cơ bản. Bốn phần trong đó cần pack thật hoặc là tương tác: gập nhóm, bộ chọn pack, dải outcome, lớp sai lệch | Chuyển bốn phần này sang R1-18. Đổi lại, khung và tiêu đề của phase đã vẽ sớm, vì 4g/3a có phase | Dễ |
| V-8 | Bảng E3-2 chỉ nêu quy tắc ẩn cho `message` | `tunnel` theo cùng quy tắc với `message`. `action`, `timer` và `state` trên một lifeline ẩn được tính vào dấu đếm. `note` co lại theo các lifeline còn hiện | Dễ |

Theo Bảng 1, hai điểm đáng đọc kỹ là V-3 và V-4, vì chúng chạm vào cách viết nội dung. V-7 đổi phạm vi của R1-18.

## 3. Các phương án khác

Phần này nêu phương án đã xét cho ba điểm có lựa chọn thật. Bảng 2 so các phương án.

**Bảng 2 - Phương án khác cho V-3, V-4 và V-6**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| V-3 | Vẽ chấm ở mọi cột mà mũi tên của UE đi qua | Ở màn hình handover, mũi tên đi qua cả trạm nguồn và trạm đích, nên một chấm là sai |
| V-4 | Thêm trường `held_by` cho step `tunnel` | Rõ hơn, nhưng phải đổi lược đồ. Xét lại nếu người soạn nội dung hay nhầm thứ tự của `between` |
| V-6 | So từng điểm ảnh bằng trình duyệt | Mục G.3.5 đã loại cách này, vì hai trình duyệt vẽ khác nhau vài điểm ảnh |

Bảng 2 cho thấy chỉ V-4 có một phương án khác thật sự ngang sức.

## 4. Phần chưa làm

Ngoài bốn phần ở V-7, các mục E.3.5 đến E.3.8 thuộc R1-18: gập phase, dải before và after, phím tắt, zoom, so sánh và xuất hình. Popup là R0-14. Hiện nay, chọn một bước thì phần giải thích của bước đó hiện cạnh hình.

Màn hình handover trong test chỉ là dữ liệu thử. Nó chép bước từ Bảng D3-15 đến D3-17, và các bước đó chưa được đối chiếu với spec.

## 5. Hệ quả

Mã của R0-13 không đổi. SAD-PSIM-001 bản 1.12 vá năm part:

- E03: các mục E.3.1 đến E.3.4 và E.3.6.
- D01: mục D.1.4, về thứ tự của `between` và trường mới của `interfaces.yaml`.
- D06 và G03: ảnh chụp đổi thì phép thử trượt, cho tới khi ảnh được ghi lại.
- G04: phạm vi của P2 và P3.

Còn một việc để lại cho nội dung NAS đầu tiên: thêm trường ở V-3, và chọn cách đánh dấu khi mũi tên vượt hai trạm cùng loại.
