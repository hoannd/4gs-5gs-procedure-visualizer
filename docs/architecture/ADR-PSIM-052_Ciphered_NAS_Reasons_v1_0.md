# ADR-PSIM-052 Lý do của NAS còn mã hoá và luật cho NAS message container

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-052 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-30 |
| Work package | R1-06b (`PSIM-97`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả sáu điểm ngày 2026-12-30 |
| Bản vá của SAD | Chưa làm; văn bản ở Mục 6 |
| Nguồn | SAD-PSIM-001 bản 1.21, mục C.3.4, C.3.5, C.3.10, C.5.1, E.4.6 và Z.2.3; ADR-PSIM-002, 025, 033 và 048 |

## 1. Bối cảnh

Khi mạng mã hoá NAS và PSIM không có key, người xem vẫn phải biết có một message ở đó, và vì sao không đọc được nó. SAD đã nêu trạng thái CIPHERED cho việc này. Tài liệu này nêu cách ba stage S3, S4 và S8 ghi lý do, và sáu điểm mà SAD để ngỏ.

Cách kiểm: tôi chạy S1 đến S6 trên hai trace NAS mã hoá của lab, `long/4g/nas-ciphered` (EEA2) và `long/5g/nas-ciphered` (NEA2), bằng Wireshark 4.6.11 của bản pin. Trên main, tôi thấy hai lỗi:

- Không message nào có lý do. Popup sẽ không giải thích được trạng thái CIPHERED.
- Ở trace 5GS, Service Request của frame 877 đọc được, nhưng NAS message container bên trong nó thì đã mã hoá. PSIM ghi container là một message rõ, bị hỏng, có loại `nas-5gs.unknown`. Đó là một loại sai.

Lỗi thứ hai có nguyên nhân đã nêu ở ADR-PSIM-002: security header không báo rằng container đã mã hoá, và Wireshark vẫn vẽ một cây con. Chỉ S3 theo dõi ngữ cảnh bảo mật, nên chỉ S3 biết container nào đọc được.

Hình 1 vẽ cách điều S3 biết đi tới hai stage sau. Cách đọc: đi từ trên xuống; file ở giữa là phần mới.

**Hình 1 - Lý do đi từ S3 tới S4 và S8**

```mermaid
flowchart TD
    S3["S3 Decipher theo dõi từng ngữ cảnh NAS"] --> TRACE["Trace dẫn xuất"]
    S3 --> NOTES["nas-notes.json: một dòng cho mỗi message báo hiệu có NAS"]
    TRACE --> S4["S4 Index"]
    NOTES --> S4
    TRACE --> S8["S8 Detail"]
    NOTES --> S8
    S4 --> RECORD["Message Record: cipher_reason"]
    S8 --> DETAIL["Message Detail: cipher_note"]
```

Theo Hình 1, S4 và S8 đọc cùng một file, nên một message luôn có cùng một lý do ở bảng message và ở popup.

## 2. Quyết định

Bảng 1 nêu sáu điểm. Cách đọc: cột "SAD nói" là điều có ở SAD 1.21; cột "Mã đang làm" là quyết định mà Owner đã duyệt ngày 2026-12-30.

**Bảng 1 - Sáu quyết định**

| Mã | SAD nói | Mã đang làm |
|---|---|---|
| C-1 | Message Record chỉ có `cipher_state` | Thêm trường tuỳ chọn `cipher_reason`. Message Detail ghi cùng mã đó ở `cipher_note`, là trường đã có |
| C-2 | Không nêu cách S4 và S8 biết trạng thái của ngữ cảnh | S3 ghi file `nas-notes.json` trong thư mục của manifest |
| C-3 | Bảng E4-6 có `nas_no_key`, `nas_verify_failed`, `nas_fragmented` | Thêm `nas_no_context`: trace không cho biết message dùng ngữ cảnh nào |
| C-4 | Như trên | Thêm `nas_partly_ciphered`: header loại 5 của NAS-EPS, tức chỉ một phần được mã hoá |
| C-5 | Container là `ciphered` khi ngữ cảnh chưa được mở | Container chỉ được đọc khi S3 biết chắc ngữ cảnh dùng thuật toán null. Không biết thì coi là đã mã hoá |
| C-6 | S3 chỉ đọc lại trace khi có ngữ cảnh cần xử lý | S3 đọc lại mọi trace có NAS, vì nó phải ghi lý do cả khi không mở được gì |

Theo Bảng 1, C-1, C-3 và C-4 thêm giá trị mà người dùng nhìn thấy. C-2 và C-6 là việc bên trong pipeline. C-5 chọn phía an toàn: PSIM thà nói "chưa đọc được" còn hơn hiện một loại message sai.

Lý do của ba điểm khó thấy:

- **C-3.** `nas_no_key` khuyên người xem tìm key cho một ngữ cảnh đã biết. Khi UE trở lại từ idle, trace mã hoá không cho biết ngữ cảnh nào, vì TMSI mới nằm trong một message đã mã hoá. Hai câu trả lời cho người xem là khác nhau, nên cần hai mã.
- **C-5.** Wireshark không có field riêng cho container. Luật vì vậy là: một lớp `nas-5gs` nằm trong một lớp `nas-5gs` khác là container.
- **C-6.** Chi phí là một lượt đọc các frame SCTP. Trên trace 1 GB có thuật toán null, lượt đó đã có sẵn, và S3 hết 72 giây (ADR-PSIM-049). Với trace không có thuật toán null, lượt này là mới. Tôi chưa đo riêng trường hợp đó.

Kèm theo, S3 nay đếm message mã hoá theo byte đầu của từng PDU, không theo số header mà Wireshark in ra. Wireshark có thể đoán thêm header trong phần đã mã hoá, nên cách cũ đếm thừa.

## 3. Kết quả trên trace lab

Mục này nêu kết quả sau khi sửa. Bảng 2 nêu các message NAS mã hoá của hai trace. Cách đọc: mỗi dòng là một trace và một lý do.

**Bảng 2 - Message NAS mã hoá và lý do**

| Trace | Lý do | Số message | Message |
|---|---|---|---|
| `long/4g/nas-ciphered` | `nas_no_key` | 6 | Mọi message mã hoá, đều thuộc lần attach |
| `long/5g/nas-ciphered` | `nas_no_key` | 6 | Message của lần đăng ký đầu và của PDU session |
| `long/5g/nas-ciphered` | `nas_no_context` | 3 | Container của Service Request, và hai message sau idle |

Theo Bảng 2, cả 15 message không đọc được đều là `ciphered` và có lý do. Một phép thử golden so mỗi message đọc được với bảng kiểm của trace, và không message nào có loại sai. Đó là phép kiểm của R1-06b.

Trên 18 trace golden đã có, nội dung không đổi. Chỉ `manifest_id` và `instance_id` của `lab/4g/3a` và `lab/5g/3a` đổi, vì `DECODING_ENGINE_REV` lên 8. Hai trace mã hoá có `expected/` lần đầu.

## 4. Các phương án khác

Bảng 3 nêu các phương án không chọn. Cách đọc: mỗi dòng là một phương án cho một điểm của Bảng 1.

**Bảng 3 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| C-2 | Ghi lý do vào comment của frame trong trace dẫn xuất | Một frame có thể có nhiều message với lý do khác nhau. Sửa comment làm đổi cả trace không có gì để mở |
| C-2 | S4 tự theo dõi ngữ cảnh | S4 đọc trace theo nhiều phần, nên không phần nào thấy đủ ngữ cảnh |
| C-3 | Dùng `nas_no_key` cho mọi trường hợp | Người xem sẽ đi tìm key cho một ngữ cảnh mà PSIM chưa xác định được |
| C-5 | Đọc container khi cây của Wireshark không báo lỗi | Byte ngẫu nhiên đôi khi vẫn cho một cây trông hợp lệ |

Theo Bảng 3, một file riêng là cách duy nhất vừa giữ nguyên trace, vừa dùng được khi đọc theo nhiều phần.

## 5. Hệ quả và giới hạn

Phần này nêu điều các work package sau cần biết.

- R1-12a đọc `cipher_reason` để ghi `reason` của binding. R1-19b hiện câu tương ứng trong popup; hôm nay web chưa dùng trường này.
- Mọi trace có `manifest_id` mới. Kết quả cũ không bị sửa.
- **NAS sau idle.** Với thuật toán thật, PSIM chưa nối được ngữ cảnh cũ, nên các message đó là `nas_no_context`. R2 có key thì mở được Accept, và khi đó nối được.
- **TMSI được cấp lại.** Khi Accept bị mã hoá, S5 không thấy TMSI chuyển sang một UE khác. Nếu mạng cấp lại đúng TMSI đó, message sau idle của UE sau bị gộp vào UE trước. Phép thử "cấp lại số" của golden vì vậy chỉ chạy trên trace mà S3 mở được. Lỗi này có từ trước ADR này.
- **Kiểu đầu vào.** `long/4g/nas-ciphered` vẫn bị nhận là "một case". ADR-PSIM-048, Mục 4, đã nêu giới hạn này, nên phép thử về kiểu đầu vào bỏ qua trace đó.
- `nas_partly_ciphered` chỉ được thử bằng message tự tạo; lab chưa có trace nào có header loại 5.

Vì các giới hạn trên, `nas_no_context` không có nghĩa là trace bị hỏng. Nó chỉ nói rằng trace không đủ thông tin.

## 6. Văn bản cần đổi trong SAD

Bảng 4 nêu các câu cần đổi, để người viết bản vá SAD chép vào. Cách đọc: "Thêm" nghĩa là giữ câu cũ và viết câu mới ngay sau nó.

**Bảng 4 - Câu cần đổi trong SAD**

| Điểm | Vị trí | Đổi thành |
|---|---|---|
| C-1 | Bảng C5-1, dòng "Bảo mật" | Thêm trường `cipher_reason`: "lý do, chỉ có khi `ciphered`" |
| C-1 | Mục Z.2.3, lược đồ Message Record | Thêm thuộc tính tuỳ chọn `cipher_reason` với bốn giá trị: `nas_no_key`, `nas_no_context`, `nas_fragmented`, `nas_partly_ciphered` |
| C-2 | Mục C.3.10, sau Bảng C3-13 | Thêm: "S3 ghi lý do của từng message vào `nas-notes.json`. S4 và S8 đọc file này." |
| C-3 | Bảng E4-6 | Thêm `nas_no_context`, CIPHERED: "Message NAS bị mã hoá, và trace không cho biết ngữ cảnh bảo mật của nó" |
| C-4 | Bảng E4-6 | Thêm `nas_partly_ciphered`, CIPHERED: "Một phần của message NAS bị mã hoá; chưa hỗ trợ đọc phần đó" |
| C-5 | Mục C.3.4, "Rủi ro thứ hai" | Thêm: "Khi S3 không biết ngữ cảnh, container được coi là đã mã hoá." |
| C-6 | Mục C.3.5, "Tìm byte của PDU NAS" | Đổi "Khi có ngữ cảnh cần xử lý, S3 đọc lại trace" thành "Khi trace có NAS, S3 đọc lại trace" |

Theo Bảng 4, bản vá chỉ thêm câu và giá trị. Pull request của bản vá phải bỏ phần của ADR này ở `packages/psim_core/test/test_json_schemas.py`.
