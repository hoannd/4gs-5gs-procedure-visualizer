# ADR-PSIM-024 Gộp nhiều điểm bắt và chỉnh lệch đồng hồ

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-024 |
| Version | 0.1 |
| Status | Proposed |
| Date | 2026-12-29 |
| Work package | R1-05a (`PSIM-93`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), chưa duyệt |
| Nguồn | SAD-PSIM-001 bản 1.18, mục C.2.2; IMP-PSIM-001 bản 1.4, Bảng 43 |

## 1. Bối cảnh

Một procedure đi qua nhiều giao diện, và mỗi giao diện có thể được bắt trên một máy riêng. Đồng hồ của hai máy hiếm khi trùng nhau. Nếu S1 gộp file mà không chỉnh, một response có thể đứng trước request của nó. Mục C.2.2 của SAD nêu cách làm chung: tìm các gói có ở cả hai điểm, rồi lấy trung vị của các hiệu thời gian. Tài liệu này ghi sáu điểm mà mục đó để ngỏ, để Owner duyệt.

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

## 2. Đề xuất

Bảng 1 nêu sáu điểm. Cách đọc: cột "SAD nói" là chữ hiện có; cột "Mã đang làm" là đề xuất; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Sáu điểm chờ duyệt**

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

Khi được duyệt, bản vá SAD kế tiếp sửa mục C.2.2 theo Bảng 1, Bảng B4-2 (port `ForMergingCaptures` có thêm phép đọc dấu của gói) và mục B.7.3 (`clock_offsets_ns`). R1-05b sẽ thêm vào tài liệu này phần bỏ mảnh IP của user plane. Tóm lại, S1 nay gộp được nhiều điểm bắt với đồng hồ khác nhau, và Owner cần quyết định sáu điểm ở Bảng 1.
