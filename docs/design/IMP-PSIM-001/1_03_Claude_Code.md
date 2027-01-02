# Kế hoạch implement PSIM — Setup và config Claude Code

## Document Control

| Field | Value |
|---|---|
| Document ID | IMP-PSIM-001 |
| Document Class | Plan |
| Title | Kế hoạch implement cho 4G EPS and 5GS Procedures Visualizer — Setup và config Claude Code |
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
| Part | 4 of 13 |
| Sections In This Part | §3.1 đến §3.10 |
| Depends On | 1_02 |
| Creation Order | 3 of 13 |
| Parent Document | SAD-PSIM-001 |
| Parent Version | 1.30 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-30 | Author Agent (Claude) | Bản nháp đầu của part này | — | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Ngoại lệ cho `.env.example`; quyền chỉ đọc với kho spec; script `stop-check.sh`; sửa câu về skill; nói rõ giới hạn của sandbox | P-07, P-13 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản khi phê duyệt; nội dung part này không đổi | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-25 | Author Agent (Claude) | `CLAUDE.md` mẫu, luật quyền, hook `protect-paths` và skill `work-package` theo tên nhánh, commit, port và thư mục mới; thêm luật chặn push vào `main` | QD-1, QD-4, QD-7, QD-9, QD-12 | Platform Architect (Hoan) |
| 1.2 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-009 | Platform Architect (Hoan) |
| 1.3 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | R0-18; Owner approval 2026-12-29 | Platform Architect (Hoan) |
| 1.4 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Cổng G0 | Platform Architect (Hoan) |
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

## 3. Setup và config Claude Code

Mục này nêu cách cài Claude Code, những file cấu hình cần có trong repo, và cách một work package đi từ lời giao việc tới pull request. Nó quan trọng vì chất lượng của mã sinh ra phụ thuộc vào ba thứ mà cấu hình quyết định: Claude Code biết gì, được làm gì, và tự kiểm được gì.

Các phát biểu về hành vi của Claude Code trong mục này mang nhãn **Đã tra cứu**, từ tài liệu chính thức ở Phụ lục A. Tên skill, subagent, hook và nội dung của chúng là **Đề xuất — chờ duyệt**. Sản phẩm này đổi nhanh; khi một file cấu hình báo lỗi, hãy đối chiếu lại tài liệu.

### 3.1 Năm nguyên tắc

Năm nguyên tắc dưới đây quyết định mọi lựa chọn ở các mục con:

1. **Cho Claude Code một phép kiểm chạy được.** Mỗi work package có một lệnh trả về đạt hoặc không đạt. Không có phép kiểm thì Anh trở thành vòng kiểm.
2. **Giữ ngữ cảnh nhỏ.** SAD dài khoảng 182.000 từ; không phiên nào nạp cả bộ. `CLAUDE.md` ở gốc dưới 200 dòng. Phần riêng của từng thư mục nằm ở `CLAUDE.md` của thư mục đó, ở rule và ở skill.
3. **Điều bắt buộc là luật quyền hoặc hook, không phải lời dặn.** `CLAUDE.md` là chỉ dẫn; Claude Code đọc nó như ngữ cảnh. Luật quyền và hook do Claude Code thực thi, không do model quyết định.
4. **Một work package, một phiên.** Chạy `/clear` giữa hai work package. Sau hai lần sửa cùng một lỗi mà không xong, mở phiên mới với lời giao việc rõ hơn.
5. **Trace thật không tới model cloud.** Đây là X-8, và Mục 3.2 nêu cách giữ.

### 3.2 Ranh giới dữ liệu theo X-8

Anh đã chốt ở X-8: trace mạng thật chỉ dùng model cục bộ, trừ khi Trace Custodian cho phép khác; trace lab được dùng model cloud. Claude Code dùng model cloud. Vì vậy Claude Code chỉ làm việc với trace lab và trace tổng hợp.

Hình 3 vẽ ba lớp chặn giữ điều đó. Cách đọc: đi từ trái sang phải; một yêu cầu đọc dữ liệu thật phải lọt cả ba lớp mới tới được Trace Vault.

**Hình 3 – Ba lớp chặn giữ trace thật ngoài tầm Claude Code**

```mermaid
flowchart LR
  MODEL["Model cloud"]
  subgraph DEV["Máy phát triển"]
    CC["Claude Code"]
    LAB["Trace lab và trace tổng hợp<br/>trong repo"]
  end
  L1["Lớp 1 - vật lý<br/>không chép trace thật sang máy phát triển"]
  L2["Lớp 2 - quyền<br/>luật deny của Read và Edit"]
  L3["Lớp 3 - hệ điều hành<br/>sandbox của lệnh shell"]
  subgraph PROD["Máy chủ on-prem"]
    VAULT["Trace Vault và Key Store<br/>trace thật, key thật"]
  end
  CC <-->|"prompt và kết quả tool"| MODEL
  CC -->|"đọc và ghi"| LAB
  CC -.->|"mọi đường tới dữ liệu thật"| L1
  L1 -.-> L2
  L2 -.-> L3
  L3 -.->|"không đường nào đi qua"| VAULT
```

Theo Hình 3, lớp 1 là lớp chính; hai lớp sau là dự phòng khi lớp 1 bị vi phạm do nhầm lẫn. Cần cả lớp 2 lẫn lớp 3 vì mỗi lớp có một chỗ hở mà lớp kia che:

- **Luật deny của `Read`** chặn công cụ đọc file của Claude Code và các lệnh shell đọc file mà Claude Code nhận ra, ví dụ `cat`. Nó không chặn một tiến trình con tự mở file.
- **Sandbox** chặn ở mức hệ điều hành mọi lệnh shell và tiến trình con của chúng. Nó không áp lên công cụ đọc file của chính Claude Code, lên hook, và lên MCP server.

Cả hai lớp đều không phải là ranh giới an ninh tuyệt đối. **Đã tra cứu:** tài liệu của Claude Code nói thẳng rằng sandbox của lệnh shell không phải là một ranh giới an ninh, và Claude có thể xin chạy lại một lệnh ngoài sandbox. Vì vậy điều giữ X-8 là lớp 1: trace thật không có mặt trên máy phát triển.

Ba hệ quả cho cách làm việc:

- **Phần golden trên trace thật chạy ở on-prem.** Trace Custodian khởi chạy; chỉ báo cáo không chứa định danh được đưa về repo. Đây là thiết kế của SAD mục G.3.2.
- **Lỗi chỉ thấy trên trace thật được tái hiện bằng trace tổng hợp.** Một script sinh ra trace nhỏ có cùng đặc điểm; script đó vào `test/golden/synthetic`.
- **Không chạy Claude Code trên máy chủ có dữ liệu thật.**

### 3.3 Cài đặt

Việc cài đặt có ba bước. Các lệnh dưới đây dành cho Linux và WSL2:

```bash
# 1. Cài Claude Code bằng native installer, rồi kiểm
curl -fsSL https://claude.ai/install.sh | bash
claude --version
claude doctor

# 2. Hai gói mà sandbox cần trên Linux và WSL2
sudo apt-get install bubblewrap socat

# 3. Mở phiên đầu tiên ở gốc repo và đăng nhập
cd 4gs-5gs-procedure-visualizer && claude
#    trong phiên: /sandbox để bật sandbox, /permissions để xem luật, /context để xem file đã nạp
```

Ba lưu ý khi cài:

- **Tài khoản.** Claude Code cần một tài khoản Claude có quyền dùng nó, hoặc một API key. Điều kiện của từng gói thay đổi theo thời gian; xem trang cài đặt ở Phụ lục A.
- **Ubuntu 24.04 trở lên.** Chính sách AppArmor mặc định chặn `bubblewrap` tạo user namespace. Tài liệu về sandbox có bước mở; lệnh `/sandbox` cho biết còn thiếu gì.
- **Windows.** Sandbox không chạy trên Windows gốc. Dùng WSL2; đó cũng là nơi Docker và Wireshark chạy tự nhiên.

Sau khi cài, thêm hai plugin code intelligence từ marketplace chính thức: một cho TypeScript, lệnh là `/plugin install typescript-lsp@claude-plugins-official`, và plugin tương ứng cho Python. Chúng cho Claude Code nhảy tới định nghĩa và thấy lỗi kiểu mà không phải đọc cả cây thư mục.

### 3.4 Các file cấu hình trong repo

Bảng 5 liệt kê các file cấu hình. Cách đọc: cột "Nạp khi nào" cho biết file đó tốn ngữ cảnh ở mọi phiên hay chỉ khi cần.

**Bảng 5 – File cấu hình của Claude Code trong repo**

| File | Vai trò | Nạp khi nào | Commit |
|---|---|---|---|
| `CLAUDE.md` ở gốc | Lệnh, luật kiến trúc, luật dữ liệu, bản đồ SAD | Mọi phiên | Có |
| `<thư mục>/CLAUDE.md` | Quy ước riêng của thư mục | Khi Claude Code đọc hoặc sửa file trong thư mục đó | Có |
| `.claude/rules/*.md` | Luật theo đường dẫn, qua trường `paths` | Khi làm việc với file khớp | Có |
| `.claude/settings.json` | Quyền, sandbox, hook | Mọi phiên | Có |
| `.claude/settings.local.json` | Lựa chọn của riêng một người | Mọi phiên | Không |
| `.claude/skills/<tên>/SKILL.md` | Quy trình gọi bằng `/tên` | Chỉ nạp khi Anh gọi, vì mọi skill của dự án có `disable-model-invocation: true` | Có |
| `.claude/agents/<tên>.md` | Subagent có ngữ cảnh riêng | Khi được giao việc | Có |
| `.claude/hooks/*.sh` | Script mà hook chạy | Theo sự kiện; không tốn ngữ cảnh | Có |
| `.mcp.json` | MCP server của dự án | Mọi phiên, từ R2 | Có |

Theo Bảng 5, ở R0 chỉ hai thứ tốn ngữ cảnh ở mọi phiên: `CLAUDE.md` ở gốc, và phần mô tả ngắn của các subagent. Bản 0.1 ghi rằng mô tả của skill luôn được nạp; điều đó đúng với skill thường, nhưng không đúng với skill có `disable-model-invocation: true`, là loại duy nhất dự án dùng. Hệ quả: Claude Code không tự biết các skill này tồn tại, và Anh phải gõ tên của chúng. Mọi thứ khác nạp theo nhu cầu. Đó là cách nguyên tắc 2 được thực hiện.

Bảng 6 nêu nội dung chính của bảy file `CLAUDE.md` theo thư mục. Cách đọc: mỗi dòng là các luật chỉ đúng trong thư mục đó.

**Bảng 6 – CLAUDE.md theo thư mục**

| File | Luật chính |
|---|---|
| `packages/psim_core/CLAUDE.md` | Không import framework, driver hay tên công nghệ. Port là `Protocol`. Thời gian đi qua port `ForReadingTime`. Test đơn vị không gọi công cụ ngoài |
| `packages/psim_adapters/CLAUDE.md` | Mỗi adapter có test thành phần chạy trong image worker. Không bịa tên field; kiểm bằng `make field-check` |
| `apps/web/CLAUDE.md` | TypeScript ở chế độ strict. Renderer SVG tự viết; không thêm thư viện vẽ diagram. Kiểu dữ liệu sinh từ `schemas/`. Ngân sách hiệu năng là phép thử |
| `content/CLAUDE.md` | Dẫn clause của spec, kèm phiên bản lấy từ `sources.yaml`; không chép nguyên văn của 3GPP và Netmanias. Mọi YAML đọc theo YAML 1.2 và qua `psim scenario validate` |
| `tools/nas-decipher/CLAUDE.md` | Không import mã dự án, và không được import. Hợp đồng là dòng lệnh và JSON |
| `deploy/CLAUDE.md` | Không đổi `versions.env` ngoài quy trình đổi bản pin. Container chạy không root, hệ file chỉ đọc |
| `test/golden/CLAUDE.md` | Không sửa `expected/` để phép thử qua. Một khác biệt là lỗi cho tới khi một người quyết định khác |

Theo Bảng 6, mỗi file ngắn và chỉ nói điều mà mã trong thư mục không tự nói ra được. Các luật về licence và về golden trace được lặp lại bằng luật quyền và hook ở Mục 3.6, vì chúng thuộc loại "bắt buộc".

### 3.5 CLAUDE.md ở gốc

Đoạn dưới đây là bản khởi đầu của `CLAUDE.md` ở gốc. Nó viết bằng tiếng Việt, theo quy ước của các ví dụ mã trong SAD.

```markdown
# PSIM — 4G EPS and 5GS Procedures Visualizer

Ứng dụng web visualize và replay procedure của 4G EPS và 5GS từ trace đã ghi. Không phải emulator.
Thiết kế: docs/architecture/SAD-PSIM-001/. Kế hoạch: docs/design/IMP-PSIM-001/ và docs/plans/. Trạng thái: docs/plans/STATUS.md.
Tên và quy ước mã: docs/standards/, file NC-PSIM-001. Chỗ không theo quy ước: docs/exceptions/.

## Lệnh
- `make setup` cài mọi thứ. `make doctor` so bản đang có với bản pin.
- `make check`: format, lint, kiểu, luật import, test đơn vị. Chạy trước khi báo xong.
- `make test-component`: test adapter trong image worker. `make test-golden`: hồi quy pipeline.
- Chạy một test: `uv run pytest <đường dẫn>::<tên test>`.

## Luật kiến trúc
- `psim_core` không import adapter, framework web, driver database. Port là `typing.Protocol`.
- `psim_adapters` import `psim_core`. Ba inbound adapter không import lẫn nhau.
- `tools/nas-decipher` là dự án riêng: không import mã dự án, và không được import.
- Tên giao thức, tên field và loại message chỉ nằm trong `content/`.
- Mỗi stage S1 đến S9 có một lệnh `psim <stage>`. Làm CLI trước, REST sau.
- Đọc YAML bằng `ruamel.yaml`, không dùng PyYAML: PyYAML đổi khoá `on` và `no` thành giá trị đúng sai.
- Gộp trace bằng `mergecap -I none`. Không dùng SHA-256 của file gộp làm `trace_id`.

## Luật dữ liệu
- IMPORTANT: chỉ dùng trace ở `test/golden/`. Không đọc, không xin trace thật.
- Không bịa tên field của tshark. Kiểm bằng `make field-check` trên bản pin.
- Không sửa `test/golden/**/expected/` để phép thử qua. Báo khác biệt, rồi dừng.
- Không ghi IMSI, SUPI, MSISDN hay key vào log, test và commit, trừ dữ liệu SIM thử của lab.
- Spec của 3GPP ở `~/psim-specs/`, chỉ đọc. Đọc đúng clause. Không chép lời của spec vào repo.
- Không tự nhớ số clause. Mọi clause phải được mở và ghi vào `verification.yaml` kèm phiên bản.

## Cách làm việc
- Một work package là một issue `PSIM-<n>`. Nhánh `<type>/PSIM-<n>-<mô tả>`, sống tối đa hai ngày.
- Commit và tiêu đề pull request: Conventional Commits, tiếng Anh, ASCII; footer `Refs: PSIM-<n>`.
- Không push vào main. Không merge: Owner merge.
- Port tên `For<Verb-ing><Noun>`, use case có đuôi `UseCase`, adapter mang tên công nghệ.
- Cần chi tiết thiết kế: giao subagent `sad-reader` đọc đúng chương. Không nạp cả bộ SAD.
- Điều SAD chưa nêu: viết docs/architecture/ADR-PSIM-<nnn> ở trạng thái Proposed và hỏi Owner. Không tự chốt.
- "Xong" nghĩa là lệnh kiểm của work package đạt, và đầu ra của lệnh nằm trong pull request.

## Bản đồ SAD
- model: B.5. Pipeline và Decode Manifest: C.1. intake: C.2. decoding: C.3, C.4, C.5.
- correlation: C.6. detection: C.7, Z.3. binding: C.8. privacy: C.9. API và file tĩnh: B.7, Z.2.
- content/: band D. apps/web: E.1 đến E.6. psim mcp: E.7. deploy/: G.1, G.2. test/: G.3, Z.4.
```

Bản này có khoảng 50 dòng. Nó cố ý không chép danh sách tên chuẩn và trạng thái của SAD; hai thứ đó nằm ở một rule theo đường dẫn, chỉ nạp khi Claude Code sửa mã của lõi.

### 3.6 Quyền, sandbox và hook

File `.claude/settings.json` chứa ba khối: quyền, sandbox và hook. Đoạn dưới đây là bản khởi đầu. Tên khoá và cú pháp của luật đã được đối chiếu với tài liệu; hành vi của cả file cần được thử ở work package R0-01, bằng `/permissions`, `/sandbox` và `/hooks`.

```json
{
  "$schema": "https://json.schemastore.org/claude-code-settings.json",
  "permissions": {
    "defaultMode": "default",
    "allow": [
      "Bash(make *)",
      "Bash(uv sync *)",
      "Bash(uv run pytest *)",
      "Bash(uv run ruff *)",
      "Bash(uv run mypy *)",
      "Bash(npm run *)",
      "Bash(git status *)",
      "Bash(git diff *)",
      "Bash(git log *)",
      "Bash(git add *)",
      "Bash(git commit *)",
      "Read(~/psim-specs/**)"
    ],
    "ask": [
      "Bash(git push *)",
      "Bash(docker *)",
      "Edit(/deploy/versions.env)"
    ],
    "deny": [
      "Read(./.env)",
      "Read(./.env.*)",
      "Read(!.env.example)",
      "Read(/deploy/secrets/**)",
      "Read(//srv/psim/**)",
      "Edit(/docs/architecture/SAD-PSIM-001/**)",
      "Edit(~/psim-specs/**)",
      "Bash(git push origin main *)",
      "Bash(git push --force *)",
      "Bash(curl *)",
      "Bash(wget *)"
    ]
  },
  "sandbox": {
    "enabled": true,
    "filesystem": { "denyRead": ["/srv/psim", "~/.ssh"] },
    "network": {
      "allowedDomains": ["pypi.org", "files.pythonhosted.org", "registry.npmjs.org", "github.com"]
    },
    "excludedCommands": ["docker *", "make test-component *", "make test-golden *", "make field-check *", "make doctor *", "make up *", "make e2e *", "make images *"]
  },
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [
          { "type": "command", "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/protect-paths.sh" }
        ]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [
          { "type": "command", "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/format-file.sh" }
        ]
      }
    ],
    "Stop": [
      {
        "hooks": [
          { "type": "command", "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/stop-check.sh" }
        ]
      }
    ]
  }
}
```

Sáu điểm cần hiểu khi đọc file này:

- **Thứ tự xét luật là deny, rồi ask, rồi allow.** Một luật allow không khoét được ngoại lệ trong một luật deny.
- **Ngoại lệ được viết ngay trong khối deny.** Mẫu `Read(./.env.*)` chặn cả `.env.example`, là file không có bí mật và Claude Code cần đọc. Dòng `Read(!.env.example)` đứng sau nó mở lại đúng một file đó. **Đã tra cứu:** dấu `!` chỉ có tác dụng với luật đứng trước nó trong cùng danh sách, và chỉ với luật viết theo đường dẫn tương đối.
- **Kho spec chỉ đọc được.** Luật allow của `Read` cho `~/psim-specs/` bỏ câu hỏi xin phép khi đọc ngoài thư mục làm việc; luật deny của `Edit` giữ kho nguyên vẹn. Mục 4.5 nêu lý do và điểm chờ quyết định.
- **Luật `Bash(make *)` là luật rộng.** Nó tin `Makefile`. Vì vậy mọi thay đổi của `Makefile` phải được Anh xem trong pull request.
- **Các lệnh cần Docker chạy ngoài sandbox.** Khối `excludedCommands` liệt kê chúng. Một lệnh chạy ngoài sandbox có đủ quyền của Anh, nên danh sách này phải ngắn.
- **`defaultMode` được đặt rõ.** Ở các bản Claude Code gần đây, chế độ khởi đầu mặc định của phiên tương tác là auto. Dòng này giữ R0 ở chế độ Manual.

Bảng 7 nêu ba hook. Cách đọc: cột cuối giải thích vì sao việc đó là hook chứ không phải một dòng trong `CLAUDE.md`.

**Bảng 7 – Ba hook của repo**

| Hook | Sự kiện | Việc | Vì sao là hook |
|---|---|---|---|
| `format-file.sh` | `PostToolUse`, matcher `Edit\|Write` | Format file vừa sửa: ruff cho Python, prettier cho TypeScript | Việc phải xảy ra ở mọi lần sửa |
| `protect-paths.sh` | `PreToolUse`, matcher `Edit\|Write` | Chặn sửa `expected/` của golden, trừ khi nhánh hiện tại có dạng `test/PSIM-<n>-update-golden-<tên>`. Chặn sửa `deploy/secrets/` | Luật có điều kiện, mà luật quyền không diễn đạt được |
| `stop-check.sh` | `Stop` | Khi có file mã đã đổi: chạy `make check`; trả mã 2 nếu trượt. Thoát ngay khi `stop_hook_active` là `true` | Claude Code không được dừng khi phép kiểm còn trượt, nhưng cũng không được kẹt trong một vòng lặp |

Theo Bảng 7, hook thứ hai là nơi một quy tắc của SAD thành máy móc: kết quả mong đợi của golden chỉ đổi trong một nhánh riêng, có người duyệt. Một hook trả mã 2 sẽ chặn hành động và gửi thông báo lỗi lại cho Claude Code. Đoạn dưới đây là script của hook đó:

```bash
#!/usr/bin/env bash
# .claude/hooks/protect-paths.sh — chặn sửa các đường dẫn được bảo vệ
INPUT=$(cat)
FILE_PATH=$(echo "$INPUT" | jq -r '.tool_input.file_path // empty')
BRANCH=$(git -C "$CLAUDE_PROJECT_DIR" rev-parse --abbrev-ref HEAD 2>/dev/null)

if [[ "$FILE_PATH" == *"/deploy/secrets/"* ]]; then
  echo "Bị chặn: $FILE_PATH nằm trong deploy/secrets." >&2
  exit 2
fi
if [[ "$FILE_PATH" == *"/test/golden/"*"/expected/"* && ! "$BRANCH" =~ ^test/PSIM-[1-9][0-9]*-update-golden- ]]; then
  echo "Bị chặn: expected của golden chỉ đổi trên nhánh test/PSIM-<n>-update-golden-<tên>. Báo khác biệt cho Owner." >&2
  exit 2
fi
exit 0
```

Hook thứ ba cần một điều kiện thoát. Khi hook trả mã 2, Claude Code làm việc tiếp rồi thử dừng lần nữa, và hook lại chạy. Nếu lỗi là loại mà Claude Code không sửa được, ví dụ một công cụ chưa cài, vòng lặp đó tốn token mà không đi tới đâu. **Đã tra cứu:** ở lần chạy lại, Claude Code gửi `stop_hook_active` bằng `true`, và tài liệu khuyên script thoát sớm trong trường hợp đó. Đoạn dưới đây là script:

```bash
#!/usr/bin/env bash
# .claude/hooks/stop-check.sh — không cho dừng khi make check còn trượt, nhưng chỉ chặn một lần
INPUT=$(cat)
if [ "$(echo "$INPUT" | jq -r '.stop_hook_active')" = "true" ]; then
  exit 0
fi
cd "$CLAUDE_PROJECT_DIR" || exit 0

# Chỉ chạy khi có file mã đã đổi so với commit gần nhất
if [ -z "$(git status --porcelain -- packages apps tools content schemas)" ]; then
  exit 0
fi
if ! OUT=$(make check 2>&1); then
  echo "make check còn trượt. Sửa, hoặc báo cho Owner vì sao chưa sửa được." >&2
  echo "$OUT" | tail -n 40 >&2
  exit 2
fi
exit 0
```

Với script này, một phép kiểm trượt chặn việc dừng một lần. Nếu lần thứ hai vẫn trượt, phiên được phép dừng, và CI vẫn chặn việc merge. Hook là lời nhắc sớm; CI mới là cánh cửa.

Bảng 8 nêu chế độ quyền nên dùng ở từng giai đoạn. Cách đọc: đi từ trên xuống là đi từ chặt tới lỏng.

**Bảng 8 – Chế độ quyền theo giai đoạn**

| Chế độ | Dùng khi | Ghi chú |
|---|---|---|
| `plan` | Mở đầu mỗi work package | Claude Code đọc và lập kế hoạch, không sửa file nguồn |
| `default`, nhãn Manual | Các work package của R0; mọi việc chạm `deploy/` và `.claude/` | Hỏi trước mỗi lệnh chưa có luật allow |
| `acceptEdits` | Khi luật allow và ba hook đã chạy ổn | Tự nhận sửa file trong thư mục làm việc |
| `auto` | Sau cổng G0, khi sandbox, hook và CI đã chạy ổn | Một classifier duyệt thay người; luật deny và ask vẫn có hiệu lực |
| `bypassPermissions` | Không dùng trong dự án này | — |

Theo Bảng 8, mức tự chủ tăng dần theo mức tin vào phép kiểm. R0 là lúc xây phép kiểm, nên R0 chạy ở chế độ Manual.

### 3.7 Skill và subagent

Skill đóng gói một quy trình lặp lại; subagent chạy một việc trong ngữ cảnh riêng và trả về bản tóm tắt. Bảng 9 nêu sáu skill. Cách đọc: cột "Gọi" là lệnh Anh gõ; mọi skill có `disable-model-invocation: true`, tức chỉ chạy khi Anh gọi.

**Bảng 9 – Sáu skill của dự án**

| Skill | Gọi | Việc | Dùng từ |
|---|---|---|---|
| `work-package` | `/work-package R0-08` | Đi trọn một work package: đọc plan, tóm tắt SAD, lập kế hoạch, làm, kiểm, mở pull request | R0 |
| `add-adapter` | `/add-adapter s1ap` | Thêm một protocol adapter: kiểm field trên bản pin, viết bảng ánh xạ ở `content/adapters`, viết test thành phần | R0 |
| `author-variant` | `/author-variant 4g/3a` | Soạn YAML của một biến thể từ phiếu ở D.3 hoặc D.4; mở clause trong kho spec và điền `verification.yaml`; validate; build; soạn signature | R0 |
| `golden-trace` | `/golden-trace lab-4g-3a` | Nhập một trace lab vào bộ golden: kiểm phiếu bàn giao, chạy pipeline, tạo `expected/` cho người duyệt | R0 |
| `pin-upgrade` | `/pin-upgrade wireshark` | Đổi một bản pin theo quy trình hồi quy của B.6 | R1 |
| `release-check` | `/release-check R0` | Chạy tiêu chí nghiệm thu của một release, viết báo cáo nghiệm thu | R0 |

Theo Bảng 9, skill đầu tiên là skill dùng nhiều nhất. Đoạn dưới đây là nội dung của nó:

```markdown
---
name: work-package
description: Thực hiện một work package của IMP-PSIM-001 từ đầu tới pull request
disable-model-invocation: true
argument-hint: [mã-work-package]
---
Thực hiện work package $ARGUMENTS.

1. Đọc dòng của $ARGUMENTS trong docs/plans/STATUS.md và mục tương ứng trong docs/design/IMP-PSIM-001/. Tìm issue PSIM-<n> có mã này ở tiêu đề.
2. Giao subagent `sad-reader` đọc các chương SAD ở cột Nguồn. Nhận lại: hợp đồng, tên chuẩn, ràng buộc.
3. Lập kế hoạch: file sẽ tạo, port và use case, phép thử, lệnh kiểm. Dừng và chờ Owner duyệt.
4. Tạo nhánh `<type>/PSIM-<n>-<mô tả>`. Viết phép thử trước, rồi viết mã, theo khuôn tám bước của plan.
5. Chạy `make check` và lệnh kiểm của work package. Sửa cho tới khi đạt.
6. Giao subagent `plan-reviewer` soát diff. Chỉ sửa điểm ảnh hưởng tới đúng sai hoặc tới yêu cầu.
7. Commit theo Conventional Commits và mở pull request; footer có `Refs: PSIM-<n>`. Ghi đầu ra của lệnh kiểm vào một comment. Cập nhật STATUS.md.
8. Liệt kê điều SAD chưa nêu thành ADR ở trạng thái Proposed.
```

Bảng 10 nêu năm subagent. Cách đọc: cột "Vì sao tách" là lý do việc đó không nên chạy trong ngữ cảnh chính.

**Bảng 10 – Năm subagent của dự án**

| Subagent | Công cụ | Việc | Vì sao tách |
|---|---|---|---|
| `sad-reader` | Read, Grep, Glob | Đọc đúng chương của SAD, trả về bản tóm tắt có dẫn mục | SAD dài; ngữ cảnh chính chỉ cần phần tóm tắt |
| `field-verifier` | Bash, Read | Chạy `make field-check`; trả về field có, field thiếu, field có tên gần giống | Đầu ra dài; cần môi trường của bản pin |
| `plan-reviewer` | Read, Grep, Glob, Bash | Soát diff so với kế hoạch đã duyệt, luật import và tên chuẩn | Người chấm không nên là người làm |
| `privacy-reviewer` | Read, Grep, Bash | Quét đầu ra của pipeline và log, tìm định danh và giá trị key | Hai bất biến của G.3: riêng tư và key |
| `content-reviewer` | Read, Grep | Soát YAML của biến thể so với kho spec: clause, tên message, cờ `observable` | Soát sơ bộ trước khi Anh duyệt nội dung |

Theo Bảng 10, hai subagent cuối không thay người duyệt. Một subagent được giao tìm lỗi thường sẽ báo lỗi, kể cả khi bài làm đúng; vì vậy skill ở trên chỉ cho sửa điểm ảnh hưởng tới đúng sai. Đoạn dưới đây là file của `field-verifier`:

```markdown
---
name: field-verifier
description: Kiểm tên field và bảng giá trị của tshark trên bản Wireshark được pin. Dùng trước khi thêm hoặc sửa adapter.
tools: Bash, Read
model: sonnet
---
Bạn kiểm tên field của tshark cho dự án PSIM.
Chỉ chạy lệnh `make field-check ARGS="<giao thức>"`. Lệnh này chạy tools/field-check trong image worker.
Trả về ba danh sách: field có trên bản pin; field được yêu cầu nhưng không có; field có tên gần giống.
Không đề xuất tên field mà lệnh không in ra.
```

### 3.8 Vòng làm việc của một work package

Hình 4 vẽ một work package từ lúc giao việc tới lúc merge. Cách đọc: đi từ trên xuống; hai chỗ Anh quyết định là bước 5 và bước 13.

**Hình 4 – Vòng làm việc của một work package với Claude Code**

```mermaid
sequenceDiagram
  autonumber
  participant OW as Owner
  participant CC as Claude Code
  participant SA as Subagent
  participant RP as Repo và phép kiểm
  participant CI as CI
  OW->>CC: Gọi skill work-package, ở chế độ plan
  CC->>SA: sad-reader đọc chương nguồn của SAD
  SA-->>CC: Hợp đồng, tên chuẩn, ràng buộc
  CC-->>OW: Kế hoạch gồm file, port, phép thử, lệnh kiểm
  OW->>CC: Duyệt kế hoạch, hoặc sửa
  CC->>RP: Viết phép thử, rồi viết mã trên nhánh của issue
  RP-->>CC: Hook format file, make check trả kết quả
  CC->>SA: plan-reviewer soát diff
  SA-->>CC: Các điểm lệch về đúng sai
  CC->>RP: Commit và mở pull request kèm bằng chứng
  RP->>CI: Chạy các bước build và test
  CI-->>OW: Kết quả của pull request
  OW->>RP: Review rồi merge, hoặc trả lại
  OW->>CC: Chạy clear trước work package kế tiếp
```

Theo Hình 4, Claude Code không tự merge. Anh thấy hai thứ trước khi quyết định: kế hoạch ở bước 4, và pull request kèm đầu ra của lệnh kiểm ở bước 12. Xem bằng chứng nhanh hơn chạy lại phép kiểm.

### 3.9 Chạy song song và chạy không người trông

Từ R1, ba chuỗi việc chạy được cùng lúc, như Hình 8 sẽ nêu. Ba quy tắc cho việc đó:

- **Dùng git worktree cho mỗi chuỗi.** Cờ `--worktree` mở một phiên trong một worktree mới, nên sửa đổi của hai phiên không đè nhau.
- **Không chạy song song trong chuỗi bằng chứng.** Mỗi mắt xích dùng đầu ra của mắt xích trước.
- **Chạy không người trông chỉ sau cổng G0.** Dùng `claude -p` cùng `--permission-mode dontAsk` và `--allowedTools`, cho việc hàng loạt như sinh Spec Entry. Mỗi kết quả vẫn qua pull request.

Agent teams còn là tính năng thử nghiệm và tắt mặc định; plan không dựa vào nó.

### 3.10 Việc Claude Code không thay được

Năm việc sau vẫn là của người, và chúng nằm trên đường găng của dự án:

- Lấy trace và key, từ lab và từ mạng thật.
- Duyệt nội dung về mặt 3GPP: một scenario sai vẫn qua được mọi phép thử tự động. Theo D-5, một mình Anh làm việc này.
- Đối chiếu pháp lý về dữ liệu cá nhân, là điểm OW-01 của SAD.
- Chốt quyết định, theo propose-then-lock.
- Nghiệm thu release, và vận hành máy chủ có dữ liệu thật.

Tóm lại, cấu hình có ba tầng: chỉ dẫn ngắn nạp ở mọi phiên, kiến thức nạp theo nhu cầu, và luật do máy thực thi. Mục 4 dựng môi trường mà các lệnh kiểm chạy trên đó.

---

*Hết part 4 of 13. Part kế theo thứ tự đọc: `1_04_Moi_truong_phat_trien.md`.*
