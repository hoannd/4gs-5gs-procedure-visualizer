# ADR-PSIM-043 Nội dung của ba biến thể đầu của R1

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-043 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-30 |
| Work package | R1-16a (`PSIM-136`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả bảy điểm ngày 2026-12-30 |
| Bản vá của SAD | Văn bản ở Bảng 4; gom vào một bản vá chung, không sửa SAD ở pull request này |
| Nguồn | SAD-PSIM-001 bản 1.20, mục C.7, D.1, D.3, D.4, D.6, E.3 và Z.3; ADR-PSIM-008; ADR-PSIM-013 |

## 1. Bối cảnh

R1-16a viết nội dung của 4g/1a, 4g/4a và 5g/4a. Khi viết, có bảy điểm mà SAD để ngỏ, hoặc hai chỗ của SAD nói khác nhau. Tài liệu này ghi bảy điểm đó, cách nội dung đang làm, và lý do. Owner đã duyệt cả bảy điểm ngày 2026-12-30.

Cách tìm ra: mỗi bước được so với clause đang mở trong kho spec, rồi được so với message của trace lab. Sau đó chín stage chạy trên ba trace lab. Clause và phiên bản của từng bước nằm ở `verification.yaml`, cạnh file biến thể.

## 2. Quyết định

Bảng 1 nêu bảy điểm. Cách đọc: cột "SAD nói" trích bản 1.20; cột "Nội dung đang làm" là điều đã duyệt; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Bảy điểm đã duyệt**

| Mã | SAD nói | Nội dung đang làm | Đổi về sau |
|---|---|---|---|
| C-1 | Bảng D3-11, s5 và Bảng D4-10, s12: một dòng cho cả request và response | Hai step, với hậu tố chữ: `s5` và `s5a`, `s12` và `s12a`. Các số sau không đổi. Dòng thứ hai của `s12` trong bảng kiểm 5g/4a thành `s12a` | Khó hơn khi 4b và 5a dùng lại 4a |
| C-2 | Mục D.3.2 kể `hss` trước `sgw`; Bảng D6-2 đặt thuê bao và chính sách ở cuối | Theo Bảng D6-2. Mỗi màn hình của 1a chỉ có các lifeline mà nó dùng | Dễ |
| C-3 | Bảng D3-3: ESM Information ở màn hình `security`, trước Update Location | Giữ như SAD, vì spec xếp như vậy. Trace lab có thứ tự ngược lại; Mục 3 nêu lý do | Khó hơn khi 1c và 1d dùng lại 1a |
| C-4 | Bảng D4-10: hai lần gọi UpdateSMContext có cùng `match`; Bind phân biệt theo thứ tự | Mỗi lần gọi có `where` riêng, theo `up_cnx_state` hoặc `n2_sm_info_type`. Message lặp theo phiên PDU hoặc kết nối PDN có `multi: true`, như T-5 của ADR-PSIM-013 | Dễ |
| C-5 | Bảng Z3-8 và Z3-9: 4a và 4b khác nhau ở message trong 10 giây trước | Signature của hai họ `service-request` chỉ có 4a, không có `when`. R1-11b thêm điều kiện và 4b | Dễ |
| C-6 | Mục E.3.2: thêm một trường vào `interfaces.yaml` khi soạn nội dung NAS đầu tiên, để vẽ chấm ở cột của trạm | Chưa thêm. Để R1-18b làm cùng với renderer | Dễ |
| C-7 | Bảng D3-11 vẽ xác thực trong 4a của 4G; Bảng D4-10 không vẽ trong 4a của 5GS | Giữ như SAD. Spec cho phép xác thực ở cả hai thế hệ; ghi chú của 5g/4a s4 nêu điều này | Dễ |

Theo Bảng 1, ba điểm đáng đọc kỹ là C-3, C-5 và C-6. Bốn điểm còn lại là quy ước viết.

**C-5.** Bản S6 hiện nay chưa đọc được điều kiện về một message đứng trước instance. Khi gặp một phần chưa đọc được, S6 dừng với mọi trace, không chỉ với họ đó. Vì vậy điều kiện này phải chờ R1-11b. Trong lúc chờ, một Service Request do paging cũng được gọi là 4a. Trace lab chưa có 4b, nên chưa có kết quả nào sai.

**C-6.** `interfaces.yaml` nằm trong `adapter_rev`. Đổi file này làm đổi `manifest_id` của mọi trace, nên mọi golden phải được ghi lại. Việc đó cũng cần code của renderer và cách chọn cột khi mũi tên vượt hai trạm. Cho tới lúc đó, mũi tên NAS đi thẳng qua cột của trạm, không có chấm.

## 3. C-3: thứ tự của ESM Information

Mục này nêu vì sao nội dung khác trace lab ở một chỗ, và vì sao chỗ khác đó an toàn.

TS 23.401 V19.6.0, clause 5.3.2.1, xếp ESM Information ở bước 6 và Update Location ở bước 8 và 11. Open5GS trong trace `lab/4g/1a` làm Update Location trước. Hình 1 vẽ hai thứ tự. Cách đọc: đi từ trái sang phải.

```mermaid
flowchart LR
    SMC["Security Mode Complete"] --> E1["ESM Information - bước 6"]
    E1 --> U1["Update Location - bước 8 và 11"]
    U1 --> CS["Create Session Request - bước 12"]
    SMC -.-> U2["Update Location"]
    U2 -.-> E2["ESM Information"]
    E2 -.-> CS
```

**Hình 1 - Hai thứ tự sau Security Mode: nét liền là spec, nét đứt là trace lab**

Theo Hình 1, hai cặp message đều nằm giữa Security Mode và Create Session, nên kết quả của procedure không đổi. Trace đến từ một mạng lõi, nên nó là bằng chứng phụ. Căn cứ chính là spec.

Bind không bị ảnh hưởng. Hai cặp nằm ở hai màn hình, và S7 gắn từng màn hình riêng. Bảng 2 nêu kết quả của chín stage trên ba trace lab. Cách đọc: cột "Không quan sát được" là các bước trên Uu, không trace mạng lõi nào có.

**Bảng 2 - Kết quả của S7 trên trace lab, theo số bước loại message**

| Biến thể | Bước message | Có gói | Không quan sát được | Không tìm thấy |
|---|---|---|---|---|
| 4g/1a | 27 | 25 | 2 | 0 |
| 4g/4a | 10 | 6 | 2 | 2, là `s5` và `s5a` tuỳ chọn |
| 5g/4a | 13 | 11 | 2 | 0 |

Theo Bảng 2, mọi bước bắt buộc và quan sát được đều có gói. Lab không xác thực lại khi UE quay lại, nên hai bước tuỳ chọn của 4g/4a không có gói. Kết quả đến từ `make lab-evidence` ngày 2026-12-30.

## 4. Điều tìm ra cho R1-11

Ba điều sau không cần Owner quyết định bây giờ. Chúng thuộc R1-11, là phần nhận diện.

- **Message mong đợi đến sau message kết thúc.** Bảng Z3-1 kết thúc họ `attach` ở Attach Complete và họ `service-request` ở Initial Context Setup Response. Modify Bearer luôn đến sau, nên nó không bao giờ được tính. Độ đầy đủ của 1a trên trace 4g/3a vì vậy là 0,83. Bind vẫn tìm thấy message này.
- **Service Request của 5GS có hai bản trong một frame.** Bản thứ hai nằm trong NAS message container. S6 coi nó là một lần bắt đầu mới, nên có thêm một instance không hoàn chỉnh, và bước `s3` của 5g/4a gắn với bản bên trong.
- **Attach Accept có hai bản trong trace lab 4g/3a và 4g/4a.** Instance vẫn đúng, vì S6 cho thêm message cùng loại vào instance đang mở.

Kết luận của mục này: phát hiện đúng biến thể trên cả ba trace, nhưng điểm tin cậy còn thấp hơn mức đáng có.

## 5. Phương án khác

Bảng 3 so các phương án của những điểm có lựa chọn thật.

**Bảng 3 - Phương án khác cho C-2, C-3, C-5 và C-6**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| C-2 | Đặt `hss` ngay sau `mme` ở mọi màn hình | Trái với Bảng D6-2, và các biến thể khác của 4G phải đổi theo |
| C-3 | Theo thứ tự của trace lab | Người xem học thứ tự của một sản phẩm, không phải của spec |
| C-5 | Chờ R1-11b rồi mới viết signature | Mỗi biến thể phải có signature, nên nội dung sẽ không build được |
| C-6 | Thêm trường ngay trong R1-16a | Mọi golden phải ghi lại, trong khi hai thread khác cũng đang sửa golden |

Theo Bảng 3, C-6 là điểm duy nhất mà phương án khác cũng hợp lý về kết quả; khác biệt chỉ là thời điểm.

## 6. Bản vá của SAD

Bảng 4 nêu văn bản vá. Cách đọc: mỗi dòng là một chỗ của SAD 1.20.

**Bảng 4 - Văn bản vá**

| Điểm | Chỗ | Việc sửa |
|---|---|---|
| C-1 | Bảng D3-11, D4-10 | Tách dòng s5 thành s5 và s5a; tách dòng s12 thành s12 và s12a |
| C-2 | Mục D.3.2, danh sách lifeline của 1a | `ue`, `enb`, `mme`, `sgw`, `pgw`, `hss`, `pcrf` |
| C-4 | Đoạn sau Bảng D4-10 | Bỏ câu nói hai step có cùng `match`. Thay bằng: hai step khác nhau ở `where` |
| C-5 | Đoạn sau Bảng Z3-8 | Thêm: trước R1-11b, họ `service-request` chỉ có 4a |
| C-6 | Mục E.3.2, điểm "Message NAS" | Trường mới được thêm ở R1-18b |

Theo Bảng 4, bản vá chạm các part D03a, D04b, E03 và Z03. C-3 và C-7 không cần vá.
