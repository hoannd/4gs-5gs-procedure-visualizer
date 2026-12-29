# TST-PSIM-005 Báo cáo đọc trace lab của R1

| Trường | Giá trị |
|---|---|
| Document ID | TST-PSIM-005 |
| Version | 0.1 |
| Status | Draft |
| Date | 2026-12-29 |
| Work package | R1-02a (`PSIM-81`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan) |

## 1. Tóm tắt

R1 cần trace cho mọi biến thể cơ bản, không chỉ 3a. Báo cáo này nêu mười một trace mới của R1-02a: chín trace, mỗi trace một biến thể, và hai trace dài, mỗi trace một UE đi qua nhiều biến thể. Người đọc sẽ biết trace được tạo ra thế nào, chỗ nào lab làm khác SAD, và cần xác nhận điều gì.

Bảng 1 liệt kê mười một trace. Cách đọc: cột "Message" đếm các dòng trong bảng kiểm, và cột "Frame" là khoảng frame có các message đó.

**Bảng 1 - Mười một trace của R1-02a**

| Thư mục trong `test/golden/` | Độ lớn | Số frame | Biến thể | Message | Frame |
|---|---|---|---|---|---|
@TABLE@

Theo Bảng 1, mọi file nhỏ hơn 5 MB nên nằm thẳng trong Git. **Mười một bảng kiểm đang ở trạng thái `draft`.** Owner cần đọc trace và xác nhận chúng, theo Mục 5.

## 2. Cách bắt

Mục này nêu trace được tạo ra thế nào, để người đọc biết nó đáng tin tới đâu.

Lab chạy trên máy cloud, trong User-Mode Linux, như ở TST-PSIM-002. Biến `LAB_SCENARIO` chọn việc UE làm. Một ví dụ là `LAB_SCENARIO=5a lab/cloud/run_uml.sh 4g <thư mục>`. Hình 1 vẽ chuỗi việc của hai trace dài. Cách đọc: đi từ trái sang phải; mỗi ô là một biến thể.

```mermaid
flowchart LR
    A["1a, và 1b ở 5GS: vào mạng"] --> B["3a: về idle"]
    B --> C["4a: UE có dữ liệu"]
    C --> D["3a: về idle lần hai"]
    D --> E["5a: cập nhật định kỳ"]
    E --> F["4a: UE có dữ liệu lần hai"]
    F --> G["2a: rời mạng"]
```

**Hình 1 - Chuỗi biến thể của trace dài**

Theo Hình 1, trace dài có 3a và 4a hai lần. Vì vậy nó kiểm được việc stage Detect tách hai lần của cùng một biến thể. Trace một biến thể thì dừng ngay sau biến thể đó, và vẫn có phần đứng trước, vì việc bắt gói bắt đầu trước khi mạng lõi khởi động.

Bảng 2 nêu những chỗ lab được sửa hoặc đặt khác mặc định để có các biến thể này. Cách đọc: cột "Lý do" nêu điều không làm được nếu giữ mặc định.

**Bảng 2 - Chỗ lab khác mặc định**

| Chỗ sửa | Lý do | Ảnh hưởng tới trace |
|---|---|---|
| srsUE có thêm Tracking Area Update, ở `lab/images/srsran-4g/tracking-area-update.patch` | Bản gốc không có procedure này, nên không làm được `4g/5a` | Request do mã của PSIM tạo ra; phần trả lời là của Open5GS |
| srsUE đọc đúng số TAI trong TAI list | Bản gốc đọc thiếu một TAI, nên UE tưởng mình ở ngoài vùng | Không có message thừa |
| srsENB giữ message NAS đến ngay trước lệnh giải phóng | Bản gốc xoá nó, nên UE không nhận được Tracking Area Update Accept và không nối lại được | Không có ở giao diện S1 |
| T3412 là 2 giây theo giờ của sóng giả lập; T3512 là 30 giây | Mặc định của lab là 9 phút | Timer trong Accept có giá trị ngắn |
| UE của 5GS không khai phiên mặc định ở 1a và 1b | Để 1a tách khỏi 1b, theo Bảng Z4-7 của SAD | Trace `5g/1a` không có PDU session |
| gNB xin giải phóng ở cuối `5g/5a` | UERANSIM luôn đặt cờ xin giữ kết nối, nên AMF không tự giải phóng | Có thêm UE Context Release Request trước bước s9 |

Theo Bảng 2, chỗ cần nhớ nhất là dòng đầu: message Tracking Area Update Request của 4G không đến từ một sản phẩm có sẵn. Tôi đã so nội dung của nó bằng hai bộ giải mã, và MME chấp nhận nó. Nó đủ để kiểm việc nhận diện, và không đủ để làm mẫu về hành vi của máy thật.

Tóm lại, thứ tự và nội dung message đáng tin. Thời gian giữa các message của trace 4G thì không, vì sóng giả lập chậm hơn thời gian thật khoảng 50 lần.

## 3. Chỗ lab đi khác thứ tự của SAD

Mục này nêu các bước mà lab làm theo thứ tự khác với bảng bước ở chương D.3 và D.4 của SAD. Người viết nội dung của R1-16 cần biết chúng, vì popup sẽ gắn message theo trace.

Bảng 3 liệt kê từng chỗ. Cách đọc: cột "Trong trace" nêu thứ tự theo số frame.

**Bảng 3 - Khác biệt về thứ tự và số bước**

| Biến thể | Theo SAD | Trong trace | Nhận xét |
|---|---|---|---|
| `4g/1a` | ESM Information xong ở màn hình `security`, rồi mới tới Update Location | MME gửi Update Location Request trước khi có ESM Information Response | Hai việc chạy song song trong Open5GS |
| `4g/2a` | s9 là Detach Accept | Không có s9 | UE báo tắt máy, nên MME không trả lời |
| `4g/5a` | s7 là Tracking Area Update Complete, khi có GUTI mới | Không có s7 | Open5GS không cấp GUTI mới trong lần cập nhật này |
| `5g/1b` | s4 gồm đăng ký SMF ở UDM và lấy dữ liệu thuê bao | Phần lấy dữ liệu đúng chỗ; phần đăng ký ở UDM đến sau s16 | SMF của Open5GS đăng ký sau khi phiên đã xong |
| `5g/2a` | s4 trả lời AMF, rồi s5 và s6 dọn ở PCF và UDM | s5 và s6 đi trước s4 | SMF dọn xong mới trả lời |
| `5g/5a` | AMF ra lệnh giải phóng ở s9 | gNB xin giải phóng trước s9 | Xem dòng cuối của Bảng 2 |
| `5g/2a` trong trace dài | s8 là Deregistration Accept | Không có s8 | UE báo tắt máy, nên mạng không trả lời. Trace `5g/2a` riêng thì có s8 |

Theo Bảng 3, không khác biệt nào làm mất message bắt buộc của họ procedure ở Bảng Z3-1 và Bảng Z3-6. Tôi không đổi SAD trong work package này. Thứ tự nào đúng với spec, và thứ tự nào chỉ là cách làm của Open5GS, thuộc việc soạn nội dung ở R1-16.

## 4. Kết quả đọc

Mục này nêu bằng chứng rằng bảng kiểm đúng.

Mọi bảng kiểm được đọc hai lần, bằng hai bộ giải mã độc lập. Lần một là tshark 4.6.11 trong image `worker-dev`, là bản pin. Lần hai là một script không dùng Wireshark. Script đó tự tách pcapng, IP, SCTP, UDP và TCP, rồi dùng pycrate cho S1AP, NGAP và NAS, và `hpack` cho HTTP/2. Bảng 4 so hai lần đếm. Cách đọc: mỗi ô ghi số frame, rồi số PDU; hai bộ giải mã cho cùng một giá trị ở mọi ô.

**Bảng 4 - Số frame và số PDU, giống nhau ở hai bộ giải mã**

@COUNTS@

Theo Bảng 4, không có trace nào lệch. Script thứ hai cũng so loại message, ID và hướng của từng dòng trong bảng kiểm, và mọi dòng đều khớp. Lệnh `make trace-check` so lại phiếu, mã băm và bảng kiểm với tshark; CI cũng chạy lệnh này.

Một điểm cần biết khi đọc trace 4G: MME gửi lại Attach Accept khi sóng giả lập chậm hơn timer của nó. Bản gửi lại có trong vài trace, và bảng kiểm chỉ ghi lần gửi đầu.

## 5. Việc của Owner

Mục này nêu cách xác nhận mười một bảng kiểm. Claude không tự đổi `status`, theo `test/golden/CLAUDE.md`.

1. Mở từng trace bằng Wireshark. Với trace 5GS, chọn Decode As: TCP port 7777 là HTTP2. Để đọc NAS sau Security Mode, bật tuỳ chọn `nas-eps.null_decipher` cho 4G và `nas-5gs.null_decipher` cho 5GS.
2. So các frame với `checklist.yaml` cạnh trace. Mỗi dòng có số frame, hai đầu, tên message và giá trị field.
3. Nếu đúng, báo trong pull request hoặc trong thread. Khi đó `status` đổi thành `confirmed`, kèm tên và ngày.

Tóm lại, R1-06 tới R1-08 đã có trace để viết adapter cho case 1 đến 5. Bảng kiểm còn chờ Owner xác nhận.
