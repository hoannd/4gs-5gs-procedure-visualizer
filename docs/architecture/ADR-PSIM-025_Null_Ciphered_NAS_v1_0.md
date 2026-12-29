# ADR-PSIM-025 Đọc NAS dùng thuật toán null

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-025 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-29 |
| Work package | R1-06a (`PSIM-96`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả sáu điểm ngày 2026-12-29 |
| Bản vá của SAD | SAD-PSIM-001 bản 1.20, bản chung của đợt 1, chưa làm |
| Nguồn | SAD-PSIM-001 bản 1.18, mục C.3.2 đến C.3.5; IMP-PSIM-001 bản 1.4, Bảng 43 |

## 1. Bối cảnh

Thuật toán EEA0 của 4G và NEA0 của 5GS không mã hoá gì. Nội dung NAS đọc được, nhưng security header vẫn ghi "đã mã hoá". Vì vậy, trước R1-06a, Message Index ghi các message này là `nas.ciphered`. R1-06a làm bước đổi nhãn của mục C.3.5: S3 đổi loại header trong trace dẫn xuất, rồi Wireshark đọc message như thường.

Khi viết mã, có sáu điểm mà SAD để ngỏ, hoặc nêu theo cách không đủ cho trace thật. Tài liệu này ghi sáu điểm đó. Owner đã duyệt cả sáu điểm ngày 2026-12-29. Cách tìm ra: tôi viết theo đúng chữ của SAD, chạy trên hai trace lab 3a bằng Wireshark 4.6.11, và ghi lại mỗi chỗ phải chọn.

Hình 1 vẽ đường đi của một message NAS qua S3. Cách đọc: đi từ trên xuống; mã N là điểm ở Bảng 1.

```mermaid
flowchart TD
    A["Đọc lại trace đã gộp, lấy byte của từng PDU NAS. N-2, N-5"] --> B{"Biết ngữ cảnh của message?"}
    B -->|"Không, trace thiếu Security Mode Command"| X["Giữ nguyên. N-6"]
    B -->|"Có"| C{"Thuật toán là EEA0 hoặc NEA0?"}
    C -->|"Không"| X
    C -->|"Có"| D{"Header loại 2 hoặc 4?"}
    D -->|"Không"| Y["Không cần đổi"]
    D -->|"Có"| E{"Tìm thấy đủ byte trong một frame?"}
    E -->|"Không"| Z["Giữ nguyên, lý do nas_fragmented"]
    E -->|"Có"| F["Đổi loại 2 thành 1, 4 thành 3, thêm comment. N-1"]
    F --> G["Đếm vào deciphered của báo cáo. N-4"]
```

**Hình 1 - Đường đi của một message NAS qua S3**

Hình 1 cho thấy S3 chỉ đổi một message khi trace có căn cứ là Security Mode Command. Không nhánh nào đoán nội dung.

## 2. Quyết định đã duyệt

Bảng 1 nêu sáu điểm. Cách đọc: cột "Mã đang làm" là điều đã duyệt; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Sáu điểm đã duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| N-1 | Mục C.3.5: `nas-decipher` đổi nhãn. Công cụ đó thuộc R2 | S3 tự đổi nhãn cho ngữ cảnh null, qua một port mới tên `ForWritingDerivedTraces`. Manifest vẫn ghi `nas_decipher` là `none`; `engine_rev` tăng từ 1 lên 2 | Dễ |
| N-2 | Mục C.3.5: byte của PDU ở `s1ap.NAS_PDU` hoặc `ngap.NAS_PDU` | Đọc thêm ba field: `s1ap.nAS_PDU`, `ngap.nAS_PDU` và `ngap.pDUSessionNAS_PDU`. Wireshark dùng chúng cho NAS nằm trong danh sách bearer hoặc PDU session | Dễ |
| N-3 | Bảng Z3-3 không có EMM Information | Thêm tên `nas-eps.EMMInformation`, mã 97 | Dễ |
| N-4 | Bảng C3-1: message của ngữ cảnh null là `plain`. Không nêu cách đếm trong báo cáo | `cipher_state` là `plain`. Trong báo cáo, `deciphered` đếm message mà S3 đã mở, gồm cả message chỉ đổi nhãn; `ciphered` đếm phần còn lại | Dễ |
| N-5 | Mục C.3.5: Probe xuất byte của PDU cho S3 | Probe không lưu byte. S3 đọc trace lần nữa, và chỉ khi có ngữ cảnh null. S2 và S3 dùng chung một lớp theo dõi ngữ cảnh, `NASContexts` | Dễ |
| N-6 | Mục C.3.2: ba cách khi trace không có Security Mode Command | Chưa làm cách nào. Message đó ở lại `ciphered`, và báo cáo Probe đếm nó. Cả ba được làm ở R2-03, cùng `nas-decipher` | Dễ |

Theo Bảng 1, N-2 là điểm quan trọng nhất. Với đúng hai field của SAD, mỗi trace lab còn một message không được mở: Attach Accept trong danh sách bearer ở 4G, và DL NAS Transport mang PDU Session Establishment Accept ở 5GS. N-6 là giới hạn mà người dùng thấy được, khi trace bắt đầu sau lúc UE đã attach.

## 3. Các phương án khác

Bảng 2 nêu phương án đã xét cho ba điểm có nhiều hơn một cách làm hợp lý. Cách đọc: mỗi dòng là một phương án không được chọn.

**Bảng 2 - Phương án khác cho N-1, N-4 và N-5**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| N-1 | Viết phần đổi nhãn trong `nas-decipher` ngay ở R1 | Đổi nhãn không cần pycrate hay CryptoMobile. Làm vậy đưa một môi trường và một licence nữa vào image của R1 |
| N-4 | Thêm một số đếm riêng cho message chỉ đổi nhãn | Tên thuật toán trong cùng mục đã cho biết điều đó. Lược đồ của báo cáo phải đổi |
| N-5 | Lưu byte của PDU trong báo cáo Probe | NAS có IMSI, SUCI và IMEISV. Báo cáo Probe khi đó thành một nơi nữa phải lọc riêng tư |

Theo Bảng 2, các lựa chọn đều giữ phần dữ liệu nhạy cảm và phần phụ thuộc ở mức nhỏ nhất.

## 4. Kết quả đo

Mục này cho biết mã chạy đúng tới đâu. Bảng 3 nêu ba trace, đều đo trên Wireshark 4.6.11. Trace thứ ba là file 20 MB của `make large-trace`, ghép từ hai trace lab. Cách đọc: "Đã mở" là số message NAS được đổi nhãn.

**Bảng 3 - Kết quả trên ba trace**

| Trace | Ngữ cảnh null | Header loại 2 hoặc 4 | Đã mở | Còn lại |
|---|---|---|---|---|
| `lab-4g-3a` | 1 | 7 | 7 | 0 |
| `lab-5g-3a` | 1 | 6 | 6 | 0 |
| `large-trace`, 20 MB | 158 | 1.027 | 1.027 | 0 |

Theo Bảng 3, không message null nào bị bỏ lại. `make test-golden` cũng kiểm rằng trace dẫn xuất giữ nguyên số frame, thời điểm và độ dài từng frame, và mỗi message chỉ đổi một byte.

Về thời gian, trên file 20 MB, S3 mất 3,3 giây, bằng S2. Nếu thời gian tăng đều theo kích thước, file 1 GB mất gần ba phút; tôi chưa đo file đó.

## 5. Hệ quả

- `manifest_id` của mọi trace đổi, vì `engine_rev` và `probe.yaml` đổi. Kết quả cũ vẫn đọc được, và lần chạy sau tạo kết quả mới.
- File `expected/` của hai trace golden đổi. Owner cho phép, chỉ lần này, để thay đổi đó đi cùng mã trong một pull request, ở một commit riêng.
- Bản vá SAD theo đúng văn bản ở mục 6.
- R1-06b nối tiếp từ đây: lý do cho message của ngữ cảnh có mã hoá, và luật cho NAS message container.
- Popup của message đã đổi nhãn hiện byte sau khi đổi. Cây field có comment của S3. Khối byte gốc thuộc R1-19d.

## 6. Văn bản cần đổi trong SAD

Mục này dành cho người viết bản vá SAD 1.20, là bản vá chung của đợt 1. Văn bản dưới đây đối chiếu với SAD 1.18, và được viết sau khi Owner nhận thẻ duyệt sáu điểm. Vì vậy, câu chữ cụ thể được duyệt cùng pull request của bản vá. Bảng 4 nêu các câu cần đổi. Cách đọc: tìm câu ở cột "Hiện có", rồi thay bằng câu ở cột "Đổi thành"; "Thêm" nghĩa là giữ câu cũ và viết câu mới ngay sau nó.

**Bảng 4 - Câu cần đổi trong SAD**

| Điểm | Vị trí | Hiện có | Đổi thành |
|---|---|---|---|
| N-1 | Mục B.4.2, câu sau Bảng B4-2 | "mười chín port che toàn bộ công nghệ bên ngoài" | "hai mươi port che toàn bộ công nghệ bên ngoài". Thêm: "Port `ForWritingDerivedTraces` được thêm ở bản 1.20, theo ADR-PSIM-025." Nếu ADR khác cũng thêm port, cộng dồn số port |
| N-1 | Bảng C1-2, dòng S3 | "phiên bản `nas-decipher`" | "phiên bản `nas-decipher`; `engine_rev`" |
| N-1 | Mục C.3.2 | "Thay vào đó, `nas-decipher` đổi nhãn security header của các message thuộc ngữ cảnh null, như mục C.3.5." | "Thay vào đó, stage Decipher đổi nhãn security header của các message thuộc ngữ cảnh null, như mục C.3.5. Mã của S3 tự làm việc này, và không cần `nas-decipher`." |
| N-6 | Mục C.3.2, sau danh sách ba cách | Không có | Thêm: "Ba cách này được làm ở R2, cùng `nas-decipher`. Trước đó, message của ngữ cảnh không rõ thuật toán ở lại `ciphered`, và báo cáo Probe đếm chúng." |
| N-4 | Mục C.3.2, sau câu "Kết quả được ghi vào Decode Report, ở nhóm `nas`, ..." | Không có | Thêm: "Số `deciphered` của một ngữ cảnh đếm mọi message mà S3 đã mở, gồm cả message chỉ đổi nhãn. Số `ciphered` đếm phần còn lại. Message chỉ đổi nhãn có `cipher_state` là `plain`, theo Bảng C3-1." |
| N-1 | Mục C.3.4, rủi ro thứ nhất | "`nas-decipher` đổi nhãn mọi message mà nó đã mở và đã kiểm" | "stage Decipher đổi nhãn mọi message mà nó đã mở và có căn cứ" |
| N-1 | Mục C.3.5, sau câu bắt đầu bằng "Theo Hình C3-3" | Không có | Thêm: "Hình này áp dụng cho ngữ cảnh có key. Với ngữ cảnh null, S3 tự đổi nhãn qua port `ForWritingDerivedTraces`, và Decode Manifest ghi `nas_decipher` là `none` khi công cụ đó không chạy." |
| N-2, N-5 | Mục C.3.5, đoạn "Tìm byte của PDU NAS" | "Probe xuất giá trị của `s1ap.NAS_PDU` hoặc `ngap.NAS_PDU` cho từng frame, ở dạng hex. `nas-decipher` tìm đúng dãy byte đó trong frame và làm việc tại chỗ." | "Khi có ngữ cảnh cần xử lý, S3 đọc lại trace đã gộp để lấy byte của từng PDU, ở dạng hex. Byte nằm ở `s1ap.NAS_PDU` hoặc `ngap.NAS_PDU`. Với NAS trong danh sách bearer hoặc PDU session, byte nằm ở `s1ap.nAS_PDU`, `ngap.nAS_PDU` hoặc `ngap.pDUSessionNAS_PDU`. Báo cáo Probe không lưu các byte này, vì chúng có định danh thuê bao. S3 tìm đúng dãy byte đó trong frame và làm việc tại chỗ." |
| N-2 | Mục C.3.5, cùng đoạn | "với lý do `fragmented`" | "với lý do `nas_fragmented`", là mã mà chương E.4 đã dùng |
| N-1 | Mục C.3.5, câu trước Bảng C3-7, và tên bảng | "những gì `nas-decipher` sửa"; "Quy tắc sửa frame của nas-decipher" | "những gì stage Decipher sửa"; "Quy tắc sửa frame của stage Decipher". Sửa cả tên bảng trong danh mục ở part 00 |

Theo Bảng 4, phần lớn thay đổi chỉ rõ việc nào do mã của S3 làm và việc nào do `nas-decipher` làm. Không câu nào đổi luật "không đoán nội dung".

Ngoài các câu trên, ba bảng của SAD có dòng mới. Dòng đầu vào Bảng B4-2, sau `ForDecipheringNASMessages` (N-1):

```text
| `ForWritingDerivedTraces` | Ghi trace dẫn xuất: đổi một số byte của frame, giữ số frame, thời điểm và độ dài | Bộ ghi PCAPNG của dự án | — | `decoding` |
```

Ba dòng sau vào mục Z.1 (N-2). Dòng thứ nhất đứng sau `s1ap.NAS_PDU` ở Z.1.2; hai dòng còn lại đứng sau `ngap.NAS_PDU` ở Z.1.3. Kiểu và nhãn lấy từ `tshark -G fields` của bản 4.6.11:

```text
| `s1ap.nAS_PDU` | BYTES | nAS-PDU | PDU lồng trong danh sách bearer; đầu vào của Decipher |
| `ngap.nAS_PDU` | BYTES | nAS-PDU | PDU lồng trong danh sách PDU session; đầu vào của Decipher |
| `ngap.pDUSessionNAS_PDU` | BYTES | pDUSessionNAS-PDU | PDU lồng trong danh sách PDU session; đầu vào của Decipher |
```

Dòng cuối vào Bảng Z3-3, trong nhóm `nas-eps` (N-3). Mã và tên lấy từ `tshark -G values` của bản 4.6.11:

```text
| `nas-eps.EMMInformation` | 97 | EMM information |
```

Khi thêm dòng của Bảng Z3-3, pull request của bản vá phải bỏ ngoại lệ `nas-eps.EMMInformation` trong `packages/psim_adapters/test/test_protocol_adapters.py`. Nếu không, `make check` báo lỗi. Sau bản vá, `make field-check` cũng kiểm ba field mới của Z.1.
