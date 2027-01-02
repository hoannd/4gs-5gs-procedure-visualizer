# Kế hoạch implement PSIM — Môi trường phát triển

## Document Control

| Field | Value |
|---|---|
| Document ID | IMP-PSIM-001 |
| Document Class | Plan |
| Title | Kế hoạch implement cho 4G EPS and 5GS Procedures Visualizer — Môi trường phát triển |
| Short Name | Kế hoạch implement PSIM |
| Version | 1.13 |
| Status | Approved |
| Date | 2027-01-02 |
| Classification | Public |
| Phase | — *(chưa xác định; dự án chưa có mô hình phase)* |
| Abstraction Level | — *(chưa xác định; dự án chưa có khung abstraction level)* |
| Owner | Platform Architect (Hoan) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan) |
| Writing Convention | Tiếng Việt kỹ thuật, câu ngắn; thuật ngữ 3GPP và tên công cụ giữ nguyên tiếng Anh |
| Naming Convention | Long Document Structuring Method v0.1; quy tắc tên file ở `0_00_Khung_quan_tri.md` |
| Revision Method | patch-don't-rewrite |
| Part | 5 of 13 |
| Sections In This Part | §4.1 đến §4.5 |
| Depends On | 1_02, 1_03 |
| Creation Order | 4 of 13 |
| Parent Document | SAD-PSIM-001 |
| Parent Version | 1.30 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-30 | Author Agent (Claude) | Bản nháp đầu của part này | — | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Ghim 4.6.11 và danh sách thư viện; `make doctor` kiểm thư viện; thêm §4.5 với Bảng 32 và Hình 14 | D-4; P-05, P-07, P-14 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản khi phê duyệt; nội dung part này không đổi | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-25 | Author Agent (Claude) | Python 3.14; `test/golden`; địa chỉ repo; tên `prod` | QD-3, QD-4, QD-10 | Platform Architect (Hoan) |
| 1.2 | 2026-12-28 | Author Agent (Claude) | Hình 5, lời giải thích của nó và dòng `make up`: máy phát triển chạy image và file Compose của `staging` | ADR-PSIM-009 | Platform Architect (Hoan) |
| 1.3 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | R0-18; Owner approval 2026-12-29 | Platform Architect (Hoan) |
| 1.4 | 2026-12-29 | Author Agent (Claude) | Mục 4.1: Wireshark giữ 4.6.11 cho R1 | Cổng G0 | Platform Architect (Hoan) |
| 1.5 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-016, ADR-PSIM-020 | Platform Architect (Hoan) |
| 1.6 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-033 | Platform Architect (Hoan) |
| 1.7 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | TST-PSIM-004 bản 1.1 | Platform Architect (Hoan) |
| 1.8 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-054, Mục 6 | Platform Architect (Hoan) |
| 1.9 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-063, điểm PC-4 | Platform Architect (Hoan) |
| 1.10 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.11 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-070 | Platform Architect (Hoan) |
| 1.12 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Lời văn đề xuất, chưa có ADR; theo ADR-PSIM-079, Mục 4 | Platform Architect (Hoan) |
| 1.13 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095 | Platform Architect (Hoan) |

---

## 4. Môi trường phát triển

Mục này nêu máy phát triển cần gì và dựng ra sao. Điểm chính của mục là một nguyên tắc: kết quả giải mã phụ thuộc vào bản Wireshark, nên mọi việc chạm tshark và sharkd chạy trong một image có bản pin, không chạy bằng Wireshark của máy. Mục cuối nêu một thứ mà bản 0.1 chưa nói tới: kho chứa spec của 3GPP, nằm ngoài repo.

### 4.1 Thành phần của môi trường

Bảng 11 liệt kê các công cụ. Cách đọc: cột "Nhãn" cho biết dòng phiên bản đến từ SAD hay là đề xuất của plan; số phiên bản chính xác nằm ở `deploy/versions.env` và ở các lockfile.

**Bảng 11 – Công cụ của môi trường phát triển**

| Công cụ | Dòng phiên bản | Dùng để | Nhãn |
|---|---|---|---|
| Ubuntu 24.04 LTS, hoặc WSL2 | — | Hệ điều hành của máy phát triển | Đề xuất |
| Git, make, jq | Bản của bản phân phối | Quản lý mã; một cửa lệnh; hook đọc JSON | Đề xuất |
| Docker Engine và Docker Compose | Bản stable | PostgreSQL, image worker, cả stack | Theo SAD, Bảng B6-2 |
| uv | Bản stable khi khởi tạo | Cài Python, quản lý workspace và lockfile | Đề xuất |
| Python | 3.14 | Backend, pipeline, CLI | Theo SAD |
| Node.js | 26 LTS | Build và test frontend | Theo SAD |
| Wireshark | 4.6.11 | Chỉ dùng trong image | **Anh đã chốt**, ở D-4 |
| Thư viện đi cùng Wireshark | libgcrypt, nghttp2, zlib, brotli, libxml2, PCRE2 | Giải mã TLS và NAS; HTTP/2; nội dung nén của SBI; từ điển Diameter | Đã kiểm khi build 4.6.11 |
| `ruamel.yaml` | 0.19.x | Đọc mọi YAML theo YAML 1.2 | Theo SAD, AD-22 |
| PostgreSQL | 18 | Chạy bằng container | Theo SAD |
| Claude Code, bubblewrap, socat | Bản hiện hành | Mục 3 | Đã tra cứu |
| Trình duyệt của Playwright | Chromium và Firefox | Test đầu cuối | Theo SAD, mục G.3.5 |
| Wireshark bản có giao diện | Bất kỳ | Để người xem trace bằng mắt | Tuỳ chọn |

Theo Bảng 11, bản pin là một con số chính xác, không còn là một mức sàn. Có ba điều nên biết về con số đó.

- **Vì sao 4.6.11.** **Đã tra cứu** ngày 2026-12-25: đây là bản vá mới nhất của dòng 4.6, ra ngày 2026-12-16. Nó gồm cả ba bản sửa của 4.6.8 cho NAS 5G, ở các IE UE security capability, Registration wait range và Service level AA container.
- **Vì sao chưa phải 5.0.** Dòng 5.0 ra ngày 2026-12-02, và dòng 4.6 hết giai đoạn hỗ trợ chính cùng ngày. R0 không đổi dòng giữa chừng. Thay vào đó, R0-03 chạy `field-check` thêm một lần trên 5.0, và cổng G0 dùng kết quả đó để chọn dòng cho R1. Ngày 2026-12-29 Owner chọn giữ 4.6.11.
- **Thư viện quan trọng như phiên bản.** Hai bản build của cùng 4.6.11 có thể giải mã khác nhau, nếu một bản thiếu nghttp2 hoặc libgcrypt. Vì vậy `make doctor` đọc cả phần "Compile-time info" của `tshark --version`, và báo lỗi khi một thư viện của Bảng 11 đứng ở phần "Without".

**Đã kiểm** ngày 2026-12-25, với 4.6.11 build từ mã nguồn trên Ubuntu 24.04: cả 352 tên field mà SAD dùng đều còn, với cùng kiểu; TLS 1.2 và TLS 1.3 mở được bằng key log; và `trace_id` của hai file gộp giống kết quả trên 4.2.2. Bản build này không có GnuTLS. Việc giải mã bằng key log không cần nó; chỉ việc giải mã bằng khoá riêng RSA cần, và dự án không dùng cách đó. Preference mặc định và bảng giá trị thì chưa được so; đó là phần việc còn lại của R0-03.

Về phần cứng, tôi đề xuất máy phát triển có 8 nhân, 32 GB bộ nhớ và 100 GB đĩa SSD. Con số này là phỏng đoán; số đo của R0 ở Bảng C4-6 của SAD sẽ cho con số thật.

### 4.2 Một bản pin, ba nơi dùng

Hình 5 vẽ môi trường trên một máy. Cách đọc: khung trên là công cụ chạy thẳng trên máy; khung giữa là container; khung dưới là dữ liệu của dev.

**Hình 5 – Môi trường phát triển trên một máy**

```mermaid
flowchart TB
  subgraph HOST["Chạy thẳng trên máy"]
    CC["Claude Code<br/>sandbox cho lệnh shell"]
    MK["Makefile"]
    UV["uv và Python 3.14<br/>lint, kiểu, test đơn vị"]
    NODE["Node.js 26<br/>Vite, Vitest, Playwright"]
  end
  WKD["Image worker-dev<br/>Wireshark được pin và nas-decipher<br/>chạy test thành phần và golden"]
  subgraph DC["Docker Compose, compose.yaml và compose.dev.yaml"]
    PX["proxy, kèm bản build của web"]
    APID["api"]
    WK["worker"]
    PG["postgres 18"]
  end
  subgraph DATA["Thư mục .data, chỉ có trace lab"]
    V["vault"]
    E["evidence và packs"]
    P["publish"]
  end
  GOLD["test/golden<br/>trace lab và trace tổng hợp"]
  CC --> MK
  MK --> UV
  MK --> NODE
  MK --> WKD
  MK --> DC
  GOLD --> WKD
  PX --> APID
  PX --> P
  APID --> PG
  APID --> V
  WK --> PG
  WK --> V
  WK --> E
```

Theo Hình 5, có hai loại phép thử. Test đơn vị chạy thẳng trên máy bằng uv: nhanh, không cần công cụ ngoài, vì lõi không biết công nghệ. Test thành phần và hồi quy golden chạy trong `worker-dev`. Image này cùng họ với image của CI và của máy chủ, và cả ba lấy bản pin từ `deploy/versions.env`. Đó là nghĩa của "một bản pin, ba nơi dùng".

`make up` chạy đúng các image và file Compose của `staging`; `compose.dev.yaml` chỉ đổi cổng, HTTPS và bộ nhớ. Nhờ vậy lỗi của image lộ ra trên máy phát triển. Muốn trang web tự tải lại khi sửa mã thì dùng `make web-dev`, chạy Vite thẳng trên máy. Điểm này được chốt ở ADR-PSIM-009, điểm H-9.

Thư mục `.data` của dev có cùng bố cục với `/data` của máy chủ ở Hình G2-1 của SAD: `vault`, `keys`, `evidence`, `packs`, `publish`. Nhờ vậy đường dẫn trong mã không đổi giữa `dev` và `prod`.

### 4.3 Các bước setup

Các lệnh dưới đây dựng môi trường từ một máy trắng. Mỗi công cụ có trang cài đặt riêng; lệnh ở đây là dạng thường gặp, cần đối chiếu khi chạy.

```bash
# 1. Gói hệ thống
sudo apt-get update && sudo apt-get install -y git make jq bubblewrap socat
# 2. Docker Engine và Compose plugin: theo hướng dẫn của Docker cho bản phân phối
# 3. uv, rồi Python 3.14
curl -LsSf https://astral.sh/uv/install.sh | sh
uv python install 3.14
# 4. Node.js 26 LTS: bằng trình quản lý phiên bản Anh quen dùng
# 5. Claude Code: theo Mục 3.3
# 6. Repo
git clone https://github.com/hoannd/4gs-5gs-procedure-visualizer.git && cd 4gs-5gs-procedure-visualizer
cp .env.example .env
make setup     # uv sync, npm ci, cài pre-commit, build image worker-dev, khởi động postgres
make doctor    # so tshark, sharkd, Python, Node.js, PostgreSQL với deploy/versions.env; so thư viện của Wireshark
make check     # phải đạt trên repo vừa clone
```

Bảng 12 liệt kê các lệnh `make`. Cách đọc: cột "Cần" cho biết lệnh đó chạy được ngay trên máy hay cần Docker; đây cũng là danh sách lệnh mà `CLAUDE.md` dẫn tới.

**Bảng 12 – Các lệnh make của repo**

| Lệnh | Việc | Cần |
|---|---|---|
| `make setup` | Cài phụ thuộc, hook của Git, image dev, PostgreSQL | Docker |
| `make doctor` | So bản đang có với `deploy/versions.env`; kiểm thư viện đi cùng Wireshark | Docker |
| `make check` | Format, lint, kiểu, luật import, test đơn vị của Python và TypeScript | Không cần Docker |
| `make test-component` | Test adapter với công cụ thật | Image `worker-dev` |
| `make test-golden` | Hồi quy pipeline trên golden trace, và các phép thử bất biến | Image `worker-dev` |
| `make field-check` | Kiểm tên field trên bản pin; `WS=5.0` chạy trên image của dòng 5.0 | Image `worker-dev` |
| `make spec-check` | So file trong kho spec với file khai nguồn, ở Mục 4.5 | Không cần Docker |
| `make schemas` | Xuất JSON Schema và sinh kiểu TypeScript | Không cần Docker |
| `make content-build` | Validate và build nội dung | Không cần Docker |
| `make up`, `make down` | Chạy và dừng cả stack, với image của `staging` | Docker |
| `make e2e` | Playwright trên stack đang chạy | Docker |
| `make images`, `make bundle` | Build image và gói phát hành, ở Mục 6 và Mục 7 | Docker |

Theo Bảng 12, `make check` không cần Docker, và phải được giữ nhanh. Vì vậy nó là lệnh mà hook `Stop` gọi. Các lệnh chậm hơn chạy theo yêu cầu của work package và trong CI.

File `.env.example` giữ các tham số của dev. Nó không chứa bí mật nào, nên Claude Code được đọc nó; Mục 3.6 mở một ngoại lệ cho riêng file này. Tên tham số theo Bảng G2-3 của SAD khi có; tên của địa chỉ database và của kho spec là đề xuất.

```bash
PSIM_DATA_DIR=./.data
PSIM_PUBLIC_URL=http://localhost:8080
PSIM_DATABASE_URL=postgresql://psim:psim@localhost:5432/psim
PSIM_WORKER_CONCURRENCY=2
PSIM_SPEC_DIR=/home/<tên người dùng>/psim-specs
# R0 chưa có đăng nhập. Tham số của OIDC được thêm ở R1, theo mục G.1.2 của SAD.
```

### 4.4 Kiểm môi trường

Môi trường được coi là sẵn sàng khi ba điều sau đúng:

- `make doctor` in ra 4.6.11 cho tshark và sharkd bên trong `worker-dev`, và không báo thiếu thư viện nào của Bảng 11.
- `make check` đạt trên repo vừa clone.
- Trong một phiên Claude Code, `/context` liệt kê `CLAUDE.md`, và `/sandbox` không báo thiếu phụ thuộc.

Kho spec không nằm trong ba điều kiện này. R0-01 đến R0-09 làm được khi chưa có kho; R0-10b là việc đầu tiên cần nó.

### 4.5 Kho spec của 3GPP

Bản 0.1 đòi mỗi bước của scenario phải dẫn clause của spec, nhưng không nói spec nằm ở đâu. Mục này trả lời câu hỏi đó. Nó cần cho hai việc: viết nội dung của 3a ở R0-10b, và chạy bộ sinh của Message Spec Catalog, tức C2 của R1.

Hai ràng buộc quyết định cách làm. SAD mục D.5.6 đặt thư mục nguồn ngoài Git và không cho xuất bản nó, vì lý do bản quyền. Và Bảng 30 nêu rủi ro RP-6: nội dung sai về 3GPP vẫn qua mọi phép thử, nên người viết và người duyệt phải mở được đúng bản spec.

**Đề xuất:** kho là một thư mục trên máy phát triển, ngoài repo, ví dụ `~/psim-specs/`. Repo chỉ giữ file khai nguồn, `content/spec-catalog/sources.yaml`. File này ghi, cho mỗi tài liệu, số TS, phiên bản chính xác, tên file và SHA-256. Dưới đây là một mục của file; phần trong ngoặc nhọn được điền khi tải:

```yaml
schema_version: 1
baseline_release: 19
sources:
  - doc: TS 23.401
    version: <phiên bản Release 19, ba số>
    file: docs/<tên file như trên trang 3GPP>
    sha256: <kết quả của sha256sum>
    fetched_on: "2027-01-05"
```

Lược đồ của file này chưa có trong Phụ lục Z.2; SAD giao việc viết nó cho work package đầu tiên dùng file, tức R0-10a. Cùng work package đó viết lệnh `make spec-check`.

Bảng 32 liệt kê các nguồn. Cách đọc: cột "Cần từ" cho biết nguồn đó phải có trước work package hoặc hạng mục nào; các nguồn của R1 không chặn R0.

**Bảng 32 – Nguồn spec trong kho và thời điểm cần**

| Thư mục | Tài liệu | Dạng file | Cần từ |
|---|---|---|---|
| `docs/` | TS 23.401 và TS 23.502, cho thứ tự bước | Văn bản | R0-10b |
| `docs/` | TS 24.301, TS 24.501, TS 36.413, TS 38.413, TS 29.274, TS 29.244, TS 36.331, TS 38.331, cho message của 3a | Văn bản | R0-10b |
| `docs/` | TS 29.272, TS 29.212, TS 29.214, cho Diameter; TS 36.423, TS 38.423, cho X2AP và XnAP | Văn bản | C2, ở R1 |
| `asn1/` | Module ASN.1, tách từ file văn bản của TS 36.413, TS 38.413, TS 36.423, TS 38.423, TS 36.331 và TS 38.331, đúng phiên bản đã khai | ASN.1 | C2, ở R1 |
| `openapi/` | Kho `5G_APIs` của 3GPP Forge, nhánh Release 19 | YAML | R0-10b cần TS 29.502; phần còn lại cần cho C2 |

Theo Bảng 32, R0 cần mười tài liệu văn bản và một file OpenAPI. Danh sách đầy đủ hai mươi sáu spec nằm ở Bảng Z5-1 của SAD. File văn bản lấy từ trang phân phối của 3GPP, theo release. Trang của ETSI có cùng nội dung ở dạng PDF; PDF đọc tiện cho người, nhưng bộ sinh cần file văn bản vì nó đọc bảng.

Hình 14 vẽ đường đi của một spec. Cách đọc: khung bên trái nằm ngoài repo; mũi tên đứt là việc đọc, không phải sao chép.

**Hình 14 – Đường đi của một spec, từ trang nguồn tới Spec Entry**

```mermaid
flowchart LR
  subgraph OUT["Ngoài repo"]
    WEB["Trang 3GPP và 3GPP Forge"]
    DIR["Kho spec<br/>~/psim-specs"]
  end
  subgraph REPO["Trong repo"]
    SRC["content/spec-catalog/sources.yaml<br/>phiên bản và SHA-256"]
    VER["verification.yaml<br/>doc, version, clause"]
    ENT["Spec Entry<br/>cấu trúc, không có lời của spec"]
  end
  CHK{"make spec-check: hash có khớp?"}
  WEB -->|"Owner tải bằng trình duyệt"| DIR
  DIR --> CHK
  SRC --> CHK
  CHK -->|"Có"| ENT
  CHK -->|"Có"| VER
  CHK -->|"Không"| DIR
```

Theo Hình 14, không file nào của spec đi vào repo. Chỉ ba loại sự kiện đi vào: phiên bản và mã băm của file, số clause, và cấu trúc của message. Đây là biện pháp 1 và 2 của SAD mục D.5.8.

Bốn quy tắc khi dùng kho:

- **Owner tải, Claude Code đọc.** `settings.json` cho Claude Code quyền đọc `~/psim-specs/` và chặn mọi việc ghi vào đó. Claude Code không tự tải spec; hai luật deny cho `curl` và `wget` giữ nguyên.
- **Đọc đúng clause, không đọc cả tài liệu.** Một TS dài vài trăm trang. Subagent `content-reviewer` nhận số clause và chỉ trả về điều cần dùng.
- **Không chép lời của spec vào repo.** Luật này đã có ở Bảng 6, cho `content/`.
- **Đổi phiên bản là đổi `sources.yaml`.** Khi đó mọi mục của `verification.yaml` trỏ tới tài liệu đó phải được đối chiếu lại, theo SAD mục D.6.4.

Còn một câu hỏi mà tôi không trả lời được. Khi Claude Code đọc một đoạn của spec, đoạn đó được gửi tới một model cloud. Việc đó có nằm trong phạm vi sử dụng mà 3GPP cho phép hay không là câu hỏi pháp lý. Tôi đề nghị Anh thêm nó vào ý kiến pháp lý OW-03, và ghi lựa chọn ở điểm I-15 của Bảng 31. Nếu câu trả lời là không, chỉ cần đổi một dòng trong `settings.json` từ allow sang deny. Khi đó Anh tự đọc clause, và Claude Code chỉ làm việc với số clause và với bảng bước đã có trong SAD.

Tóm lại, máy phát triển chỉ cần bốn thứ cài thẳng: Docker, uv, Node.js và Claude Code. Mọi thứ nhạy với phiên bản của Wireshark nằm trong image, và mọi thứ nhạy với phiên bản của spec nằm trong kho có file khai nguồn. Mục 5 dùng môi trường này để làm từng component theo thứ tự.

---

*Hết part 5 of 13. Part kế theo thứ tự đọc: `1_05_Thu_tu_implement.md`.*
