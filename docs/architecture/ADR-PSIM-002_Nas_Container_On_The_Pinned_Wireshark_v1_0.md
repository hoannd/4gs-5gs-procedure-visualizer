# ADR-PSIM-002 NAS message container trên bản Wireshark được pin

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-002 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-28 |
| Work package | R0-03 (`PSIM-11`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt mọi đề xuất ngày 2026-12-28 |
| Bản vá của SAD | SAD-PSIM-001 bản 1.7 |

## 1. Bối cảnh

R0-03 chạy lại trên Wireshark 4.6.11 các câu "Đã kiểm" của SAD-PSIM-001 bản 1.1, vốn được kiểm trên 4.2.2. Tài liệu này ghi mọi chỗ mà kết quả khác SAD, và cách xử lý từng chỗ. Owner đã duyệt mọi đề xuất ngày 2026-12-28. Số liệu đầy đủ nằm ở TST-PSIM-001.

Có một điểm lệch làm hỏng một phần thiết kế, và bốn điểm nhỏ. Điểm lớn nằm ở IE "NAS message container" của 5GS. Theo mục C.3.4 của SAD, Registration Request đầy đủ nằm trong IE này, bên trong Security Mode Complete. Một bước của scenario trỏ tới message đó, nên Wireshark phải đọc được nó.

## 2. Điểm lớn: Wireshark không còn tự mở container

Wireshark 4.2.2 luôn đọc nội dung của container. Bản 4.6.11 chỉ đọc khi message ngoài có security header loại 0, hoặc khi preference `nas-5gs.null_decipher` bật. Tôi thấy điều này theo ba cách: trên message tự tạo, trên trace lab 5GS, và trong mã nguồn `packet-nas_5gs.c` của hai bản. Bản 5.0.1 làm giống 4.6.11.

Hệ quả: bước đổi nhãn ở Bảng C3-7 của SAD (loại 2 thành 1, loại 4 thành 3) không còn đủ. Bảng 1 nêu loại message mà tshark in ra. Cách đọc: `0x5e` là Security Mode Complete, `0x41` là Registration Request bên trong nó.

**Bảng 1 - Kết quả với NAS message container**

| Message thử | SAD nói, theo 4.2.2 | 4.6.11, preference tắt | 4.6.11, preference bật |
|---|---|---|---|
| Header loại 1, container chứa NAS plain | `0x5e` và `0x41` | Chỉ `0x5e` | `0x5e` và `0x41` |
| Header loại 1, container chứa byte ngẫu nhiên | Có cây con sai | Không có cây con | Có cây con sai |
| Header loại 2, payload là NAS plain | Không đọc | Không đọc | Đọc được |
| Trace lab, Security Mode Complete, header loại 4 | — | Không đọc | `0x5e` và `0x41` |

Theo Bảng 1, khi preference bật, 4.6.11 xử lý container giống 4.2.2. Điều mới là preference này cũng làm Wireshark đọc payload của mọi message còn header loại 2 hoặc 4, kể cả message chưa giải mã.

### 2.1 Quyết định

Quyết định là bật `nas-5gs.null_decipher` trong profile `psim`, và thêm một luật cho adapter. Luật đó là: **sau stage Decipher, một PDU NAS-5GS còn header loại 2 hoặc 4 là chưa giải mã; adapter và Detail pass bỏ mọi thứ Wireshark đọc được sau header của nó.** Preference của 4G, `nas-eps.null_decipher`, vẫn tắt như SAD.

Luật này không phải là đoán. `nas-decipher` đổi nhãn mọi message mà nó đã mở và đã kiểm, nên nhãn còn lại cho biết chắc chắn message nào chưa mở. Hình 1 vẽ cách một PDU đi qua luật mới.

```mermaid
flowchart TD
    A["PDU NAS-5GS trong trace dẫn xuất"] --> B{"Header loại 2 hoặc 4?"}
    B -->|"Có"| C["Ghi CIPHERED, bỏ cây con của Wireshark"]
    B -->|"Không"| D{"Có container, và ngữ cảnh chưa được mở?"}
    D -->|"Có"| E["Thay cây con của container bằng một node: nội dung đã mã hoá"]
    D -->|"Không"| F["Dùng cây của Wireshark, gồm cả message trong container"]
```

**Hình 1 - Cách đọc một PDU NAS-5GS khi preference bật**

Theo Hình 1, nhánh thứ hai đã có trong mục C.3.4 của SAD. Chỉ nhánh thứ nhất là mới.

### 2.2 Các phương án khác

Bảng 2 so bốn phương án. Cách đọc: cột cuối nêu lý do chính để chọn hoặc không chọn.

**Bảng 2 - Phương án cho NAS message container**

| Phương án | Được | Mất | Kết luận |
|---|---|---|---|
| A. Bật preference, thêm luật cho adapter | Đọc đủ container; không sửa Wireshark | Lệch câu "không bật `null_decipher` mặc định" ở A.4 và C.3.2, riêng cho 5GS | Đã chọn |
| B. Chỉ bật khi trace không còn message 5GS nào chưa mở | Không cần luật mới | Một UE thiếu key làm mất container của mọi UE khác | Không chọn |
| C. Giữ preference tắt, `nas-decipher` ghi lại message thành loại 0 | Không đụng preference | Message ngắn đi 7 byte, trái luật giữ nguyên độ dài của Bảng C3-7 | Không chọn |
| D. Vá một dòng trong Wireshark | Hành vi đúng như 4.2.2 | Bản pin không còn là bản chính thức; phải giữ bản vá qua mỗi lần nâng | Không chọn |

Theo Bảng 2, phương án A rẻ nhất, và chỉ thay một giá trị trong profile. Ba lý do mà mục C.3.2 nêu để tắt preference được giữ bằng luật ở mục 2.1: quyết định vẫn theo từng UE, vẫn được ghi lại, và không dựa vào phép đoán của Wireshark.

Trace của biến thể 3a không có message NAS nào cần container. Vì vậy quyết định này không chặn R0-04. R0-08, là step viết profile `psim`, làm theo nó.

## 3. Bốn điểm nhỏ

Các điểm này không làm đổi thiết kế. Bảng 3 nêu chúng, để mỗi điểm lệch đều có quyết định.

**Bảng 3 - Bốn điểm lệch nhỏ**

| Mã | SAD nói | Đo được | Quyết định |
|---|---|---|---|
| W-1 | Bảng Z1-2: tên hiển thị của `frame.len` và `frame.cap_len` là "Frame length on the wire" và "Frame length stored into the capture file" | "Frame Length" và "Capture Length" | Sửa Bảng Z1-2. Tên field và kiểu không đổi |
| W-2 | Mục Z.1: phụ lục có 322 tên field | 325. Phép đếm cũ bỏ sót ba tên bắt đầu bằng `_ws` | Sửa con số. Cả 325 tên đều còn trên 4.6.11 |
| W-3 | Mục C.4.3: `-2` chậm hơn khoảng 8 phần trăm | Chậm hơn 37 phần trăm, trên 150 000 frame GTPv2 giống nhau của máy cloud | Vẫn dùng `-2`, vì lý do là tính đúng. R0-15 đo lại trên trace lớn |
| W-4 | Bảng Z1-16: field của IKEv2 bắt đầu bằng `isakmp` | Đúng trên 4.6.11. Trên 5.0.1, tiền tố đổi thành `ike` | Giữ `isakmp` khi còn pin 4.6.11. Nếu cổng G0 chọn 5.0 thì sửa Z.1 và F.4 |

Theo Bảng 3, chỉ W-4 có thể kéo theo việc sửa sau này, và chỉ khi đổi dòng Wireshark. Chưa có adapter nào dùng các field đó.

Ngoài ra, có một chỗ SAD để trống mà nay đã có số: giá trị "không giải mã T-PDU" của `gtp.dissect_tpdu_as` là `None`.

## 4. Hệ quả

SAD-PSIM-001 bản 1.7 vá năm nơi: A.4 và C.3.2 (câu về `null_decipher`), C.3.4 (Bảng C3-6 và Hình C3-6), ví dụ manifest ở C.1.4, chương C.4 (Bảng C4-2 và số đo của `-2`), và Z.1.

Hai điều đi theo. Thứ nhất, ví dụ manifest đổi một đầu vào, nên ba mã băm của ví dụ được tính lại ở mọi part có dùng chúng, và trong test của `psim_core`. Thứ hai, stage Probe đọc trace trước khi giải mã, nên `probe.yaml` vẫn tắt cả hai preference `null_decipher`. `make field-check` đã ghi hành vi thật của bản pin, nên nó báo lỗi nếu một bản Wireshark sau này lại đổi.
