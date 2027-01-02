# Giải pháp kiến trúc chi tiết — Bảo mật và kiểm soát truy cập

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Bảo mật và kiểm soát truy cập |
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
| Part | 41 of 50 |
| Sections In This Part | §G.1.1 đến §G.1.5 |
| Depends On | C03b, C09, E07 |
| Creation Order | 38 of 50 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của part | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Ma trận quyền và luật duyệt theo một admin | D-5 | — |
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
| 1.15 | 2026-12-28 | Author Agent (Claude) | Đoạn về pack `raw`: dẫn tới ngoại lệ ở mục C.9.3 | ADR-PSIM-014 | Platform Architect (Hoan) |
| 1.16 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-015 | Platform Architect (Hoan) |
| 1.17 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.18 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Cổng G0 | Platform Architect (Hoan) |
| 1.19 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | K-07, K-09, K-10 | Platform Architect (Hoan) |
| 1.20 | 2026-12-30 | Author Agent (Claude) | Mục G.1.2: trace của mình, mã 404 và 403, vai được ghi vào audit; Bảng G1-7: trang quản trị của Keycloak | ADR-PSIM-016, 017, 019, 020, 024, 025 | Platform Architect (Hoan) |
| 1.21 | 2026-12-30 | Author Agent (Claude) | Kiểm token, phiên xem, danh sách người của trace; chuỗi hash và điểm neo của audit log | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | Bảng G1-4: năm dòng mới; cách giữ một tài khoản Reviewer; pack bị xoá cùng trace; bỏ câu dẫn tới ngoại lệ của pack `raw` | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Bảng G1-4: hai dòng sao lưu và phục hồi dữ liệu | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | Hai tài khoản của cơ sở dữ liệu; giới hạn tần suất ở `api` | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## G.1 Bảo mật và kiểm soát truy cập

Chương này gom các biện pháp bảo mật của PSIM vào một chỗ. Các chương trước đã cam kết từng phần: Key Store ở mục C.3.9, privacy filter ở chương C.9, audit event ở mục E.5.6, và MCP server ở chương E.7. Chương này thêm phần còn thiếu: mô hình đe doạ đứng sau các cam kết đó, cách xác thực và phân quyền, cách giữ key chủ, cách chống sửa audit log, và cách gia cố container.

Hai quyết định của Anh làm cho bảo mật thành một yêu cầu lõi, không phải phần phụ. Q8: trace đầu vào không ẩn danh. Q7: hệ thống nhận key NAS và key log của TLS. Một hệ thống giữ cả trace thật lẫn key để đọc trace đó là một mục tiêu có giá trị. Yêu cầu QR-04 nói điều đó bằng một câu: mọi thao tác trên trace và key cần vai phù hợp và có audit log.

Chương có năm mục. Mục đầu nêu tài sản và mối đe doạ. Bốn mục sau là các lớp phòng vệ: danh tính và quyền; dữ liệu khi lưu; dấu vết; và môi trường chạy.

Chương này là thiết kế, mang nhãn **Đề xuất — chờ duyệt**. Nó không phải một tuyên bố về tuân thủ pháp luật. Việc đối chiếu với quy định về dữ liệu cá nhân áp dụng cho tổ chức của Anh là việc cần Anh giao cho người có chuyên môn pháp lý; mục G.5.4 ghi việc đó.

### G.1.1 Mô hình đe doạ

Biện pháp bảo mật chỉ có nghĩa khi biết nó bảo vệ cái gì, trước ai. Mục này nêu tài sản, ranh giới tin cậy, và các mối đe doạ mà thiết kế trả lời.

Bảng G1-1 liệt kê tài sản. Cách đọc: cột "Hậu quả khi mất" nêu vì sao tài sản đó đáng bảo vệ; thứ tự của bảng đi từ nhạy cảm nhất.

**Bảng G1-1 – Tài sản cần bảo vệ**

| Tài sản | Ở đâu | Hậu quả khi mất |
|---|---|---|
| Key loại `sim`: K và OPc | Key Store | Đọc được mọi phiên của một SIM, và giả được SIM đó |
| Key của phiên: `kasme`, `kamf`, `knas`, key log của TLS, key IPsec | Key Store | Đọc được nội dung đã mã hoá của các trace liên quan |
| Key chủ của Key Store | Ngoài thư mục dữ liệu | Mở được mọi key ở trên |
| Trace gốc | Trace Vault | Lộ định danh, vị trí và hoạt động của thuê bao; có thể lộ nội dung người dùng |
| Evidence Pack ở chế độ `raw` | Evidence Store | Như trace, với phạm vi một procedure |
| Bí mật sinh bí danh của từng trace | Key Store | Nối được bí danh trở lại định danh thật |
| Audit log | PostgreSQL | Mất khả năng chứng minh ai đã làm gì |
| Scenario Pack, signature, Spec Entry | Git và static root | Nội dung sai được trình bày như nội dung đúng |
| Thông tin xác thực: token, mật khẩu cơ sở dữ liệu | Secret của container | Mạo danh người dùng hoặc dịch vụ |

Theo Bảng G1-1, Evidence Pack ở chế độ `pseudonymized` không có trong danh sách tài sản nhạy cảm. Đó là mục đích của nó: thứ được xuất bản rộng là thứ không cần giữ kín ở mức của trace.

Hình G1-1 vẽ các ranh giới tin cậy. Cách đọc: mỗi khung là một vùng có cùng mức tin cậy; mũi tên đi qua đường viền của khung là chỗ cần kiểm soát.

**Hình G1-1 – Ranh giới tin cậy của PSIM**

```mermaid
flowchart LR
  subgraph U["Mạng người dùng"]
    V["Trình duyệt của Viewer"]
    ST["Trình duyệt của người dùng Studio"]
    AC["AI client"]
  end
  EXT["Model bên ngoài, nếu có"]
  subgraph EDGE["Biên"]
    PX["proxy, cổng 443"]
    SSH["SSH, tài khoản psim-mcp"]
  end
  subgraph APP["Vùng ứng dụng"]
    API["api"]
    MCP["psim mcp"]
    IDP["IdP theo OIDC"]
  end
  subgraph DEC["Vùng giải mã, không có mạng ra ngoài"]
    WK["worker"]
    TS["tshark, sharkd, nas-decipher"]
  end
  subgraph DATA["Vùng dữ liệu"]
    PG["PostgreSQL"]
    TV["Trace Vault"]
    KS["Key Store"]
    ES["Evidence Store"]
    PUB["Static publish root"]
  end
  CAP["Capture Agent ở điểm bắt gói"]
  V --> PX
  ST --> PX
  AC --> SSH
  AC -.-> EXT
  PX --> PUB
  PX --> API
  PX --> IDP
  SSH --> MCP
  API --> PG
  API --> ES
  MCP --> PG
  MCP --> ES
  WK --> PG
  WK --> TV
  WK --> KS
  WK --> ES
  WK --> PUB
  WK --> TS
  CAP --> API
```

Theo Hình G1-1, có ba điều đáng chú ý. Chỉ `worker` chạm vào Trace Vault và Key Store, và nó là vùng không có đường ra mạng. Các công cụ đọc dữ liệu không tin cậy, tức tshark và sharkd đọc file PCAP, nằm sâu nhất. Và có đúng một đường đứt nét rời khỏi hệ thống: từ AI client tới model của nó; đường đó nằm ngoài ứng dụng.

Bảng G1-2 nêu các mối đe doạ và câu trả lời của thiết kế. Cách đọc: cột "Nơi định nghĩa" trỏ tới mục mô tả biện pháp; các dòng không trỏ ra ngoài được mô tả trong chương này.

**Bảng G1-2 – Mối đe doạ và biện pháp**

| # | Mối đe doạ | Biện pháp chính | Nơi định nghĩa |
|---|---|---|---|
| T1 | Người trong mạng nội bộ, không có tài khoản, đọc dữ liệu của trace | Mọi thứ ngoài pack `pseudonymized` đòi đăng nhập; `worker` và cơ sở dữ liệu không mở cổng ra ngoài | G.1.2, G.1.5 |
| T2 | Người dùng có tài khoản vượt quyền: Viewer mở pack `raw`; người không phải admin tìm cách duyệt pack | Kiểm quyền ở tầng use case, theo vai và theo đối tượng; chỉ một tài khoản admin duyệt được pack; tự duyệt được ghi vào audit | G.1.2 |
| T3 | Định danh thuê bao lọt ra qua pack đã xuất bản, hình xuất, log, hoặc tool của MCP | Privacy filter ở mọi lối ra; lỗi thì chặn | C.9.3, C.9.5 |
| T4 | Lấy key từ đĩa hoặc từ bản sao lưu | Mã hoá từng key; key chủ nằm ngoài dữ liệu; `api` không giải mã được | C.3.9, G.1.3 |
| T5 | File PCAP được chế tạo để khai thác lỗi của một dissector | Chỉ Trace Custodian tải được trace; `worker` bị cô lập và hạn chế; bản Wireshark được pin và được vá | G.1.5, B.6.6 |
| T6 | File tải lên quá lớn, hoặc làm cạn tài nguyên | Giới hạn kích thước, thời gian và bộ nhớ theo từng job | C.2.5, G.1.5 |
| T7 | Nội dung trong trace mang lời chỉ dẫn cho model: tiêm lệnh gián tiếp | Mười tool chỉ đọc; tool ghi chỉ tạo bản nháp, có người duyệt; giá trị chuỗi bị cắt ngắn | E.7.4, E.7.5 |
| T8 | Dữ liệu dẫn xuất từ trace thật tới model bên ngoài | Luật chọn model theo `trace_class`; khai khi khởi chạy; audit | C.9.5, E.7.6 |
| T9 | Sửa nội dung: scenario hoặc Evidence Pack đã duyệt | Review trên Git; pack bất biến, có hash của mọi file | D.6.1, C.8.6 |
| T10 | Sửa hoặc xoá audit log | Chỉ thêm; chuỗi hash; neo ra ngoài | G.1.4 |
| T11 | Mã độc trong trình duyệt: giá trị trong trace được hiển thị như mã | Mọi giá trị từ trace được vẽ như văn bản; chính sách nội dung chặt; token không lưu ở trình duyệt | G.1.5, E.1.6 |
| T12 | Lạm dụng Capture Agent để bắt lưu lượng ngoài phạm vi | Bộ lọc bắt gói cố định theo danh sách cho phép; chỉ Trace Custodian mở phiên | C.10.5 |
| T13 | Người vận hành đọc trace mà không có vai | Admin không có quyền trên nội dung trace; thao tác của Admin cũng được audit; người giữ key chủ tách khỏi người vận hành hằng ngày | G.1.2, G.1.3 |
| T14 | Thành phần bên thứ ba có lỗ hổng hoặc bị thay | Pin phiên bản và mã băm; quét lỗ hổng; không kéo gì từ Internet lúc chạy | G.1.5 |

Theo Bảng G1-2, hai mối đe doạ là riêng của loại sản phẩm này. T5 đến từ việc phải đưa dữ liệu không tin cậy vào một bộ giải mã rất lớn: Wireshark có hàng nghìn dissector, và dự án Wireshark công bố các bản vá bảo mật cho dissector một cách đều đặn. T7 đến từ việc đưa nội dung của trace cho một model: một tên APN, một header của SIP, hoặc một body của SBI là văn bản do bên ngoài kiểm soát, và một model có thể đọc nó như một lời chỉ dẫn. Câu trả lời cho T7 không nằm ở việc lọc văn bản, vì không lọc hết được. Nó nằm ở giới hạn quyền: điều tệ nhất mà một model bị dẫn dắt làm được qua `psim mcp` là đọc dữ liệu mà phiên vốn được đọc, và ghi một bản nháp mà một người sẽ xét.

**Ngoài phạm vi.** Thiết kế không chống được một kẻ đã có quyền root trên máy chủ đang chạy: người đó đọc được key chủ trong bộ nhớ của `worker`. Nó cũng không bao gồm an ninh vật lý của máy chủ, và an ninh của chính mạng nơi đặt điểm bắt gói. Các điểm đó thuộc hạ tầng của Anh.

### G.1.2 Xác thực và phân quyền

Mục này nêu hệ thống biết người dùng là ai bằng cách nào, và quyết định một thao tác có được phép hay không ở đâu.

**Xác thực.** PSIM không tự giữ mật khẩu. Nó dùng OIDC, với IdP của tổ chức nếu có, hoặc Keycloak đi kèm, theo mục B.6.5. Trình duyệt dùng luồng authorization code có PKCE, là luồng dành cho ứng dụng chạy trong trình duyệt. Token truy cập sống ngắn, và được giữ trong bộ nhớ của trang, theo mục E.1.6. API kiểm mọi token: chữ ký, bên phát hành, đối tượng nhận, và hạn dùng. API chỉ nhận RS256, PS256 và ES256, và cho đồng hồ lệch 10 giây. Vai của người dùng nằm trong một claim của token, và được IdP ánh xạ từ nhóm của tổ chức. Claim mặc định là `psim_roles`, một danh sách phẳng gồm tên các vai và giá trị `raw`; giá trị lạ bị bỏ qua. Việc gán vai vì vậy diễn ra ở IdP, nơi tổ chức đã có quy trình cấp quyền. Keycloak đi kèm có sẵn realm `psim` với các vai và client, không có người dùng, và chỉ nạp nó khi chưa có.

Có ba loại danh tính ngoài người dùng qua trình duyệt:

- **Phiên MCP.** Dùng token riêng do Admin cấp, theo mục E.7.1. Token gắn với một người dùng và mang vai của người đó.
- **CLI trên máy chủ.** Lệnh `psim` chạy bởi người vận hành dùng một tài khoản dịch vụ có vai được khai rõ. Audit ghi cả tài khoản dịch vụ lẫn tên người dùng hệ điều hành.
- **Giữa các container.** `api` và `worker` nối với PostgreSQL bằng tài khoản riêng của từng container, với quyền riêng. Chủ sở hữu của cơ sở dữ liệu chỉ dùng cho migration, xuất dữ liệu và phục hồi. Tài khoản `psim_api` và `psim_worker` không sửa được audit log. Capture Agent đẩy dữ liệu với một thông tin xác thực riêng cho từng agent.

**Có đòi đăng nhập để xem hay không.** Pack `pseudonymized` được thiết kế để xuất bản rộng, nhưng "rộng" tới đâu là quyết định của Anh. Bảng G1-3 nêu ba lựa chọn triển khai. Cách đọc: cả ba dùng cùng một bản build; khác nhau ở cấu hình của proxy.

**Bảng G1-3 – Ba lựa chọn về quyền xem**

| Lựa chọn | Cách làm | Phù hợp khi |
|---|---|---|
| A. Mở trong mạng nội bộ | Proxy phục vụ static root không đòi đăng nhập | Mọi pack đến từ trace lab |
| B. Đăng nhập cho mọi thứ | Proxy kiểm phiên OIDC trước khi phục vụ bất kỳ file nào, qua một thành phần xác thực đặt trước | Có pack đến từ trace thật |
| C. Gói mang đi | Một thư mục tĩnh, không có máy chủ ứng dụng; chỉ chứa pack `pseudonymized` | Đào tạo ở nơi không có mạng |

Theo Bảng G1-3, tôi đề xuất lựa chọn B làm mặc định khi hệ thống có trace thật. Lý do: bí danh che danh tính, nhưng một pack từ mạng thật vẫn cho thấy cấu trúc của mạng, và danh sách người xem nên là một danh sách biết được. Thành phần xác thực là `api`: proxy hỏi `GET /viewer-session` trước mỗi file. Mặc định là lựa chọn B, theo PD-01.

**Phân quyền.** Quyền được xét theo hai lớp: theo vai, rồi theo đối tượng. Bảng G1-4 là ma trận theo vai. Cách đọc: "Có" nghĩa là vai đó làm được; chữ nhỏ đi kèm là điều kiện theo đối tượng.

**Bảng G1-4 – Ma trận quyền theo vai**

| Thao tác | Viewer | Content Author | Trace Custodian | Reviewer | Admin |
|---|---|---|---|---|---|
| Xem pack `pseudonymized` đã xuất bản | Có | Có | Có | Có | Có |
| Xem pack `raw` | Không | Không | Có, với trace của mình | Có, khi có quyền `raw` | Không |
| Sửa Scenario Pack qua Git | Không | Có | Không | Không | Không |
| Tải trace lên; chạy pipeline | Không | Không | Có | Không | Không |
| Tải trace gốc về | Không | Không | Có, với trace của mình | Không | Không |
| Nhập key; gán key | Không | Không | Có, với trace của mình | Không | Không |
| Xoá trace | Không | Không | Có, với trace của mình | Không | Có |
| Sửa binding; viết chú thích | Không | Không | Có | Có | Không |
| Gửi bộ binding để duyệt | Không | Không | Có | Không | Không |
| Trả lại, duyệt và xuất bản pack | Không | Không | Không | Có; pack do chính mình chuẩn bị thì audit ghi `self_approved` | Không, trừ khi giữ vai Reviewer |
| Gỡ pack; đặt pack mặc định; đóng gói mang đi | Không | Không | Không | Có | Không, trừ khi giữ vai Reviewer |
| Chọn chế độ `raw` cho một pack | Không | Không | Đề nghị | Có, khi có quyền `raw`, kèm lý do | Không |
| Mở phiên Live | Không | Không | Có | Xem | Không |
| Mở phiên MCP | Không | Không | Có | Có | Không |
| Cho phép model cloud trên một trace thật | Không | Không | Có, với trace của mình | Không | Không |
| Cấp token MCP; quản lý cấu hình | Không | Không | Không | Không | Có |
| Kích hoạt nội dung | Không | Không | Không | Không | Có |
| Đổi tài khoản Reviewer | Không | Không | Không | Không | Có |
| Sao lưu dữ liệu | Không | Không | Không | Không | Có |
| Phục hồi dữ liệu | Không | Không | Không | Không | Có |
| Đọc toàn bộ audit log | Không | Không | Không | Không | Có |

Theo Bảng G1-4, không vai nào làm được mọi việc. Admin quản lý hệ thống nhưng không đọc trace. Trace Custodian giữ trace nhưng không tự xuất bản. Reviewer xuất bản nhưng không nhập key và không tải trace về. Một người có thể giữ nhiều vai, theo mục B.2.1; khi đó ma trận cộng lại, và audit ghi vai nào đã được dùng cho từng thao tác. Khi nhiều vai cùng cho phép, audit ghi vai đứng trước theo thứ tự cột của Bảng G1-4. Theo quyết định D-5, vai Reviewer được gán cho đúng một tài khoản, là tài khoản Admin. Trên thực tế, tài khoản đó vì vậy có quyền của hai cột cuối. Người đăng nhập mà không có vai nào thì không xem được pack khi `PSIM_VIEWER_LOGIN` là `required`.

Lớp thứ hai là theo đối tượng, và có ba luật:

- **Danh sách của trace.** Mỗi trace có danh sách Trace Custodian và Reviewer của nó. Với trace `real`, chỉ người trong danh sách thấy trace đó. Với trace `lab`, mọi Trace Custodian và Reviewer đều thấy. "Trace của mình" ở Bảng G1-4 là trace có tên người đó trong danh sách Trace Custodian, kể cả trace `lab`. Người khác thấy trace `lab`, nhưng không tải file gốc về, không gán key, và không mở pack `raw` của nó. Mọi thao tác trên một trace đòi người gọi thấy được trace đó, kể cả khi ô của Bảng G1-4 chỉ ghi "Có". Vì vậy Reviewer phải có tên trong danh sách của một trace `real` mới duyệt được pack của nó. Gỡ pack và đặt pack mặc định không đòi điều này. Người tải trace lên vào danh sách Trace Custodian của trace đó. Khi hai người tải cùng các gói tin, cả hai vào danh sách.
- **Quyền `raw`.** Đây là một quyền riêng, gán cho từng người ở IdP, không đi kèm vai Reviewer. Đó là cách thiết kế hiện thực cụm từ "vai được phép" của X-1.
- **Một admin duyệt.** **Anh đã chốt** ở D-5: chỉ một admin duyệt pack. Hệ thống từ chối tài khoản Reviewer thứ hai khi tài khoản đó dùng vai. PSIM giữ tên một tài khoản trong bảng `reviewer_account`. Tài khoản đầu tiên hoàn tất một quyết định được giữ chỗ. Tài khoản khác bị từ chối mọi việc của vai Reviewer, trừ xem pack đã xuất bản. Admin đổi người bằng `psim reviewer change <login> --reason=<lý do>`; người cũ mất chỗ ngay. Admin được duyệt binding set do chính mình chuẩn bị, và audit đánh dấu mọi lần tự duyệt bằng `self_approved: true`. Luật hai người của bản 0.1 còn là công tắc `PSIM_FOUR_EYES`, mặc định tắt. Khi bật công tắc, ràng buộc "một tài khoản" được gỡ, và người chuẩn bị không duyệt được chính binding set của mình.

**Nơi kiểm quyền.** Quyền được kiểm trong tầng use case, bằng một hàm chính sách duy nhất nhận ba tham số: ai, làm gì, trên đối tượng nào. REST API, CLI và MCP server là ba adapter gọi vào cùng use case, nên cùng đi qua hàm đó. Không adapter nào tự quyết định về quyền. Giao diện ẩn các nút mà vai không dùng được, nhưng đó chỉ là sự tiện lợi. Khi một trace `real` không có người gọi trong danh sách, câu trả lời giống hệt trace không tồn tại, với mã 404 theo Bảng B7-7. Mọi lần từ chối khác dùng mã 403. Mọi lần từ chối đều sinh một audit event.

### G.1.3 Bảo vệ trace và key material

Mục này nêu dữ liệu nhạy cảm được giữ thế nào khi nằm trên đĩa, và ai mở được nó.

**Key.** Sáu quy tắc của Key Store ở mục C.3.9 để ngỏ một câu hỏi: container `api` nhận key từ Trace Custodian và ghi nó, nhưng không được đọc lại. Làm sao mã hoá mà không giải mã được? Câu trả lời là mã hoá bất đối xứng. Hình G1-2 vẽ cơ chế. Cách đọc: đi từ trái sang phải; chìa khoá riêng chỉ có ở `worker`.

**Hình G1-2 – Mã hoá key trong Key Store**

```mermaid
flowchart LR
  subgraph A["api: chỉ có khoá công khai"]
    IN["Key do Trace Custodian nhập"]
    DEK["Sinh khoá dữ liệu ngẫu nhiên cho riêng key này"]
    ENC["Mã hoá key bằng khoá dữ liệu, có xác thực"]
    WRAP["Bọc khoá dữ liệu bằng khoá công khai của Key Store"]
    IN --> DEK
    DEK --> ENC
    DEK --> WRAP
  end
  FILE["File key_id.enc: key đã mã hoá, khoá dữ liệu đã bọc, và nhãn"]
  subgraph W["worker: có khoá riêng"]
    UNW["Mở khoá dữ liệu bằng khoá riêng"]
    DECR["Giải mã key, kiểm nhãn"]
    USE["Cấp cho tiến trình giải mã qua kênh hẹp"]
    UNW --> DECR
    DECR --> USE
  end
  ENC --> FILE
  WRAP --> FILE
  FILE --> UNW
```

Theo Hình G1-2, key chủ của Key Store là một cặp khoá. Nửa công khai nằm ở `api`: nó đủ để ghi key mới, và không đủ để đọc bất kỳ key nào. Nửa riêng chỉ nằm ở `worker`. Ba chi tiết:

- **Nhãn đi kèm.** Phép mã hoá có xác thực nhận thêm một nhãn: `key_id`, loại key, và phạm vi. Nhãn được kiểm khi giải mã. Một người đổi chỗ hai file trong Key Store, để gán key của trace này cho trace kia, sẽ làm phép giải mã thất bại.
- **Đổi key chủ.** Đổi cặp khoá chỉ cần bọc lại các khoá dữ liệu. Không cần chạm vào từng key. Thủ tục nằm ở mục G.2.6.
- **Thư viện.** Các phép mã hoá dùng thư viện `cryptography` của Python, không tự viết thuật toán. Thư viện này cần được thêm vào sổ third party ở mục B.6.3 khi implement.

**Giữ khoá riêng của key chủ.** Bảng G1-5 nêu hai phương án. Cách đọc: phương án thứ nhất là điểm khởi đầu; phương án thứ hai thay vào được mà không đổi mã lõi, vì Key Store nằm sau một port.

**Bảng G1-5 – Hai phương án giữ khoá riêng của Key Store**

| Phương án | Cách làm | Ưu và nhược |
|---|---|---|
| 1. File trên máy chủ | Một file chỉ root đọc được, trên một phân vùng khác với dữ liệu, cấp cho `worker` như một secret của container lúc khởi động | Đơn giản; không thêm hệ thống. Ai có root trên máy chủ thì đọc được |
| 2. Kho bí mật của tổ chức | `worker` gọi một dịch vụ quản lý khoá hoặc một HSM để mở khoá dữ liệu; khoá riêng không bao giờ rời dịch vụ đó | Mạnh hơn; có nhật ký riêng. Phụ thuộc vào một hệ thống mà tổ chức phải có sẵn |

Theo Bảng G1-5, tôi đề xuất phương án 1 cho R0 đến R2, với ba điều kiện vận hành. Khoá riêng không nằm trong bản sao lưu dữ liệu. Có một bản dự phòng ngoại tuyến của nó, do hai người giữ. Và người giữ bản dự phòng không phải là người vận hành hằng ngày. Mất khoá riêng là mất mọi key đã nhập: các trace vẫn còn, nhưng phải nhập key lại.

**Key khi đang dùng.** Mục C.3.9 đã nêu kênh hẹp: thư mục tạm trong bộ nhớ, và file descriptor cho `nas-decipher`. Hai biện pháp bổ sung ở mức container: `worker` không được dùng vùng hoán đổi của hệ điều hành, và không ghi core dump. Cả hai ngăn key trong bộ nhớ bị ghi ra đĩa.

**Trace.** Trace Vault không được mã hoá ở mức ứng dụng. Lý do là thực tế: tshark cần file ở dạng đọc được, và một trace có thể tới vài gigabyte; giải mã ra một bản tạm cho mỗi job sẽ nhân đôi dung lượng và thời gian. Trace được bảo vệ bằng bốn lớp khác:

- **Mã hoá phân vùng.** Thư mục dữ liệu nằm trên một phân vùng được mã hoá ở mức hệ điều hành. Đây là yêu cầu với hạ tầng của Anh, không phải một tính năng của PSIM.
- **Quyền trên file.** Chỉ user của `worker` đọc được Trace Vault, theo Bảng B4-4.
- **Không có đường ra.** `worker` không có mạng ra ngoài. Trace chỉ rời hệ thống qua một endpoint tải về, dành cho Trace Custodian của trace đó, có audit.
- **Vòng đời.** Trace có hạn giữ. Khi tới trạng thái `purged`, theo Hình C1-2, file gốc, file dẫn xuất, Message Index, key của trace, pack `raw`, và pack chưa xuất bản hoặc đã gỡ bị xoá cùng nhau. Key dùng cho nhiều trace giữ hạn riêng của nó.

Một lưu ý về việc xoá: trên ổ thể rắn và trên một số hệ thống file, ghi đè không bảo đảm dữ liệu cũ biến mất. Việc xoá của PSIM vì vậy dựa vào mã hoá. Key của trace bị xoá khỏi Key Store; bí mật sinh bí danh của trace cũng bị xoá, nên các pack `pseudonymized` còn lại không nối được về định danh thật nữa.

**Pack `raw`.** Chúng không bao giờ nằm dưới static root, không vào gói mang đi, và chỉ được phục vụ qua API sau khi kiểm quyền, với chỉ dẫn không cho trình duyệt lưu lại, theo mục B.7.2.

**Hạn giữ.** Cơ chế hạn giữ có sẵn cho trace, key, pack, và audit log. Các giá trị cụ thể là quyết định của Anh, theo quy định áp dụng cho tổ chức; mục G.5.4 liệt kê chúng như việc cần Anh cung cấp.

### G.1.4 Audit log

Audit log là nơi trả lời câu hỏi "ai đã làm gì với trace này". Mục này nêu nội dung của một sự kiện, và cách log được bảo vệ khỏi chính những người vận hành hệ thống.

Danh sách sự kiện đã có ở Bảng E5-6 và Bảng E7-9. Bảng G1-6 nêu các trường của một sự kiện. Cách đọc: mọi sự kiện có đủ các trường này.

**Bảng G1-6 – Các trường của một audit event**

| Trường | Nội dung |
|---|---|
| `seq`, `at` | Số thứ tự tăng dần; thời điểm theo đồng hồ của máy chủ |
| `actor` | Mã người dùng; vai đã dùng; cách xác thực: `oidc`, `mcp_token`, `cli` hoặc `service`. Với `oidc`, mã là `sub` của token; tên đăng nhập không vào log |
| `action` | Tên sự kiện, theo Bảng E5-6 và Bảng E7-9 |
| `object` | Loại và mã của đối tượng: trace, key, binding set, pack, token |
| `result` | `ok`, `denied` hoặc `error` |
| `reason` | Lý do do người dùng nhập, với các thao tác đòi lý do |
| `origin` | Địa chỉ của máy khách theo proxy; mã phiên |
| `details` | Các trường riêng của một loại sự kiện, ví dụ `self_approved`; chỉ chứa mã, số và đúng sai |
| `prev_hash`, `hash` | Hai giá trị của chuỗi hash, giải thích bên dưới |

Theo Bảng G1-6, một sự kiện chỉ mang mã, không mang giá trị. Nó không chứa key, không chứa định danh thuê bao, và không chứa giá trị của field, theo Bảng C9-5. Audit log vì vậy có thể được giữ lâu hơn trace, và sống qua việc xoá trace: sau khi trace bị xoá, log vẫn nói được rằng trace với mã đó đã từng tồn tại, ai đã mở nó, và ai đã xoá nó. `reason` có mười chữ số liền nhau bị từ chối, vì không ai xoá được một định danh đã ghi vào log.

Các lần bị từ chối cũng được ghi. Một chuỗi `denied` từ cùng một người là tín hiệu đáng xem hơn nhiều thao tác thành công.

**Chống sửa.** Mục E.5.6 đã hứa rằng chương này nêu cách bảo vệ log. Có ba lớp, mỗi lớp trả lời một kẻ tấn công mạnh hơn lớp trước. Hình G1-3 vẽ lớp thứ hai và thứ ba. Cách đọc: mỗi ô là một sự kiện; mũi tên là quan hệ "hash của tôi tính từ hash của ô trước".

**Hình G1-3 – Chuỗi hash của audit log và điểm neo**

```mermaid
flowchart LR
  E1["Sự kiện 1<br/>hash H1"]
  E2["Sự kiện 2<br/>prev H1, hash H2"]
  E3["Sự kiện 3<br/>prev H2, hash H3"]
  EN["Sự kiện n<br/>prev H của n trừ 1, hash Hn"]
  AN["Điểm neo hằng ngày:<br/>số thứ tự n và Hn"]
  OUT["Nơi lưu bên ngoài:<br/>máy chủ log của tổ chức, hoặc bản in trong biên bản sao lưu"]
  E1 --> E2
  E2 --> E3
  E3 -.-> EN
  EN --> AN
  AN --> OUT
```

Ba lớp, theo Hình G1-3:

1. **Chỉ thêm.** Tài khoản cơ sở dữ liệu của `api`, `worker` và `psim mcp` chỉ có quyền thêm và đọc trên bảng audit. Chúng không sửa và không xoá được. Lớp này chặn một lỗi của ứng dụng, hoặc một kẻ chiếm được ứng dụng. Một trigger còn từ chối `UPDATE`, `DELETE` và `TRUNCATE` với mọi tài khoản; muốn tắt nó phải là chủ của bảng.
2. **Chuỗi hash.** Mỗi sự kiện mang hash của sự kiện trước, và hash của chính nó tính trên nội dung cùng hash trước đó. Sửa hoặc bỏ một sự kiện ở giữa làm gãy chuỗi từ chỗ đó. Lệnh `psim audit verify` đi dọc chuỗi và báo chỗ gãy. Lớp này làm lộ một người có quyền quản trị cơ sở dữ liệu sửa một vài dòng. Hash là SHA-256 trên dòng `psim-audit-v1` và JSON chuẩn RFC 8785 của mọi trường, gồm `seq` và `prev_hash`; trường trống thì vắng mặt. Ví dụ tính sẵn nằm ở ADR-PSIM-026, Bảng 2.
3. **Neo ra ngoài.** Mỗi ngày, số thứ tự và hash cuối của chuỗi được gửi tới một nơi mà người quản trị PSIM không sửa được. Lớp này làm lộ một người viết lại cả chuỗi: chuỗi mới sẽ không khớp điểm neo cũ. `psim audit verify` in ra điểm neo hiện tại, và nhận một điểm neo cũ qua option `--anchor`.

Một giới hạn cần nói thẳng: lớp thứ ba chỉ mạnh bằng nơi neo. Nếu điểm neo nằm trên cùng máy chủ, dưới cùng quyền quản trị, nó không thêm gì. Nơi neo tốt nhất là hệ thống thu log tập trung của tổ chức, nếu Anh có. Phương án tối thiểu là ghi điểm neo vào biên bản sao lưu hằng ngày, theo mục G.2.4.

Chuỗi hash đòi các sự kiện được ghi tuần tự. Ở quy mô của PSIM điều này không thành vấn đề: sự kiện đến từ thao tác của con người và từ lời gọi tool, không đến từ từng gói tin. Mỗi lần ghi giữ một advisory lock tới hết transaction, nên các dòng nối thành một chuỗi không có lỗ.

**Đọc log.** Admin tìm trên toàn bộ log, theo người, đối tượng và loại sự kiện. Trace Custodian và Reviewer thấy lịch sử của các đối tượng của mình, trên trang của đối tượng đó trong Studio. Log xuất được ra file, mỗi dòng một sự kiện, để đưa vào công cụ của tổ chức.

### G.1.5 Hardening container và mạng

Mục cuối nêu cách môi trường chạy được thu hẹp, để một lỗi ở một chỗ không thành lỗi ở mọi chỗ. Trọng tâm là `worker`, vì đó là nơi dữ liệu không tin cậy gặp dữ liệu nhạy cảm nhất.

Bảng G1-7 nêu biện pháp theo container. Cách đọc: bốn biện pháp ở dòng đầu áp cho mọi container; các dòng sau nêu phần riêng.

**Bảng G1-7 – Gia cố theo container**

| Container | Mạng | Biện pháp riêng |
|---|---|---|
| Mọi container | — | Chạy bằng user không phải root; hệ thống file gốc chỉ đọc; bỏ mọi capability không cần; cấm leo quyền; giới hạn bộ nhớ, CPU và số tiến trình |
| `proxy` | Mạng người dùng và mạng trong | Là container duy nhất mở cổng ra ngoài; kết thúc TLS; giới hạn kích thước tải lên; đặt các header bảo mật |
| `api` | Mạng trong | Không có Wireshark; không đọc được Trace Vault; chỉ có khoá công khai của Key Store; giới hạn tần suất theo từng người |
| `worker` | Mạng trong, không có đường ra ngoài | Chỉ nối tới PostgreSQL; mỗi lần chạy tshark, sharkd hoặc `nas-decipher` là một tiến trình con có hạn thời gian và hạn bộ nhớ; thư mục tạm riêng cho từng job, xoá khi job xong; không dùng vùng hoán đổi; không ghi core dump |
| `postgres` | Mạng trong | Không mở cổng ra ngoài; mỗi container một tài khoản, với quyền tối thiểu |
| `keycloak` | Mạng trong, sau proxy | Ở `/auth/` của cùng tên máy. Proxy chỉ mở trang quản trị và realm `master` cho mạng ở `PSIM_ADMIN_NETWORK` |
| `capture-agent` | Mạng của điểm bắt gói, một chiều | Chỉ `dumpcap` có quyền bắt gói; bộ lọc bắt gói cố định; không có shell; chỉ đẩy file về `api` |

Theo Bảng G1-7, `worker` kết hợp ba hạn chế nhắm vào T5. Nó không có đường ra mạng, nên một dissector bị khai thác không gửi được gì đi. Công cụ giải mã chạy như tiến trình con sống ngắn, nên một tiến trình bị treo hoặc bị chiếm chết cùng job của nó. Và tiến trình đó không có quyền root, không có capability, và không ghi được ra ngoài thư mục tạm của job. Capture Agent là ngoại lệ có chủ ý: nó cần quyền bắt gói, nên nó được tách thành container riêng, làm một việc duy nhất; mục C.10.5 nêu giới hạn của nó.

Hình G1-4 vẽ các vùng mạng. Cách đọc: mũi tên là chiều mở kết nối; chỗ không có mũi tên là chỗ không có đường.

**Hình G1-4 – Vùng mạng và các cổng mở**

```mermaid
flowchart TD
  USERS["Mạng người dùng"]
  ADMIN["Mạng quản trị"]
  TAP["Mạng của điểm bắt gói"]
  subgraph HOST["Máy chủ PSIM"]
    P443["proxy: cổng 443"]
    P22["SSH: cổng 22"]
    subgraph INNER["Mạng trong của Docker, không có đường ra Internet"]
      API2["api"]
      WK2["worker"]
      PG2["postgres"]
      KC2["keycloak"]
    end
  end
  AG["capture-agent"]
  USERS -->|"HTTPS"| P443
  USERS -->|"SSH, chỉ tài khoản psim-mcp"| P22
  ADMIN -->|"SSH của người vận hành"| P22
  P443 --> API2
  P443 --> KC2
  P22 -->|"lệnh bắt buộc: psim mcp"| API2
  API2 --> PG2
  WK2 --> PG2
  TAP -->|"gói tin, chỉ đọc"| AG
  AG -->|"HTTPS, đẩy file"| P443
```

Theo Hình G1-4, máy chủ mở hai cổng: 443 và 22. Mạng trong của Docker không có đường ra Internet. Lúc chạy, hệ thống không tải gì từ bên ngoài: image được build hoặc kéo về trong một bước riêng, có kiểm soát, theo mục G.2.6.

Năm biện pháp còn lại:

- **TLS.** Proxy dùng chứng chỉ do tổ chức cấp. Chỉ nhận TLS 1.2 trở lên. Trình duyệt được yêu cầu luôn dùng HTTPS với máy chủ này.
- **Chính sách nội dung của trình duyệt.** Trang chỉ nạp mã từ chính máy chủ; không có script nội tuyến; không cho trang khác nhúng. Đây là lớp phòng vệ thứ hai cho T11. Lớp thứ nhất là quy tắc của frontend: mọi nhãn, mọi giá trị IE, và mọi chú thích đều được vẽ như văn bản, không bao giờ như HTML. Hình SVG xuất ra chỉ chứa các phần tử do renderer sinh.
- **SSH cho MCP.** Tài khoản `psim-mcp` chỉ đăng nhập bằng khoá. Cấu hình SSH ép tài khoản này chạy một lệnh duy nhất, là lệnh bọc của `psim mcp`, với danh sách tham số cho phép. Nó không được cấp terminal, và không được chuyển tiếp cổng. Máy chủ SSH chỉ nhận đúng một biến môi trường từ tài khoản này: `PSIM_MCP_TOKEN`.
- **Bí mật.** Mật khẩu cơ sở dữ liệu, khoá riêng của Key Store, và bí mật của IdP được cấp như secret của container, ở dạng file trong bộ nhớ. Chúng không nằm trong image, không nằm trong kho Git, và không nằm trong file cấu hình được sao lưu cùng dữ liệu.
- **Chuỗi cung ứng.** Mọi phụ thuộc được pin theo phiên bản và mã băm. Image nền được pin theo mã băm của nó. CI sinh danh mục thành phần của mỗi bản build và quét lỗ hổng đã biết. Thông báo bảo mật của Wireshark được theo dõi; một bản vá cho dissector trong phạm vi kích hoạt chính sách nâng cấp ở mục B.6.6, cùng phép kiểm hồi quy trên golden trace.

Tóm lại, bảo mật của PSIM dựa trên việc tách: tách vai, để không ai vừa giữ trace vừa xuất bản; tách khoá, để nơi nhận key không đọc được key; tách vùng, để nơi đọc dữ liệu không tin cậy không có đường ra; và tách dấu vết, để người vận hành không sửa được lịch sử của chính mình mà không bị lộ. Ba điểm còn chờ quyết định của Anh là lựa chọn về quyền xem ở Bảng G1-3, phương án giữ khoá riêng ở Bảng G1-5, và nơi neo audit log. Chương C.10 tiếp theo, theo thứ tự tạo, mô tả live capture: chế độ mà một thành phần của PSIM đứng ngay trên mạng.
