# ADR-PSIM-082 Nội dung của case 8

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-082 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-31 |
| Work package | R1-16f (`PSIM-141`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả bốn điểm ngày 2026-12-31 |
| Bản vá của SAD | Văn bản ở Bảng 5; gom vào bản SAD kế tiếp, không sửa SAD ở pull request này |
| Nguồn | SAD-PSIM-001 bản 1.25, mục C.7.4, D.1.1, D.3.9, D.4.9 và Z.3; ADR-PSIM-046; ADR-PSIM-074; ADR-PSIM-077 |

## 1. Bối cảnh

R1-16f viết nội dung của 4g/8a và 5g/8a. UE đang có dữ liệu được chuyển sang một trạm ở vùng mà nó chưa đăng ký. Vì vậy, sau handover, UE còn phải báo vùng mới. Phần handover chép từ 6a; phần báo vùng là một màn hình mới. Khi viết, có bốn điểm mà SAD để ngỏ, hoặc khác với cách làm đã duyệt ở các case trước. Tài liệu này ghi bốn điểm đó, cách nội dung đang làm, và lý do. Owner đã duyệt cả bốn điểm ngày 2026-12-31.

Cách tìm ra: mỗi bước mới được so với clause đang mở trong kho spec, rồi với message của trace lab. Sau đó pipeline chạy trên mọi trace golden. Clause và phiên bản của từng bước nằm ở `verification.yaml`, cạnh file biến thể.

## 2. Quyết định

Bảng 1 nêu bốn điểm. Cách đọc: cột "SAD nói" lấy từ bản 1.25; cột "Đang làm" là cách trong pull request này; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Bốn điểm Owner đã duyệt**

| Mã | SAD nói | Đang làm | Đổi về sau |
|---|---|---|---|
| K-1 | Mục D.3.9: màn hình `tau` có lifeline `sgw` | Không có lifeline `sgw`, vì không bước nào dùng nó | Dễ |
| K-2 | Bảng D4-20, s3: request và response của PCF chung một dòng "x2" | Tách thành `s3` và `s3a` | Dễ |
| K-3 | Mục D.3.9 và D.4.9: các bước chép từ 6a không đổi | Phần khớp message không đổi; lời đổi ở hai chỗ: vùng của cell mới, và tên biến thể 8b | Dễ |
| K-4 | Màn hình báo vùng đứng sau việc dọn trạm nguồn | Giữ thứ tự này; lời của bước request nói nó có thể đến trước lệnh dọn | Dễ |

Theo Bảng 1, cả bốn điểm chỉ chạm cách trình bày. Không điểm nào đổi mã của pipeline.

Hình 1 vẽ thứ tự của K-4. Cách đọc: đi từ trái sang phải theo thời gian; nét liền là thứ tự trên màn hình và trong trace lab; nét đứt là thứ tự của spec.

```mermaid
flowchart LR
    HN["UE đã tới trạm đích"] --> SW["Mạng lõi đổi đường dữ liệu"]
    SW --> RL["Dọn trạm nguồn khi timer hết hạn"]
    RL --> UP["UE báo vùng mới"]
    SW -.->|"Spec cho phép sớm hơn"| UP
    UP --> CN["UE vẫn connected"]
```

**Hình 1 - Lúc UE báo vùng mới trong case 8**

Theo Hình 1, hai việc cuối không chờ nhau: mạng dọn trạm nguồn theo timer của nó, còn UE báo vùng ngay khi thấy vùng mới.

**K-1.** Cùng cách với U-4 của ADR-PSIM-074. MME và S-GW không đổi, và đường dữ liệu đã được đổi trong phần handover.

**K-2.** Cùng cách với H-2 của ADR-PSIM-077, và với s6, `s6a` của 5g/9a.

**K-3.** Phép kiểm nội dung so loại, giao diện và phần khớp message của hai bước nối bằng `same_as`, không so lời. Nếu giữ nguyên lời, 8a sẽ nói UE không phải báo vùng, tức là nói sai.

**K-4.** TS 23.401 V19.6.0, clause 5.5.1.2.2, đặt việc báo vùng ở bước 18, và việc dọn eNB nguồn ở bước 19. TS 23.502 V19.10.0, clause 4.9.1.3.3, đặt chúng ở bước 12 và 14a. Trong cả hai trace lab, việc dọn xảy ra trước. Vẽ thành một màn hình riêng ở cuối giữ được trọn các màn hình của 6a.

## 3. Kết quả trên trace lab

Bảng 2 nêu kết quả của S6 và S7. Cách đọc: "Không quan sát được" là các bước trên Uu; điểm là điểm tin cậy của S6, cao nhất là 1.

**Bảng 2 - Kết quả của S6 và S7 trên trace lab, theo số bước loại message**

| Biến thể | Bước message | Có gói | Không quan sát được | Không tìm thấy | Điểm |
|---|---|---|---|---|---|
| 4g/8a | 22 | 18 | 3 | 1, là `tau/s4` | 1,0 |
| 5g/8a | 30 | 19 | 3 | 8, là sáu bước như ở 5g/6a, và `registration/s3`, `s3a` | 1,0 |

Theo Bảng 2, S6 gọi đúng tên cả hai, và mọi bước bắt buộc và quan sát được đều có gói. Chín bước không tìm thấy đều là tuỳ chọn. MME của lab giữ số tạm cũ nên không có TAU Complete, và PCF của lab không yêu cầu được báo vị trí. Các biến thể cũ chỉ đổi mã instance. Kết quả đến từ `make test-golden` trên một bản sao của repo, ngày 2026-12-31.

Ba điều cần nhớ khi đọc trace:

- Khoảng cách giữa hai phần là 6,2 giây ở 4G và 5,0 giây ở 5GS, trong giới hạn 10 giây của SAD.
- Message Registration Request của `lab/5g/8a` do bản vá của PSIM cho PacketRusher tạo ra. AMF của Open5GS trả lời thật. Với cùng loại message, mẫu tốt hơn là `lab/5g/9a`.
- S6 ghi phần báo vùng thành một instance con mang tên 5b, vì họ của nó chỉ có biến thể đơn đó. Instance cha là 8a. 5a và 9a cũng vậy.

**Một giới hạn có sẵn, chưa sửa.** S6 và S7 chỉ tìm thêm 1 giây sau message kết thúc. Giả sử UE báo vùng ngay, và mạng chờ lâu hơn 1 giây rồi mới dọn trạm nguồn. Khi đó hai bước dọn sẽ là NO_PACKET, và người làm phải gán tay. 6a cũng bị. Tôi biết điều này khi đọc mã, chưa thử trên trace, vì trace lab không có tình huống đó. Nên xem lại khi có trace thật, ở R1-24a.

## 4. Điều chỉnh so với dự đoán của ADR-PSIM-077

ADR-PSIM-077 dự đoán bước NAS của 8a cần `through`. Điều đó không cần: màn hình báo vùng chỉ có trạm đích, nên lệnh build tự biết message đi qua trạm nào.

Trong story, case 8 hiện đứng ngay sau case 6. R1-16g thêm case 7 và hai chặng nối của nó vào giữa, theo Bảng D2-7.

## 5. Phương án khác

Bảng 3 so các phương án của những điểm có lựa chọn thật.

**Bảng 3 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| K-3 | Viết lời chung cho cả 6a và 8a | Lời dài hơn, và người xem 8a không thấy ngay điểm chính của nó |
| K-4 | Đặt việc báo vùng trước việc dọn trạm nguồn | Phải cắt đôi màn hình của 6a, và khác thứ tự của cả hai trace lab |

Theo Bảng 3, cả hai phương án làm mất lợi ích chính của case 8: người xem nhận ra phần đã biết, rồi chỉ học phần mới.

## 6. Hệ quả

Bảng 4 nêu ảnh hưởng tới các work package khác.

**Bảng 4 - Ảnh hưởng tới work package khác**

| Work package | Ảnh hưởng |
|---|---|
| R1-16g, nội dung 7a và 10a | Cùng sửa `story.yaml`; pull request merge sau phải ghi lại golden, vì mã instance đổi |
| R1-17c, nhãn của các case còn lại | Có thêm 4g/8a và 5g/8a để dán nhãn |
| R1-24a, trace thật đầu tiên | Xem lại giới hạn 1 giây ở Mục 3 |

Theo Bảng 4, không việc nào đang chạy bị chặn.

## 7. Bản vá của SAD

Bảng 5 nêu văn bản vá. Cách đọc: mỗi dòng là một chỗ của SAD 1.25.

**Bảng 5 - Văn bản vá của SAD**

| Điểm | Chỗ | Việc sửa |
|---|---|---|
| K-1 | Mục D.3.9 | Bỏ `sgw` khỏi danh sách lifeline của màn hình `tau` |
| K-2 | Bảng D4-20 | Tách s3 thành `s3` và `s3a` |
| K-3 | Mục D.3.9 và D.4.9 | Ghi: phần khớp message không đổi; lời về vùng và về biến thể b được viết lại |
| K-4 | Mục D.3.9 và D.4.9 | Thêm: request có thể đến trước lệnh dọn trạm nguồn |

Theo Bảng 5, không dòng nào đổi lược đồ hoặc API.
