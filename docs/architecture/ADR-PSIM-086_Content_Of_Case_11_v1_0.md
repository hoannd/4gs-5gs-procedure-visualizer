# ADR-PSIM-086 Nội dung của case 11

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-086 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-31 |
| Work package | R1-16h (`PSIM-143`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả tám điểm ngày 2026-12-31 |
| Bản vá của SAD | Văn bản ở Bảng 5; gom vào bản SAD kế tiếp, không sửa SAD ở pull request này |
| Nguồn | SAD-PSIM-001 bản 1.25, mục C.7.4, D.3.12, D.4.12 và Z.3; ADR-PSIM-043; ADR-PSIM-044; ADR-PSIM-048; ADR-PSIM-080 |

## 1. Bối cảnh

R1-16h viết nội dung của 4g/11a và 5g/11a. UE bật lại ở một thành phố khác và gặp một node mới của mạng lõi, là MME mới hoặc AMF mới. Node mới hỏi node cũ để biết UE là ai. Khi viết, có tám điểm mà SAD để ngỏ, hoặc khác với spec, hoặc khác với cách làm đã duyệt. Tài liệu này ghi tám điểm đó, cách nội dung đang làm, và lý do. Owner đã duyệt cả tám điểm ngày 2026-12-31.

Cách tìm ra: mỗi bước mới được so với clause đang mở trong kho spec, rồi với message của trace lab `lab/5g/11a`. Biến thể 4G chưa có trace, nên nó chỉ được so với spec và thử bằng message mẫu. Clause và phiên bản của từng bước nằm ở `verification.yaml`, cạnh file biến thể.

## 2. Quyết định

Bảng 1 nêu tám điểm. Cách đọc: cột "SAD nói" lấy từ bản 1.25; cột "Đang làm" là cách trong pull request này; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Tám điểm Owner đã duyệt**

| Mã | SAD nói | Đang làm | Đổi về sau |
|---|---|---|---|
| N-1 | UE vào lại bằng số tạm cũ, sau khi mạng cho nó rời đi ở case 10 | Giữ như SAD. Story nói rõ giả định: lần rời mạng đó cho phép UE vào lại, nên UE còn giữ số tạm. Lời của s2 nói trường hợp ngược lại là 1a | Dễ |
| N-2 | Node cũ có thể không còn context; story nên nói rõ giả định | Story và bước s6 nói node cũ còn giữ context một thời gian | Dễ |
| N-3 | Bảng D4-25: hai việc dọn AMF cũ, `s2a` và `s2b`, là bắt buộc | Sáu bước dọn là tuỳ chọn, chỉ có khi UDM còn ghi AMF cũ | Vừa: đổi kết quả của golden |
| N-4 | Request và response chung một dòng; bước mới tên `s2a` tới `s2d` | Tách riêng từng message. Các bước mới là `s2b` tới `s2h`, vì `s2a` đã là một bước của 5g/1a | Khó hơn: nhãn dùng id này |
| N-5 | Việc xoá context ở node cũ là step `state` | Là step `action`, vì `state` chỉ đặt trạng thái của UE | Dễ |
| N-6 | Bảng D3-24 không có ESM Information | Thêm s11, s12 tuỳ chọn, như s10, s11 của 4g/1a | Dễ |
| N-7 | Bảng C7-4: 5g/11a là biến thể ghép với phần tạo phiên. Mục D.4.12: 11a đứng riêng, rồi story chạy lại 1b | Theo mục D.4.12. Hệ quả: S6 coi trace `lab/5g/11a` là trace dài | Vừa: cần đổi luật của S6 |
| N-8 | Bảng Z3-1 không nói; ADR-PSIM-044 đã yêu cầu việc này ở R1-16h | Luật nhận diện Attach chỉ bắt đầu từ Attach Request nằm trong S1AP | Vừa: đổi mã instance của mọi trace |

Theo Bảng 1, N-1, N-2 và N-3 chạm điều mà người xem đọc. N-4, N-5 và N-6 chỉ chạm cách trình bày. N-7 và N-8 chạm việc nhận diện trace.

Hình 1 vẽ điều quyết định UE còn số tạm hay không, và biến thể nào theo sau. Cách đọc: đi từ trên xuống; mỗi hình thoi là một điều kiện.

```mermaid
flowchart TD
    A["Case 10: mạng cho UE rời mạng"] --> B{"Lệnh rời mạng cho phép UE vào lại?"}
    B -->|"Có"| C["UE giữ số tạm cũ"]
    B -->|"Không, và không nêu lý do"| D["UE xoá số tạm"]
    C --> E{"Node cũ có trao context không?"}
    E -->|"Có"| F["11a: node cũ trao context"]
    E -->|"Không"| G["11b: phải hỏi thẳng UE"]
    D --> H["Vào mạng như 1a"]
```

**Hình 1 - Số tạm cũ và biến thể theo sau**

Theo Hình 1, 11a cần cả hai điều kiện. Node cũ từ chối khi context không còn, hoặc khi mã bảo vệ của message sai. Story chọn nhánh bên trái và nói rõ hai giả định đó.

**N-1.** TS 24.301 V19.8.0 và TS 24.501 V19.9.0, cùng clause 5.5.2.3.4, mục b: khi lệnh rời mạng là loại "không cần vào lại" và không nêu lý do, UE xoá số tạm. Ở 5GS, UE còn giữ số tạm khi nó cũng đăng ký cùng mạng đó qua Wi-Fi. Theo clause 5.5.2.3.2 của hai spec, loại "cần vào lại" không làm UE xoá số tạm. Nội dung của 10a không nêu loại nào, nên không phải sửa. ADR-PSIM-080, Mục 4, đã để câu hỏi này cho R1-16h.

**N-2.** TS 23.401 V19.6.0, clause 5.3.9.3, cho phép MME giữ context sau khi UE rời mạng. Tôi không tìm thấy câu tương đương cho AMF, nên ở 5GS đây thuần là giả định của story.

**N-3.** TS 23.502 V19.10.0, clause 4.2.2.2.2, bước 14d: UDM chỉ báo AMF cũ khi nó còn ghi AMF đó. Sau case 10, AMF cũ có thể đã xoá tên mình ở UDM (clause 4.2.2.3.3). Trong trace lab, UDM không gửi thông báo. Ở 4G, Cancel Location vẫn là bắt buộc: một MME còn giữ context thì chưa báo HSS xoá tên nó.

**N-7.** Ngôn ngữ signature hiện không ghép riêng 11a với 1b được: một phần của chuỗi được chọn theo họ và message mở đầu, không theo biến thể. Nếu ghép, 1c và 1d theo sau bởi 1b cũng bị gọi là 11a. Vì vậy 11a đứng riêng. Trace lab có 1b hai lần, trước và sau 11a. Theo ADR-PSIM-048, một case quay lại nghĩa là trace dài. Studio khi đó hiện danh sách, và người làm chọn 11a; S6 vẫn nhận đúng 11a. Hai phép thử golden, về kiểu trace và về đề xuất, bỏ qua riêng trace này với lý do đó. Với một trace chỉ có 11a rồi 1b, Studio sẽ đề xuất 1b; tôi biết điều này khi đọc mã, chưa thử.

**N-8.** Trên S10, MME mới gửi kèm nguyên Attach Request cho MME cũ. Không có luật này, bản sao đó có thể bị coi là một lần attach nữa. ADR-PSIM-044, Mục 5, đã giao việc này cho R1-16h, và các họ `4g/tau` và `5g/registration` đã có luật này. Phần được duyệt ở đây chỉ là cách viết luật và bản vá của SAD.

## 3. Kết quả kiểm

Bảng 2 nêu kết quả của 5g/11a trên trace lab. Cách đọc: "Không quan sát được" là các bước trên Uu; điểm là điểm tin cậy của S6, cao nhất là 1.

**Bảng 2 - Kết quả của S6 và S7, theo số bước loại message**

| Biến thể | Nguồn message | Bước message | Có gói | Không quan sát được | Không tìm thấy | Điểm |
|---|---|---|---|---|---|---|
| 5g/11a | `lab/5g/11a` | 30 | 22 | 2 | 6, là `registration/s2b` tới `s2g` | 0,91 |
| 4g/11a | Message mẫu, một message cho mỗi bước | 29 | 27 | 2 | 0 | Không đo |

Theo Bảng 2, mọi bước bắt buộc và quan sát được của 5g/11a đều có gói. Sáu bước không tìm thấy là sáu bước tuỳ chọn của N-3. Kết quả đến từ `make test-golden` trên một bản sao của repo, ngày 2026-12-31. Trên các trace golden cũ, S6 và S7 cho cùng kết quả; chỉ mã instance đổi, vì N-8 sửa file signature. Vì vậy `evidence.json` của mọi trace lab đã có nội dung phải ghi lại một lần, và Owner đã cho phép việc đó, chỉ cho pull request này, ngày 2026-12-31.

**4g/11a chưa có bằng chứng từ mạng thật.** MME của Open5GS không có S10, nên lab không tạo được trace (TST-PSIM-006, Mục 4). Phép thử `test_attach_at_new_mme.py` tạo message từ chính các bước của nội dung. Nó cho thấy S6 gọi đúng tên 11a, không nhầm bản sao trên S10, và gọi 11b khi MME cũ trả lỗi. Nó không cho thấy một mạng thật gửi các message này theo thứ tự đó.

Hai điều cần nhớ khi đọc trace `lab/5g/11a`:

- AMF mới của lab không gửi kèm Registration Request ở s5, nên AMF cũ không kiểm được UE. Bước s6 nói rõ trường hợp này.
- AMF cũ của lab không dọn gì, vì UDM không báo nó.

## 4. Phương án khác

Bảng 3 so các phương án của những điểm có lựa chọn thật.

**Bảng 3 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| N-1 | Bắt đầu 11a bằng số thật của thuê bao | Khi đó node mới không biết node cũ là ai, và case 11 giống hệt 1a |
| N-1 | Sửa 10a để nêu loại "cần vào lại" | 10a đã duyệt, và nó đúng cho cả hai loại |
| N-3 | Giữ là bắt buộc như SAD | Trace lab sẽ báo thiếu gói ở sáu bước, dù mạng làm đúng spec |
| N-7 | Cho phép signature ghép chọn theo biến thể | Đổi mã của S6, ngoài phạm vi của R1-16h |
| N-7 | Bỏ qua case quay lại ngay sau case chính | Trace có chuỗi 1a, 3a, 4a, 3a sẽ không còn là trace dài, trái với ADR-PSIM-048 |

Theo Bảng 3, chỉ N-7 còn một việc thật để làm sau. Nó chỉ làm sai gợi ý lúc mở trace, không làm sai bằng chứng.

## 5. Hệ quả

Bảng 4 nêu ảnh hưởng tới các work package khác.

**Bảng 4 - Ảnh hưởng tới work package khác**

| Work package | Ảnh hưởng |
|---|---|
| R1-11d, đo Detect | Xem lại N-7: cách S6 hiểu một trace có 11a rồi 1b |
| R1-16i, story nối giữa các case | Lời nối từ case 10 sang case 11 dùng hai giả định N-1 và N-2 |
| R1-17c, nhãn của case 6 đến 11 | Dán nhãn 5g/11a theo id mới của N-4; 4g/11a chưa có trace để dán |
| R1-24a, trace thật đầu tiên | Tìm trace có S10 cho 4g/11a |

Theo Bảng 4, không việc nào đang chạy bị chặn. Case 11 là case cuối của story, nên mọi biến thể P1 nay có nội dung.

## 6. Bản vá của SAD

Bảng 5 nêu văn bản vá. Cách đọc: mỗi dòng là một chỗ của SAD 1.25.

**Bảng 5 - Văn bản vá của SAD**

| Điểm | Chỗ | Việc sửa |
|---|---|---|
| N-1, N-2 | Mục D.3.12 và D.4.12, đoạn về giả định | Thêm: lệnh rời mạng ở case 10 cho phép UE vào lại, nên UE còn giữ số tạm |
| N-3 | Bảng D4-25 | Các bước `s2b` tới `s2g` là tuỳ chọn, chỉ có khi UDM còn ghi AMF cũ |
| N-4 | Bảng D3-24, D4-24 và D4-25 | Tách request và response; các bước dọn AMF cũ mang id `s2b` tới `s2h` |
| N-5 | Bảng D3-25 và D4-25 | Đổi `state` tại node cũ thành `action` |
| N-6 | Bảng D3-24 | Thêm s11 và s12, tuỳ chọn |
| N-7 | Bảng C7-4 | Bỏ ví dụ 11a của 5GS khỏi dòng "Nối tiếp thành biến thể ghép" |
| N-8 | Bảng Z3-1 | Attach Request mở đầu phải nằm trực tiếp trong S1AP |

Theo Bảng 5, không dòng nào đổi lược đồ hoặc API.
