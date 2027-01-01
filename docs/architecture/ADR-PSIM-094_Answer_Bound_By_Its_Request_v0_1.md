# ADR-PSIM-094 Gán response theo request của nó

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-094 |
| Version | 0.1 |
| Status | Proposed |
| Date | 2027-01-01 |
| Work package | Việc thêm sau R1-12b (`PSIM-299`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), chưa duyệt |
| Bản vá của SAD | Chưa làm; văn bản ở Mục 5 |
| Nguồn | SAD-PSIM-001, mục C.6.2 và C.8.2; trace `lab/5g/4a` và `lab/5g/9a` |

## 1. Bối cảnh

Stage S7 gán message của trace cho từng bước của diagram. Tài liệu này đề xuất một luật mới cho response đến muộn, và cho biết vì sao luật theo thời gian là chưa đủ.

Ở pha 3, S7 cho hai bước trên hai giao diện lệch thứ tự tối đa 10 ms. SAD C.8.2 ghi 10 ms là giá trị khởi đầu, chờ số đo. Lần đo Bind của R1-12b (PR #298) tìm ra một chỗ sót: bước `5g/1b/main/s10a` của `lab/5g/4a`. Diagram vẽ AMF trả lời SMF (`s10a`) trước khi gửi message tới gNB (`s11`). Trong trace, AMF làm ngược lại.

Bảng 1 nêu thời điểm của hai message đó. Cách đọc: thời gian tính từ request `N1N2MessageTransfer`, bước `s10`.

**Bảng 1 - Hai message sau bước `s10`**

| Bước | Message | `lab/5g/9a` | `lab/5g/4a` |
|---|---|---|---|
| s11 | PDU Session Resource Setup Request, AMF tới gNB | 2,4 ms | 35,5 ms |
| s10a | Response của N1N2MessageTransfer, AMF tới SMF | 2,6 ms | 53,5 ms |
| | Độ lệch thứ tự | 0,2 ms | 18 ms |

Theo Bảng 1, hai trace có cùng thứ tự, và chỉ khác độ lệch. Trace thứ hai vượt 10 ms, nên S7 bỏ message đúng và popup ghi "No packet". Độ lệch này là thời gian xử lý của AMF, không phải sai số đồng hồ, nên một mạng bận có thể lệch nhiều hơn.

## 2. Quyết định đề xuất

Response mang cùng số giao dịch với request của nó, trên cùng kết nối. Dấu hiệu này chắc hơn thời gian. S7 vì vậy có ba luật mới:

- **AN-1.** Khi request đã được gán cho một bước, response của nó được gán cho bước response đầu tiên sau bước đó, trên cùng màn hình và có `match` đúng. Độ trễ không được xét. `method` là `typed`.
- **AN-2.** Một response đã gán chỉ giới hạn các bước sau nó bằng thời điểm của request. Vì vậy response muộn không làm mất message của bước kế tiếp.
- **AN-3.** Từ pha 4, một response đến sau một bước kế tiếp không là điểm biên. Vì vậy nó không làm hỏng việc gán NAS mã hoá theo vị trí.

Hình 1 vẽ cách S7 xét một bước ở pha 3. Cách đọc: đi từ trên xuống; mỗi hình thoi là một câu hỏi.

**Hình 1 - Xét một bước ở pha 3**

```mermaid
flowchart TD
    A["Một bước còn trống"] --> B{"Có response của một request đã gán?"}
    B -->|"Có"| C{"Đây là bước response đầu tiên sau request?"}
    C -->|"Đúng"| D["Gán, method là typed"]
    C -->|"Không"| E["Tìm theo loại và thời gian, như trước"]
    B -->|"Không"| E
```

Theo Hình 1, luật cũ vẫn giữ cho mọi bước không có giao dịch, như NAS, NGAP và S1AP. Việc ghép request với response dùng lại đúng hàm của stage S5 (SAD C.6.2), nên hai stage không thể hiểu khác nhau.

## 3. Kết quả

Bảng 2 so S7 trước và sau trên 20 trace lab có nhãn, với nhãn của PR #298. Cách đọc: mẫu số là số bước mà nhãn nêu message.

**Bảng 2 - Độ đúng của S7 trước và sau**

| Số đo | Trước | Sau |
|---|---|---|
| Bước có message | 821/822 | 822/822 |
| `anchor` đúng | 497/497 | 497/497 |
| `typed` đúng | 324/324 | 325/325 |
| File `expected/` bị đổi | - | 0 |

Theo Bảng 2, luật mới sửa đúng một chỗ sót. So từng bước trước và sau, chỉ `s10a` của `lab/5g/4a` đổi. Lab chỉ có một trường hợp muộn hơn 10 ms, nên các trường hợp khác được kiểm bằng phép thử đơn vị: response của request khác, hai cặp cùng loại, và response muộn ở cạnh NAS mã hoá.

## 4. Phương án khác và hệ quả

Bảng 3 nêu các cách đã xét. Cách đọc: mỗi dòng là một cách và lý do không chọn.

**Bảng 3 - Phương án khác**

| Phương án | Vì sao không chọn |
|---|---|
| Tăng 10 ms lên một giá trị lớn hơn | Không có giá trị nào đủ cho mọi mạng, và giá trị lớn làm S7 dễ nhận nhầm message của procedure bên cạnh |
| Đổi thứ tự vẽ của `s10a` và `s11` | Diagram theo thứ tự của spec. Vẽ ngược lại thì chỗ sót chuyển sang mạng trả lời sớm |
| Để lại, chỉ ghi vào báo cáo | Mạng thật có thể gặp chỗ này thường hơn lab, và người xem bị báo sai là không có gói |

Theo Bảng 3, sửa cách ghép là cách duy nhất không phụ thuộc vào tốc độ của mạng. Có ba hệ quả:

- Người xem có thể thấy một bước có thời điểm muộn hơn bước vẽ dưới nó. Đó là điều đã xảy ra trong trace.
- Response muộn hơn lề 1 giây quanh instance vẫn bị sót, vì pha 0 không đọc tới nó.
- Binding đã duyệt không đổi. Binding ở trạng thái `draft` đổi khi S7 chạy lại.

## 5. Bản vá của SAD

Bảng 4 nêu văn bản vá, để người viết bản SAD kế tiếp chép vào sau khi Owner duyệt. Cách đọc: mỗi dòng là một chỗ của mục C.8.2.

**Bảng 4 - Văn bản vá của SAD**

| Chỗ | Việc sửa |
|---|---|
| Pha 3, trước ba quy tắc | Thêm: "Khi request của một response đã được gán, response đó được gán cho bước response đầu tiên sau bước của request, trên cùng màn hình. Thời gian không được xét." |
| Pha 3, đoạn về thứ tự | Thêm: "Một response chỉ giới hạn các bước sau nó bằng thời điểm của request." |
| Pha 4 | Thêm: "Một response đến sau một bước kế tiếp của diagram không là điểm biên." |

Theo Bảng 4, bản vá chỉ chạm một mục, và không đổi lược đồ, API hay nội dung.
