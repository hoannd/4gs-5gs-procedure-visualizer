# ADR-PSIM-074 Nội dung của case 5 và case 9

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-074 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-31 |
| Work package | R1-16d (`PSIM-139`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả tám điểm ngày 2026-12-31 |
| Bản vá của SAD | Văn bản ở Bảng 5; gom vào bản SAD kế tiếp, không sửa SAD ở pull request này |
| Nguồn | SAD-PSIM-001 bản 1.24, mục C.7.4, D.3.6, D.3.10, D.4.6, D.4.10 và Z.3; ADR-PSIM-045; ADR-PSIM-046; ADR-PSIM-069 |

## 1. Bối cảnh

R1-16d viết nội dung của 4g/5a, 5g/5a, 4g/9a và 5g/9a. Cả bốn có chung một dạng: UE đang idle báo cho mạng một việc, rồi mạng giải phóng kết nối. Khi viết, có tám điểm mà SAD để ngỏ, hoặc SAD, spec và trace lab nói khác nhau. Tài liệu này ghi tám điểm đó, cách nội dung đang làm, và lý do. Owner đã duyệt cả tám điểm ngày 2026-12-31.

Cách tìm ra: mỗi bước được so với clause đang mở trong kho spec, rồi được so với message của trace lab. Sau đó pipeline chạy trên bốn trace lab. Clause và phiên bản của từng bước nằm ở `verification.yaml`, cạnh file biến thể.

## 2. Quyết định

Bảng 1 nêu tám điểm. Cách đọc: cột "SAD nói" lấy từ bản 1.24; cột "Nội dung đang làm" là cách Owner đã duyệt; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Tám điểm Owner đã duyệt**

| Mã | SAD nói | Nội dung đang làm | Đổi về sau |
|---|---|---|---|
| U-1 | Bảng D3-13 và D4-14, s8: timer T3412 hoặc T3512 chạy lại ngay sau khi UE nhận trả lời | Timer chạy lại khi UE về idle: step `s12a`, sau `s12`. Không còn step `s8` | Dễ |
| U-2 | Bảng D3-21, s6 và s7: Modify Bearer giữa MME và S-GW, tuỳ chọn | Thay bằng một step `note`, là `s6`. Họ `4g/tau` cũng không mong đợi Modify Bearer | Dễ |
| U-3 | Bảng D3-21 và D4-21 không có bước UE sang connected | Thêm step `s4a`, giống s5 của 5a | Dễ |
| U-4 | Mục D.3.6: màn hình 4g/5a có lifeline `sgw` | Không có lifeline `sgw`, vì không bước nào dùng nó, như điểm N-6 của ADR-PSIM-069 | Dễ |
| U-5 | Bảng Z3-4: mọi loại đăng ký ở một họ `5g/registration` | Loại periodic và mobility ở họ mới `5g/registration-update` | Khó hơn khi 8a dùng họ này |
| U-6 | Mục Z.3.2: 5a và 9a của 5GS có khoảng cách tối đa 10 giây | 30 giây | Dễ |
| U-7 | Mục C.7.5: `completeness` của instance cha là số thấp nhất của các con | Giữ, nhưng instance con không bị trừ điểm vì thiếu message mà chỉ một biến thể riêng của họ cần. `ENGINE_REV` của S6 thành 3 | Dễ |
| U-8 | Bảng Z3-11: T3450 và T3550 chờ Complete khi Accept có số tạm mới | Hai timeout này chưa có trong hai họ mới | Dễ |

Theo Bảng 1, U-1 và U-2 là hai điểm mà người xem thấy khác với SAD. U-5 đến U-8 chỉ đổi cách nhận diện.

Hình 1 vẽ dạng chung của bốn biến thể và chỗ của U-1. Cách đọc: đi từ trái sang phải; nét liền là spec và nội dung; nét đứt là vị trí của SAD.

```mermaid
flowchart LR
    ID["UE idle - timer đang chạy"] --> RQ["UE gửi request - timer dừng"]
    RQ --> AC["Mạng trả lời"]
    AC --> RL["Mạng giải phóng kết nối"]
    RL --> BK["UE về idle - timer chạy lại"]
    AC -.-> SD["Timer chạy lại theo SAD"]
```

**Hình 1 - Dạng chung của case 5 và 9, và lúc timer chạy lại**

Theo Hình 1, timer chỉ có nghĩa khi UE idle.

**U-1.** TS 24.301 V19.8.0, clause 5.3.5, và TS 24.501 V19.9.0, clause 5.3.7, nói cùng một điều: timer dừng khi UE sang connected, và bắt đầu lại từ đầu khi UE về idle. 5GS có một ngoại lệ, khi AMF chọn chu kỳ nghiêm ngặt; lời của `s12a` nêu ngoại lệ đó.

**U-2.** TS 23.401 V19.6.0, clause 5.3.3.2, lưu ý 2, bỏ các bước với S-GW và P-GW khi MME không đổi. Khi P-GW cần biết vùng mới, MME dùng một procedure khác, ở clause 5.9.2. Trace `lab/4g/9a` cũng không có Modify Bearer.

**U-6.** Khi AMF để gNB xin giải phóng, khoảng cách bằng thời gian gNB chờ dữ liệu, và nhà khai thác đặt thời gian này. Trace `lab/5g/9a` có khoảng cách 11,7 giây, nên 10 giây làm S6 bỏ sót nó. 30 giây là lựa chọn của tôi, không phải số của spec. Nếu mạng chờ lâu hơn, S6 không ghép được hai phần.

**U-5 và U-7.** Một lần cập nhật không cần gọi AUSF và UDM. Nếu ở chung họ với 1a, nó bị trừ điểm vì thiếu các message đó. U-7 xử lý phần còn lại: họ `tau` và họ `registration-update` chỉ có một biến thể đơn là 5b, nên instance con của 5a và 9a bị so với 5b.

**U-8.** Ngôn ngữ của failure signature chưa đặt được điều kiện "Accept có số tạm mới". Nếu thêm timeout này, mỗi lần 4g/5a không có Complete sẽ bị báo sai. Outcome timeout là việc của R2-04; hai dòng này nên đi cùng nó.

## 3. Kết quả trên trace lab

Bảng 2 nêu kết quả. Cách đọc: cột "Không quan sát được" là các bước trên Uu; điểm là điểm tin cậy của S6, cao nhất là 1.

**Bảng 2 - Kết quả của S6 và S7 trên trace lab, theo số bước loại message**

| Biến thể | Bước message | Có gói | Không quan sát được | Không tìm thấy | Điểm |
|---|---|---|---|---|---|
| 4g/5a | 8 | 5 | 2 | 1, là `s7` | 1,0 |
| 5g/5a | 8 | 6 | 2 | 0 | 1,0 |
| 4g/9a | 10 | 5 | 2 | 3, là `s5`, `s5a` và `s9` | 1,0 |
| 5g/9a | 12 | 6 | 2 | 4, là `s5`, `s5a`, `s6` và `s6a` | 1,0 |

Theo Bảng 2, S6 gọi đúng tên cả bốn, và mọi bước bắt buộc và quan sát được đều có gói. Các bước không tìm thấy đều là bước tuỳ chọn. Kết quả đến từ `make test-golden` trên một bản sao của repo, ngày 2026-12-31. Golden trong repo chưa đổi, vì việc đó cần Owner cho phép.

Mạng của lab khác màn hình ở ba chỗ, và cả ba nằm ngoài các bước đã vẽ:

- MME của lab gửi Release Access Bearers Request dù UE không có S1 bearer. Lời của bước giải phóng nêu việc này.
- AMF của lab gửi Registration Accept trong Initial Context Setup Request, không trong Downlink NAS Transport như SAD ghi.
- Ở 5GS, gNB của lab xin giải phóng trước, nên phần sau của chuỗi có dạng của 3a. TST-PSIM-006 đã ghi điều này cho 9a.

## 4. Điểm cần nhớ cho 5g/5b

SAD mô tả 5g/5b là một lần cập nhật định kỳ có kèm danh sách phiên cần bật. TS 24.501 V19.9.0, clause 5.5.1.3.2, chỉ cho gửi IE Uplink data status ở các trường hợp khác trường hợp b, tức là khác trường hợp timer hết hạn. Vì vậy 5g/5b, như SAD tả, không có trong một UE theo đúng spec. Ở 4G thì 5b vẫn đúng, vì UE đặt được Active Flag.

5g/5b thuộc P3 và không nằm trong work package này. Tôi đề xuất Owner quyết định về nó khi mở P3. Đến lúc đó, họ `5g/registration-update` vẫn giữ tên 5g/5b, vì S6 cần ít nhất một biến thể cho mỗi họ đơn. Một lần cập nhật đứng riêng, không có bước giải phóng theo sau, vẫn mang nhãn 5b với điểm phân loại thấp. ADR-PSIM-046 đã để điểm này cho R1-16d; tôi đề xuất giữ như vậy.

## 5. Phương án khác

Bảng 3 so các phương án của những điểm có lựa chọn thật.

**Bảng 3 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| U-1 | Giữ ở s8 như SAD | Trái với hai clause, và dạy sai về timer |
| U-2 | Giữ Modify Bearer, tuỳ chọn | Trái với lưu ý 2 của clause khi MME không đổi |
| U-2 | Vẽ Change Notification, là message thật của clause 5.9.2 | Adapter GTPv2-C chưa có message này. Thêm nó đổi mọi `manifest_id` và mọi golden |
| U-5 | Thêm hai loại đăng ký vào họ `5g/registration` | Điểm của 5a và 9a giảm vì thiếu message với AUSF, UDM và PCF |
| U-6 | Giữ 10 giây, và chờ một trace mà AMF tự giải phóng | 5g/9a không có trace nào nhận diện được |
| U-7 | Cho phép họ đơn không có biến thể | Đổi lược đồ của instance và API; lợi ích chỉ là một nhãn |

Theo Bảng 3, Change Notification là phương án nên xem lại khi có lý do khác để đổi adapter của GTPv2-C.

## 6. Hệ quả

Khi Owner duyệt, bốn biến thể đi vào bản phát hành, và Bảng 5 được đưa vào bản SAD kế tiếp. Bảng 4 nêu ảnh hưởng tới các work package sau.

**Bảng 4 - Ảnh hưởng tới work package khác**

| Work package | Ảnh hưởng |
|---|---|
| R1-16f, nội dung 8a | Dùng lại họ `4g/tau` và `5g/registration-update` |
| R1-17b, nhãn của case 1 đến 5 | Có thêm 4g/5a và 5g/5a để dán nhãn |
| R2-04, outcome timeout | Thêm T3450 và T3550 vào hai họ mới |

Theo Bảng 4, không việc nào đang chạy bị chặn.

## 7. Bản vá của SAD

Bảng 5 nêu văn bản vá. Cách đọc: mỗi dòng là một chỗ của SAD 1.24.

**Bảng 5 - Văn bản vá, sau khi được duyệt**

| Điểm | Chỗ | Việc sửa |
|---|---|---|
| U-1 | Bảng D3-13 và D4-14 | Bỏ dòng s8. Sau s12 thêm `s12a`, loại T: timer chạy lại khi UE về idle |
| U-2 | Bảng D3-21, và Bảng Z3-1, dòng `4g/tau` | s6 thành loại N: phiên PDN giữ nguyên. Bỏ s7. Cột "expected" bỏ Modify Bearer |
| U-3 | Bảng D3-21 và D4-21 | Sau s4 thêm `s4a`, loại S: connected trong chốc lát |
| U-4 | Mục D.3.6, danh sách lifeline của 5a | Bỏ `sgw` |
| U-5 | Bảng Z3-4, Z3-9, Z3-10 và Z3-11 | Thêm họ `5g/registration-update`; chuyển 5b sang họ này |
| U-6 | Mục Z.3.2, câu về khoảng cách | 5a và 9a là 30 giây |
| U-7 | Mục C.7.5 | Thêm: instance con không tính message mà chỉ một biến thể riêng của họ cần |
| U-8 | Bảng Z3-11 | Ghi: T3450 và T3550 của hai họ mới đi cùng R2-04 |

Theo Bảng 5, không dòng nào đổi lược đồ hoặc API.
