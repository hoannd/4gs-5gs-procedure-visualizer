# ADR-PSIM-005 Công cụ của DSL cho scenario

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-005 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-28 |
| Work package | R0-10a (`PSIM-18`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả mười điểm ngày 2026-12-28 |
| Bản vá của SAD | SAD-PSIM-001 bản 1.3 |

## 1. Bối cảnh

R0-10a viết công cụ kiểm và build nội dung: lược đồ của các file YAML, lệnh `psim scenario`, lệnh `psim spec build` và `make spec-check`. SAD-PSIM-001 đã nêu phần lớn các luật ở chương D.1, D.5, D.6 và Phụ lục Z.2. Khi viết mã, có mười điểm mà SAD chưa nêu, hoặc nêu mà chưa đủ để viết mã. Tài liệu này ghi mười điểm đó, cách mã đang làm, và lý do. Owner đã duyệt cả mười điểm ngày 2026-12-28.

Cách tìm ra các điểm này giống ADR-PSIM-001: tôi viết mã theo chữ của SAD, và ghi lại mỗi chỗ phải chọn. Mỗi lựa chọn đã có trong mã và có test. Cột "SAD nói" ở Bảng 1 trích bản 1.2, trước khi được vá. Nội dung thật của 3a, ở R0-10b, được viết theo các luật này.

Hình 1 vẽ đường đi của một file nội dung, và cho biết mỗi điểm nằm ở đâu. Cách đọc: đi từ trên xuống; mã trong ngoặc là mã của điểm ở Bảng 1.

```mermaid
flowchart TB
    SRC["File YAML trong content"] --> READ["Đọc YAML, giữ số dòng - P-1"]
    READ --> L1["Lớp 1: lược đồ - P-2, P-3"]
    L1 --> L2["Lớp 2: tham chiếu - P-4, P-5"]
    L2 --> L3["Lớp 3: ý nghĩa - P-6, P-7"]
    L3 --> L4["Lớp 4: ổn định"]
    L4 --> Q{"Có lỗi?"}
    Q -->|"Có"| STOP["Dừng, in file và số dòng"]
    Q -->|"Không"| OUT["Ghi publish/scenario và publish/spec - P-8, P-9"]
    L4 --> PRE["Xem thử - P-10"]
```

**Hình 1 - Đường đi của một file nội dung**

Hình 1 cho thấy một lớp chỉ chạy khi các lớp trước không có lỗi. Một cảnh báo không dừng việc build.

## 2. Quyết định

Bảng 1 nêu mười điểm. Cách đọc: cột "SAD nói" là chữ hiện có; cột "Mã đang làm" là quyết định; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Mười điểm đã duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| P-1 | D.1.1: không có cơ chế include, đoạn lặp lại được chép vào từng file. Không nói về alias của YAML | Từ chối alias và merge key, vì chúng là một dạng include. Từ chối ngày và khoá dạng số khi không có dấu nháy, vì JSON không có chúng | Dễ |
| P-2 | Z.2.1: một step chấp nhận trường lạ | Từ chối trường lạ trong step, nên lỗi gõ tên trường được báo ngay. Đây là chỗ duy nhất chặt hơn lược đồ của SAD | Dễ |
| P-3 | Chưa có lược đồ cho `pack.yaml`, bảng giao diện, `sources.yaml` và các file đã build | Thêm lược đồ cho cả bốn. Bảng giao diện là `content/adapters/interfaces.yaml`: mỗi giao diện nêu các cặp loại node mà nó nối | Dễ trong R0 |
| P-4 | Bảng D1-8: `counterpart` và `same_as` phải tồn tại. D.6.1: mỗi biến thể một pull request | Khi cả file biến thể đích chưa có thì chỉ cảnh báo. Khi file đã có mà step không có thì là lỗi | Dễ |
| P-5 | D.5: Spec Entry do bộ sinh tạo ra, theo bảy bước của Bảng D5-5 | Trong R0, người viết entry bằng tay ở `content/spec-catalog/entries/`. `psim spec build` chỉ làm bước 5 và bước 7. Bộ sinh thuộc work package C2 của R1 | Dễ |
| P-6 | Bảng D1-8: timer được bật phải có lúc dừng hoặc hết hạn, trừ khi nó chạy tiếp sang biến thể khác. Không nói cách ghi ngoại lệ | Thêm trường tuỳ chọn `carries_over: true` cho step `timer` | Dễ |
| P-7 | Bảng D1-8: signature và các bước phải khớp nhau | Kiểm một chiều: message mà signature đòi phải là một step bắt buộc, và phải có step cho điểm đầu và điểm cuối. Một step không cần có trong signature, vì signature ngắn có chủ ý (C.7.1) | Dễ |
| P-8 | B.7.4: kết quả build nằm trong thư mục mang `content_rev` | `content_rev` là commit của Git. Khi cây làm việc có thay đổi chưa commit, nó có đuôi `-dirty`. Build lại cùng commit mà khác nội dung thì báo lỗi, không ghi đè | Dễ |
| P-9 | Bảng B4-2: `ForRetrievingContent` đọc nội dung đã build | Thêm port `ForRetrievingContentSources` để đọc file mà người viết soạn, trong context Authoring | Dễ |
| P-10 | Hình D6-1: CI dựng bản xem thử cho mỗi thay đổi, bằng renderer của sản phẩm. Renderer có ở R0-13 | `psim scenario preview` in hình Mermaid, chạy trên máy người viết. Bản xem thử của CI làm sau khi có renderer | Dễ |

Theo Bảng 1, không điểm nào khó đổi trong R0. Hai điểm ảnh hưởng nhiều nhất tới người viết nội dung là P-2 và P-4. P-2 làm công cụ chặt hơn SAD; P-4 làm nó lỏng hơn, để hai biến thể đối ứng không phải nằm chung một pull request.

## 3. Các phương án khác

Phần này nêu phương án đã xét cho ba điểm có cái giá rõ nhất. Bảng 2 so các phương án.

**Bảng 2 - Phương án khác cho P-2, P-4 và P-7**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| P-2 | Chấp nhận trường lạ, đúng chữ của Z.2.1 | `optinal: true` sẽ qua mọi phép kiểm, và step thành bắt buộc mà không ai biết |
| P-4 | Báo lỗi khi biến thể đối ứng chưa có file | Biến thể đầu tiên của mỗi cặp không bao giờ build được |
| P-7 | Đòi mọi step bắt buộc phải có trong signature | Ví dụ 4g/3a và signature `4g/s1-release` của chính SAD sẽ không qua |

Bảng 2 cho thấy mỗi phương án khác đều chặn một ca dùng thật, hoặc để lọt một lỗi thật.

## 4. Phần chưa làm

R0-10a làm các quy tắc của Bảng D1-8, và hai dòng "Bản chép", "Signature" của Bảng D6-3. Các dòng còn lại của Bảng D6-3 chưa có: story, `counterpart` đối xứng, trình bày, lời giải thích, thuật ngữ và ảnh chụp. Chúng cần nhiều biến thể hoặc cần renderer. Lệnh `psim scenario verify` của mục D.6.4 cũng chưa có; hàm tính `step_hash` đã có, và cho đúng giá trị của ví dụ trong SAD.

Ví dụ 4g/3a của mục D.1.8 nằm ở `test/content/example/`, không ở `content/`. Lý do là các số clause của nó chưa được đối chiếu với spec. Nội dung thật là việc của R0-10b.

## 5. Hệ quả

Mã của R0-10a không đổi. SAD-PSIM-001 bản 1.3 vá các mục B.4.2, D.1.1, D.1.4, D.1.7, D.5.6, D.6.1, Z.2.1 và Z.2.10, và thêm mục Z.2.12. R0-10b viết nội dung thật theo bản này.
