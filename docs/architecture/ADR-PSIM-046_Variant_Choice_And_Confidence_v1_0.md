# ADR-PSIM-046 Chọn biến thể và chấm điểm tin cậy

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-046 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-30 |
| Work package | R1-11b (`PSIM-116`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả tám điểm ngày 2026-12-30 |
| Bản vá của SAD | Chưa làm; văn bản ở Mục 6 |
| Nguồn | SAD-PSIM-001 bản 1.20, mục C.7.3, C.7.5, C.7.7, C.7.8, Z.2.9, Z.3.1 và Z.3.3; ADR-PSIM-043; ADR-PSIM-045, Bảng 3 |

## 1. Bối cảnh

Stage S6 tìm procedure trong trace, chọn biến thể, rồi chấm một điểm tin cậy từ 0 đến 1. Điểm này giúp Trace Custodian biết instance nào dùng được ngay và instance nào cần xem lại. Trước R1-11b, điểm thấp hơn mức đáng có, và S6 chưa tách được 4a với 4b.

SAD cho công thức chung nhưng để ngỏ tám điểm. Tài liệu này nêu câu trả lời mà mã đang dùng, với mã từ T-1 đến T-8. Owner đã duyệt cả tám điểm ngày 2026-12-30.

Cách kiểm: mỗi điểm có test đơn vị. Sau đó tôi chạy S1 đến S6 trên tám trace lab và một trace bị cắt, bằng Wireshark 4.6.11. Ba trace của R1-16a chạy thêm S7.

## 2. Quyết định

Bảng 1 nêu tám điểm. Cách đọc: cột "SAD để ngỏ" là câu hỏi; cột "Mã đang làm" là câu trả lời đã duyệt; cột cuối là lý do ngắn nhất.

**Bảng 1 - Tám điểm đã duyệt**

| Mã | SAD để ngỏ | Mã đang làm | Lý do |
|---|---|---|---|
| T-1 | Message mong đợi đến sau message kết thúc | S6 nhận thêm message `expected` còn thiếu trong 1 giây sau `end`. `t_end` và outcome không đổi | Modify Bearer luôn đến sau `end`. S7 cũng nhìn thêm 1 giây |
| T-2 | Một message NAS có hai bản: bản ngoài, và bản nằm trong message NAS khác | Trường mới `inside`: các loại message bao trực tiếp quanh message này | Bản bên trong đã tạo thừa một instance `superseded` |
| T-3 | Một họ liệt kê message của mọi biến thể | Độ đủ bỏ qua message chỉ biến thể khác đòi, và message mà biến thể này không được có | 1a không có Identity Request, nên không gọi là thiếu |
| T-4 | Vị trí nào là "đúng vị trí" của một message mã hoá | Vị trí là `inside`, sau message của `after`. Tính nửa điểm cho `required` và `expected`. Outcome vẫn là `incomplete` | Có một message ở đó, nhưng không ai đọc được loại của nó |
| T-5 | Khi nào phép thử `before` không xét được | Khi trace không có `interface` của phép thử, là một trường mới; hoặc khi trace bắt đầu muộn hơn khoảng `before` | Không thấy paging chưa chứng minh là không có paging |
| T-6 | "Giảm khi biến thể đứng thứ hai có điểm gần bằng" | Nhân điểm với `0,5 + khoảng cách`, tối đa là 1. Hoà thì còn một nửa; cách từ 0,5 thì không giảm | Công thức cũ trừ điểm cả khi biến thể thứ hai còn rất xa |
| T-7 | `coverage` là danh sách giao diện (C.7.7) hay số message (C.7.5) | Có cả hai: thêm số `hidden_messages`. Khi `end` nằm trên giao diện vắng mặt, lý do là `interface-missing:<giao diện>` | Hai mục của SAD cần hai điều khác nhau |
| T-8 | Instance con của 5a và 9a mang nhãn 5b | `make accuracy` bỏ qua instance con không khớp nhãn nào | Instance cha đã đại diện cho nó |

Theo Bảng 1, T-1, T-2 và T-3 làm điểm tăng về đúng mức. T-4 và T-5 giữ cho hệ thống không khẳng định điều mà trace không cho thấy. T-6 là công thức khởi đầu; R1-11d sẽ chỉnh nó theo số đo.

**T-1 và T-2 trên một trace thật.** Hình 1 vẽ phần cuối của 5g/4a trên trace lab. Cách đọc: thời gian đi từ trên xuống; phần dưới dòng "end" là các message mà trước đây S6 bỏ qua.

**Hình 1 - Service Request của 5GS và các message sau `end`**

```mermaid
sequenceDiagram
  participant G as gNB
  participant A as AMF
  participant S as SMF
  participant U as UPF
  G->>A: Service Request, bản ngoài
  Note over G,A: Bản bên trong không mở instance thứ hai
  A->>S: UpdateSMContext, lần 1
  S-->>A: Response, lần 1
  A->>G: Initial Context Setup Request
  G->>A: Initial Context Setup Response
  Note over G,A: end, là t_end của instance
  A->>S: UpdateSMContext, lần 2
  S->>U: Session Modification Request
  U-->>S: Session Modification Response
  S-->>A: Response, lần 2
```

Theo Hình 1, bốn message nằm sau `end`. Nhờ T-1, S6 đếm chúng, nên signature ghi được `count: 2` cho UpdateSMContext như Bảng Z3-4 yêu cầu.

**T-2 đổi một chi tiết của 4G.** Attach Accept nay chỉ được nhận khi nằm trong Initial Context Setup Request, đúng như Z.3.1 mô tả. Bản gửi lại trong Downlink NAS Transport, ở trace 4g/3a, vì vậy không còn trong danh sách message của instance. Bản đó vẫn có trong Message Index.

## 3. Cách chọn biến thể

Mục này nêu một phép thử được trả lời ra sao, vì đó là gốc của điểm phân loại. Hình 2 vẽ các bước. Cách đọc: "Không xét được" nghĩa là phép thử không vào tử số và cũng không vào mẫu số.

**Hình 2 - Trả lời một phép thử của biến thể**

```mermaid
flowchart TD
  A["Một phép thử trong when"] --> B{"Trace có giao diện của message?"}
  B -->|"Không"| X["Không xét được"]
  B -->|"Có"| C{"Có message đó?"}
  C -->|"Có"| D["Trả lời được"]
  C -->|"Không"| E{"Một message mã hoá có thể là nó?"}
  E -->|"Có"| X
  E -->|"Không"| F{"Phép thử before nhìn lùi quá đầu trace?"}
  F -->|"Có"| X
  F -->|"Không"| D
```

Theo Hình 2, sự im lặng chỉ là bằng chứng khi trace đủ để thấy message. Hệ quả: một trace bắt đầu ngay ở Service Request không cho biết đó là 4a hay 4b. Cả hai khi đó có điểm 0, instance mang nhãn 4a vì 4a đứng trước trong file, và điểm tổng tối đa là 0,7, tức mức "Cần xem".

Hai họ `service-request` nay có cả 4a và 4b, theo Bảng Z3-8 và Z3-9. Màn hình của 4b chưa có, nên một instance 4b được phát hiện nhưng chưa bind được.

## 4. Kết quả trên trace lab

Bảng 2 so điểm trước và sau. Cách đọc: "—" nghĩa là golden chưa có số cho trace đó trước work package này.

**Bảng 2 - Điểm tin cậy trên trace lab**

| Trace | Instance | Điểm trước | Điểm sau | Ghi chú |
|---|---|---|---|---|
| lab/4g/3a | 1a | 0,9333 | 1,0 | Có thêm Modify Bearer Request |
| lab/4g/3a | 3a | 1,0 | 1,0 | Không đổi |
| lab/5g/3a | 3a | 1,0 | 1,0 | Không đổi |
| lab/4g/1a | 1a | — | 1,0 | Golden mức 4 mới |
| lab/4g/4a | 1a, 3a, 4a | — | 1,0 cả ba | Golden mức 4 mới |
| lab/5g/4a | 3a, 4a | — | 1,0 cả hai | Golden mức 4 mới; hết instance thừa |
| long/4g/one-ue | 1a, 3a, 4a, 3a, 3b, 4a | — | 1,0 cả sáu | Không nằm trong golden mức 4 |
| long/4g/three-ues | 1a của ba UE, 3a và 4a của UE thứ ba | — | 1,0 cả năm | Không nằm trong golden mức 4 |
| long/4g/nas-ciphered, không có key | 1a | — | 0,7818 | `incomplete::window`; Attach Accept tính nửa điểm |
| lab/4g/1a, cắt trước Initial Context Setup Response | 1a | — | 0,7273 | `incomplete::trace-end` |

Theo Bảng 2, mọi lần chạy đủ đạt 1,0. Hai trace thiếu thông tin không đạt `ending`, nên có điểm thấp hơn. Ba trace của R1-16a cũng bind đúng: ở 5g/4a, bước `s3` nay gắn với bản ngoài của Service Request, và năm bước cuối đều là `anchor`.

Giới hạn của bằng chứng: chưa có trace lab nào có paging, nên 4b mới chỉ được kiểm bằng test đơn vị với message tổng hợp.

## 5. Hệ quả, việc để lại và phương án khác

- `ENGINE_REV` của S6 thành 2. `detection_rev` và mã instance của mọi trace đổi, nên golden của 4g/3a và 5g/3a được ghi lại, với phép của Owner ngày 2026-12-30.
- Lược đồ `signature-family-1.json` có thêm `inside` và `interface` của phép thử `before`. File cũ vẫn hợp lệ.
- Một TAU đứng riêng, không có S1 Release theo sau, vẫn mang nhãn 5b với điểm phân loại thấp. R1-16d quyết định khi viết signature của họ `tau`.
- Registration Request của 5GS lặp lại trong Security Mode Complete. R1-16b cần `inside` cho họ `registration`; nếu không, mỗi lần đăng ký có thêm một instance thừa.
- Outcome `late`, `failure` và `timeout` thuộc R2-04.

Bảng 3 nêu phương án khác của các điểm có lựa chọn thật.

**Bảng 3 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| T-1 | Dời `end` sang Modify Bearer Response | Trace không có S11 sẽ không bao giờ có `end` |
| T-2 | Bỏ mọi message nằm trong message cùng loại | Không bắt được bản nằm trong Security Mode Complete |
| T-4 | Coi Attach Complete mã hoá là `end`, outcome `success` | Hệ thống khẳng định điều mà nó không đọc được |
| T-5 | Coi trace ngắn là "không có paging" | Một 4b bị cắt mất phần paging sẽ thành 4a với điểm cao |
| T-8 | Cho phép instance không có biến thể | Phải đổi cột của database, API và web |

Theo Bảng 3, T-5 là điểm mà phương án khác cũng có lý: nó cho điểm cao hơn với trace ngắn của 4a, nhưng có thể sai mà không ai biết.

## 6. Văn bản cần đổi trong SAD

Bảng 4 nêu các câu cần đổi, để người viết bản vá SAD chép vào.

**Bảng 4 - Câu cần đổi trong SAD**

| Điểm | Vị trí | Đổi thành |
|---|---|---|
| T-1 | Mục C.7.2, sau năm quy tắc | Thêm: "Trong 1 giây sau `end`, message `expected` còn thiếu vẫn được nhận. `t_end` là thời điểm của `end`." |
| T-2 | Bảng Z2-6 và lược đồ ở Z.2.9 | Thêm `inside`: "Loại của message bao trực tiếp quanh message này" |
| T-3 | Bảng C7-5, dòng "Độ đủ" | Thêm: "Không tính message chỉ biến thể khác đòi, hoặc message mà biến thể được chọn không được có." |
| T-4 | Mục C.7.5, đoạn về message mã hoá | "Một message `required` hoặc `expected` có `inside`, không đọc được, nhưng có bản ghi mã hoá trong đúng message đó, được tính nửa điểm." |
| T-5 | Bảng Z2-6, dòng `before`; lược đồ ở Z.2.9; Bảng Z3-8 và Z3-9 | Thêm `interface`, và câu ở cột "Mã đang làm" của Bảng 1 |
| T-5 | Mục C.7.2, luật "Không bỏ qua phần lạ" | Bỏ câu nói bộ máy chưa hỗ trợ `before` |
| T-6 | Bảng C7-5, dòng "Phân loại" | "Điểm của biến thể được chọn, nhân với `min(1; 0,5 + khoảng cách tới biến thể thứ hai)`" |
| T-7 | Bảng C7-8, dòng `coverage` | Thêm: "và `hidden_messages`, là số message của signature trên các giao diện không có" |
| T-8 | Mục G.3.3, cách đếm instance | Thêm: "Instance con không khớp nhãn nào thì không tính." |

Theo Bảng 4, T-2 và T-5 đổi hợp đồng của signature. Pull request của bản vá phải bỏ phần của ADR này trong `packages/psim_core/test/test_json_schemas.py`; nếu không, `make check` báo lỗi.
