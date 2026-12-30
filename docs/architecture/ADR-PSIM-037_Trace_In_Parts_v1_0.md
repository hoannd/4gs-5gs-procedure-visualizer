# ADR-PSIM-037 Đọc một trace lớn theo nhiều phần

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-037 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-30 |
| Work package | R1-09c (`PSIM-108`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả sáu điểm ngày 2026-12-30 |
| Bản vá của SAD | Mục C.2.5, C.4.6 và Bảng G2-3, chưa làm; lời văn ở Mục 6 |
| Nguồn | SAD-PSIM-001 bản 1.19, mục C.2.5 và C.4.6; TST-PSIM-004, Bảng 7, dòng M-3; IMP-PSIM-001 bản 1.4, Bảng 43 |

## 1. Bối cảnh

Stage S4 đọc trace bằng tshark, và tshark chỉ dùng một nhân. SAD chia trace thành hai làn: SCTP cùng UDP, và TCP. SAD cắt làn đầu theo dải frame, nhưng để làn TCP nguyên. TST-PSIM-004 gọi chỗ chậm này là M-3: làn TCP dài nhất, nên thêm nhân không giúp được.

R1-09c chia cả hai làn. Tài liệu này ghi các điểm mà SAD chưa nêu, hoặc nêu khác. Cách tìm ra: tôi đọc mã nguồn của dissector SCTP, TCP, HTTP/2, NGAP và S1AP trong Wireshark 4.6.11, rồi so kết quả chia với kết quả đọc nguyên trace.

Hình 1 vẽ đường đi của một trace. Cách đọc: đi từ trên xuống; mã P là điểm ở Bảng 1.

**Hình 1 - Đường đi của một trace trong S4**

```mermaid
flowchart TD
    A["Trace dẫn xuất"] --> B{"Hơn 50 000 frame? P-1"}
    B -->|"Không"| W["Đọc nguyên trace, một tiến trình"]
    B -->|"Có"| C["Đọc header của từng frame, chia một lần. P-2"]
    C --> D["Làn SCTP và UDP: dải 50 000 frame, thêm các frame cần trước đó. P-3"]
    C --> E["Làn TCP: mỗi kết nối nằm trọn trong một phần. P-4"]
    D --> F["Mỗi phần: tshark đọc field"]
    E --> F
    F --> G{"Dải UDP có tunnel chứa TCP hoặc SCTP? P-5"}
    G -->|"Có"| W
    G -->|"Không"| H["Đánh lại số frame và số kết nối. P-4"]
    H --> I["Mỗi phần: tạo Message Record"]
    I --> J["Message Index"]
    W --> J
```

Theo Hình 1, chỉ trace lớn mới được chia. Đường đọc nguyên trace vẫn còn, và nó là mốc để so kết quả.

## 2. Các điểm đã duyệt

Bảng 1 nêu sáu điểm. Cách đọc: cột "Mã đang làm" là cách đã được duyệt; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Sáu điểm đã duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| P-1 | Không nêu trace nhỏ | Trace tới 50 000 frame được đọc nguyên. Mỗi tshark cần thời gian khởi động, nên chia trace nhỏ không có lợi | Dễ |
| P-2 | C.4.6: số dải theo số nhân. Cắt bằng `editcap -r` | Cách chia chỉ phụ thuộc vào trace, không phụ thuộc vào số tiến trình. PSIM tự cắt: đọc trace hai lần, mỗi lần khoảng 2 đến 4 giây cho một triệu frame | Dễ |
| P-3 | C.4.6: mỗi dải có một đoạn chồng lấn | Dải có thêm ba nhóm frame trước nó: 1 000 frame ngay trước; frame đầu tiên của mỗi DATA chunk được gửi lại; mười frame có dữ liệu đầu tiên của mỗi association có mặt trong dải | Dễ |
| P-4 | C.2.5: lượt TCP không bao giờ bị chia | Làn TCP được chia theo kết nối, không theo thời gian. Mỗi phần khoảng 32 MB. Số `tcp.stream` được đánh lại theo frame đầu của kết nối, đúng như tshark đánh trên cả trace | Dễ |
| P-5 | Không nêu tunnel | Khi một dải có TCP hoặc SCTP nằm trong UDP, ví dụ VXLAN, kết quả chia bị bỏ và trace được đọc nguyên | Dễ |
| P-6 | Bảng G2-3: `PSIM_WORKER_CONCURRENCY` là số tiến trình giải mã | Biến này giới hạn cả hai: số job cùng lúc, và số phần cùng lúc của mọi job S4 trong một worker | Dễ. R1-09d xem lại giá trị mặc định |

Theo Bảng 1, P-2 là điểm quan trọng nhất. Nếu số phần đi theo số nhân, hai máy khác nhau có thể cho hai Message Index khác nhau ở một ca hiếm. Khi cách chia cố định theo trace, điều đó không xảy ra.

P-3 cần một lời giải thích. Dissector SCTP chỉ đọc nội dung của một DATA chunk ở lần gửi đầu. Nếu dải không có lần gửi đầu, chunk gửi lại sẽ thành một message thứ hai, và cờ `retrans` bị mất. Khoảng cách giữa hai lần gửi có thể lớn hơn 1 000 frame, nên một đoạn chồng lấn cố định là không đủ. Mười frame đầu của association có NG Setup hoặc S1 Setup; dissector lấy loại node vô tuyến từ đó.

## 3. Các phương án khác

Bảng 2 nêu phương án đã xét. Cách đọc: mỗi dòng là một phương án không được chọn.

**Bảng 2 - Phương án không được chọn**

| Điểm | Phương án khác | Vì sao không chọn |
|---|---|---|
| P-2 | `editcap -r` cho từng dải | Không chọn được frame theo kết nối, và phải đọc lại trace cho mỗi dải |
| P-2 | Tắt dissector bằng `--disable-protocol`, như Hình C4-5 | Mỗi phần chỉ chứa frame của làn đó, nên không còn gì để tắt |
| P-3 | Đoạn chồng lấn dài hơn, tính theo giây | Tốn hơn, và vẫn sót lần gửi lại ở xa |
| P-4 | Chia theo cặp địa chỉ, không theo cổng | Trong lab, nhiều kết nối dùng chung một cặp địa chỉ, nên các phần không đều. Chỉ dùng cách này khi hai máy có mảnh IP, vì mảnh IP không có cổng |

Theo Bảng 2, việc tự cắt file là cái giá chính: PSIM phải tự đọc header IP. Phần mã này nhỏ, và frame mà nó không hiểu được giữ chung trong một phần, nên không bị mất.

## 4. Kết quả đo

Mục này cho biết S4 nhanh hơn bao nhiêu, và kết quả có đổi không. Bảng 3 nêu thời gian của cả S4, đo bằng `make measure ARGS="index <trace> --processes <n>"`. Cách đọc: mọi số lấy trên cùng một máy cloud bốn nhân, trong cùng buổi; cột "Trước" là mã của R1-09b.

**Bảng 3 - Thời gian của S4**

| Trace | Trước | 1 tiến trình | 2 tiến trình | 4 tiến trình |
|---|---|---|---|---|
| 20 MB, 100 883 frame | 16 giây | Chưa đo | Chưa đo | 13 giây |
| 200 MB, 1 004 999 frame | 154 giây | 142 giây | 78 giây | 57 giây |
| 1 GB, 5 021 164 frame | Chưa đo | Chưa đo | Chưa đo | 267 giây |

Theo Bảng 3, trace 1 GB xong trong 267 giây, dưới mức 600 giây của QR-02. Con số này lấy với `/tmp` không bị giới hạn ở 2 GB như trong worker thật, nên R1-09d và R1-09e còn phải đo lại. Trace 20 MB chỉ có hai phần, nên gần như không nhanh hơn. Với một tiến trình, chia phần không làm S4 chậm đi. Mỗi số là một lần đo, và máy cloud dao động: cùng trace 200 MB và mã của R1-09b, ADR-PSIM-030 ghi 172 giây.

Bảng 4 nêu bằng chứng rằng kết quả không đổi. Cách đọc: cột cuối là số chỗ khác nhau so với đọc nguyên trace.

**Bảng 4 - So kết quả chia với kết quả đọc nguyên**

| Phép so | Phạm vi | Khác nhau |
|---|---|---|
| File Message Index, từng byte | Trace 20 MB và 200 MB, so với mã của R1-09b | 0 |
| File Message Index, từng byte, với 1, 2 và 4 tiến trình | Bốn trace golden, mỗi dải 60 frame | 0 |
| Từng Message Record | 21 trace trong Git, mỗi trace hai cỡ dải: 60 và 137 frame | 0 |
| Mảnh SCTP nằm hai bên ranh giới | Trace tổng hợp; khi bỏ phần chồng lấn, message bị mất, nên ranh giới cắt đúng chỗ | 0 |
| DATA chunk gửi lại ngoài đoạn chồng lấn | Trace tổng hợp | 0 |

Theo Bảng 4, phép kiểm của R1-09c đạt. Hai dòng cuối là hai ca mà trace golden không có.

## 5. Hệ quả

Mục này nêu điều người đọc sau cần biết. Các giới hạn dưới đây chưa gặp trong trace lab.

- **Mảnh ở rất xa.** Một message SCTP hoặc một gói IP có hai mảnh cách nhau hơn 1 000 frame của làn sẽ không được ghép nếu ranh giới nằm giữa. Lần gửi lại được tìm trong ít nhất 200 000 chunk gần nhất.
- **NB-IoT.** Dissector nhớ UE của NB-IoT từ message đầu tiên của UE. Dải sau không có trí nhớ đó, nên container của NB-IoT có thể được đọc theo kiểu LTE. NB-IoT nằm ngoài phạm vi của PSIM.
- **TLS nối lại phiên.** Mỗi kết nối cần dòng của chính nó trong key log. Kết nối nối lại phiên mà không có dòng riêng sẽ không mở được, nếu kết nối gốc nằm ở phần khác.
- **Kết nối trong tunnel khác.** Frame GRE, ESP hoặc ICMP nằm chung một phần. Nếu cùng một kết nối TCP có mặt cả trong tunnel và ngoài tunnel, số kết nối trong khoá giao dịch có thể khác khi đọc nguyên trace. Khoá vẫn giống nhau ở mọi lần chạy.
- **Đĩa tạm.** Các phần chiếm thêm chỗ bằng cỡ trace trong `/tmp`. Mỗi phần bị xoá ngay khi đọc xong. R1-09d chuyển file tạm sang đĩa dữ liệu.
- **Đổi cỡ phần.** Các cỡ ở P-1 đến P-4 là hằng số trong mã. Đổi chúng thì phải chạy lại phép so ở Bảng 4.

## 6. Văn bản cần đổi trong SAD

Mục này dành cho người viết bản vá SAD. Văn bản đối chiếu với SAD 1.19. Bảng 5 nêu các câu cần đổi. Cách đọc: tìm câu ở cột "Hiện có", rồi thay bằng câu ở cột "Đổi thành".

**Bảng 5 - Câu cần đổi trong SAD**

| Điểm | Vị trí | Hiện có | Đổi thành |
|---|---|---|---|
| P-4 | Bảng C2-3, dòng 2, cột "Biện pháp" | "một lượt cho SCTP và UDP, một lượt cho TCP" | "một làn cho SCTP và UDP, một làn cho TCP; làn TCP được chia theo kết nối" |
| P-3 | Bảng C2-3, dòng 3, cột "Giá phải trả" | "Mỗi dải cần một đoạn chồng lấn để ghép các mảnh SCTP" | "Mỗi dải cần thêm một số frame trước nó, theo mục C.4.6" |
| P-4 | C.2.5, đoạn sau Bảng C2-3 | "lượt TCP không bao giờ bị chia." và câu cuối "Chia file ở giữa sẽ làm mất khả năng đọc mọi thứ sau điểm chia." | "làn TCP không bao giờ bị cắt theo thời gian." và "Vì vậy làn TCP được chia theo kết nối: mọi frame của một kết nối nằm trong một phần." |
| P-2 | C.2.5, đoạn "Việc chia theo dải frame tạo các file tạm bằng `editcap -r`" | Cả đoạn, trừ câu cuối về mục C.4.6 | "PSIM đọc header của từng frame và tự ghi các file tạm. Cách chia chỉ phụ thuộc vào trace, nên kết quả giống nhau với mọi số tiến trình. Số frame và số kết nối trong file tạm được đổi về số của trace gốc, nên message key không đổi. Trace tới 50 000 frame được đọc nguyên." |
| P-2, P-4 | Hình C4-5 | Ô "Làn TCP: đọc cả trace, tắt dissector của SCTP và UDP"; ô "editcap -r: cắt thành các dải frame có chồng lấn"; dòng "tắt dissector của TCP" | "Làn TCP: phần 1 đến m, mỗi kết nối nằm trọn trong một phần"; "Đọc header của từng frame, ghi các file tạm"; bỏ dòng này |
| P-4 | C.4.6, đoạn "Vì sao làn TCP không bị cắt" | Từ "Làn TCP vì vậy đọc cả file" tới hết đoạn | "Làn TCP vì vậy được chia theo kết nối, không theo dải frame. Khi hai máy có mảnh IP của TCP, mọi kết nối giữa hai máy đó nằm chung một phần, vì mảnh IP không có cổng. Số `tcp.stream` được đánh lại theo frame đầu của từng kết nối." |
| P-2 | C.4.6, đoạn "Vì sao phải cắt file", câu cuối | "Cắt file bằng `editcap -r` thì chỉ tốn công đọc file." | "Cắt file thì chỉ tốn công đọc file." |
| P-3 | C.4.6, đoạn "Số frame" | Từ "Frame thứ `i`" tới hết đoạn | "Mỗi phần giữ một bảng số frame của trace gốc, nên message key không phụ thuộc cách chia. Mỗi dải bắt đầu bằng ba nhóm frame trước nó: 1 000 frame của làn ngay trước dải, để ghép mảnh; frame đầu tiên của mỗi DATA chunk được gửi lại trong dải, vì dissector chỉ đọc nội dung ở lần gửi đầu; và mười frame có dữ liệu đầu tiên của mỗi association trong dải, vì chúng cho biết loại node vô tuyến. Bản ghi của các frame này bị bỏ." |
| P-5 | C.4.6, sau đoạn "Số frame" | Không có | "**Tunnel.** Khi một dải có TCP hoặc SCTP nằm trong UDP, hệ thống bỏ kết quả chia và đọc nguyên trace bằng một tiến trình." |
| P-2 | Bảng C4-5, dòng "Hai làn" và dòng "Cắt làn SCTP và UDP" | "Đã kiểm tham số; chưa đo trên trace thật" và "Đã kiểm rằng filter không thay được việc cắt" | "Đã đo trên trace tổng hợp 200 MB, ADR-PSIM-037" cho cả hai dòng |
| P-6 | Bảng G2-3, dòng `PSIM_WORKER_CONCURRENCY` | "Số tiến trình giải mã chạy song song" | "Số job chạy cùng lúc, và số phần của trace được giải mã cùng lúc trong một worker" |

Theo Bảng 5, câu về `sctp.assoc_index` ở mục C.4.6 không cần đổi: mã không đọc field đó, và `conn_id` đã được tính từ địa chỉ và cổng.
