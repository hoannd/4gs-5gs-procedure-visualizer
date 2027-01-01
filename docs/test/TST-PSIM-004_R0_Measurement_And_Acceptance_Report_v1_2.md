# TST-PSIM-004 Báo cáo số đo và nghiệm thu R0

| Trường | Giá trị |
|---|---|
| Document ID | TST-PSIM-004 |
| Version | 1.2 |
| Status | Draft |
| Date | 2027-01-01 |
| Work package | R0-15 (`PSIM-24`); R1-09e (`PSIM-110`) cho Mục 9; R1-22c (`PSIM-167`) cho Mục 10 |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan). Bản 1.0 được duyệt ở cổng G0 ngày 2026-12-29; bản 1.1 được duyệt ngày 2026-12-30; bản 1.2 chờ duyệt |
| Thay đổi so với bản 1.1 | Thêm Mục 10: đo lại QR-02 khi R1 có đủ adapter. Mục 2 đến 9 không đổi |

## 1. Tóm tắt

Báo cáo này trả lời hai câu hỏi của cổng G0: R0 có đạt tiêu chí không, và mục tiêu QR-02 nên giữ hay sửa. Nó dựa trên chín số đo của IMP-PSIM-001, Bảng 33, và trên các phép thử của repo.

Mục 1 đến 8 giữ nguyên số đo của R0, vì cổng G0 đã dựa vào chúng. Bản 1.1 thêm Mục 9: QR-02 được đo lại trên trace 1 GB, sau khi R1 sửa bốn nguyên nhân chậm. Trên máy cloud bốn nhân, S4 nay mất từ 312 đến 345 giây, dưới mức 600 giây. Vì vậy dòng QR-02 của Bảng 1 chỉ còn đúng cho R0.

Bản 1.2 thêm Mục 10: cùng phép đo, khi R1 đã có đủ adapter. S4 mất từ 360 đến 406 giây, vẫn dưới mức 600 giây. S2 và S3 nay dùng nhiều nhất 3,0 GB bộ nhớ, thay cho 10,9 GB.

Bảng 1 nêu kết luận. Cách đọc: mỗi dòng là một câu hỏi của cổng G0; cột cuối là mục có bằng chứng.

**Bảng 1 - Kết luận cho cổng G0**

| Câu hỏi | Trả lời | Mục |
|---|---|---|
| R0 có đạt tiêu chí không? | Đạt về chức năng và tái lập. Một số đo còn thiếu, vì nó cần trace thật | 5 |
| Chín số đo đã có chưa? | Tám số có giá trị. Số đo 4 ghi "chưa đo" | 3 |
| QR-02 có đạt không? | Chưa. Stage S4 hiện cần khoảng 80 phút cho 1 GB; mục tiêu là 10 phút | 4 |
| Quyết định cho QR-02 (Owner, 2026-12-29) | Giữ mục tiêu, và đặt nó thành điều kiện xong của hạng mục E4 ở R1 | 4.3 |
| QR-01 có đạt không? | Chưa, với lần mở popup đầu tiên. QR-01 là tiêu chí của R1 | 6 |

Theo Bảng 1, kiến trúc của R0 chạy đúng, nhưng S4 chậm với lưu lượng SBI. Nguyên nhân đã rõ và nằm trong mã của S4. Owner đã chốt mục tiêu QR-02, và đã coi R0 là đạt ở cổng G0. Các đề xuất khác trong báo cáo này đã được xếp vào work package của R1.

## 2. Cách đo

Mục này nêu máy, dữ liệu và công cụ, để người đọc biết các con số đáng tin tới đâu và lặp lại được chúng.

Máy đo là một máy cloud: 4 nhân Intel Xeon 2,1 GHz, 15 GB bộ nhớ. Owner đã đồng ý để máy staging thật lại tới R1. QR-02 nói về máy 8 nhân, nên các số trên 4 nhân phải được quy đổi, và báo cáo ghi rõ chỗ nào là ước tính. Công cụ là tshark và sharkd 4.6.11, bản pin của R0.

Dữ liệu là trace lớn của TST-PSIM-003 và các bản nhỏ hơn cùng tỉ lệ giao thức. Bảng 2 nêu chúng. Cách đọc: mỗi file được tạo bằng `make large-trace SIZE_MB=<n>`.

**Bảng 2 - Các file dùng để đo**

| File | Byte | Frame | Dùng cho |
|---|---|---|---|
| 20 MB | 20 093 552 | 100 883 | Số đo 1, 2 |
| 50 MB | 50 106 616 | 251 569 | Mọi số đo, trừ 4 |
| 200 MB | 200 171 936 | 1 004 999 | Mọi số đo, trừ 4 |
| 1 GB | 1 000 096 396 | 5 021 164 | Số đo 1, 2, 3, 5, 9 |
| `4g/3a` và `5g/3a` | 58 312 và 196 796 | 410 và 867 | Số đo 5 |

Theo Bảng 2, cả stage S4 không được chạy trên file 1 GB, vì một lần chạy mất hơn một giờ. Chỗ nào cần con số đó, báo cáo tính từ file 50 MB và 200 MB và ghi "ước tính".

Mỗi số đo là một lệnh, ví dụ `make measure ARGS="tshark .data/large-trace/large-trace.pcapng"`. Lệnh gọi chính mã của sản phẩm, và in một dòng JSON. Bốn điểm cần biết khi đọc số:

- **Mỗi phép đo chạy một lần.** Chênh lệch dưới khoảng 10 phần trăm không có nghĩa.
- **Có việc khác chạy cùng lúc ở một số phép đo.** Đó là S4 trên file 20 MB và 200 MB, mọi số theo từng giao thức, sharkd trên file 50 MB và trên hai trace 3a, và thời gian mở popup. Máy có bốn nhân, nên ảnh hưởng nhỏ so với các chênh lệch mà báo cáo dựa vào. Các số còn lại được đo khi máy rảnh.
- **Số đo 7 dùng UE biết trước.** S5 của R0 chỉ nhận một thuê bao, nên bảng timeline được lập từ cách ghép file. Index 2,2 triệu message là năm bản sao của index 200 MB, có số frame và thời gian riêng.
- **File lặp lại một ít procedure.** Nó đo được tốc độ và bộ nhớ, và không nói gì về độ đa dạng của mạng thật.

Tóm lại, các số đủ tốt để thấy chênh lệch nhiều lần giữa hiện trạng và mục tiêu. Chúng không đủ để dự đoán chính xác thời gian trên máy chủ thật.

## 3. Chín số đo

Mục này nêu giá trị của từng số đo, rồi đi vào chi tiết các số quyết định thiết kế. Bảng 3 là bảng tổng. Cách đọc: số thứ tự theo Bảng 33 của IMP; cột cuối là hệ quả, ở dạng đề xuất.

**Bảng 3 - Chín số đo của R0**

| # | Số đo | Giá trị | Hệ quả đề xuất |
|---|---|---|---|
| 1 | Số frame mỗi giây của Index pass | tshark: 13 600 đến 20 900, tuỳ giao thức. Cả S4: khoảng 1 000 trên trace hỗn hợp | QR-02 chưa đạt; xem mục 4 |
| 2 | Bộ nhớ của tshark với `-2` | Khoảng 2,1 GB mỗi triệu frame của trace hỗn hợp | Bộ nhớ do SBI quyết định, không do số dải |
| 3 | `load` của sharkd | 1 triệu frame: 15 giây, 2,3 GB. 5 triệu frame: 122 giây, 10,7 GB | Dùng file cắt riêng từ khoảng 1 triệu frame |
| 4 | Tỉ lệ frame nhiều PDU trong trace thật | **Chưa đo**: chưa có trace thật (OW-01, OW-04) | Đo ở on-prem khi có trace |
| 5 | Một yêu cầu `frame` của sharkd | Phân vị 95 từ 1,3 đến 2,4 ms | Studio xem frame trực tiếp được, sau khi file đã nạp |
| 6 | Kích thước Message Index | 13,3 MB mỗi triệu message | Một file Parquet cho mỗi dải là đủ; không cần chia thêm |
| 7 | Truy vấn timeline của một UE | Phân vị 95: 34 ms với 0,44 triệu message; 38 ms với 2,2 triệu message | DuckDB trên Parquet đủ cho Studio |
| 8 | Message Index so với trace | 2,9 phần trăm; theo giao thức từ 1,3 đến 9,0 phần trăm | Quy tắc "bốn lần trace" ở mục G.2.3 còn đủ rộng |
| 9 | Bộ nhớ đỉnh của một tiến trình tshark | Dải SCTP và UDP: 0,4 GB. Làn TCP của file 1 GB: 10,5 GB | `PSIM_WORKER_CONCURRENCY` là 2 với giới hạn 24 GB, cho tới khi làn TCP được chia |

Theo Bảng 3, các số đo 5, 6, 7 và 8 xác nhận thiết kế. Các số đo 1, 2 và 9 chỉ ra cùng một chỗ yếu: SBI trên TCP.

Số đo 4 không được thay bằng con số của lab, theo IMP mục 5.3. Mục 4.1 có nêu số frame phải đọc lần hai trên file ghép, chỉ để giải thích tốc độ của S4.

### 3.1 Tốc độ theo từng giao thức

Phần này tách số đo 1 và 8 theo giao thức. Frame của mỗi giao thức được lọc ra một file riêng, kèm mọi frame của tầng dưới, ví dụ gói xác nhận của SCTP. Bảng 4 nêu kết quả. Cách đọc: "Chỉ tshark" là lượt đọc đầu của S4, đo trên phần lọc từ file 1 GB, riêng SBI dừng ở 200 MB; "Cả S4" gồm lượt đọc hai, mã Python và việc ghi Parquet, đo trên phần lọc từ file 50 MB.

**Bảng 4 - Tốc độ và kích thước index theo giao thức**

| Giao thức | Chỉ tshark, frame mỗi giây | Cả S4, frame mỗi giây | Bộ nhớ tshark | Index so với trace |
|---|---|---|---|---|
| S1AP và NAS | 19 800 | 6 100 | 0,22 GB cho 283 000 frame | 2,9% |
| NGAP và NAS | 18 300 | 1 700 | 0,21 GB cho 153 000 frame | 4,2% |
| GTPv2-C | 17 200 | 3 200 | 0,19 GB cho 31 000 frame | 9,0% |
| PFCP | 20 900 | 7 000 | 0,32 GB cho 582 000 frame | 6,4% |
| Diameter | 13 600 | 17 100 | 0,33 GB cho 767 000 frame | 1,3% |
| SBI (HTTP/2) | 15 700 | 840 | 2,93 GB cho 853 000 frame | 2,2% |

Theo Bảng 4, tshark đọc mọi giao thức ở tốc độ gần nhau. Cả S4 thì không: SBI chậm hơn S1AP khoảng bảy lần. SBI cũng dùng bộ nhớ gấp khoảng mười lần các giao thức khác trên cùng số frame. Các file nhỏ như GTPv2-C chịu ảnh hưởng của thời gian khởi động, nên số "Cả S4" của chúng thấp hơn thực tế. Diameter có số "Cả S4" cao hơn "Chỉ tshark" vì hai cột đo trên hai file có độ lớn khác nhau.

### 3.2 Bộ nhớ và thời gian theo độ lớn

Phần này cho số đo 2 và 3, ở bốn kích thước. Bảng 5 nêu kết quả. Cách đọc: tshark chạy với `-2` và mọi field của adapter; sharkd nạp cả file.

**Bảng 5 - tshark và sharkd theo độ lớn của trace**

| Trace | tshark, giây | tshark, bộ nhớ | sharkd `load`, giây | sharkd, bộ nhớ |
|---|---|---|---|---|
| 20 MB, 0,10 triệu frame | 5,3 | 0,38 GB | — | — |
| 50 MB, 0,25 triệu frame | 13,9 | 0,70 GB | 5,0 | 0,69 GB |
| 200 MB, 1,00 triệu frame | 57,6 | 2,28 GB | 14,8 | 2,27 GB |
| 1 GB, 5,02 triệu frame | 384,8 | 10,69 GB | 121,6 | 10,69 GB |

Theo Bảng 5, bộ nhớ tăng đều theo số frame. Thời gian tăng nhanh hơn số frame ở file 1 GB. Một trace 1 GB vì vậy vừa với máy 16 GB, nhưng chỉ khi mỗi lúc có một việc. Giá trị mặc định của SAD, "số nhân trừ 2", cho sáu tiến trình trên máy 8 nhân; sáu trace loại này cần hơn 60 GB và vượt giới hạn 24 GB của worker.

**Tổng kết §3.** Kho dữ liệu nhỏ và truy vấn nhanh, nên các chương C.5 và G.2.3 không cần đổi ở phần đó. Phần cần quyết định là tốc độ của S4, ở mục 4.

## 4. QR-02: hiện trạng và đề xuất

QR-02 đòi Index pass của một trace 1 GB xong trong 10 phút trên máy 8 nhân. Mục này nêu hiện trạng, nguyên nhân, rồi đề xuất cho quyết định PD-04.

### 4.1 Hiện trạng

Bảng 6 so ba cách chạy. Cách đọc: hai dòng đầu chỉ có lượt đọc đầu của tshark; dòng cuối là stage S4 như sản phẩm đang chạy.

**Bảng 6 - Thời gian của Index pass**

| Cách chạy | 50 MB | 200 MB | 1 GB |
|---|---|---|---|
| Chỉ tshark, một tiến trình | 14 giây | 58 giây | 6 phút 25 giây |
| Chỉ tshark, bốn tiến trình theo Hình C4-5 | — | 48 giây | 4 phút 2 giây |
| Cả S4, một tiến trình | 3 phút 59 giây | 16 phút 27 giây | Khoảng 80 phút, ước tính |

Theo Bảng 6, riêng tshark đã nằm trong mục tiêu, kể cả trên một nhân. Cả S4 thì vượt khoảng tám lần. Ước tính 80 phút lấy từ 4,8 giây mỗi MB ở file 50 MB và 4,9 giây mỗi MB ở file 200 MB.

Hình 1 vẽ thời gian của S4 đi đâu, trên file 50 MB. Cách đọc: từ trái sang phải; số trong khối là thời gian.

```mermaid
flowchart LR
    T["Trace 50 MB<br/>251 569 frame"] --> P1["Lượt đọc 1, lấy field<br/>14 giây"]
    P1 --> Q{"Frame có một PDU?"}
    Q -->|"118 200 frame"| R["Dùng field"]
    Q -->|"22 655 frame"| P2["Lượt đọc 2, lấy cây PDML<br/>và phần còn lại: 225 giây"]
    R --> I["Message Index"]
    P2 --> I
```

**Hình 1 - Thời gian của S4 trên file 50 MB**

Theo Hình 1, 140 855 frame có PDU; các frame khác, như gói xác nhận của TCP, bị bỏ qua. Lượt đọc hai và phần xử lý sau nó chiếm hơn chín phần mười thời gian. Trong 22 655 frame cần lượt này, 21 473 là HTTP/2.

### 4.2 Bốn nguyên nhân

Mục này nêu bốn chỗ phải sửa, theo thứ tự ảnh hưởng. Bảng 7 nêu bằng chứng của từng chỗ. Cách đọc: cột "Hướng sửa" là đề xuất, chưa được thử, trừ chỗ có ghi số.

**Bảng 7 - Nguyên nhân và hướng sửa**

| Mã | Nguyên nhân | Bằng chứng | Hướng sửa |
|---|---|---|---|
| M-1 | Frame HTTP/2 có nhiều PDU phải đọc bằng cây PDML. Cây này rất lớn và Python đọc nó chậm | Phần SBI của file 50 MB mất 186 giây; năm giao thức kia cộng lại mất 14 giây. Cây của cả file 20 MB là 2,5 GB PDML | Tách các PDU HTTP/2 từ danh sách field, không dùng PDML |
| M-2 | Lượt đọc hai chọn frame bằng một display filter liệt kê từng số frame. tshark so mỗi frame với cả danh sách | File 20 MB mất 404 giây, lâu hơn file 50 MB. File 50 MB có danh sách quá dài, nên mã bỏ filter | Không dùng filter khi danh sách dài. Không filter, lượt này của file 20 MB mất 33 giây phía tshark |
| M-3 | Làn TCP của Hình C4-5 đọc cả trace trong một tiến trình | File 1 GB: làn TCP 237 giây, ba dải kia khoảng 51 giây | Chia làn TCP theo kết nối; bộ nhớ mỗi tiến trình cũng giảm |
| M-4 | S4 giữ các dòng chờ lượt hai trong `/tmp`, mà `/tmp` của worker là 2 GB | File 50 MB cần 92 MB, tức khoảng 1,8 GB cho 1 GB trace, chưa kể file tạm của Parquet | Hết khi M-1 xong; nếu không thì đặt file tạm ở đĩa dữ liệu |

Theo Bảng 7, thêm nhân không giúp được: M-3 giữ thời gian ở mức của làn TCP, và M-1 nằm trong làn đó. M-2 đáng sửa trước, vì nó nhỏ và chạm cả trace cỡ 20 MB mà R1 sẽ gặp.

### 4.3 Đề xuất cho PD-04

Mục này nêu ba lựa chọn cho PD-04. Owner đã chọn lựa chọn đầu ngày 2026-12-29. Bảng 8 so chúng. Cách đọc: lựa chọn đầu là đề xuất, và là lựa chọn được duyệt.

**Bảng 8 - Ba lựa chọn cho QR-02**

| Lựa chọn | Được gì | Mất gì |
|---|---|---|
| **Giữ mục tiêu**, và đặt nó thành điều kiện xong của E4 ở R1, cùng M-1 đến M-4 | Người dùng trace lớn có đúng lời hứa của SAD; có sẵn `make measure` để kiểm | E4 lớn hơn dự kiến 1,5 tháng công của SAD; chưa ước lượng lại |
| Giữ 10 phút, giảm còn 200 MB cho R1; 1 GB chuyển sang R2 | Khớp cỡ trace mà Bảng G2-5 giả định cho R1 | Vẫn phải sửa M-1 hoặc M-2: hôm nay 200 MB mất hơn 16 phút |
| Sửa mục tiêu thành 90 phút cho 1 GB | Không cần sửa mã | Người phân tích chờ hơn một giờ cho mỗi lần đổi adapter hoặc cấu hình |

Theo Bảng 8, tôi đã đề xuất lựa chọn đầu, và Owner đã duyệt nó. Căn cứ: khi không có lượt đọc hai, tôi ước tính S4 của file 1 GB mất khoảng 10 phút trên một nhân, gồm 6,4 phút của tshark và khoảng 3 phút cho 2,2 triệu message của Python. Chia làn TCP thành hai hoặc ba tiến trình thì còn dưới 10 phút. Ước tính này chưa được thử; nó đứng trên giả định rằng M-1 làm được.

**Tổng kết §4.** QR-02 chưa đạt, và lý do là mã của S4, không phải tshark. Mục tiêu còn đạt được. SAD chương C.4.6 cần một bản vá về cách chia làn TCP; bản vá đó thuộc E4.

## 5. Tiêu chí nghiệm thu của R0

Mục này đối chiếu R0 với Bảng G3-8 của SAD. Các phép thử chạy ngày 2026-12-29 trên mã của `main` tại commit `8dac48a`, cộng công cụ đo của pull request này. Riêng `make test-golden` đã chạy lại sau khi nhập `main` tại commit `888b414` (PR 71 và PR 72), và vẫn đạt 22 phép thử.

Bảng 9 tách dòng R0 thành từng tiêu chí. Cách đọc: cột "Bằng chứng" là lệnh đã chạy và kết quả của nó.

**Bảng 9 - Tiêu chí của R0**

| Tiêu chí | Kết quả | Bằng chứng |
|---|---|---|
| Trace lab 3a của 4G đi hết S1 đến S9 và cho một pack | Đạt | `make lab-evidence`: pack `ep-dd9fe2475b59-1`, 5 bước có gói, 1 bước không quan sát được |
| Trace lab 3a của 5GS đi hết S1 đến S9 và cho một pack | Đạt | `make lab-evidence`: pack `ep-6f59a8b1899c-1`, 7 bước có gói, 1 bước không quan sát được |
| Popup hiện ba tab trên hai pack | Đạt | `make e2e-viewer`: 8 phép thử đạt, đủ 12 message |
| Phép thử tái lập | Đạt | `make test-golden`: 22 đạt. Hai lần chạy cho 135 file; chỉ khác `run.json` và thời điểm duyệt `approved_at` trong `pack.json` |
| Các số đo của Bảng C4-6 đã lấy trên bản pin | Đạt bốn trong năm số | Bảng 3. Số còn lại cần trace thật |
| QR-02 được xác nhận, hoặc có đề xuất | Đạt: Owner giữ mục tiêu, 2026-12-29 | Mục 4.3 |

Theo Bảng 9, không tiêu chí nào trượt. Chỗ thiếu duy nhất nằm ngoài tay nhóm phát triển. IMP mục 5.3 đã cho phép ghi "chưa đo" trong trường hợp này. Tôi đề xuất Owner coi R0 là đạt, với điều kiện số đo 4 được lấy ở R1 khi có trace thật.

Dòng "tái lập" có một điểm cần nói rõ. QR-03 đòi pack giống nhau từng byte. `approved_at` là lúc một người duyệt, nên hai lần duyệt cho hai giá trị khác nhau. Mọi phần do pipeline tính ra thì giống nhau.

Bảng 10 xếp các biến thể theo bốn điều kiện "xong" của mục G.3.6. Cách đọc: một biến thể xong khi cả bốn cột là "Có".

**Bảng 10 - Biến thể trong R0**

| Biến thể | Nội dung đã duyệt | Có signature | Bind được trên golden trace | Có pack đã xuất bản |
|---|---|---|---|---|
| `4g/3a` | Có, qua PR 64 và ADR-PSIM-013 | Có | Có, 5 trên 5 bước có gói, đều `anchor` | Có, của trace lab, ở chế độ `raw` |
| `5g/3a` | Có, qua PR 64 và ADR-PSIM-013 | Có | Có, 7 trên 7 bước có gói, đều `anchor` | Có, của trace lab, ở chế độ `raw` |

Theo Bảng 10, cả hai biến thể đi hết đường. Chế độ `raw` là ngoại lệ mà Owner đã cho phép với trace lab, và hết hạn ở R1-13. Các số đo độ chính xác của Bảng G3-5 chưa có nghĩa với hai instance; báo cáo đầu tiên về chúng là tiêu chí của R1.

## 6. Thời gian mở popup

QR-01 đòi popup mở dưới 300 ms ở phân vị 95. Đây là tiêu chí của R1, trên mạng của Owner. R0 đo sớm, vì hai pack thật đã có.

Phép đo là `make measure-popup`: Chromium mở trang qua proxy thật, trên cùng một máy, và đo từ lúc bấm tới khi cây IE có dòng đầu. Bảng 11 nêu kết quả của 20 lượt xem mỗi màn hình. Cách đọc: "Lần đầu" là popup đầu tiên sau khi mở trang.

**Bảng 11 - Thời gian mở popup**

| Màn hình | Popup | Số lần | Phân vị 50 | Phân vị 95 |
|---|---|---|---|---|
| `4g/3a` | Lần đầu | 20 | 336 ms | 344 ms |
| `4g/3a` | Các lần sau | 80 | 22 ms | 34 ms |
| `4g/3a` | Tất cả | 100 | 23 ms | 339 ms |
| `5g/3a` | Lần đầu | 20 | 337 ms | 341 ms |
| `5g/3a` | Các lần sau | 120 | 23 ms | 35 ms |
| `5g/3a` | Tất cả | 140 | 24 ms | 337 ms |

Theo Bảng 11, chỉ lần đầu vượt mức, và nó vượt gần như cùng một lượng mỗi lần. Nguyên nhân có khả năng nhất là React: popup được nạp muộn, React hiện dòng "đang tải", rồi giữ dòng đó ít nhất 300 ms. Hằng số 300 có trong mã của React 19.3.1 mà dự án dùng. Tải trước file mã của popup không giúp gì, trong một phép thử tám lượt. Hướng sửa đề xuất cho R1-19: không để popup đi qua trạng thái "đang tải", ví dụ nạp thành phần đó ngay sau khi diagram hiện ra.

Tóm lại, dữ liệu và cây IE đủ nhanh. QR-01 cần một sửa nhỏ ở web, rồi đo lại trên mạng thật.

## 7. Bản 0.1.0-rc.1

Mục này nêu gói phát hành và việc còn lại để có bản `0.1.0`. `make bundle RELEASE=0.1.0-rc.1` tạo gói từ bộ cài của staging, và thêm `manifest.json`, ghi chú phát hành, danh sách thư viện và licence. Một gói thử từ nhánh của pull request này đã được cài lên một máy giả lập không có Internet: bốn container chạy, ba phép thử khói đạt, và popup mở với thời gian gần như Bảng 11 (p95 lần đầu 346 và 352 ms, các lần sau 32 và 33 ms).

Hình 2 vẽ đường tới bản `0.1.0`. Cách đọc: từ trái sang phải; hình thoi là quyết định của Owner.

```mermaid
flowchart LR
    M{"Owner merge<br/>pull request này?"} -->|"Có"| T["Tag v0.1.0-rc.1<br/>và nhánh release/0.1"]
    T --> B["Build gói từ tag<br/>cài thử trên máy không có Internet"]
    B --> G{"Cổng G0:<br/>R0 đạt?"}
    G -->|"Có"| R["Tag v0.1.0"]
```

**Hình 2 - Đường tới bản 0.1.0**

Theo Hình 2, tag phải đợi merge, vì squash merge tạo ra một commit mới. Gói hiện khác IMP mục 7.2 ở hai chỗ. File nằm ở bố cục của bộ cài staging, không chia thư mục `compose/`, `env/`, `scripts/`. Gói có danh sách thư viện Python và JavaScript, nhưng chưa có SBOM của gói hệ thống trong image. Cả hai nên vào work package của R1, trước lần cài ở production.

## 8. Điểm mở và việc cho R0-18

Mục này gom những gì cần Owner quyết, và những gì R0-18 phải xếp vào R1. Bảng 12 liệt kê. Cách đọc: cột "Ai" là người làm bước kế tiếp.

**Bảng 12 - Điểm mở**

| Điểm | Ai | Khi nào |
|---|---|---|
| M-1 đến M-4 của Bảng 7, và vá SAD C.4.6 | R0-18 xếp vào E4 | R1 |
| Lần mở popup đầu tiên, mục 6 | R0-18 xếp vào R1-19 | R1 |
| `PSIM_WORKER_CONCURRENCY` mặc định, và ngưỡng 1 triệu frame cho file cắt của Detail pass | Owner duyệt, rồi vá SAD G.2 và C.4.6 | R1 |
| Số đo 4, và chạy lại Bảng 5 trên trace thật và máy 8 nhân | Trace Custodian, ở on-prem | Khi có trace thật |

Theo Bảng 12, không điểm nào chặn cổng G0. Owner đóng cổng ngày 2026-12-29: R0 đạt với số đo 4 để lại, QR-02 giữ nguyên (mục 4.3), và Wireshark giữ 4.6.11 cho R1. Báo cáo này chỉ đo trên 4.6.11, nên các con số còn dùng được cho R1.

Tóm lại, R0 chứng minh rằng đường đi từ trace tới popup chạy đúng và lặp lại được. Nó cũng cho thấy một chỗ phải sửa trước khi nhận trace lớn: cách S4 đọc SBI.

## 9. Đo lại QR-02 ở R1

R0 để lại một điểm chưa đạt: S4 cần khoảng 80 phút cho trace 1 GB. R1-09a đến R1-09d đã sửa bốn nguyên nhân của Bảng 7. Mục này cho biết mức 10 phút đã đạt chưa, con số dao động bao nhiêu, và stage nào nay tốn nhiều bộ nhớ nhất.

### 9.1 Cách đo lại

Phần này nêu điều kiện đo, để so được với Mục 2. Trace là file 1 GB của Bảng 2, và mã băm của nó đã được kiểm. Máy là một máy cloud bốn nhân Intel Xeon 2,1 GHz, 15 GB bộ nhớ, tức cùng cỡ với máy của R0. `/tmp` là 2 GB như worker thật. Các lượt chạy nối tiếp nhau, không có việc nào khác chạy cùng lúc.

Mỗi phép đo được lặp lại, vì R1-09c và R1-09d đã thấy hai máy cloud chênh nhau gần hai lần. Các lượt của S2, S3 và S4 được xếp xen kẽ, để một lúc máy chậm không rơi hết vào một stage. Có hai loại phép đo:

- **S4** gọi cùng đường mã với sản phẩm: `make measure ARGS="index <trace>"`.
- **S2 và S3** chạy trọn stage bằng `make measure ARGS="probe <trace>"`, rồi `make measure ARGS="decipher <trace>"`. Trước đây `probe` chỉ đo lượt đọc của tshark, nên số 466 giây của ADR-PSIM-039 không so trực tiếp được với bảng dưới đây.

Hai phép đo S2 và S3 không dùng database. Chúng bỏ qua việc ghi catalog, vốn chỉ là vài dòng. Tóm lại, các số dưới đây là của mã sản phẩm, trên một máy bốn nhân, với một trace ghép từ lab.

### 9.2 S4 so với mức 10 phút

Phần này trả lời câu hỏi chính. Bảng 13 nêu mọi lượt chạy của S4 trong buổi đo này. Cách đọc: mỗi dòng là một cách chạy; các lượt được ghi theo thứ tự thời gian.

**Bảng 13 - Thời gian của S4 trên trace 1 GB**

| Cách chạy | Các lượt, giây | Trung bình | Tổng bộ nhớ lúc cao nhất |
|---|---|---|---|
| 4 tiến trình, mã `main` tại `7cecb2a` | 315, 316, 312, 325, 345 | 323 | 2,7 GB |
| 4 tiến trình, mã `main` tại `1ae08aa` | 319 | — | 2,7 GB |
| 4 tiến trình, trên trace mà S3 tạo ra | 342 | — | 2,8 GB |
| 2 tiến trình | 455 | — | 1,6 GB |

Theo Bảng 13, mọi lượt đều dưới 600 giây. Lượt chậm nhất với bốn tiến trình là 345 giây, hơn lượt nhanh nhất khoảng 10 phần trăm. Dòng thứ hai có thêm adapter mới của R1-08d. Dòng thứ ba sát sản phẩm nhất, vì S4 thật đọc trace dẫn xuất của S3; nó có nhiều message hơn, 2 229 444 thay cho 2 205 852, vì NAS bên trong đã mở được.

Dao động giữa các máy lớn hơn nhiều. Bảng 14 gom ba buổi đo của R1 trên cùng trace và cùng số tiến trình. Cách đọc: mỗi dòng là một máy cloud khác nhau; cột cuối so lượt chậm nhất với mức 600 giây.

**Bảng 14 - Dao động của S4 giữa các máy cloud, 4 tiến trình**

| Buổi đo | Số lượt | Thời gian | Còn dư so với 600 giây |
|---|---|---|---|
| R1-09c, ADR-PSIM-037 | 1 | 267 giây | 56% |
| R1-09d, ADR-PSIM-039 | 3 | 484 đến 504 giây | 16% |
| R1-09e, báo cáo này | 6 | 312 đến 345 giây | 43% |

Theo Bảng 14, cả ba máy đều đạt, nhưng máy chậm mất gần gấp đôi máy nhanh. Mã giữa ba buổi đo cũng khác nhau, nhưng R1-09d đã chạy hai bản mã trên cùng một máy và thấy chúng ngang nhau. Vì vậy khác biệt chủ yếu đến từ máy. Một lần đo trên cloud chỉ đủ để thấy chênh lệch lớn, không đủ để phát hiện mã chậm đi 20 phần trăm.

Hình 3 vẽ một lượt chạy của S4 theo thời gian. Cách đọc: từ trái sang phải; số trong khối lấy từ việc quan sát tiến trình tshark mỗi hai giây.

```mermaid
flowchart LR
    A["Chia trace thành các phần<br/>khoảng 42 giây, một nhân"] --> B["Đọc các phần bằng tshark<br/>và tạo record<br/>khoảng 220 giây, bốn nhân"]
    B --> C["Tạo nốt record, ghi Message Index<br/>khoảng 55 giây"]
```

**Hình 3 - Thời gian của S4 trên trace 1 GB với bốn tiến trình**

Theo Hình 3, khối giữa chiếm khoảng 70 phần trăm thời gian. Đó là phần ngắn lại khi có thêm nhân. Với hai tiến trình, khối giữa mất khoảng 360 giây, còn hai khối kia gần như không đổi.

Từ hai điểm đó có thể ước tính cho máy tám nhân, nơi worker mặc định chạy sáu tiến trình: khoảng 270 giây trên máy của buổi này, và khoảng 420 giây trên máy chậm như của R1-09d. Đây là **ước tính** từ hai điểm đo, chưa phải số đo. Có một điều cần để ý: trên máy bốn nhân, mặc định là hai tiến trình. Máy chậm như của R1-09d khi đó cần khoảng 700 giây, tức vượt mức. QR-02 nói về máy tám nhân, nên điều này không làm QR-02 trượt, nhưng nó cho biết không nên dùng máy bốn nhân cho trace 1 GB.

### 9.3 S2 và S3 trên trace 1 GB

QR-02 chỉ nói về S4. Người dùng lại phải chờ cả S2 và S3 trước đó, nên phần này đo hai stage này. Bảng 15 nêu kết quả. Cách đọc: "Riêng tshark" là thời gian tới khi frame đầu tiên ra khỏi tshark; phần còn lại là mã Python và việc ghi file.

**Bảng 15 - Thời gian và bộ nhớ của S2, S3 và S4**

| Stage | Các lượt, giây | Riêng tshark, giây | Tổng bộ nhớ lúc cao nhất | Số nhân dùng được |
|---|---|---|---|---|
| S2 Probe | 384, 379 | 241, 234 | 10,8 GB | 1 |
| S3 Decipher | 349, 332 | 239, 232 | 10,9 GB | 1 |
| S4 Index, 4 tiến trình | Bảng 13 | — | 2,7 GB | 4 |

Theo Bảng 15, S2 và S3 mỗi stage nay chậm hơn S4, và dùng bộ nhớ gấp bốn lần. Ba stage nối tiếp mất khoảng 17 phút trên máy này. Gần hết bộ nhớ thuộc về một tshark đọc nguyên trace: 10,7 GB. Vì vậy một máy 16 GB chỉ xử lý được một trace 1 GB mỗi lúc, và thêm nhân không làm hai stage này nhanh hơn.

S3 đọc lại cả trace, trong khi nó chỉ sửa message NAS nằm trong SCTP. Để biết việc đó tốn bao nhiêu, tôi lọc riêng các frame SCTP của trace 1 GB và chạy lại hai stage. Bảng 16 nêu kết quả. Cách đọc: cột "Cả trace" là trung bình của Bảng 15; phần lọc có 1 195 328 frame, mất 3 giây để tạo.

**Bảng 16 - Chạy trên riêng các frame SCTP**

| Stage | Cả trace | Chỉ frame SCTP | Kết quả |
|---|---|---|---|
| S3 Decipher | 341 giây, 10,9 GB | 46 giây, 0,5 GB | Giống nhau: 40 security context, 51 116 message được mở |
| S2 Probe | 382 giây, 10,8 GB | 54 giây, 0,5 GB | Không so được: S2 còn phải tìm giao thức trên TCP và UDP |

Theo Bảng 16, S3 có thể nhanh hơn khoảng bảy lần và dùng ít bộ nhớ hơn khoảng hai mươi lần, mà không cần chạy song song. Phép so ở dòng đầu gồm thuật toán và số message của từng context. Nó chưa so từng byte của trace dẫn xuất, và trace lab không có SCTP nằm trong tunnel. Con số 40 nhỏ vì các phiên của một site dùng lại cùng mã UE, nên S3 gộp chúng thành một context; mạng thật sẽ có nhiều context hơn. Với S2, bảng chỉ cho thấy làn SCTP không phải chỗ tốn bộ nhớ: phần đó nằm ở TCP, như Bảng 4 đã nêu.

### 9.4 Kết luận và đề xuất

Mục này nêu điều đã rõ và điều Owner đã quyết ngày 2026-12-30. Bảng 17 liệt kê. Cách đọc: cột "Trạng thái" cho biết dòng nào đã có số đo, dòng nào là việc đã được duyệt.

**Bảng 17 - Kết luận và đề xuất của R1-09e**

| Mã | Nội dung | Căn cứ | Trạng thái |
|---|---|---|---|
| Đ-1 | QR-02 đạt trên máy cloud bốn nhân, với bốn tiến trình. Đo lại trên máy tám nhân khi có staging | Bảng 13, Bảng 14 | Đã đo; phần tám nhân còn chờ |
| Đ-2 | Thêm một work package: S3 chỉ đọc các frame SCTP. Trace có SCTP trong tunnel vẫn đọc nguyên | Bảng 16 | Đã duyệt: R1-09f |
| Đ-3 | Thêm một work package: S2 đọc trace theo nhiều phần, dùng cách chia của S4. Kết quả phải giống nhau với mọi số tiến trình | Bảng 15; cách chia đã chạy ở S4 | Đã duyệt: R1-09g; cách sửa chưa thử |
| Đ-4 | Cho tới khi có Đ-2 và Đ-3, mỗi lúc chỉ nạp một trace 1 GB trên máy 16 GB | Bảng 15 | Khuyến nghị cho người vận hành |

Theo Bảng 17, Đ-2 được làm trước: thay đổi nhỏ, và lợi ích đã đo được. Đ-3 lớn hơn, vì S2 theo dõi kết nối TCP và security context theo thứ tự frame, nên các phần phải được trộn lại đúng thứ tự trước khi phân tích. Cả hai cần một ADR, và không việc nào chặn các work package khác của R1.

**Tổng kết §9.** R1 đã đưa S4 từ khoảng 80 phút, là số ước tính, xuống khoảng 5 phút rưỡi trên cùng cỡ máy. Mức của QR-02 đạt với phần dư ít nhất 16 phần trăm trên máy chậm nhất đã gặp. Chỗ yếu tiếp theo của trace lớn là S2 và S3, không còn là S4.

## 10. Đo lại QR-02 với đủ adapter

Mục 9 đo S4 khi R1 còn đang thêm adapter và luật. Từ đó, S2 và S3 đã được sửa để dùng ít bộ nhớ hơn, và S4 đọc thêm thông tin về message còn mã hoá và về byte gốc. Mục này trả lời hai câu hỏi: mức 600 giây còn đạt không, và người dùng phải chờ bao lâu cho cả ba stage.

"Đủ adapter" nghĩa là mọi adapter của R1 trên `main` tại `d375d70`. X2AP và XnAP không nằm trong đó, vì Owner đã lùi R1-08f sang R2 ngày 2027-01-01.

### 10.1 Cách đo

Cách đo giống Mục 9.1, để các số so được với nhau: cùng trace 1 GB với mã băm đã kiểm, cùng cỡ máy cloud bốn nhân Intel Xeon 2,1 GHz và 15 GB bộ nhớ, `/tmp` là 2 GB, các lượt chạy nối tiếp và không có việc nào khác chạy cùng lúc. Các lệnh là `make measure ARGS="index <trace>"`, `probe` và `decipher`.

Có một bước thêm. Máy cloud mỗi buổi một khác, nên chênh lệch với Mục 9 có thể do máy. Vì vậy S4 của mã cũ, `1ae08aa` ở Bảng 13, cũng được chạy một lượt trên máy này, ngay trước một lượt của mã mới.

### 10.2 Kết quả của S4

Phần này trả lời câu hỏi thứ nhất. Bảng 18 nêu mọi lượt chạy của S4. Cách đọc: cột "Còn dư" so lượt chậm nhất của dòng với mức 600 giây.

**Bảng 18 - Thời gian của S4 trên trace 1 GB với đủ adapter**

| Cách chạy | Các lượt, giây | Còn dư | Tổng bộ nhớ lúc cao nhất |
|---|---|---|---|
| 4 tiến trình | 363, 383, 360 | 36% | 2,8 GB |
| 4 tiến trình, trên trace mà S3 tạo ra | 406 | 32% | 2,8 GB |
| 2 tiến trình | 504 | 16% | 1,7 GB |
| 4 tiến trình, mã cũ `1ae08aa`, cùng máy | 340 | 43% | 2,7 GB |

Theo Bảng 18, mọi lượt đều dưới 600 giây, nên QR-02 vẫn đạt. Số message giống Bảng 13: 2 205 852, và 2 229 444 trên trace mà S3 tạo ra.

Các lượt với bốn tiến trình chậm hơn trung bình 323 giây của Bảng 13. Phần lớn là do máy: mã cũ cũng mất 340 giây ở đây, so với 319 giây ở buổi trước. Lượt của mã mới chạy ngay sau đó mất 360 giây, tức chậm hơn 6 phần trăm. Mức này ngang với dao động giữa các lượt, và mã cũ chỉ có một lượt. Vì vậy số đo chưa cho biết mã mới có thật sự chậm hơn không; nó chỉ cho biết phần chậm thêm, nếu có, là nhỏ.

### 10.3 Ba stage nối tiếp

Phần này trả lời câu hỏi thứ hai. Bảng 19 so buổi này với Mục 9. Cách đọc: dòng S4 lấy lượt chạy trên trace mà S3 tạo ra, vì sản phẩm đọc trace đó.

**Bảng 19 - S2, S3 và S4 trước và sau khi sửa**

| Stage | Mục 9, giây | Mục 9, bộ nhớ | Buổi này, giây | Buổi này, bộ nhớ |
|---|---|---|---|---|
| S2 Probe, 4 tiến trình | 382 | 10,8 GB | 248 | 3,0 GB |
| S3 Decipher | 341 | 10,9 GB | 104 | 0,6 GB |
| S4 Index, 4 tiến trình | 342 | 2,8 GB | 406 | 2,8 GB |
| Cả ba | 1 065 | 10,9 GB | 758 | 3,0 GB |

Theo Bảng 19, cả ba stage nay mất khoảng 12 phút rưỡi, thay cho khoảng 18 phút, dù máy của buổi này chậm hơn. Bộ nhớ cao nhất giảm hơn ba lần. Khuyến nghị Đ-4 ở Bảng 17, mỗi lúc chỉ nạp một trace 1 GB trên máy 16 GB, chỉ còn cần cho trace có tunnel, như ADR-PSIM-053 đã nêu. S3 vẫn mở đúng 51 116 message trong 40 security context, như Bảng 16.

Hình 4 vẽ thời gian chờ đó. Cách đọc: từ trái sang phải, theo thứ tự chạy.

```mermaid
flowchart LR
    A["S2 Probe<br/>248 giây, 3,0 GB"] --> B["S3 Decipher<br/>104 giây, 0,6 GB"]
    B --> C["S4 Index<br/>406 giây, 2,8 GB"]
```

**Hình 4 - Ba stage trên trace 1 GB, bốn tiến trình**

Theo Hình 4, S4 lại là stage dài nhất, và chiếm hơn một nửa thời gian.

### 10.4 Kết luận và giới hạn

Bảng 20 nêu điều đã rõ và điều còn mở. Cách đọc: cột cuối là work package sẽ trả lời phần còn mở.

**Bảng 20 - Kết luận của R1-22c**

| Điểm | Trạng thái | Việc tiếp theo |
|---|---|---|
| S4 dưới 600 giây cho 1 GB, với đủ adapter | Đạt trên máy bốn nhân, với hai và với bốn tiến trình | — |
| Cùng phép đo trên máy tám nhân, như QR-02 nêu | Chưa đo; chưa có máy | R1-23b, nếu máy staging có tám nhân |
| Trace thật | Chưa đo. Trace này chỉ ghép từ hai trace lab 3a, nên không có message handover hay S10. Mọi adapter đều được nạp, nhưng không phải adapter nào cũng có message để đọc | R1-24b |
| Máy bốn nhân chậm như của R1-09d, hai tiến trình | Ước tính khoảng 700 giây, vượt mức, như Mục 9.2 | Dùng máy tám nhân cho trace 1 GB |

Theo Bảng 20, QR-02 không chặn việc nghiệm thu R1. Hai phần còn mở cần máy thật và trace thật, nên chúng không đo được trên cloud.

**Tổng kết §10.** Việc thêm adapter trong R1 không làm mất mức của QR-02. Một trace 1 GB nay đi qua S2, S3 và S4 trong khoảng 12 phút rưỡi, với nhiều nhất 3,0 GB bộ nhớ.
