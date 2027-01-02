# Giải pháp kiến trúc chi tiết — Triển khai và vận hành

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Triển khai và vận hành |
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
| Part | 42 of 50 |
| Sections In This Part | §G.2.1 đến §G.2.6 |
| Depends On | B06, C10, G01 |
| Creation Order | 41 of 50 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của part | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | `PSIM_FOUR_EYES` mặc định tắt; sao lưu mức tối thiểu ở R1; digest của image ở `run.json`; hạn giữ của các lần chạy cũ | D-5, D-6; D-2: K-02, K-03 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản khi phê duyệt; nội dung part này không đổi | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | QD-1 đến QD-13 | Platform Architect (Hoan) |
| 1.2 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.3 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-005 | Platform Architect (Hoan) |
| 1.4 | 2026-12-28 | Author Agent (Claude) | Bảng G2-3 thêm `PSIM_IMAGE` và `PSIM_DATABASE_URL` | ADR-PSIM-004 | Platform Architect (Hoan) |
| 1.5 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-007 | Platform Architect (Hoan) |
| 1.6 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-006 | Platform Architect (Hoan) |
| 1.7 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-002 | Platform Architect (Hoan) |
| 1.8 | 2026-12-28 | Author Agent (Claude) | Bảng G2-2: image `psim-proxy` và bước `migrate`; Bảng G2-3 thêm sáu tham số | ADR-PSIM-009 | Platform Architect (Hoan) |
| 1.9 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-010 | Platform Architect (Hoan) |
| 1.10 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-003 | Platform Architect (Hoan) |
| 1.11 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-012 | Platform Architect (Hoan) |
| 1.12 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-008 | Platform Architect (Hoan) |
| 1.13 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013, T-1 | Platform Architect (Hoan) |
| 1.14 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013 | Platform Architect (Hoan) |
| 1.15 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-014 | Platform Architect (Hoan) |
| 1.16 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-015 | Platform Architect (Hoan) |
| 1.17 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.18 | 2026-12-29 | Author Agent (Claude) | Mục G.2.6: kết quả xét dòng 5.0 ở cổng G0 | Cổng G0 | Platform Architect (Hoan) |
| 1.19 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | K-07, K-09, K-10 | Platform Architect (Hoan) |
| 1.20 | 2026-12-30 | Author Agent (Claude) | Bảng G2-2: image `psim-keycloak`; Bảng G2-3: `PSIM_ADMIN_NETWORK`; Hình G2-3: sao lưu sau khi dừng dịch vụ | ADR-PSIM-016, 017, 019, 020, 024, 025 | Platform Architect (Hoan) |
| 1.21 | 2026-12-30 | Author Agent (Claude) | Tham số OIDC và quyền xem; giới hạn tiến trình và bộ nhớ của worker | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | Bộ nhớ của S2 và S3; `/data/keys/pseudonyms/` không được sao lưu | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | `psim content activate`; bản build web cho gói mang đi trong image `psim-worker` | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Sao lưu hằng ngày, `restore.sh`, Hình G2-2 vẽ lại, cảnh báo sau 26 giờ | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | Tài khoản `psim_api` và `psim_worker`; hai tham số mới ở Bảng G2-3; tên secret | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Mục G.2.2: `setup_server.sh` | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## G.2 Triển khai và vận hành

Chương này mô tả cách PSIM được đặt lên máy chủ và được giữ cho chạy: máy nào, container nào, bao nhiêu tài nguyên, sao lưu gì, theo dõi gì, và nâng cấp thế nào. Nó trả lời yêu cầu QR-07: hệ thống chạy đủ trên một máy chủ on-prem cho R0 đến R2. Nó cũng trả các khoản mà các chương trước đã hẹn về đây: thời hạn giữ trace từ mục C.1.5, thời hạn giữ bản nội dung cũ từ mục B.7.4, thủ tục đổi key chủ từ mục G.1.3, và điểm neo audit từ mục G.1.4.

Anh đã duyệt X-5: stack theo Bảng 3 của ASB-PSIM-001, chạy on-prem. Ràng buộc CR-01 nói cùng điều đó ở dạng ràng buộc. Hai hệ quả định hình chương này. Hệ thống không dùng dịch vụ cloud nào lúc chạy. Và nó phải đủ đơn giản để một người vận hành, không phải một nhóm.

Chương có sáu mục, đi theo vòng đời của một bản cài đặt: topology; container và cấu hình; sizing; sao lưu và phục hồi; giám sát; nâng cấp.

Chương này là thiết kế, mang nhãn **Đề xuất — chờ duyệt**. Chưa có bản cài đặt nào được dựng. Các con số về tài nguyên là điểm khởi đầu, và phụ thuộc vào các số đo của R0 ở Bảng C4-6. Các thời hạn giữ là giá trị tôi đề xuất để có một cấu hình mặc định; giá trị thật là quyết định của Anh.

### G.2.1 Topology triển khai on-prem

Mục này nêu các cách đặt PSIM lên máy, từ nhỏ nhất tới đầy đủ.

Bảng G2-1 nêu bốn dạng triển khai. Cách đọc: mỗi dạng thêm vào dạng trước; cột "Chế độ" dùng tên của Bảng B3-3.

**Bảng G2-1 – Bốn dạng triển khai**

| Dạng | Gồm | Chế độ | Dùng khi |
|---|---|---|---|
| Tĩnh | Một web server bất kỳ, phục vụ một thư mục | Static publish | Đào tạo; gói mang đi |
| Một máy | `proxy`, `api`, `worker`, `postgres`, và `keycloak` nếu cần, trên một máy chủ | Online | R0 đến R2 |
| Một máy và agent | Thêm `capture-agent`, trên máy chủ hoặc trên một máy gần điểm bắt gói | Live | R3 |
| Tách máy giải mã | `worker` chạy trên một máy thứ hai, dùng chung kho file và cơ sở dữ liệu | Online, Live | Khi một máy không đủ cho khối lượng trace |

Theo Bảng G2-1, dạng "một máy" là dạng chuẩn. Dạng thứ tư không cần cho R0 đến R2; nó được nêu để cho thấy đường mở rộng có sẵn: `worker` không giữ trạng thái nào ngoài kho file và PostgreSQL, nên thêm một `worker` ở máy khác chỉ là vấn đề chia sẻ kho file.

Hình G2-1 vẽ dạng "một máy và agent", cùng các hệ thống xung quanh. Cách đọc: khung lớn là máy chủ PSIM; các khối bên ngoài thuộc hạ tầng của tổ chức.

**Hình G2-1 – Triển khai on-prem trên một máy chủ**

```mermaid
flowchart LR
  subgraph ORG["Hạ tầng của tổ chức"]
    IDP["IdP theo OIDC"]
    GIT["Kho Git và CI"]
    BKP["Đích sao lưu"]
    LOGS["Hệ thống thu log, nếu có"]
    REG["Kho image nội bộ, hoặc file image"]
  end
  subgraph HOST["Máy chủ PSIM, Docker Compose"]
    PX["proxy"]
    API["api, gồm cả psim mcp"]
    WK["worker, một hoặc nhiều bản"]
    PG["postgres"]
    KC["keycloak, tuỳ chọn"]
    subgraph VOL["Phân vùng dữ liệu, có mã hoá"]
      DATA["/data: vault, keys, evidence, packs, publish"]
      PGD["Dữ liệu của PostgreSQL"]
    end
    SEC["Secret: khoá riêng của Key Store, mật khẩu"]
  end
  AG["capture-agent ở điểm bắt gói"]
  USERS["Người dùng: trình duyệt và AI client"]
  USERS --> PX
  PX --> API
  PX --> KC
  PX -.-> IDP
  API --> PG
  WK --> PG
  API --> DATA
  WK --> DATA
  PG --> PGD
  SEC -.-> WK
  AG --> PX
  GIT -->|"bản nội dung đã build"| WK
  REG -->|"image, trong bước cài đặt"| HOST
  DATA -->|"sao lưu"| BKP
  PGD -->|"sao lưu"| BKP
  HOST -.->|"log và điểm neo audit"| LOGS
```

Theo Hình G2-1, PSIM dựa vào bốn thứ của tổ chức: một IdP, hoặc dùng Keycloak đi kèm; một kho Git có CI, cho nội dung; một đích sao lưu; và một cách đưa image vào máy chủ mà không cần Internet. Hệ thống thu log là tuỳ chọn, nhưng là nơi neo audit tốt nhất, theo mục G.1.4.

**Đường của nội dung.** Scenario Pack, signature, adapter và Spec Entry sống trong Git, theo mục D.6.1. CI chạy `psim scenario validate`, `psim scenario build` và `psim spec build`, rồi tạo ra một gói nội dung mang một `content_rev`. Gói đó được đưa lên máy chủ và được kích hoạt bằng `psim content activate <content_rev>`. Việc kích hoạt là việc đổi con trỏ `current.json`, theo mục B.7.4; người xem thấy bản mới ở lần tải lại kế tiếp, không có thời gian ngừng.

### G.2.2 Container và cấu hình

Mục này nêu từng container cần gì, và hệ thống được cấu hình ở đâu.

Bảng G2-2 nêu các container. Cách đọc: cột "Gắn" là các thư mục mà container thấy, theo đúng quyền của Bảng B4-4; cột "Kiểm sống" là cách Docker biết container còn khoẻ.

**Bảng G2-2 – Container của một bản cài đặt**

| Container | Image | Gắn | Kiểm sống | Số bản |
|---|---|---|---|---|
| `proxy` | `psim-proxy`: Caddy, kèm bản build của frontend | `publish`, chỉ đọc; chứng chỉ TLS | Cổng của proxy trả lời | 1 |
| `api` | `psim-api` | `evidence`, `packs` và `publish`, chỉ đọc; thư mục chờ `vault/incoming`; `keys`, chỉ ghi | Endpoint sẵn sàng | 1 |
| `worker` | `psim-worker`, có Wireshark được pin | Toàn bộ `/data`; secret của Key Store | Dấu nhịp trong PostgreSQL | 1 trở lên |
| `postgres` | PostgreSQL 18 | Thư mục dữ liệu của nó | Lệnh kiểm của PostgreSQL | 1 |
| `keycloak` | `psim-keycloak`: Keycloak, đã dựng trước cho PostgreSQL và đường dẫn `/auth` | Cơ sở dữ liệu riêng trong `postgres` | Endpoint sức khoẻ | 0 hoặc 1 |
| `capture-agent` | `psim-agent`, chỉ có `dumpcap` | Vùng đệm segment | Báo trạng thái về `api` | 0 trở lên |
| `backup-database` | PostgreSQL 18 | Thư mục sao lưu | Không có; chạy một lần | Chỉ chạy khi được gọi |
| `backup` | `psim-worker` | `vault`, `packs` và `publish`, chỉ đọc; thư mục sao lưu | Không có; chạy một lần | Chỉ chạy khi được gọi |
| `restore` | `psim-worker` | Bản sao lưu, chỉ đọc; `/data`, để ghi | Không có; chạy một lần | Chỉ chạy khi được gọi |

Theo Bảng G2-2, có năm image do dự án build: `psim-api`, `psim-worker`, `psim-proxy`, `psim-keycloak` và `psim-agent`. Frontend không có container riêng; bản build của nó nằm trong image của `proxy`. Image `psim-worker` có bản build web cho gói mang đi, ở `/opt/psim/portable`. Trước mỗi lần khởi động, một container chạy một lần tên `migrate` dùng image `psim-worker` để chạy lệnh `psim database migrate`; `api` và `worker` chờ nó xong. Lệnh này cũng tạo hai tài khoản `psim_api` và `psim_worker`, và cấp quyền cho chúng. Máy phát triển dùng đúng các image và file Compose này, với một file phụ chỉ đổi cổng, HTTPS và bộ nhớ (ADR-PSIM-009, điểm H-8 và H-9). Mọi container dùng các biện pháp gia cố của Bảng G1-7. Khi có Keycloak, container chạy một lần tên `keycloak-database` tạo tài khoản và cơ sở dữ liệu riêng của nó trong `postgres`.

`setup_server.sh` của gói phát hành cài, sửa và nâng cấp một máy Ubuntu bằng một lệnh; các bước riêng vẫn dùng được (ADR-PSIM-095).

Đoạn dưới đây minh hoạ phần của `worker` trong file Compose, với các biện pháp đó. Nó là minh hoạ của thiết kế, chưa được chạy; tên của image và của secret là ví dụ.

```yaml
services:
  worker:
    image: registry.local/psim-worker@sha256:<digest được pin>
    user: "10001:10001"
    read_only: true
    cap_drop: [ALL]
    security_opt: ["no-new-privileges:true"]
    pids_limit: 512
    mem_limit: 24g
    memswap_limit: 24g            # bằng mem_limit: không dùng vùng hoán đổi
    ulimits: { core: 0 }          # không ghi core dump
    tmpfs:
      - /tmp:size=2g,mode=0700
      - /run/psim-keys:size=64m,mode=0700
    volumes:
      - /srv/psim/data:/data
    secrets: [keystore_private_key, database_password_worker]
    networks: [inner]
    environment:
      PSIM_DATA_DIR: /data
      PSIM_WORKER_CONCURRENCY: "6"
    restart: unless-stopped

networks:
  inner:
    internal: true                # không có đường ra ngoài

secrets:
  keystore_private_key:
    file: /srv/psim/secrets/keystore_private_key.pem
  database_password_worker:
    file: /srv/psim/secrets/database_password_worker
```

**Cấu hình.** Cấu hình nằm ở ba nơi, tách theo bản chất:

- **File môi trường của bản cài đặt.** Các tham số không bí mật: địa chỉ công khai, địa chỉ của IdP, giới hạn, thời hạn giữ, các công tắc. File này nằm trong một kho Git của việc triển khai, để mọi thay đổi có lịch sử.
- **Secret.** Mỗi bí mật là một file riêng, ngoài Git, theo mục G.1.5.
- **Nội dung.** Profile của Wireshark, luật tương quan, bảng của adapter và signature thuộc `content/`. Chúng đi theo `content_rev` hoặc theo image, không theo cấu hình của máy chủ. Lý do: chúng quyết định kết quả. Profile và adapter đi vào `manifest_id`; luật tương quan đi vào `correlation_rev`; signature đi vào `detection_rev`, theo mục B.5.6.

Bảng G2-3 nêu các tham số chính của file môi trường. Cách đọc: tên tham số là đề xuất; cột "Mặc định" là giá trị của một bản cài đặt mới.

**Bảng G2-3 – Tham số cấu hình chính**

| Tham số | Mặc định | Ý nghĩa |
|---|---|---|
| `PSIM_PUBLIC_URL` | — | Địa chỉ mà người dùng thấy; dùng cho deep link và cho OIDC |
| `PSIM_OIDC_ISSUER` | — | Địa chỉ của IdP. Khi thiếu tham số này, API từ chối mọi người dùng |
| `PSIM_OIDC_JWKS_URL` | — | Địa chỉ của khoá công khai, nhìn từ `api` |
| `PSIM_OIDC_AUDIENCE` | `psim-api` | Đối tượng nhận mà token phải có |
| `PSIM_OIDC_ROLES_CLAIM` | `psim_roles` | Claim chứa vai của người dùng |
| `PSIM_ADMIN_NETWORK` | `127.0.0.1/32` | Các mạng được mở trang quản trị và realm `master` của Keycloak. Với mặc định này, không ai mở được |
| `PSIM_VIEWER_LOGIN` | `required` | Lựa chọn A hoặc B của Bảng G1-3. Chỉ nhận `required` hoặc `open` |
| `PSIM_OIDC_CLIENT_ID` | `psim-web` | Client của web |
| `PSIM_FOUR_EYES` | `off` | Luật hai người của mục G.1.2. Tắt theo quyết định D-5: chỉ một admin duyệt |
| `PSIM_UPLOAD_MAX_GB` | 50 | Kích thước tối đa của một lần tải trace; giả định AS-07 coi một trace dài có thể tới vài chục gigabyte |
| `PSIM_DATABASE_URL` | — | Địa chỉ của PostgreSQL. Lệnh `psim` không có option cho giá trị này, vì option hiện trong danh sách tiến trình |
| `PSIM_DATABASE_PASSWORD_FILE` | — | Đường dẫn của file secret chứa mật khẩu cơ sở dữ liệu. Mật khẩu không nằm trong `PSIM_DATABASE_URL` |
| `PSIM_DATABASE_API_PASSWORD_FILE` | — | Đường dẫn của file secret chứa mật khẩu của tài khoản `psim_api`. Chỉ dùng cho `migrate` |
| `PSIM_DATABASE_WORKER_PASSWORD_FILE` | — | Như trên, cho tài khoản `psim_worker`. Chỉ dùng cho `migrate` |
| `PSIM_CONTENT_DIR` | Thư mục nội dung trong image | Nơi `worker` đọc luật của các stage |
| `PSIM_IMAGE` | — | Digest của image đang chạy; được ghi vào `run.json` |
| `PSIM_WORKER_CONCURRENCY` | Số nhân trừ 2, nhưng không quá một cho mỗi 4 GB bộ nhớ của worker | Số job chạy cùng lúc, và số phần của trace được giải mã cùng lúc trong một worker |
| `PSIM_WORKER_MEMORY` | `24g` | Giới hạn bộ nhớ của `worker` |
| `PSIM_WORKER_TMP_SIZE` | `2g` | Cỡ của `/tmp` trong `worker`, nơi có key log và file nhỏ; nằm trong bộ nhớ. File tạm lớn ở `/data/temporary` |
| `PSIM_UID`, `PSIM_GID` | `10001` | Tài khoản chạy `proxy`, `api`, `worker` và sở hữu thư mục dữ liệu |
| `PSIM_LIVE_ENABLED` | `off` | Bật chế độ live |
| `PSIM_MCP_ENABLED` | `off` | Cho phép cấp token MCP |
| `PSIM_BACKUP_DIR` | `daily-backup/` trong thư mục cài đặt | Nơi đặt bản sao lưu. Nên là một đĩa khác với đĩa dữ liệu |
| `PSIM_RETENTION_BACKUP_DAYS` | 30 | Số bản sao lưu ngày được giữ |
| `PSIM_RETENTION_BACKUP_MONTHS` | 12 | Số bản sao lưu tháng được giữ |
| `PSIM_RETENTION_*` | Theo Bảng G2-4 | Các thời hạn giữ khác |
| `PSIM_AUDIT_ANCHOR` | `backup-record` | Nơi neo audit: biên bản sao lưu, hoặc hệ thống thu log |

Theo Bảng G2-3, không có tham số nào đặt privacy profile mặc định thành `raw`. Mặc định `pseudonymized` là quyết định X-1, và nó không phải là một lựa chọn của người vận hành. Hai tính năng mở thêm lối ra, là live và MCP, ở trạng thái tắt cho tới khi Admin bật.

**Thời hạn giữ.** Bảng G2-4 nêu các thời hạn tôi đề xuất làm mặc định. Cách đọc: cột "Tính từ" là mốc bắt đầu đếm; mọi giá trị đều cấu hình được.

**Bảng G2-4 – Thời hạn giữ đề xuất**

| Đối tượng | Thời hạn | Tính từ | Sau đó |
|---|---|---|---|
| Trace `lab` | 24 tháng | Lần dùng cuối | `archived`, rồi `purged` sau 12 tháng nữa |
| Trace `real` | 6 tháng | Lúc tải lên | `purged`; gia hạn cần lý do, có audit |
| Key của phiên và key log | Cùng với trace | — | Xoá cùng trace |
| Key loại `sim` | 12 tháng | Lúc nhập | Xoá; Trace Custodian gia hạn được |
| Pack `raw` | Cùng với trace | — | Xoá cùng trace |
| Pack `pseudonymized` đã xuất bản | Không có hạn | — | Giữ cho tới khi bị gỡ |
| Bản nội dung `content_rev` cũ | 12 tháng | Lúc không còn pack đã xuất bản nào dùng nó | Xoá khỏi static root |
| Segment của phiên live | Tới khi phiên thành trace | — | Xoá sau khi gộp |
| Lần tương quan, lần phát hiện không còn hiện hành, và không có binding hay pack nào trỏ tới | 90 ngày | Lúc mất nhãn hiện hành | Xoá; tính lại được từ Message Index |
| Kết quả và log của job | 30 ngày | Lúc job xong | Xoá |
| Audit log | 5 năm | Lúc ghi | Xuất ra lưu trữ, rồi xoá |
| Bản sao lưu | 30 bản ngày và 12 bản tháng | — | Lệnh sao lưu tự xoá; chỉ đếm ngày và tháng có bản sao lưu |

Theo Bảng G2-4, trace thật có hạn ngắn nhất và là hạn cứng nhất. Một điểm cần lưu ý: một trace đã `purged` vẫn còn trong các bản sao lưu cho tới khi chúng xoay vòng. Với trace thật, thời hạn thật sự vì vậy là 6 tháng cộng thời gian giữ bản sao lưu. Nếu quy định của tổ chức đòi ngắn hơn, cách xử lý là loại Trace Vault của trace thật khỏi bản sao lưu tháng. Các giá trị trong bảng là việc Anh cần xác nhận, theo mục G.5.4.

### G.2.3 Sizing

Mục này ước lượng tài nguyên. Tôi nói trước về mức tin cậy: chưa có số đo nào trên bản Wireshark được pin, trên máy chủ thật, với trace thật. Các con số dưới đây đến từ cách hệ thống dùng tài nguyên và từ vài phép thử nhỏ trong môi trường soạn thảo. Chúng là điểm khởi đầu để đặt mua hoặc cấp máy, và sẽ được sửa sau R0.

Ba thứ quyết định tài nguyên:

- **CPU** do Index pass quyết định. Đây là stage duy nhất đọc mọi frame. Nó chia được theo dải frame, theo mục C.4.6, nên thêm nhân là thêm tốc độ, cho làn SCTP và UDP.
- **Bộ nhớ** do hai thứ quyết định: tshark ở chế độ hai lượt giữ trạng thái của cả dải frame; và sharkd nạp cả file mà nó phục vụ. Cả hai là số đo cần lấy ở R0, theo Bảng C4-6.
- **Đĩa** do trace quyết định. Mỗi trace có thể tồn tại ở ba bản: file gốc, file đã gộp, và file dẫn xuất sau khi giải mã NAS. Message Index và Evidence Pack nhỏ hơn nhiều so với trace.

Về CPU, có một con số để neo. **Đã kiểm** trong môi trường soạn thảo, với tshark 4.2.2 trên hai nhân: xuất field cho 150 000 frame GTPv2-C nhỏ, tổng 11 MB, mất khoảng 3 giây. Nhân thô lên, một gigabyte frame loại đó cần chừng 5 phút cho một tiến trình. Mục tiêu QR-02 là 10 phút cho 1 GB trên 8 nhân. Con số thử vì vậy không mâu thuẫn với mục tiêu. Nhưng nó là trường hợp dễ nhất: frame nhỏ, không có TLS, không có HTTP/2, không ghép PDU. Lưu lượng SBI nặng hơn nhiều cho mỗi byte. Đó là lý do QR-02 vẫn là mục tiêu cần đo, và được ghi ở mục G.5.3 như một giá trị có thể phải chỉnh.

Bảng G2-5 nêu ba cỡ máy. Cách đọc: cột "Giả định" nêu khối lượng mà cỡ đó nhắm tới; nếu khối lượng của Anh khác, cỡ máy đổi theo.

**Bảng G2-5 – Ba cỡ máy chủ đề xuất**

| Cỡ | CPU | Bộ nhớ | Đĩa dữ liệu | Giả định |
|---|---|---|---|---|
| Nhỏ, cho R0 và R1 | 4 nhân | 16 GB | 200 GB SSD | Trace lab, mỗi trace dưới 200 MB; vài chục trace; hai hoặc ba người dùng Studio |
| Chuẩn, cho R2 | 8 nhân | 32 GB | 1 TB SSD | Trace tới vài gigabyte sau khi lọc user plane; khoảng một trăm trace đang giữ; 53 biến thể có pack |
| Lớn, cho R3 trở đi | 16 nhân | 64 GB | 2 TB SSD | Trace dài nhiều thuê bao, tới vài chục gigabyte theo AS-07; phiên live; hoặc tách `worker` sang máy thứ hai |

Theo Bảng G2-5, cỡ "chuẩn" khớp với máy 8 nhân mà QR-02 lấy làm mốc. Hai quy tắc dự trù đi kèm bảng:

- **Đĩa.** Dự trù bốn lần tổng kích thước của các trace đang giữ: ba bản của trace, cộng một phần cho chỉ mục, pack, và vùng tạm của job. Hệ thống từ chối trace mới khi đĩa còn dưới 10 phần trăm.
- **Bộ nhớ.** Dự trù theo số tiến trình giải mã chạy song song, nhân với bộ nhớ đỉnh của một tiến trình trên một dải frame. Một phần của trace dùng dưới 1 GB ở S2 và S4. S2 và S3 chỉ đọc nguyên trace khi có tunnel; lượt đó dùng khoảng 2,2 GB cho mỗi triệu frame.

PostgreSQL và phần phục vụ người xem không quyết định cỡ máy. Cơ sở dữ liệu không giữ byte nào của gói tin, theo Bảng B5-6. Người xem đọc file tĩnh qua proxy; vài trăm người xem không phải là tải đáng kể.

Hai số đo cần thêm vào danh sách của R0, vì sizing cần chúng: kích thước của Message Index so với kích thước của trace, theo từng giao thức; và bộ nhớ đỉnh của một tiến trình tshark trên một dải frame.

### G.2.4 Backup và phục hồi

Mục này nêu cái gì phải sao lưu, cái gì dựng lại được, và các bước phục hồi sau khi mất máy chủ.

Thiết kế của PSIM làm cho việc sao lưu nhẹ hơn thông thường, nhờ hai tính chất. Mọi file trong kho đều bất biến và mang tên sinh từ nội dung, theo mục B.5.4; một file đã sao lưu không bao giờ cần sao lưu lại. Và kết quả giải mã tái lập được, theo QR-03: từ trace, Decode Manifest, key và image có cùng `engine_rev`, hệ thống tính lại được Message Index giống hệt.

Bảng G2-6 phân loại dữ liệu theo đó. Cách đọc: cột "Mất thì sao" quyết định mức ưu tiên.

**Bảng G2-6 – Dữ liệu cần sao lưu**

| Dữ liệu | Sao lưu | Mất thì sao |
|---|---|---|
| PostgreSQL | Hằng ngày, bản xuất đầy đủ | Mất trạng thái duyệt, binding đang soạn, audit log, hàng đợi job |
| `/data/packs` | Hằng ngày, chỉ file mới | Mất các Evidence Pack đã duyệt; dựng lại được nếu còn trace và binding, nhưng phải duyệt lại |
| `/data/keys` | Hằng ngày, chỉ file mới; trừ `/data/keys/pseudonyms/`, không được sao lưu | Phải nhập lại key; pack mới của trace có giá trị giả khác pack cũ |
| Khoá riêng của Key Store | Một lần, ngoại tuyến, hai người giữ; không nằm trong bản sao lưu dữ liệu | Mọi key trong `/data/keys` thành vô dụng |
| `/data/vault` | Hằng ngày, chỉ file mới; trace `lab` có thể bỏ nếu bắt lại được | Mất bằng chứng gốc |
| `/data/evidence` | Không bắt buộc | Tính lại được từ trace và Decode Manifest |
| `/data/publish` | Chỉ `index.json` và `current.json`, nằm trong biên bản | Dựng lại được từ pack và gói nội dung |
| Image của mọi bản pin còn được dùng | Lưu cùng mỗi bản phát hành | Không tái lập được kết quả cũ |
| Nội dung và cấu hình triển khai | Trong Git của tổ chức | Theo sao lưu của Git |
| Cấu hình của Keycloak | Hằng ngày, bản xuất đầy đủ của cơ sở dữ liệu `keycloak` | Phải khai lại người dùng và vai |

Theo Bảng G2-6, dòng về image dễ bị quên. File `run.json` cạnh mỗi Decode Manifest ghi digest của image đã dùng. Bản thân manifest chỉ ghi phiên bản của các công cụ và `engine_rev`, vì digest đổi ở mỗi lần build dù bộ giải mã không đổi. Nếu không còn image nào có đúng các phiên bản đó, lời hứa tái lập của QR-03 không giữ được cho các trace cũ. Vì vậy, với mỗi tổ hợp phiên bản còn Decode Manifest dùng tới, ít nhất một image được giữ lại.

Bản sao lưu chứa trace thật và key đã mã hoá. Nó được mã hoá ở đích, và được giữ dưới cùng mức kiểm soát truy cập với máy chủ. Khoá riêng của Key Store không bao giờ nằm cùng chỗ với bản sao lưu dữ liệu: ai có cả hai thì có mọi key.

**Biên bản sao lưu và điểm neo audit.** Mỗi lần sao lưu ghi một biên bản: thời điểm, danh sách mọi file, có đánh dấu file mới, và điểm neo của audit log, tức số thứ tự và hash cuối của chuỗi ở mục G.1.4. Biên bản được gửi tới một nơi ngoài quyền của người quản trị PSIM. Đây là phương án neo tối thiểu khi tổ chức không có hệ thống thu log tập trung. Điểm neo được đọc trước khi xuất cơ sở dữ liệu. Mỗi lần chạy so audit log với điểm neo của lần trước. Lỗi của audit log không chặn bản sao lưu; lệnh trả mã 1 và biên bản nêu lỗi. Khi phục hồi, chuỗi được so với cả điểm neo giữ ở ngoài máy chủ.

Mục tiêu tôi đề xuất: mất tối đa một ngày dữ liệu, và phục hồi trong một ngày làm việc. Với một công cụ phân tích và đào tạo, không phải một hệ thống của mạng đang chạy, mức này là hợp lý; Anh có thể đặt mức khác.

**Mức tối thiểu ở R1.** **Anh đã chốt** ở D-6: R1 chạy ở production, kèm sao lưu tối thiểu ngay trong R1. Bộ công cụ sao lưu đầy đủ vẫn thuộc R2. Tôi đề xuất phần tối thiểu gồm bốn việc, là hạng mục N6 của Bảng G4-2:

- Một lệnh `psim backup` chạy hằng ngày, chép bốn dòng của Bảng G2-6: PostgreSQL, `/data/packs`, `/data/vault`, và cấu hình của Keycloak nếu dùng.
- Biên bản sao lưu, kèm điểm neo của audit log.
- Một lệnh `psim restore`, và một lần phục hồi thử trên máy trống. Lần thử này đạt thì bản cài đặt mới được nhận trace thật đầu tiên.
- Một cảnh báo khi 26 giờ trôi qua mà chưa có biên bản mới. Worker ghi cảnh báo vào log mỗi giờ; `psim backup-age` trả mã 1 cho hệ thống giám sát.

Phần để lại cho R2 gồm: sao lưu Key Store, vì Key Store tới R2 mới có; phục hồi từng phần; và lịch phục hồi thử mỗi quý.

Hình G2-2 vẽ thủ tục phục hồi. Cách đọc: đi từ trên xuống; hai hình thoi là hai phép kiểm có thể giữ PSIM ở trạng thái chưa mở; sau khi sửa, thủ tục quay lại lệnh kiểm.

**Hình G2-2 – Thủ tục phục hồi sau khi mất máy chủ**

```mermaid
flowchart TD
  A["Dựng máy chủ mới, cài Docker"]
  B["Nạp image của bản phát hành và của các bản pin cũ"]
  C["Phục hồi phân vùng dữ liệu từ bản sao lưu"]
  D["Lấy khoá riêng của Key Store từ nơi giữ ngoại tuyến"]
  E["Phục hồi PostgreSQL"]
  F["Chạy lệnh kiểm nhất quán"]
  G{"File mà cơ sở dữ liệu trỏ tới có đủ và đúng hash?"}
  H{"Chuỗi audit khớp điểm neo cuối?"}
  I["Dựng lại static publish root từ pack và gói nội dung"]
  J["Kiểm nhanh: mở một pack, chạy một trace nhỏ qua pipeline"]
  K["Mở lại cho người dùng"]
  X["Nêu mọi điểm lạ, chưa mở lại"]
  Y["Nêu mọi điểm lạ, chưa mở lại"]
  A --> B
  B --> C
  C --> D
  D --> E
  E --> F
  F --> G
  G -->|"Có"| H
  G -->|"Không"| X
  H -->|"Có"| I
  H -->|"Không"| Y
  X -->|"Sau khi sửa"| F
  Y -->|"Sau khi sửa"| F
  I --> J
  J --> K
```

Theo Hình G2-2, thứ tự phục hồi giữa file và cơ sở dữ liệu không cần khớp từng giây. File là bất biến, nên một bản sao lưu file mới hơn bản xuất của cơ sở dữ liệu chỉ có thêm các file chưa được trỏ tới; chúng vô hại, và một lệnh dọn sẽ gỡ chúng. Trường hợp ngược lại, cơ sở dữ liệu trỏ tới file chưa có, được phép kiểm đầu tiên bắt.

Script `restore.sh` làm các bước này. Nó chỉ nạp vào một cơ sở dữ liệu trống.

Thủ tục này cần được diễn tập. Tôi đề xuất phục hồi thử lên một máy trắng mỗi quý, và trước mỗi lần nâng cấp lớn. Một bản sao lưu chưa từng được phục hồi thử là một giả định.

### G.2.5 Giám sát

Mục này nêu người vận hành cần nhìn thấy gì. Có ba câu hỏi: hệ thống có sống không; pipeline có khoẻ không; và có điều gì bất thường về bảo mật không.

PSIM không mang theo một hệ thống giám sát riêng. Nó phơi ra số đo và trạng thái ở dạng mà công cụ của tổ chức đọc được, và có một trang trạng thái trong Studio cho trường hợp không có công cụ nào. Lý do là QR-07: mỗi dịch vụ thêm vào là một thứ phải vận hành.

Bốn nguồn thông tin:

- **Kiểm sống.** Mỗi container có một phép kiểm, theo Bảng G2-2. `api` có thêm một endpoint sẵn sàng, kiểm cơ sở dữ liệu, quyền ghi vào thư mục chờ, và dấu nhịp của `worker`.
- **Số đo.** `api` và `worker` phơi số đo ở định dạng văn bản mà Prometheus dùng, trên mạng trong. Thư viện sinh định dạng đó cần được thêm vào sổ third party ở mục B.6.3.
- **Log.** Mọi container ghi log có cấu trúc ra đầu ra chuẩn. Docker xoay vòng log, hoặc chuyển tới hệ thống thu log. Log theo quy tắc của Bảng C9-5: chỉ có mã, không có giá trị của field.
- **Trang trạng thái.** Một trang của Admin trong Studio hiện: các bản được pin, `content_rev` hiện hành, dung lượng đĩa, hàng đợi job, lần sao lưu cuối, và điểm neo audit cuối.

Bảng G2-7 nêu các số đo đáng đặt cảnh báo. Cách đọc: cột "Ngưỡng" là giá trị khởi đầu; cột "Nghĩa" nêu vì sao số đo đó đáng được một người nhìn.

**Bảng G2-7 – Số đo và ngưỡng cảnh báo**

| Số đo | Ngưỡng | Nghĩa |
|---|---|---|
| Dung lượng trống của phân vùng dữ liệu | Dưới 20 phần trăm: cảnh báo; dưới 10: từ chối trace mới. API từ chối ở `POST /uploads` và `POST /traces` | Sắp không nhận được trace |
| Tuổi của job cũ nhất đang chờ | Trên 30 phút | `worker` chết hoặc quá tải |
| Số job thất bại theo stage | Bất kỳ lỗi nào của công cụ lặp lại | tshark hoặc sharkd có vấn đề với một loại trace |
| Thời gian của Index pass theo gigabyte | Gấp đôi mức thường thấy | Suy giảm hiệu năng; hoặc một loại trace mới |
| Tỉ lệ message có `decode_quality` là `partial` | Tăng rõ sau một lần nâng cấp | Một dissector đổi hành vi |
| Số lần `privacy_blocked` | Lớn hơn 0 | Danh mục field của privacy filter thiếu một field; cần sửa ngay |
| Số lần bị từ chối quyền theo người dùng | Tăng đột ngột | Cấu hình vai sai, hoặc có người dò quyền |
| Kết quả kiểm chuỗi audit | Bất kỳ lỗi nào | Audit log bị đụng tới |
| Tuổi của bản sao lưu cuối | Trên 26 giờ | Sao lưu không chạy |
| Ngày hết hạn của chứng chỉ TLS | Dưới 30 ngày | Sắp mất HTTPS |
| Độ trễ của phiên live | Theo Hình C10-3 | Phiên đang lùi mức phục vụ |
| Số phiên MCP và số byte đã trả theo ngày | Tăng bất thường | Một AI client đọc nhiều hơn thường lệ |

Theo Bảng G2-7, một nửa số dòng là về sức khoẻ, một nửa là về an toàn. Hai dòng đáng được coi là nghiêm trọng ngay khi khác không: `privacy_blocked` và lỗi của chuỗi audit. Dòng thứ nhất nghĩa là bộ lọc vừa chặn được một lần rò, và danh mục cần được sửa trước khi lần sau không chặn được. Dòng thứ hai nghĩa là lịch sử không còn tin được.

Việc gửi cảnh báo tới người, qua thư hay qua hệ thống trực của tổ chức, nằm ngoài PSIM.

### G.2.6 Nâng cấp

PSIM có nhiều thứ nâng cấp được, và chúng không cùng mức rủi ro. Mục này tách chúng ra, vì một quy trình chung cho mọi thứ sẽ hoặc quá nặng cho việc nhỏ, hoặc quá nhẹ cho việc đổi bộ giải mã.

Bảng G2-8 nêu năm loại thay đổi. Cách đọc: cột "Ảnh hưởng tới kết quả cũ" là câu hỏi quan trọng nhất của mỗi lần nâng cấp.

**Bảng G2-8 – Năm loại nâng cấp**

| Loại | Ví dụ | Ảnh hưởng tới kết quả cũ | Quy trình |
|---|---|---|---|
| Mã ứng dụng | API, Studio, frontend, logic của Bind | Không: pack đã duyệt là bất biến | Thủ tục chung ở Hình G2-3 |
| Bộ giải mã | Wireshark, pycrate, CryptoMobile, profile, adapter | Trace giải mã lại sẽ có Decode Manifest mới; pack cũ giữ nguyên và ghi rõ bản đã dùng | Hồi quy trên golden trace theo Hình B6-3, rồi thủ tục chung |
| Nội dung | Scenario, signature, Spec Entry | `content_rev` mới; pack cũ được xét lại theo Bảng C8-7 | CI của nội dung; kích hoạt bằng đổi con trỏ |
| Nền tảng | PostgreSQL, Docker, hệ điều hành | Không | Sao lưu và phục hồi thử trước; theo hướng dẫn của từng thành phần |
| Khoá và chứng chỉ | Cặp khoá của Key Store; chứng chỉ TLS; token MCP | Không | Thủ tục riêng, bên dưới |

Theo Bảng G2-8, không loại nâng cấp nào sửa một Evidence Pack đã duyệt. Đó là hệ quả của AD-03. Một pack luôn nói được nó được làm ra bằng bản Wireshark nào, profile nào, và bản nội dung nào. Nâng cấp bộ giải mã tạo ra khả năng làm pack mới tốt hơn; nó không âm thầm đổi pack đang được xem.

Hình G2-3 vẽ thủ tục chung của một lần nâng cấp. Cách đọc: đi từ trên xuống; nhánh bên phải là đường lùi.

**Hình G2-3 – Thủ tục nâng cấp một bản phát hành**

```mermaid
flowchart TD
  A["Nhận gói phát hành: image, file Compose, ghi chú, danh mục thành phần"]
  B["Kiểm trước: Docker, dung lượng, cổng, đồng hồ; image của các bản pin cũ còn đủ"]
  C{"Kiểm trước đạt?"}
  D["Nạp image mới vào máy chủ"]
  E["Dừng api, cho worker xử lý xong job đang chạy, rồi dừng"]
  F["Sao lưu cơ sở dữ liệu và cấu hình của bản đang chạy"]
  G["Chạy migration của cơ sở dữ liệu"]
  H["Khởi động api, worker và proxy bản mới"]
  I["Kiểm nhanh: mở một pack, chạy một trace nhỏ, kiểm chuỗi audit"]
  J{"Kiểm nhanh đạt?"}
  K["Xong: ghi audit event của lần nâng cấp"]
  R["Lùi: dùng lại image cũ, phục hồi cơ sở dữ liệu từ bản sao lưu ở bước F"]
  S["Dừng: sửa điều kiện rồi làm lại"]
  A --> B
  B --> C
  C -->|"Có"| D
  C -->|"Không"| S
  D --> E
  E --> F
  F --> G
  G --> H
  H --> I
  I --> J
  J -->|"Có"| K
  J -->|"Không"| R
```

Theo Hình G2-3, đường lùi là phục hồi bản sao lưu, không phải chạy migration ngược. Migration của cơ sở dữ liệu chỉ đi tới. Viết và kiểm thử migration ngược cho mọi thay đổi tốn nhiều hơn giá trị nó mang lại, ở một hệ thống mà kho file là bất biến và bản sao lưu vừa được làm ở bước F. Lệnh `upgrade.sh --back` làm đường lùi này. Trong lúc nâng cấp, người xem ở chế độ static không bị ảnh hưởng: proxy vẫn phục vụ static root.

Ba thủ tục riêng:

- **Đổi cặp khoá của Key Store.** Sinh cặp mới. Một lệnh của `worker` mở từng khoá dữ liệu bằng khoá riêng cũ, và bọc lại bằng khoá công khai mới, theo Hình G1-2. Nội dung của từng key không bị giải mã. Khi mọi file đã được bọc lại và được kiểm, khoá riêng cũ bị huỷ, và bản dự phòng ngoại tuyến được thay.
- **Đổi dòng lớn của Wireshark.** Bản pin là 4.6.11, theo quyết định D-4. Dòng 5.0 đã được xét ở cổng G0 của mục G.4.1, và Anh chọn giữ 4.6.11 cho R1. Chuyển sang một dòng lớn mới là thay đổi bộ giải mã nặng nhất, vì tên field có thể đổi. Bước đầu tiên là sinh lại danh mục của Phụ lục Z.1 trên bản mới và so với bản cũ; mọi field mà adapter dùng phải còn, hoặc được ánh xạ lại. Sau đó mới tới hồi quy trên golden trace.
- **Đưa image vào máy chủ.** Máy chủ không kéo image từ Internet. Gói phát hành mang image ở dạng file, kèm digest. Người vận hành nạp chúng, và so digest với ghi chú phát hành trước khi chạy.

Tóm lại, PSIM chạy trên một máy chủ với năm container, không dùng dịch vụ ngoài lúc chạy, và dựa vào bốn thứ của tổ chức: IdP, Git, đích sao lưu, và một đường đưa image vào. Kho file bất biến và kết quả tái lập được làm cho sao lưu nhẹ và phục hồi dung thứ lệch thời điểm. Giám sát tập trung vào một ít số đo, trong đó hai số đo về riêng tư và audit là nghiêm trọng ngay khi khác không. Nâng cấp được tách theo loại, và không loại nào sửa một pack đã duyệt. Các con số về cỡ máy và thời hạn giữ là đề xuất, chờ số đo của R0 và quyết định của Anh. Chương G.3 tiếp theo mô tả cách hệ thống được kiểm thử và nghiệm thu.
