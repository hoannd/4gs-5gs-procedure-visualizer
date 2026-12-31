# ADR-PSIM-093 Phép bind thử: bước nào được tính, và khi nào nội dung trượt

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-093 |
| Version | 0.1 |
| Status | Proposed |
| Date | 2026-12-31 |
| Work package | R1-12b (`PSIM-120`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), chưa duyệt |
| Bản vá của SAD | Chưa làm; văn bản ở Mục 5 |
| Nguồn | SAD-PSIM-001 bản 1.27, mục C.8.2, G.3.3 và G.3.4; TST-PSIM-008 |

## 1. Bối cảnh

Phép bind thử gán message của một trace lab vào các bước của biến thể, để biết nội dung có khớp thực tế không. Mục G.3.4 của SAD đặt hai ngưỡng: mọi bước neo phải gắn được, và ít nhất 90 phần trăm bước quan sát được phải ở trạng thái BOUND. Khi viết phép kiểm, tôi gặp bốn điểm mà SAD để ngỏ. Tài liệu này nêu cách mã đang làm ở bốn điểm đó, và chờ Owner duyệt.

Cách tìm ra: tôi tính hai ngưỡng theo đúng chữ của SAD trên 20 trace lab, rồi cố ý làm hỏng nội dung để xem phép kiểm có thấy không.

Hình 1 vẽ cách một bước được xét. Cách đọc: đi từ trên xuống; mã T là điểm ở Bảng 1.

**Hình 1 - Cách xét một bước trong phép bind thử**

```mermaid
flowchart TD
    A["Một bước message của biến thể"] --> B{"Nhãn có nêu message của bước?"}
    B -->|"Có"| C["Bước được tính: T-1"]
    B -->|"Không"| D{"Bước tuỳ chọn, hoặc trace không thấy được?"}
    D -->|"Có"| E["Không tính; báo cáo nêu bước tuỳ chọn chưa được thử"]
    D -->|"Không"| C
    C --> F{"Có message đọc được và đúng where?"}
    F -->|"Có"| G["Đạt"]
    F -->|"Không"| H["Thiếu: T-3"]
```

Theo Hình 1, nhãn quyết định trước. Vì vậy một lỗi của nội dung không tự che được nó: bước không khớp message nào vẫn có tên trong nhãn.

## 2. Quyết định đề xuất

Bảng 1 nêu bốn điểm. Cách đọc: cột "Mã đang làm" là đề xuất và đã chạy được.

**Bảng 1 - Bốn điểm chờ duyệt**

| Mã | Điều SAD để ngỏ | Mã đang làm |
|---|---|---|
| T-1 | Bước tuỳ chọn mà trace không có thì tính thế nào | Chỉ tính khi nhãn nêu một message cho bước đó. Báo cáo liệt kê bước tuỳ chọn mà chưa trace nào thử |
| T-2 | Bước nào là "bước neo" | Bước mà message trong nhãn cũng là message signature đã khớp. Mọi bước neo phải gắn được |
| T-3 | Binding `typed_weak` có đạt không, vì trạng thái của nó cũng là BOUND | Không đạt. Nó nghĩa là đúng loại message nhưng sai `where` |
| T-4 | Phép kiểm chạy ở đâu | Trong `make test-golden`, là job chặn merge; và trong `make accuracy`, nhóm `binding` |

Theo Bảng 1, T-1 và T-3 đổi kết quả nhiều nhất. Lý do của từng điểm:

- **T-1.** Nếu tính mọi bước tuỳ chọn, 7 trong 20 biến thể trượt, dù mọi bước bắt buộc đều có gói. Bảng 2 nêu số.
- **T-2.** Lấy bước neo từ nhãn, không lấy từ nội dung. Nếu lấy từ nội dung, một bước viết sai loại message sẽ thôi là bước neo, và lỗi biến mất.
- **T-3.** Tôi sửa `where` của bước đầu ở `4g/2a` thành sai chiều. S7 vẫn gắn đúng message bằng `typed_weak`, và trạng thái là BOUND. Đó là lỗi mà mục G.3.4 nêu làm ví dụ, nên phép kiểm phải thấy nó.
- **T-4.** Job `test-golden` đã chạy S7 trên cả 20 trace, nên phép kiểm không thêm lần chạy nào vào CI.

## 3. Kết quả theo ba cách tính

Bảng 2 so ba cách tính bước tuỳ chọn. Cách đọc: mỗi ô là số bước có gói trên số bước được tính; chỉ có các biến thể dưới 90 phần trăm ở cách thứ hai.

**Bảng 2 - Bảy biến thể trượt khi tính mọi bước tuỳ chọn**

| Biến thể | Tính khi nhãn có message | Tính mọi bước tuỳ chọn |
|---|---|---|
| 4g/4a | 6/6 | 6/8, 75 phần trăm |
| 4g/5a | 5/5 | 5/6, 83 phần trăm |
| 4g/9a | 5/5 | 5/8, 63 phần trăm |
| 5g/6a | 16/16 | 16/22, 73 phần trăm |
| 5g/8a | 19/19 | 19/27, 70 phần trăm |
| 5g/9a | 6/6 | 6/10, 60 phần trăm |
| 5g/11a | 22/22 | 22/28, 79 phần trăm |

Theo Bảng 2, cách tính theo đúng chữ chặn bảy biến thể đã duyệt, mà không chỉ ra lỗi nào của nội dung.

## 4. Phương án khác và hệ quả

Bảng 3 nêu các phương án không chọn. Cách đọc: mỗi dòng là một phương án cho một điểm của Bảng 1.

**Bảng 3 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| T-1 | Tính mọi bước tuỳ chọn | Bảng 2: bảy biến thể trượt vì mạng lab không gửi message |
| T-1 | Bỏ mọi bước tuỳ chọn | Bước tuỳ chọn viết sai không bị bắt, dù trace có message của nó |
| T-3 | Đọc đúng chữ "BOUND" | `where` sai không bị bắt |
| T-4 | Thêm job `make accuracy` vào CI | Thêm vài phút máy cho cùng một câu trả lời |

Theo Bảng 3, mỗi phương án khác hoặc chặn nhầm, hoặc bỏ lọt một lỗi đã biết.

Các hệ quả cần biết:

- **Nhãn sót thì phép kiểm sót theo.** Nếu người dán nhãn bỏ qua message của một bước tuỳ chọn, bước đó không được tính. Danh sách bước chưa được thử giúp thấy chỗ đó.
- **Một bước thường thiếu gói vẫn có thể qua.** Với biến thể có từ mười bước, ngưỡng 90 phần trăm cho phép thiếu một bước không phải bước neo. Phép thử đã có, so từng bước với bảng kiểm, chặt hơn và vẫn chạy cùng job.
- `ARGS="--update"` không đổi được kết quả của phép kiểm, vì nó không đọc `expected/`.

## 5. Văn bản cần đổi trong SAD

Bảng 4 nêu câu cần thêm sau khi Owner duyệt. Cách đọc: mỗi dòng là một chỗ của SAD.

**Bảng 4 - Câu cần thêm vào SAD**

| Điểm | Vị trí | Thêm |
|---|---|---|
| T-1, T-2, T-3 | Mục G.3.4, sau đoạn nêu ngưỡng | "Bước neo là bước mà message trong nhãn cũng là message signature đã khớp. Bước tuỳ chọn chỉ được tính khi nhãn nêu một message cho nó. Binding `typed_weak` không đạt, vì `where` của bước sai." |
| T-4 | Mục G.3.4, sau câu trên | "Phép kiểm chạy trong `make test-golden` và trong nhóm `binding` của `make accuracy`." |
| T-4 | Bảng G3-5, nhóm Binding | Dòng mới: "Bind thử; phần lần chạy có nhãn bước đạt hai ngưỡng của mục G.3.4; mọi lần chạy" |

Theo Bảng 4, bản vá chỉ thêm câu và một dòng, và không đổi ngưỡng nào của SAD.
