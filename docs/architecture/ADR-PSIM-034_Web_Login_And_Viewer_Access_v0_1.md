# ADR-PSIM-034 Đăng nhập trên web và quyền xem file đã xuất bản

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-034 |
| Version | 0.1 |
| Status | Proposed |
| Date | 2026-12-30 |
| Work package | R1-03d (`PSIM-89`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), chưa duyệt; riêng PD-01 đã chốt ngày 2026-12-30 |
| Bản vá của SAD | Gom chung với các bản vá khác của R1; văn bản ở Bảng 4 |
| Nguồn | SAD-PSIM-001 bản 1.19, mục E.1.6, G.1.2, G.2.2 và G.5.3; IMP-PSIM-001 bản 1.4, Bảng 42; ADR-PSIM-006, 016, 017, 026 và 027 |

## 1. Bối cảnh

Từ R1-03c, API đòi token, nhưng web chưa có cách lấy token. File đã xuất bản ở `/static/` thì ai tới được máy chủ cũng đọc được. Work package này làm hai việc: web đăng nhập bằng luồng authorization code có PKCE, và proxy cho đọc `/static/` theo `PSIM_VIEWER_LOGIN`.

SAD đã chốt nguyên tắc: token chỉ ở bộ nhớ của trang, và một thành phần xác thực đứng trước proxy. SAD để ngỏ thành phần đó là gì. Tài liệu này ghi các điểm phải chọn. Căn cứ là mã đã chạy với Keycloak 26.8.4 và Caddy 2.11.9, cùng image và file Compose với staging.

Quyết định PD-01 của Bảng G5-3 đã được Owner chốt ngày 2026-12-30: mặc định đòi đăng nhập. Người vận hành đặt `open` cho máy chỉ có trace lab.

Hình 1 vẽ một lần mở trang ở chế độ `required`. Cách đọc: thời gian đi từ trên xuống; mã V là điểm ở Bảng 1.

```mermaid
sequenceDiagram
    participant B as Trang web
    participant P as proxy
    participant K as Keycloak
    participant A as api
    B->>P: Đọc config.json, V-5
    B->>K: Chuyển sang trang đăng nhập, có PKCE, V-1
    K-->>B: Quay lại với một mã dùng một lần
    B->>K: Đổi mã lấy token, token ở bộ nhớ
    B->>A: PUT viewer-session kèm token
    A-->>B: Cookie chỉ cho đường dẫn static, V-2
    B->>P: Đọc một file dưới static, kèm cookie
    P->>A: GET viewer-session, hỏi trước mỗi file
    A-->>P: 204 khi token đúng và người đó có vai, V-3
    P-->>B: File, trình duyệt phải hỏi lại mỗi lần dùng, V-4
```

**Hình 1 - Mở trang khi máy chủ đòi đăng nhập**

Hình 1 cho thấy chỉ `api` quyết định ai được đọc. Proxy chỉ hỏi và làm theo câu trả lời, nên quyền vẫn nằm ở một hàm chính sách duy nhất như mục G.1.2 đòi hỏi.

## 2. Quyết định

Bảng 1 nêu bảy điểm chờ duyệt. Cách đọc: cột "Mã đang làm" là đề xuất, đã có trong pull request; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Bảy điểm chờ duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| V-1 | Dùng authorization code có PKCE | Thư viện `oauth4webapi` 3.8.9 (licence MIT, không kéo theo gói nào). Nó kiểm `state`, `nonce` và bên phát hành | Dễ |
| V-2 | Proxy hỏi một thành phần xác thực; token chỉ ở bộ nhớ của trang | Thành phần đó là `api`, không thêm container. Ở chế độ `required`, token truy cập **cũng nằm trong một cookie** `psim_viewer`: script không đọc được, chỉ gửi tới `/static/`, `SameSite=Strict`, và `Secure` khi có HTTPS | Dễ |
| V-3 | Danh sách người xem là danh sách biết được | Phải có ít nhất một vai của PSIM. Tài khoản không có vai nhận 403 và một sự kiện audit `denied`. Xem thành công không ghi audit | Dễ |
| V-4 | File có phiên bản được giữ lâu trong cache | Ở `required`: `private, no-cache`, trình duyệt hỏi lại trước mỗi lần dùng. Ở `open`: như cũ | Dễ |
| V-5 | `config.json` có thêm địa chỉ API và đăng nhập | Proxy viết file này từ biến môi trường: `api_root`, `viewer_login`, `oidc_issuer`, `oidc_client_id`. Giá trị lạ của `PSIM_VIEWER_LOGIN` làm proxy không khởi động | Dễ |
| V-6 | Token sống ngắn | Trang chỉ xin token mới khi cần dùng, không có đồng hồ chạy nền. Trang bỏ không quá hạn phiên của IdP (30 phút với Keycloak) thì phải đăng nhập lại | Dễ |
| V-7 | Không nêu trường hợp tải lại trang | Trang xin token mới từ phiên của IdP, không hỏi mật khẩu. Ở `open`, chỉ làm vậy khi tab đó đã đăng nhập trước; IdP không trả lời thì vẫn xem được | Dễ |

Theo Bảng 1, V-2 đáng đọc kỹ nhất, vì nó thêm một nơi giữ token so với câu chữ của SAD. Lý do cần cookie: trình duyệt chỉ tự gửi cookie khi tải file, và proxy cần một bằng chứng ở mỗi file. Cookie không mở được endpoint nào khác của API, nên một trang lạ không dùng được nó để thay đổi dữ liệu.

Một hệ quả của Bảng 1 cần nhớ khi vận hành: ở `required`, `api` dừng thì không ai xem được. Lời hứa "API ngừng thì Viewer vẫn chạy" ở mục E.1.6 chỉ còn đúng ở `open` và ở gói mang đi.

## 3. Phương án khác và giới hạn

Bảng 2 nêu phương án khác của các điểm có lựa chọn thật. Cách đọc: mỗi dòng là một cách đã xét và lý do bỏ.

**Bảng 2 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| V-1 | Tự viết luồng PKCE | Lỗi ở đây là lỗi bảo mật; cùng lý do với L-1 của ADR-PSIM-027 |
| V-1 | `oidc-client-ts` | Mặc định quản lý phiên và lưu trữ thay cho ứng dụng, nhiều hơn mức cần |
| V-2 | Container `oauth2-proxy` | Thêm một image, một bí mật, và một phiên thứ hai bên cạnh phiên của trang; quyền theo vai bị xét ở hai nơi |
| V-2 | Plugin đăng nhập cho Caddy | Phải tự build Caddy và tự theo dõi bản vá bảo mật |
| V-2 | Phiên riêng trong PostgreSQL, cookie chỉ có mã | Thêm bảng và việc dọn; thu hồi ngay được, nhưng token chỉ sống 5 phút |

Theo Bảng 2, cách đã chọn không thêm container và không thêm bí mật. Cái giá là mỗi file cần một lần hỏi `api`.

Bảng 3 nêu các giới hạn còn lại. Cách đọc: cột cuối là nơi tôi đề xuất xử lý.

**Bảng 3 - Giới hạn còn lại**

| Giới hạn | Hệ quả | Làm ở |
|---|---|---|
| Content-Security-Policy chỉ cho trang gọi tới chính máy chủ | Web chưa đăng nhập được với IdP ở địa chỉ khác. Keycloak đi kèm thì được | Đề xuất: cùng giới hạn mạng của `api` ở Bảng 4 của ADR-PSIM-027, trước R1-24a |
| Trình duyệt bỏ cookie lớn hơn khoảng 4 KB | IdP đặt rất nhiều nhóm vào token thì không xem được | Đề xuất: kiểm khi biết IdP của tổ chức |
| Sau khi khoá một tài khoản, token cũ còn đúng tới 5 phút 10 giây | Người đó còn xem được trong thời gian này | Chấp nhận, như ADR-PSIM-027 |
| Chưa có thông báo "API không sẵn sàng" của Hình E1-3 | Ở `open`, chưa màn hình nào dùng API nên người xem không bị ảnh hưởng | R1-21a |
| Giao diện chưa ẩn mục theo vai | Chưa có mục nào cần vai | R1-21a |

Theo Bảng 3, hai dòng đầu phải được xem lại trước khi nối với IdP của tổ chức. Các dòng còn lại không chặn việc nào.

## 4. Văn bản cần vá trong SAD

Pull request này không sửa SAD. Bảng 4 ghi đủ văn bản để người làm bản vá chép vào. Cách đọc: cột "Chỗ" chỉ mục trong bản 1.19.

**Bảng 4 - Văn bản cần vá trong SAD**

| Mã | Chỗ | Cách đổi | Văn bản mới |
|---|---|---|---|
| PD-01 | Bảng G5-3, dòng PD-01 | Thay cột đề xuất và cột "Cần trước" | **Anh đã chốt** ngày 2026-12-30: mặc định đòi đăng nhập; máy chỉ có trace lab được đặt `open`. Đã đóng. |
| PD-01 | G.5.3, câu tổng hợp sau Bảng G5-3, Hình G5-2 và câu sau hình | Sửa số đếm và mã | Thêm PD-01 vào nhóm đã đóng, bỏ khỏi ô "Trước khi R1 xuất bản". Quyết định nặng nhất còn lại của R1 là PD-02. |
| PD-01 | G.1.2, đoạn sau Bảng G1-3, hai câu cuối | Thay | Thành phần xác thực là `api`: proxy hỏi `GET /viewer-session` trước mỗi file. Mặc định là lựa chọn B, theo PD-01. |
| V-1 | Bảng B6-2 | Thêm một dòng | `oauth4webapi` 3.8.9, licence MIT: đăng nhập OIDC trong trình duyệt. |
| V-2 | E.1.6, câu "Token được giữ trong bộ nhớ của trang" | Thêm hai câu | Khi proxy đòi đăng nhập để xem, token truy cập cũng nằm trong cookie `psim_viewer`. Cookie này là `HttpOnly`, `SameSite=Strict`, và chỉ được gửi tới `/static/`. |
| V-2 | Bảng B7-3 | Thêm một dòng | Phiên xem: `PUT /viewer-session` đặt cookie, `DELETE` xoá cookie, `GET` trả lời proxy với mã 204, 401 hoặc 403. |
| V-2 | E.1.6, đoạn sau Hình E1-3 | Thêm một câu | Điều này đúng khi `PSIM_VIEWER_LOGIN` là `open`; với `required`, API ngừng thì proxy không cho đọc file. |
| V-3 | Bảng G1-4, câu sau bảng | Thêm một câu | Người đăng nhập mà không có vai nào thì không xem được pack khi `PSIM_VIEWER_LOGIN` là `required`. |
| V-4 | Mục về cache của file tĩnh ở B.7.4 | Thêm một câu | Khi proxy đòi đăng nhập, mọi file có `Cache-Control: private, no-cache`. |
| V-5 | E.1.6, câu "Hai trường cho API và đăng nhập" | Thay | Các trường còn lại là `api_root`, `viewer_login`, `oidc_issuer` và `oidc_client_id`. Trong bản cài đặt, proxy viết file này từ biến môi trường. |
| V-5 | Bảng G2-3, sau `PSIM_VIEWER_LOGIN` | Thêm một dòng và một câu | `PSIM_OIDC_CLIENT_ID`, mặc định `psim-web`: client của web. `PSIM_VIEWER_LOGIN` chỉ nhận `required` hoặc `open`. |
| V-6, V-7 | E.1.6, đoạn "Đăng nhập dùng OIDC" | Thêm một câu | Sau khi tải lại, trang xin token mới từ phiên của IdP; trang không xin token khi không ai dùng nó. |

Theo Bảng 4, bản vá chạm sáu part: B06, B07, E01, G01, G02 và G05. Riêng Bảng E1-6 giữ nguyên, vì cột "Online, chưa đăng nhập" mô tả chế độ `open`.
