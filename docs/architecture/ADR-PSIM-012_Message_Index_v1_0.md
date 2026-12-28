# ADR-PSIM-012 Message Index

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-012 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-28 |
| Work package | R0-09 (`PSIM-17`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả chín điểm ngày 2026-12-28 |
| Bản vá của SAD | SAD-PSIM-001 bản 1.11 |

## 1. Bối cảnh

R0-09 viết protocol adapter cho biến thể 3a, stage S4 Index và stage S8 Detail, theo chương C.5 của SAD-PSIM-001. Khi viết mã, có chín điểm mà SAD chưa nêu, hoặc nêu theo cách không chạy được với trace thật. Tài liệu này ghi chín điểm đó. Owner đã duyệt cả chín điểm ngày 2026-12-28.

Cách tìm ra các điểm: tôi viết mã theo đúng chữ của SAD, chạy trên hai trace lab 3a bằng Wireshark 4.6.11, và ghi lại mỗi chỗ phải chọn. Mỗi lựa chọn đã có trong mã và có test. Cột "SAD nói" ở Bảng 1 trích bản 1.10, trước khi được vá.

## 2. Quyết định

Hình 1 vẽ đường đi từ PDU tới Message Index và message detail. Cách đọc: đi từ trên xuống; ô bo tròn là file trong `content/adapters/`; hình thoi là chỗ một message có nhiều phần.

```mermaid
flowchart TD
    RP["Field thô của từng PDU"] --> AD["Tra protocol adapter"]
    YA(["Adapter của từng giao thức"]) --> AD
    AD --> PT{"Message có nhiều phần?"}
    PT -->|"Có, là SBI"| JO["Gộp HEADERS với DATA của cùng stream"]
    PT -->|"Không"| NA["Đặt tên, định danh, cause, thuộc tính"]
    JO --> NA
    NA --> EN["Tìm hai node và giao diện"]
    IF(["interfaces.yaml"]) --> EN
    EN --> IX[("Message Index, Parquet")]
    IX --> DT["Detail pass: cây field của message được chọn"]
    DT --> MD[("Message detail, JSON")]
```

**Hình 1 - Từ PDU tới Message Index và message detail**

Theo Hình 1, tên giao thức và tên field chỉ có trong các file của `content/adapters/`; phần mã không biết giao thức nào. Bảng 1 nêu chín điểm. Cách đọc: cột "SAD nói" là chữ của bản 1.10; cột "Mã đang làm" là quyết định; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Chín điểm đã duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| N-1 | Mục Z.2.7: lược đồ của file adapter, có `json_paths` | Thêm mười một trường tuỳ chọn, nêu ở Bảng 2. Bỏ `json_paths`: mỗi thuộc tính JSON nay là một dòng của `ids` hoặc `attrs`, có `pattern` để lấy đúng một đường dẫn, và `map` thành tuỳ chọn | Dễ |
| N-2 | Mục Z.2.3: `parent_sub` và `body_frame` | Thêm hai trường tuỳ chọn. `parent_frame` dùng khi message chứa nó nằm ở frame khác. `body_sub` cho biết PDU nào của frame có body | Khó hơn sau R0-11, vì file Parquet đổi cột |
| N-3 | Mục C.5.3: một Message Record cho một message SBI | Message key là của HEADERS. DATA không có bản ghi riêng. Mã 201, 202, 204, 206, 307 và 308 cũng là chấp nhận; SAD chưa xếp nhóm 3xx. Khi thiếu đầu kết nối nên không đọc được header, request có tên `http2.request.unknown` và cờ `hpack_missing` | Khó hơn sau khi có `expected/` |
| N-4 | Mục C.5.5: NAS có một đầu là node ảo `ue` | Chỉ áp dụng cho NAS trong S1AP và NGAP. NAS và NGAP trong thân SBI giữ hai network function làm hai đầu, và không có `direction` | Khó hơn sau R0-10b |
| N-5 | Bảng C5-6: giao diện của SBI là tên service | Giao diện là `SBI` cho mọi message SBI. Tên service đã có trong `msg_type`, và ví dụ signature của SAD dùng `SBI` | Dễ |
| N-6 | Bảng Z3-3 và Z3-5 là sổ tên chuẩn | Thêm tên cho message có trong trace mà sổ chưa có: S1 Setup, NG Setup, message của Diameter base, message cấp node của PFCP. Thêm bốn tên cho trường hợp đặc biệt: `nas.ciphered`, `ngap.InformationElement`, `http2.request.unknown` và `<adapter>.unknown` | Dễ |
| N-7 | Bảng C4-7: expert info làm `decode_quality` là `partial` | Expert info mức Error còn đặt cờ `malformed`. Trước đây chỉ Detail pass làm vậy; nay hai lượt giống nhau | Dễ |
| N-8 | Bảng G3-4: các trường được so ở mức 1 | So thêm `kind`, `cause_class`, `attrs`, `flags` và message chứa nó, vì S5 đến S7 đọc chúng. Message detail của các message trong bảng kiểm được so ở mức 2 | Dễ |
| N-9 | Hình C4-1: worker tự kiểm khi khởi động | Worker dừng khi Wireshark không có một field của adapter, hoặc không nhận một preference. S4 và S8 từ chối manifest của bản Wireshark khác hoặc của bộ adapter khác | Dễ |

Theo Bảng 1, ba điểm khó đổi nhất là N-2, N-3 và N-4, vì chúng quyết định hình dạng của dữ liệu mà các stage sau đọc. Sáu điểm còn lại đổi được bằng một file nội dung hoặc một chỗ trong mã.

Bảng 2 nêu các trường mới của file adapter ở điểm N-1. Cách đọc: cột "Vì sao cần" là chỗ mà một lược đồ không có trường đó sẽ cho kết quả sai hoặc thiếu trên trace 3a.

**Bảng 2 - Trường mới của file adapter**

| Trường | Nghĩa | Vì sao cần |
|---|---|---|
| `types.*.name` | Tên cho người đọc | Tên chuẩn không tách được thành từ đúng, ví dụ PFCP |
| `message.ciphered` | Tên của message bị mã hoá | Loại message của NAS bị mã hoá là không biết |
| `message.keyless` | Tên của message không có field khoá | NGAP trong thân SBI không có mã procedure |
| `message.parts` | Cách ghép HEADERS với DATA | Một message SBI nằm trong nhiều PDU |
| `ids.*.scope` | Đầu mà định danh thuộc về | MME và eNB đều cấp ID bằng 1 |
| `ids.*.roles` | Tên của các giá trị vai trò | Loại giao diện 10 của F-TEID thành `s11_mme` |
| `ids.*.pattern`, `attrs.*.pattern` | Lấy một phần của giá trị | Đường dẫn và giá trị JSON nằm trong cùng một field |
| `ids.*.prefix` | Thêm `0x` vào trước giá trị | S1AP và GTPv2-C viết cùng một TEID theo hai cách |
| `ids.*.omit` | Giá trị nghĩa là chưa có định danh | Trường cần cho F-TEID bằng 0 |
| `cause.names` | Tên của mã cause | `radioNetwork:user-inactivity` thay cho `20` |

Theo Bảng 2, phần lớn trường mới phục vụ một mục đích: hai giao thức nói về cùng một thứ thì phải ghi cùng một giá trị. S5 Correlate dựa vào điều đó để gom message theo UE.

## 3. Các phương án khác

Bảng 3 nêu phương án đã xét cho ba điểm có nhiều hơn một cách làm hợp lý.

**Bảng 3 - Phương án khác cho N-3, N-4 và N-5**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| N-3 | Một bản ghi cho HEADERS và một cho DATA | Bước của scenario là một message; hai bản ghi buộc S7 phải ghép lại |
| N-4 | NAS trong thân SBI cũng có đầu `ue` | Message đó đi giữa AMF và SMF; vẽ từ UE là sai với trace |
| N-5 | Tên service, ví dụ `Nsmf_PDUSession` | Lặp lại phần đầu của `msg_type`, và signature phải liệt kê mọi service |

Theo Bảng 3, các lựa chọn đều giữ một nguyên tắc: Message Index ghi điều trace cho thấy, và để việc diễn giải cho stage sau.

## 4. Kết quả trên trace 3a

Bảng 4 nêu kết quả của S4 trên hai trace lab. Cách đọc: mỗi cột là một trace; dòng "Khớp cột Info" so tên và hai đầu của từng bản ghi với cột Info và địa chỉ IP mà tshark in ra, là nguồn không đi qua adapter.

**Bảng 4 - Message Index của hai trace lab**

| Số đo | 4G | 5GS |
|---|---|---|
| Số bản ghi | 187 | 350 |
| Bản ghi có loại message, hai node và giao diện | 187 | 350 |
| Bản ghi `ciphered` | 7 | 6 |
| Bản ghi có tên là `*.unknown` | 0 | 0 |
| Khớp cột Info, không tính bản ghi `ciphered` và phần NGAP trong SBI | 180 | 342 |
| Message của procedure 3a khớp bảng kiểm | 5 trên 5 | 8 trên 8 |

Theo Bảng 4, mọi message của 3a có đúng loại, đúng hai node và đúng giao diện. Với SBI, cột Info chỉ xác nhận hai node và việc frame có HEADERS; nó không xác nhận tên service operation. Hai phần NGAP trong SBI được đối chiếu bằng frame chứa chúng. Bảng kiểm của 5GS có tám dòng cho bảy message, vì response của bước s8 nằm ở hai frame.

Số frame trong Message Index nhỏ hơn số frame trong bảng kiểm, vì S1 bỏ gói user plane trước. Ví dụ, frame 371 của trace 4G có key `355.0`. Phép so tìm frame theo thời gian của gói.

## 5. Giới hạn của bản này

Bảng 5 nêu những gì chưa làm. Cách đọc: cột cuối là nơi xử lý đề xuất.

**Bảng 5 - Giới hạn và nơi xử lý**

| Giới hạn | Hệ quả | Xử lý ở |
|---|---|---|
| Tên service operation chưa được đối chiếu với OpenAPI của 3GPP | Một tên có thể sai; tên của 3a có trong Bảng Z3-6 | Việc sinh bảng ở mục D.5.4 |
| Chưa có adapter của X2AP, XnAP và GTP-U | Bản ghi có tên `<giao thức>.unknown` | R1-08 |
| Chưa đặt `dup_of` và `retrans_of` | Bản trùng giữa hai điểm bắt được đếm hai lần | R1, khi có trace nhiều điểm bắt |
| Chưa nhận ra notification của SBI qua callback | Request đó có tên `sbi.unknown`, giữ method và path | R1 |
| Chưa ghi `len`, và chưa đặt cờ `unreassembled`, `multi_ue`, `unknown_ie` | Popup không có độ dài PDU | R1 |
| `txn` của S1AP và NGAP để trống | Cần cặp ID của UE, theo Bảng C5-3 | R0-11, ở S5 |
| `diameter.Framed-IP-Address` chưa vào `ids` | Gx không nối được với UE bằng địa chỉ IP | R0-11, nếu S5 cần |
| Frame có NAS được đọc bằng lượt cấu trúc | Trace nhiều NAS chạy chậm hơn | R0-15 đo trước |

Theo Bảng 5, R0-10b và R0-11 có đủ đầu vào để bắt đầu. Giới hạn nên theo dõi nhất là dòng đầu, vì phép thử không thấy được một tên service operation sai.

## 6. Hệ quả

Mã của R0-09 không đổi. SAD-PSIM-001 bản 1.11 sửa mục C.3.7, C.4.1, C.4.5, C.5.1, C.5.2, C.5.3, C.5.5 và C.8.6, chương E.4, Bảng C4-7, Bảng C5-6, Bảng G3-4, mục Z.2.3, mục Z.2.7, Bảng Z3-3 và Bảng Z3-5. Hai bảng cuối nhận tên của mọi loại message mà các adapter đã có, nên chúng có thêm vài nhóm ngoài ví dụ của điểm N-6, như bearer của GTPv2-C và sửa đổi PDU session. Các tên đó đã được đối chiếu với `tshark -G values` của bản 4.6.11.

`test_json_schemas.py` không còn danh sách khác biệt: lược đồ của mã nay bằng lược đồ của SAD. R0-10b và R0-11 dùng `parent_frame`, `body_sub` và giao diện `SBI` theo bản 1.11.
