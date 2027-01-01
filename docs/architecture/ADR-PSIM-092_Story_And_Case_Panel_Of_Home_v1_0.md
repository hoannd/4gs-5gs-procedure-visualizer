# ADR-PSIM-092 Hoạt cảnh của story và bảng của case

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-092 |
| Version | 1.0 |
| Status | Approved |
| Date | 2027-01-01 |
| Work package | R1-20b (`PSIM-160`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả tám điểm, 30 tên và câu về RRC_INACTIVE ngày 2027-01-01 |
| Bản vá của SAD | Văn bản ở Bảng 5; gom vào bản SAD kế tiếp, không sửa SAD ở pull request này |
| Nguồn | SAD-PSIM-001 bản 1.27, mục D.2.3 đến D.2.5, E.1.2, E.1.5, E.2.3, E.2.4, Bảng A5-2 và A5-3; ADR-PSIM-089; ADR-PSIM-090 |

## 1. Bối cảnh

R1-20b thêm hai thứ vào màn hình Home: câu chuyện chạy từng chặng trên bản đồ, và bảng của case để mở một biến thể. SAD nêu phần lớn hành vi. Khi viết mã, tôi gặp tám điểm mà SAD để ngỏ, hoặc nói khác điều nên làm. Tài liệu này ghi tám điểm đó. Owner đã duyệt cả tám điểm ngày 2027-01-01.

Cách tìm ra: tôi cho câu chuyện chạy hết mười tám chặng ở hai thế hệ trên nội dung thật. Tôi xem trang ở cửa sổ rộng 1366, 390 và 320 pixel, có và không có chuyển động.

Hình 1 vẽ điều xảy ra khi người xem bấm "Tới". Cách đọc: thời gian đi từ trên xuống; các mã ST là điểm ở Bảng 1.

```mermaid
sequenceDiagram
    participant U as Người xem
    participant A as Địa chỉ
    participant P as Bảng của case
    participant M as Bản đồ
    U->>A: bấm Tới, địa chỉ có case và story (ST-1)
    A->>P: hiện đủ chữ ngay lập tức (ST-2)
    A->>M: tô sáng hotspot, 0,3 giây
    M->>M: UE đi theo đường của case, 0,9 giây
    M->>M: trạng thái đi qua, nếu có, 0,7 giây (ST-3)
    M->>M: trạng thái, đường nối và vùng sau case
```

**Hình 1 - Một chặng của câu chuyện**

Theo Hình 1, chặng dài nhất là case 9, và nó đổi xong sau 1,9 giây. Khi hệ điều hành báo người dùng muốn giảm chuyển động, bản đồ nhảy thẳng tới dòng cuối.

## 2. Quyết định

Bảng 1 nêu tám điểm. Cách đọc: cột "SAD nói" là ý của bản 1.27; cột "Mã đang làm" là điều đã duyệt; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Tám điểm đã duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| ST-1 | Bảng E1-2 có tham số `story`, không nêu nghĩa | `story` là số của chặng vừa kể xong, từ 1 đến 18. Chỉ có `case` thì UE ở trước case đó | Vừa: link cũ mang số chặng |
| ST-2 | Hình E2-2: bảng mở sau hoạt cảnh | Bảng đổi chữ ngay khi bấm, và hoạt cảnh chạy cùng lúc. Nút lui, tải lại trang và nút quay lại của trình duyệt không chạy hoạt cảnh | Dễ |
| ST-3 | Bảng E2-3: ở case 5, UE sáng lên connected trong chốc lát | Lệnh build tính trạng thái đi qua từ các bước loại `state`, rồi ghi vào chỉ mục, trường `states_between`. Hiện chỉ case 5 và 9 có | Vừa: thêm trường ở lược đồ |
| ST-4 | Mục E.2.4: đủ 53 biến thể, dòng chưa có nội dung ghi "đang soạn" | `story.yaml` có danh sách `planned` với 30 mã và tên. Lệnh build báo lỗi khi một mã trong danh sách đã có file | Dễ |
| ST-5 | Bảng D2-6: năm cách thể hiện RRC_INACTIVE | Làm nhóm riêng trong bảng của case, khai ở `branches` của `story.yaml`. Dấu ở hotspot, vùng RNA và nút xem nhánh chờ tới khi có nội dung | Dễ |
| ST-6 | Không nói chỗ của bảng trống ra sao khi chưa chọn case | Chỗ đó có danh sách mười một case. Danh sách dài dưới bản đồ được bỏ | Dễ |
| ST-7 | Bảng của case nêu trạng thái trước và sau | Một bảng nhỏ nêu bốn điều trước và sau: chỗ của UE, trạng thái, node đang nối tới, vùng đã đăng ký. Chặng nối chỉ hiện lời nối, và không tô sáng hotspot | Dễ |
| ST-8 | Biến thể của story được chọn sẵn; Escape trả tiêu điểm về hotspot | Mở case bằng một link thì tiêu điểm vào dòng đầu, nên Enter mở được ngay. Bấm "Tới" thì tiêu điểm ở lại nút đó | Dễ |

Theo Bảng 1, chỉ ST-2 làm khác chữ của SAD. ST-3, ST-4 và ST-5 thêm trường tuỳ chọn vào lược đồ, nên file cũ vẫn hợp lệ.

**ST-7.** SAD đòi hoạt cảnh không chứa điều gì mà bảng không có ở dạng chữ. Hoạt cảnh diễn cả chỗ của UE, đường nối và vùng, nên bảng phải nêu đủ các điều đó. Chặng nối dùng lại case 3 hoặc 4, nhưng diễn ở chỗ UE đang đứng. Lời kể của case và hotspot của nó nói về trạm 1, nên hiện chúng ở chặng nối sẽ sai chỗ.

**ST-8.** Câu chuyện của 5GS ở case 11 chạy cả 5g/1b. Vì vậy bảng của case 11 có dòng 5g/1b ngay sau 5g/11a, và 5g/1b có mặt ở hai bảng.

## 3. Tên của 30 biến thể đang soạn

Mục này chi tiết hoá ST-4. Người xem đọc các tên này, nên Owner đã duyệt chúng như nội dung. Bảng 2 nêu tên, theo tình huống ở Bảng A5-2 và A5-3. Cách đọc: mỗi dòng là một mã; dấu "—" nghĩa là thế hệ đó không có biến thể này.

**Bảng 2 - Tên của các biến thể đang soạn**

| Mã | 4G | 5GS |
|---|---|---|
| 1c | Attach bằng GUTI cũ, MME phải hỏi lại IMSI | Registration bằng 5G-GUTI cũ, AMF phải hỏi lại SUCI |
| 1d | Attach bằng GUTI cũ, MME còn nhớ UE | Registration bằng 5G-GUTI cũ, AMF còn nhớ UE |
| 2b | Detach do MME khởi tạo, có báo UE | Deregistration do AMF khởi tạo, có báo UE |
| 2c | Detach do MME khởi tạo, không báo được UE | Deregistration do AMF khởi tạo, không báo được UE |
| 2d | Detach do HSS khởi tạo | Deregistration do UDM khởi tạo |
| 3b | S1 Release do MME khởi tạo | AN Release do AMF khởi tạo |
| 3c | — | gNB chuyển UE sang RRC_INACTIVE |
| 4b | Service Request do mạng khởi tạo, có Paging | Service Request do mạng khởi tạo, có Paging |
| 4c | — | UE ở RRC_INACTIVE nối lại, để gửi dữ liệu |
| 4d | — | Mạng gọi UE ở RRC_INACTIVE nối lại |
| 5b | Periodic TAU, khi UE có dữ liệu chờ gửi | Periodic Registration Update, khi UE có dữ liệu chờ gửi |
| 6b | Handover qua X2, không kèm TAU | Handover qua Xn, không kèm Registration |
| 7b | — | UE ở RRC_INACTIVE đổi cell, có RNA Update |
| 8b | Handover qua X2, kèm TAU | Handover qua Xn, kèm Registration |
| 10b | Rời vùng phủ khi UE đang idle | Rời vùng phủ khi UE đang idle |
| 10c | Mất sóng, trước khi mạng kịp báo UE | Mất sóng, trước khi mạng kịp báo UE |
| 11b | Attach ở MME mới, không lấy được context cũ | Registration ở AMF mới, không lấy được context cũ |

Theo Bảng 2, 4G còn 13 biến thể và 5GS còn 17. Cộng với 23 biến thể đã có, tổng là 53. Khi một biến thể có file, tên thật nằm ở file đó, và dòng ở danh sách này phải được bỏ.

Nhóm RRC_INACTIVE có một câu giải thích trong `branches`: "RRC_INACTIVE chỉ có ở 5GS: gNB giữ UE ở trạng thái tiết kiệm pin, còn mạng lõi vẫn coi UE là connected. Nhánh này là phần mở rộng, không thuộc câu chuyện mười một case. Trace của mạng lõi thấy rất ít về nó."

## 4. Phương án khác

Bảng 3 so các điểm có lựa chọn thật. Cách đọc: cột cuối nêu lý do không chọn phương án đó.

**Bảng 3 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| ST-1 | Chỉ dùng `case` | Case 3 có mặt ở bốn chặng, nên địa chỉ không nói được UE đang ở trạm nào |
| ST-2 | Mở bảng sau hoạt cảnh, đúng Hình E2-2 | Bảng cũ còn đứng cạnh một bản đồ đang diễn case mới; trình đọc màn hình phải chờ tới hai giây |
| ST-3 | Mã của web biết sẵn case 5 và 9 đi qua connected | Nội dung khi đó nằm trong mã; biến thể mới phải sửa web |
| ST-4 | Ghi 30 tên trong mã của web | Tên có tên giao thức, mà các tên đó chỉ được nằm trong `content/` |
| ST-6 | Bản đồ rộng hết trang khi chưa chọn case | Lần bấm đầu tiên làm bản đồ co lại ngay dưới con trỏ |

Theo Bảng 3, ST-2 là lựa chọn sát nhất. Owner đã chọn cách của mã, nên SAD sửa theo.

## 5. Hệ quả

Mục này nêu việc để lại và văn bản vá. Bảng 4 nêu ảnh hưởng tới các work package khác. Cách đọc: mỗi dòng là một việc phải nhớ khi work package đó chạy.

**Bảng 4 - Ảnh hưởng tới work package khác**

| Work package | Ảnh hưởng |
|---|---|
| Mọi biến thể P2 và P3 | Bỏ dòng của biến thể ở `planned`; lệnh build nhắc khi quên |
| 3c, 4c, 4d, 7b | Thêm phần còn lại của Bảng D2-6, và câu báo khi đổi sang 4G ở mục E.2.2 |
| 6b, 8b | Hiện đường X2 và Xn, như ADR-PSIM-090 đã nêu |
| R1-22b | Kiểm tiếp cận cho bảng của case, trên cả Firefox |

Theo Bảng 4, không việc nào đang chạy bị chặn.

Bảng 5 nêu văn bản vá. Cách đọc: mỗi dòng là một chỗ của SAD 1.27.

**Bảng 5 - Văn bản vá của SAD**

| Mã | Chỗ | Việc sửa |
|---|---|---|
| ST-1 | E01, sau Bảng E1-2 | Thêm nghĩa của `case` và `story` |
| ST-2 | E01, Hình E2-2 | Chuyển hai dòng của "Bảng của case" lên trước các dòng của bản đồ; thêm câu về nút lui và tải lại trang |
| ST-3 | E01, sau Bảng E2-3; Z02, `IndexedVariant` | Thêm trường `states_between` |
| ST-4 | E01, mục E.2.4; Z02, mục Z.2.10, `story_yaml` | Thêm danh sách `planned` và luật của lệnh build |
| ST-5 | D02, Bảng D2-6; Z02, mục Z.2.10, `story_yaml` | Thêm `branches`; ghi phần nào chờ nội dung |
| ST-6 | E01, Bảng E2-1, dòng "Bảng của case" | Thêm: khi chưa chọn case, chỗ này có danh sách mười một case |
| ST-7 | E01, mục E.2.3 và E.2.4 | Thêm bốn dòng trước và sau; thêm luật của chặng nối |
| ST-8 | E01, mục E.2.4, đoạn về bàn phím | Thêm chỗ của tiêu điểm khi mở case và khi bấm "Tới" |

Theo Bảng 5, bản vá chạm E01, D02 và Z02. API không đổi.
