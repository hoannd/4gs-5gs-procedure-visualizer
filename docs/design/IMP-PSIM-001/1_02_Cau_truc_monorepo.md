# Kế hoạch implement PSIM — Cấu trúc monorepo

## Document Control

| Field | Value |
|---|---|
| Document ID | IMP-PSIM-001 |
| Document Class | Plan |
| Title | Kế hoạch implement cho 4G EPS and 5GS Procedures Visualizer — Cấu trúc monorepo |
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
| Part | 3 of 13 |
| Sections In This Part | §2.1 đến §2.4 |
| Depends On | 1_01 |
| Creation Order | 2 of 13 |
| Parent Document | SAD-PSIM-001 |
| Parent Version | 1.30 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-30 | Author Agent (Claude) | Bản nháp đầu của part này | — | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Ghi các điểm đã chốt; chuyển profile của Wireshark; `STATUS.md` tạo ở R0-01; `schemas/` là 13 lược đồ | D-1; P-03, P-07, P-16 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản khi phê duyệt; nội dung part này không đổi | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-25 | Author Agent (Claude) | Cây thư mục: `test/`, `deploy/images/`, các thư mục con của `docs/`, `.github/`; nhánh và commit theo NC-CUDP-009 | QD-4, QD-6, QD-7, QD-10, QD-12 | Platform Architect (Hoan) |
| 1.2 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-009 | Platform Architect (Hoan) |
| 1.3 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | R0-18; Owner approval 2026-12-29 | Platform Architect (Hoan) |
| 1.4 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Cổng G0 | Platform Architect (Hoan) |
| 1.5 | 2026-12-30 | Author Agent (Claude) | Cây thư mục: image `psim-keycloak` | ADR-PSIM-016, ADR-PSIM-020 | Platform Architect (Hoan) |
| 1.6 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-033 | Platform Architect (Hoan) |
| 1.7 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | TST-PSIM-004 bản 1.1 | Platform Architect (Hoan) |
| 1.8 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-054, Mục 6 | Platform Architect (Hoan) |
| 1.9 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-063, điểm PC-4 | Platform Architect (Hoan) |
| 1.10 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.11 | 2026-12-31 | Author Agent (Claude) | Mục 2.1: năm pipeline của CI | ADR-PSIM-070 | Platform Architect (Hoan) |
| 1.12 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Lời văn đề xuất, chưa có ADR; theo ADR-PSIM-079, Mục 4 | Platform Architect (Hoan) |
| 1.13 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095 | Platform Architect (Hoan) |

---

## 2. Cấu trúc monorepo

Mục này cho biết mỗi thứ nằm ở đâu trong repo, và gói nào được import gói nào. Nó quan trọng vì Claude Code làm theo cấu trúc nó thấy: một repo có ranh giới rõ thì mã sinh ra giữ được ranh giới đó.

Bố cục lõi là của SAD mục B.4.3 và mang nhãn **Theo SAD**. Plan giữ nguyên mọi tên thư mục của SAD, và thêm năm thư mục mà việc implement cần. **Anh đã chốt** ở D-1 cả năm thư mục đó, bộ công cụ ở Bảng 4, và việc đưa SAD vào repo.

### 2.1 Bố cục thư mục

Sơ đồ dưới đây là toàn bộ repo. Cách đọc: chú thích sau dấu `#` nêu vai trò; Bảng 3 ngay sau cho biết thư mục nào đến từ SAD và thư mục nào là đề xuất mới.

```text
psim/
├── .github/workflows/           # năm pipeline: ci, pull-request, nightly, release, manual
├── commitlint.config.mjs        # luật của tiêu đề và footer commit
├── CLAUDE.md                    # chỉ dẫn chung cho Claude Code, dưới 200 dòng
├── Makefile                     # một cửa cho mọi lệnh: setup, check, test, build
├── pyproject.toml               # uv workspace của các gói Python
├── uv.lock
├── .importlinter                # hợp đồng import theo Bảng B4-3 của SAD
├── .pre-commit-config.yaml      # gồm hook chặn commit thẳng vào main
├── .env.example
├── .mcp.json                    # từ R2: MCP server psim cho AI client
├── .claude/
│   ├── settings.json            # quyền, sandbox, hook
│   ├── rules/                   # luật theo đường dẫn
│   ├── skills/                  # quy trình lặp lại, gọi bằng /tên
│   ├── agents/                  # subagent
│   └── hooks/                   # script mà hook chạy
├── apps/
│   ├── api/                     # FastAPI: inbound adapter REST, gốc /api/v1
│   ├── worker/                  # job handler của Procrastinate
│   └── web/                     # React: Viewer, Studio, Live
├── packages/
│   ├── psim_core/               # domain và use case, không phụ thuộc framework
│   │   ├── model/               # thực thể dùng chung, theo chương B.5
│   │   ├── authoring/  intake/  decoding/  correlation/
│   │   └── detection/  binding/  publication/  access/  ai_access/
│   ├── psim_adapters/           # outbound adapter: tshark, sharkd, postgres, duckdb, fs
│   └── psim_cli/                # Typer: lệnh psim, gồm cả psim mcp
├── tools/
│   ├── nas-decipher/            # CLI riêng, licence GPL, pyproject và lockfile riêng
│   ├── field-check/             # kiểm tên field của tshark trên bản pin, theo Z.1
│   ├── naming/                  # kiểm tên branch, có từ PRE-03
│   └── ci/                      # script của CI, có từ PRE-03
├── content/
│   ├── scenario-packs/          # YAML của story, case, biến thể
│   ├── spec-catalog/            # sources.yaml, file ghi đè, script sinh Spec Entry; không có file spec
│   ├── signatures/              # signature của biến thể và failure
│   └── adapters/                # protocol adapter: field và ánh xạ
│       └── wireshark-profile/   # profile của Wireshark, đi cùng bản pin
├── schemas/                     # 13 JSON Schema của Z.2, xuất từ psim_core.model
├── deploy/
│   ├── images/                  # <binary>/Dockerfile: psim-api, psim-worker, psim-agent, psim-proxy, psim-keycloak
│   │   └── base/runtime-wireshark/  # image gốc có Wireshark của bản pin
│   ├── compose/                 # compose.dev.yaml, compose.yaml, compose.keycloak.yaml
│   ├── versions.env             # một nơi ghi mọi bản pin
│   └── release/                 # script đóng gói, cài đặt, nâng cấp
├── lab/                         # cấu hình lab và script bắt gói
├── test/
│   ├── golden/                  # golden trace và kết quả mong đợi
│   └── e2e/                     # Playwright
└── docs/
    ├── architecture/            # SAD-PSIM-001/, và các ADR-PSIM-<nnn>
    ├── design/                  # IMP-PSIM-001/, là plan này
    ├── plans/                   # PLAN-PSIM-001, và STATUS.md tạo ở R0-01
    ├── standards/               # NC-PSIM-001, PSIM profile của bộ quy ước
    ├── register/                # ba Register: document, component, abbreviation
    ├── exceptions/              # bản ghi EXC-<nnn>: chỗ không theo quy ước
    ├── changes/                 # báo cáo review
    └── guides/                  # runbook: cài đặt, nâng cấp, phục hồi
```

Bảng 3 đặt từng thư mục cấp cao cạnh nguồn của nó. Cách đọc: cột "Nhãn" cho biết thư mục đó đã có trong SAD hay là điểm mới của plan.

**Bảng 3 – Thư mục cấp cao, vai trò và nguồn**

| Thư mục | Chứa gì | Nguồn trong SAD | Nhãn |
|---|---|---|---|
| `apps/api` | Inbound adapter REST. Không có Wireshark | B.4.3, B.4.4 | Theo SAD |
| `apps/worker` | Job handler. Gọi tshark, sharkd và `nas-decipher` như tiến trình con | B.4.3, B.4.4 | Theo SAD |
| `apps/web` | Home, diagram, popup, Studio, Live | B.4.3, band E | Theo SAD |
| `packages/psim_core` | Chín bounded context và `model` | B.4.2, B.5 | Theo SAD |
| `packages/psim_adapters` | Mọi mã biết tên một công nghệ | B.4.3 | Theo SAD |
| `packages/psim_cli` | Lệnh `psim`, gồm `psim mcp` | B.4.3 | Theo SAD |
| `tools/nas-decipher` | pycrate và CryptoMobile, sau ranh giới tiến trình | B.6.4 | Theo SAD |
| `content/` | Scenario Pack, Spec Catalog, signature, adapter, profile của Wireshark | B.4.3, band D | Theo SAD |
| `deploy/` | Dockerfile, Compose, bản pin | B.4.3, G.2 | Theo SAD; thư mục con là đề xuất |
| `test/golden`, `test/e2e` | Golden trace; test đầu cuối | B.4.3, G.3 | Theo SAD |
| `tools/field-check` | Công cụ kiểm field mà Z.1 mô tả | Z.1 | Anh đã chốt, D-1 |
| `schemas/` | JSON Schema dùng chung cho backend, frontend và file tĩnh | Z.2 | Anh đã chốt, D-1 |
| `lab/` | Cấu hình của lab và script bắt gói. Không chứa công cụ lab | Z.4 | Anh đã chốt, D-1 |
| `docs/` | SAD, plan, ADR, quy ước, Register, runbook | — | Anh đã chốt, D-1; thư mục con theo QD-12 |
| `.claude/`, `CLAUDE.md` | Cấu hình Claude Code, ở Mục 3 | — | Anh đã chốt thư mục, D-1; nội dung là đề xuất |

Theo Bảng 3, mười thư mục đầu giữ đúng tên của SAD. Năm thư mục cuối là điểm mới, và không thư mục nào trong số đó chứa mã của sản phẩm. Vì vậy chúng không đụng tới quy tắc phụ thuộc ở mục kế.

Hai chỗ khác với bản 0.1. Profile của Wireshark chuyển từ `deploy/` sang `content/adapters/wireshark-profile/`, đúng như SAD: profile quyết định cây field, nên nó sống cạnh adapter; mã băm của nó là một đầu vào riêng của Decode Manifest. Và `content/spec-catalog/` không chứa file spec nào; kho spec nằm ngoài repo, theo Mục 4.5.

### 2.2 Quy tắc phụ thuộc giữa các gói

SAD nêu quy tắc ai được import ai ở Bảng B4-3. Hình 2 vẽ lại quy tắc đó cho repo đầy đủ. Cách đọc: mũi tên liền nghĩa là "được import"; mũi tên đứt là quan hệ lúc chạy, không phải import.

**Hình 2 – Hướng phụ thuộc giữa các gói của monorepo**

```mermaid
flowchart TB
  subgraph IN["Inbound adapter"]
    API["apps/api"]
    WK["apps/worker"]
    CLI["packages/psim_cli<br/>psim và psim mcp"]
  end
  subgraph CORE["Lõi"]
    UC["psim_core, chín bounded context<br/>use case và port"]
    MODEL["psim_core.model"]
  end
  ADP["packages/psim_adapters<br/>tshark, sharkd, postgres, duckdb, fs"]
  NAS["tools/nas-decipher<br/>dự án riêng, GPL"]
  CONTENT["content<br/>YAML và bảng, không có mã của lõi"]
  SCH["schemas<br/>JSON Schema"]
  WEB["apps/web"]
  API --> UC
  WK --> UC
  CLI --> UC
  API --> ADP
  WK --> ADP
  CLI --> ADP
  ADP --> UC
  UC --> MODEL
  MODEL -->|"xuất lược đồ"| SCH
  SCH -->|"sinh kiểu TypeScript"| WEB
  WK -.->|"gọi như tiến trình con"| NAS
  ADP -.->|"đọc lúc chạy"| CONTENT
```

Theo Hình 2, có bốn luật mà CI phải giữ:

- **Lõi không biết công nghệ.** `psim_core` chỉ import thư viện chuẩn, Pydantic và chính nó. Một port là một `Protocol` của Python.
- **Adapter import lõi, không ngược lại.** Ba inbound adapter không import lẫn nhau.
- **`nas-decipher` đứng riêng.** Nó không import mã của dự án, và mã của dự án không import nó. Hai bên nói chuyện qua dòng lệnh và JSON.
- **Tên giao thức chỉ nằm trong `content/`.** Tên field và loại message không xuất hiện trong `psim_core`.

Ba luật đầu được kiểm tự động bằng một công cụ kiểm import. Tôi đề xuất `import-linter`, với hợp đồng nằm ở file `.importlinter`. Luật thứ tư được kiểm bằng một phép tìm chuỗi trong `make check`.

### 2.3 Sáu lựa chọn về công cụ của repo

SAD chốt stack của sản phẩm, nhưng không nêu công cụ quản lý repo. Bảng 4 nêu sáu lựa chọn. **Anh đã chốt** cả sáu ở D-1. Cách đọc: cột "Lý do" giải thích lựa chọn; cột cuối là phương án đã được cân nhắc và không chọn.

**Bảng 4 – Sáu lựa chọn về công cụ của repo**

| Điểm | Lựa chọn đề xuất | Lý do | Phương án thay |
|---|---|---|---|
| Gói Python | uv workspace. Thành viên: ba gói của `packages/`, cùng `apps/api` và `apps/worker` | Một lockfile và một môi trường ảo; thành viên phụ thuộc nhau ở dạng editable. **Đã tra cứu** | Poetry |
| `tools/nas-decipher` | Dự án riêng, ngoài workspace, có `pyproject.toml`, lockfile và image stage riêng | Giữ ranh giới tiến trình và licence của B.6.4 | Không có |
| Gói JavaScript | Chỉ `apps/web` có `package.json`; dùng npm của Node.js 26 | Repo chỉ có một gói JavaScript, nên không cần workspace | pnpm |
| Một cửa lệnh | `Makefile` | Người, CI và Claude Code chạy cùng một lệnh | just |
| Lược đồ | Pydantic trong `psim_core.model` là nguồn; xuất JSON Schema vào `schemas/`; sinh kiểu TypeScript cho `apps/web`. Mười ba lược đồ của Z.2 là hợp đồng mà file xuất ra phải khớp | Một nguồn cho ba nơi dùng | Viết tay hai phía |
| Bản pin | Một file `deploy/versions.env` | Dockerfile, CI và `make doctor` đọc cùng một file | Ghi trong từng Dockerfile |

Theo Bảng 4, lựa chọn thứ hai là lựa chọn duy nhất không có phương án thay. Lý do: đó là cách đơn giản nhất để một lỗi import qua ranh giới GPL không thể xảy ra.

Đoạn dưới đây là phần khai báo workspace ở gốc repo:

```toml
# pyproject.toml ở gốc repo
[tool.uv.workspace]
members = ["packages/*", "apps/api", "apps/worker"]
# tools/nas-decipher không là thành viên: nó có pyproject.toml và uv.lock riêng
```

### 2.4 Quy ước về nhánh, commit và trạng thái

Bốn quy ước sau giữ cho lịch sử của repo đọc được, và cho Anh thấy tiến độ mà không phải mở từng pull request:

- **Một work package, một nhánh, một pull request.** Mỗi work package là một GitHub issue; issue số 16 được viết là `PSIM-16`. Tên nhánh có dạng `<type>/PSIM-<n>-<mô tả>`, ví dụ `feat/PSIM-16-add-index-pass`. Tiêu đề commit theo Conventional Commits, bằng tiếng Anh, ví dụ `feat(core-decode): add detail decoding port`, và footer có `Refs: PSIM-16`. Một work package dài hơn hai ngày tách thành nhiều nhánh và nhiều pull request của cùng một issue. NC-PSIM-001 Bảng 3 nêu đủ các dạng tên.
- **Trạng thái nằm ở một file.** `docs/plans/STATUS.md` là bảng trạng thái của mọi work package. R0-01 tạo file này, với một dòng cho mỗi dòng của Bảng 14 và sáu cột: mã, trạng thái, nhánh, số phiên, thời gian thật, số lần làm lại. Trạng thái không nằm trong tên file hay tên nhánh.
- **Quyết định phát sinh thành ADR.** Điều SAD chưa nêu được ghi ở `docs/architecture/`, trong một file `ADR-PSIM-<nnn>`, ở trạng thái Proposed, cho tới khi Anh duyệt. Đây là cách propose-then-lock đi vào repo.
- **SAD chỉ đổi bằng patch có Anh duyệt.** Claude Code không tự sửa `docs/architecture/SAD-PSIM-001/`; một luật deny chặn việc đó.

Tóm lại, repo có một lõi không biết công nghệ, một lớp adapter, ba lối vào, và một công cụ GPL đứng riêng. Mọi luật giữa chúng được máy kiểm. Mục 3 cấu hình Claude Code để làm việc trong cấu trúc này.

---

*Hết part 3 of 13. Part kế theo thứ tự đọc: `1_03_Claude_Code.md`.*
