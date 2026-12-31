# ADR-PSIM-066 Gán binding, duyệt và xuất bản pack qua API

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-066 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-31 |
| Work package | R1-21b (`PSIM-162`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả bảy điểm ngày 2026-12-31 |
| Bản vá của SAD | Chưa làm; văn bản ở Mục 6 |
| Nguồn | SAD-PSIM-001 bản 1.22, mục B.4.4, B.7.3, B.7.6, C.7.3, C.8.5, C.8.6, E.5.6; ADR-PSIM-058, 059, 062, 065 |

## 1. Bối cảnh

Trước R1-21b, API dừng ở S6. Người dùng phải dùng lệnh `psim` trên máy chủ để gán binding, duyệt và xuất bản. Nay cả ba việc đi qua API, và một người thêm được instance mà S6 không tìm ra. Tài liệu này nêu bảy điểm mà SAD để ngỏ hoặc nói khác.

Hình 1 vẽ đường đi của một instance tới pack đã xuất bản. Cách đọc: đi từ trên xuống; "TC" là Trace Custodian, "RV" là Reviewer, và mỗi hộp có chữ "Job" chạy trong worker.

**Hình 1 - Từ instance tới pack đã xuất bản**

```mermaid
flowchart TD
  BIND["TC gọi POST bindings"] --> S7["Job S7: gán message vào bước"]
  S7 --> S8["Job S8: giải mã chi tiết"]
  S8 --> SUBMIT["TC gọi submit, API trả lời ngay"]
  SUBMIT --> DECIDE{"RV đồng ý?"}
  DECIDE -->|"Không, gọi return"| RETURN["Job S9: trả lại cho TC"]
  RETURN --> BIND
  DECIDE -->|"Có, gọi approve"| APPROVE["Job S9: đóng pack"]
  APPROVE --> PUBLISH["RV gọi publish"]
  PUBLISH --> SHOW["Job S9: người xem thấy pack"]
```

Theo Hình 1, S8 tự chạy sau S7, nhưng PSIM không bao giờ tự đi từ S8 sang S9. Mỗi job S9 bắt đầu từ một quyết định của một người.

## 2. Quyết định

Bảng 1 nêu bảy điểm đã duyệt. Cách đọc: cột "SAD nói" là điều có ở SAD 1.22; cột "Mã đang làm" là quyết định.

**Bảng 1 - Bảy điểm đã duyệt**

| Mã | SAD nói | Mã đang làm |
|---|---|---|
| V-1 | Container `api` không có quyền nào trên thư mục đã xuất bản (Bảng B4-4) | `api` đọc được `data/publish`, chỉ đọc |
| V-2 | Có các endpoint `/return`, `/approve`, `/publish`, `/withdraw`, `/default`; không nói nơi chạy | Năm việc này là job S9 của worker, và API trả 202. `/submit` chạy ngay trong API và trả 200 |
| V-3 | Không nêu lúc kiểm | API kiểm quyền và điều kiện ngay, rồi worker kiểm lại trước khi làm. Chỉ worker ghi audit của quyết định; API chỉ ghi lần từ chối |
| V-4 | Dùng `{id}` của bộ binding, không nêu cách tạo | Mã là `<instance>@<content_rev>`. Khi người gọi không nêu bản nội dung, S7 dùng bản mà người xem đang thấy |
| V-5 | Trạng thái không cho phép thao tác thì trả 409 (Bảng B7-7); mã đã có trả 422 | Theo đúng Bảng B7-7, với một mã lỗi chung `state.not_allowed`, ví dụ khi duyệt một bộ chưa gửi |
| V-6 | `POST /instances` tạo instance thủ công; không nêu nội dung | Instance thủ công có họ `manual`, điểm 0, mã có đuôi `-m<số>`, và outcome mặc định là thành công. Lệnh tương ứng là `psim instance add` |
| V-7 | Trace Custodian huỷ job; `GET /packs` là của Reviewer; chưa có danh sách chờ duyệt | Huỷ một job S9 cần đúng quyền của quyết định đó. Thêm `GET /bindingsets`. TC cũng đọc được `GET /packs` |

Theo Bảng 1, V-1 là điểm duy nhất nới một quyền mà SAD đã chốt. Các điểm còn lại cụ thể hoá điều SAD để ngỏ.

Lý do của từng điểm:

- **V-1.** API cần đọc kịch bản đã build để kiểm binding, và đọc danh sách pack để biết pack nào là mặc định. Người xem đã đọc được cả thư mục này qua proxy, nên API không biết thêm điều gì kín.
- **V-2.** Chỉ worker ghi được pack và thư mục đã xuất bản. `/submit` chỉ đổi một dòng trong database, nên không cần job.
- **V-3.** Người dùng thấy phần lớn lỗi ngay. Lần kiểm thứ hai là cần thiết, vì trạng thái có thể đổi trong lúc job chờ. Vì chỉ worker ghi audit, mỗi quyết định có đúng một sự kiện.
- **V-4.** Hai phần của mã đã xác định đúng một bộ binding, nên không cần thêm bảng hay số thứ tự.
- **V-5.** Client phân biệt được "gửi sai dữ liệu" với "tải lại trang rồi thử lại".
- **V-6.** Điểm tin cậy nói S6 chắc tới đâu. Với instance thủ công, một người đã quyết, nên điểm này không có nghĩa. Instance thủ công cũng không ảnh hưởng tới việc nhận kiểu trace.
- **V-7.** Người có quyền quyết định thì cũng có quyền rút lại quyết định đó trước khi nó chạy.

## 3. Endpoint và kết quả kiểm

Mục này nêu các endpoint mới, rồi cách kiểm chúng. Bảng 2 liệt kê endpoint. Cách đọc: vai khác nhận 403 và một audit event; với trace thật mà người gọi không được thấy, câu trả lời là 404.

**Bảng 2 - Endpoint của R1-21b**

| Endpoint | Vai | Trả về |
|---|---|---|
| `POST /instances` | TC | 201 và instance thủ công |
| `POST /instances/{id}/bindings` | TC | Job S7; S8 chạy theo |
| `GET /bindingsets?state=` | TC, RV | Các bộ binding theo trạng thái; bộ chờ lâu nhất đứng đầu |
| `GET /bindingsets/{id}` | TC, RV | Binding, dữ liệu cho tám câu hỏi, và các bước cần xác nhận |
| `POST /bindingsets/{id}/submit` | TC | 200 và bộ binding đã gửi |
| `POST /bindingsets/{id}/return`, `/approve` | RV | Job S9 |
| `GET /packs?trace=&status=` | TC, RV | Pack của các trace được thấy, và mọi pack đã xuất bản |
| `POST /packs/{id}/publish`, `/withdraw`, `/default` | RV | Job S9 |

Theo Bảng 2, danh sách pack có cả pack đã xuất bản của trace mà người gọi không được thấy. Lý do là mọi người xem đều đã biết các pack đó.

`make e2e` đi hết Hình 1 trên trace `lab/4g/3a`. Sau đó phép thử chạy lại S1 đến S9 bằng `psim`, trong một thư mục trống và một database mới. Bảng 3 nêu điều được giữ giống nhau và điều được so. Cách đọc: hai dòng đầu là điều kiện, dòng cuối là kết quả.

**Bảng 3 - So pack của API với pack của `psim`**

| Phần | Giá trị |
|---|---|
| Được chép từ bản chạy qua API | Bản nội dung, và bí mật của giá trị giả của trace |
| Được đặt giống nhau | Tên hai người, và thời điểm duyệt |
| Kết quả so | Mọi file của pack có cùng SHA-256 |

Theo Bảng 3, API không có luật riêng nào so với lệnh `psim`. Thời điểm duyệt nằm trong pack và `psim` không có tuỳ chọn cho nó, nên phép thử thay đồng hồ của đúng một tiến trình.

## 4. Phương án khác

Bảng 4 nêu các phương án không chọn. Cách đọc: mỗi dòng là một phương án cho một điểm của Bảng 1.

**Bảng 4 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| V-1 | API hỏi worker qua một job đọc | Mỗi lần mở trang phải chờ hàng đợi |
| V-2 | Cho `api` ghi vào thư mục đã xuất bản | Nới quyền của container nhận kết nối từ mạng, trái với mục đích của Bảng B4-4 |
| V-3 | Chỉ worker kiểm | Người dùng chỉ thấy lỗi sau khi job chạy |
| V-4 | Một mã ngẫu nhiên cho mỗi bộ | Cần thêm một cột, và người dùng `psim` không biết mã đó |
| V-6 | Bắt người dùng chọn từng message | S7 đã tìm message theo khoảng thời gian; chọn từng bước là việc của `PATCH` ở R2 |

Theo Bảng 4, phương án của V-2 là phương án có rủi ro lớn nhất, và quyết định giữ nguyên ranh giới ghi của SAD.

## 5. Hệ quả và giới hạn

Mục này nêu điều các work package sau và người vận hành cần biết.

- **Nâng cấp.** File Compose mới thêm một thư mục chỉ đọc cho `api`. `upgrade.sh` thay thư mục `compose/`, nên người vận hành không phải làm gì thêm. Không có migration mới.
- **Worker** nay đọc bí mật của giá trị giả và luật riêng tư, và kiểm file luật khi khởi động.
- **Chưa làm: sửa binding.** `PATCH /bindingsets/{id}` và các endpoint chú thích thuộc R2.
- **Chưa làm: xem trước pack.** API chưa cho xem một pack đã duyệt mà chưa xuất bản, trừ pack `raw`. R1-21d cần quyết định việc này.
- **Trace thật.** Một Reviewer không có trong danh sách của trace gỡ được pack của trace đó, theo R-6 của ADR-PSIM-065, nhưng không đọc được job của việc gỡ. R1-24a cần xử lý điều này.

Tóm lại, R1-21d có đủ endpoint cho màn hình duyệt và xuất bản, trừ việc xem trước pack.

## 6. Văn bản cần đổi trong SAD

Mục này gom các chỗ của SAD cần sửa theo các quyết định đã duyệt. Bảng 5 liệt kê chúng. Cách đọc: "Thêm" nghĩa là giữ câu cũ và viết câu mới ngay sau nó.

**Bảng 5 - Chỗ cần sửa trong SAD**

| Điểm | Vị trí | Văn bản mới |
|---|---|---|
| V-1 | Bảng B4-4, dòng `api`, cột "Static publish root" | "Đọc" |
| V-2, V-3 | Mục B.7.3 | Thêm: "Mọi việc ghi vào thư mục đã xuất bản là một job S9. API kiểm quyết định trước khi xếp hàng, và worker kiểm lại rồi ghi audit." |
| V-4 | Mục B.7.3 | Thêm: "Mã của bộ binding là `<instance>@<content_rev>`." |
| V-5 | Bảng B7-7, dòng 409 | Thêm ví dụ mã lỗi `state.not_allowed` |
| V-6 | Mục C.7.3 | Thêm: "Instance thủ công có họ `manual` và điểm 0, và không được dùng để nhận kiểu trace." |
| V-7 | Bảng B7-3, dòng "Review" và "Pack" | Thêm `GET /bindingsets`; vai của `GET /packs` là TC và RV |
| V-7 | Bảng B7-3, dòng của job | Thêm: "Huỷ job S9 cần quyền của quyết định đó" |

Theo Bảng 5, chỉ dòng đầu đổi một giá trị đã có. Các dòng còn lại thêm chi tiết.
