# ADR-PSIM-079 Bước có nhiều message và message bao ngoài

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-079 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-31 |
| Work package | R1-19c (`PSIM-156`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả sáu điểm ngày 2026-12-31 |
| Bản vá của SAD | Văn bản ở Bảng 3; gom vào bản SAD kế tiếp, không sửa SAD ở pull request này |
| Nguồn | SAD-PSIM-001 bản 1.25, mục B.7.5, C.8.6, E.4.5 và E.4.7; ADR-PSIM-015; ADR-PSIM-076 |

## 1. Bối cảnh

Một bước của diagram có thể có nhiều message, ví dụ AMF hỏi UDM ba lần để lấy ba phần của hồ sơ thuê bao. Một message NAS lại nằm trong một message S1AP hoặc NGAP. R1-19c cho người xem đi qua mọi message của bước, và mở message bao ngoài, trong cùng một popup. Mục E.4.7 của SAD đã nêu cả hai việc, nhưng để ngỏ sáu điểm. Tài liệu này ghi sáu điểm đó, cách mã đang làm, và lý do. Owner đã duyệt cả sáu điểm ngày 2026-12-31.

Cách tìm ra: tôi viết mã theo chữ của SAD, rồi thử với hai pack thật, `4g/1a` và `5g/1a`, làm từ trace lab. Mỗi chỗ phải chọn thành một điểm ở đây.

Hình 1 vẽ cách popup chọn message để hiện. Cách đọc: đi từ trên xuống; mã SM là điểm ở Bảng 1.

```mermaid
flowchart TD
    A["Link có step, và có thể có msg"] --> B{"Link có msg?"}
    B -->|"Không"| C["Mở message chính của bước: SM-1"]
    B -->|"Có"| D{"msg là message của bước?"}
    D -->|"Có"| E["Mở message đó"]
    D -->|"Không"| F{"msg bao một message của bước?"}
    F -->|"Có"| G["Mở message bao ngoài: SM-3, SM-4"]
    F -->|"Không"| C
```

**Hình 1 - Cách popup chọn message để hiện**

Theo Hình 1, tham số `msg` là đủ cho cả hai việc. Người nhận link thấy đúng message mà người gửi đang xem, kể cả message bao ngoài.

## 2. Quyết định

Bảng 1 nêu sáu điểm. Cách đọc: cột "SAD nói" là ý của bản 1.25; cột "Mã đang làm" là điều đã duyệt. Cả sáu điểm chỉ nằm ở web, nên đổi về sau đều dễ và không chạm dữ liệu.

**Bảng 1 - Sáu điểm đã duyệt**

| Mã | SAD nói | Mã đang làm |
|---|---|---|
| SM-1 | Mục E.4.7: chọn message khác thì ghi `msg` vào URL | Message chính thì link bỏ `msg`. Đổi message thì bỏ `ie` và giữ tab. Đổi bước hoặc đổi pack thì bỏ `msg`. Nút quay lại của trình duyệt đóng popup, không lùi từng message, giống việc đổi tab |
| SM-2 | Mục E.4.7: hai phím ngoặc vuông chuyển giữa các message | Phím có tác dụng khi tiêu điểm ở diagram hoặc trong popup, trừ ô nhập chữ. Đến message đầu hoặc cuối thì dừng, không quay vòng |
| SM-3 | Mục E.4.7: một dòng "nằm trong" có nút mở, và một dòng dẫn để quay lại | Một dòng duy nhất cho cả chuỗi, ví dụ "Attach Request nằm trong Initial UE Message". Mỗi tên là một nút, và tên đang mở được tô. Dòng này không đổi chỗ, nên bấm tên đầu là quay lại |
| SM-4 | Không nói popup hiện gì khác khi mở message bao ngoài | Hai đầu, giao diện, frame và tab Spec theo message bao ngoài. Tiêu đề và phần "Về bước này" vẫn của bước. Ngôi sao của key IE và câu về cách gán bị ẩn, vì chúng nói về message của bước |
| SM-5 | Mục E.4.5: bước có một `spec` | Message chính dùng `spec` của bước. Message khác dùng loại của chính nó làm mã của Spec Entry. Khi catalog không có entry đó, tab Spec bị làm mờ |
| SM-6 | Bảng E4-8: ba nhãn, theo ba lý do | Mỗi dòng của bộ chọn có thứ tự, thời điểm, hai đầu và số frame; có thêm tên khi các message khác tên nhau. Nhãn "Thêm thủ công" chưa có |

Theo Bảng 1, điểm đáng đọc kỹ nhất là SM-6. Pack chỉ ghi `method` cho cả bước, nên web không biết message nào do người thêm vào. Khi cả bước là `manual`, phần đầu của popup vẫn nói điều đó, như từ R0.

## 3. Các phương án khác

Bảng 2 so các điểm có lựa chọn thật. Cách đọc: cột cuối nêu lý do không chọn phương án đó.

**Bảng 2 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| SM-1 | Mỗi message là một mục trong lịch sử của trình duyệt | Người xem mười message phải bấm quay lại mười lần mới ra khỏi popup |
| SM-2 | Phím quay vòng từ message cuối về message đầu | Người xem không biết mình đã đi hết hay chưa |
| SM-3 | Hai dòng riêng: "nằm trong" và "quay lại" | Nút vừa bấm biến mất, và tiêu điểm của bàn phím mất theo |
| SM-6 | Thêm một trường vào `bindings.json` để ghi message do người thêm | Đổi lược đồ của pack và mọi kết quả golden, trong khi chưa có pack nào có trường hợp này |

Theo Bảng 2, các lựa chọn cùng một hướng: người xem luôn biết mình ở đâu, và luôn quay lại được bằng một lần bấm.

## 4. Giới hạn đã biết

Có ba giới hạn. Thứ nhất, chưa có nội dung nào dùng `via`, nên trường hợp hai chặng qua DRA hoặc SCP chưa được thử bằng pack thật. Thứ hai, không bước nào chứa cả request và response trong cùng một bước: nội dung tách chúng thành hai bước, một cho mỗi chiều. Phép thử vì vậy đi qua mọi message của cả hai bước `s3` và `s3a` của `5g/1a`. Thứ ba, số lần gửi lại, mà mục E.4.7 muốn hiện ở phần đầu, cần Deviation Report của R2.

## 5. Hệ quả

Bảng 3 cho văn bản cần đổi trong SAD. Cách đọc: tìm chỗ ở cột thứ hai trong bản 1.25, rồi làm theo cột cuối.

**Bảng 3 - Văn bản cần đổi trong SAD**

| Mã | Chỗ | Văn bản mới |
|---|---|---|
| SM-1 | B07, hai quy tắc sau Bảng B7-5 | Thêm: "**`msg`.** Có thể là một message của bước, hoặc một message bao ngoài của nó. Với message chính, link bỏ `msg`. Giá trị khác mở message chính. Khi đổi bước hoặc đổi pack, `msg` bị bỏ." |
| SM-2 | E03, Bảng E3-5 | Thêm dòng: "Hai phím ngoặc vuông: message trước, message sau của bước đang mở; dừng ở hai đầu" |
| SM-3 | E04, mục E.4.7, đoạn "Message lồng nhau" | Thay câu về dòng "nằm trong" và câu về dòng dẫn: "Popup có một dòng cho cả chuỗi, từ trong ra ngoài, ví dụ 'Attach Request nằm trong Initial UE Message'. Mỗi tên là một nút, và tên đang mở được tô." |
| SM-4 | E04, mục E.4.7, đoạn "Message lồng nhau" | Thêm: "Khi mở message bao ngoài, hai đầu, giao diện, frame và tab Spec theo message đó. Tiêu đề và lời giải thích vẫn của bước. Ngôi sao của key IE và câu về cách gán bị ẩn." |
| SM-5 | E04, mục E.4.5, đoạn về bước không có `spec` | Thêm: "Message không phải message chính dùng loại của chính nó làm mã của entry." |
| SM-6 | E04, mục E.4.7, sau Bảng E4-8 | Thêm: "Mỗi dòng luôn có thứ tự, thời điểm, hai đầu và số frame. Nhãn 'Thêm thủ công' chờ một trường mới của `bindings.json`." |

Theo Bảng 3, các đổi nằm ở ba part: B07, E03 và E04. `make lab-evidence` cũng có thêm hai pack, `4g/1a` và `5g/1a`, để mọi phép thử về message lồng nhau và bước nhiều message chạy trên dữ liệu thật của lab.
