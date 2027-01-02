# Giải pháp kiến trúc chi tiết — Hợp đồng API và định dạng

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Hợp đồng API và định dạng |
| Version | 1.30 |
| Status | Approved |
| Date | 2027-01-02 |
| Classification | Public |
| Phase | — *(chưa xác định; dự án chưa có mô hình phase)* |
| Abstraction Level | — *(chưa xác định; dự án chưa có khung abstraction level)* |
| Owner | Platform Architect (Hoan) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan) |
| Writing Convention | Tiếng Việt kỹ thuật, câu ngắn; thuật ngữ 3GPP và tên công cụ giữ nguyên tiếng Anh |
| Naming Convention | Long Document Structuring Method v0.1; quy tắc tên file ở `00_Khung_quan_tri.md` |
| Revision Method | patch-don't-rewrite |
| Part | 10 of 50 |
| Sections In This Part | §B.7.1 đến §B.7.7 |
| Depends On | B05, C08, D01 |
| Creation Order | 19 of 50 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của part | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Endpoint chạy lại S5, S6 và đọc Decode Report; quyền duyệt theo một admin | D-2: K-01, K-02; D-5 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản khi phê duyệt; nội dung part này không đổi | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-25 | Author Agent (Claude) | Tên port `ForPublishingEvents` | QD-9 | Platform Architect (Hoan) |
| 1.2 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.3 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-005 | Platform Architect (Hoan) |
| 1.4 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-004 | Platform Architect (Hoan) |
| 1.5 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-007 | Platform Architect (Hoan) |
| 1.6 | 2026-12-28 | Author Agent (Claude) | Bảng B7-2: `current.json` có lược đồ ở mục Z.2.12 | ADR-PSIM-006 | Platform Architect (Hoan) |
| 1.7 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-002 | Platform Architect (Hoan) |
| 1.8 | 2026-12-28 | Author Agent (Claude) | Bảng B7-3 thêm `GET /uploads/{id}` và `GET /ready`; năm điểm về thiết kế của các endpoint | ADR-PSIM-009 | Platform Architect (Hoan) |
| 1.9 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-010 | Platform Architect (Hoan) |
| 1.10 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-003 | Platform Architect (Hoan) |
| 1.11 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-012 | Platform Architect (Hoan) |
| 1.12 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-008 | Platform Architect (Hoan) |
| 1.13 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013, T-1 | Platform Architect (Hoan) |
| 1.14 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013 | Platform Architect (Hoan) |
| 1.15 | 2026-12-28 | Author Agent (Claude) | Mục B.7.2: ngoại lệ có hạn cho pack `raw` của trace lab | ADR-PSIM-014 | Platform Architect (Hoan) |
| 1.16 | 2026-12-29 | Author Agent (Claude) | Bảng B7-5 và đoạn sau nó: giá trị khi vắng của `tab`, cách ghi `ie` | ADR-PSIM-015 | Platform Architect (Hoan) |
| 1.17 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.18 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Cổng G0 | Platform Architect (Hoan) |
| 1.19 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | K-07, K-09, K-10 | Platform Architect (Hoan) |
| 1.20 | 2026-12-30 | Author Agent (Claude) | Bảng B7-3: `clock_offsets_ns` khi tải trace | ADR-PSIM-016, 017, 019, 020, 024, 025 | Platform Architect (Hoan) |
| 1.21 | 2026-12-30 | Author Agent (Claude) | Endpoint `/viewer-session`, danh sách người của trace, cách đọc trang của audit; cache khi đòi đăng nhập | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | Endpoint mới ở Bảng B7-3; kích hoạt nội dung và khoá của thư mục publish; `psim pack export`; bỏ câu dẫn tới ngoại lệ của pack `raw` | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Bảng B7-3: danh sách bộ binding, pack và lần phát hiện, xem thử pack, phạm vi của message; mục B.7.3: job S9 và mã của bộ binding; Bảng B7-7: `state.not_allowed` | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | `Idempotency-Key`, mã 507 và upload bỏ dở; quy tắc của `msg` | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## B.7 Hợp đồng API và định dạng trao đổi

Chương này định nghĩa ranh giới giữa backend và frontend: frontend lấy dữ liệu ở đâu, theo đường dẫn nào, và ở định dạng nào. Nó cũng định nghĩa deep link, mô hình lỗi, và kênh sự kiện cho chế độ live.

Chương đứng sau các chương C.8 và D.1 trong thứ tự tạo, vì nó chuyên chở đúng hai thứ mà hai chương đó định nghĩa: Evidence Pack và Scenario Pack. Lược đồ chi tiết của từng file nằm ở Phụ lục Z.2; chương này nêu đường dẫn và quy tắc.

Có một ý xuyên suốt chương, đến từ quyết định AD-12: Viewer đọc file tĩnh. Phần lớn người dùng chỉ xem, và thứ họ xem là dữ liệu đã xuất bản, không đổi. Vì vậy đường đọc chính không đi qua API; nó đi qua một cây thư mục mà bất kỳ web server nào cũng phục vụ được. API chỉ cần cho những việc tạo ra dữ liệu: tải trace, bind, duyệt.

### B.7.1 Nguyên tắc API và đánh phiên bản

Mục này nêu các quy tắc chung của mọi endpoint. Chúng được chọn để frontend và các công cụ khác dùng API mà không cần đọc mã của backend.

Bảng B7-1 liệt kê các quy tắc. Cách đọc: cột "Lý do" gắn mỗi quy tắc với một yêu cầu hoặc một quyết định.

**Bảng B7-1 – Nguyên tắc của API**

| Quy tắc | Nội dung | Lý do |
|---|---|---|
| Kiểu | Tài nguyên và JSON trên HTTPS; gốc là `/api/v1` | Đơn giản; FastAPI sinh tài liệu OpenAPI từ mã |
| Hợp đồng | File OpenAPI được sinh khi build và lưu trong Git; frontend sinh kiểu TypeScript từ file đó | Lệch giữa hai phía bị bắt ở CI |
| Phiên bản | Số phiên bản nằm trong đường dẫn; trong `v1` chỉ thêm, không đổi nghĩa và không xoá | Deep link và công cụ ngoài không gãy |
| Phiên bản của dữ liệu | Mỗi file JSON có `schema_version` riêng | File tĩnh sống lâu hơn một phiên bản API |
| Định danh | Mã như `trace_id`, `pack_id`, `instance_id` là chuỗi; client không phân tích cấu trúc của chúng. Mỗi mã là duy nhất trong cả hệ thống, theo AD-21 | Cho phép đổi cách sinh mã; `GET /instances/{id}` không cần biết trace nào |
| Thời gian | Thời điểm của message là số nguyên nano giây từ epoch; các thời điểm khác là chuỗi ISO 8601 ở UTC | Không mất độ chính xác; không phụ thuộc múi giờ |
| Danh sách | Phân trang bằng con trỏ; có giới hạn kích thước trang | Trace dài có hàng nghìn instance |
| Việc dài | Trả `202 Accepted` kèm một job; tiến độ đọc qua job hoặc qua kênh sự kiện | Pipeline chạy hàng phút |
| Lặp an toàn | Endpoint tạo job nhận header `Idempotency-Key`, 16 đến 64 ký tự. Cùng khoá và cùng nội dung thì trả job cũ | Gửi lại sau lỗi mạng không tạo hai job |
| Xác thực | Bearer token của OIDC; vai lấy từ claim của token | AD-14; chi tiết ở mục G.1.2 |
| Lỗi | Định dạng Problem Details, theo mục B.7.6 | Một cách xử lý lỗi cho mọi endpoint |

Theo Bảng B7-1, có hai lớp phiên bản. Phiên bản của API bảo vệ các lời gọi. Phiên bản của lược đồ bảo vệ các file. Hai lớp tiến độc lập: một Evidence Pack xuất bản hôm nay phải đọc được sau khi API đã lên `v2`.

API không trả dữ liệu thô của trace. Không endpoint nào trả file PCAP, và không endpoint nào trả giá trị key, theo quy tắc ở mục C.3.9. Trace chỉ rời hệ thống khi Trace Custodian tải về qua một endpoint riêng, có ghi audit.

### B.7.2 API đọc cho Viewer

Viewer cần bốn loại dữ liệu: danh mục của story, một biến thể, bằng chứng của biến thể đó, và cấu trúc theo spec của một message. Mục này nêu nơi lấy từng loại.

Hình B7-1 vẽ các lần đọc khi một người xem đi từ Home tới một popup. Cách đọc: thời gian đi từ trên xuống; mọi lần đọc là `GET` tới file tĩnh.

**Hình B7-1 – Chuỗi đọc dữ liệu của Viewer**

```mermaid
sequenceDiagram
  participant V as Trình duyệt
  participant S as Static publish root
  V->>S: current.json
  S-->>V: content_rev hiện hành, phiên bản của chỉ mục evidence
  V->>S: scenario/REV/index.json
  S-->>V: 11 case, 53 biến thể, topology của Home
  Note over V: Người xem chọn biến thể 4g/3a
  V->>S: scenario/REV/4g/3a.json
  S-->>V: màn hình và bước
  V->>S: evidence/index.json
  S-->>V: các pack của từng biến thể, pack mặc định
  V->>S: evidence/PACK/bindings.json
  S-->>V: trạng thái của từng bước
  Note over V: Người xem bấm vào bước s2
  V->>S: evidence/PACK/messages/1532.0.json
  S-->>V: cây IE, byte, data source
  V->>S: spec/REV/s1ap.UEContextReleaseRequest.json
  S-->>V: cấu trúc theo spec
```

Theo Hình B7-1, mở một popup cần hai file nhỏ. Yêu cầu QR-01 đặt mục tiêu dưới 300 mili giây ở phân vị 95. Vì cả hai là file tĩnh, có nén và có cache, mục tiêu này phụ thuộc mạng và kích thước file, không phụ thuộc tải của server.

Bảng B7-2 liệt kê các file mà Viewer đọc. Cách đọc: đường dẫn tính từ static publish root; `REV` là `content_rev`, `PACK` là `pack_id`.

**Bảng B7-2 – File tĩnh mà Viewer đọc**

| Đường dẫn | Nội dung | Đổi khi | Lược đồ |
|---|---|---|---|
| `current.json` | `content_rev` hiện hành; phiên bản của chỉ mục evidence; phiên bản ứng dụng tối thiểu | Mỗi lần xuất bản | Z.2.12 |
| `scenario/REV/index.json` | Story, case, danh sách biến thể, topology, trạng thái và màu | Không bao giờ | Z.2.1 |
| `scenario/REV/<gen>/<id>.json` | Một biến thể: màn hình, lifeline, bước | Không bao giờ | Z.2.1 |
| `spec/REV/<spec_key>.json` | Một Spec Entry | Không bao giờ | Z.2.6 |
| `evidence/index.json` | Với mỗi biến thể: danh sách pack, pack mặc định, outcome và số bước theo trạng thái của từng pack | Mỗi lần xuất bản hoặc gỡ pack | Z.2.4 |
| `evidence/PACK/pack.json` | Thông tin của pack | Không bao giờ | Z.2.4 |
| `evidence/PACK/bindings.json` | Binding của mọi bước | Không bao giờ | Z.2.4 |
| `evidence/PACK/messages/<frame>.<sub>.json` | Message detail | Không bao giờ | Z.2.5 |
| `evidence/PACK/deviation.json` | Deviation Report | Không bao giờ | C.11.5 |
| `evidence/PACK/annotations.json` | Chú thích, đã chuyển từ Markdown sang dạng có cấu trúc | Không bao giờ | Z.2.4 |

Theo Bảng B7-2, chỉ hai file thay đổi: `current.json` và `evidence/index.json`. Mọi file khác nằm dưới một thư mục mang mã phiên bản hoặc mã pack, và không bao giờ đổi nội dung. Đây là cơ sở của chính sách cache ở mục B.7.4.

**Pack ở chế độ `raw`.** Anh đã duyệt X-1: pack `raw` chỉ dành cho vai được phép. Pack loại này không nằm dưới static publish root. Nó được phục vụ qua API, ở `/api/v1/evidence/<pack_id>/`, với cùng tên file và cùng lược đồ như Bảng B7-2, sau khi kiểm vai của người gọi. Frontend dùng một lớp truy cập dữ liệu duy nhất; lớp đó chỉ đổi địa chỉ gốc theo loại pack. Chỉ mục evidence ghi `privacy_profile` của từng pack, để giao diện biết phải đọc ở đâu và có cần đăng nhập không.

**Tìm kiếm.** Ở chế độ static, không có server để tìm kiếm. Chỉ mục của scenario đủ nhỏ để trình duyệt tìm trong bộ nhớ: tên biến thể, tên message, tên IE trong `key_ies`. Tìm trong nội dung của message detail không thuộc phạm vi của Viewer; đó là việc của Studio và của MCP server.

### B.7.3 API cho Studio

Studio là giao diện của Trace Custodian, Reviewer và Content Author. Nó tạo và sửa dữ liệu, nên dùng API. Mục này liệt kê các tài nguyên, theo các use case UC-03 đến UC-06 ở Bảng B2-3.

Bảng B7-3 liệt kê các nhóm endpoint. Cách đọc: đường dẫn tính từ `/api/v1`; cột "Vai" là vai tối thiểu; `TC` là Trace Custodian, `RV` là Reviewer, `CA` là Content Author.

**Bảng B7-3 – Các nhóm endpoint của Studio**

| Nhóm | Endpoint chính | Vai | Ghi chú |
|---|---|---|---|
| Người gọi | `GET /me` | — | Mã người, tên và các vai của người gọi; mọi người có token đều gọi được. Studio dùng nó để ẩn màn hình, không để bảo vệ |
| Tải trace | `POST /uploads`, `PATCH /uploads/{id}`, `GET /uploads/{id}`, `POST /traces` | TC | Tải theo từng phần, tiếp tục được sau khi đứt; `POST /traces` gộp các file đã tải và chạy S1, rồi S2; `clock_offsets_ns` là trường tuỳ chọn, khai độ lệch đồng hồ của từng điểm bắt |
| Trace | `GET /traces`, `GET /traces/{id}`, `DELETE /traces/{id}` | TC | Xoá là chuyển sang `purged`, theo Hình C1-2. `GET /traces/{id}` trả cả danh sách người của trace |
| Topology | `GET` và `PUT /traces/{id}/topology` | TC | Bản nháp do S2 gợi ý, theo Bảng C2-2 |
| Key | `POST /keys`, `GET /keys`, `DELETE /keys/{id}` | TC | `GET` không bao giờ trả giá trị key |
| Giải mã | `GET /traces/{id}/probe`, `POST` và `GET /traces/{id}/manifests`, `GET /manifests/{id}`, `GET /manifests/{id}/report` | TC | `POST` chạy S2 với key đã chọn, rồi S3 đến S6, và trả một job; `GET /traces/{id}/probe` trả cả bản nháp Topology Map; `/report` trả Decode Report của mục C.1.4 |
| Chạy lại | `POST /manifests/{id}/correlations`, `POST` và `GET /manifests/{id}/detections` | TC; `GET`: TC, RV | Chạy lại từ S5, hoặc chỉ S6, với luật và signature hiện tại; tạo một lần chạy mới, không ghi đè lần cũ. `GET` liệt kê các lần phát hiện |
| Job | `GET /jobs/{id}`, `POST /jobs/{id}/cancel` | TC | Trạng thái, stage, tiến độ, kết quả, job kế tiếp, lỗi. Huỷ job S9 cần quyền của quyết định đó |
| Sẵn sàng | `GET /ready` | — | Cho Docker: cơ sở dữ liệu trả lời, thư mục chờ ghi được, có worker còn sống |
| Phiên xem | `PUT`, `DELETE` và `GET /viewer-session` | — | `PUT` đặt cookie, `DELETE` xoá cookie, `GET` trả lời proxy với mã 204, 401 hoặc 403 |
| UE | `GET /manifests/{id}/ues`, `GET /ues/{id}/timeline` | TC, RV | Lọc theo định danh, giao diện, khoảng thời gian |
| Instance | `GET /manifests/{id}/instances`, `GET /instances/{id}`, `POST /instances` | TC, RV | Lọc theo biến thể, outcome, điểm tin cậy; mặc định là lần phát hiện hiện hành, tham số `detection` chọn lần khác; `POST` tạo instance thủ công |
| Message | `GET /manifests/{id}/messages/{key}` | TC, RV | Message detail do S8 ghi, cho message đã bind; frame chưa bind để tới R2 |
| Binding | `POST /instances/{id}/bindings`, `GET` và `PATCH /bindingsets/{id}` | TC | `POST` chạy S7; `PATCH` nhận các thao tác ở Bảng C8-4 |
| Chú thích | `GET`, `POST`, `PATCH /bindingsets/{id}/annotations` | TC, RV | Chấp nhận hoặc bỏ bản nháp của AI |
| Review | `GET /bindingsets`, `POST /bindingsets/{id}/submit`, `/return`, `/approve` | TC; RV | `GET` cho TC và RV, liệt kê các bộ binding, gồm bộ đang chờ duyệt. Theo Hình C8-2; `/approve` chỉ nhận tài khoản admin giữ vai Reviewer, theo D-5, và ghi `self_approved` khi người duyệt cũng là người chuẩn bị |
| Pack | `GET /packs`, `GET /packs/{id}`, `POST /packs/{id}/publish`, `/withdraw`, `/default` | RV; `GET`: TC, RV | Xuất bản, gỡ, đặt làm mặc định |
| Pack `raw` | `GET /evidence/{pack_id}/{path}` | TC, RV | Một file của pack `raw`, cho Reviewer có quyền `raw` và Trace Custodian của trace. Pack `pseudonymized` cũng đọc được, để xem thử, bởi TC và RV được thấy trace; việc này không ghi audit. Pack đã gỡ trả 404. Trình duyệt không lưu; audit ghi một sự kiện khi mở `pack.json` |
| Nội dung | `GET /content/revisions`, `POST /content/build`, `GET /content/validate` | CA | Chạy `validate` và `build` trên một commit |
| Audit | `GET /audit` | Admin | Lọc theo người, trace, pack, loại sự kiện. Trả sự kiện mới nhất trước; `before` và `limit` để đọc trang sau |

Theo Bảng B7-3, một tập Binding đang được soạn là một tài nguyên riêng, tên `bindingset`. Mã của bộ binding là `<instance>@<content_rev>`. Nó tồn tại từ lúc stage S7 chạy tới lúc thành Evidence Pack. Cách tách này giữ cho pack luôn bất biến: mọi chỉnh sửa diễn ra trên `bindingset`, và pack chỉ được sinh một lần, khi duyệt.

Sáu điểm về thiết kế của các endpoint này:

- **Tải file lớn.** Trace có thể tới hàng gigabyte. Trình duyệt tải theo từng phần; mỗi phần là một `PATCH` có tối đa 16 MiB, với vị trí bắt đầu ở header `Upload-Offset`. Server kiểm hash của cả file khi xong. Nếu kết nối đứt, trình duyệt hỏi `GET /uploads/{id}` để biết số byte đã nhận, rồi tải tiếp từ đó (ADR-PSIM-009, điểm H-1). Upload không có dữ liệu mới trong 24 giờ thì bị xoá, trừ khi một job S1 cần nó.
- **S1 kéo theo S2.** S1 xong thì worker tự xếp S2, và mã của job S2 nằm trong kết quả của job S1. Chuỗi dừng sau S2, vì người dùng phải chọn key và Topology Map cho S3, theo mục E.5.1 (điểm H-5).
- **Chưa nhận trace thật.** Cho tới R1-24a, `POST /traces` từ chối `trace_class` là `real` với mã 422.
- **Sửa binding bằng thao tác.** `PATCH /bindingsets/{id}` không nhận cả tập binding mới. Nó nhận một danh sách thao tác, ví dụ "gán message 1532.0 cho bước s2". Server áp thao tác, chạy lại thuật toán cho các bước xung quanh như mục C.8.4 đã nêu, và trả về tập binding mới. Cách này cho audit log có nghĩa: mỗi dòng là một việc người dùng đã làm.
- **Ghi vào thư mục đã xuất bản.** Mọi việc ghi vào thư mục đã xuất bản là một job S9. API kiểm quyết định trước khi xếp hàng, và worker kiểm lại rồi ghi audit.
- **Cùng use case với CLI.** Mỗi endpoint tạo job gọi đúng use case mà lệnh `psim` tương ứng gọi, theo Bảng C1-1. Không có logic nào chỉ có ở API hoặc chỉ có ở CLI.

MCP server không dùng các endpoint này. Nó đọc trực tiếp qua các port của ứng dụng, trong cùng tiến trình `psim mcp`, theo AD-17. Chương E.7 mô tả.

### B.7.4 Bố cục static publish

Static publish root là thư mục mà proxy phục vụ dưới đường dẫn `/static/`. Mục này nêu bố cục của nó, cách nó được cập nhật, và cách nó được cache.

Cây thư mục như sau. Nó là hình chiếu của thư mục `/data/publish/` ở mục B.5.5.

```text
/static/
  current.json
  scenario/
    <content_rev>/
      index.json
      4g/1a.json ... 4g/11b.json
      5g/1a.json ... 5g/11b.json
  spec/
    <content_rev>/
      index.json
      s1ap.UEContextReleaseRequest.json ...
  evidence/
    index.json
    <pack_id>/
      pack.json  bindings.json  deviation.json  annotations.json
      messages/1532.0.json ...
```

Việc xuất bản phải nguyên tử: người xem không bao giờ thấy một trạng thái nửa chừng. Hình B7-2 vẽ thứ tự ghi. Cách đọc: file con trỏ được ghi sau cùng.

**Hình B7-2 – Thứ tự ghi khi xuất bản**

```mermaid
flowchart LR
  A["Ghi thư mục mới<br/>scenario, spec hoặc evidence"]
  B["Kiểm: đủ file, đúng hash"]
  C["Ghi evidence/index.json mới<br/>bằng cách đổi tên file"]
  D["Ghi current.json mới<br/>bằng cách đổi tên file"]
  E["Người xem tải lại current.json<br/>và thấy bản mới"]
  A --> B
  B --> C
  C --> D
  D --> E
```

Theo Hình B7-2, thư mục mới tồn tại trước khi có con trỏ nào trỏ tới nó. Nếu việc xuất bản hỏng giữa chừng, con trỏ vẫn trỏ tới bản cũ, và bản cũ vẫn đầy đủ. Mỗi lúc chỉ một lệnh đổi thư mục publish; lệnh khác chờ.

Xuất bản một pack giữ nguyên `content_rev` của `current.json`, trừ lần xuất bản đầu tiên. Lệnh `psim content activate` đổi nó, sau khi đọc đủ mọi file của bản build.

Bảng B7-4 nêu chính sách cache. Cách đọc: hai loại file có hai chính sách ngược nhau.

**Bảng B7-4 – Chính sách cache của static publish**

| Loại file | Ví dụ | Chính sách | Lý do |
|---|---|---|---|
| Bất biến | Mọi file dưới `scenario/REV/`, `spec/REV/`, `evidence/PACK/` | Cache dài hạn, đánh dấu không đổi | Nội dung gắn với mã trong đường dẫn |
| Con trỏ | `current.json`, `evidence/index.json` | Luôn hỏi lại server; dùng ETag | Đổi mỗi lần xuất bản; nhỏ |

Theo Bảng B7-4, sau lần xem đầu, một người xem quay lại chỉ tải hai file con trỏ. Mọi thứ khác đến từ cache của trình duyệt. Khi proxy đòi đăng nhập, mọi file có `Cache-Control: private, no-cache`.

**Gói mang đi.** Vì static publish root tự đủ, nó có thể được đóng thành một file nén, cùng với bản build của frontend, và chép sang máy khác. Bảng B3-3 đã nêu công dụng: đào tạo ở nơi không nối được với hệ thống. Lệnh đóng gói chỉ lấy pack ở chế độ `pseudonymized`; nó từ chối khi chỉ mục có pack `raw` được chọn. Lệnh là `psim pack export`. File ZIP có `site/`, dùng bản build đặt route sau dấu thăng, và `start.py`, chương trình mở gói bằng Python 3.8 trở lên ở `127.0.0.1`. Pack đã bị thay không vào gói. Mã băm của mọi file được kiểm trước khi file ZIP xuất hiện.

**Dọn dẹp.** Các `content_rev` cũ không bị xoá ngay, vì deep link và pack cũ còn trỏ tới chúng. Một bản cũ được xoá khi không còn pack đã xuất bản nào dùng nó và đã qua một thời hạn giữ. Thời hạn là tham số cấu hình, ở chương G.2.

### B.7.5 Deep link

Yêu cầu FR-19 đòi mọi màn hình và mọi bước có deep link ổn định. Một deep link là một URL mà khi mở sẽ đưa người xem tới đúng một chỗ: một biến thể, một bước, một message, thậm chí một IE. Mục này định nghĩa định dạng.

Deep link dùng trực tiếp các định danh ở Bảng B5-3. Dạng tổng quát:

```text
/s/<gen>/<variant>/<screen>?step=<step>&pack=<pack_id>&msg=<frame>.<sub>&tab=<tab>&ie=<path>&rev=<content_rev>
```

Bảng B7-5 nêu từng phần. Cách đọc: chỉ ba phần đầu trong đường dẫn là bắt buộc; mọi tham số sau dấu hỏi là tuỳ chọn.

**Bảng B7-5 – Các phần của deep link**

| Phần | Ý nghĩa | Khi vắng |
|---|---|---|
| `gen`, `variant`, `screen` | Thế hệ, biến thể và màn hình, ví dụ `/s/4g/3a/main` | Bắt buộc |
| `step` | Bước được chọn và cuộn tới, ví dụ `s2` | Không chọn bước nào |
| `pack` | Evidence Pack đang xem | Pack mặc định của biến thể |
| `msg` | Message đang mở trong popup, khi bước có nhiều message | Message chính của bước |
| `tab` | Tab của popup: `decoded`, `hex` hoặc `spec` | Tab theo trạng thái của bước, ở Hình E4-4 |
| `ie` | Node của cây IE được chọn, ghi bằng chỉ số của từng tầng, ví dụ `0.3.1` | Không chọn node nào |
| `rev` | `content_rev` của scenario | Bản hiện hành |

Theo Bảng B7-5, một link ngắn như `/s/4g/3a/main?step=s2` luôn mở bản mới nhất. Một link đầy đủ, có `pack` và `rev`, mở đúng thứ người gửi đã thấy. Giao diện cho người dùng chọn chép loại nào.

Ba tham số của popup có thêm quy tắc, theo ADR-PSIM-015, điểm Y-1 và Y-8, và ADR-PSIM-079, điểm SM-1:

- **`step`.** Khi bước là một message, chỉ `step` là đủ để popup mở. Tham số `tab` chỉ chọn tab.
- **`ie`.** Mỗi số là thứ tự của node trong tầng của nó, tính từ 0. Nhóm "Tầng dưới" của mục E.4.2 được ghi là `c`. Đường này bền trong một pack, vì pack không bao giờ đổi. Khi người xem đổi sang bước khác, `ie` bị bỏ.
- **`msg`.** Có thể là một message của bước, hoặc một message bao ngoài của nó. Với message chính, link bỏ `msg`. Giá trị khác mở message chính. Khi đổi bước hoặc đổi pack, `msg` bị bỏ.

Vì vậy, một link có `ie` nên có cả `pack`: khi pack mặc định đổi, cùng một đường có thể chỉ tới một node khác.

Deep link chỉ bền khi các định danh bên trong bền. Bảng B7-6 nêu điều gì bảo đảm từng định danh, và giao diện làm gì khi một định danh không còn. Cách đọc: cột cuối là hành vi mà mục E.1.2 phải hiện thực.

**Bảng B7-6 – Độ bền của deep link**

| Định danh | Bảo đảm bởi | Khi không còn |
|---|---|---|
| Biến thể, màn hình | Quy tắc định danh ở Bảng A5-1 | Trang báo không tìm thấy, kèm link về Home |
| Bước | Lớp kiểm "ổn định" ở Bảng D1-8 | Mở màn hình, không chọn bước; báo rằng bước đã bị bỏ |
| Pack | Pack bất biến; pack cũ được giữ ở trạng thái `superseded` | Còn giữ: mở, kèm dòng báo có bản mới. Đã gỡ: mở pack mặc định, kèm thông báo |
| Message key | Gắn với pack, và pack bất biến | Không xảy ra khi pack còn |
| `content_rev` | Bản cũ được giữ theo mục B.7.4 | Mở bản hiện hành, kèm thông báo |

Theo Bảng B7-6, deep link không bao giờ dẫn tới một trang lỗi trống khi biến thể còn tồn tại. Nó luôn mở được thứ gần nhất và nói rõ điều gì đã khác.

Hai lưu ý:

- **Deep link không mang quyền.** Một link tới pack `raw` chỉ mở được khi người mở đã đăng nhập và có vai phù hợp. Nếu không, giao diện đề nghị mở pack `pseudonymized` của cùng biến thể, nếu có.
- **Deep link không mang định danh thuê bao.** URL chỉ chứa mã của hệ thống: biến thể, bước, pack, message key. Nó không chứa IMSI hay bất kỳ giá trị nào từ trace. URL vì vậy an toàn khi nằm trong log của proxy và trong lịch sử trình duyệt.

Studio có deep link riêng, dưới đường dẫn `/studio/`, cho trace, UE và instance. Chúng dùng cùng nguyên tắc, nhưng luôn đòi đăng nhập.

Về kỹ thuật, các đường dẫn này do frontend xử lý. Web server phải trả trang gốc của ứng dụng cho mọi đường dẫn dưới các tiền tố route của ứng dụng, ví dụ `/s/` và `/studio/`; Bảng E1-2 liệt kê đủ. Đây là một dòng cấu hình của proxy, và là yêu cầu duy nhất mà chế độ static đặt lên web server. Mục E.1.2 nêu phương án thay thế cho nơi không đặt được cấu hình đó.

### B.7.6 Mô hình lỗi

Mọi endpoint của API báo lỗi theo cùng một định dạng. Mục này định nghĩa định dạng đó, và nối nó với bốn loại lỗi của pipeline ở Bảng B4-5.

API dùng định dạng Problem Details của RFC 9457, với kiểu nội dung `application/problem+json`. Ví dụ:

```json
{
  "type": "https://psim.example/problems/trace.invalid-format",
  "title": "File không phải là PCAP hoặc PCAPNG",
  "status": 422,
  "detail": "capinfos không đọc được file upload-7f3a. Dòng đầu của lỗi: 'The file isn't a capture file in a format that Wireshark understands.'",
  "instance": "/api/v1/traces",
  "code": "trace.invalid_format",
  "retryable": false,
  "job_id": null,
  "errors": []
}
```

Năm trường đầu là của RFC. Bốn trường sau là phần mở rộng của dự án. Trường `code` là mã ổn định, dành cho chương trình; frontend dùng nó để chọn thông báo và hành động, không dùng `title`. Trường `retryable` nói việc gửi lại có ích hay không. Trường `errors` mang danh sách lỗi chi tiết khi kiểm dữ liệu đầu vào, mỗi lỗi kèm vị trí của trường sai.

Bảng B7-7 nối mã trạng thái HTTP với tình huống. Cách đọc: cột "Loại ở Bảng B4-5" chỉ áp cho lỗi của job.

**Bảng B7-7 – Mã trạng thái và tình huống lỗi**

| Mã | Tình huống | Ví dụ của `code` | Loại ở Bảng B4-5 |
|---|---|---|---|
| 400 | Yêu cầu sai cú pháp | `request.malformed` | — |
| 401 | Chưa đăng nhập, hoặc token hết hạn | `auth.required` | — |
| 403 | Vai không đủ; hoặc người duyệt trùng người chuẩn bị, khi `PSIM_FOUR_EYES` được bật | `auth.forbidden`, `review.same_person` | — |
| 404 | Tài nguyên không tồn tại, hoặc người gọi không được biết nó tồn tại | `trace.not_found` | — |
| 409 | Trạng thái không cho phép thao tác | `pack.already_published`, `trace.busy`, `state.not_allowed` | — |
| 422 | Dữ liệu đúng cú pháp nhưng không hợp lệ | `trace.invalid_format`, `key.invalid_length`, `scenario.validation_failed`, `idempotency.key_reused` | Lỗi đầu vào |
| 429 | Quá giới hạn tần suất | `rate.limited` | — |
| 503 | Phụ thuộc tạm thời không sẵn sàng | `storage.unavailable` | Lỗi tạm thời |
| 507 | Đĩa còn dưới 10 phần trăm | `storage.full` | — |

Theo Bảng B7-7, lỗi của công cụ và lỗi dữ liệu cục bộ không có dòng nào. Chúng không phải lỗi của một lời gọi API. Chúng xảy ra bên trong job, sau khi API đã trả `202`. Không lấy được khoá công khai của IdP thì API trả 503 và `retryable` là `true`.

Lỗi của job được đọc từ tài nguyên job. Một job thất bại có trường `error` cùng định dạng Problem Details, với `code` như `tool.tshark_failed`, kèm stage đang chạy và phần đầu của đầu ra lỗi của công cụ. Lỗi dữ liệu cục bộ không làm job thất bại; nó được đếm trong kết quả của job, ví dụ số frame hỏng, và hiện như cảnh báo.

Ba quy tắc về nội dung của thông báo lỗi:

- **Không lộ dữ liệu nhạy cảm.** `detail` không chứa giá trị key, không chứa định danh thuê bao, và không chứa đường dẫn đầy đủ trên máy chủ.
- **Nói điều người dùng làm được.** Với lỗi đầu vào, thông báo nêu thứ cần sửa. Với lỗi của scenario, nó nêu file, dòng và mã quy tắc, như mục D.1.7.
- **Có mã để tra.** Mỗi lỗi của job mang `job_id`. Người vận hành dùng mã này để tìm log tương ứng.

Ở chế độ static không có API, nên chỉ có một loại lỗi: không tải được file. Frontend phân biệt hai trường hợp. File con trỏ không tải được nghĩa là mất mạng hoặc server ngừng. File bất biến không tải được, trong khi con trỏ trỏ tới nó, nghĩa là bản xuất bản hỏng; giao diện báo rõ và nêu đường dẫn của file.

### B.7.7 Kênh sự kiện cho Live

Hai tình huống cần server đẩy dữ liệu tới trình duyệt: tiến độ của job trong Studio, và chế độ live theo FR-17. Mục này định nghĩa một kênh chung cho cả hai.

Kênh dùng Server-Sent Events. Đây là một kết nối HTTP mà server giữ mở và ghi dần các sự kiện. Tôi chọn nó thay cho WebSocket vì ba lý do: dữ liệu chỉ đi một chiều, từ server tới trình duyệt; nó đi qua proxy HTTP thông thường mà không cần cấu hình riêng; và trình duyệt tự nối lại khi đứt, kèm mã của sự kiện cuối đã nhận.

Có hai endpoint:

- `GET /api/v1/events?job=<id>` cho tiến độ của một job.
- `GET /api/v1/live/<session_id>/events` cho một phiên live.

Bảng B7-8 liệt kê các loại sự kiện. Cách đọc: cột "Dữ liệu" nêu nội dung chính của sự kiện.

**Bảng B7-8 – Các loại sự kiện**

| Kênh | Loại | Dữ liệu |
|---|---|---|
| Job | `job.progress` | Stage; số frame đã xử lý; ước lượng còn lại |
| Job | `job.stage` | Stage vừa xong và stage kế tiếp |
| Job | `job.done`, `job.failed` | Kết quả tóm tắt, hoặc lỗi theo mục B.7.6 |
| Live | `capture.status` | Trạng thái của Capture Agent; số gói; số gói rơi |
| Live | `message` | Tóm tắt của các Message Record mới: message key, thời điểm, giao diện, hai node, loại message |
| Live | `instance.opened`, `instance.updated`, `instance.closed` | Ứng viên của stage Detect: họ, biến thể đang dẫn đầu, outcome khi đóng |
| Live | `binding.updated` | Trạng thái mới của các bước của instance đang theo dõi |
| Cả hai | `heartbeat` | Rỗng; giữ kết nối và cho biết server còn sống |

Theo Bảng B7-8, sự kiện live chỉ mang tóm tắt. Khi người xem bấm vào một message, trình duyệt lấy message detail qua endpoint ở Bảng B7-3. Kênh sự kiện không bao giờ mang cây IE.

Bốn quy tắc của kênh:

1. **Có thứ tự và nối lại được.** Mỗi sự kiện có một số thứ tự tăng dần trong kênh của nó. Khi nối lại, trình duyệt gửi số cuối đã nhận, và server gửi tiếp từ đó. Server giữ một cửa sổ sự kiện gần đây; nếu trình duyệt vắng quá lâu, nó nhận một sự kiện báo phải tải lại trạng thái từ API.
2. **Gom nhóm.** Sự kiện `message` được gom theo khoảng thời gian ngắn và gửi thành lô. Một cơn bão message không thành một cơn bão sự kiện.
3. **Cùng quyền với API.** Kết nối sự kiện đòi cùng token và cùng vai với endpoint tương ứng. Phiên live chỉ dành cho Trace Custodian và Reviewer.
4. **Cùng quy tắc riêng tư.** Sự kiện `message` không mang định danh thuê bao. Nó mang mã UE Context của phiên, không mang IMSI.

Về hiện thực: port `ForPublishingEvents`, ở Bảng B4-2, nhận sự kiện từ worker. Adapter của nó dùng cơ chế thông báo của PostgreSQL để chuyển sự kiện tới tiến trình API, và tiến trình API ghi ra các kết nối đang mở. Cách này giữ đúng AD-14: PostgreSQL là dịch vụ có trạng thái duy nhất, không thêm message broker. Giới hạn của nó, về số sự kiện mỗi giây, được xét ở mục C.10.4, cùng với ngân sách độ trễ của chế độ live.

Tóm lại, chương này đặt ba hợp đồng. Viewer đọc một cây file tĩnh, bất biến trừ hai con trỏ. Studio dùng một API theo tài nguyên, với job cho việc dài và một định dạng lỗi duy nhất. Deep link dùng các định danh ổn định của mô hình dữ liệu. Phụ lục Z.2 tiếp theo cho lược đồ chính thức của từng file đã nêu ở đây.
