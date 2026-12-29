# ADR-PSIM-019 Cách tính số đo độ chính xác

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-019 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-29 |
| Work package | R1-17a (`PSIM-145`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả bảy điểm ngày 2026-12-29 |
| Bản vá của SAD | Mục G.3.3, dự kiến ở bản 1.20; lời văn ở Mục 6 |

## 1. Bối cảnh

SAD-PSIM-001 mục G.3.3 nói phải đo độ chính xác bằng nhãn, và Bảng G3-5 định nghĩa các số đo. Khi viết lệnh `make accuracy`, có bảy điểm mà hai chỗ đó để ngỏ. Tài liệu này ghi câu trả lời cho từng điểm. Owner đã duyệt cả bảy điểm ngày 2026-12-29.

Cách tìm ra: tôi viết công thức theo chữ của Bảng G3-5, rồi tính bằng tay trên một bộ nhỏ có lỗi cài sẵn ở `tools/evidence/test/accuracy-example/`. Mỗi chỗ có hai cách tính đều đúng chữ thành một điểm ở đây.

Hình 1 vẽ đường đi của phép đo. Cách đọc: đi từ trái sang phải; mã A trên mũi tên là điểm ở Bảng 1.

```mermaid
flowchart LR
    L["labels.yaml, do người xác nhận"] -->|"A-1, A-2"| C["So nhãn với kết quả"]
    T["Trace golden"] --> P["Stage S1 tới S7"]
    P -->|"A-1"| C
    C -->|"A-3"| M["Ghép procedure thật với instance"]
    M -->|"A-4, A-5"| R["Báo cáo: số đếm, tỉ lệ, mức"]
    C -->|"A-6"| R
    R -->|"A-7"| G["Cổng của nhóm số đo"]
```

**Hình 1 - Đường đi của phép đo và các điểm quyết định**

Hình 1 cho thấy nhãn và pipeline đi hai đường riêng, và chỉ gặp nhau ở bước so. Vì vậy một lỗi của pipeline không làm nhãn sai theo.

## 2. Quyết định

Bảng 1 nêu bảy điểm. Cách đọc: cột "Mã đang làm" là quyết định và đã chạy được; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Bảy điểm đã duyệt**

| Mã | Điều SAD để ngỏ | Mã đang làm | Đổi về sau |
|---|---|---|---|
| A-1 | Nhãn chỉ tới message bằng gì | Số frame của file gốc, như Wireshark hiện. Khi một frame có nhiều message, thêm vị trí, ví dụ `"669.2"` | Khó: phải sửa mọi file nhãn |
| A-2 | Nhãn chưa được xác nhận có được dùng không | Có dùng, và báo cáo ghi `DRAFT` cạnh tên trace. File cũng ghi ai dán và có mù hay không | Dễ |
| A-3 | Khi nào một instance "ứng với" một procedure thật | Hơn một nửa số message của instance là message của đúng UE đó, trong khoảng từ đầu tới cuối procedure. Mỗi bên ghép tối đa một lần, cặp trùng nhiều nhất trước. Biến thể không tham gia phép ghép | Dễ, nhưng các số cũ không so được nữa |
| A-4 | Mẫu số của "Đúng biến thể" và "Đúng outcome" | Các instance đã ghép. Instance thừa đã bị trừ ở "Độ đúng" | Như A-3 |
| A-5 | Binding nào được tính | Chỉ binding của instance có đúng biến thể. Biến thể sai thì mọi bước có nhãn bị tính là không có binding. Một binding đúng khi mọi message của nó nằm trong nhãn của bước | Như A-3 |
| A-6 | Bảng G3-5 không đếm message bị bỏ rơi | Thêm hai dòng không có ngưỡng: message của UE mà không có UE Context, và message của node bị gán cho UE | Dễ |
| A-7 | Khi nào lệnh báo lỗi | Bình thường lệnh chỉ báo cáo. `ARGS="--require detection"` làm lệnh trượt khi một mức của nhóm đó không đạt hoặc chưa có dữ liệu | Dễ |

Theo Bảng 1, hai điểm đáng đọc kỹ là A-1 và A-3. A-1 khó đổi sau khi có nhiều file nhãn. A-3 quyết định ý nghĩa của năm số đo về phát hiện.

## 3. Phương án khác

Mục này nêu vì sao các cách khác không được chọn. Bảng 2 chỉ có các điểm có lựa chọn thật.

**Bảng 2 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| A-1 | Dùng message key của Message Index | S1 bỏ user plane và đánh số lại frame, nên người dán nhãn không thấy số đó trong Wireshark. Key cũng đổi khi luật của S1 đổi |
| A-3 | Chỉ ghép khi họ của signature giống nhau | Một biến thể ở case khác vẫn có thể cùng họ, ví dụ 1a và 11a. Nhầm lẫn đó phải hiện trong ma trận, không biến thành một lần sót và một lần thừa |
| A-3 | Đòi thời điểm đầu và cuối trùng nhau | Signature chỉ chứa phần lõi của procedure, nên đầu và cuối của instance thường nằm bên trong |
| A-4 | Chia cho mọi instance | Một instance thừa bị trừ hai lần, và số "Đúng biến thể" không còn nói về discriminator |

Theo Bảng 2, phương án ngang sức nhất là đòi cùng họ ở A-3. Cách đang chọn có một điểm yếu: nếu máy chỉ thấy một procedure con nằm trong một procedure lớn, procedure lớn được tính là "đã phủ" nhưng "sai biến thể".

## 4. Số đo đầu tiên trên trace thật của lab

Mục này nêu số đo của hai trace 3a, để thấy phép đo cho ra điều gì ở thời điểm này. Owner đã xác nhận các nhãn ngày 2026-12-29. Nhãn không mù và chỉ có hai trace, nên số chỉ có giá trị tham khảo. Bảng 3 lấy từ `make accuracy`.

**Bảng 3 - Số đo trên hai trace 3a**

| Số đo | Số đếm | Mức | Đọc thế nào |
|---|---|---|---|
| UE Context bị gộp; UE bị tách | 0/2; 0/2 | Đạt | Mỗi trace chỉ có một UE, nên phép đo này chưa khó |
| Message của UE bị sót | 0/143 | Báo cáo | Luật dán nhãn dùng riêng tshark cho cùng kết quả với S5 |
| Độ phủ của P1 | 2/5 | Chưa đạt | Hai lần 1a và một lần 1b chưa được nhận, vì `content/` mới có signature của 3a |
| Độ đúng; đúng biến thể; đúng outcome | 2/2 mỗi số | Đạt | Chỉ hai instance |
| Binding `anchor` đúng; bước có binding | 12/12; 12/12 | Đạt | Mọi bước 3a trên mạng lõi |

Theo Bảng 3, dòng chưa đạt duy nhất là độ phủ, và lý do đã biết. Nó sẽ đổi khi R1-16 thêm signature của case 1.

Ba dòng của Bảng G3-5 chưa đo được. Tỉ lệ xác nhận binding theo vị trí và số lần ghi đè cần audit event. Sai lệch giả cần deviation engine của R2. Báo cáo nêu tên cả ba dòng, để không ai nghĩ chúng đã đạt.

## 5. Hệ quả

- Trường mới và file mới: `test/golden/schemas/labels-1.json`, `labels.yaml` cạnh từng trace, và `test/golden/COVERAGE.md`.
- SAD cần một bản vá ở mục G.3.3. Cho tới khi có bản vá đó, tài liệu này là nơi định nghĩa bảy điểm. IMP không cần sửa.
- R1-10d, R1-11d và R1-12b dùng `--require` với nhóm của mình làm phép kiểm.
- Trace có nhiều điểm bắt, tức nhiều file, chưa dán nhãn được: `labels.yaml` nêu một file. Lược đồ cần một trường cho file khi có trace đầu tiên như vậy.
- Lệnh dừng với lỗi khi hai frame của file gốc có cùng thời điểm và một frame trong đó có message, vì khi đó không biết nhãn chỉ tới frame nào.

## 6. Lời văn cho bản vá SAD mục G.3.3

Mục này để sẵn lời văn cho SAD, để người làm bản SAD chung chỉ cần chép vào. Bảy điểm của Bảng 1 đã duyệt. Riêng lời văn dưới đây là bản nháp, và được duyệt cùng bản SAD chứa nó. Bảng 4 nêu ba chỗ sửa. Cách đọc: mỗi dòng là một chỗ trong `G03_Chien_luoc_kiem_thu.md`; lời văn đầy đủ nằm ở mục nhỏ cùng mã.

**Bảng 4 - Ba chỗ sửa trong mục G.3.3**

| Mã | Chỗ sửa | Cách sửa | Điểm của Bảng 1 |
|---|---|---|---|
| V-1 | Sau đoạn "Có một nguy cơ vòng lặp ở đây" | Thêm một đoạn | A-1, A-2 |
| V-2 | Bảng G3-5, sau dòng "Phần liên kết yếu" | Thêm hai dòng | A-6 |
| V-3 | Sau đoạn "Theo Bảng G3-5, hai số đo có mức đề xuất là 0" | Thêm bốn đoạn | A-3, A-4, A-5, A-7 |

Theo Bảng 4, không có định nghĩa hay mức nào đang có của Bảng G3-5 bị đổi. Bản vá chỉ thêm phần còn thiếu.

### V-1. Đoạn về file nhãn

> **File nhãn.** Nhãn của một trace nằm ở `labels.yaml`, cạnh trace, theo lược đồ `test/golden/schemas/labels-1.json`. Nhãn chỉ tới message bằng số frame của file gốc, như Wireshark hiện. Khi một frame có nhiều message, nhãn thêm vị trí của message, ví dụ `"669.2"`. File ghi ai dán nhãn, có làm mù hay không, và đã được xác nhận hay chưa. Nhãn chưa được xác nhận vẫn được dùng để đo, và báo cáo ghi `DRAFT` cạnh tên trace.

### V-2. Hai dòng thêm vào Bảng G3-5

Hai dòng này đếm message bị bỏ rơi và message bị gán thừa. Cách đọc giống Bảng G3-5, nên phần dưới giữ đúng bốn cột của nó.

**Bảng 5 - Hai dòng mới của Bảng G3-5**

| Nhóm | Số đo | Định nghĩa | Mức đề xuất |
|---|---|---|---|
| Tương quan | Message bị sót | Phần message của UE thật mà không thuộc UE Context nào | Báo cáo; không đặt ngưỡng |
| Tương quan | Message bị gán thừa | Phần message của node, không thuộc UE nào, mà nằm trong một UE Context | Báo cáo; không đặt ngưỡng |

Hai dòng của Bảng 5 không có ngưỡng, nên không làm một cổng nào trượt.

### V-3. Bốn đoạn về cách tính

> **Ghép procedure thật với instance.** Một instance ứng với một procedure thật khi hơn một nửa số message của instance là message của đúng UE đó, trong khoảng từ đầu tới cuối procedure. Mỗi bên được ghép tối đa một lần, và cặp trùng nhiều nhất được ghép trước. Biến thể không tham gia phép ghép, để một lần nhầm biến thể hiện trong ma trận nhầm lẫn.
>
> **Mẫu số.** Các số đo "Đúng biến thể" và "Đúng outcome" chia cho số instance đã ghép. Instance thừa đã bị trừ ở "Độ đúng", nên không bị trừ lần nữa.
>
> **Binding được tính.** Chỉ binding của instance có đúng biến thể được tính. Khi biến thể sai, mọi bước có nhãn bị tính là không có binding. Một binding đúng khi mọi message của nó nằm trong nhãn của bước.
>
> **Lệnh và cổng.** `make accuracy` chạy S1 tới S7 trên mọi trace có nhãn và in báo cáo. Bình thường lệnh chỉ báo cáo. Với `ARGS="--require <nhóm>"`, lệnh trượt khi một mức của nhóm đó không đạt hoặc chưa có dữ liệu.

Bản vá không thêm bảng hay hình mới vào SAD, nên các danh mục bảng và hình của SAD không đổi.
