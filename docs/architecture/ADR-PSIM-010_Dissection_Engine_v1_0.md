# ADR-PSIM-010 Dissection engine

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-010 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-28 |
| Work package | R0-08 (`PSIM-16`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả tám điểm ngày 2026-12-28 |
| Bản vá của SAD | SAD-PSIM-001 bản 1.9 |

## 1. Bối cảnh

R0-08 viết phần gọi Wireshark của Index pass và Detail pass, theo chương C.4 của SAD-PSIM-001 bản 1.7. Khi viết mã, có tám điểm mà SAD chưa nêu, hoặc nêu theo kết quả của Wireshark 4.2.2 và không đúng trên bản pin 4.6.11. Tài liệu này ghi tám điểm đó. Owner đã duyệt cả tám điểm ngày 2026-12-28.

Cách tìm ra các điểm: tôi viết mã theo đúng chữ của SAD, chạy trên hai trace 3a bằng tshark và sharkd 4.6.11, và ghi lại mỗi chỗ phải chọn. Mỗi lựa chọn đã có trong mã và có test. Cột "SAD nói" ở Bảng 1 trích bản 1.7, trước khi được vá.

## 2. Quyết định

Hình 1 vẽ hai lượt giải mã. Cách đọc: đi từ trái sang phải; ô bo tròn là file cấu hình trong `content/adapters/`; nhánh "Không" là lượt cấu trúc của mục C.4.5.

```mermaid
flowchart LR
    PF(["wireshark-profile"]) --> TS["tshark -T fields"]
    PF --> SD["sharkd"]
    DR(["dissection.yaml"]) --> Q
    DR --> SP
    TR[("merged.pcapng")] --> TS
    TR --> SD
    TS --> Q{"Mỗi giao thức có đúng một PDU?"}
    Q -->|"Có"| RP["Field thô của từng PDU"]
    Q -->|"Không"| PD["tshark -T pdml cho các frame đó"]
    PD --> SP["Tách cây thành PDU"]
    SD --> SP
    SP --> RP
    SP --> MT["Cây field của từng PDU"]
```

**Hình 1 - Index pass và Detail pass**

Theo Hình 1, hai lượt dùng chung một profile, một file luật và một hàm tách PDU. Nhờ vậy, chỉ số con của Index pass và của Detail pass luôn giống nhau. Bảng 1 nêu tám điểm. Cách đọc: cột "SAD nói" là chữ hiện có; cột "Mã đang làm" là quyết định; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Tám điểm đã duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| K-1 | Mục C.4.5: đếm số lần lặp của giao thức trong `frame.protocols` để biết frame có nhiều PDU | Đếm giá trị của field loại message, ví dụ `ngap.procedureCode`. Trên 4.6.11, `frame.protocols` ghi `ngap:ngap` cho một PDU NGAP, nên đếm tên cho kết quả sai | Dễ |
| K-2 | Tên giao thức và tên field chỉ ở `content/`. Không nêu file nào giữ luật tách PDU | Một file mới, `content/adapters/dissection.yaml`: các giao thức có chỉ số con, field loại message, field của message nằm trong message khác, giá trị header nghĩa là ciphered. `adapter_rev` bao gồm file này | Dễ |
| K-3 | Mục C.4.1: tham số theo trace đi qua `-o` và `-d` | sharkd không có hai tham số này. Mỗi lần chạy, adapter tạo một thư mục profile tạm gồm ba file của profile và các luật Decode As của manifest. tshark và sharkd đọc cùng thư mục đó | Dễ |
| K-4 | Bảng C4-4: nhiều frame HTTP/2 thì có bản ghi riêng, "theo từng stream" | Mỗi frame HTTP/2 là một PDU. HEADERS và DATA của một request là hai PDU. R0-09 quyết định cách gộp chúng thành một message | Khó hơn sau R0-09, vì đổi chỉ số con |
| K-5 | Bảng C4-4 không nêu NGAP nằm trong thân SBI | Phần NGAP mà AMF và SMF gửi cho nhau (N2 SM information) cũng có chỉ số con, với `parent_sub` là frame HTTP/2. Nó không có `ngap.procedureCode` | Khó hơn sau R0-09 |
| K-6 | Bảng C1-3 có bản của công cụ giải mã NAS. Không nêu giá trị khi trace không có key | Ghi `none` | Dễ |
| K-7 | ADR-PSIM-004: `psim decipher` đọc khối `inputs` từ file `--inputs` | Lệnh tự lập khối này. `--inputs` chỉ còn dùng để lặp lại một lần chạy cũ. Tuỳ chọn mới `--decode-as` nhận cổng riêng của trace | Dễ |
| K-8 | PLAN-PSIM-001: Detail pass thuộc R0-08 | R0-08 giao cây field của từng PDU. Lệnh `psim detail` và file message detail chuyển sang R0-09, vì phần đầu của popup lấy từ Message Index | Dễ |

Theo Bảng 1, hai điểm khó đổi nhất là K-4 và K-5, vì chúng quyết định `sub`, và `sub` là một phần của message key. Sáu điểm còn lại không chạm tới dữ liệu được lưu lâu dài.

## 3. Các phương án khác

Bảng 2 nêu phương án đã xét cho ba điểm có nhiều hơn một cách làm hợp lý.

**Bảng 2 - Phương án khác cho K-1, K-3 và K-4**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| K-1 | Đưa mọi frame có tên lặp qua lượt cấu trúc | Đúng nhưng chậm hơn: mọi frame có NGAP sẽ cần đọc trace lần hai |
| K-3 | tshark nhận `-d`, còn sharkd nhận profile | Hai công cụ có hai cách cấu hình; một lỗi ở một bên làm hai lượt cho chỉ số con khác nhau |
| K-4 | Gộp HEADERS và DATA của một stream ngay khi tách | HEADERS và DATA có thể ở hai frame khác nhau, như bước s8 của 5g/3a. Việc gộp cần trạng thái của cả stream, là việc của adapter |

Theo Bảng 2, các lựa chọn đều nhằm một mục đích: hai lượt giải mã nhìn mỗi frame theo cùng một cách.

## 4. Kết quả trên trace 3a

Bảng 3 so số PDU với bảng kiểm của R0-04. Khi so, bảng kiểm còn là bản nháp; Owner đã xác nhận nó đúng với hai trace ngày 2026-12-28. Cách đọc: mỗi dòng là một giao thức có trong bảng kiểm; "khớp" nghĩa là số frame, số PDU và danh sách frame có nhiều PDU đều bằng nhau. Phép so đọc file gốc, vì S1 đổi số frame.

**Bảng 3 - Số PDU so với bảng kiểm**

| Trace | Giao thức | Frame | PDU có loại message | So với bảng kiểm |
|---|---|---|---|---|
| 4G | S1AP | 18 | 18 | Khớp |
| 4G | GTPv2-C | 8 | 8 | Khớp |
| 4G | Diameter | 30 | 30 | Khớp |
| 4G | PFCP | 119 | 119 | Khớp |
| 5GS | NGAP | 16 | 17 | Khớp |
| 5GS | PFCP | 29 | 29 | Khớp |
| 5GS | HTTP/2 | 471 | 589 | Khớp |

Theo Bảng 3, cả bảy dòng khớp. Giá trị field của mọi message ở phần `procedure` cũng khớp: 5 message của 4G và 8 message của 5GS. Cây của sharkd có đủ các field đó.

Có thêm hai phép thử không dựa vào bảng kiểm. Thứ nhất, với mọi frame của hai trace, field lấy theo đường nhanh bằng field lấy từ cây PDML. Thứ hai, sharkd cho cùng chỉ số con, cùng `parent_sub` và cùng vị trí byte với PDML. `make test-component` lặp lại mọi phép so này.

Sáu PDU HTTP/2 của trace 5GS có `decode_quality` là `partial`, vì Wireshark 4.6.11 ghi rằng nó chưa giải mã phần thân. Các frame là 630, 632, 708, 710, 737 và 744; không frame nào thuộc procedure 3a.

## 5. Giới hạn của bản này

Bảng 4 nêu những gì chưa làm. Cách đọc: cột cuối là nơi xử lý đề xuất.

**Bảng 4 - Giới hạn và nơi xử lý**

| Giới hạn | Hệ quả | Xử lý ở |
|---|---|---|
| Chưa có Message Record và Message Index | Chưa so được loại message, node và giao diện | R0-09 |
| Worker chưa tự kiểm khi khởi động (Hình C4-1) | Test kiểm từng preference của profile, nhưng worker thật thì chưa | Đề xuất R0-09, khi đã có danh sách field của adapter |
| Chưa chia Index pass thành nhiều tiến trình (mục C.4.6) | Trace lớn chạy trên một nhân | R0-15 đo trước, rồi quyết định |
| Chưa có luật của ADR-PSIM-002 cho container khi context chưa mở | Container của 5GS còn ciphered có thể bị đọc sai | R1, cùng Security Context |
| `disabled_protos` còn trống | Chưa thấy dissector nào nhận nhầm payload trên trace lab | Khi có trace cho thấy lỗi |

Theo Bảng 4, R0-09 có đủ đầu vào để bắt đầu. Giới hạn về container không ảnh hưởng trace lab, nhưng phải xong trước khi giải mã trace có key.

## 6. Hệ quả

Mã của R0-08 không đổi. SAD-PSIM-001 bản 1.9 sửa Bảng B5-8, mục C.1.4, chương C.3b, các mục C.4.1, C.4.2, C.4.3 và C.4.5, Bảng C4-4, Phụ lục Z.1 và mục Z.2.10. K-8 không cần bản vá, vì Bảng 14 của IMP-PSIM-001 đã xếp message detail vào R0-09.

R0-09 có thể ghi kết quả golden theo chỉ số con của K-4 và K-5.
