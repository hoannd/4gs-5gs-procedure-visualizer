# ADR-PSIM-053 S2 đọc một trace lớn theo nhiều phần

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-053 |
| Version | 0.1 |
| Status | Proposed |
| Date | 2026-12-30 |
| Work package | R1-09g (`PSIM-228`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), chưa duyệt |
| Bản vá của SAD | Chưa làm; văn bản đề xuất ở Mục 6 |
| Nguồn | SAD-PSIM-001 bản 1.21, mục C.2.5, C.3.2, C.4.6 và G.2.3; TST-PSIM-004 bản 1.1, Mục 9; IMP-PSIM-001 bản 1.7, Bảng 43; ADR-PSIM-037; ADR-PSIM-049 |

## 1. Bối cảnh

S2 đọc cả trace đã gộp để viết báo cáo Probe và bản nháp Topology Map. Trước R1-09g, một tshark đọc mọi frame. Với trace 1 GB, việc này cần 10,8 GB bộ nhớ, vì tshark giữ trạng thái cho từng frame. S4 đã đọc trace theo nhiều phần từ ADR-PSIM-037. Tài liệu này nêu cách S2 dùng lại cách chia đó, và các điểm mà SAD và IMP chưa nêu.

S2 khác S4 ở một chỗ: kết quả của S2 phụ thuộc thứ tự frame. Ví dụ, ngữ cảnh bảo mật NAS bắt đầu ở một Security Mode Command, và message sau đó thuộc về nó. Vì vậy S2 phải trộn các frame lại đúng thứ tự của trace trước khi phân tích. Hình 1 vẽ cách làm. Cách đọc: đi từ trên xuống; mã T là điểm ở Bảng 1.

**Hình 1 - Đường đi của một trace trong S2**

```mermaid
flowchart TD
    A["Trace đã gộp"] --> B{"Hơn 50 000 frame?"}
    B -->|"Không"| W["Một tshark đọc nguyên trace"]
    B -->|"Có"| C["Chia trace như S4. T-1"]
    C --> D["Mỗi phần: tshark đọc field, ghi các frame ra một file tạm"]
    D --> E{"Một kết nối có thể nằm ở hai phần? T-3"}
    E -->|"Có"| W
    E -->|"Không"| F["Đánh lại số kết nối, trộn frame theo số frame. T-2"]
    F --> G["Phân tích từng frame, như trước"]
    W --> G
    G --> H["Báo cáo Probe và bản nháp Topology Map"]
```

Theo Hình 1, phần phân tích không đổi: nó nhận cùng một dãy frame ở cả hai đường. Đường đọc nguyên trace vẫn còn, và nó là mốc để so kết quả.

## 2. Các điểm đề xuất

Bảng 1 nêu năm điểm. Cách đọc: cột "Mã đang làm" là cách đề xuất; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Năm điểm đề xuất**

| Mã | SAD hoặc IMP nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| T-1 | IMP: dùng cách chia của R1-09c | Dùng nguyên cách chia và các cỡ phần của S4. S2 và S4 dùng chung giới hạn `PSIM_WORKER_CONCURRENCY` | Dễ |
| T-2 | IMP: trộn frame lại đúng thứ tự | Mỗi phần ghi frame của nó ra một file tạm trên đĩa dữ liệu. Tiến trình chính đọc các file này cùng lúc, và luôn lấy frame có số nhỏ nhất | Dễ |
| T-3 | ADR-PSIM-037: đọc nguyên trace khi UDP chứa TCP hoặc SCTP | Thêm hai ca: cùng một kết nối TCP có mặt ở hai phần, và cùng một association SCTP có mặt cả trong và ngoài tunnel. Lỗi ICMP nhắc lại một gói TCP đã có trong trace thì không tính | Dễ |
| T-4 | Không nêu S3 | Khi S3 phải đọc mọi frame vì có tunnel (ADR-PSIM-049), nó cũng đi đường chia phần này | Dễ |
| T-5 | B.5.6: `engine_rev` tăng khi mã đổi cách tính kết quả | Giữ `engine_rev`, vì kết quả giống từng byte. Kết quả đã có vẫn dùng được | Dễ |

Theo Bảng 1, T-3 là điểm quan trọng nhất. S4 chấp nhận rằng số kết nối có thể khác khi một kết nối nằm cả trong và ngoài tunnel. S2 thì không chấp nhận, vì báo cáo Probe ghi số đó cho từng kết nối TLS, và phép kiểm đòi hỏi kết quả giống từng byte.

## 3. Các phương án khác

Bảng 2 nêu các cách khác đã xét. Cách đọc: mỗi dòng là một phương án không được chọn.

**Bảng 2 - Phương án không được chọn**

| Điểm | Phương án khác | Vì sao không chọn |
|---|---|---|
| T-2 | Mỗi phần tự phân tích, rồi gộp các báo cáo | Ngữ cảnh NAS đi qua ranh giới giữa hai phần, nên phải viết lại phần phân tích và luật của nó |
| T-2 | Gửi frame qua pipe về tiến trình chính | Tiến trình chính phải giữ frame của phần sau trong bộ nhớ, khi phần trước chưa xong |
| T-3 | Giữ luật của S4, và ghi ca này là một giới hạn | Báo cáo có thể nêu sai số kết nối mà không báo |
| T-3 | Đọc nguyên trace khi có bất kỳ lỗi ICMP nào về TCP | Đơn giản hơn, nhưng một gói ICMP đủ để đưa bộ nhớ về mức cũ |

Theo Bảng 2, cái giá của cách đã chọn là file tạm: S2 đọc và ghi đĩa nhiều hơn, để giữ nguyên phần phân tích.

## 4. Kết quả đo

Phần này trả lời hai câu hỏi: kết quả có giống cách đọc nguyên không, và bộ nhớ giảm bao nhiêu. Mọi số lấy bằng Wireshark 4.6.11 trên một máy cloud bốn nhân, 15 GB bộ nhớ, trong cùng một buổi.

Bảng 3 so kết quả giữa hai cách đọc. Cách đọc: cột "Khác nhau" là số chỗ khác so với đọc nguyên trace.

**Bảng 3 - So kết quả với cách đọc nguyên**

| Phép so | Phạm vi | Khác nhau |
|---|---|---|
| Từng frame mà S2 nhận | 21 trace trong `test/golden/`, dải 60 frame | 0 |
| Báo cáo Probe và bản nháp Topology Map, từng byte, với 1, 2 và 4 tiến trình | Năm trace golden, có một trace TLS với key log | 0 |
| Từng frame, trên chín trace tự tạo | Mảnh SCTP, chunk gửi lại, lỗi ICMP, tunnel IP trong IP và VXLAN | 0 |
| Báo cáo Probe và bản nháp Topology Map, mã băm, so với mã của `main` | Trace tổng hợp 1 GB, với 1, 2 và 4 tiến trình | 0 |

Theo Bảng 3, không có khác biệt nào. Ba dòng đầu nằm trong `make test-component`. Trong chín trace tự tạo, bốn trace đi đường đọc nguyên theo luật T-3, và năm trace đi đường chia phần.

Bảng 4 nêu thời gian và bộ nhớ của cả S2 trên trace 1 GB, có 5 021 164 frame. Cách đọc: bộ nhớ là tổng của mọi tiến trình lúc cao nhất; mỗi dòng là một lần đo.

**Bảng 4 - S2 trên trace 1 GB**

| Mã | Thời gian, giây | Tổng bộ nhớ | Mức của IMP |
|---|---|---|---|
| `main`, đọc nguyên trace | 388 | 10,8 GB | — |
| R1-09g, 4 tiến trình | 223 | 3,0 GB | Dưới 4 GB: đạt |
| R1-09g, 2 tiến trình | 282 | 1,7 GB | — |
| R1-09g, 1 tiến trình | 495 | 1,1 GB | — |

Theo Bảng 4, với bốn tiến trình, S2 dùng ít bộ nhớ hơn khoảng 3,6 lần và nhanh hơn khoảng 1,7 lần. Bộ nhớ tăng theo số tiến trình, không theo cỡ trace như trước. Với một tiến trình, S2 chậm hơn `main` khoảng 28 phần trăm, vì phải chia trace và ghi file tạm. Giá trị mặc định trên máy bốn nhân là hai tiến trình, nên S2 vẫn nhanh hơn trước. Khoảng 70 giây cuối là lúc trộn và phân tích frame; phần này chỉ dùng một nhân.

## 5. Hệ quả và giới hạn

Mục này nêu điều người vận hành và người đọc sau cần biết.

- **Máy 16 GB.** S2, S3 và S4 nay đều đọc trace 1 GB theo cách tốn ít bộ nhớ. Khuyến nghị "mỗi lúc một trace 1 GB trên máy 16 GB" ở ADR-PSIM-049 chỉ còn cần cho trace có tunnel. Đây là suy luận từ Bảng 4; tôi chưa đo hai trace 1 GB cùng lúc.
- **Trace đi đường đọc nguyên** vẫn cần khoảng 2,1 GB cho mỗi triệu frame, và tốn thêm thời gian của lần chia không dùng được.
- **Đĩa tạm.** Lúc cao nhất, file tạm của S2 chiếm 2,3 GB cho trace 1 GB, gần bằng mức cũ là 2,4 GB.
- **Giới hạn của ADR-PSIM-037 vẫn còn.** Hai mảnh của một message cách nhau hơn 1 000 frame có thể không được ghép. Phiên TLS nối lại cần dòng riêng trong key log. S4 đọc trace theo cùng cách chia, nên hai stage thấy cùng một điều.
- **Cổng do giao thức khác báo.** tshark có thể nhận ra một giao thức UDP nhờ một message ở phần khác, ví dụ RTP nhờ SIP. Khi đó danh sách cổng lạ có thể khác. Các giao thức signalling mà S2 báo cáo không cần cơ chế này.
- **Trace thật.** Chưa có số đo trên trace thật.
- Không file `expected/` nào đổi.

## 6. Văn bản cần đổi trong SAD

Mục này dành cho người viết bản vá SAD, đối chiếu với SAD 1.21. Bảng 5 nêu các câu cần đổi. Cách đọc: "Thêm" nghĩa là giữ câu cũ và viết câu mới ngay sau nó. Bản vá chỉ được viết khi ADR này được duyệt.

**Bảng 5 - Câu cần đổi trong SAD**

| Điểm | Vị trí | Đổi thành |
|---|---|---|
| T-1, T-2 | Mục C.2.5, đoạn "PSIM đọc header của từng frame", sau câu "Trace tới 50 000 frame được đọc nguyên." | Thêm: "S2 dùng cùng cách chia, rồi trộn các frame lại theo số frame trước khi phân tích, vì kết quả của nó phụ thuộc thứ tự." |
| T-3 | Mục C.4.6, đoạn "Tunnel." | Thêm: "S2 còn đọc nguyên trace khi một kết nối TCP có mặt ở hai phần, hoặc khi một association SCTP có mặt cả trong và ngoài tunnel." |
| T-1 | Bảng C4-5, dòng "Cắt làn SCTP và UDP theo dải frame" | Trạng thái: "Đã đo trên trace tổng hợp 1 GB ở S2 và S4, ADR-PSIM-037 và ADR-PSIM-053" |
| T-1, T-4 | Mục G.2.3, đoạn "Bộ nhớ", câu về lượt đọc nguyên trace. Câu này thay cho câu mà ADR-PSIM-049 đề xuất | "Một phần của trace dùng dưới 1 GB ở S2 và S4. S2 và S3 chỉ đọc nguyên trace khi có tunnel; lượt đó dùng khoảng 2,2 GB cho mỗi triệu frame." |

Theo Bảng 5, SAD chỉ thêm cách S2 đọc trace; nội dung của báo cáo Probe và của bản nháp Topology Map không đổi.
