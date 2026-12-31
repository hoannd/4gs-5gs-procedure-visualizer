# ADR-PSIM-063 Gói mang đi: bản sao để xem pack khi không có mạng

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-063 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-31 |
| Work package | R1-12d (`PSIM-122`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả sáu điểm ngày 2026-12-31 |
| Bản vá của SAD | Chưa làm; văn bản ở Mục 6 |
| Nguồn | SAD-PSIM-001 bản 1.22, mục B.7.4, C.9.5, D.5.8, E.1.2, E.4.5, G.1.2; IMP-PSIM-001 mục 7.1; ADR-PSIM-034, 059, 061 |

## 1. Bối cảnh

Gói mang đi là một file nén để xem PSIM ở nơi không nối được với máy chủ, ví dụ một lớp học. SAD đã nêu ba điều: gói gồm static publish root và bản build của web, chỉ có pack `pseudonymized`, và có tuỳ chọn bỏ `spec/`. SAD để ngỏ cách người học mở gói, cách làm gói trên máy chủ, và cách tab Spec biết số clause khi `spec/` không còn. Tài liệu này nêu cách mã đang làm ở các điểm đó.

Hình 1 vẽ đường đi của gói. Cách đọc: đi từ trái sang phải; ô bên trái nằm trên máy chủ, ô bên phải nằm trên máy của người học.

**Hình 1 - Từ máy chủ tới máy không có mạng**

```mermaid
flowchart LR
    PUB["Thư mục publish"] --> CMD["psim pack export"]
    APP["Bản build web trong image worker"] --> CMD
    CMD --> CHECK{"Mọi pack là pseudonymized và đúng mã băm?"}
    CHECK -->|"Không"| STOP["Lệnh dừng, không có file"]
    CHECK -->|"Có"| ZIP["Một file ZIP"]
    ZIP --> START["start.py trên máy người học"]
    START --> WEB["Trình duyệt, địa chỉ 127.0.0.1"]
```

Theo Hình 1, việc kiểm nằm trên máy chủ, trước khi có file. Máy của người học chỉ đọc file.

## 2. Quyết định

Bảng 1 nêu sáu điểm. Cách đọc: cột "SAD nói" là điều có ở SAD 1.22; cột "Mã đang làm" là quyết định mà Owner đã duyệt ngày 2026-12-31.

**Bảng 1 - Sáu điểm đã duyệt**

| Mã | SAD nói | Mã đang làm |
|---|---|---|
| PC-1 | Một file nén, mở bằng một web server tối giản | File ZIP có thư mục `site/` và chương trình `start.py`. Máy người học cần Python 3.8 trở lên. `start.py` chỉ nghe ở `127.0.0.1` |
| PC-2 | Bản build có chế độ đặt route sau dấu thăng | Gói dùng chế độ đó. Image worker mang sẵn bản build này, nên máy chủ làm được gói mà không cần Internet |
| PC-3 | Lệnh từ chối khi có pack `raw` được chọn | Mặc định lấy mọi pack chưa bị thay. `--pack` chọn từng pack. Lệnh kiểm cả chỉ mục, `pack.json` và mã băm của từng file |
| PC-4 | Tuỳ chọn bỏ thư mục `spec/`; tab Spec chỉ còn tên message, số clause và link | `--without-spec` giữ `spec/`, nhưng xoá mọi IE khỏi từng entry. Còn lại tên message, tài liệu, phiên bản và clause |
| PC-5 | Không nêu | File của pack được chép nguyên, nên tên người chuẩn bị và người duyệt đi theo gói |
| PC-6 | Đóng gói mang đi là một sự kiện của audit | Lệnh chưa kiểm vai và chưa ghi audit. R1-14b làm, cùng với `psim pack withdraw` |

Theo Bảng 1, PC-4 và PC-5 là hai điểm cần xem kỹ nhất, vì chúng quyết định thứ gì ra khỏi tổ chức. PC-1 đặt một yêu cầu lên máy của người học.

Lý do của các điểm khó thấy:

- **PC-1.** Trình duyệt không cho một trang mở thẳng từ file nạp mã và dữ liệu. Vì vậy cần một web server. `start.py` chỉ dùng thư viện chuẩn, và tự đặt kiểu của file `.js`, vì Windows có thể khai kiểu khác và trang sẽ trống.
- **PC-3.** Pack đã bị thay không có ích cho người học. Deep link tới nó cũng không dùng chung được giữa máy chủ và gói.
- **PC-4.** Số clause chỉ có trong Spec Entry. Nếu bỏ cả thư mục thì tab Spec không còn gì để hiện. File `config.json` của gói có trường `spec_details` để web biết rằng danh sách IE bị bỏ. Web không đoán điều đó từ danh sách rỗng, vì mười entry của catalog thật sự không có IE.

## 3. Phép thử

Mục này nêu cách kiểm tiêu chí của IMP. `make portable` làm hai gói từ hai pack lab, một gói đủ và một gói `--without-spec`. Hình 2 vẽ cách mở. Cách đọc: khung là một mạng của Docker chỉ có loopback.

**Hình 2 - Mở gói trong container không có mạng**

```mermaid
flowchart LR
    subgraph NET["Mạng none, chỉ có loopback"]
        S1["start.py của gói đủ"]
        S2["start.py của gói bỏ spec"]
        PW["Chromium của Playwright"]
        PW --> S1
        PW --> S2
    end
    NET -.-x OUT["Internet"]
```

Theo Hình 2, trình duyệt không có đường ra, và phép thử xác nhận điều đó bằng một request phải lỗi. Bảng 2 nêu kết quả ngày 2026-12-31. Cách đọc: mỗi dòng là một điều kiện.

**Bảng 2 - Kết quả của `make portable`**

| Điều kiện | Kết quả |
|---|---|
| Từ Home tới 4g/3a và 5g/3a, popup hiện đủ ba tab, ở cả hai gói | Đạt |
| Mọi request của trang chỉ tới địa chỉ của gói | Đạt |
| Tải lại trang vẫn ở đúng bước | Đạt |
| Gói bỏ spec: tab Spec có tên, clause và link, không có dòng IE nào | Đạt |
| Chỉ mục có một pack `raw`: lệnh từ chối và không có file | Đạt |

Theo Bảng 2, tiêu chí của R1-12d đạt. Lệnh cũng đã chạy trong image worker không có mạng: gói đủ khoảng 1 MB, gói bỏ spec khoảng 0,4 MB. Chưa thử `start.py` trên Windows và macOS thật.

## 4. Các phương án khác

Bảng 3 nêu các phương án không chọn. Cách đọc: mỗi dòng là một phương án cho một điểm của Bảng 1.

**Bảng 3 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| PC-1 | Gộp mọi thứ vào một file HTML mở thẳng | Không cần Python, nhưng cần một cách nạp dữ liệu thứ hai trong web, và file lớn dần theo số pack |
| PC-1 | Kèm một web server đã biên dịch cho từng hệ điều hành | Không cần Python, nhưng gói mang mã chạy cho ba hệ điều hành, và nhiều tổ chức chặn file đó |
| PC-2 | Lấy bản build từ image proxy | Bản đó chỉ chạy ở gốc của một máy chủ |
| PC-4 | Bỏ hẳn thư mục `spec/` | Tab Spec mất cả số clause, trái với phương án C của Bảng D5-8 |
| PC-5 | Xoá tên người khỏi pack | Mã băm của pack sai, nên không còn kiểm được rằng gói giống bản đã duyệt |

Theo Bảng 3, phương án một file HTML là hướng đáng xem lại nếu người học thường không có Python.

## 5. Hệ quả và giới hạn

Phần này nêu điều người làm gói và các work package sau cần biết.

- **Bản quyền của spec.** PD-02 còn mở. Gói không có `--without-spec` mang theo cấu trúc IE của catalog, nên chỉ dùng trong tổ chức.
- **Ngôi sao của key IE.** Gói bỏ spec không có danh sách IE để ghép, nên cây ở tab Decoded không đánh dấu key IE. Lời giải thích của người soạn vẫn còn.
- **Thu hồi.** Pack bị gỡ khỏi máy chủ vẫn còn trong các gói đã chép đi.
- **Studio.** Gói không có API, nên Studio không mở được.
- **Bước nhảy tới nội dung.** Link "Tới nội dung chính" từng làm chế độ dấu thăng mở một trang không tồn tại. Link nay chuyển tiêu điểm mà không đổi địa chỉ, ở cả hai chế độ.

Không giới hạn nào ở trên làm một định danh thật rời máy chủ: pack `raw` bị chặn ở cả hai nơi ghi chế độ của nó.

## 6. Văn bản cần đổi trong SAD và IMP

Bảng 4 nêu các câu cần đổi, để người viết bản vá chép vào khi ADR được duyệt. Cách đọc: "Thêm" nghĩa là giữ câu cũ và viết câu mới ngay sau nó.

**Bảng 4 - Câu cần đổi**

| Điểm | Vị trí | Đổi thành |
|---|---|---|
| PC-1, PC-2 | SAD mục B.7.4, đoạn "Gói mang đi" | Thêm: "Lệnh là `psim pack export`. File ZIP có `site/`, dùng bản build đặt route sau dấu thăng, và `start.py`, chương trình mở gói bằng Python 3.8 trở lên ở `127.0.0.1`." |
| PC-3 | SAD mục B.7.4, đoạn "Gói mang đi" | Thêm: "Pack đã bị thay không vào gói. Mã băm của mọi file được kiểm trước khi file ZIP xuất hiện." |
| PC-4 | SAD mục D.5.8, đoạn "Theo Bảng D5-8" | Đổi "một tuỳ chọn bỏ thư mục `spec/`" thành "một tuỳ chọn bỏ mọi IE khỏi các Spec Entry" |
| PC-4 | SAD mục E.4.5 | Thêm: "Khi `config.json` có `spec_details` là `reference`, tab chỉ hiện tên message, nguồn, clause và link tới tài liệu ở 3GPP." |
| PC-5 | SAD Bảng C9-5, dòng "Gói mang đi" | Thêm: "Tên người chuẩn bị và người duyệt đi theo pack." |
| PC-2 | SAD mục G.2.2, image worker | Thêm: "Image có bản build web cho gói mang đi, ở `/opt/psim/portable`." |
| PC-4 | IMP mục 7.1, đoạn "Theo Bảng 19" | Đổi "tuỳ chọn bỏ thư mục `spec/`" thành "tuỳ chọn bỏ mọi IE khỏi các Spec Entry" |

Theo Bảng 4, hai câu cũ bị đổi, đều vì PC-4; các dòng khác chỉ thêm. Lược đồ ở Phụ lục Z.2 không đổi.
