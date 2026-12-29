# ADR-PSIM-024 Gộp nhiều điểm bắt, chỉnh lệch đồng hồ và làm sạch trace

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-024 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-29 |
| Work package | R1-05a (`PSIM-93`), mục 1 đến 6; R1-05b (`PSIM-94`), mục 7 |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan): duyệt cả chín điểm ngày 2026-12-29 |
| Bản vá của SAD | Bản vá chung của đợt 1, dự kiến là SAD-PSIM-001 bản 1.20; văn bản ở Mục 8 |
| Nguồn | SAD-PSIM-001 bản 1.18, mục C.2.2; IMP-PSIM-001 bản 1.4, Bảng 43 |

## 1. Bối cảnh

Một procedure đi qua nhiều giao diện, và mỗi giao diện có thể được bắt trên một máy riêng. Đồng hồ của hai máy hiếm khi trùng nhau. Nếu S1 gộp file mà không chỉnh, một response có thể đứng trước request của nó. Mục C.2.2 của SAD nêu cách làm chung: tìm các gói có ở cả hai điểm, rồi lấy trung vị của các hiệu thời gian. Tài liệu này ghi sáu điểm mà mục đó để ngỏ. Owner đã duyệt cả sáu điểm ngày 2026-12-29.

Cách tìm ra: tôi viết mã theo chữ của SAD, chạy trên trace tổng hợp lệch 750 ms và trên hai trace lab 3a, và ghi lại mỗi chỗ phải chọn. Hình 1 vẽ các bước. Cách đọc: đi từ trên xuống; mã N là điểm ở Bảng 1.

**Hình 1 - Cách S1 tìm độ lệch của một điểm bắt**

```mermaid
flowchart TD
    A["Các file, xếp theo tên điểm bắt"] --> B{"Người dùng đã khai độ lệch của điểm này?"}
    B -->|"Có"| C["Dùng giá trị đã khai, N-6"]
    B -->|"Không"| D["Tìm các gói có ở hai điểm, N-3 và N-4"]
    D --> E{"Có gói chung với một điểm đã biết?"}
    E -->|"Có"| F["Lấy trung vị của các hiệu thời gian"]
    E -->|"Không"| G["Giữ thời gian gốc và báo rõ, N-5"]
    C --> H["editcap -t, lọc user plane, mergecap"]
    F --> H
    G --> H
```

Theo Hình 1, thứ tự các bước giữ đúng Hình C2-1 của SAD: ước lượng, chỉnh, lọc, rồi gộp. Mục 2 nêu từng điểm.

## 2. Quyết định

Bảng 1 nêu sáu điểm. Cách đọc: cột "SAD nói" là chữ hiện có; cột "Mã đang làm" là quyết định; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Sáu điểm đã duyệt ngày 2026-12-29**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| N-1 | "Độ lệch của một điểm bắt", không nêu dấu và đơn vị | Độ lệch thuộc về một điểm bắt, không thuộc về một file. Số dương nghĩa là đồng hồ chạy nhanh hơn; S1 trừ số đó khỏi thời gian của mỗi gói. Đơn vị là nano giây | Khó: số này nằm trong khoá của S1 |
| N-2 | Không nêu đồng hồ nào là mốc | Mốc là điểm bắt có tên đứng đầu theo thứ tự gộp. Khi người dùng đã khai độ lệch của một điểm, các điểm đã khai là mốc | Khó: đổi mốc thì đổi `trace_id` của trace có nhiều điểm bắt |
| N-3 | Gói chung là gói có cùng địa chỉ, `ip.id` và số thứ tự của giao thức truyền tải | TCP và SCTP dùng số thứ tự của chính nó. UDP không có số thứ tự, và nhiều hệ thống gửi `ip.id` bằng 0. Vì vậy với UDP, S1 dùng mã giao dịch của GTPv2-C và PFCP, đọc từ trường `txn` của adapter trong `content/` | Dễ |
| N-4 | Trung vị của các hiệu thời gian | Chỉ dùng gói có đúng một lần ở mỗi điểm. Khi số gói là số chẵn, lấy trung vị thấp, để kết quả luôn là số nguyên và không đổi giữa hai lần chạy | Dễ |
| N-5 | Khi không có gói chung thì nhập tay, hoặc chấp nhận thời gian gốc | S1 không dừng. Nó giữ thời gian gốc, ghi `unknown` vào báo cáo, và CLI nhắc dùng `--clock-offset`. Hai điểm không có gói chung vẫn nối được qua điểm thứ ba | Dễ |
| N-6 | Trace Custodian nhập độ lệch bằng tay, không nêu cách nhập | CLI có `--clock-offset core=0.75`, tính bằng giây. API có `clock_offsets_ns` ở `POST /traces`. Giá trị khai luôn thắng giá trị ước lượng. S1 từ chối tên điểm bắt không có file, và độ lệch trên 100 ngày | Dễ |

Theo Bảng 1, hai điểm cần đọc kỹ là N-1 và N-2, vì chúng quyết định `trace_id`. Trace có một điểm bắt không đổi gì: `trace_id` của hai trace golden giữ nguyên, và `make test-golden` đạt mà không sửa `expected/`.

`ingest-report.json` có thêm ba trường cho mỗi file: nguồn của độ lệch, điểm bắt đã so, và số gói chung. Trace Custodian nhìn số gói chung để biết có nên tin kết quả không. Báo cáo của bản 0.1.0 vẫn đọc được.

## 3. Các phương án khác

Bảng 2 nêu phương án đã xét cho ba điểm có hơn một cách hợp lý.

**Bảng 2 - Phương án khác cho N-2, N-3 và N-5**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| N-2 | Mốc là điểm có nhiều gói nhất | Người dùng khó đoán mốc là điểm nào, nên khó nhập tay |
| N-3 | Thêm tên field vào `content/adapters/probe.yaml` | Đã thử: `adapter_rev` đổi, nên mọi `manifest_id` cũ đổi theo, dù S3 và S4 không dùng field đó. Các tên này cũng đã có sẵn trong adapter |
| N-5 | S1 dừng khi hai điểm không có gói chung | Trường hợp này là bình thường, ví dụ một điểm bắt S6a và một điểm bắt S1-MME. Người dùng sẽ bị chặn dù đồng hồ có thể vẫn đúng |

Theo Bảng 2, các lựa chọn giữ một nguyên tắc: S1 làm được gì thì làm, và nói rõ điều nó không biết.

## 4. Kết quả đo

Bảng 3 nêu kết quả trên trace tổng hợp và trace lab. Cách đọc: mỗi dòng là một phép thử của `make test-component`, trừ dòng cuối là số đo riêng trên máy cloud.

**Bảng 3 - Kết quả của phép ước lượng**

| Đầu vào | Kết quả |
|---|---|
| Hai file tổng hợp lệch 750 ms, thời gian truyền khoảng 0,3 ms, một file mất 6 gói | 34 gói chung; sai số dưới 1 ms |
| Cùng hai file, đổi thứ tự | Cùng `trace_id` |
| Trace 5GS so với chính nó | Độ lệch 0 |
| Trace 4G so với trace 5GS | Không có gói chung, nên không chỉnh |
| File 20 MB, 80.027 gói có số thứ tự | Lượt đọc thêm mất 4,1 giây; phần lọc và gộp mất 4,0 giây; thêm 2,2 giây khi phải chỉnh thời gian |

Theo Bảng 3, phép kiểm của R1-05a đạt. Với trace có nhiều điểm bắt, S1 mất khoảng gấp đôi thời gian. Trace có một điểm bắt không chạy lượt đọc thêm.

## 5. Giới hạn

Bốn giới hạn của cách làm này:

- **Thời gian truyền.** Hiệu thời gian gồm cả thời gian gói đi giữa hai điểm. Sai số lớn nhất bằng thời gian truyền một chiều. Trong mạng lõi, số này thường dưới 1 ms; qua đường truyền xa, nó có thể là vài ms.
- **Đồng hồ trôi.** Theo giả định AS-08, độ lệch là hằng số. S1 không phát hiện đồng hồ trôi dần trong một trace dài.
- **Một điểm thấy mỗi gói hai lần.** Khi một điểm bắt trên cả hai giao diện của một bridge, mọi gói đều lặp, nên không gói nào dùng được theo N-4. Kết quả là `unknown`, và người dùng nhập tay.
- **Bộ nhớ.** S1 giữ một mã băm và một thời điểm cho mỗi gói có số thứ tự. Chưa đo trên file 1 GB có nhiều điểm bắt.

Không giới hạn nào làm mất gói hay đổi nội dung gói. Chúng chỉ làm thời gian kém đúng, và người dùng sửa được bằng cách nhập tay.

## 6. Hệ quả

Bản vá SAD chung của đợt 1 (dự kiến là 1.20) nhận các thay đổi ở Mục 8. R1-05 không mở pull request SAD riêng. Tóm lại, S1 nay gộp được nhiều điểm bắt với đồng hồ khác nhau. Mục 7 nêu phần còn lại của R1-05.

## 7. Bổ sung của R1-05b: mảnh IP và ngữ cảnh NAS

R1-05b sửa ba giới hạn mà ADR-PSIM-007 để lại ở Bảng 4 của nó. Giới hạn đầu chạm tới dữ liệu cá nhân, nên phải sửa trước khi nhận trace thật. Bảng 4 nêu ba điểm. Owner đã duyệt cả ba ngày 2026-12-29. Cách đọc như Bảng 1.

**Bảng 4 - Ba điểm của R1-05b, đã duyệt ngày 2026-12-29**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| N-7 | S1 bỏ gói G-PDU, giữ End Marker. Không nói tới gói bị chia mảnh IP | Bộ lọc chạy khi tshark không ghép mảnh, nên nó bỏ mảnh đầu của G-PDU. Sau đó S1 bỏ mọi mảnh không còn nối được với mảnh đầu của nó. Luật này áp cho cả IPv4 và IPv6 | Khó: trace có mảnh IP sẽ có `trace_id` khác |
| N-8 | Không nói tới một frame có message của hai UE | Probe đọc cây của riêng các frame đó, và chia field theo từng message S1AP hoặc NGAP. Mỗi NAS thuộc về UE của message chứa nó | Dễ |
| N-9 | Một ngữ cảnh kéo dài tới Security Mode Command kế tiếp của cùng UE | Command gửi lại không mở ngữ cảnh mới. Nó là "gửi lại" khi cùng thuật toán, cùng định danh bộ key, và chưa có message mã hoá nào sau command trước. Bản sao từ điểm bắt thứ hai được nhận ra vì giống từng byte | Dễ |

Theo Bảng 4, N-7 có một hệ quả cần biết: khi mảnh đầu của một gói signalling bị mất lúc bắt, S1 cũng bỏ các mảnh còn lại của gói đó. Không công cụ nào đọc được các mảnh này, và không thể biết chúng có phải dữ liệu của người dùng hay không. Vì vậy cách an toàn là bỏ.

Hình 2 vẽ luật N-7. Cách đọc: đi từ trên xuống; mỗi gói hoặc mảnh đi tới một trong hai ô cuối.

**Hình 2 - S1 giữ hay bỏ một gói**

```mermaid
flowchart TD
    A["Một frame của file gốc"] --> B{"Bộ lọc nhận ra G-PDU?"}
    B -->|"Có"| X["Bỏ"]
    B -->|"Không"| C{"Là mảnh IP không phải mảnh đầu?"}
    C -->|"Không"| Y["Giữ"]
    C -->|"Có"| D{"Nối liền được với một mảnh đầu đã giữ?"}
    D -->|"Có"| Y
    D -->|"Không"| X
```

Theo Hình 2, mảnh đầu quyết định cho cả gói. Bảng 5 nêu kết quả thử. Cách đọc: mỗi dòng là một nhóm phép thử trong `make test-component`.

**Bảng 5 - Kết quả của R1-05b**

| Đầu vào | Kết quả |
|---|---|
| G-PDU chia thành nhiều mảnh, IPv4 và IPv6, đủ mảnh hoặc mất một mảnh, theo hai thứ tự | Không còn byte nào của người dùng. Gói GTPv2-C chia mảnh ở cùng hai địa chỉ còn nguyên |
| Một frame có Security Mode Command của hai UE, một frame có ba NAS của hai UE | Hai ngữ cảnh, đúng thuật toán và đúng số message |
| Command gửi lại một lần, và một bản sao đến sau câu trả lời | Một ngữ cảnh |

Theo Bảng 5, phép kiểm của R1-05b đạt. Còn hai giới hạn. Khi một message đã nêu hai định danh của cùng loại, ví dụ định danh cũ trong handover, Probe vẫn không đoán. Khi mạng gửi lại command với số thứ tự mới ngay sau khi UE đã trả lời, báo cáo vẫn có thể thừa một dòng; việc này hiếm.

## 8. Văn bản cần đổi trong SAD

Mục này dành cho người viết bản vá SAD. Nó nêu đúng chỗ và đúng chữ, để không phải suy ra từ Bảng 1 và Bảng 4. Tôi đã đối chiếu các đoạn gốc với SAD bản 1.18. Nếu bản vá xuất phát từ bản mới hơn, hãy tìm theo tên đoạn. Bảng 6 liệt kê các chỗ. Cách đọc: cột "Điểm" cho biết quyết định mà chỗ đó ghi lại.

**Bảng 6 - Các chỗ của SAD cần sửa**

| Mã | File của SAD | Chỗ sửa | Điểm |
|---|---|---|---|
| V-1 | `C01_Tong_quan_pipeline_va_nhan_trace.md` | C.2.2, đoạn "Lệch đồng hồ" | N-1 đến N-6 |
| V-2 | `C01_Tong_quan_pipeline_va_nhan_trace.md` | C.2.2, đoạn "Lọc user plane" | N-7 |
| V-3 | `C03a_Giai_ma_bao_mat_NAS.md` | C.3.2, đoạn sau Bảng C3-2 | N-8 |
| V-4 | `C03a_Giai_ma_bao_mat_NAS.md` | C.3.2, đoạn "Ngữ cảnh bảo mật NAS" | N-9 |
| V-5 | `B04_Kien_truc_ma_nguon.md` | Bảng B4-2, dòng `ForMergingCaptures` | N-1, N-3 |
| V-6 | `B05_Mo_hinh_du_lieu_mien.md` | Cây thư mục, dòng `ingest-report.json` | N-5 |
| V-7 | `B07_Hop_dong_API_va_dinh_dang.md` | Bảng B7-3, dòng "Tải trace" | N-6 |

Theo Bảng 6, có bảy chỗ trong năm file. Hình C2-1, Bảng C1-2 và Bảng C3-2 giữ nguyên. Văn bản của từng chỗ như sau.

**V-1.** Giữ ba câu đầu của đoạn, tới hết "...sau khi gộp." Thay phần còn lại của đoạn bằng:

> Stage ước lượng độ lệch bằng các gói xuất hiện ở cả hai điểm: cùng địa chỉ, cùng `ip.id`, cùng số thứ tự của giao thức truyền tải. UDP không có số thứ tự, nên với UDP, stage dùng mã giao dịch của GTPv2-C và PFCP, đọc từ trường `txn` của adapter. Chỉ gói có đúng một lần ở mỗi điểm được dùng. Độ lệch thuộc về một điểm bắt, tính bằng nano giây; số dương nghĩa là đồng hồ chạy nhanh, và stage trừ số đó khỏi thời gian của mỗi gói. Giá trị ước lượng là trung vị của các hiệu thời gian; khi số gói là số chẵn, stage lấy trung vị thấp. Mốc là điểm bắt có tên đứng đầu theo thứ tự gộp, hoặc là các điểm mà Trace Custodian đã khai độ lệch. Hai điểm không có gói chung vẫn nối được qua điểm thứ ba. Giả định AS-08 coi độ lệch là hằng số trong một trace.
>
> **Khi không ước lượng được.** Stage không dừng. Nó giữ thời gian gốc và ghi nguồn `unknown` vào `ingest-report.json`. Trace Custodian nhập độ lệch bằng tay, qua `--clock-offset` của CLI, tính bằng giây, hoặc `clock_offsets_ns` của API. Giá trị khai luôn thắng giá trị ước lượng. Stage từ chối tên điểm bắt không có file và độ lệch trên 100 ngày. Các điểm này được chốt ở ADR-PSIM-024, điểm N-1 đến N-6.

**V-2.** Thêm vào cuối đoạn "Lọc user plane":

> Gói bị chia mảnh IP cần thêm một luật, vì chỉ mảnh đầu có header GTP-U. Bộ lọc chạy khi tshark không ghép mảnh, nên nó bỏ mảnh đầu của G-PDU. Sau đó stage bỏ mọi mảnh IPv4 hoặc IPv6 không nối liền được với một mảnh đầu đã giữ. Hệ quả: khi mảnh đầu của một gói signalling bị mất lúc bắt, các mảnh còn lại của gói đó cũng bị bỏ. Luật này được chốt ở ADR-PSIM-024, điểm N-7.

**V-3.** Thêm vào cuối đoạn bắt đầu bằng "Theo Bảng C3-2, Probe gắn mỗi Security Mode Command":

> Khi một frame có message của hai UE, Probe đọc cây của riêng frame đó và chia field theo từng message S1AP hoặc NGAP. Mỗi NAS thuộc về UE của message chứa nó. Luật này được chốt ở ADR-PSIM-024, điểm N-8.

**V-4.** Thêm vào sau câu "Một ngữ cảnh bắt đầu ở một Security Mode Command và kéo dài tới Security Mode Command kế tiếp của cùng UE, hoặc tới cuối trace.":

> Command gửi lại không mở ngữ cảnh mới. Một command là gửi lại khi nó có cùng thuật toán và cùng định danh bộ key với command trước, và chưa có message mã hoá nào sau command trước. Bản sao từ điểm bắt thứ hai cũng không mở ngữ cảnh mới; Probe nhận ra nó vì PDU giống từng byte. Luật này được chốt ở ADR-PSIM-024, điểm N-9.

**V-5.** Thay cột mô tả của dòng `ForMergingCaptures` bằng:

> Kiểm file tải lên, đọc dấu của từng gói để so đồng hồ, chỉnh thời gian, lọc user plane, gộp file, và đọc dãy gói để tính `trace_id`

Cột công nghệ của dòng này thành "capinfos, tshark, editcap, mergecap". Số port ở Bảng B4-2 không đổi.

**V-6.** Thay chú thích của dòng `ingest-report.json` bằng:

> kết quả của S1: từng file gốc, số gói giữ lại, số gói bị cắt, độ lệch đồng hồ, nguồn của độ lệch và số gói chung

**V-7.** Thêm vào cuối cột ghi chú của dòng "Tải trace":

> ; `clock_offsets_ns` là trường tuỳ chọn, khai độ lệch đồng hồ của từng điểm bắt

Tóm lại, bảy chỗ này chỉ ghi lại điều mã đang làm. Khi Owner đổi một điểm, văn bản của chỗ tương ứng ở Bảng 6 phải đổi theo trước khi vào SAD.
