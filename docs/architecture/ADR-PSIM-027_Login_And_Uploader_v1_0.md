# ADR-PSIM-027 Đăng nhập OIDC và người tải trace

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-027 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-29 |
| Work package | R1-03c (`PSIM-88`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt ngày 2026-12-29 |
| Bản vá của SAD | Gom chung với các bản vá khác của R1; văn bản ở Bảng 5 |
| Nguồn | SAD-PSIM-001 bản 1.18, mục G.1.2, B.7.3 và G.2.2; IMP-PSIM-001 bản 1.4, Bảng 42; ADR-PSIM-016, 017 và 026 |

## 1. Bối cảnh

Từ R1-03c, API chỉ trả lời người đã đăng nhập, trừ `/ready`. Mục G.1.2 của SAD đã nêu nguyên tắc: PSIM không giữ mật khẩu, API kiểm chữ ký, bên phát hành, đối tượng nhận và hạn dùng của token, và quyền được xét ở use case. Khi viết mã, có tám điểm mà SAD để ngỏ. Tài liệu này ghi tám điểm đó để Owner duyệt. Owner đã duyệt cả tám điểm ngày 2026-12-29.

Cách tìm ra: tôi viết mã theo chữ của SAD, rồi chạy cả bộ với Keycloak 26.8.4 thật, cùng image và file Compose với staging. Mỗi chỗ phải chọn thành một điểm ở đây.

Hình 1 vẽ đường đi của một lần tải trace. Cách đọc: thời gian đi từ trên xuống; mã L là điểm ở Bảng 1.

```mermaid
sequenceDiagram
    participant U as Người dùng
    participant K as Keycloak
    participant A as api
    participant W as worker
    participant D as PostgreSQL
    U->>K: Đăng nhập
    K-->>U: Token có vai trong claim psim_roles, L-2
    U->>A: POST /traces kèm token
    A->>K: Lấy khoá công khai, chỉ khi chưa có, L-6
    A->>A: Kiểm token, L-1, rồi use case hỏi AccessGuard
    A->>D: Job S1, có mã và tên của người gửi, L-4
    W->>D: S1 ghi trace
    W->>D: Người gửi thành Trace Custodian của trace, L-4
    W->>D: Sự kiện audit upload_trace, L-3
```

**Hình 1 - Đường đi của một lần tải trace có đăng nhập**

Hình 1 cho thấy tên của người tải đi cùng job tới `worker`. Lý do: chỉ sau S1 mới có mã của trace, nên `api` chưa thể ghi tên đó.

## 2. Quyết định

Bảng 1 nêu tám điểm. Cách đọc: cột "Mã đang làm" là điều đã duyệt; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Tám điểm đã duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| L-1 | API kiểm chữ ký, bên phát hành, đối tượng nhận, hạn dùng | Dùng thư viện PyJWT 2.15.1 (licence MIT). Chỉ nhận RS256, PS256, ES256. Token phải có `iss`, `aud`, `exp`, `iat`, `sub`. Đồng hồ được lệch 10 giây | Dễ |
| L-2 | Vai nằm trong một claim | Claim phẳng `psim_roles`: danh sách các vai `viewer`, `content_author`, `trace_custodian`, `reviewer`, `admin`, và giá trị `raw` cho quyền `raw`. Giá trị lạ bị bỏ qua | Dễ trước khi có IdP của tổ chức |
| L-3 | Audit ghi mã người dùng | Mã là `sub` của token, không bao giờ đổi. Tên đăng nhập không vào audit log, vì không ai xoá được nó ở đó | Khó hơn khi đã có sự kiện |
| L-4 | Mỗi trace có danh sách Trace Custodian và Reviewer | Bảng mới `trace_person`. Người tải thành Trace Custodian của trace, kèm tên đăng nhập và giờ. Người thứ hai tải cùng các gói tin cũng vào danh sách | Dễ |
| L-5 | Không nêu trường hợp chưa có IdP | Thiếu `PSIM_OIDC_ISSUER` thì API vẫn chạy nhưng từ chối mọi người. Trang xem pack không đổi | Dễ |
| L-6 | Bảng G2-3 chỉ có `PSIM_OIDC_ISSUER` | Thêm `PSIM_OIDC_JWKS_URL`, `PSIM_OIDC_AUDIENCE`, `PSIM_OIDC_ROLES_CLAIM`. Không lấy được khoá công khai thì trả 503, không phải 401 | Dễ |
| L-7 | Keycloak đi kèm | Image có sẵn realm `psim`: năm vai, quyền `raw`, client `psim-api` và `psim-web` (PKCE), không có người dùng. Keycloak chỉ nạp realm khi chưa có, nên thay đổi của quản trị viên không mất | Dễ |
| L-8 | Audit có `GET /audit` cho Admin | Làm luôn endpoint này, vì phép thử cần thấy sự kiện `denied`. Job của một trace bị giấu trả 404 như job không có | Dễ |

Theo Bảng 1, L-3 và L-4 đáng đọc kỹ nhất, vì chúng quyết định tên người nằm ở đâu. Tên nằm ở `trace_person`, nơi có thể sửa hoặc xoá khi một người yêu cầu. Audit log chỉ giữ mã.

Hai cách đọc sai có thể xảy ra với Bảng 1. Thứ nhất, L-5 không mở cửa: thiếu cấu hình luôn dẫn tới từ chối. Thứ hai, trace `real` vẫn bị từ chối với mã 422, kể cả khi người gửi có đủ vai, cho tới R1-24a.

## 3. Người dùng thử cho dev và staging giả lập

Phép thử tự động cần token mà không mở trình duyệt. Realm trong gói phát hành cố ý không cho làm việc đó. Vì vậy một script riêng, `tools/deploy/add_test_identities.sh`, thêm người dùng và client thử vào Keycloak của `make up` và `make test-staging`. Bảng 2 nêu những gì script thêm. Cách đọc: cột cuối là điều mà phép thử chứng minh.

**Bảng 2 - Người dùng và client thử**

| Thêm vào | Dùng để | Phép thử |
|---|---|---|
| Năm người dùng `test-<vai>`, chung một mật khẩu ngẫu nhiên | Đăng nhập với đúng một vai | Thiếu vai cho mã 403 và một sự kiện audit |
| Client `psim-e2e` | Token đúng như của web | Tải trace, rồi đọc tên người tải |
| Client `psim-e2e-short` | Token sống một giây | Token hết hạn cho mã 401 |
| Client `psim-e2e-other` | Token có đối tượng nhận là chương trình khác | Token sai đối tượng cho mã 401 |

Theo Bảng 2, ba client này nhận mật khẩu trực tiếp, nên không được đưa lên máy có dữ liệu thật. Script không nằm trong gói phát hành.

## 4. Phương án khác và giới hạn

Bảng 3 nêu phương án khác của các điểm có lựa chọn thật.

**Bảng 3 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| L-1 | Hỏi IdP về từng token | Mỗi request thêm một lần gọi, và IdP dừng thì API dừng ngay |
| L-1 | Tự viết phần kiểm chữ ký | Lỗi ở đây là lỗi bảo mật; nên dùng thư viện được nhiều người xem |
| L-2 | Đọc `resource_access` của Keycloak | IdP của tổ chức không có dạng claim đó |
| L-3 | Ghi tên đăng nhập làm `actor` | Tên đổi được và dùng lại được cho người khác |
| L-4 | Ghi người tải ngay trong bản ghi `Trace` | Cùng gói tin phải cho cùng kết quả S1, dù ai gửi |
| L-7 | Quản trị viên tự tạo realm theo hướng dẫn | Nhiều bước tay, dễ sai vai hoặc quên PKCE |

Theo Bảng 3, phần lớn lựa chọn đi theo hai ý: không phụ thuộc riêng vào Keycloak, và giữ kết quả của pipeline độc lập với người dùng.

Bảng 4 nêu các giới hạn còn lại. Cách đọc: cột cuối là nơi tôi đề xuất xử lý; những chỗ ghi "đề xuất" chưa có trong Bảng 42 của IMP.

**Bảng 4 - Giới hạn còn lại**

| Giới hạn | Hệ quả | Làm ở |
|---|---|---|
| Container `api` không có đường ra khỏi máy chủ | IdP riêng của tổ chức chưa dùng được, vì `api` không tải được khoá công khai. Keycloak đi kèm thì dùng được | Đề xuất: quyết khi biết IdP của tổ chức, trước R1-24a |
| Một upload chưa gắn với người tạo ra nó | Một Trace Custodian khác biết mã 128 bit của upload thì đọc và nối tiếp được | Đề xuất: trước R1-24a |
| Job S1 chưa có trace, nên mọi Trace Custodian xem được | Với trace thật, họ thấy được mã của trace | Đề xuất: trước R1-24a |
| Khoá một tài khoản có hiệu lực sau tối đa 5 phút 10 giây | Token đã phát vẫn đúng tới hết hạn | Chấp nhận |
| Bản mới của realm không tự vào máy đã cài | Đổi vai hoặc client cần một bước tay, ghi ở release notes | Chấp nhận |
| Web chưa có trang đăng nhập | Chỉ chương trình có token gọi được API | R1-03d |

Theo Bảng 4, ba dòng đầu không gây hại khi chỉ có trace lab, nhưng phải xong trước khi nhận trace thật.

## 5. Văn bản cần vá trong SAD

Pull request này không sửa SAD. Bảng 5 ghi đủ văn bản để người làm bản vá chép vào. Cách đọc: cột "Chỗ" chỉ mục trong bản 1.18; cột "Văn bản mới" là câu cần thêm hoặc thay.

**Bảng 5 - Văn bản cần vá trong SAD**

| Mã | Chỗ | Cách đổi | Văn bản mới |
|---|---|---|---|
| L-1 | Bảng B6-3 | Thêm một dòng | PyJWT 2.15.1, licence MIT, với cryptography (Apache-2.0 hoặc BSD-3-Clause): kiểm token OIDC. Rủi ro: lỗi ở đây là lỗi bảo mật, nên theo dõi bằng `make scan-deps` |
| L-1 | G.1.2, đoạn "Xác thực", sau câu "API kiểm mọi token" | Thêm một câu | API chỉ nhận RS256, PS256 và ES256, và cho đồng hồ lệch 10 giây. |
| L-2 | G.1.2, đoạn "Xác thực", sau câu về claim | Thêm một câu | Claim mặc định là `psim_roles`, một danh sách phẳng gồm tên các vai và giá trị `raw`; giá trị lạ bị bỏ qua. |
| L-3 | Bảng G1-6, dòng `actor` | Thêm một câu | Với `oidc`, mã là `sub` của token; tên đăng nhập không vào log. |
| L-4 | Bảng B5-7 | Thêm một dòng | `trace_person`: người của một trace, gồm mã, tên đăng nhập, vai và thời điểm vào danh sách |
| L-4 | G.1.2, luật "Danh sách của trace" | Thêm hai câu | Người tải trace lên vào danh sách Trace Custodian của trace đó. Khi hai người tải cùng các gói tin, cả hai vào danh sách. |
| L-4 | Bảng B7-3, dòng "Trace" | Thêm một câu | `GET /traces/{id}` trả cả danh sách người của trace. |
| L-5, L-6 | Bảng G2-3, sau `PSIM_OIDC_ISSUER` | Thêm ba dòng | `PSIM_OIDC_JWKS_URL`, không có mặc định: địa chỉ của khoá công khai, nhìn từ `api`. `PSIM_OIDC_AUDIENCE`, mặc định `psim-api`. `PSIM_OIDC_ROLES_CLAIM`, mặc định `psim_roles`. Khi thiếu `PSIM_OIDC_ISSUER`, API từ chối mọi người dùng |
| L-6 | Bảng mã lỗi ở B.7.6 | Thêm một câu | Không lấy được khoá công khai của IdP thì API trả 503 và `retryable` là `true`. |
| L-7 | G.1.2, đoạn "Xác thực" | Thêm một câu | Keycloak đi kèm có sẵn realm `psim` với các vai và client, không có người dùng, và chỉ nạp nó khi chưa có. |
| L-8 | B.7.3, điểm "Chưa có đăng nhập thì chưa nhận trace thật" | Thay cả điểm | **Chưa nhận trace thật.** Cho tới R1-24a, `POST /traces` từ chối `trace_class` là `real` với mã 422. |
| L-8 | Bảng B7-3, dòng "Audit" | Thêm một câu | Trả sự kiện mới nhất trước; `before` và `limit` để đọc trang sau. |

Theo Bảng 5, bản vá chạm năm part: B05, B06, B07, G01 và G02.
