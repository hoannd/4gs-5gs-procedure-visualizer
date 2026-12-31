# ADR-PSIM-067 Chọn instance, duyệt và xuất bản trong Studio

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-067 |
| Version | 0.1 |
| Status | Proposed |
| Date | 2026-12-31 |
| Work package | R1-21d (`PSIM-164`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), chưa duyệt |
| Bản vá của SAD | Chưa làm; văn bản đề xuất ở Mục 6 |
| Nguồn | SAD-PSIM-001 bản 1.23, mục B.4.4, B.7.3, C.7.6, C.8.5, E.1.1, E.5.3 đến E.5.6; ADR-PSIM-058, 060, 062, 065, 066 |

## 1. Bối cảnh

Trước R1-21d, Studio dừng ở bước giải mã, và một người phải gọi API hoặc dùng lệnh `psim` để đi tiếp. Nay Studio có đủ màn hình để đi từ tải trace lên tới xuất bản. Tài liệu này nêu bảy điểm mà SAD để ngỏ hoặc nói khác. Chưa điểm nào được chốt.

Hình 1 vẽ các màn hình mới và người dùng chúng. Cách đọc: đi từ trên xuống; "TC" là Trace Custodian, "RV" là Reviewer.

**Hình 1 - Các màn hình từ giải mã tới xuất bản**

```mermaid
flowchart TD
  DECODE["Trang của trace: TC giải mã"] --> CASE{"Trace có một case?"}
  CASE -->|"Có"| INSTANCE["Trang của instance: TC gán message"]
  CASE -->|"Không"| LIST["Trang UE và instance: TC chọn"]
  LIST --> INSTANCE
  INSTANCE --> BINDINGS["Trang binding: TC xem và gửi duyệt"]
  BINDINGS --> QUEUE["Trang Chờ duyệt: RV chọn"]
  QUEUE --> REVIEW{"RV đồng ý?"}
  REVIEW -->|"Không, kèm nhận xét"| BINDINGS
  REVIEW -->|"Có, đủ danh sách kiểm"| PACK["Trang của pack: RV xem thử"]
  PACK --> PUBLISH["RV xuất bản"]
```

Theo Hình 1, mỗi quyết định là một nút do một người bấm. Bước "xem thử" cần đọc một pack chưa xuất bản. Đó là việc mà ADR-PSIM-066 để lại, và là điểm W-1 dưới đây.

## 2. Đề xuất

Bảng 1 nêu bảy điểm chờ duyệt. Cách đọc: cột "SAD nói" là điều có ở SAD 1.23; cột "Mã đang làm" là đề xuất, và pull request của R1-21d làm đúng như vậy.

**Bảng 1 - Bảy điểm chờ duyệt**

| Mã | SAD nói | Mã đang làm |
|---|---|---|
| W-1 | Reviewer xem thử pack trước khi xuất bản (E.5.6); nhưng `GET /evidence/{pack_id}/{path}` trả 404 với pack không phải `raw` (Bảng B7-3) | Endpoint này đưa ra cả pack `pseudonymized`, cho TC và RV được thấy trace. Không ghi audit. Pack `raw` giữ luật cũ. Pack đã gỡ trả 404 |
| W-2 | `GET /manifests/{id}/messages/{key}` lấy message trực tiếp từ sharkd, cho cả frame chưa bind | Endpoint trả message mà S8 đã đọc, tức là message đã gán vào một bước. Mở một frame chưa gán để tới R2 |
| W-3 | Chạy lại S5 hoặc S6 tạo một lần chạy mới (Bảng B7-3); không nêu cách xem lần cũ | Trang UE và instance có bảng các lần phát hiện, và nút "Phát hiện lại". PSIM ghi thời điểm của mỗi lần chạy mới |
| W-4 | TC chọn biến thể thay thế trước khi chạy Bind (E.5.3) | Studio tạo một instance thủ công với cùng UE, cùng thời gian và biến thể đã chọn, rồi chạy Bind trên nó |
| W-5 | Mỗi binding có căn cứ yếu phải được mở và đánh dấu "đã xem" (E.5.6) | Ô "Đã xem" chỉ bật sau khi message của bước đã mở trong lần mở trang này. Tải lại trang thì đánh dấu lại từ đầu |
| W-6 | Trang của biến thể liệt kê mọi pack đã xuất bản, với nút gỡ và nút đặt mặc định (E.5.6) | Các nút nằm ở trang của pack. Một trang "Pack" liệt kê pack của mọi biến thể |
| W-7 | E.5.3 đến E.5.6 còn nêu: nối và tách UE bằng tay, sửa binding, chú thích, danh sách pack cần xem lại, và dòng thời gian audit | R1-21d không làm các phần này. Chúng thuộc R2 |

Theo Bảng 1, W-1 đổi điều mà một endpoint đưa ra, nên nó là điểm cần xem kỹ nhất. W-2 và W-7 thu hẹp phạm vi của R1. Bốn điểm còn lại cụ thể hoá cách làm.

Lý do của từng điểm:

- **W-1.** Xem thử là lúc kiểm lần cuối rằng định danh đã được thay, nên phải đọc đúng pack vừa đóng. Người gọi đã thấy được giá trị thật của trace đó, nên pack đã thay định danh không cho họ biết thêm gì.
- **W-2.** Container `api` không có sharkd và không đọc được file trace, theo Bảng B4-4. Các message đã gán là các message mà người duyệt cần xem.
- **W-3.** Một pack cũ trỏ tới lần phát hiện cũ, nên người dùng cần mở lại được lần đó. Phát hiện lại với cùng bộ luật cho cùng một mã, nên bảng không có thêm dòng.
- **W-4.** S7 luôn dùng biến thể của instance. Instance do S6 tìm ra không bao giờ đổi, nên lựa chọn của một người phải là một instance mới, có ghi người tạo.
- **W-5.** Server biết bước nào đã được xác nhận, nhưng không biết bước nào đã được mở. Luật này là một lời nhắc của giao diện, không phải một lớp bảo vệ.
- **W-6.** Trang của biến thể thuộc Viewer, và Viewer cũng chạy khi không có API. Các nút cần API.
- **W-7.** ADR-PSIM-066 đã để `PATCH` binding và chú thích cho R2. Các phần còn lại không cần cho phép kiểm của R1-21d.

## 3. Endpoint và kết quả kiểm

Mục này nêu thay đổi của API, rồi cách kiểm. Bảng 2 liệt kê các endpoint mới hoặc đổi. Cách đọc: người không được thấy trace nhận 404.

**Bảng 2 - Endpoint mới hoặc đổi**

| Endpoint | Vai | Thay đổi |
|---|---|---|
| `GET /evidence/{pack_id}/{path}` | TC, RV | Thêm pack `pseudonymized`, theo W-1 |
| `GET /manifests/{id}/messages/{key}` | TC, RV | Mới, theo W-2; trình duyệt không lưu |
| `GET /manifests/{id}/detections` | TC, RV | Mới, theo W-3; lần mới nhất đứng đầu |
| `GET /packs/{id}` | TC, RV | Mới; một dòng của `GET /packs` |
| `GET /packs` | TC, RV | Thêm biến thể và kết cục của pack |
| `GET /manifests/{id}/instances` | TC, RV | Thêm mã trace, và số bước dự kiến có gói |
| `GET /bindingsets/{id}` | TC, RV | Thêm mã trace và mã manifest |

Theo Bảng 2, mọi endpoint mới chỉ đọc. Các quyết định vẫn đi qua endpoint của ADR-PSIM-066.

`make e2e-studio` đưa trace `lab/4g/3a` đi hết Hình 1 chỉ bằng giao diện, với hai tài khoản. Sau đó phép thử đọc audit log. Bảng 3 nêu chuỗi sự kiện mà phép thử đòi. Cách đọc: thứ tự và số lượng đều phải đúng, và cột "Nhóm" là nhóm ở Bảng E5-6 của SAD.

**Bảng 3 - Chuỗi audit của một trace**

| Bước trên giao diện | Sự kiện | Vai | Nhóm |
|---|---|---|---|
| Tải trace lên | `upload_trace` | TC | Trace |
| Lưu Topology Map | `save_topology` | TC | Topology |
| Giải mã | `run_pipeline`, trên trace | TC | Giải mã |
| Gán message | `run_pipeline`, trên instance | TC | Binding |
| Gửi duyệt | `submit_review` | TC | Review |
| Phê duyệt | `approve_pack` | RV | Review |
| Xuất bản | `publish_pack` | RV | Pack |
| Gỡ pack, để dọn sau phép thử | `withdraw_pack` | RV | Pack |

Theo Bảng 3, mỗi thao tác có hệ quả sinh đúng một sự kiện. Việc xem thử không có trong bảng, vì W-1 không ghi audit cho pack đã thay định danh.

## 4. Phương án khác

Bảng 4 nêu các phương án không chọn. Cách đọc: mỗi dòng là một phương án cho một điểm của Bảng 1.

**Bảng 4 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| W-1 | Một endpoint riêng cho xem thử | Cùng file, cùng lược đồ, thêm một đường phải bảo vệ |
| W-1 | Ghi audit mỗi lần xem thử | Pack này không có giá trị thật; audit của `raw` khó đọc hơn khi có nhiều dòng thường |
| W-2 | Thêm một job đọc một frame bằng sharkd | Người dùng chờ hàng đợi cho mỗi lần bấm; cần thiết kế riêng |
| W-4 | S7 nhận biến thể làm tham số | Hai bộ binding khác biến thể sẽ có cùng một mã |
| W-5 | Lưu các bước đã mở ở server | Thêm một bảng cho một lời nhắc |

Theo Bảng 4, phương án của W-2 là phương án duy nhất nên xem lại ở R2, khi có nhu cầu mở frame chưa gán.

## 5. Hệ quả và giới hạn

Mục này nêu điều người vận hành và các work package sau cần biết.

- **Nâng cấp.** File Compose thêm thư mục `data/packs` cho `api`, chỉ đọc. Bảng B4-4 đã cho `api` đọc Evidence Store, nên quyền không đổi. Trước đó API không mở được pack `raw` trên máy đã cài, vì container không thấy thư mục này. Phép thử qua giao diện đã tìm ra lỗi đó.
- **Migration 0012** thêm thời điểm cho mỗi lần phát hiện. Các lần cũ hiện "không rõ".
- **Người chỉ có vai Reviewer** thấy link Studio, và trang đầu của họ là "Chờ duyệt".
- **Nội dung đang kích hoạt.** Studio chỉ gán được khi bản nội dung mà người xem đang thấy có biến thể đó. Nếu không, Studio báo và khoá nút.
- **Luật import.** Module `studio` nay dùng module `scenario`, đúng như Hình E1-1 của SAD.
- **Với R1-22c.** `make e2e-studio` nay gồm cả duyệt và xuất bản, nên cần worker và hai tài khoản thử trong CI.

Tóm lại, R1 có một đường đầy đủ trên giao diện, từ file trace tới pack mà người xem thấy.

## 6. Văn bản cần đổi trong SAD

Mục này gom các chỗ của SAD cần sửa nếu các đề xuất được duyệt. Bảng 5 liệt kê chúng. Cách đọc: "Thêm" nghĩa là giữ câu cũ và viết câu mới ngay sau nó.

**Bảng 5 - Chỗ cần sửa trong SAD**

| Điểm | Vị trí | Văn bản mới |
|---|---|---|
| W-1 | Bảng B7-3, dòng "Pack `raw`" | Đổi câu "Pack không phải `raw` thì trả 404" thành: "Pack `pseudonymized` cũng đọc được, để xem thử, bởi TC và RV được thấy trace; việc này không ghi audit. Pack đã gỡ trả 404" |
| W-2 | Bảng B7-3, dòng "Message" | "Message detail do S8 ghi, cho message đã bind; frame chưa bind để tới R2" |
| W-2 | Mục E.5.3, đoạn "Danh sách UE" | Thêm: "Ở R1, dòng của timeline chưa mở popup." |
| W-3 | Bảng B7-3, dòng "Chạy lại" | Thêm `GET /manifests/{id}/detections`, vai TC và RV |
| W-4 | Mục E.5.3, đoạn cuối | Thêm: "Chọn một biến thể thay thế tạo một instance thủ công với cùng UE và thời gian." |
| W-5 | Mục E.5.6, đoạn "Màn hình duyệt" | Thêm: "Ô "đã xem" chỉ bật sau khi message của bước đã mở." |
| W-6 | Mục E.5.6, đoạn "Xuất bản" | Câu cuối: "Trang Pack liệt kê pack của mọi biến thể; trang của một pack có nút gỡ và nút đặt mặc định." |
| W-7 | Mục E.5.3 đến E.5.6 | Thêm một câu ở đầu mỗi mục, nêu phần nào thuộc R2 |

Theo Bảng 5, hai dòng đầu đổi điều đã có. Các dòng còn lại thêm chi tiết hoặc ghi phạm vi.
