# ADR-PSIM-049 S3 chỉ đọc các frame SCTP

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-049 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-30 |
| Work package | R1-09f (`PSIM-227`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả bốn điểm ngày 2026-12-30 |
| Bản vá của SAD | Chưa làm; văn bản ở Mục 6 |
| Nguồn | SAD-PSIM-001 bản 1.21, mục C.3.5, C.4.6 và G.2.3; TST-PSIM-004 bản 1.1, Mục 9; IMP-PSIM-001 bản 1.7, Bảng 43 |

## 1. Bối cảnh

S3 đọc lại trace đã gộp để tìm message NAS có thuật toán null, rồi đổi nhãn của chúng. Trước R1-09f, một tshark đọc mọi frame cho việc này. Với trace 1 GB, nó cần 10,9 GB bộ nhớ, vì tshark giữ trạng thái cho từng frame. Nhưng NAS chỉ nằm trong S1AP và NGAP, và hai giao thức này chạy trên SCTP. TST-PSIM-004 đã đo: chỉ khoảng một phần tư số frame của trace đó là SCTP.

Owner đã duyệt việc chỉ đọc frame SCTP, và việc đọc nguyên trace khi SCTP nằm trong tunnel. Tài liệu này nêu các điểm còn lại, nhất là cách biết một trace có tunnel. Hình 1 vẽ cách làm. Cách đọc: đi từ trên xuống; mã R là điểm ở Bảng 1.

**Hình 1 - Cách S3 chọn frame để đọc**

```mermaid
flowchart TD
    A["Trace đã gộp"] --> B["Chép các frame SCTP sang một file tạm. R-1"]
    B --> C["tshark đọc file tạm, S3 đổi lại số frame của trace"]
    C --> D{"Số frame S1AP và NGAP bằng số trong báo cáo Probe?"}
    D -->|"Bằng"| E["Lưu trace dẫn xuất"]
    D -->|"Khác: có message trong tunnel. R-2"| F["Bỏ kết quả, đọc lại mọi frame"]
    F --> E
```

Theo Hình 1, đường bên phải chỉ chạy khi cần. Trace dẫn xuất luôn có đủ mọi frame của trace gốc; file tạm chỉ dùng để tìm message.

## 2. Các điểm đã duyệt

Bảng 1 nêu bốn điểm. Cách đọc: cột "Mã đang làm" là cách đã được duyệt; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Bốn điểm đã duyệt**

| Mã | SAD hoặc IMP nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| R-1 | IMP: S3 chỉ đọc các frame SCTP | Frame SCTP là frame có SCTP ngay sau header IP đầu tiên, kể cả mảnh IP. Frame có SCTP trong tunnel không thuộc nhóm này | Dễ |
| R-2 | IMP: trace có SCTP trong tunnel vẫn đọc nguyên. Không nêu cách nhận ra | S3 so số frame S1AP và NGAP nó thấy với số trong báo cáo Probe, vì S2 đã đọc mọi frame. Hai số khác nhau thì S3 bỏ kết quả và đọc nguyên trace | Dễ |
| R-3 | Không nêu ngưỡng kích thước | Áp dụng cho mọi trace. Vì vậy các trace golden cũng kiểm đường này | Dễ |
| R-4 | B.5.6: `engine_rev` tăng khi mã đổi cách tính kết quả | Giữ `engine_rev` là 6, vì kết quả giống từng byte. Kết quả đã có vẫn dùng được | Dễ |

Theo Bảng 1, R-2 là điểm quan trọng nhất. Nó không cần biết loại tunnel. Mọi message mà S2 thấy nhưng S3 không thấy đều làm S3 đọc lại, kể cả khi lý do là một link type mà mã chưa biết.

## 3. Các phương án khác

Bảng 2 nêu các cách khác để nhận ra tunnel. Cách đọc: mỗi dòng là một phương án không được chọn.

**Bảng 2 - Phương án khác cho R-2**

| Phương án | Vì sao không chọn |
|---|---|
| Tìm tunnel trong byte của frame, theo số giao thức và cổng | Phải liệt kê mọi loại tunnel: IP trong IP, GRE, ESP, VXLAN và loại khác. Thiếu một loại thì S3 bỏ sót message mà không báo |
| Đọc nguyên trace khi có bất kỳ frame lạ nào | ARP và ICMP cũng là frame lạ, nên gần như trace nào cũng bị đọc nguyên |
| Thêm một field "có tunnel" vào báo cáo Probe | Đổi lược đồ của báo cáo, và mọi báo cáo cũ phải chạy lại. Số frame đã có sẵn trong báo cáo |

Theo Bảng 2, cách đã chọn dựa trên kết quả thật của S2, không dựa trên một danh sách phải giữ cho đủ.

## 4. Kết quả đo

Phần này trả lời hai câu hỏi: kết quả có giống cách đọc nguyên không, và bộ nhớ giảm bao nhiêu. Mọi số lấy bằng Wireshark 4.6.11 trên một máy cloud bốn nhân, 15 GB bộ nhớ.

Bảng 3 so trace dẫn xuất và báo cáo của S3 giữa hai cách đọc. Cách đọc: "Giống" nghĩa là file trace giống từng byte và báo cáo giống nhau.

**Bảng 3 - So kết quả với cách đọc nguyên**

| Trace | Kết quả | S3 có đọc lại mọi frame không |
|---|---|---|
| 21 trace trong `test/golden/` | Giống | Không |
| Trace tự tạo có mảnh IP và mảnh SCTP | Giống | Không |
| Trace tự tạo có NGAP trong tunnel IP trong IP | Giống | Có |
| Trace tự tạo có NGAP trong tunnel VXLAN | Giống | Có |
| Trace tự tạo có NGAP ở ngoài và trong hai loại tunnel | Giống | Có |
| Trace tổng hợp 1 GB, so mã băm với mã của `main` | Giống | Không |

Theo Bảng 3, không có khác biệt nào. Hai trace golden có NAS mã hoá thật thì S3 không đọc lại, vì không có gì để mở; điều này đúng như trước. Khi tôi tắt phép so của R-2, cả ba trace có tunnel đều cho kết quả sai, nên phép thử bắt được lỗi đó. Trừ dòng cuối, các dòng này nằm trong `make test-component`.

Bảng 4 nêu thời gian và bộ nhớ trên trace 1 GB, có 5 021 164 frame, trong đó 1 195 328 frame SCTP. Cách đọc: hai dòng chạy trên cùng một máy, trong cùng một buổi.

**Bảng 4 - S3 trên trace 1 GB**

| Mã | Các lượt, giây | Tổng bộ nhớ lúc cao nhất | Mức của IMP |
|---|---|---|---|
| `main`, đọc nguyên trace | 265 | 10,9 GB | — |
| R1-09f, chỉ frame SCTP | 72, 73 | 0,6 GB | Dưới 2 GB: đạt |

Theo Bảng 4, S3 dùng ít bộ nhớ hơn khoảng 18 lần và nhanh hơn khoảng 3,6 lần. TST-PSIM-004 nêu 46 giây, vì phép thử đó chạy trên file chỉ có frame SCTP. Ở đây S3 còn phải lọc và ghi lại cả 5 triệu frame. Đổi lại, S3 cần thêm chỗ trên đĩa cho file tạm có các frame SCTP; lúc cao nhất, file tạm của stage chiếm 1,9 GB.

## 5. Hệ quả và giới hạn

Mục này nêu điều người vận hành và người đọc sau cần biết.

- **Trace có tunnel vẫn tốn bộ nhớ như trước**: khoảng 2,1 GB cho mỗi triệu frame. Nó còn mất thêm một lượt đọc frame SCTP và một lượt ghi trace.
- **S2 vẫn cần 10,8 GB** cho trace 1 GB, cho tới R1-09g. Vì vậy khuyến nghị "mỗi lúc một trace 1 GB trên máy 16 GB" còn hiệu lực.
- **Trace thật** có tỉ lệ SCTP khác thì bộ nhớ cũng khác. Chưa có số đo trên trace thật.
- `probe.yaml` nay phải có tên giao thức mang NAS trong nhóm `signalling`. File hiện tại đã đúng; một file sai bị từ chối khi đọc.
- Không file `expected/` nào đổi.

## 6. Văn bản cần đổi trong SAD

Mục này dành cho người viết bản vá SAD, đối chiếu với SAD 1.21. Bảng 5 nêu các câu cần đổi. Cách đọc: "Thêm" nghĩa là giữ câu cũ và viết câu mới ngay sau nó.

**Bảng 5 - Câu cần đổi trong SAD**

| Điểm | Vị trí | Đổi thành |
|---|---|---|
| R-1 | Mục C.3.5, đoạn "Tìm byte của PDU NAS", sau câu "Khi có ngữ cảnh cần xử lý, S3 đọc lại trace đã gộp để lấy byte của từng PDU, ở dạng hex." | Thêm: "S3 chỉ cho tshark đọc các frame có SCTP ngay sau header IP đầu tiên, vì mọi message NAS mà S3 mở đều nằm trong SCTP." |
| R-2 | Ngay sau câu của R-1 | Thêm: "Khi số frame S1AP hoặc NGAP khác với báo cáo Probe, trace có message trong tunnel, và S3 đọc lại mọi frame." |
| R-1 | Bảng C4-5, sau dòng "File cắt riêng cho Detail pass" | Thêm dòng: "S3 chỉ đọc frame SCTP", tác dụng "Giới hạn bộ nhớ của tshark ở S3", trạng thái "Đã đo trên trace tổng hợp 1 GB, ADR-PSIM-049" |
| R-1 | Mục G.2.3, đoạn "Bộ nhớ", câu về lượt đọc nguyên trace | "Một lượt đọc nguyên trace ở S2 dùng khoảng 2,2 GB cho mỗi triệu frame. S3 chỉ đọc nguyên trace khi có tunnel." |

Theo Bảng 5, SAD chỉ thêm cách S3 chọn frame; quy tắc sửa frame ở Bảng C3-7 không đổi.
