# ADR-PSIM-039 File tạm và bộ nhớ khi đọc trace lớn

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-039 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-30 |
| Work package | R1-09d (`PSIM-109`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả sáu điểm ngày 2026-12-30 |
| Bản vá của SAD | Mục B.5.5, C.4.4, C.4.6, G.2.2 và G.2.3, chưa làm; lời văn ở Mục 6 |
| Nguồn | SAD-PSIM-001 bản 1.20, mục C.4.4, C.4.6 và G.2.2; TST-PSIM-004, Bảng 5, Bảng 7 dòng M-4 và mục 9; ADR-PSIM-037, Mục 5; IMP-PSIM-001 bản 1.5, Bảng 43 |

## 1. Bối cảnh

Worker có giới hạn bộ nhớ 24 GB, và thư mục `/tmp` 2 GB của nó nằm trong bộ nhớ đó. Trước R1-09d, mọi file tạm nằm ở `/tmp`. Một trace 1 GB vì vậy không gộp được ở S1 và không chia được ở S4 trên máy thật. TST-PSIM-004 gọi chỗ này là M-4. Hai giới hạn khác đi cùng nó: sharkd cần 10,7 GB để nạp trace 1 GB, và số việc chạy cùng lúc chỉ tính theo số nhân.

Tài liệu này ghi các điểm mà SAD chưa nêu, hoặc nêu khác. Hình 1 vẽ nơi đặt file. Cách đọc: mũi tên đi từ stage tới nơi nó ghi file tạm; mã Q là điểm ở Bảng 1.

**Hình 1 - Nơi đặt file tạm của worker**

```mermaid
flowchart LR
    S1["S1: file đã gộp"] --> D["Đĩa dữ liệu: /data/temporary. Q-1"]
    S2["S2, S3: các dòng chờ, trace dẫn xuất"] --> D
    S4["S4: các phần của trace"] --> D
    S8["S8: file cắt cho sharkd. Q-4"] --> D
    P["File Parquet: các dòng chờ xếp thứ tự"] --> E["Đĩa dữ liệu: thư mục chờ của Evidence Store. Q-1"]
    K["Key log TLS và cấu hình của Wireshark"] --> T["/tmp, trong bộ nhớ. Q-2"]
```

Theo Hình 1, chỉ key và file cấu hình nhỏ còn ở `/tmp`. Mọi bản sao của trace nằm ở đĩa dữ liệu.

## 2. Các điểm đã duyệt

Bảng 1 nêu sáu điểm. Cách đọc: cột "Mã đang làm" là cách đã được duyệt; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Sáu điểm đã duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| Q-1 | Bảng G2-3: `/tmp` là nơi gộp trace | File tạm lớn của S1, S2, S3, S4 và S8 nằm ở `/data/temporary`, chỉ tài khoản của worker đọc được. File tạm của Parquet nằm cạnh file đích | Dễ |
| Q-2 | C.3.6: key không ra khỏi bộ nhớ | Giữ nguyên: key log vẫn ở `/tmp`. Vì vậy mã không đổi biến `TMPDIR`, mà truyền thư mục cho từng stage | Không nên đổi |
| Q-3 | Không nêu worker bị dừng đột ngột | Mỗi thư mục tạm có một khoá của kernel. Khi khởi động, worker xoá thư mục không còn ai giữ khoá | Dễ |
| Q-4 | C.4.6: Detail pass dùng file cắt với "trace rất lớn" | Dùng file cắt từ 1 000 000 frame. File có: frame SCTP và UDP trong khoảng thời gian của các message, thêm 1 000 frame ở mỗi đầu và các frame mà ADR-PSIM-037 P-3 nêu; mọi frame của các kết nối TCP có message | Dễ |
| Q-5 | C.4.6: worker giữ bảng đổi số frame | Bảng này cũng sửa số frame trong nhãn, ví dụ `[Response In: 6]`. Khi message TCP nằm trong tunnel UDP, Detail pass nạp cả trace | Dễ |
| Q-6 | Bảng G2-3: `PSIM_WORKER_CONCURRENCY` là số nhân trừ 2 | Số nhỏ hơn trong hai số: số nhân trừ 2, và bộ nhớ của worker chia cho 4 GB | Dễ |

Theo Bảng 1, Q-1 và Q-6 là hai điểm người vận hành thấy được. Với máy 8 nhân và 24 GB, Q-6 vẫn cho 6, đúng ví dụ của SAD. Với 16 GB bộ nhớ, nó cho 3 hoặc 4 thay vì 6.

Q-3 cần một lời giải thích. Trace dẫn xuất có NAS đã giải mã, nên một file sót lại là dữ liệu nhạy cảm, và nó chiếm chỗ. Kernel tự mở khoá khi tiến trình kết thúc theo bất kỳ cách nào. Nhờ đó nhiều worker dùng chung một thư mục mà không xoá file của nhau.

## 3. Các phương án khác

Bảng 2 nêu phương án đã xét. Cách đọc: mỗi dòng là một phương án không được chọn.

**Bảng 2 - Phương án không được chọn**

| Điểm | Phương án khác | Vì sao không chọn |
|---|---|---|
| Q-1 | Tăng `PSIM_WORKER_TMP_SIZE` | `/tmp` nằm trong bộ nhớ. Một trace 1 GB cần nhiều gigabyte file tạm, và chỗ đó bị trừ vào phần của tshark |
| Q-2 | Đặt `TMPDIR` sang đĩa dữ liệu | Ngắn nhất, nhưng key log TLS cũng sang đĩa |
| Q-3 | Xoá mọi thứ trong thư mục khi khởi động | Xoá nhầm file của worker khác đang chạy |
| Q-4 | Giữ mọi frame, và rút ngắn frame không cần | Không phải sửa số frame, nhưng sharkd vẫn giữ trạng thái cho từng frame |
| Q-6 | Mặc định là 2, như số đo 9 của TST-PSIM-004 | Số đó đúng khi làn TCP chưa được chia. Nay một phần dùng dưới 1 GB |

Theo Bảng 2, phương án của Q-2 là chỗ dễ sai nhất khi sửa mã sau này, nên lý do cũng được ghi trong mã.

## 4. Kết quả đo

Mục này cho biết các giới hạn có đạt không. Mọi số lấy trên máy cloud bốn nhân và 15 GB bộ nhớ, bằng `make measure`. Lệnh này nay chạy với `/tmp` 2 GB như worker thật. "Tổng bộ nhớ" là tổng của mọi tiến trình tại lúc cao nhất, lấy mẫu mỗi nửa giây.

Bảng 3 nêu kết quả trên trace 1 GB, có 5 021 164 frame. Cách đọc: cột "Giới hạn" lấy từ IMP-PSIM-001, Bảng 43; dấu gạch nghĩa là IMP không đặt giới hạn.

**Bảng 3 - Bộ nhớ khi đọc trace 1 GB**

| Phép đo | Tổng bộ nhớ | `/tmp` | Thời gian | Giới hạn |
|---|---|---|---|---|
| S4, bốn tiến trình | 2,7 GB | 0 GB | 502 giây | Dưới 24 GB: đạt |
| S8, 358 message của một UE | 0,36 GB | 0 GB | 50 giây | Dưới 1 GB: đạt |
| Lượt đọc của S2 | 10,8 GB | 0 GB | 466 giây | — |

Theo Bảng 3, cả hai giới hạn của R1-09d đạt. S4 dùng tối đa 3,5 GB đĩa dữ liệu cho file tạm. S8 nạp 6 298 frame thay cho 5 triệu frame; gần hết 50 giây là để tìm và chép các frame đó. Dòng cuối là giới hạn còn lại: S2 đọc nguyên trace bằng một tshark, và S3 dùng cùng lượt đọc.

S4 ở Bảng 3 chậm hơn con số 267 giây của ADR-PSIM-037. Để tách ảnh hưởng của máy, tôi chạy lại mã của `main` trong cùng buổi. Bảng 4 nêu kết quả. Cách đọc: hai cột cuối đo trên cùng một máy.

**Bảng 4 - Thời gian của S4 so với mã trước R1-09d**

| Trace | ADR-PSIM-037 | `main`, đo lại hôm nay | R1-09d |
|---|---|---|---|
| 200 MB | 57 giây | 92 giây | 93 và 97 giây |
| 1 GB | 267 giây | 504 giây | 484 và 502 giây |

Theo Bảng 4, R1-09d không làm S4 chậm đi: máy hôm nay chậm hơn máy của ADR-PSIM-037. Cả hai số 1 GB vẫn dưới mức 600 giây của QR-02, nhưng phần dư nhỏ hơn R1-09c đã báo. R1-09e làm phép đo chính thức. File Message Index của R1-09d và của `main` giống nhau từng byte, ở cả 200 MB và 1 GB.

Bảng 5 nêu bằng chứng rằng file cắt không đổi kết quả của Detail pass. Cách đọc: cột cuối là số node khác nhau so với khi sharkd nạp cả trace, kể cả nhãn và byte.

**Bảng 5 - So file cắt với cả trace**

| Trace | Phạm vi | Khác nhau |
|---|---|---|
| Bốn trace golden | 60 message ở giữa mỗi trace | 0 |
| 200 MB | Năm UE, 1 465 frame | 0 |
| 1 GB | Năm UE, 1 210 frame | 0 |

Theo Bảng 5, popup hiện đúng như khi không cắt. Khi tôi tắt bước sửa số frame của Q-5, cả bốn phép thử trên trace golden đều hỏng, nên phép thử này bắt được lỗi đó.

## 5. Hệ quả

Mục này nêu điều người vận hành và người đọc sau cần biết.

- **S2 và S3 với trace 1 GB.** Mỗi lượt đọc cần 10,8 GB. Hai trace 1 GB cùng lúc thì vừa 24 GB; ba thì không: kernel dừng một tiến trình, và job hỏng hoặc phải chạy lại. Sửa chỗ này là đọc theo nhiều phần như S4. Việc đó chưa có work package.
- **Trace có tunnel UDP chứa TCP.** S4 (ADR-PSIM-037, P-5) và S8 đọc nguyên trace, nên cũng cần khoảng 2,1 GB cho mỗi triệu frame.
- **Kết nối TCP rất dài.** File cắt có trọn mỗi kết nối. Nếu một kết nối SBI chiếm gần hết trace, file cắt gần bằng trace.
- **Chỗ trống trên đĩa.** `/data` cần chỗ trống bằng bốn lần trace lớn nhất. Hết chỗ là lỗi tạm thời theo Bảng B4-5, nên job được thử lại.
- **Mỗi lần gọi S8 cắt lại một lần.** Với trace 1 GB, mỗi instance mất khoảng 50 giây, và thêm một lần nữa khi message nằm trong một message khác chưa có chi tiết.

## 6. Văn bản cần đổi trong SAD

Mục này dành cho người viết bản vá SAD. Văn bản đối chiếu với SAD 1.20. Bảng 6 nêu các câu cần đổi. Cách đọc: tìm câu ở cột "Hiện có", rồi thay bằng câu ở cột "Đổi thành".

**Bảng 6 - Câu cần đổi trong SAD**

| Điểm | Vị trí | Hiện có | Đổi thành |
|---|---|---|---|
| Q-1 | Cây thư mục ở mục B.5.5 | Không có | "`temporary/`: file tạm lớn của worker; trống khi không có job" |
| Q-4 | C.4.4, đoạn sau Hình C4-3, câu cuối | "Vì vậy Detail pass gom mọi frame cần giải mã của một trace vào một phiên." | Thêm sau câu đó: "Từ 1 triệu frame, phiên nạp một file cắt, theo mục C.4.6." |
| Q-4 | C.4.6, đoạn "Detail pass có một giới hạn khác" | "Với trace rất lớn" | "Với trace từ 1 triệu frame" |
| Q-4 | Cùng đoạn | "File này gồm các frame SCTP và UDP trong khoảng thời gian của instance" | "File này gồm các frame SCTP và UDP trong khoảng thời gian của instance, thêm 1 000 frame ở mỗi đầu và các frame mở đầu của association" |
| Q-5 | Cùng đoạn, câu cuối | "nên nó giữ được bảng đổi số frame." | "nên nó giữ được bảng đổi số frame, và sửa cả số frame trong nhãn. Khi message TCP nằm trong tunnel UDP, phiên nạp cả trace." |
| Q-4, Q-6 | Bảng C4-5, hai dòng cuối, cột "Trạng thái" | "Thiết kế" | "Đã đo trên trace tổng hợp 1 GB, ADR-PSIM-039" |
| Q-6 | Bảng G2-3, dòng `PSIM_WORKER_CONCURRENCY`, cột "Mặc định" | "Số nhân trừ 2" | "Số nhân trừ 2, nhưng không quá một cho mỗi 4 GB bộ nhớ của worker" |
| Q-1 | Bảng G2-3, dòng `PSIM_WORKER_TMP_SIZE` | "Cỡ của `/tmp` trong `worker`, nơi gộp trace; nằm trong bộ nhớ" | "Cỡ của `/tmp` trong `worker`, nơi có key log và file nhỏ; nằm trong bộ nhớ. File tạm lớn ở `/data/temporary`" |
| Q-6 | G.2.3, đoạn "Bộ nhớ" | Từ "Con số thứ hai chưa có" tới hết đoạn | "Một phần của trace dùng dưới 1 GB ở S4. Một lượt đọc nguyên trace ở S2, S3 dùng khoảng 2,2 GB cho mỗi triệu frame." |

Theo Bảng 6, cột ý nghĩa của `PSIM_WORKER_CONCURRENCY` do ADR-PSIM-037, điểm P-6, sửa; hai bản vá đi cùng nhau.
