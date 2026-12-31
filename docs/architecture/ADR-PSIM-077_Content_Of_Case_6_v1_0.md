# ADR-PSIM-077 Nội dung của case 6

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-077 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-31 |
| Work package | R1-16e (`PSIM-140`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả tám điểm ngày 2026-12-31 |
| Bản vá của SAD | Văn bản ở Bảng 5; gom vào bản SAD kế tiếp, không sửa SAD ở pull request này |
| Nguồn | SAD-PSIM-001 bản 1.25, mục C.8.2, D.3.7, D.4.7 và Z.3; ADR-PSIM-044; ADR-PSIM-056; ADR-PSIM-073 |

## 1. Bối cảnh

R1-16e viết nội dung của 4g/6a và 5g/6a: UE đang có dữ liệu được chuyển sang một trạm khác, và mạng lõi chuyển lời giữa hai trạm. Khi viết, có tám điểm mà SAD để ngỏ, hoặc SAD, spec và trace lab nói khác nhau. Tài liệu này ghi tám điểm đó, cách nội dung đang làm, và lý do. Owner đã duyệt cả tám điểm ngày 2026-12-31.

Cách tìm ra: mỗi bước được so với clause đang mở trong kho spec, rồi được so với message của trace lab. Sau đó pipeline chạy trên mọi trace golden. Clause và phiên bản của từng bước nằm ở `verification.yaml`, cạnh file biến thể.

## 2. Quyết định

Bảng 1 nêu tám điểm. Cách đọc: cột "SAD nói" lấy từ bản 1.25; cột "Đang làm" là cách trong pull request này; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Tám điểm Owner đã duyệt**

| Mã | SAD nói | Đang làm | Đổi về sau |
|---|---|---|---|
| H-1 | Status Transfer là bước thường ở màn hình `execution` của cả hai thế hệ | Hai bước là tuỳ chọn, và không nằm trong signature | Dễ |
| H-2 | Request và response của 5GS chung một dòng "x2": chuẩn bị s4 và s9, thực hiện s9 và s15 | Tách thành hai step, như s4 và `s4a` | Dễ |
| H-3 | Không có bước nào nói đường chuyển tiếp đã hết | Thêm step loại T: 4G `s9a`, 5GS `s15b` | Dễ |
| H-4 | 5GS, s15: PFCP Session Modification gỡ chuyển tiếp. TS 23.502 lại ghi N4 Session Release | Giữ như SAD | Dễ |
| H-5 | Bảng Z3-11: TS1RELOCprep, TS1RELOCoverall và TNGRELOCprep là timeout | Ba timeout này để R2-04 làm | Dễ |
| H-6 | Mục C.8.2: S7 gán các bước còn lại theo thứ tự của scenario | Bước bắt buộc trước, bước tuỳ chọn sau | Trung bình |
| H-7 | Mục C.8.2: một lifeline ứng với đúng một node | Một lifeline nhận hai node, khi hai node là hai phần control plane và user plane của một chức năng | Trung bình |
| H-8 | Bảng Z3-10, 5GS: chỉ response lỗi của UpdateSMContext | Thêm response từ chối của PFCP Session Modification | Dễ |

Theo Bảng 1, H-1 đến H-4 là các điểm người xem thấy được. H-6 và H-7 đổi cách S7 gán gói vào bước, nên chúng ảnh hưởng mọi biến thể; phép thử golden cho thấy chưa biến thể cũ nào đổi kết quả.

Hình 1 vẽ ba điều kiện của đường dữ liệu downlink và chỗ của H-3. Cách đọc: đi từ trái sang phải theo thời gian; nét đứt là đường chỉ có khi mạng chuyển tiếp dữ liệu.

```mermaid
flowchart LR
    A["Trước handover - dữ liệu tới trạm nguồn"] --> C{"Mạng có chuyển tiếp dữ liệu không?"}
    C -.->|"Có"| B["UE đổi cell - trạm nguồn chuyển tiếp sang trạm đích"]
    C -->|"Không"| D["Mạng lõi đổi đường - dữ liệu tới trạm đích"]
    B -.-> D
    D --> E["Bước mới của H-3 - đường chuyển tiếp không còn"]
```

**Hình 1 - Đường dữ liệu downlink trong case 6**

Theo Hình 1, nếu thiếu bước cuối, dải trạng thái vẫn vẽ đường chuyển tiếp khi biến thể đã xong.

**H-1.** TS 23.401 V19.6.0, clause 5.5.1.2.2, bước 10, và TS 23.502 V19.10.0, clause 4.9.1.3.3, bước 2a, cho trạm nguồn bỏ message này khi không bearer nào cần giữ trạng thái PDCP. Trace `lab/5g/6a` cũng không có nó.

**H-4.** Clause 4.9.1.3.3, bước 13a, viết cho cả trường hợp đổi UPF. Ở 6a, UPF không đổi, nên phiên N4 của phiên PDU phải còn. SMF chỉ gỡ các luật chuyển tiếp. Đây là suy luận của tôi từ clause, không phải lời của spec.

**H-5.** Nhà khai thác đặt giá trị của ba timer này, nên một con số cố định sẽ báo sai. Điểm này giống U-8 của ADR-PSIM-074.

**H-6.** Ở 5g/6a, ba bước cùng là PFCP Session Modification Request, và hai trong số đó là tuỳ chọn. Trace lab chỉ có một message như vậy, là lệnh đổi đường. Theo thứ tự cũ, S7 gán nó vào bước tuỳ chọn đứng đầu, là bước dựng đường chuyển tiếp. Kết quả sai này đã xuất hiện khi chạy thử. Giới hạn còn lại: nếu các message cách nhau dưới 10 mili giây, S7 vẫn có thể gộp chúng vào một bước, và người làm phải gán lại.

**H-7.** Lab, và nhiều mạng thật, chạy S-GW thành hai node: SGW-C và SGW-U. End Marker đến từ SGW-U, còn mọi message khác đến từ SGW-C. Theo luật cũ, bước End Marker là NO_PACKET với lý do `role_conflict:sgw`, dù trace đúng. ADR-PSIM-056 đã nêu trước giới hạn này. Luật mới nhận node thứ hai khi hai node cùng loại và không có giao diện chung nào tới các node khác. Hai MME hay hai eNB có chung giao diện, nên vẫn bị báo mâu thuẫn. Rủi ro: luật chỉ xem message của UE quanh procedure, nên nếu trace thiếu gói, nó có thể nhận nhầm hai chức năng riêng là một.

## 3. Kết quả trên trace lab

Bảng 2 nêu kết quả. Cách đọc: cột "Không quan sát được" là các bước trên Uu; điểm là điểm tin cậy của S6, cao nhất là 1.

**Bảng 2 - Kết quả của S6 và S7 trên trace lab, theo số bước loại message**

| Biến thể | Bước message | Có gói | Không quan sát được | Không tìm thấy | Điểm |
|---|---|---|---|---|---|
| 4g/6a | 19 | 16 | 3 | 0 | 1,0 |
| 5g/6a | 25 | 16 | 3 | 6, là chuẩn bị `s9`, `s9a` và thực hiện `s3`, `s4`, `s15`, `s15a` | 1,0 |

Theo Bảng 2, S6 gọi đúng tên cả hai, và mọi bước bắt buộc và quan sát được đều có gói. Sáu bước không tìm thấy đều là tuỳ chọn: hai gNB của lab không chuyển tiếp dữ liệu và không gửi Status Transfer. Kết quả đến từ `make test-golden` trên một bản sao của repo, ngày 2026-12-31. Sau khi Owner cho phép, golden trong repo được ghi theo kết quả này.

Hai điều khác cần nhớ khi đọc trace:

- End Marker đến trước response của S-GW hoặc UPF ở cả hai trace. Diagram vẽ theo thứ tự của spec, và lời của bước nêu việc này.
- 6a không có message NAS nào. Vì vậy luật `through` của ADR-PSIM-073 chưa được dùng; biến thể đầu tiên cần nó là 8a.

## 4. Cách 8a dùng lại các bước

Hai biến thể 8a có cùng các màn hình với 6a, rồi thêm một lần cập nhật vị trí. Vì `same_as` lấy nguyên màn hình, lời của các bước không nói UE còn ở trong vùng đã đăng ký. Chỉ phần giải thích IE vùng của Handover Notify nêu cả hai trường hợp: vùng đã có thì là 6a, vùng mới thì là 8a.

## 5. Phương án khác

Bảng 3 so các phương án của những điểm có lựa chọn thật.

**Bảng 3 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| H-1 | Giữ là bước bắt buộc | Trái với hai clause, và báo thiếu gói ở một trace đúng |
| H-4 | Vẽ PFCP Session Deletion | Xoá luôn phiên N4 của phiên PDU còn đang dùng |
| H-6 | Bỏ `multi` ở bước đổi đường, để S7 gán nó sớm hơn | Khi UE có hai phiên PDU, bước chỉ nhận message của một phiên |
| H-6 | Thêm `hoState` vào adapter của SBI, và loại luật vào adapter của PFCP | Phân biệt chắc hơn, nhưng đổi mọi `manifest_id` và mọi golden |
| H-7 | Giữ luật cũ, người duyệt gán tay End Marker | Phải làm tay với mỗi trace của một mạng tách S-GW |
| H-7 | Dùng trường `group` của Topology Map | SAD dùng trường này cho địa điểm, ví dụ một thành phố, nên hai MME có thể chung nhóm |

Theo Bảng 3, thêm `hoState` là phương án nên xem lại khi có lý do khác để đổi adapter của SBI.

## 6. Hệ quả

Hai biến thể đi vào bản phát hành, và Bảng 5 được đưa vào bản SAD kế tiếp. Bảng 4 nêu ảnh hưởng tới các work package sau.

**Bảng 4 - Ảnh hưởng tới work package khác**

| Work package | Ảnh hưởng |
|---|---|
| R1-16f, nội dung 8a | Dùng lại các màn hình của 6a bằng `same_as`; bước NAS cần `through` |
| R1-17c, nhãn của các case còn lại | Có thêm 4g/6a và 5g/6a để dán nhãn |
| R2-04, outcome timeout | Thêm ba timer của H-5 |

Theo Bảng 4, không việc nào đang chạy bị chặn.

## 7. Bản vá của SAD

Bảng 5 nêu văn bản vá. Cách đọc: mỗi dòng là một chỗ của SAD 1.25.

**Bảng 5 - Văn bản vá đã được duyệt**

| Điểm | Chỗ | Việc sửa |
|---|---|---|
| H-1 | Bảng D3-16 và Bảng D4-17; Bảng Z3-1 và Z3-4 | Ghi hai bước Status Transfer là tuỳ chọn; bỏ chúng khỏi signature nếu có |
| H-2 | Bảng D4-16 và Bảng D4-17 | Tách bốn dòng "x2" thành request và response |
| H-3 | Bảng D3-17 và Bảng D4-17 | Thêm `s9a` và `s15b`, loại T: đường chuyển tiếp không còn |
| H-4 | Bảng D4-17, s15 | Thêm lý do giữ Session Modification khi UPF không đổi |
| H-5 | Bảng Z3-11 | Ghi: ba timer này đi cùng R2-04 |
| H-6 | Mục C.8.2, pha 3 | Thêm: bước bắt buộc được xét trước bước tuỳ chọn |
| H-7 | Mục C.8.2, pha 1 | Thêm: hai node cùng loại, không có giao diện chung tới node khác, là hai phần của một chức năng |
| H-8 | Bảng Z3-10, dòng `5g/handover-n2` | Thêm PFCP Session Modification Response bị từ chối |

Theo Bảng 5, không dòng nào đổi lược đồ hoặc API.
