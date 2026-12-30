# ADR-PSIM-035 Đọc TLS của SBI bằng key log

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-035 |
| Version | 1.1 |
| Status | Approved |
| Date | 2026-12-30 |
| Work package | R1-07a (`PSIM-98`): Mục 1 đến 6; R1-07b (`PSIM-99`): Mục 7 |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan): duyệt cả mười hai điểm ngày 2026-12-30 |
| Bản vá của SAD | Một bản SAD sau bản 1.20; văn bản ở Mục 6 |
| Nguồn | SAD-PSIM-001 mục C.3.6, C.3.9 và C.3.10, Bảng E4-6 |

## 1. Bối cảnh

Trong 5GS, các network function gọi nhau bằng HTTP/2, và HTTP/2 có thể nằm trong TLS. Khi network function ghi key log, PSIM có thể mở TLS và đọc message. R1-07a làm việc này cho trace lab.

SAD đã nêu cách làm. Khi viết mã và chạy trên trace lab `sbi-tls`, có tám điểm mà SAD để ngỏ, hoặc chữ của SAD cho kết quả không đúng. Tài liệu này ghi tám điểm đó. Owner đã duyệt cả tám điểm ngày 2026-12-30. Mọi số đo ở đây là của Wireshark 4.6.11, trên trace đó và các bản cắt của nó.

Hình 1 vẽ cách hệ thống xét một kết nối TLS. Cách đọc: đi từ trên xuống; mã K là điểm ở Bảng 1.

**Hình 1 - Cách xét một kết nối TLS**

```mermaid
flowchart TD
    A["S2 đọc trace với key log"] --> B{"Đọc được message ở mọi chiều có dữ liệu? K-4"}
    B -->|"Có"| C["S4 tạo Message Index"]
    C --> D{"Index có message của kết nối? K-5"}
    D -->|"Có"| E["decrypted"]
    D -->|"Không"| F["failed, lý do tls_verify_failed"]
    B -->|"Không"| G{"Trace có Client Hello?"}
    G -->|"Không"| H{"Trace có gói mở kết nối? K-3"}
    H -->|"Không"| I["no_handshake, lý do tls_no_handshake"]
    H -->|"Có"| J["no_handshake, lý do tls_no_client_hello"]
    G -->|"Có"| K{"Key log có đủ dòng của kết nối? K-2"}
    K -->|"Không"| L["no_secret, lý do tls_no_secret"]
    K -->|"Có, kết nối có dữ liệu"| F
    K -->|"Có, kết nối chưa có dữ liệu"| M["decryptable"]
```

Theo Hình 1, hệ thống chỉ ghi `decrypted` khi đã thấy message thật. Có key mà không đọc được thì là `failed`. Mục 2 nêu từng điểm.

## 2. Quyết định đã duyệt

Bảng 1 nêu tám điểm. Cách đọc: cột "SAD nói" là chữ hiện có; cột "Mã đang làm" là quyết định; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Tám điểm đã duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| K-1 | C.3.9: key được mã hoá khi lưu, ở `<key_id>.enc`. Key Store có mã hoá thuộc R2 | Ở R1, key log nằm ở `/data/keys/<key_id>.key`, quyền 0600, **chưa mã hoá**. Lệnh `psim key add-tls` chỉ nhận key log của trace `lab`, và từ chối trace `real` | Dễ, file cũ phải nhập lại |
| K-2 | Bảng C3-8: TLS 1.3 cần bốn dòng cho mỗi kết nối | Chỉ đòi hai dòng `CLIENT_TRAFFIC_SECRET_0` và `SERVER_TRAFFIC_SECRET_0`. Hai dòng của handshake chỉ mở certificate | Dễ |
| K-3 | Bảng E4-6 có hai mã `tls_no_secret` và `tls_no_handshake`; Decode Report không có chỗ ghi lý do | Thêm trường tuỳ chọn `reason` cho mỗi kết nối, và hai mã: `tls_no_client_hello` và `tls_verify_failed` | Khó hơn: pack đã xuất bản sẽ mang mã này |
| K-4 | C.3.6: đủ khi kết nối có ít nhất một frame HTTP/2 đọc được | Mọi chiều có dữ liệu phải đọc được. TLS 1.3 có secret riêng cho mỗi chiều | Dễ |
| K-5 | C.3.6: S4 chuyển `decryptable` thành `failed` khi không có HTTP/2 | S2 đã đọc với key log nên ghi `decrypted` ngay. S4 đổi thành `failed` khi index không có message của kết nối | Dễ |
| K-6 | C.4.1: profile gắn cổng 7777 với HTTP/2 | Khi S2 thấy TLS trên cổng đó, manifest của trace thêm một luật để Wireshark tự nhận giao thức. Luật do người dùng khai cho cổng đó vẫn thắng | Dễ |
| K-7 | C.3.9: hai audit event, lúc nhập và mỗi lần dùng | Chỉ ghi lúc nhập. Manifest vẫn ghi `key_id`, nên biết lần chạy nào dùng key nào. Event lúc dùng làm cùng Key Store của R2 | Dễ |
| K-8 | C.3.9: hệ thống cấp `key_id`. C.1.4: phạm vi của key log là `trace: true` | Người dùng đặt tên bằng `--key-id`, để kết quả golden lặp lại được. Phạm vi ghi `trace_id`, nên S3 từ chối key log của trace khác | Dễ |

Theo Bảng 1, K-1 và K-3 cần đọc kỹ nhất. K-1 lưu key ở dạng rõ, dù chỉ là key lab. K-3 đặt tên mã mà popup và Evidence Pack sẽ dùng lâu dài.

### 2.1 Ba tình huống không đọc được

Điểm K-3 cần giải thích thêm, vì phép kiểm của R1-07a đòi ba lý do khác nhau. Bảng 2 nêu các mã. Cách đọc: cột cuối là việc mà Trace Custodian có thể làm.

**Bảng 2 - Mã lý do của một kết nối TLS**

| Mã | Tình huống | Người dùng làm gì |
|---|---|---|
| `tls_no_handshake` | Việc bắt gói bắt đầu khi kết nối đã mở | Bắt lại, và mở lại kết nối sau khi bắt đầu |
| `tls_no_client_hello` | Trace có gói mở kết nối, nhưng mất Client Hello | Tìm chỗ rơi gói khi bắt |
| `tls_no_secret` | Key log không có đủ dòng của kết nối | Lấy key log từ đúng network function |
| `tls_verify_failed` | Có đủ dòng, nhưng không đọc được message | Kiểm key log có đúng lần chạy không |

Theo Bảng 2, mỗi mã dẫn tới một việc khác nhau. Đó là lý do không gộp hai mã đầu thành một.

### 2.2 Vì sao cần luật cho cổng 7777

Điểm K-6 sửa một lỗi thật: S2 báo đã mở TLS, nhưng Message Index không có message SBI nào. Nguyên nhân là profile bắt Wireshark đọc cổng 7777 như HTTP/2, nên nó bỏ qua TLS. Bảng 3 nêu số frame HTTP/2 đọc được với từng cách đặt luật. Cách đọc: số lớn hơn là tốt hơn.

**Bảng 3 - Số frame HTTP/2 theo luật của cổng 7777**

| Luật | SBI trong TLS | SBI không TLS, `5g/3a` | SBI không TLS, bắt muộn |
|---|---|---|---|
| Luật của profile: HTTP/2 | 0 | 471 | 170 |
| Luật: TLS | 553 | 22 | 11 |
| Để Wireshark tự nhận | 553 | 471 | 119 |

Theo Bảng 3, không luật nào tốt nhất cho cả ba cột. Vì vậy mã giữ luật của profile, và chỉ đổi khi trace có TLS trên cổng đó. Trace không có TLS vẫn đọc như trước.

## 3. Các phương án khác

Bảng 4 nêu phương án đã xét cho ba điểm. Cách đọc: mỗi dòng là một phương án không được chọn.

**Bảng 4 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| K-1 | Làm Key Store có mã hoá ngay ở R1 | Việc này là E14 của R2, và cần cách giữ khoá riêng. R1-07 nằm trên chuỗi việc dài nhất của R1 |
| K-3 | Dùng `tls_no_handshake` cho cả hai tình huống đầu | Phép kiểm của R1-07a đòi ba mã khác nhau, và người dùng phải làm hai việc khác nhau |
| K-6 | Bỏ hẳn luật của cổng 7777 | Trace không TLS bắt muộn mất khoảng 30% số frame đọc được |

Theo Bảng 4, các lựa chọn giữ R1 nhỏ và không làm kết quả của trace cũ kém đi.

## 4. Kết quả kiểm

Mục này cho biết mã chạy đúng tới đâu. Bảng 5 nêu các phép thử trong `make test-component`. Cách đọc: mỗi dòng là một câu mà phép thử chứng minh.

**Bảng 5 - Kết quả của `make test-component`**

| Phép thử | Kết quả |
|---|---|
| Trace `sbi-tls` với key log, từ S1 đến S4 | 24 trên 24 kết nối là `decrypted`, và đều có message trong Message Index |
| TLS 1.2 và TLS 1.3 | Cả hai đều mở được |
| Thiếu phần đầu kết nối, thiếu Client Hello, thiếu dòng key | Ba mã khác nhau, theo Bảng 2 |
| S8 mở một message SBI | Popup có nguồn byte `decrypted` |
| Tìm từng secret trong đầu ra của lệnh và mọi file kết quả | Không có secret nào, trừ chính file key |

Theo Bảng 5, phép kiểm của R1-07a đạt.

## 5. Hệ quả và giới hạn

- `manifest_id` của mọi trace đổi, vì `engine_rev` tăng lên 5 và `probe.yaml` đổi. File `expected/evidence.json` của hai trace 3a đổi theo. Owner cho phép đổi chúng cùng mã, chỉ trong PR 211 và PR 213. Chỉ các mã dẫn xuất từ manifest đổi; nội dung như cũ.
- Khi trace có TLS trên cổng 7777, một kết nối **không TLS** bắt muộn trên cùng cổng đọc được ít hơn, theo Bảng 3.
- Một kết nối chỉ có frame điều khiển, không có request, sẽ là `failed`, vì index không có message của nó.
- Chỗ rơi gói ở giữa kết nối chưa được báo riêng.
- Bản ghi tóm tắt cho TLS không đọc được, để gán CIPHERED theo khoảng thời gian (mục C.3.10), chưa làm. Nó cần cho pha 5 của Binder.
- File PCAPNG có key bên trong vẫn bị S1 từ chối, như hiện nay.

## 6. Văn bản cần đổi trong SAD

Mục này dành cho người viết bản vá SAD. Bảng 6 nêu các câu cần đổi. Cách đọc: tìm chỗ ở cột "Vị trí", rồi làm theo cột "Đổi thành"; "Thêm" nghĩa là giữ câu cũ và viết câu mới ngay sau nó.

**Bảng 6 - Câu cần đổi trong SAD**

| Mã | Vị trí | Đổi thành |
|---|---|---|
| K-1, K-7 | Mục C.3.9, sau sáu quy tắc | Thêm: "Ở R1, Key Store chỉ nhận key log của trace `lab`. File là `/data/keys/<key_id>.key`, quyền 0600, chưa mã hoá, và audit event chỉ ghi lúc nhập. Quy tắc 1 và event lúc dùng có hiệu lực từ R2, theo ADR-PSIM-035." |
| K-2 | Mục C.3.6, câu "Theo Bảng C3-8, TLS 1.3 cần bốn dòng cho mỗi kết nối." | "Theo Bảng C3-8, để đọc HTTP/2, TLS 1.3 chỉ cần hai dòng cuối. Hai dòng của handshake mở certificate, và không bắt buộc." |
| K-3 | Mục C.3.6, câu về ba trạng thái | "…và một trạng thái: `cleartext`, `decrypted`, `decryptable`, `no_handshake`, `no_secret` hoặc `failed`. Trạng thái không đọc được có thêm `reason`, theo Bảng E4-6." |
| K-3 | Bảng E4-6 | Thêm hai dòng dưới bảng này |
| K-3 | Mục C.1.4, Bảng C1-4, dòng TLS | "Một mục cho mỗi kết nối: hai đầu, phiên bản, trạng thái giải mã, và lý do khi không đọc được" |
| K-3 | Mục Z.2.8, lược đồ của kết nối TLS | Thêm trường tuỳ chọn `reason`, là một trong bốn mã ở Bảng 2 |
| K-4, K-5 | Mục C.3.6, đoạn "Kiểm kết quả" | "S2 đọc trace với key log, và ghi `decrypted` khi mọi chiều có dữ liệu đều đọc được. Sau Index pass, một kết nối `decrypted` mà Message Index không có message nào thì chuyển sang `failed`, lý do `tls_verify_failed`. Hệ thống không tin rằng có key là giải mã được." |
| K-6 | Mục C.3.6, đoạn "SBI không có TLS" | Thêm: "Khi S2 thấy TLS trên một cổng mà profile đã gắn giao thức, manifest thêm luật `(none)` cho cổng đó, để Wireshark tự nhận giao thức." |
| K-8 | Mục C.1.4, ví dụ của key log | Phạm vi là `{"trace": "<trace_id>"}` |

Theo Bảng 6, phần lớn thay đổi nằm ở mục C.3.6. Hai dòng sau thêm vào Bảng E4-6, sau `tls_no_handshake`:

```text
| `tls_no_client_hello` | CIPHERED | Trace có phần mở kết nối, nhưng thiếu Client Hello của TLS |
| `tls_verify_failed` | CIPHERED | Có secret, nhưng không đọc được message của kết nối TLS |
```

Ba dòng sau thêm vào mục Z.1, sau `tls.handshake.random`. Kiểu và nhãn lấy từ `tshark -G fields` của bản 4.6.11:

```text
| `tls.handshake.version` | UINT16 | Version | Probe; phiên bản của TLS 1.2 |
| `tls.handshake.extensions.supported_version` | UINT16 | Supported Version | Probe; phiên bản của TLS 1.3 |
| `tls.record.opaque_type` | UINT8 | Opaque Type | Probe; record đã mã hoá của TLS 1.3 |
```

Theo ba khối trên, lược đồ và danh mục field chỉ thêm giá trị mới. Dữ liệu cũ vẫn hợp lệ.

## 7. Header của HTTP/2 bị mất, và multipart

Mục này thuộc R1-07b và được thêm ở bản 1.1. Nó nêu bốn điểm về mục C.3.7 của SAD. Khi việc bắt gói bắt đầu muộn, bảng nén header (HPACK) không đủ, nên một số header không đọc được. Wireshark 4.6.11 ghi tên của header đó là `<unknown>`. Vì vậy PSIM biết chắc header nào bị mất, và không cần đoán.

Bảng 7 nêu bốn điểm. Cách đọc như Bảng 1.

**Bảng 7 - Bốn điểm về HTTP/2 đã duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| K-9 | C.5.4: request không đọc được path có cờ `hpack_missing` | Mọi message có ít nhất một header bị mất đều có cờ này. Nếu vẫn đủ method, path và body thì `decode_quality` vẫn là `full`, theo Bảng C3-10. Nếu body không đọc được thì là `partial`. Adapter có thêm khối `message.lost` | Dễ |
| K-10 | Không nêu response mà request của nó không có trong trace | Tên là `sbi.unknown`, chất lượng `partial`. Trước đây là `full` | Dễ |
| K-11 | Không nêu response bị mất status | Vẫn là response của request trên cùng stream, chất lượng `partial`, không có `cause`. Trước đây bị ghi nhầm là một request | Dễ |
| K-12 | C.3.7: không đoán operation | Giữ phần đọc được, là method hoặc path, trong `attrs`. Tên vẫn là `http2.request.unknown`, kể cả khi chỉ một operation có path đó | Dễ |

Theo Bảng 7, ba điểm cuối làm rõ cùng một luật: chỉ ghi điều mà trace cho thấy. K-10 và K-11 sửa hai kết quả sai của mã cũ.

Phép thử cắt năm đoạn từ bốn trace lab, rồi so từng message với trace đầy đủ. Bảng 8 nêu kết quả. Cách đọc: "Tên sai" phải bằng không.

**Bảng 8 - Kết quả trên trace bị cắt**

| Câu hỏi | Kết quả |
|---|---|
| Message SBI bị mất khỏi index | 0 |
| Tên operation sai | 0 |
| Message không rõ tên có `decode_quality` là `partial` | Tất cả |
| Trace đầy đủ `5g/3a` có cờ `hpack_missing` | Không message nào |
| Mỗi phần NAS và NGAP của multipart có bản ghi riêng, trỏ tới message SBI | Có, trên trace `5g/5a` |

Theo Bảng 8, phép kiểm của R1-07b đạt. Còn ba giới hạn:

- Một response mất status, mà request của nó cũng không có trong trace, vẫn mang tên `http2.request.unknown`. Mỗi lần cắt có nhiều nhất một message như vậy.
- Trường hợp body không đọc được vì mất header chưa gặp trong trace lab, nên chỉ có test đơn vị.
- Phần NGAP của multipart mang tên chung `ngap.InformationElement`. Đặt tên cho từng IE thuộc phần adapter SBI, R1-08c.

Bảng 9 nêu câu cần đổi trong SAD cho mục này. Cách đọc như Bảng 6.

**Bảng 9 - Câu cần đổi trong SAD cho HTTP/2**

| Mã | Vị trí | Đổi thành |
|---|---|---|
| K-9 | Bảng C3-10, dòng "Thiếu header phụ" | "`full` nếu body vẫn đọc được, và `partial` nếu không; có cờ `hpack_missing`" |
| K-10, K-11 | Mục C.3.7, sau đoạn "Response không có `:path`" | Thêm: "Response mà request không có trong trace mang tên `sbi.unknown` và là `partial`. Response mất `:status` vẫn được ghép với request trên cùng stream, và là `partial`." |
| K-12 | Mục C.3.7, sau câu "Điều hệ thống không làm là đoán service operation…" | Thêm: "Phần đọc được của method và path nằm trong `attrs`." |
| K-9 | Mục Z.2.7, sau `parts` | Thêm khối tuỳ chọn `lost`, có ba trường bắt buộc: `field`, `value`, `body_field` |

Theo Bảng 9, thay đổi của SAD chỉ bổ sung trường hợp còn thiếu, và không đổi luật nào đã có.
