# ADR-PSIM-064 Lệnh xoá trace

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-064 |
| Version | 0.1 |
| Status | Proposed |
| Date | 2026-12-31 |
| Work package | R1-13e (`PSIM-238`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), chưa duyệt |
| Bản vá của SAD | Chưa làm; văn bản ở Mục 6 |
| Nguồn | SAD-PSIM-001 bản 1.22, mục C.1.5, C.9.4, G.1.2, G.1.3 và G.2.2; ADR-PSIM-026, 054, 059, 062 |

## 1. Bối cảnh

Trace là dữ liệu nhạy cảm nhất của PSIM. Trước khi PSIM nhận trace thật đầu tiên ở R1-24a, phải có một lệnh xoá được nó. SAD nêu những gì phải mất và những gì ở lại. SAD để ngỏ chín điểm: ai được xoá, xoá theo thứ tự nào, và làm gì với phần còn nối với trace. Tài liệu này nêu cách mã đang làm ở chín điểm đó.

Hình 1 vẽ thứ tự của lệnh `psim trace purge`. Cách đọc: đi từ trên xuống; mỗi hình thoi là một chỗ lệnh có thể dừng mà chưa xoá gì.

**Hình 1 - Thứ tự của một lần xoá**

```mermaid
flowchart TD
    START["psim trace purge"] --> ROLE{"Người gọi có quyền?"}
    ROLE -->|"Không"| STOP["Dừng, chưa xoá gì"]
    ROLE -->|"Có"| JOB{"Có job của trace đang chạy?"}
    JOB -->|"Có"| STOP
    JOB -->|"Không"| AUDIT["Ghi audit event"]
    AUDIT --> RAW["Gỡ pack raw khỏi chỗ người xem đọc"]
    RAW --> KEY["Xoá key và bí mật của trace"]
    KEY --> FILES["Xoá file trace và kết quả giải mã"]
    FILES --> PACKS["Xoá job và file của các pack không giữ"]
    PACKS --> ROWS["Xoá mọi dòng của catalog, đặt trạng thái purged"]
```

Theo Hình 1, trạng thái `purged` được ghi sau cùng, nên nó có nghĩa là mọi thứ đã mất. Nếu lệnh bị ngắt ở giữa, trace chưa phải `purged`, và chạy lại cùng lệnh thì xoá tiếp.

## 2. Quyết định

Bảng 1 nêu chín điểm. Cách đọc: cột "SAD nói" là điều có ở SAD 1.22; cột "Mã đang làm" là đề xuất, chưa có hiệu lực cho tới khi Owner duyệt.

**Bảng 1 - Chín quyết định đề xuất**

| Mã | SAD nói | Mã đang làm |
|---|---|---|
| Y-1 | Trace Custodian yêu cầu xoá. Bảng G1-4 không có dòng này | Trace Custodian có tên trong danh sách của trace, hoặc Admin, xoá được. Người khác thì không, kể cả với trace `lab` |
| Y-2 | Chỉ trace `archived` mới sang `purged` | Xoá được từ mọi trạng thái, vì R1 chưa có trạng thái `archived` |
| Y-3 | Không nêu thứ tự | Thứ tự của Hình 1. Audit đứng trước, trạng thái `purged` đứng cuối |
| Y-4 | Không nêu | Job đang chạy thì lệnh từ chối. Job đang chờ thì lệnh huỷ |
| Y-5 | Pack `pseudonymized` đã xuất bản ở lại | Đúng vậy. Pack `raw`, pack đã duyệt mà chưa xuất bản, và pack đã gỡ đều bị xoá |
| Y-6 | Dòng của pack nối với instance và Decode Manifest | Dòng của pack nối thẳng với trace. Migration 0010 thêm cột `trace_id` và bỏ hai khoá ngoại cũ |
| Y-7 | `purged` là trạng thái cuối | PSIM từ chối nhận lại đúng các gói tin đó, và từ chối thêm key, topology, bí mật hoặc job giải mã cho trace đã xoá |
| Y-8 | "Key của trace" bị xoá | Xoá key có phạm vi là trace đó. Key của SIM thử dùng cho nhiều trace thì giữ, theo hạn riêng của nó |
| Y-9 | Không nêu | Lệnh hiện những gì sẽ mất rồi hỏi lại. `--yes` bỏ câu hỏi. `--reason` là bắt buộc và đi vào audit |

Theo Bảng 1, Y-1, Y-5 và Y-7 là ba điểm người dùng thấy rõ nhất. Y-6 là thay đổi duy nhất của lược đồ cơ sở dữ liệu.

Lý do của các điểm khó thấy:

- **Y-1.** Trace Custodian là người chịu trách nhiệm về trace, nên xoá được trace của mình. Admin cần quyền này khi Trace Custodian không còn làm việc. Admin vẫn không đọc được trace. Khi một người giữ cả hai vai, audit ghi vai Trace Custodian nếu họ có tên trong danh sách.
- **Y-3.** Một lần xoá không có dấu vết thì tệ hơn một dấu vết của lần xoá dở dang. Key và bí mật mất trước file, vì không có chúng thì phần còn lại khó đọc hơn. Catalog mất sau cùng, vì nó cho biết có những file nào.
- **Y-5.** Pack đã duyệt mà chưa xuất bản thì chưa ai xem, nên không ai mất gì. Khi pack `raw` đang che một pack `pseudonymized` cũ hơn, pack cũ hiện trở lại, theo ADR-PSIM-059.
- **Y-6.** Instance và Decode Manifest phải mất, vì kết quả tương quan có thể chứa định danh thật. Với khoá ngoại cũ thì pack không ở lại được.
- **Y-7.** `trace_id` là mã băm của gói tin, nên cùng một file luôn cho cùng một mã. Nhận lại sẽ làm audit log nói rằng trace đã mất trong khi nó còn đó.

## 3. Kết quả kiểm

Mục này nêu bằng chứng cho điều kiện nghiệm thu ở Bảng 45 của IMP. Phép thử dùng PostgreSQL thật và file thật trên máy cloud, với dữ liệu mẫu của test.

Bảng 2 nêu ba điều kiện. Cách đọc: mỗi dòng là một điều kiện và cách phép thử kiểm nó.

**Bảng 2 - Ba điều kiện nghiệm thu**

| Điều kiện | Cách kiểm | Kết quả |
|---|---|---|
| Chỉ còn dòng `purged`, audit event và pack `pseudonymized` | Mọi bảng của catalog có dữ liệu trước khi xoá. Sau đó đếm mọi bảng và liệt kê mọi file | Đạt |
| Ngắt giữa chừng rồi chạy lại thì xoá tiếp | Dừng lệnh trước từng bước ghi hoặc xoá, rồi chạy lại | Đạt ở mọi bước |
| Chạy thêm một lần không gây lỗi | Chạy lần hai và lần ba | Đạt, và audit không có thêm sự kiện |

Theo Bảng 2, cả ba điều kiện đạt trong `make test-database`. Phép thử đầu cũng trượt khi sau này có người thêm một bảng mà quên việc xoá, vì nó đòi mọi bảng phải có dữ liệu.

## 4. Các phương án khác

Bảng 3 nêu các phương án không chọn. Cách đọc: mỗi dòng là một phương án cho một điểm của Bảng 1.

**Bảng 3 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| Y-1 | Mọi Trace Custodian xoá được trace `lab` | Một người xoá được trace của người khác, và không ai lấy lại được |
| Y-4 | Dừng job đang chạy | Job có thể ghi thêm file sau khi bị dừng |
| Y-6 | Giữ dòng instance và manifest, xoá nội dung bên trong | Mỗi cột mới về sau lại có thể giữ dữ liệu của trace |
| Y-6 | Xoá luôn dòng của pack, chỉ giữ file | Không gỡ được pack đó nữa |
| Y-7 | Cho nhận lại trace đã xoá | Một file còn trong thư mục cũ có thể quay lại do nhầm |

Theo Bảng 3, các phương án khác ít việc hơn, nhưng mỗi phương án làm mất dữ liệu nhầm hoặc để sót dữ liệu.

## 5. Hệ quả và giới hạn

Phần này nêu điều người vận hành và các work package sau cần biết.

- **Bản sao lưu.** Trace còn trong bản sao lưu cho tới khi bản đó hết hạn, đúng như SAD mục G.2.2. Khôi phục một bản cũ thì phải chạy lại lệnh xoá.
- **Dòng của trace ở lại.** Dòng `purged` còn mã trace, loại trace, tên điểm bắt, giờ đầu, giờ cuối và số frame. Nó không có định danh thuê bao.
- **Stage chạy bằng dòng lệnh.** Lệnh chỉ thấy job trong hàng đợi. Nếu ai đó đang chạy `psim index` bằng tay trên cùng trace, stage đó có thể ghi thêm file. Chạy lại lệnh xoá thì các file đó cũng mất.
- **File tải lên của S1 bị lỗi.** File này chưa thành trace nên chưa có mã trace, và lệnh này không xoá nó.
- **Phần sót của chương trình bị tắt đột ngột.** Mỗi lần xoá cũng dọn thư mục `.staging`, nơi một bản sao dở dang của trace có thể còn lại. Worker cũng xoá file tải lên khi job đã có kết quả.
- **Key của một phiên NAS.** SAD có ví dụ về key với phạm vi là một phiên NAS. R1 chưa lưu loại key đó. Khi R2 thêm nó, phạm vi phải có mã trace, để lệnh này tìm thấy.
- **Ngoài phạm vi.** Tự xoá khi hết hạn giữ, và xoá qua REST API, không thuộc work package này.

Giới hạn cần nhớ nhất là bản sao lưu: lệnh này không chạm tới chúng.

## 6. Văn bản cần đổi trong SAD

Bảng 4 nêu các câu cần đổi, để người viết bản vá SAD chép vào sau khi tài liệu này được duyệt. Cách đọc: "Thêm" nghĩa là giữ câu cũ và viết câu mới ngay sau nó.

**Bảng 4 - Câu cần đổi trong SAD**

| Điểm | Vị trí | Đổi thành |
|---|---|---|
| Y-1 | Bảng G1-4, sau dòng "Nhập key; gán key" | Thêm dòng "Xoá trace": Trace Custodian "Có, với trace của mình", Admin "Có", ba vai kia "Không" |
| Y-2 | Hình C1-2 | Thêm hai mũi tên tới `purged`: từ `ingested` và từ `decoded`, nhãn "Trace Custodian hoặc Admin yêu cầu xoá" |
| Y-3, Y-4, Y-7 | Mục C.1.5, cuối danh sách quy tắc | Thêm: "Xoá theo thứ tự: audit, pack `raw`, key và bí mật, file, rồi catalog. Trạng thái `purged` được ghi sau cùng, nên lệnh bị ngắt thì chạy lại được. Trace có job đang chạy thì không xoá được. Trace đã xoá không nhận lại được." |
| Y-5 | Mục G.1.3, đoạn "Vòng đời" | Đổi "và pack `raw`" thành "pack `raw`, và pack chưa xuất bản hoặc đã gỡ" |
| Y-6 | Bảng của `evidence_pack` ở mục B.5 | Thêm `trace_id`, khoá ngoại tới `trace`. `instance_id` và `manifest_id` không còn là khoá ngoại |
| Y-8 | Mục G.1.3, đoạn "Vòng đời" | Thêm: "Key dùng cho nhiều trace giữ hạn riêng của nó." |

Theo Bảng 4, phần lớn thay đổi là thêm chi tiết. Chỉ Y-2 và Y-6 đổi điều SAD đang nói.
