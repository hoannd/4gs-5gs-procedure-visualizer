# ADR-PSIM-083 Khối byte gốc, mảnh của message và dạng văn bản của JSON

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-083 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-31 |
| Work package | R1-19d (`PSIM-157`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả bảy điểm ngày 2026-12-31 |
| Bản vá của SAD | Văn bản ở Bảng 4; gom vào bản SAD kế tiếp, không sửa SAD ở pull request này |
| Nguồn | SAD-PSIM-001 bản 1.25, mục C.3.5, C.4.4, C.9.4, E.4.2, E.4.4 và Z.2.5; ADR-PSIM-015, điểm Y-7; ADR-PSIM-025; ADR-PSIM-055 |

## 1. Bối cảnh

Byte của một message không phải lúc nào cũng nằm gọn trong một frame. Message có TLS cần giải mã. Message dài đi trong nhiều frame. Với NAS, S3 sửa frame để Wireshark đọc được. Mục E.4.4 của SAD muốn người xem thấy rõ từng trường hợp đó, và so được frame đã sửa với frame gốc. Mục E.4.2 muốn body JSON có thêm dạng văn bản. SAD nêu ý, nhưng dữ liệu của popup, là Message Detail, chưa có đủ thông tin cho hai việc này. Tài liệu này nêu bảy điểm phải chọn. Owner đã duyệt cả bảy điểm ngày 2026-12-31.

Cách tìm ra: tôi xem câu trả lời thật của sharkd, bản Wireshark 4.6.11, với bốn loại message: message có TLS của trace lab, message SBI có header và body ở hai frame, frame NAS mà S3 đã sửa, và các gói tự tạo có mảnh TCP, SCTP và IP. Không trace lab nào có mảnh TCP, SCTP hoặc IP, nên loại cuối chỉ có gói tự tạo.

Hình 1 vẽ đường đi của các khối byte. Cách đọc: đi từ trái sang phải; mã DS là điểm ở Bảng 1.

```mermaid
flowchart LR
    A["Trace gốc đã gộp"] -->|"S3 sửa frame NAS"| B["Trace dẫn xuất"]
    B -->|"sharkd đọc"| C["S8: khối byte, mảnh DS-2, chỗ của JSON DS-3"]
    A -->|"S8 đọc frame đã bị sửa: DS-1"| C
    C --> D["S9: bộ lọc riêng tư, DS-4"]
    D --> E["Tab Hex: so byte và dòng giải thích, DS-5"]
    D --> F["Tab Decoded: văn bản JSON, DS-6"]
```

**Hình 1 - Đường đi của các khối byte**

Theo Hình 1, chỉ S8 đọc trace gốc. Web không phải đoán: mọi điều nó nói về một khối byte đều có trong Message Detail.

## 2. Quyết định

Bảng 1 nêu bảy điểm. Cách đọc: cột "SAD nói" là ý của bản 1.25; cột "Mã đang làm" là điều đã duyệt.

**Bảng 1 - Bảy điểm đã duyệt**

| Mã | SAD nói | Mã đang làm |
|---|---|---|
| DS-1 | Mục C.3.5: S8 đọc thêm frame gốc và lưu thành khối "Original" | Chỉ làm khi frame có ghi chú của S3 và byte khác thật. Khối 0 khi đó có loại `deciphered`, và trường mới `note` chép ghi chú của S3. Khối `original` đứng cuối các khối của frame, và luôn dài bằng khối 0 |
| DS-2 | Mục E.4.4: tô các mảnh trong frame, và ghi số frame của các mảnh còn lại | Trường mới `fragments` của khối đã ghép: mỗi mảnh có số frame, vị trí trong khối ghép, và chỗ của nó trong frame đang xem. Chỗ đó chỉ có khi byte của mảnh xuất hiện đúng một lần |
| DS-3 | Mục E.4.2: body JSON có dạng văn bản; ADR-PSIM-015 để ngỏ cách đánh dấu | Trường mới `bodies` của Message Detail: khối, vị trí, độ dài và định dạng của mỗi body. Tên field để tìm mảnh và body nằm ở `content/adapters/dissection.yaml`, không ở mã |
| DS-4 | Mục C.9.4: định danh phải được thay ở mọi khối byte | Khối `original` theo khối `deciphered`, từng byte một. Byte giống nhau thì nhận cùng giá trị mới. Byte mà S3 đã sửa thì bị che khi message che nó, và giữ nguyên khi message để lộ nó |
| DS-5 | Mục E.4.4: nút "so với byte gốc" và một dòng giải thích | Một ô đánh dấu, có ở cả hai khối, viền các byte khác và ghi số byte khác. Lựa chọn được nhớ giữa các message. Bấm một byte ở khối gốc thì chọn node ở cùng vị trí |
| DS-6 | Mục E.4.2: dạng văn bản có thụt dòng, chung lựa chọn với cây | Một ô đánh dấu ở tab Decoded, cũng được nhớ. Bốn phím mũi tên đi qua từng tên và giá trị. Web xếp dòng từ byte, không dùng `JSON.parse`, vì mẫu che của bộ lọc có thể đứng ở chỗ JSON cần một số |
| DS-7 | IMP, R1-19d: thử trên message ghép từ nhiều frame và message TLS | `make lab-evidence` xuất bản thêm một pack thứ sáu, cho biến thể `5g/1a`, từ trace lab có TLS |

Theo Bảng 1, ba trường mới đều được phép vắng, nên file cũ vẫn hợp lệ. Hai điểm đáng đọc kỹ nhất là DS-1 và DS-4. DS-1 đổi kết quả của S8, nên số `DECODING_ENGINE_REV` lên 10, và các file `expected/` của trace golden phải ghi lại. DS-4 quyết định điều gì của frame gốc được phép ra khỏi máy.

## 3. Các phương án khác

Bảng 2 so các điểm có lựa chọn thật. Cách đọc: cột cuối nêu lý do không chọn phương án đó.

**Bảng 2 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| DS-1 | Đọc frame gốc cho mọi message, rồi so byte | Phải đọc cả trace gốc ở mỗi lượt S8, dù phần lớn message không đổi |
| DS-1 | Chỉ ghi danh sách byte đã đổi, không ghi cả khối | Người xem không mở được frame gốc như Hình E4-3 của SAD vẽ |
| DS-2 | Web tự đọc cây của tầng TCP hoặc SCTP | Cây đó không có trong Message Detail, và web không được biết tên giao thức |
| DS-3 | Web nhận ra JSON bằng cách thử đọc từng khối | Tốn thời gian mở popup, và nhận nhầm khi byte đã bị che |
| DS-4 | Bộ lọc quét khối gốc như một khối thường | Không node nào chỉ tới khối gốc, nên gần như cả khối bị che, và phép so không còn ý nghĩa |

Theo Bảng 2, các lựa chọn cùng một hướng: việc nặng làm một lần ở S8, còn web chỉ hiện những gì có trong file.

## 4. Giới hạn đã biết

Có bốn giới hạn. Thứ nhất, S3 hiện chỉ mở NAS dùng thuật toán rỗng, nên hai khối thường chỉ khác một byte, là byte có loại security header. Khi R2 giải mã bằng key, cùng mã này sẽ cho thấy cả payload. Thứ hai, chưa trace lab nào có mảnh TCP, SCTP hoặc IP, nên `fragments` chỉ được thử bằng gói tự tạo; hai message SBI ở phép thử của web ghép từ hai frame vì header và body đi riêng. Thứ ba, ghi chú của S3 là tiếng Anh, và popup hiện nguyên văn. Thứ tư, dạng văn bản chỉ có cho JSON; phần NGAP hoặc NAS trong body nhiều phần vẫn xem ở cây.

## 5. Kiểm chứng

Bảng 3 nối mỗi điểm với phép thử của nó. Cách đọc: mỗi dòng là một phép thử mà CI chạy.

**Bảng 3 - Phép thử của mỗi điểm**

| Mã | Phép thử | Dữ liệu |
|---|---|---|
| DS-1 | `test_data_sources.py`, `test_sharkd_message_details_adapter.py`, `make test-golden` | Trace golden của lab |
| DS-2 | `it_data_sources.py` | Gói tự tạo, có mảnh SCTP và mảnh IP |
| DS-3 | `it_data_sources.py`: mỗi body đọc được bằng một bộ đọc JSON | Trace lab `5g/3a` |
| DS-4 | `test_message_filter.py`, ở cả hai chế độ riêng tư | Message giả |
| DS-5, DS-6 | `popup-sources.test.tsx`, `json-text.test.ts`, `make e2e-viewer` | Message giả, và sáu pack của lab |
| DS-7 | `make lab-evidence`, `test_publish_lab_evidence.py` | Trace lab có TLS |

Theo Bảng 3, mọi điểm đều có phép thử, và phần chạy trên trình duyệt dùng dữ liệu thật của lab.

## 6. Hệ quả

Bảng 4 cho văn bản cần đổi trong SAD. Cách đọc: tìm chỗ ở cột thứ hai trong bản 1.25, rồi làm theo cột cuối.

**Bảng 4 - Văn bản cần đổi trong SAD**

| Mã | Chỗ | Văn bản mới |
|---|---|---|
| DS-1 | C03a, mục C.3.5, câu về data source "Original" | Thêm: "Việc này chỉ làm khi frame có ghi chú của S3 và byte khác nhau. Khối của frame khi đó có loại `deciphered`, và mang ghi chú ở trường `note`." |
| DS-2 | E04, mục E.4.4, đoạn cuối | Thêm: "Số frame và chỗ của từng mảnh lấy từ trường `fragments` của khối đã ghép." |
| DS-3 | C04, mục C.4.4, và Z02, mục Z.2.5 | Thêm ba trường `note`, `fragments` và `bodies` vào lược đồ của Message Detail, theo `schemas/message-detail-1.json`. Nêu hai khoá mới `fragment_fields` và `text_bodies` của `dissection.yaml` |
| DS-4 | C09, mục C.9.4 | Thêm: "Khối `original` không có node nào. Mỗi byte của nó theo byte cùng vị trí ở khối `deciphered`; byte mà S3 đã sửa bị che khi message che byte đó." |
| DS-5 | E04, mục E.4.4, đoạn sau Hình E4-3 | Đổi "một nút" thành "một ô đánh dấu, có ở cả hai khối". Thêm: "Tab ghi số byte khác nhau." |
| DS-6 | E04, mục E.4.2, câu về dạng văn bản của JSON | Thêm: "Ô đánh dấu này chỉ có khi Message Detail có `bodies`. Phím mũi tên đi qua từng tên và giá trị." |

Theo Bảng 4, các đổi nằm ở năm part: C03a, C04, C09, E04 và Z02. DS-7 chỉ chạm công cụ của lab, nên SAD không đổi.
