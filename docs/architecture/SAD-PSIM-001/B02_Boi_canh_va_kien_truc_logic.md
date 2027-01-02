# Giải pháp kiến trúc chi tiết — Bối cảnh và kiến trúc logic

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Bối cảnh và kiến trúc logic |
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
| Part | 6 of 50 |
| Sections In This Part | §B.2.1 đến §B.3.6 |
| Depends On | B01 |
| Creation Order | 5 of 50 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của part | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Vai Reviewer là đúng một admin; đầu ra của S2 là báo cáo Probe | D-5; D-2: K-03 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản khi phê duyệt; nội dung part này không đổi | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | QD-1 đến QD-13 | Platform Architect (Hoan) |
| 1.2 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.3 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-005 | Platform Architect (Hoan) |
| 1.4 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-004 | Platform Architect (Hoan) |
| 1.5 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-007 | Platform Architect (Hoan) |
| 1.6 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-006 | Platform Architect (Hoan) |
| 1.7 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-002 | Platform Architect (Hoan) |
| 1.8 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-009 | Platform Architect (Hoan) |
| 1.9 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-010 | Platform Architect (Hoan) |
| 1.10 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-003 | Platform Architect (Hoan) |
| 1.11 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-012 | Platform Architect (Hoan) |
| 1.12 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-008 | Platform Architect (Hoan) |
| 1.13 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013, T-1 | Platform Architect (Hoan) |
| 1.14 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013 | Platform Architect (Hoan) |
| 1.15 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-014 | Platform Architect (Hoan) |
| 1.16 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-015 | Platform Architect (Hoan) |
| 1.17 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.18 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Cổng G0 | Platform Architect (Hoan) |
| 1.19 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | K-07, K-09, K-10 | Platform Architect (Hoan) |
| 1.20 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-016, 017, 019, 020, 024, 025 | Platform Architect (Hoan) |
| 1.21 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## B.2 Bối cảnh hệ thống

Chương này nhìn PSIM từ bên ngoài: ai dùng hệ thống, hệ thống nối với cái gì, và các việc chính mà người dùng làm. Chương B.3 sau đó mở hệ thống ra để xem bên trong.

### B.2.1 Tác nhân và vai trò: Viewer, Content Author, Trace Custodian, Reviewer, Admin

Hệ thống có năm vai trò. Việc tách vai trò đến từ ràng buộc CR-03: trace chứa định danh thật, nên không phải ai cũng được chạm vào trace.

Bảng B2-1 liệt kê năm vai trò và quyền của từng vai trò. Cách đọc: cột "Không được" quan trọng ngang cột "Được làm".

**Bảng B2-1 – Năm vai trò và quyền hạn**

| Vai trò | Là ai | Được làm | Không được |
|---|---|---|---|
| Viewer | Kỹ sư hoặc học viên xem story | Xem Home, Scenario, Popup của các Evidence Pack đã xuất bản | Thấy trace, key, hoặc pack ở chế độ `raw` |
| Content Author | Người soạn scenario | Sửa Scenario Pack, signature và spec entry qua Git | Chạm vào trace và key |
| Trace Custodian | Người chịu trách nhiệm về trace | Tải trace, khai key, chạy pipeline, chọn Procedure Instance, cho phép chế độ `raw` | Duyệt hoặc xuất bản pack, nếu không kiêm vai Reviewer |
| Reviewer | Chuyên gia giao thức; theo D-5, là đúng một admin | Sửa và duyệt binding, duyệt chú thích, xuất bản Evidence Pack | Xem giá trị của key |
| Admin | Người vận hành | Quản lý người dùng, cấu hình, sao lưu | Đọc nội dung trace nếu không kiêm vai trò khác |

Theo Bảng B2-1, một người có thể giữ nhiều vai trò. **Anh đã chốt** ở quyết định D-5: chỉ một admin duyệt nội dung 3GPP và duyệt pack. Vì vậy vai Reviewer được gán cho đúng tài khoản Admin. Admin được duyệt cả binding do chính mình tạo; khi đó audit ghi `self_approved: true`. Nguyên tắc N4 vẫn giữ: không kết quả nào của máy được xuất bản khi chưa có người duyệt. Luật "người duyệt khác người tạo" của bản 0.1 còn là một công tắc trong cấu hình, mặc định tắt; mục C.8.5 nêu chi tiết.

Ngoài năm vai trò của người, có một tác nhân không phải người: AI client. Nó chạy dưới danh nghĩa một người dùng có vai trò Reviewer hoặc Trace Custodian, và chỉ thấy những gì đi qua privacy gate. Chương E.7 mô tả chi tiết.

### B.2.2 Hệ thống bên ngoài: điểm bắt gói, IdP, kho key

PSIM nối với ít hệ thống bên ngoài. Mục này liệt kê chúng và nêu chiều của dữ liệu.

Bảng B2-2 liệt kê các hệ thống bên ngoài. Cách đọc: cột "Chiều" cho biết dữ liệu đi vào hay đi ra khỏi PSIM.

**Bảng B2-2 – Hệ thống bên ngoài**

| Hệ thống | Vai trò | Chiều | Ghi chú |
|---|---|---|---|
| Điểm bắt gói của mạng | Nguồn của trace: probe, port mirror, hoặc `tcpdump` trên node | Vào | Với file có sẵn, người dùng tải lên. Với live capture, Capture Agent đọc trực tiếp |
| Nguồn key | Nơi cấp key NAS và key log của TLS | Vào | Do Trace Custodian nhập bằng tay; PSIM không tự kéo key từ node mạng |
| IdP theo OIDC | Xác thực người dùng | Hai chiều | Dùng IdP của tổ chức, hoặc Keycloak đi kèm |
| Kho Git | Giữ Scenario Pack, signature, adapter và spec entry | Vào | Build nội dung chạy khi có commit mới |
| AI client và model | Phân tích issue | Ra, qua privacy gate | Tuỳ chọn; không nằm trong sản phẩm |
| Môi trường lab | Sinh trace lab bằng Open5GS, free5GC, UERANSIM, srsRAN | Vào | Tách khỏi PSIM; chỉ giao file trace |

Theo Bảng B2-2, chỉ có một dòng dữ liệu đi ra khỏi PSIM: tool result gửi cho AI client. Mọi dòng khác đi vào. Đây là lý do privacy gate được đặt đúng ở điểm đó.

### B.2.3 Sơ đồ bối cảnh

Hình B2-1 vẽ PSIM cùng các tác nhân và hệ thống bên ngoài. Cách đọc: khối giữa là PSIM; nhãn trên mũi tên là thứ được trao đổi.

**Hình B2-1 – Sơ đồ bối cảnh của PSIM**

```mermaid
flowchart LR
  VW["Viewer"] -->|"xem story và popup"| PSIM["PSIM"]
  CA["Content Author"] -->|"commit nội dung"| GIT["Kho Git"]
  GIT -->|"Scenario Pack, signature"| PSIM
  TC["Trace Custodian"] -->|"trace và key"| PSIM
  RV["Reviewer"] -->|"duyệt binding và chú thích"| PSIM
  AD["Admin"] -->|"cấu hình"| PSIM
  CAP["Điểm bắt gói"] -->|"gói tin"| PSIM
  IDP["IdP theo OIDC"] <-->|"token"| PSIM
  PSIM -->|"tool result đã qua privacy gate"| AI["AI client và model"]
  AI -->|"lời gọi tool, bản nháp chú thích"| PSIM
  LAB["Môi trường lab"] -->|"trace lab"| TC
```

Theo Hình B2-1, có hai đường đưa nội dung vào hệ thống và chúng không gặp nhau ở bên ngoài: nội dung soạn sẵn đi qua Git, bằng chứng đi qua Trace Custodian. Hai đường này chỉ gặp nhau bên trong PSIM, ở bước binding.

### B.2.4 Các use case chính

Mục này liệt kê các việc chính, để các chương sau có thể dẫn chiếu bằng mã số.

Bảng B2-3 liệt kê chín use case. Cách đọc: cột "Yêu cầu" dẫn về Bảng A4-3.

**Bảng B2-3 – Các use case chính**

| Mã | Use case | Tác nhân | Yêu cầu |
|---|---|---|---|
| UC-01 | Đi theo story: mở Home, chọn case, chọn biến thể, xem diagram | Viewer | FR-01 đến FR-04 |
| UC-02 | Xem một message: bấm bước, đọc cây IE, hex và cấu trúc theo spec | Viewer | FR-05, FR-06 |
| UC-03 | Soạn một scenario: viết YAML, kiểm hợp lệ, xem thử | Content Author | FR-03, QR-08 |
| UC-04 | Đưa một trace vào: tải file, khai key, chạy pipeline | Trace Custodian | FR-07, FR-12, FR-13 |
| UC-05 | Chọn bằng chứng: xem các Procedure Instance tìm được, chọn instance cho một biến thể | Trace Custodian | FR-08 đến FR-10 |
| UC-06 | Duyệt và xuất bản: sửa binding, viết chú thích, xuất bản Evidence Pack | Reviewer | FR-11, FR-14 |
| UC-07 | Theo dõi trực tiếp: bắt gói và xem timeline | Trace Custodian | FR-17 |
| UC-08 | Phân tích issue bằng AI: hỏi AI client về một procedure lỗi | Reviewer | FR-18 |
| UC-09 | Thêm một miền: cài một Extension Pack | Content Author, Admin | FR-16 |

Theo Bảng B2-3, UC-01 và UC-02 là việc của số đông và chỉ đọc. UC-04 đến UC-06 là việc của số ít và tạo ra toàn bộ dữ liệu cho hai use case đầu.

Tóm lại, PSIM có năm vai trò, sáu hệ thống bên ngoài và chín use case. Chương B.3 cho thấy bên trong PSIM được chia thế nào để phục vụ chúng.

## B.3 Kiến trúc logic: ba mặt phẳng

Chương này mở khối PSIM của Hình B2-1 thành các thành phần. Hệ thống được chia thành ba mặt phẳng, theo quyết định AD-01: nội dung soạn sẵn, bằng chứng từ trace, và phần trình bày.

Hình B3-1 vẽ các thành phần và kho dữ liệu. Cách đọc: ba khung là ba mặt phẳng; hình trụ là kho dữ liệu; mũi tên đi từ nơi ghi tới nơi đọc.

**Hình B3-1 – Thành phần và kho dữ liệu của PSIM**

```mermaid
flowchart TB
  subgraph CP["Content plane"]
    GIT[("Kho nội dung trong Git")]
    BLD["Content build<br/>psim scenario build, psim spec build"]
    GIT --> BLD
  end
  subgraph EP["Evidence plane"]
    WRK["Pipeline worker<br/>stage S1 đến S9"]
    WS["Wireshark<br/>tshark và sharkd"]
    ND["nas-decipher"]
    TV[("Trace Vault")]
    KS[("Key Store")]
    ES[("Evidence Store<br/>Message Index và Evidence Pack")]
    TV --> WRK
    KS --> ND
    WRK --> ND
    WRK --> WS
    WRK --> ES
  end
  subgraph PP["Presentation plane"]
    API["API<br/>FastAPI"]
    WEB["Web app<br/>Viewer, Studio, Live"]
    MCP["psim mcp<br/>cho AI client"]
    PUB[("Static publish root")]
    PUB --> WEB
    API --> WEB
  end
  DB[("PostgreSQL<br/>catalog và job queue")]
  CAP["Capture Agent"] --> TV
  BLD --> PUB
  BLD --> WRK
  ES --> PUB
  API --> DB
  WRK --> DB
  API --> TV
  MCP --> ES
  MCP --> DB
```

Theo Hình B3-1, mỗi kho dữ liệu chỉ có một thành phần ghi. Pipeline worker ghi Evidence Store, content build ghi phần nội dung của static publish root, và API ghi Trace Vault khi người dùng tải trace. Quy tắc "một người ghi" giữ cho các kho không bao giờ ở trạng thái nửa chừng.

### B.3.1 Content plane

Content plane giữ mọi thứ do người soạn. Nó trả lời câu hỏi: flow đúng theo spec trông thế nào.

Content plane có bốn loại nội dung, tất cả nằm trong Git:

- **Scenario Pack.** Story, bản đồ, case, biến thể, màn hình và bước. Chương D.1 mô tả mô hình.
- **Message Spec Catalog.** Cấu trúc của từng loại message theo spec. Chương D.5 mô tả cách sinh.
- **Signature.** Mẫu nhận diện cho từng biến thể và từng kết cục lỗi. Chương C.7 mô tả ngôn ngữ.
- **Protocol adapter.** Bảng ánh xạ từ field của Wireshark sang bản ghi message chuẩn. Chương C.5 mô tả.

Hai loại sau phục vụ evidence plane, nhưng vẫn là nội dung: chúng do người viết, được review qua Git, và không chứa dữ liệu của trace. Đặt chúng ở đây là cách thực thi nguyên tắc N5.

Content build là thành phần duy nhất của mặt phẳng này. Nó kiểm hợp lệ, rồi biên dịch YAML thành JSON cho Viewer và cho pipeline.

### B.3.2 Evidence plane

Evidence plane biến trace thành bằng chứng cho từng bước. Nó trả lời câu hỏi: trong trace này, flow thực tế trông thế nào.

Mặt phẳng này chạy chín stage, từ S1 đến S9. Bảng B3-1 liệt kê chúng. Cách đọc: cột "Đầu ra" của một stage là đầu vào của stage sau; cột cuối là chương mô tả.

**Bảng B3-1 – Chín stage của evidence plane**

| Stage | Tên | Việc làm | Đầu ra | Chương |
|---|---|---|---|---|
| S1 | Ingest | Kiểm file, gộp các điểm bắt, tính hash, đưa vào Trace Vault | Trace có `trace_id` | C.2 |
| S2 | Probe | Tìm thuật toán NAS của từng UE; phát hiện TLS | Báo cáo Probe, dùng để khai `inputs` của Decode Manifest | C.3.2 |
| S3 | Decipher | Giải mã NAS theo từng message; gắn key log | PCAPNG dẫn xuất | C.3 |
| S4 | Index pass | Xuất field của mọi frame bằng tshark | Message Index | C.4.3, C.5 |
| S5 | Correlate | Dựng identity graph | UE Context và UE Timeline | C.6 |
| S6 | Detect | So khớp signature | Procedure Instance kèm outcome | C.7 |
| S7 | Bind | Gán bước vào frame | Binding ở trạng thái nháp | C.8 |
| S8 | Detail pass | Xuất cây và byte của các frame đã bind bằng sharkd | Message detail | C.4.4 |
| S9 | Review và Publish | Người duyệt; hệ thống đóng gói | Evidence Pack | C.8.5, C.8.6 |

Theo Bảng B3-1, S1 đến S6 chạy cho cả trace, còn S7 đến S9 chạy cho từng Procedure Instance được chọn. Sự phân chia này giữ cho chi phí của một trace dài không phụ thuộc số màn hình.

### B.3.3 Presentation plane

Presentation plane đưa kết quả tới người dùng và tới AI client. Nó không tự tạo ra dữ liệu về giao thức.

Mặt phẳng này có bốn bề mặt:

- **Viewer.** Home, Scenario và Popup. Viewer chỉ đọc file tĩnh từ static publish root.
- **Studio.** Nơi Trace Custodian và Reviewer làm việc. Studio gọi API.
- **Live.** Timeline của live capture. Live nhận sự kiện từ API.
- **MCP server.** `psim mcp`, bề mặt cho AI client. Nó đọc Evidence Store qua cùng các use case với API.

Ba bề mặt đầu nằm trong một web app. Bề mặt thứ tư là một lệnh của CLI. Chương E mô tả từng bề mặt.

### B.3.4 Danh mục thành phần và trách nhiệm

Mục này liệt kê các thành phần triển khai được, để chương B.4 và G.2 dùng chung một danh sách.

Bảng B3-2 liệt kê các thành phần. Cách đọc: cột "Container" là nơi thành phần chạy; cột "Trạng thái" cho biết thành phần có giữ dữ liệu lâu dài không.

**Bảng B3-2 – Danh mục thành phần**

| Thành phần | Trách nhiệm | Container | Trạng thái |
|---|---|---|---|
| Reverse proxy | TLS, định tuyến, phục vụ file tĩnh | proxy | Không |
| Web app | Viewer, Studio, Live | web, hoặc file tĩnh trong proxy | Không |
| API | Xác thực, catalog, lệnh của Studio, kênh sự kiện | api | Không |
| Pipeline worker | Chạy stage S1 đến S9 | worker | Không |
| Wireshark | tshark, sharkd và các tiện ích | worker, như tiến trình con | Không |
| `nas-decipher` | Giải mã NAS | worker, như tiến trình con | Không |
| Content build | Kiểm và biên dịch nội dung | worker, hoặc CI | Không |
| `psim mcp` | MCP server cho AI client | api, khởi chạy theo yêu cầu | Không |
| PostgreSQL | Catalog, binding, job queue, audit log | postgres | Có |
| Trace Vault | Trace gốc và trace dẫn xuất | Volume riêng | Có |
| Key Store | Key NAS và key log, đã mã hoá | Volume riêng | Có |
| Evidence Store | Message Index và Evidence Pack | Volume riêng | Có |
| Static publish root | Scenario đã build và Evidence Pack đã xuất bản | Volume của proxy | Có, nhưng sinh lại được |
| Keycloak | IdP, khi tổ chức chưa có | keycloak | Có |
| Capture Agent | Bắt gói cho live capture | capture-agent | Không |

Theo Bảng B3-2, chỉ có năm nơi giữ dữ liệu không sinh lại được: PostgreSQL, Trace Vault, Key Store, Evidence Store và Keycloak. Kế hoạch sao lưu ở chương G.2 chỉ cần lo năm nơi này.

### B.3.5 Luồng dữ liệu đầu cuối

Mục này đi theo dữ liệu từ lúc một trace được tải lên tới lúc một Viewer mở popup.

Hình B3-2 vẽ luồng đó. Cách đọc: thời gian đi từ trên xuống; phần trên là việc của Trace Custodian và Reviewer, phần dưới là việc của Viewer.

**Hình B3-2 – Luồng dữ liệu đầu cuối**

```mermaid
sequenceDiagram
  autonumber
  participant TC as Trace Custodian
  participant ST as Studio và API
  participant WK as Pipeline worker
  participant RV as Reviewer
  participant PB as Static publish root
  participant VW as Viewer
  TC->>ST: Tải trace và khai key
  ST->>WK: Tạo job cho stage S1 đến S6
  WK-->>ST: Danh sách Procedure Instance
  TC->>ST: Chọn instance cho một biến thể
  ST->>WK: Tạo job cho stage S7 và S8
  WK-->>ST: Binding nháp và message detail
  RV->>ST: Sửa, duyệt và bấm xuất bản
  ST->>WK: Tạo job đóng gói
  WK->>PB: Ghi Evidence Pack
  VW->>PB: Tải scenario và binding
  VW->>PB: Tải message detail khi mở popup
```

Theo Hình B3-2, Viewer không bao giờ nói chuyện với pipeline worker. Giữa hai bên luôn có một bước duyệt của con người và một lần xuất bản. Đây là chỗ nguyên tắc N4 và quyết định AD-12 gặp nhau.

### B.3.6 Ba chế độ vận hành: static publish, online, live

Cùng một hệ thống chạy ở ba chế độ, tuỳ việc đang làm. Mục này nêu khác biệt, để người vận hành biết lúc nào cần bật thành phần nào.

Bảng B3-3 so sánh ba chế độ. Cách đọc: cột "Thành phần cần chạy" là mức tối thiểu cho chế độ đó.

**Bảng B3-3 – Ba chế độ vận hành**

| Chế độ | Dùng khi | Thành phần cần chạy | Dữ liệu mới xuất hiện khi |
|---|---|---|---|
| Static publish | Chỉ xem story | proxy với static publish root | Có người xuất bản |
| Online | Tải trace, duyệt, xuất bản | Thêm api, worker, postgres, IdP | Job của pipeline chạy xong |
| Live | Bắt gói trực tiếp | Thêm capture-agent | Vài giây sau khi gói được bắt |

Theo Bảng B3-3, chế độ static publish cần rất ít. Một bản story đã xuất bản có thể được chép sang một máy khác và chạy chỉ với một web server. Điều này có ích cho đào tạo, với điều kiện các Evidence Pack được chép đi ở chế độ `pseudonymized`.

Tóm lại, PSIM gồm ba mặt phẳng, chín stage, mười lăm thành phần và ba chế độ vận hành. Chương B.5 định nghĩa dữ liệu chảy giữa các thành phần này; chương B.4 định nghĩa cách mã nguồn được tổ chức.
