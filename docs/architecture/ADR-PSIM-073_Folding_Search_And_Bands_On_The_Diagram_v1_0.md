# ADR-PSIM-073 Gập, tìm bước và dải trạng thái trên sequence diagram

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-073 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-31 |
| Work package | R1-18b (`PSIM-150`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả bảy điểm ngày 2026-12-31 |
| Bản vá của SAD | Văn bản ở Bảng 3; gom vào bản SAD kế tiếp, không sửa SAD ở pull request này |
| Nguồn | SAD-PSIM-001 bản 1.23, mục D.1.3, D.1.4, E.3.2, E.3.5 và E.3.6; ADR-PSIM-008, điểm V-3; ADR-PSIM-020, điểm KB-8; ADR-PSIM-043, điểm C-6 |

## 1. Bối cảnh

R1-18b giúp người xem đọc một diagram dài. Người xem gập được phase và nhóm lifeline, tìm được một bước, và thấy trạng thái của UE ở hai đầu mỗi màn hình. Mũi tên NAS cũng có chấm ở cột của trạm. SAD đã mô tả các phần này, nhưng để ngỏ bảy điểm. Tài liệu này ghi bảy điểm đó, cách mã đang làm, và lý do. Owner đã duyệt cả bảy điểm ngày 2026-12-31.

Cách tìm ra: tôi viết mã theo chữ của SAD, rồi so cấu trúc SVG của màn hình handover `4g/6a` khi mở và khi gập. Sau đó tôi mở nội dung thật của `4g/1a` trong trình duyệt. Màn hình handover là dữ liệu của phép thử, chưa đối chiếu với spec. Mỗi chỗ phải chọn thành một điểm ở đây.

Hình 1 vẽ cách một bước được vẽ sau khi người xem gập. Cách đọc: đi từ trên xuống; mỗi hình thoi là một câu hỏi, và mã DG là điểm ở Bảng 1.

```mermaid
flowchart TD
    A["Một bước của màn hình"] --> B{"Phase của bước đang gập?"}
    B -->|"Có"| C["Tính vào dòng tóm tắt của phase: DG-3"]
    B -->|"Không"| D{"Mọi lifeline của bước nằm trong một nhóm đã gập?"}
    D -->|"Có"| E["Tính vào dấu đếm trên cột của nhóm: DG-2"]
    D -->|"Không"| F{"Bước khớp với các bộ lọc?"}
    F -->|"Có"| G["Vẽ rõ"]
    F -->|"Không"| H["Vẽ mờ: DG-6"]
```

**Hình 1 - Một bước được vẽ thế nào sau khi gập và lọc**

Theo Hình 1, không bước nào mất đi mà không để lại dấu. Bước nằm trong phần gập thì được đếm, và bước không khớp bộ lọc thì vẫn còn trên hình.

## 2. Quyết định

Bảng 1 nêu bảy điểm. Cách đọc: cột "SAD nói" là ý của bản 1.23; cột "Mã đang làm" là điều đã duyệt; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Bảy điểm đã duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| DG-1 | Mục E.3.2: `interfaces.yaml` có thêm một trường nêu loại node mà message đi xuyên qua. Cách chọn khi có hai trạm cùng loại thì để ngỏ | Trường `passes` nằm ở `lifelines.yaml`. Khi màn hình có hai node cùng loại, bước phải nêu một node bằng `through`; thiếu thì phép kiểm nội dung báo lỗi. Chấm là vòng tròn rỗng, để khác điểm dừng của `via`. Trạm đang ẩn thì không có chấm | Khó hơn các điểm khác: phải sửa nội dung |
| DG-2 | Bảng E3-2: mũi tên tới cột của nhóm, và có dấu đếm trên cột đó | Nhóm đã gập là một cột, và ô đầu liệt kê các lifeline của nó. Chỉ gập được nhóm có từ hai lifeline đang hiện. Mọi loại bước nằm trọn trong nhóm đều vào dấu đếm | Dễ |
| DG-3 | Mục E.3.5: hàng của phase đã gập có tiêu đề, số bước và tóm tắt trạng thái binding | Tóm tắt gộp BOUND và BOUND_MULTI thành "có gói"; trình đọc màn hình nghe đủ từng trạng thái. Link sâu và ô tìm mở phase, và phase ở lại trạng thái mở. Có thêm hai nút gập hết và mở hết. Mũi tên lên và xuống bỏ qua phase đang gập | Dễ |
| DG-4 | Mục E.3.5: dải có trạng thái của UE và các tunnel giữa hai lifeline | Mọi màn hình có hai dải, kể cả biến thể một màn hình. Hai đầu của tunnel lấy từ các bước `tunnel`. Biến thể không có bước nào nêu hai đầu thì dải chỉ ghi chữ, ví dụ "S5 bearer: chưa có". Dạng danh sách cũng có dải | Dễ |
| DG-5 | Mục E.3.6: ô tìm khớp tên message, tên IE và số bước; Enter đi qua các bước khớp | Không phân biệt dấu và chữ hoa. Số bước phải khớp trọn. Enter chọn bước kế tiếp, mở popup, và tiêu điểm ở lại ô tìm. Shift và Enter đi ngược. Escape xoá chữ, bấm lần nữa thì về diagram. Ô tìm luôn hiện, và phím dấu gạch chéo đưa tiêu điểm vào đó | Dễ |
| DG-6 | Mục E.3.6: ba bộ lọc làm mờ bước không khớp | Bước phải khớp với mọi bộ lọc đang bật. Bộ lọc giao diện và bộ lọc gói làm mờ cả các bước không phải message. Bộ lọc gói chỉ hiện khi đang xem một pack. Các bộ lọc cũng chạy trong dạng danh sách, và được giữ khi đổi màn hình | Dễ |
| DG-7 | Mục E.3.6: rê lên mũi tên thì hiện khung nhỏ | Chỉ message có khung. Chạm bằng ngón tay thì mở popup, không hiện khung. Mã bỏ thẻ `title` của message, để không có hai khung chồng nhau; tên cho trình đọc màn hình vẫn còn | Dễ |

Theo Bảng 1, điểm đáng đọc kỹ nhất là DG-1, vì nó khác chữ của SAD và chạm tới nội dung. Sáu điểm còn lại chỉ nằm ở web, nên đổi về sau không chạm dữ liệu.

## 3. Các phương án khác

Bảng 2 so các điểm có lựa chọn thật. Cách đọc: cột cuối nêu lý do không chọn phương án đó.

**Bảng 2 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| DG-1 | Đặt trường trong `interfaces.yaml`, đúng chữ của SAD | `interfaces.yaml` là đầu vào của pipeline. Sửa nó thì `manifest_id` của mọi trace đổi, và mọi kết quả golden phải ghi lại, dù trường này chỉ phục vụ hình vẽ |
| DG-1 | Tự chọn trạm nguồn khi có hai trạm | Trong handover, message NAS có thể đi qua trạm đích. Hình sẽ sai mà không ai được báo |
| DG-3 | Phase tự gập lại khi rời bước | Hình đổi chiều cao khi người xem đang đọc |
| DG-4 | Bỏ dải khi biến thể chỉ có một màn hình | Người xem vẫn cần biết UE bắt đầu và kết thúc ở trạng thái nào, ngay trên hình |
| DG-6 | Khớp với một trong các bộ lọc là đủ | Bật thêm một bộ lọc sẽ làm hình nhiều bước hơn, trái với thói quen |

Theo Bảng 2, phương án chính của DG-1 giữ nguyên mọi `manifest_id` và mọi file golden. Đây là lý do mạnh nhất để đổi chữ của SAD.

## 4. Giới hạn đã biết

Có ba giới hạn. Thứ nhất, chưa có nội dung thật nào có hai trạm cùng loại, nên `through` mới chỉ chạy với dữ liệu của phép thử; R1-16h là nơi dùng đầu tiên. Thứ hai, tên của tunnel trong dải được suy từ khoá, ví dụ `s1_bearer` thành "S1 bearer", vì nội dung chưa có nhãn riêng. Thứ ba, khi một bước `tunnel` đầu tiên chỉ sửa một tunnel đã có, dải không biết hai đầu cũ, nên dải trước bước đó chỉ ghi chữ.

## 5. Hệ quả

Bảng 3 cho văn bản cần đổi trong SAD. Cách đọc: tìm chỗ ở cột thứ hai trong bản 1.23, rồi làm theo cột cuối.

**Bảng 3 - Văn bản cần đổi trong SAD**

| Mã | Chỗ | Văn bản mới |
|---|---|---|
| DG-1 | E03, mục E.3.2, ý "Message NAS", từ "Vì vậy `interfaces.yaml` sẽ có thêm" tới hết ý | "Vì vậy `lifelines.yaml` có trường `passes`, nêu loại node mà message của một giao diện đi xuyên qua. Chấm là vòng tròn rỗng. Khi màn hình có hai node cùng loại, bước nêu một node bằng `through`." |
| DG-1 | D01, mục D.1.3 | Thêm trường `passes` của `lifelines.yaml`: từ tên giao diện tới danh sách loại node |
| DG-1 | D01, mục D.1.4 | Thay câu về trường mới của `interfaces.yaml` bằng: "Khi màn hình có hai node cùng loại, bước nêu node mà message đi qua bằng `through`; thiếu trường này thì phép kiểm nghĩa báo lỗi." |
| DG-1 | Z02, mục Z.2.1 và Z.2.10 | Thêm `through` vào step loại `message`, và `passes` vào `lifelines_yaml` |
| DG-2 | E03, mục E.3.2, sau Bảng E3-2 | Thêm: "Nhóm đã gập là một cột, và ô đầu liệt kê các lifeline của nó. Chỉ gập được nhóm có từ hai lifeline đang hiện." |
| DG-3 | E03, mục E.3.5, đoạn "Phase" | Thêm: "Thanh công cụ có nút gập hết và mở hết. Phase mở bằng deep link hoặc ô tìm thì ở lại trạng thái mở. Mũi tên lên và xuống bỏ qua phase đang gập." |
| DG-4 | E03, mục E.3.5, đoạn "Dải before và after" | Thêm: "Hai đầu của tunnel lấy từ các bước `tunnel`. Khi không bước nào nêu hai đầu, dải ghi tình trạng bằng chữ." |
| DG-5, DG-6 | E03, mục E.3.6, đoạn "Tìm và lọc" | Thêm: "Ô tìm không phân biệt dấu và chữ hoa. Tiêu điểm ở lại ô tìm sau Enter; Shift và Enter đi ngược. Bước phải khớp với mọi bộ lọc đang bật. Bộ lọc gói chỉ hiện khi có pack." |
| DG-7 | E03, mục E.3.6, đoạn "Rê chuột" | Thêm: "Chỉ message có khung này, và chỉ khi dùng chuột hoặc touchpad." |

Theo Bảng 3, DG-1 chạm ba part của SAD, còn sáu điểm kia chỉ thêm câu vào E03. Mã JavaScript của Viewer là 163 KB sau nén, trên ngân sách 250 KB, và không có thư viện mới.
