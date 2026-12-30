# ADR-PSIM-056 Gán message đầy đủ: bước mã hoá, mâu thuẫn về vai và biến thể nhiều màn hình

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-056 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-30 |
| Work package | R1-12a (`PSIM-119`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả sáu điểm ngày 2026-12-30 |
| Bản vá của SAD | Chưa làm; văn bản ở Mục 6 |
| Nguồn | SAD-PSIM-001 bản 1.21, mục B.5.3, C.3.6, C.8.1, C.8.2, C.8.5, E.4.6 và Z.2.8; ADR-PSIM-014, 035, 043 và 052 |

## 1. Bối cảnh

Stage S7 Bind nối mỗi bước của màn hình với message trong trace. Trước work package này, S7 chỉ gán được message mà PSIM đọc được, và chỉ thử trên biến thể có một màn hình. SAD đã nêu hai pha cho message mã hoá, nhưng để ngỏ sáu điểm. Tài liệu này nêu cách mã đang làm ở sáu điểm đó.

Cách kiểm: tôi chạy S1 đến S7 trên sáu trace lab bằng Wireshark 4.6.11 của bản pin. Ba trace có message đọc được, và ba trace có message mã hoá mà PSIM không có key. Với ba trace sau, bảng kiểm được viết khi có key, nên nó cho biết message thật của từng bước.

Hình 1 vẽ thứ tự các pha sau khi sửa. Cách đọc: đi từ trên xuống; mỗi pha chỉ nhận các bước mà pha trước chưa gán.

**Hình 1 - Các pha của S7 cho cả biến thể**

```mermaid
flowchart TD
    IN["Mọi màn hình của biến thể, message của UE, bảng TLS của S2"] --> P1["Pha 1: gán node cho từng vai, chung cho mọi màn hình"]
    P1 --> P2["Pha 2: neo bằng message của signature"]
    P2 --> P3["Pha 3: gán theo loại message"]
    P3 --> CHECK{"Message đúng loại nhưng ở node khác?"}
    CHECK -->|"Có"| ROLE["NO_PACKET, lý do role_conflict, chờ người xem"]
    CHECK -->|"Không"| P4["Pha 4: gán theo vị trí, lặp tới khi không còn kết quả mới"]
    P4 --> P5["Pha 5: gán theo khoảng thời gian cho TLS"]
    P5 --> P6["Pha 6: NO_PACKET kèm lý do"]
```

Theo Hình 1, thứ tự các pha giữ như SAD. Phần mới là phép kiểm vai ở pha 3, vòng lặp ở pha 4, và việc cả biến thể đi qua các pha cùng một lần.

## 2. Quyết định

Bảng 1 nêu sáu điểm. Cách đọc: cột "SAD nói" là điều có ở SAD 1.21; cột "Mã đang làm" là quyết định mà Owner đã duyệt ngày 2026-12-30.

**Bảng 1 - Sáu quyết định**

| Mã | SAD nói | Mã đang làm |
|---|---|---|
| B-1 | Nêu thuật toán cho một màn hình; không nêu biến thể nhiều màn hình | Mọi màn hình được gán trong một lần. Vai và message đã dùng là chung. Giữa hai màn hình, chỉ giữ thứ tự của các bước trên cùng một giao diện |
| B-2 | Pha 4 gán một-một khi số bước bằng số bản ghi trong đoạn | Làm đúng như vậy, và lặp lại: một kết quả của pha 4 cũng đóng được đoạn của bước khác. Nếu hai đoạn cùng muốn một bản ghi thì không đoạn nào được gán |
| B-3 | Khi hai số khác nhau, các bước "ở lại cho con người" | Bước là NO_PACKET với lý do mới `ciphered_not_assigned`. Các bản ghi có thể đúng nằm ở `alternatives` |
| B-4 | Mâu thuẫn về vai được đánh dấu, và người làm gán tay | Bước là NO_PACKET với lý do mới `role_conflict:<lifeline>`, kèm message ở `alternatives`. `psim publish` đòi xác nhận từng bước như vậy |
| B-5 | Pha 5 cần lưu lượng TLS không đọc được trong khoảng của instance, nhưng không stage nào ghi thời điểm của nó | S2 ghi cho mỗi kết nối TLS các khoảng có dữ liệu, và tên giao diện. Im lặng quá 1 giây thì bắt đầu khoảng mới |
| B-6 | Không nêu lề thời gian của pha 5 | Dùng đúng từ `t_start` tới `t_end`, không có lề 1 giây |

Theo Bảng 1, B-3 và B-4 thêm hai lý do mà người dùng nhìn thấy. B-5 thêm trường vào báo cáo của S2. Ba điểm còn lại chỉ đổi cách S7 chọn.

Lý do của các điểm khó thấy:

- **B-1.** Hai màn hình có thể vẽ hai việc mà mạng làm cùng lúc. Trên `lab/4g/1a`, MME gửi Update Location Request ở frame 169, trước ESM Information Response ở frame 171. Màn hình "security" vẽ message sau, và màn hình "session" vẽ message trước. Nếu bắt mọi bước theo thứ tự của màn hình, bước ESM sẽ không có message.
- **B-2.** Ba bước NAS cuối của màn hình "security" không có bước đọc được nào ở phía sau. Bước NAS kế tiếp là Attach Accept ở màn hình "completion", và nó cũng mã hoá. Pha 4 gán Attach Accept trước, rồi mới đóng được đoạn của ba bước kia. Mỗi vòng lặp dùng cùng một luật đếm, nên một đoạn có số bước lệch số gói vẫn không được gán.
- **B-4.** Chọn bừa một trong hai node là che đi một sự kiện của trace, ví dụ một handover mà màn hình không vẽ. PSIM vì vậy để người xem quyết định. Chỉ khoảng giữa message đầu và message cuối của signature được xét, vì ngoài khoảng đó có thể là một procedure khác.
- **B-6.** Lưu lượng TLS không cho biết nó thuộc UE nào. Thêm lề thì dễ lấy nhầm lưu lượng của việc khác.

Có hai luật đếm nhỏ đi kèm B-2. Phần mã hoá nằm trong một message NAS đọc được trên cùng giao diện không được đếm, vì nó không phải là message riêng. Một bước có `multi` làm đoạn của nó không được gán, vì số gói của bước đó không biết trước.

## 3. Kết quả trên trace lab

Mục này nêu kết quả của S7 sau khi sửa. Bảng 2 so các bước có gói với bảng kiểm. Cách đọc: mỗi dòng là một trace và một biến thể; cột "Lệch" là số bước khác bảng kiểm.

**Bảng 2 - Số bước theo cách gán**

| Trace | Biến thể | Đọc được | CIPHERED theo vị trí | CIPHERED theo khoảng | Lệch |
|---|---|---|---|---|---|
| `lab/4g/1a` | 4g/1a, ba màn hình | 25 | 0 | 0 | 0 |
| `lab/4g/4a` | 4g/4a | 6 | 0 | 0 | 0 |
| `lab/5g/4a` | 5g/4a | 11 | 0 | 0 | 0 |
| `long/4g/nas-ciphered` | 4g/1a, ba màn hình | 20 | 5 | 0 | 0 |
| `long/5g/nas-ciphered` | 5g/4a | 10 | 1 | 0 | 0 |
| `long/5g/sbi-tls`, không có key | 5g/3a | 5 | 0 | 2 | 0 |
| `long/5g/sbi-tls`, không có key | 5g/4a | 7 | 0 | 4 | 0 |

Theo Bảng 2, không bước nào lệch bảng kiểm. Cả sáu bước gán theo vị trí đều trúng message thật. Trên `long/4g/nas-ciphered`, message mã hoá thứ sáu đến sau Attach Complete. Màn hình không vẽ bước nào ở đó, và message không bị gán cho bước nào. Trên trace đọc được `lab/4g/1a`, message ở chỗ này là EMM Information.

Hai điểm khi đọc số liệu này:

- Bảng kiểm của các trace này còn là bản nháp, do tôi viết. Nó chưa phải là lời xác nhận của một người.
- Bảng kiểm 5g/4a của ba trace dài còn dùng tên `s12` cho cả request và response của PFCP. ADR-PSIM-043, điểm C-1, đã tách thành `s12` và `s12a`, nên tôi sửa tên dòng thứ hai.

Trên các trace golden đã có, S7 cho cùng kết quả như trước. `manifest_id` và `instance_id` đổi vì `DECODING_ENGINE_REV` lên 9.

## 4. Các phương án khác

Bảng 3 nêu các phương án không chọn. Cách đọc: mỗi dòng là một phương án cho một điểm của Bảng 1.

**Bảng 3 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| B-1 | Gán từng màn hình riêng | Một message có thể được gán hai lần, và một vai có thể có hai node ở hai màn hình |
| B-2 | Chạy pha 4 đúng một lần | Bước cần kết quả của một bước mã hoá khác sẽ còn trống, dù vị trí của nó đã rõ |
| B-3 | Dùng `not_found` cho mọi trường hợp | Người xem sẽ nghĩ trace không có gói, trong khi có gói mà PSIM không chọn |
| B-4 | Đánh dấu cả instance, không đánh dấu bước | Cần thêm cột trong database, mà người xem vẫn phải tìm xem bước nào sai |
| B-5 | S7 đọc lại trace để tìm TLS | S7 không dùng Wireshark; đọc lại trace 1 GB mất vài phút |
| B-6 | Dùng lề 1 giây như pha 0 | Kết nối SBI mang việc của nhiều UE, nên dễ gán sai hơn |

Theo Bảng 3, phần lớn phương án khác đơn giản hơn, nhưng làm mất một điều mà người duyệt cần thấy.

## 5. Hệ quả và giới hạn

Phần này nêu điều các work package sau cần biết.

- R1-19b hiện câu của hai lý do mới trong popup. Hôm nay web hiện mã của lý do.
- Dòng tóm tắt kết nối của Bảng E4-7 cần tên server và cỡ dữ liệu. Evidence Pack chưa mang các giá trị đó.
- **TLS không thuộc UE nào.** Khi nhiều UE hoạt động cùng lúc, bước SBI có thể nhận CIPHERED vì lưu lượng của UE khác. Vì vậy cách gán này có độ tin cậy 0,2 và luôn cần người xác nhận.
- **Một lifeline có hai node.** Nếu mạng tách một chức năng thành hai node cùng loại, S7 có thể báo mâu thuẫn về vai dù trace đúng. Người duyệt xác nhận bước đó, hoặc gán tay khi R1-14 có công cụ.
- **Bước NAS cuối cùng.** Nếu sau nó không có bước nào có gói, bước đó không được gán theo vị trí, vì đoạn của nó không có điểm cuối.
- Lab chưa có trace nào có mâu thuẫn về vai. Phần đó chỉ được thử bằng message tự tạo.

Các giới hạn trên đều dẫn tới một bước chờ người xem, không dẫn tới một liên kết sai mà không ai biết.

## 6. Văn bản cần đổi trong SAD

Bảng 4 nêu các câu cần đổi, để người viết bản vá SAD chép vào. Cách đọc: "Thêm" nghĩa là giữ câu cũ và viết câu mới ngay sau nó.

**Bảng 4 - Câu cần đổi trong SAD**

| Điểm | Vị trí | Đổi thành |
|---|---|---|
| B-1 | Mục C.8.2, trước Hình C8-1 | Thêm: "Mọi màn hình của biến thể được gán trong một lần. Vai và message đã dùng là chung. Giữa hai màn hình, chỉ thứ tự trên cùng một giao diện được giữ." |
| B-2 | Mục C.8.2, "Pha 4, vị trí" | Thêm: "Pha này lặp lại tới khi không có kết quả mới, và một bước vừa được gán cũng là điểm biên. Khi hai đoạn cùng nhận một bản ghi, không đoạn nào được gán." |
| B-3 | Bảng E4-6 | Thêm `ciphered_not_assigned`, NO_PACKET: "Có message mã hoá ở khoảng này, nhưng không rõ message nào là của bước" |
| B-4 | Mục C.8.2, "Pha 1, vai", câu cuối | Đổi "instance được đánh dấu là mâu thuẫn về vai" thành "bước sau là NO_PACKET với lý do `role_conflict:<lifeline>`" |
| B-4 | Bảng E4-6 | Thêm `role_conflict:<lifeline>`, NO_PACKET: "Có message đúng loại, nhưng ở một node khác với node của lifeline" |
| B-4 | Mục C.8.6, "Xuất bản bằng CLI", luật đầu | Thêm: "Bước có mâu thuẫn về vai cũng phải được nêu tên." |
| B-5 | Mục C.3.6, đoạn nêu kết quả của Probe | Thêm: "Mỗi kết nối có `interface`, và `activity` là các khoảng thời gian có dữ liệu; im lặng quá 1 giây thì bắt đầu khoảng mới." |
| B-5 | Mục Z.2.8, `tls` của `decipher_report` và `decode_report` | Thêm hai thuộc tính tuỳ chọn: `interface`, và `activity` là danh sách `{first_ts, last_ts, frames}` |
| B-6 | Mục C.8.2, "Pha 5, khoảng thời gian" | Thêm: "Khoảng này là từ `t_start` tới `t_end`, không có lề." |

Theo Bảng 4, chỉ một câu cũ bị đổi; các dòng khác thêm câu hoặc giá trị. Pull request của bản vá phải bỏ phần của ADR này ở `packages/psim_core/test/test_json_schemas.py`.
