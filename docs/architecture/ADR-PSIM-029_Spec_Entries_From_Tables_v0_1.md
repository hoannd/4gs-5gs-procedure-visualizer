# ADR-PSIM-029 Sinh Spec Entry từ bảng của spec

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-029 |
| Version | 0.1 |
| Status | Proposed |
| Date | 2026-12-29 |
| Work package | R1-15d (`PSIM-132`); phần cho GTPv2-C, PFCP và Diameter của R1-15e (`PSIM-133`) thêm ở bản sau |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), chưa duyệt |
| Bản vá của SAD | Văn bản ở Bảng 5; gom vào một bản vá chung, không sửa SAD ở pull request này |
| Nguồn | SAD-PSIM-001 bản 1.18, mục D.5.2 và D.5.6; ADR-PSIM-028; TS 24.301 V19.8.0; TS 24.501 V19.9.0 |

## 1. Bối cảnh

Spec của NAS không có dạng máy đọc. Mỗi message có một bảng trong file Word, và mỗi dòng của bảng là một IE. R1-15d viết bộ đọc các bảng đó và ghép nó vào khung của ADR-PSIM-028. Tài liệu này nêu sáu điểm mà SAD để ngỏ, để Owner duyệt.

Cách tìm ra: tôi chạy bộ đọc trên hai file Word trong kho spec, rồi so từng message với pycrate 0.8.1. Để biết một IE có từ release nào, tôi đọc thêm bản cuối của mỗi release từ 15 tới 18. Mọi con số dưới đây là kết quả của các lần chạy ngày 2026-12-29.

Hình 1 vẽ cách một bảng thành một entry. Cách đọc: đi từ trên xuống; mã N là điểm ở Bảng 1.

```mermaid
flowchart TB
    WORD["File Word của TS 24.301 và TS 24.501"] --> FIND["Tìm bảng theo clause và mức của heading - N-2"]
    LIST["generators/layer3.yaml"] --> FIND
    FIND --> ROW["Mỗi dòng của bảng thành một IE - N-3"]
    ROW --> CMP{"Khớp pycrate về IEI, format và thứ tự? - N-4"}
    CMP -->|"Có"| ENTRY["Entry trong thư mục generated"]
    CMP -->|"Không"| WHY{"Có lý do trong differences/layer3.yaml?"}
    WHY -->|"Có"| ENTRY
    WHY -->|"Không"| STOP["Dừng, in chỗ lệch"]
    ENTRY --> BUILD{"Mỗi message của adapter có entry? - N-5"}
    BUILD -->|"Không"| ERR["content-build báo lỗi"]
    BUILD -->|"Có"| OUT["publish/spec"]
```

**Hình 1 - Từ bảng của NAS tới Spec Entry**

Hình 1 có hai chỗ dừng. Chỗ thứ nhất bắt lỗi đọc bảng. Chỗ thứ hai bắt message bị quên.

## 2. Quyết định đề xuất

Bảng 1 nêu sáu điểm. Cách đọc: cột "Mã đang làm" là đề xuất; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Sáu điểm chờ duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| N-1 | Bảng Z3-3: `nas-eps.DetachRequest` và `nas-eps.DetachAccept`, mỗi tên một message | TS 24.301 có hai bảng khác nhau cho mỗi message này, theo bên bắt đầu detach. Có bốn entry, khoá thêm đuôi `.UEOriginating` hoặc `.UETerminated`. Tên message trong adapter và signature không đổi | Vừa |
| N-2 | Đọc bảng từ file của spec | Bảng thuộc về message theo mức của heading, không theo số. TS 24.501 có một heading ghi sai số trong clause 8.2.27 | Dễ |
| N-3 | `condition` giữ điều kiện ở dạng tham chiếu | Với presence `C`, `condition` là clause nêu điều kiện, ví dụ `clause 8.2.1.2`. IEI giữ dạng của spec, ví dụ `F-` hoặc `50` | Dễ |
| N-4 | So danh sách IE với pycrate | So ba thứ: IEI, format cùng độ dài cố định, và thứ tự các IE bắt buộc. Không so tuỳ chọn với có điều kiện, vì pycrate không phân biệt | Dễ |
| N-5 | Không nói khi thiếu entry thì sao | Build báo lỗi `meaning-spec` khi một họ message đã có entry sinh ra mà một message của adapter lại không có. Họ chưa có bộ sinh thì chưa bị kiểm | Dễ |
| N-6 | Không nói về IE chứa bảng riêng | Khi clause của một IE có bảng nội dung riêng, các dòng của bảng đó là `children` của IE. Hiện chỉ có một IE như vậy, trong Registration accept | Dễ |

Theo Bảng 1, điểm đáng đọc kỹ nhất là N-1. Message Index chỉ biết `nas-eps.DetachRequest`, nên khi mở tab Spec, S8 ở R1-15g phải chọn một trong hai entry. Thông tin để chọn đã có: chiều gửi của message với Detach Request, và message đi trước với Detach Accept. Với 5GS không có việc này, vì spec đã cho bốn mã message khác nhau.

## 3. Kết quả đã đo

Bảng 2 đếm các entry đã sinh. Cách đọc: mỗi dòng là một tài liệu; M, O và C là ba giá trị của presence.

**Bảng 2 - Entry sinh từ bảng của NAS**

| Nguồn | Message | IE | M | O | C | IE có clause |
|---|---|---|---|---|---|---|
| TS 24.301 V19.8.0 | 37 | 432 | 178 | 252 | 2 | 432 |
| TS 24.501 V19.9.0 | 33 | 511 | 171 | 338 | 2 | 511 |
| Tổng | 70 | 943 | 349 | 590 | 4 | 943 |

Theo Bảng 2, mọi IE đều có clause. SAD ước lượng khoảng 60 entry cho NAS; số thật là 70. EMM information nằm trong 70 entry này, dù chưa có trong Bảng Z3-3, vì pull request 184 thêm nó vào adapter.

Bảng 3 nêu kết quả của phép so với pycrate. Cách đọc: mỗi dòng là một nhóm lý do trong `differences/layer3.yaml`.

**Bảng 3 - Chỗ lệch với pycrate**

| Lý do | Số chỗ |
|---|---|
| IE mới ở Release 19 | 38 |
| IE mới ở Release 18 | 46 |
| IE mới ở Release 17 | 27 |
| IE mới ở Release 16 | 14 |
| IE có từ Release 15 hoặc trước đó, pycrate thiếu | 2 |
| IE mà pycrate ghi sai IEI | 6 |
| Cùng octet, pycrate chia field khác: Service request của EPS | 1 |
| Tổng | 134 |

Theo Bảng 3, 125 trong 134 chỗ lệch là IE của release mới hơn pycrate. IE nào có cùng IEI ở hai bên thì cùng format và cùng độ dài cố định, nên bộ đọc đọc bảng đúng. Sáu IEI sai của pycrate là điều cần nhớ khi dùng pycrate để giải mã NAS; sản phẩm dùng tshark, nên không bị ảnh hưởng.

## 4. Phương án khác

Bảng 4 nêu phương án khác của các điểm có lựa chọn thật.

**Bảng 4 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| N-1 | Một entry cho mỗi tên, gộp hai bảng | Presence của IE sẽ sai cho một trong hai chiều |
| N-1 | Đổi tên message trong adapter thành bốn tên | Phải sửa Bảng Z3-3, signature và golden; mã message của spec chỉ có một |
| N-4 | Chỉ so danh sách tên IE | pycrate dùng tên viết tắt riêng, nên phải lập bảng tên bằng tay |
| N-5 | Kiểm bằng một test riêng cho NAS | Người thêm message vào adapter chỉ biết khi chạy CI, và mỗi họ cần một test |

Theo Bảng 4, phương án gộp ở N-1 đơn giản nhất cho mã, nhưng làm sai nội dung mà người học đọc. Vì vậy tôi không chọn nó.

## 5. Văn bản cần vá trong SAD

Pull request này không sửa SAD. Bảng 5 ghi đủ văn bản để người làm bản vá chép vào. Cách đọc: cột "Chỗ" chỉ mục hiện có trong bản 1.18.

**Bảng 5 - Văn bản cần vá trong SAD**

| Mã | Chỗ | Cách đổi | Văn bản mới |
|---|---|---|---|
| N-1 | D.5.2, sau đoạn "Message session management" | Thêm một đoạn | Detach request và Detach accept của EPS có một bảng cho mỗi bên bắt đầu detach. Mỗi bảng là một entry, với đuôi `.UEOriginating` hoặc `.UETerminated` sau tên message. |
| N-3 | Đoạn ngay sau Bảng Z2-3 | Thêm vào cuối | Với NAS, tham chiếu đó là clause nêu điều kiện, ví dụ `clause 8.2.1.2`. |
| N-4 | D.5.2, đoạn "Theo Bảng D5-2, hai nguồn đầu" | Thay câu thứ hai | Bộ sinh đọc bảng của spec, rồi so IEI, format, độ dài cố định và thứ tự các IE bắt buộc với pycrate. |
| N-5 | D.5.6, sau ba quy tắc của pipeline | Thêm một quy tắc | **Không message nào bị quên.** Khi một họ message đã có entry sinh ra, mỗi message của họ đó trong adapter phải có entry; thiếu thì build báo lỗi. |
| N-6 | D.5.2, điểm "Mức IE được sinh tự động" | Thêm vào cuối | Khi clause của một IE có bảng nội dung riêng, các dòng của bảng đó là con của IE. |

Theo Bảng 5, bản vá chạm hai part: D05 và Z02. Điểm N-2 là chi tiết của mã, nên SAD không cần nói.
