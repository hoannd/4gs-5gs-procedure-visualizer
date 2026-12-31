# ADR-PSIM-091 Phân biệt 5g/1d với 5g/11a khi mạng không xác thực

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-091 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-31 |
| Work package | R1-11d (`PSIM-118`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt trên thẻ quyết định ngày 2026-12-31 |
| Bản vá của SAD | Chưa làm; văn bản ở Mục 5 |
| Nguồn | SAD-PSIM-001 bản 1.27, mục C.7.3, C.7.5 và Z.3.3; TS 23.502 V19.10.0, clause 4.2.2.2.2; TST-PSIM-007 |

## 1. Bối cảnh

5g/1d và 5g/11a đều bắt đầu bằng một lần đăng ký với 5G-GUTI. Ở 5g/1d, AMF nhận ra UE và không xác thực lại. Ở 5g/11a, AMF mới hỏi AMF cũ để lấy context của UE. Tài liệu này ghi một điều kiện mới của 5g/1d, và lý do.

Bảng Z3-9 của SAD phân biệt 1d bằng ba điều kiện: loại đăng ký là initial, định danh là 5G-GUTI, và không có Authentication Request. TS 23.502, clause 4.2.2.2.2, bước 8, để AMF quyết định có xác thực UE hay không. Vì vậy AMF mới của 11a cũng có thể bỏ xác thực. Khi đó mọi điều kiện của cả hai biến thể đều đúng, hai điểm bằng nhau, và S6 chọn 1d vì 1d đứng trước trong file.

Cách tìm ra: R1-11d bỏ lần lượt từng loại message khỏi các trace lab rồi chạy lại phần nhận diện. TST-PSIM-007, Mục 4, có đủ kết quả.

## 2. Quyết định

Biến thể 5g/1d có thêm điều kiện "không có `Namf_Communication_UEContextTransfer`", trọng số 1. Trọng số theo quy ước của Bảng Z3-7 cho một message vắng mặt, và bằng trọng số của cùng điều kiện ở 5g/1c.

Hình 1 vẽ cách phân biệt sau khi sửa. Cách đọc: đi từ trên xuống; mỗi hình thoi là một câu hỏi mà trace trả lời.

**Hình 1 - Phân biệt 5g/1d và 5g/11a**

```mermaid
flowchart TD
    A["Đăng ký initial với 5G-GUTI"] --> B{"AMF hỏi AMF cũ?"}
    B -->|"Có, và AMF cũ trả context"| C["5g/11a, có hoặc không có xác thực"]
    B -->|"Không"| D{"Có Authentication Request?"}
    D -->|"Không"| E["5g/1d"]
    D -->|"Có"| F["Các điều kiện khác quyết định"]
```

Theo Hình 1, câu hỏi về AMF cũ nay đứng trước câu hỏi về xác thực. Khi trace không có SBI, câu hỏi đầu không xét được; giới hạn đó của Bảng Z3-9 vẫn còn.

## 3. Kết quả

Bảng 1 so điểm trước và sau trên trace `lab/5g/11a`. Cách đọc: "1d" là điểm phân loại của 5g/1d; điểm tin cậy cao nhất là 1.

**Bảng 1 - Nhận diện của `lab/5g/11a` trước và sau**

| Trace | Trước: kết quả, điểm tin cậy, 1d | Sau: kết quả, điểm tin cậy, 1d |
|---|---|---|
| Nguyên vẹn | 5g/11a; 0,91; 0,80 | 5g/11a; 0,95; 0,67 |
| Bỏ Authentication Request | 5g/1d; 0,85; 1,00 | 5g/11a |

Theo Bảng 1, điều kiện mới sửa lỗi và làm lần nhận diện đúng chắc hơn. Không trace lab nào thật sự bỏ xác thực, nên dòng thứ hai là một phép thử trên trace đã bỏ bớt message.

## 4. Hệ quả và phương án khác

- `signature_rev` đổi, nên mã instance của mọi trace đổi. Owner cho phép ghi lại `evidence.json` của 20 trace lab, chỉ cho pull request của R1-11d. Ngoài mã instance, chỉ điểm của 5g/11a đổi.
- `ENGINE_REV` của S6 giữ nguyên, vì mã của S6 không đổi.
- Với một lần 5g/1a, điểm phân loại của 5g/1d tăng từ 0,4 lên 0,5. Khoảng cách 0,5 vẫn không làm giảm điểm tin cậy.
- 4g/1d không cần sửa. Nó còn điều kiện "không có Update Location Request", và 4g/11a luôn có message đó.

Bảng 2 nêu các phương án khác. Cách đọc: mỗi dòng là một cách đã xét và lý do bỏ.

**Bảng 2 - Phương án khác**

| Phương án | Vì sao không chọn |
|---|---|
| Đặt 5g/11a trước 5g/1d trong file | Kết quả đúng, nhưng hai điểm vẫn bằng nhau và điểm tin cậy còn thấp |
| Tăng trọng số của 5g/11a | Vô ích: khi mọi điều kiện đều đúng, điểm luôn là 1 với mọi trọng số |
| Để lại, chỉ ghi vào báo cáo | Trace thật ở R1-24a có thể gặp đúng lỗi này |

Theo Bảng 2, đây là một điều kiện còn thiếu, không phải một trọng số sai.

## 5. Bản vá của SAD

Bảng 3 nêu văn bản vá, để người viết bản SAD kế tiếp chép vào. Cách đọc: mỗi dòng là một chỗ của SAD 1.27.

**Bảng 3 - Văn bản vá của SAD**

| Chỗ | Việc sửa |
|---|---|
| Bảng Z3-9, dòng registration 1d | Thêm "; không có UEContextTransfer (1)" |
| Bảng C7-3, dòng Registration 1d | Thêm "; không có UEContextTransfer" |

Theo Bảng 3, bản vá chỉ chạm hai ô, và không đổi lược đồ hoặc API.
