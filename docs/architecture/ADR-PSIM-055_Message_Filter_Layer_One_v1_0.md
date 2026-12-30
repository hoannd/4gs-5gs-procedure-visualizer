# ADR-PSIM-055 Lớp một của bộ lọc riêng tư: thay giá trị ở nhãn và ở byte

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-055 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-30 |
| Work package | R1-13b (`PSIM-124`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả bảy điểm ngày 2026-12-30 |
| Bản vá của SAD | Chưa làm; văn bản ở Mục 5 |
| Nguồn | SAD-PSIM-001 bản 1.21, mục C.9.1, C.9.2 và C.9.4; IMP-PSIM-001 bản 1.8, Bảng 45; ADR-PSIM-054 |

## 1. Bối cảnh

Một Message Detail chứa định danh ở hai nơi: nhãn của cây IE, và byte của tab Hex. R1-13a đã cho giá trị giả của mỗi định danh. R1-13b ghi giá trị giả đó vào cả hai nơi. SAD đã nêu nguyên tắc ở Bảng C9-4. Tài liệu này nêu các điểm mà SAD để ngỏ, và một điểm mà mã làm khác SAD.

Cách kiểm: tôi chạy bộ lọc trên mọi Message Detail có ở `test/golden/`, gồm 20 trace. Tôi tìm IMSI, IMEI, địa chỉ và tên máy của lab trong nhãn và trong byte. Tôi cũng tìm các node có byte đã đổi mà nhãn thì chưa.

Hình 1 vẽ đường đi của một message. Cách đọc: đi từ trên xuống; mã L là điểm ở Bảng 1.

**Hình 1 - Lớp một xử lý một message**

```mermaid
flowchart TD
    A["Message Detail thật"] --> B["Tìm node có field trong danh mục"]
    B --> C{"Đọc được giá trị?"}
    C -->|"Có"| D["Ghi giá trị giả vào byte, cùng cách mã hoá"]
    C -->|"Không"| E["Xoá giá trị. L-4"]
    D --> F["Sửa bản chép ở các khối byte khác. L-2"]
    E --> F
    F --> G["Che byte mà không node nào mô tả. L-1"]
    G --> H["Viết lại nhãn theo giá trị giả và byte mới. L-5"]
    H --> I["Message Detail đã lọc, có danh sách vùng đã che"]
```

Theo Hình 1, nhãn được viết lại sau cùng. Vì vậy một nhãn có chép byte dưới dạng hex luôn khớp với tab Hex.

## 2. Quyết định

Bảng 1 nêu bảy điểm. Owner đã duyệt cả bảy. Cách đọc: cột "SAD nói" là điều có ở SAD 1.21; cột "Quyết định" là điều mã đang làm; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Bảy điểm đã duyệt**

| Mã | SAD nói | Quyết định | Đổi về sau |
|---|---|---|---|
| L-1 | Bảng C9-4: mọi nơi khác không đổi | **Khác SAD.** Che mọi byte mà không node nào của message mô tả: header Ethernet, IP, SCTP, TCP, và message khác trong cùng frame. Pack `raw` giữ các header, và vẫn che message khác | Dễ, trừ pack đã xuất bản |
| L-2 | Không nêu | Sửa cả bản chép của giá trị ở khối byte khác. Không tìm được bản chép thì che cả vùng gốc, ví dụ header HTTP/2 đã nén | Dễ |
| L-3 | Bảng C9-2: tên máy của node thay bằng tên trong Topology Map | Thay bằng một tên giả cùng độ dài, giữ dấu chấm. Topology Map chỉ có địa chỉ, không có tên máy | Dễ, trừ pack đã xuất bản |
| L-4 | Ghi đè bằng một mẫu cố định | Byte là `*`, nhãn là `[removed]`. Cũng dùng khi giá trị giả dài hơn chỗ của giá trị thật. Địa chỉ `0.0.0.0` được giữ | Dễ |
| L-5 | Nhãn của node cha có chép giá trị của con thì được thay | Giá trị dài, như IMSI, được thay ở mọi nhãn của message. Số ngắn, như TMSI và mã cell, chỉ được thay ở node của nó và các node quanh nó | Dễ |
| L-6 | Xoá loại D: SMS và dữ liệu người dùng trong container | Thêm loại `content` vào danh mục, với bảy field ở Bảng 2. Xoá ở cả hai chế độ, cùng mọi node con | Dễ |
| L-7 | Không nêu | Giữ `Origin-Realm` và `Destination-Realm`, vì realm là tên của mạng, như PLMN | Dễ |

Theo Bảng 1, L-1 và L-3 quan trọng nhất, vì chúng đổi điều người xem thấy.

**Vì sao che header (L-1).** Có ba lý do:

- Header có địa chỉ IP và địa chỉ MAC của node. Địa chỉ MAC chưa có trong Bảng C9-2.
- Một frame có thể chứa message của thuê bao khác. Cây IE của message đang xem không cho biết điều đó, và lớp hai chỉ tìm định danh của UE đang xem.
- Checksum của SCTP và TCP được tính trên nội dung thật, và không dùng key. Ai có pack thì có thể thử từng IMSI để tìm giá trị khớp với checksum.

Cái giá: người xem không đọc được byte của header ở tab Hex. Nhãn của các lớp header vẫn còn ở tab Decoded, với địa chỉ giả.

**Vì sao số ngắn chỉ được thay gần node của nó (L-5).** Trong lab, một TMSI có thể bằng `0x00000001`, và một TEID cũng vậy. Thay ở mọi nhãn sẽ làm sai nhãn của TEID, trong khi byte của TEID không đổi. Nếu một số ngắn còn sót ở chỗ khác, lớp hai của R1-13c phải tìm ra.

## 3. Danh mục: phần thêm vào

Phần này nêu các mục mới của `content/adapters/privacy.yaml`. Mã của lõi không chứa tên field nào, nên mọi quy tắc theo field nằm ở file này. Cách đọc Bảng 2: mỗi dòng là một mục của file.

**Bảng 2 - Mục mới của danh mục**

| Mục | Nội dung | Dùng để làm gì |
|---|---|---|
| `texts` | Các mẫu văn bản, như `imsi-...`, `suci-...`, `5g-guti-...`, địa chỉ IP | Tìm giá trị nằm trong path, địa chỉ callback và Session-Id |
| `without_network` | `nas-5gs.mm.suci.msin` | Ghép MSIN với PLMN bên cạnh, để MSIN và IMSI cho cùng chữ số giả |
| `bit_lengths`, `member_bit_lengths` | `gtpv2.ecgi_eci`: 28 bit; `gNBValue` lấy độ dài ở `bitLength` | Biết mã cell dài bao nhiêu bit khi nhãn không nói |
| `member_paths` | `json.path_with_value` | Biết path của một giá trị JSON |
| `fields.content` | `nas-eps.emm.nas_msg_cont`, `nas-eps.esm.user_data_cont`, `gsm_a.rp.tpdu`, `gsm_sms`, `gsm_sms_ud`, `gsm_sms.sms_text`, `gsm_sms.sms_body` | Loại D |
| `fields.composite` | Thêm `nas-5gs.mm.suci.nai`, `http2.request.full_uri` | Hai chỗ có định danh bên trong mà R1-13a chưa có |

Theo Bảng 2, thêm một dạng văn bản mới chỉ cần sửa dữ liệu. `make field-check` thấy mọi field này trên tshark 4.6.11 của bản pin.

## 4. Kết quả, giới hạn và việc để lại

Trên 20 trace golden, không còn IMSI, IMEI, địa chỉ hay tên máy nào của lab trong nhãn và byte. Ba dạng mà IMP đòi đều cho cùng giá trị giả ở cây IE và ở tab Hex: BCD trong NAS, văn bản trong Diameter, và SUPI trong JSON. Bộ lọc cần dưới một giây cho 128 message.

Các giới hạn cần biết:

- **Bộ lọc chưa chạy ở S9.** R1-13d mới bật nó. Pack của trace lab vẫn là `raw` như trước.
- **Thời gian tuyệt đối chưa đổi**, kể cả trong Session-Id và header `date`. Việc này thuộc R1-13c.
- **Lớp một chỉ biết danh mục.** Một field mới của Wireshark có thể mang IMSI mà danh mục không biết. Lớp hai của R1-13c tìm trường hợp đó.
- **Lab chưa có SMS, IPv6, MSISDN, SUCI có che và message đã ghép từ nhiều frame.** SMS, IPv6 và message đã ghép chỉ được thử bằng dữ liệu tự tạo. MSISDN và SUCI có che chỉ có phép thử ở R1-13a.
- Hai giá trị thật có cùng một giá trị giả trong một pack thì bộ lọc báo lỗi, theo ADR-PSIM-054. Thông báo lỗi không chứa giá trị nào.

Các giới hạn này không chặn R1-13b. R1-13c phải xong trước khi nhận trace thật.

## 5. Văn bản cần đổi trong SAD

Bảng 3 nêu các câu cần đổi theo các điểm trên. Cách đọc: "Thêm" nghĩa là giữ câu cũ và viết câu mới ngay sau nó.

**Bảng 3 - Câu cần đổi trong SAD**

| Điểm | Vị trí | Đổi thành |
|---|---|---|
| L-1 | Bảng C9-4, trước dòng "Mọi nơi khác" | Thêm dòng: "Byte mà không node nào của message mô tả"; "Ghi đè bằng mẫu cố định"; "Vùng byte có trong `privacy.masked`" |
| L-2 | Mục C.9.4, sau Bảng C9-4 | Thêm: "Một giá trị có thể nằm ở nhiều khối byte. Bộ lọc sửa mọi bản chép; khi vùng gốc có dạng khác, như header đã nén, cả vùng bị che." |
| L-3 | Bảng C9-2, dòng "Tên máy của node" | "Thay bằng tên giả cùng độ dài, giữ dấu chấm" |
| L-4 | Mục C.9.4, sau Bảng C9-4 | Thêm: "Mẫu cố định là `*` ở byte và `[removed]` ở nhãn." |
| L-5 | Bảng C9-4, dòng "Nhãn của node cha" | Thêm: "Giá trị dài được thay ở mọi nhãn của message; số ngắn chỉ ở các node quanh nó" |
| L-6 | Bảng C9-2 | Thêm dòng loại D với các field ở Bảng 2 |
| L-7 | Mục C.9.2, đoạn "PLMN, mã vùng, APN và DNN" | Thêm realm của Diameter vào danh sách |

Theo Bảng 3, mọi thay đổi nằm ở chương C.9. Bản vá SAD là một pull request riêng.
