# ADR-PSIM-030 Tách frame HTTP/2 không đọc cây

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-030 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-30 |
| Work package | R1-09b (`PSIM-107`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả năm điểm ngày 2026-12-30 |
| Bản vá của SAD | Mục B.5.6 và C.4.5, chưa làm; lời văn ở Mục 6 |
| Nguồn | SAD-PSIM-001 bản 1.19, mục C.4.5; TST-PSIM-004, Bảng 7, dòng M-1; IMP-PSIM-001 bản 1.4, Bảng 43 |

## 1. Bối cảnh

S4 đọc trace bằng `tshark -T fields`. Khi một frame có nhiều PDU, S4 gọi tshark lần hai để lấy cây PDML. Cây rất lớn, nên lượt hai chiếm hơn chín phần mười thời gian của S4. Phần lớn frame phải đọc lần hai là HTTP/2, vì HEADERS và DATA của một request thường nằm chung một frame. TST-PSIM-004 gọi chỗ chậm này là M-1.

R1-09b tách các frame HTTP/2 từ danh sách field. SAD chưa nêu cách làm, nên tài liệu này ghi năm điểm phải chọn. Cách tìm ra: tôi đọc mã nguồn dissector HTTP/2 của Wireshark 4.6.11, thử từng field trên bản đó, rồi so kết quả mới với cây PDML trên 21 trace trong Git.

Hình 1 vẽ đường đi của một frame. Cách đọc: đi từ trên xuống; mã H là điểm ở Bảng 1.

```mermaid
flowchart TD
    A["Lượt đọc 1: danh sách field"] --> B{"Mỗi giao thức có một PDU?"}
    B -->|"Có"| R["Dùng field"]
    B -->|"Không"| C{"Khớp luật chia của giao thức? H-1, H-2"}
    C -->|"Có"| R
    C -->|"Không"| D["Lượt đọc 2: cây PDML, tắt tầng vận chuyển không dùng. H-5"]
    B -->|"NAS 5GS có mã hoá, một PDU. H-4"| R
    R --> I["Message Index"]
    D --> I
```

**Hình 1 - Đường đi của một frame trong S4**

Theo Hình 1, cây PDML vẫn là đường dự phòng. Frame nào không khớp luật thì đi đường cũ, và cho kết quả như trước.

## 2. Các điểm đã duyệt

Bảng 1 nêu năm điểm. Cách đọc: cột "Mã đang làm" là cách đã được duyệt; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Năm điểm đã duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| H-1 | Mục C.4.5: frame nhiều PDU cần lượt cấu trúc | Luật chia nêu mỗi field thuộc loại frame HTTP/2 nào. Số giá trị phải bằng số frame loại đó. Field không bắt buộc, như `location`, được gán theo danh sách tên header | Dễ |
| H-2 | Không nêu phần thân thuộc PDU nào | Phần thân thuộc frame HTTP/2 có END_STREAM. Khi có từ hai đến năm phần thân, tshark đếm số giá trị của từng phần thân. Nhiều hơn năm thì đọc cây | Dễ |
| H-3 | Bảng B5-8: `adapter_rev` gồm các file adapter | Luật chia nằm ở file riêng, `content/adapters/frame-lists.yaml`, và **không** vào `adapter_rev`. Luật chỉ đổi tốc độ, không đổi kết quả | Dễ, nhưng `manifest_id` của mọi trace đổi theo |
| H-4 | Mục C.4.5 không nêu riêng NAS đã mã hoá | NAS 5GS có header "đã mã hoá" và chỉ có một PDU thì không đọc cây. Phần sau header vốn bị bỏ, theo ADR-PSIM-002 | Dễ |
| H-5 | Lượt cấu trúc đọc cả trace | Lượt hai tắt SCTP, TCP hoặc UDP khi không frame nào cần đọc cây dùng tầng đó. Bộ lọc số frame được chia nhóm 50, dùng cho tối đa 5 000 dải | Dễ |

Theo Bảng 1, H-3 là điểm có cái giá lớn nhất. Cái giá của nó: nếu ai đó viết sai luật chia, kết quả có thể đổi mà `manifest_id` không đổi. Hai phép thử giữ chỗ này: `make test-component` so từng PDU với cây PDML, và `make test-golden` so Message Index với `expected/`. Mã của S4 cũng ở tình trạng đó hôm nay.

H-4 và H-5 không thuộc HTTP/2. Chúng có ở đây vì nếu không có chúng, vài frame NGAP và S1AP vẫn bắt tshark dựng cây của cả trace, và mức 180 giây không đạt.

## 3. Các phương án khác

Bảng 2 nêu phương án đã xét. Cách đọc: mỗi dòng là một phương án không được chọn.

**Bảng 2 - Phương án không được chọn**

| Điểm | Phương án khác | Vì sao không chọn |
|---|---|---|
| H-1 | Dùng script Lua trong tshark để ghi vị trí byte của từng field | Thêm một ngôn ngữ và một file chạy trong image; danh sách field đã đủ |
| H-3 | Đặt luật chia trong `dissection.yaml` | Tôi đã thử: Message Index không đổi, nhưng `manifest_id` và `instance_id` trong `expected/` đổi. Work package đòi giữ nguyên `expected/` |
| H-5 | Cắt trace, chỉ giữ frame cần đọc cây | Mất trạng thái ghép mảnh của các frame trước đó |

Theo Bảng 2, các lựa chọn đều giữ nguyên kết quả cũ. Nếu Owner muốn luật chia nằm trong `adapter_rev`, chỉ cần bỏ một tên file khỏi danh sách loại trừ và cập nhật `expected/` ở một nhánh riêng.

## 4. Kết quả đo

Mục này cho biết mã nhanh hơn bao nhiêu, và có đúng không. Bảng 3 nêu thời gian của cả S4, đo bằng `make measure ARGS="index <trace>"`. Cách đọc: hai dòng 20 MB đo trên cùng một máy cloud, trong cùng buổi; số 987 giây lấy từ TST-PSIM-004, đo trên một máy khác.

**Bảng 3 - Thời gian của S4**

| Trace | Trước | Sau | Riêng tshark, lượt 1 |
|---|---|---|---|
| 20 MB, 100 883 frame | 77 giây | 16 giây | 7 đến 10 giây |
| 200 MB, 1 004 999 frame | 987 giây, máy của R0 | 172 giây | 90 và 99 giây; máy của R0: 58 giây |

Theo Bảng 3, mã cuối cùng đạt mức 180 giây, nhưng sát ngưỡng. Tốc độ của máy cloud dao động nhiều: hai lần đo của bản ngay trước đó, khác rất ít về mã, cho 176 và 194 giây; file 20 MB cho 19 đến 27 giây. Riêng tshark, với cùng một lệnh, chậm hơn máy của R0 khoảng 1,6 lần. So với tshark chạy một mình, S4 giảm từ 17 lần còn khoảng 2 lần. Số đo ở R1-09e trên máy cố định sẽ chắc chắn hơn.

Bảng 4 nêu bằng chứng rằng kết quả không đổi. Cách đọc: cột cuối là số chỗ khác nhau.

**Bảng 4 - So kết quả mới với kết quả cũ**

| Phép so | Phạm vi | Khác nhau |
|---|---|---|
| Từng PDU với cây PDML | Mọi frame có PDU và không đọc cây, của 21 trace trong Git | 0, sau khi bỏ dấu hai chấm của TEID |
| Message Index mới với cũ | 44 319 message của file 20 MB | 0 |
| `make test-golden` | 26 phép thử, không đổi `expected/` | 0 |

Theo Bảng 4, có một khác biệt về cách viết. Cây PDML ghi TEID là `00:00:01:d8`, còn danh sách field ghi `000001d8`. Message Index bỏ dấu hai chấm từ trước, nên hai cách cho cùng một giá trị.

Trong 21 trace đó, không còn frame HTTP/2 nào phải đọc cây.

## 5. Hệ quả

- R1-09c chia làn theo tầng vận chuyển. Khi đó mỗi làn có lượt hai của riêng nó, và phần tắt giao thức của H-5 có thể gộp vào định nghĩa làn.
- R1-07b sửa cách đọc multipart. Frame có NAS hoặc NGAP trong thân đã được tách từ danh sách field; khi thêm loại phần thân mới, phải chạy lại phép so ở Bảng 4.
- Khi một adapter SBI đọc thêm field, field đó cần một dòng trong `frame-lists.yaml`. Một phép thử đơn vị báo khi thiếu.
- Còn hai loại frame phải đọc cây: NGAP có hai DATA chunk cùng mang NAS, và S1AP mang EMM có ESM bên trong.
- Khi đổi bản Wireshark, phép so ở Bảng 4 phải chạy lại, vì luật chia dựa vào thứ tự mà tshark ghi giá trị.

## 6. Văn bản cần đổi trong SAD

Mục này dành cho người viết bản vá SAD. Văn bản đối chiếu với SAD 1.19. Bảng 5 nêu các câu cần đổi. Cách đọc: tìm câu ở cột "Hiện có", rồi thay bằng câu ở cột "Đổi thành"; "Thêm" nghĩa là giữ câu cũ và viết câu mới ngay sau nó.

**Bảng 5 - Câu cần đổi trong SAD**

| Điểm | Vị trí | Hiện có | Đổi thành |
|---|---|---|---|
| H-3 | Bảng B5-8, dòng `adapter_rev`, cột cuối | "danh mục riêng tư" | "danh mục riêng tư; file `frame-lists.yaml`, vì nó chỉ đổi tốc độ của S4" |
| H-1, H-2 | Mục C.4.5, sau mục "Frame đơn giản" của danh sách hai mức | Không có | Thêm một mục: "**Frame chia được.** Frame có nhiều PDU của một giao thức có luật trong `content/adapters/frame-lists.yaml`, hiện là HTTP/2. Luật nêu mỗi field thuộc loại PDU nào, và phần thân thuộc PDU nào. Khi số giá trị khớp với số PDU, adapter gán từng giá trị mà không cần cây." |
| H-1 | Mục C.4.5, câu "Adapter xử lý theo hai mức" | "hai mức" | "ba mức" |
| H-1 | Mục C.4.5, mục "Frame nhiều PDU" | "Adapter đánh dấu frame, và lượt cấu trúc xử lý." | "Khi frame cũng không khớp luật chia, adapter đánh dấu frame, và lượt cấu trúc xử lý." |
| H-4 | Mục C.4.5, sau mục "Frame đơn giản" | Không có | Thêm vào cuối mục đó: "Một PDU NAS 5GS có header đã mã hoá cũng thuộc loại này, vì mọi thứ sau header bị bỏ." |
| H-5 | Mục C.4.5, đoạn "Lượt cấu trúc" | "với `-T pdml` và một display filter chọn đúng các frame đã đánh dấu" | "với `-T pdml`. Khi các frame đã đánh dấu gộp thành tối đa 5 000 dải liên tiếp, một display filter chọn đúng các frame đó. Trên mức này, tshark ghi mọi cây, và adapter bỏ các frame thừa. Lượt này tắt dissector của SCTP, TCP hoặc UDP khi không frame đã đánh dấu nào dùng tầng đó" |

Theo Bảng 5, luật "hai lượt cho cùng chỉ số con" của mục C.4.5 giữ nguyên. Câu về display filter gộp luôn phần mà R1-09a còn nợ.
