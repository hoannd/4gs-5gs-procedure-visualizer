# ADR-PSIM-065 Một tài khoản Reviewer, luật hai người và pack raw

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-065 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-31 |
| Work package | R1-14b (`PSIM-128`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả bảy điểm ngày 2026-12-31 |
| Bản vá của SAD | Chưa làm; văn bản ở Mục 6 |
| Nguồn | SAD-PSIM-001 bản 1.22, mục B.7.6, C.8.5, C.8.6, C.9.3, E.5.6, G.1.2 và G.2.3; ADR-PSIM-026, 059, 061, 062, 064 |

## 1. Bối cảnh

SAD đã chốt ở D-5 rằng chỉ một tài khoản duyệt pack. SAD cũng nêu công tắc `PSIM_FOUR_EYES`, quyền `raw`, và audit cho việc gỡ pack. Nhưng SAD không nói PSIM làm điều đó bằng cách nào. Vai được cấp ở máy chủ đăng nhập (IdP), không phải trong PSIM, nên PSIM không thể ngăn người quản trị IdP cấp vai Reviewer cho hai người. Tài liệu này nêu bảy điểm mà mã đang làm để lấp chỗ trống đó.

Hình 1 vẽ cách PSIM kiểm một quyết định của Reviewer, ví dụ duyệt hoặc gỡ pack. Cách đọc: đi từ trên xuống; mỗi hình thoi là một câu hỏi, và mọi lần từ chối đều vào audit log.

**Hình 1 - Kiểm một quyết định của Reviewer**

```mermaid
flowchart TD
    ASK["Một người có vai Reviewer ra quyết định"] --> SWITCH{"PSIM_FOUR_EYES đang bật?"}
    SWITCH -->|"Không"| SEAT{"Đã có tài khoản Reviewer khác?"}
    SEAT -->|"Có"| DENY["Từ chối và ghi audit"]
    SEAT -->|"Không"| KEEP["Giữ tài khoản này, ghi audit, rồi làm"]
    SWITCH -->|"Có"| SAME{"Người duyệt cũng là người chuẩn bị?"}
    SAME -->|"Có"| DENY
    SAME -->|"Không"| DO["Ghi audit, rồi làm"]
```

Theo Hình 1, hai luật không chạy cùng lúc. Khi công tắc tắt, PSIM giữ luật một tài khoản. Khi công tắc bật, PSIM giữ luật hai người, và bao nhiêu tài khoản Reviewer cũng được.

## 2. Quyết định

Bảng 1 nêu bảy điểm. Cách đọc: cột "SAD nói" là điều có ở SAD 1.22; cột "Mã đang làm" là quyết định mà Owner đã duyệt ngày 2026-12-31.

**Bảng 1 - Bảy quyết định**

| Mã | SAD nói | Mã đang làm |
|---|---|---|
| R-1 | Hệ thống từ chối việc gán vai Reviewer cho tài khoản thứ hai | PSIM giữ tên một tài khoản trong bảng `reviewer_account`. Tài khoản đầu tiên hoàn tất một quyết định được giữ chỗ. Tài khoản khác bị từ chối mọi việc của vai Reviewer, trừ xem pack đã xuất bản |
| R-2 | Không nêu cách đổi người | Admin chạy `psim reviewer change <login> --reason=<lý do>`. Người cũ mất chỗ ngay |
| R-3 | `PSIM_FOUR_EYES` mặc định tắt. Khi bật, người chuẩn bị không duyệt được | Đúng vậy, với mã lỗi `review.same_person`. Giá trị khác `on` và `off` là lỗi cấu hình, và lệnh dừng |
| R-4 | Quyền `raw` tách khỏi vai. Chọn `raw` phải có lý do | `psim review approve --privacy-profile=raw --reason=<lý do>`. Pack này không thay thế pack nào, và `psim publish` từ chối nó |
| R-5 | API đưa pack `raw` ra, và mỗi lần mở có audit | `GET /api/v1/evidence/<pack>/<file>`. Audit có một sự kiện khi mở `pack.json`, không phải cho từng file |
| R-6 | Gỡ pack và đặt pack mặc định có audit. Bảng G1-4 không có dòng này | Reviewer làm hai việc đó. `psim pack withdraw` bắt buộc có `--reason`. Không cần tên trong danh sách của trace |
| R-7 | Không nêu ai kích hoạt nội dung | Admin làm, và audit ghi bản cũ đã bị thay |

Theo Bảng 1, R-1 và R-2 là hai điểm mới nhất, vì chúng thêm một khái niệm mà SAD chưa có. Năm điểm còn lại chỉ cụ thể hoá điều SAD đã nêu.

Lý do của các điểm khó thấy:

- **R-1.** Một lần thử không thành thì không giữ chỗ. Nhờ vậy, gõ sai tên ở `--by` rồi bị từ chối vì lý do khác không khoá người thật ra ngoài.
- **R-3.** Khi một lần duyệt bị ngắt rồi người khác chạy tiếp, pack mang tên người duyệt đầu. PSIM so người đó với người chuẩn bị, không so người chạy tiếp.
- **R-4.** Pack `raw` giữ định danh thật, nhưng key và nội dung của người dùng vẫn bị bỏ. Pack này không bao giờ tới chỗ người xem đọc.
- **R-6.** Mọi người xem đều thấy pack đã xuất bản, nên pack không còn là bí mật. Trace của nó cũng có thể đã bị xoá. Một pack có lỗi phải gỡ được ngay.

## 3. Quyền và audit

Mục này nêu các sự kiện mới của audit log, để người đọc log biết tìm gì. Mọi sự kiện được ghi trước thay đổi đầu tiên mà người xem thấy được, trừ `publish_pack`, vốn theo ADR-PSIM-062.

Bảng 2 liệt kê các sự kiện. Cách đọc: cột "Vai" là vai duy nhất làm được việc đó.

**Bảng 2 - Sự kiện mới của audit log**

| Sự kiện | Vai | Có lý do | Khi nào ghi |
|---|---|---|---|
| `claim_reviewer_role` | Reviewer | Không | Một tài khoản được giữ chỗ lần đầu |
| `change_reviewer` | Admin | Có | Admin đổi người |
| `choose_raw_profile` | Reviewer có quyền `raw` | Có | Trước sự kiện `approve_pack` của pack `raw` |
| `view_raw_pack` | Reviewer có quyền `raw`, hoặc Trace Custodian của trace | Không | Mở `pack.json` của pack `raw` |
| `withdraw_pack` | Reviewer | Có | Gỡ pack |
| `set_default_pack` | Reviewer | Không | Đổi pack mặc định |
| `export_packs` | Reviewer | Không | Trước khi ghi gói mang đi; có mã của mọi pack trong gói |
| `activate_content` | Admin | Không | Đổi bản nội dung |

Theo Bảng 2, những việc trước đây không có dấu vết nay đều có tên người làm. Lệnh không đổi gì, ví dụ gỡ một pack đã gỡ, không tạo sự kiện.

## 4. Phương án khác

Mục này nêu các cách đã cân nhắc cho R-1, vì đó là điểm có nhiều lựa chọn nhất. Bảng 3 so ba cách. Cách đọc: cột cuối là lý do không chọn, hoặc lý do chọn.

**Bảng 3 - Ba cách giữ đúng một tài khoản**

| Cách | Ưu điểm | Kết luận |
|---|---|---|
| Tài khoản đầu tiên ra quyết định được giữ chỗ | Không cần bước cài đặt thêm | Chọn |
| Admin phải đặt tên trước khi ai duyệt được | Rõ ràng từ đầu | Không chọn: máy đang chạy sẽ ngừng duyệt sau khi nâng cấp, cho tới khi có người đặt tên |
| Một biến trong `psim.env` | Đơn giản | Không chọn: đổi người thì không có audit |

Theo Bảng 3, cách được chọn đổi lấy sự tiện lợi bằng một rủi ro nhỏ: người đầu tiên có vai Reviewer được giữ chỗ, kể cả khi đó không phải người mong muốn. `psim reviewer show` cho thấy ai đang giữ, và R-2 sửa được.

## 5. Hệ quả và giới hạn

Mục này nêu điều đổi với người vận hành, và điều mã chưa làm.

- `psim pack withdraw` nay đòi `--reason`. Script cũ gọi lệnh này phải sửa. `psim pack set-default` và `psim content activate` nay cần cơ sở dữ liệu.
- Migration 0011 thêm bảng `reviewer_account`, ban đầu rỗng.
- Trên máy chủ, người chạy được `psim` cũng ghi được vào cơ sở dữ liệu. Vì vậy ở dòng lệnh, tên ở `--by` và quyền `raw` là lời khai cho audit, không phải lớp bảo vệ. API thì kiểm thật bằng token.
- PSIM không kiểm được rằng tài khoản Reviewer cũng là tài khoản Admin như SAD nêu, vì vai nằm ở IdP.
- Bật `PSIM_FOUR_EYES` không chặn việc xuất bản một pack đã được tự duyệt trước lúc bật.
- Một binding set chỉ có một pack đang mở. Muốn đổi từ `raw` sang giá trị giả thì trả lại review rồi duyệt lại.
- Web chưa có màn hình cho pack `raw`; chỉ có API. Trace thật vẫn bị từ chối cho tới R1-24a.
- `psim pack export` nay cũng kiểm vai và ghi audit, theo điểm PC-6 đã duyệt của ADR-PSIM-063. Vai là Reviewer, giống `psim pack withdraw`, nên lệnh này cần cơ sở dữ liệu. ADR-PSIM-063 không nêu vai, và dòng `export_packs` ở Bảng 2 được thêm sau lần duyệt ngày 2026-12-31 07:15. Vì vậy Owner xem riêng lựa chọn này trong pull request #253.

Tóm lại, giới hạn đáng chú ý nhất là ở dòng lệnh: nơi đó bảo vệ bằng quyền vào máy chủ, và audit log chỉ cho biết ai đã khai tên.

## 6. Văn bản cần đổi trong SAD

Mục này gom các chỗ của SAD cần sửa theo các quyết định đã duyệt. Bảng 4 liệt kê chúng. Cách đọc: mỗi dòng là một chỗ sửa ở bản SAD kế tiếp.

**Bảng 4 - Chỗ cần sửa trong SAD**

| Mục | Văn bản mới |
|---|---|
| G.1.2 | Thay "từ chối việc gán vai Reviewer cho tài khoản thứ hai" bằng "từ chối tài khoản Reviewer thứ hai khi tài khoản đó dùng vai"; thêm R-1 và R-2 |
| G.1.2, Bảng G1-4 | Thêm ba dòng: gỡ pack và đặt pack mặc định (Reviewer); kích hoạt nội dung (Admin); đổi tài khoản Reviewer (Admin) |
| B.5, Bảng B5-7 | Thêm bảng `reviewer_account` |
| B.7.3 | Thêm endpoint đọc pack `raw` và mã 404 cho pack không phải `raw` |
| C.8.6 | Gỡ pack cần lý do; pack `raw` không thay thế pack nào |
| E.5.6, Bảng E5-6 | Thêm `claim_reviewer_role`, `change_reviewer` và `activate_content` |

Theo Bảng 4, không quyết định nào đã duyệt của SAD bị đảo ngược. Các dòng chỉ thêm chi tiết, hoặc nói lại câu của G.1.2 cho đúng với điều PSIM làm được.
