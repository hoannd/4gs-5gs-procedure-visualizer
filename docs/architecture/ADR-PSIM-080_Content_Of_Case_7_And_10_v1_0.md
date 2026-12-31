# ADR-PSIM-080 Nội dung của case 7 và case 10

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-080 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-31 |
| Work package | R1-16g (`PSIM-142`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả bảy điểm ngày 2026-12-31 |
| Bản vá của SAD | Văn bản ở Bảng 5; gom vào bản SAD kế tiếp, không sửa SAD ở pull request này |
| Nguồn | SAD-PSIM-001 bản 1.25, mục C.7.3, C.7.6, D.3.8, D.3.11, D.4.8, D.4.11, Z.2 và Z.3; ADR-PSIM-069; ADR-PSIM-074 |

## 1. Bối cảnh

R1-16g viết nội dung của 4g/7a, 5g/7a, 4g/10a và 5g/10a. Hai case này ở hai đầu của thang đo. Ở case 7, UE đổi cell mà mạng lõi không nhận gì. Ở case 10, mạng chủ động cho UE rời mạng, nên có nhiều message. Khi viết, có bảy điểm mà SAD để ngỏ, hoặc SAD, spec và trace lab nói khác nhau. Tài liệu này ghi bảy điểm đó, cách nội dung đang làm, và lý do. Owner đã duyệt cả bảy điểm ngày 2026-12-31.

Cách tìm ra: mỗi bước được so với clause đang mở trong kho spec. Hai biến thể 10a còn được so với message của trace lab, rồi pipeline chạy trên hai trace đó. Clause và phiên bản của từng bước nằm ở `verification.yaml`, cạnh file biến thể.

## 2. Quyết định

Bảng 1 nêu bảy điểm. Cách đọc: cột "SAD nói" lấy từ bản 1.25; cột "Nội dung đang làm" là cách Owner đã duyệt; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Bảy điểm Owner đã duyệt**

| Mã | SAD nói | Nội dung đang làm | Đổi về sau |
|---|---|---|---|
| L-1 | Mục C.7.3: 7a không có signature. Nhưng lược đồ ở Z.2 bắt buộc có trường này | Trường `signature` thành tuỳ chọn. Lệnh build báo lỗi khi biến thể có bước quan sát được mà thiếu signature | Dễ |
| L-2 | Mục C.7.3: 10a và 2b luôn hoà điểm, và người chọn | 10a đứng trước 2b trong file signature, nên S6 đề xuất 10a. 2b vẫn ở danh sách lựa chọn khác | Dễ |
| L-3 | Bảng D3-23: mạng thấy tín hiệu yếu dần nên cho UE rời mạng | Thêm step `s0`. Lời của nó nói MME hoặc AMF quyết định, ví dụ theo lệnh của người vận hành, và không đo được sóng | Dễ |
| L-4 | Bảng D3-23 và D4-23: UE trả lời sau khi mạng xoá phiên | 4G giữ thứ tự này, ở `s9`. 5GS vẽ câu trả lời ngay sau request, ở `s1a` | Dễ |
| L-5 | Bảng D3-19: 7a có lifeline `target_enb` | Một lifeline `enb` hoặc `gnb`, là cell mới, như ở 9a | Dễ |
| L-6 | Bảng D3-19 có năm bước | Thêm ghi chú `s4a`: mạng lõi không biết UE đã đổi cell, nên phải gọi UE ở nhiều cell | Dễ |
| L-7 | Mỗi message có một Spec Entry | `s3` của 7a, là SIB1, chưa có Spec Entry. Tab Spec của bước này nói rõ điều đó | Dễ |

Theo Bảng 1, L-3 và L-4 là hai điểm mà người xem thấy khác với SAD. L-1 và L-2 chỉ đổi lược đồ và cách nhận diện.

Hình 1 vẽ hai điểm về nhận diện, là L-1 và L-2. Cách đọc: đi từ trên xuống; mỗi ô thoi là một câu hỏi mà pipeline trả lời.

```mermaid
flowchart TD
    TR["Trace của một UE"] --> Q1{"Có message nào tới mạng lõi không?"}
    Q1 -->|"Không"| N7["Không có instance: 7a chỉ gắn được bằng tay"]
    Q1 -->|"Có"| Q2{"Mạng gửi request rời mạng trước không?"}
    Q2 -->|"Không"| OT["Biến thể khác"]
    Q2 -->|"Có"| TI["10a và 2b hoà điểm"]
    TI --> PR["Đề xuất 10a, giữ 2b để người chọn"]
```

**Hình 1 - Cách pipeline xử lý 7a và 10a**

Theo Hình 1, không có trace nào phân biệt được 10a với 2b, và không có trace nào chứng minh 7a. Đó là tính chất của hai case, không phải lỗi.

**L-1.** Luật mới giữ an toàn cho các biến thể khác: quên signature vẫn là lỗi. Mục C.7.6 cho phép gắn tay một trace vào 7a. Việc đó chạy được: mọi bước ở trạng thái `NO_PACKET`.

**L-2.** S6 chọn biến thể đứng trước khi hai điểm bằng nhau. 10a thuộc P1 và có mặt trong story; 2b chưa có nội dung. Khi 2b được viết, Owner có thể đổi thứ tự.

**L-3.** TS 23.401 V19.6.0, clause 5.3.8.3, và TS 23.502 V19.10.0, clause 4.2.2.3.3, cho mạng tự quyết định, và nêu người vận hành làm ví dụ. Hai clause không nêu sóng yếu. MME và AMF cũng không nhận kết quả đo sóng. Story vẫn đúng như SAD: UE đang ra khỏi vùng phủ.

**L-4.** Cả hai clause cho UE trả lời vào bất cứ lúc nào sau request, nên cả hai vị trí đều đúng. S7 gán message theo thứ tự đã vẽ, và hai trace lab có hai thứ tự khác nhau. Một mạng khác có thể trả lời ở chỗ khác; khi đó bước này có thể không được gán. R1-24a dùng trace thật sẽ cho biết điều đó có hay xảy ra không.

**L-7.** Bộ sinh Spec Entry đọc được SIB1, nhưng cây IE của nó lệch với tshark ở hàng trăm chỗ, và mỗi chỗ cần một lý do viết tay. Bước này không bao giờ có gói, nên lợi ích nhỏ.

## 3. Kết quả trên trace lab

Bảng 2 nêu kết quả của 10a. Cách đọc: cột "Không quan sát được" là bước trên Uu; điểm là điểm tin cậy của S6, cao nhất là 1. 7a không có trong bảng, vì nó không có trace.

**Bảng 2 - Kết quả của S6 và S7 trên trace lab, theo số bước loại message**

| Biến thể | Bước message | Có gói | Không quan sát được | Không tìm thấy | Điểm |
|---|---|---|---|---|---|
| 4g/10a | 11 | 10 | 1 | 0 | 0,69 |
| 5g/10a | 17 | 16 | 1 | 0 | 0,85 |

Theo Bảng 2, mọi bước quan sát được đều có gói, và S6 đề xuất đúng 10a. Điểm thấp hơn 1 có hai lý do. Thứ nhất, 10a và 2b hoà nhau, nên điểm phân loại là 0,5. Thứ hai, MME của lab gửi Delete Session Request một frame trước Detach Request. S6 bắt đầu đếm từ Detach Request, nên điểm đầy đủ của 4G là 0,6. S7 vẫn tìm ra message đó.

Kết quả đến từ `make test-golden` trên một bản sao của repo, ngày 2026-12-31. Owner đã cho phép ghi golden ở pull request của R1-16g, và chỉ ở đó.

## 4. Điểm cần nhớ cho các work package sau

Hai điểm sau không chặn R1-16g, nhưng ảnh hưởng tới việc kế tiếp:

- **Case 11 dùng số tạm cũ.** Khi loại là "re-attach not required" và không có cause, UE xoá GUTI hoặc 5G-GUTI (TS 24.301 V19.8.0 và TS 24.501 V19.9.0, clause 5.5.2.3.4, mục b). Trace lab 4G có đúng loại này. SAD cho 11a bắt đầu bằng số tạm cũ. Vì vậy R1-16h phải chọn: 11a dùng IMSI hoặc SUCI, hoặc 10a dùng loại "re-attach required". Nội dung của 10a không cố định loại nào.
- **Câu trên màn hình của 7a.** Web hiện "Biến thể này chưa có trace". Với 7a, câu đúng là không bao giờ có trace. Tôi đề xuất sửa câu này ở R1-19b, là work package về các câu lý do.

Cả hai điểm cần được đọc lại khi mở R1-16h và R1-19b.

## 5. Phương án khác

Bảng 3 so các phương án của những điểm có lựa chọn thật.

**Bảng 3 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| L-1 | Viết một signature không bao giờ khớp cho 7a | Trái với mục C.7.3, và làm người đọc tưởng có thể nhận diện |
| L-2 | Để 2b đứng trước | S6 đề xuất một biến thể chưa có nội dung |
| L-3 | Giữ lời của SAD | Dạy sai: MME và AMF không đo sóng |
| L-4 | Vẽ câu trả lời ở cùng một chỗ cho hai thế hệ | Một trong hai trace lab mất một bước |
| L-6 | Chỉ giữ năm bước | Người xem không thấy vì sao danh sách vùng dài lại có giá |

Theo Bảng 3, chỉ L-4 còn một câu hỏi mở. Câu trả lời cần trace của mạng khác.

## 6. Hệ quả

Bốn biến thể đi vào bản phát hành, và Bảng 5 được đưa vào bản SAD kế tiếp. Bảng 4 nêu ảnh hưởng tới các work package sau.

**Bảng 4 - Ảnh hưởng tới work package khác**

| Work package | Ảnh hưởng |
|---|---|
| R1-16h, nội dung 11a | Chọn số tạm cũ hay định danh khác, theo Mục 4 |
| R1-16i, story | Đã có case 7 và 10, và một chặng nối: UE có dữ liệu trước case 10 |
| R1-19b, câu lý do | Thêm câu riêng cho biến thể không bao giờ có trace |
| R1-24a, trace thật | Kiểm vị trí của câu trả lời, theo L-4 |
| R2-04, outcome timeout | Thêm T3422 vào họ `4g/detach`. T3522 của 5GS đã có |

Theo Bảng 4, không việc nào đang chạy bị chặn. Kho spec có thêm TS 36.304 và TS 38.304, là nguồn của việc chọn lại cell.

## 7. Bản vá của SAD

Bảng 5 nêu văn bản vá. Cách đọc: mỗi dòng là một chỗ của SAD 1.25.

**Bảng 5 - Văn bản vá đã được duyệt**

| Điểm | Chỗ | Việc sửa |
|---|---|---|
| L-1 | Mục Z.2, lược đồ của Scenario Pack | Bỏ `signature` khỏi `required`. Thêm: chỉ vắng khi không bước nào quan sát được |
| L-2 | Mục C.7.3, đoạn về 2b và 10a | Thêm: biến thể đứng trước trong file là đề xuất |
| L-3 | Bảng D3-23 và D4-23, dòng 10a | Mạng quyết định, ví dụ theo lệnh của người vận hành. Bỏ ý mạng thấy tín hiệu yếu |
| L-4 | Bảng D4-23, dòng 10a | Deregistration Accept ở ngay sau Request |
| L-5, L-6 | Bảng D3-19 và mục D.4.8 | Lifeline là `enb` hoặc `gnb`; thêm `s4a` |
| L-7 | Bảng D3-19, s3 | Ghi: chưa có Spec Entry |

Theo Bảng 5, chỉ L-1 đổi lược đồ, và nó chỉ nới một luật. Dữ liệu đã có vẫn hợp lệ. API không đổi.
