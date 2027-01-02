# PSIM profile của bộ quy ước đặt tên và viết mã

## Document Control

| Field | Value |
|---|---|
| Document ID | NC-PSIM-001 |
| Document Class | Standard |
| Title | PSIM profile của bộ quy ước đặt tên và viết mã |
| Short Name | PSIM Profile |
| Version | 1.7 |
| Status | Approved |
| Date | 2027-01-02 |
| Classification | Public |
| Phase | — *(chưa xác định; dự án chưa có mô hình phase)* |
| Abstraction Level | — *(chưa xác định; dự án chưa có khung abstraction level)* |
| Owner | Platform Architect (Hoan) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan) |
| Writing Convention | Tiếng Việt câu đơn giản; giữ thuật ngữ kỹ thuật tiếng Anh |
| Naming Convention | NC-CUDP-002 v1.1 |
| Revision Method | patch-don't-rewrite |
| Review Cadence | Ở mỗi cổng G0, G1, G2, hoặc khi một quy ước gốc có bản mới |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-12-25 | Author Agent (Claude) | Bản nháp đầu: giá trị của PSIM cho năm Naming Convention và hai Coding Convention, theo mười ba điểm QD-1 đến QD-13 | PLAN-PSIM-001 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | Phê duyệt lần đầu. Quy tắc và giá trị không đổi so với bản 0.1; chỉ các câu nói về trạng thái duyệt được sửa | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-28 | Author Agent (Claude) | Thêm job `test-unit-web` vào Bảng 8; Appendix A ghi chỗ ghim phiên bản công cụ | ADR-PSIM-006 | Platform Architect (Hoan) |
| 1.2 | 2026-12-28 | Author Agent (Claude) | Licence của `tools/nas-decipher` là GPL-2.0-only | ADR-PSIM-003 | Platform Architect (Hoan) |
| 1.3 | 2026-12-30 | Author Agent (Claude) | Bảng 9: thêm binary `psim-keycloak` | ADR-PSIM-016 | Platform Architect (Hoan) |
| 1.4 | 2026-12-31 | Author Agent (Claude) | Mục 5: thêm pipeline `pull-request` và năm job vào Hình 4 và Bảng 8 | ADR-PSIM-070 | Platform Architect (Hoan) |
| 1.5 | 2026-12-31 | Author Agent (Claude) | Repo ở chế độ public, theo Apache-2.0: Bảng 1 (QD-1, QD-2), Bảng 3 và đoạn Licence ở §2 | ADR-PSIM-072 | Platform Architect (Hoan) |
| 1.6 | 2026-12-31 | Author Agent (Claude) | Classification là Public, vì repo ở chế độ public; nội dung không đổi | Quyết định CL-1 của SAD-PSIM-001, mở rộng cho tài liệu này | Platform Architect (Hoan) |
| 1.7 | 2027-01-02 | Author Agent (Claude) | Bảng 8: thêm job `test-e2e-viewer` | ADR-PSIM-070 bản 1.2 | Platform Architect (Hoan) |

---

## Giới thiệu

Bộ Naming Convention được viết cho dự án CUDP. Mỗi quy ước có phần quy tắc chung và một cột giá trị cho từng dự án. Tài liệu này điền cột của PSIM. Nó cũng nói chỗ nào PSIM không theo được quy ước, và chỉ tới bản ghi ngoại lệ của chỗ đó. Người viết mã đọc tài liệu này trước, rồi mới mở quy ước gốc khi cần chi tiết.

**Cách làm.** Mọi giá trị đến từ một trong ba nguồn. Nguồn thứ nhất là mười ba đề xuất QD-1 đến QD-13 trong PLAN-PSIM-001, Bảng 2; Owner đã duyệt chúng ngày 2026-12-25. Nguồn thứ hai là SAD-PSIM-001 và IMP-PSIM-001 bản 1.0. Nguồn thứ ba là lựa chọn của người soạn, ở chỗ hai nguồn đầu chưa nói. Mỗi giá trị của nguồn thứ ba được nêu ở Bảng 11.

**Trạng thái.** Tài liệu là Approved. Owner đã duyệt mười ba điểm QD và sáu lựa chọn ở Bảng 11. Một thay đổi sau này cần một bản mới của tài liệu.

---

## 1. Phạm vi và thứ tự ưu tiên

**Ngữ cảnh.** Một người mới vào dự án thấy bảy tài liệu quy ước, SAD, IMP và tài liệu này. Mục này cho họ biết tài liệu nào thắng khi hai tài liệu nói khác nhau.

PSIM là mã của dự án "4G EPS and 5GS Procedures Visualizer". Đây là tên đầy đủ mà NC-CUDP-002 yêu cầu mỗi dự án tự ghi. Trong PSIM, mã loại `IMP` có nghĩa là kế hoạch implement, và Document Class của nó là Plan.

Hình 1 vẽ thứ tự ưu tiên. Mũi tên đi từ tài liệu thắng tới tài liệu đứng sau nó.

```mermaid
flowchart TB
    EXC["Bản ghi ngoại lệ đã duyệt - docs/exceptions"] --> PRO["PSIM profile - tài liệu này"]
    PRO --> NC["Naming Convention - NC-CUDP-002, 003, 006, 008, 009"]
    NC --> CC["Coding Convention - chung và Python"]
```

**Hình 1 - Thứ tự ưu tiên của các quy ước trong PSIM**

Hình 1 cho thấy một ngoại lệ chỉ thắng khi nó có bản ghi đã duyệt. Quy tắc bảo mật ở mức Mandatory của Coding Convention nằm ngoài hình này: không bản ghi nào được bỏ chúng.

Bảng 1 nối mười ba điểm đã duyệt với chỗ chúng nằm. Cột cuối ghi bản ghi ngoại lệ, nếu PSIM không theo quy ước.

**Bảng 1 - Mười ba điểm QD và chỗ thực hiện**

| Mã | Giá trị của PSIM | Mục | Ngoại lệ |
|---|---|---|---|
| QD-1 | Repo public trên GitHub | §2 | EXC-002 |
| QD-2 | Repo theo Apache-2.0; GPL chỉ áp dụng cho `tools/nas-decipher` | §2 | — |
| QD-3 | Python 3.14; thêm 3.15 vào CI khi thư viện theo kịp | §4 | — |
| QD-4 | Giữ tên repo và cây thư mục; `tests/` thành `test/` | §2 | EXC-003, EXC-004, EXC-005 |
| QD-5 | Commit `uv.lock`; gói phát hành có thêm `pylock.toml` | §4 | EXC-006 |
| QD-6 | GitHub Issues, viết là `PSIM-<n>` | §2 | — |
| QD-7 | Branch, commit và tag theo NC-CUDP-009 | §2 | EXC-009 |
| QD-8 | GitHub Actions, bốn pipeline | §5 | EXC-012 |
| QD-9 | Đổi tên mười ba port; use case có đuôi `UseCase` | §3 | — |
| QD-10 | Docker Compose và biến `PSIM_*`; phần còn lại theo NC-CUDP-008 | §6 | EXC-007, EXC-008 |
| QD-11 | Mức rủi ro Exposed | §7 | — |
| QD-12 | Tài liệu mới theo NC-CUDP-002 | §2 | EXC-010 |
| QD-13 | TypeScript strict, ESLint, Prettier | Appendix A | — |

Bảng 1 cho thấy mỗi điểm đã có một giá trị hoặc một bản ghi. EXC-011 không có trong bảng, vì nó không đến từ điểm QD nào: tài khoản GitHub cá nhân không có nhóm người dùng, nên file `CODEOWNERS` chưa viết được.

**Tổng kết §1.** Tài liệu này đứng trên quy ước chung và đứng dưới bản ghi ngoại lệ (Hình 1). Mười ba điểm đã duyệt đều có chỗ (Bảng 1). Mục 2 đi vào phần đầu tiên: repo, branch và tài liệu.

---

## 2. Repo, branch, commit và tài liệu

**Ngữ cảnh.** Mục này điền các tham số của NC-CUDP-009 và NC-CUDP-002. Đây là những tên khó đổi nhất, vì mọi commit đều mang chúng.

Bảng 2 là cột PSIM của Bảng 4 trong NC-CUDP-009 Part 1. Nó trả lời điểm mở OD-SCM-17 cho dự án này.

**Bảng 2 - Tham số của NC-CUDP-009 cho PSIM**

| Tham số | Giá trị của PSIM |
|---|---|
| Project token | `psim` |
| Key của issue tracker | `PSIM`; số là số của GitHub issue |
| Monorepo | `4gs-5gs-procedure-visualizer` (EXC-003) |
| Repository bên thứ ba | Không có. Mã nguồn Wireshark được tải lúc build và kiểm bằng mã băm |
| Category của component | `CORE`, `LIB`, `APP`, `TOOL`, `DATA` |
| Header dùng chung | Không áp dụng; PSIM không có mã C của riêng mình |
| Nền tảng Git | GitHub, repo public |
| Tổ chức trên nền tảng | `github.com/hoannd` |

Bảng 2 cho thấy PSIM khác CUDP ở nền tảng và ở category. Danh sách component nằm trong `docs/register/component_register.yaml`; tài liệu này không chép lại nó.

Bảng 3 nêu dạng tên dùng hằng ngày, kèm ví dụ. Cột "Kiểm bằng" cho biết máy hay người kiểm.

**Bảng 3 - Tên branch, commit và tag của PSIM**

| Thứ | Dạng | Ví dụ | Kiểm bằng |
|---|---|---|---|
| Branch ngắn | `<type>/PSIM-<n>-<mô tả>`; mô tả 2 đến 6 từ; tên tối đa 60 ký tự | `feat/PSIM-15-add-trace-ingest` | `lint-branch-name` |
| Branch cập nhật golden | `test/PSIM-<n>-update-golden-<tên>` | `test/PSIM-17-update-golden-attach` | `lint-branch-name`, hook `protect-paths` |
| Release branch | `release/<major>.<minor>` | `release/0.1` | `lint-branch-name` |
| Tiêu đề commit | Conventional Commits, tiếng Anh, tối đa 72 ký tự, chỉ ký tự ASCII | `feat(core-intake): add trace ingest` | `lint-commit-msg` |
| Footer | `Refs: PSIM-<n>` luôn có; `Driver: <ID>` khi thực hiện một quyết định | `Refs: PSIM-15` | `lint-commit-msg` |
| Tag | `v<x.y.z>` và `v<x.y.z>-rc.<n>` trên `release/<x.y>` | `v0.1.0-rc.1` | Review |

Bảng 3 cho thấy mã của step, như `R0-07`, không nằm trong branch hay commit. Nó nằm ở tiêu đề của issue. Một step dài hơn hai ngày có một issue và nhiều pull request.

Mọi pull request được merge bằng squash merge. Vì vậy tiêu đề và mô tả của pull request trở thành commit trên `main`. Trong PSIM, Owner merge một pull request nghĩa là Owner duyệt nội dung của nó. Lý do: pull request do Claude mở mang tên tài khoản của Owner, và GitHub không cho một người bấm Approve cho pull request của chính mình.

Hình 2 vẽ cây thư mục cấp cao sau khi áp dụng profile.

```mermaid
flowchart LR
    ROOT["gốc repo"] --> SRC["Mã sản phẩm"]
    ROOT --> DAT["Nội dung và lược đồ"]
    ROOT --> OPS["Vận hành và kiểm thử"]
    ROOT --> DOC["docs"]
    SRC --> S1["apps, packages, tools"]
    DAT --> D1["content, schemas"]
    OPS --> O1["deploy, lab, test"]
    DOC --> C1["architecture - SAD-PSIM-001, ADR"]
    DOC --> C2["design - IMP-PSIM-001"]
    DOC --> C3["plans, standards, register, changes"]
    DOC --> C4["exceptions, guides"]
```

**Hình 2 - Cây thư mục cấp cao của repo PSIM**

Hình 2 khác SAD 1.0 ở hai chỗ. Thư mục `tests/` đổi thành `test/`. Bên trong `docs/`, tên thư mục theo NC-CUDP-002, nên `docs/sad/`, `docs/plan/`, `docs/adr/` và `docs/runbooks/` không còn. Bảng 4 cho biết thứ gì đi đâu.

**Bảng 4 - Chỗ của từng loại tài liệu**

| Tài liệu | Chỗ mới | Ghi chú |
|---|---|---|
| SAD-PSIM-001 | `docs/architecture/SAD-PSIM-001/` | Giữ tên file cũ tới lần sửa lớn kế tiếp |
| IMP-PSIM-001 | `docs/design/IMP-PSIM-001/` | Như trên |
| ADR | `docs/architecture/ADR-PSIM-<nnn>_<Subject>_v<M>_<m>.md` | Trạng thái Proposed cho tới khi Owner duyệt |
| Plan và `STATUS.md` | `docs/plans/` | `STATUS.md` là bảng trạng thái, không phải tài liệu có Document ID |
| Runbook | `docs/guides/GUIDE-PSIM-<nnn>_<Subject>_v<M>_<m>.md` | Mã loại `GUIDE` |
| Báo cáo review | `docs/changes/` | REV-PSIM-001 giữ ID cũ, đánh dấu `legacy` |
| Bản ghi ngoại lệ | `docs/exceptions/EXC-<nnn>_<Subject>.md` | EXC-010 |
| Ba Register | `docs/register/` | `document`, `component`, `abbreviation` |

Bảng 4 cho thấy mỗi loại chỉ có một chỗ. Một tài liệu mới bắt đầu bằng một dòng trong Document Register, rồi mới có file.

**Licence.** Mã và tài liệu của repo theo Apache License 2.0, theo ADR-PSIM-072. File `NOTICE` nêu bốn phần ngoại lệ. Một phần là `tools/nas-decipher`: nó theo GPL-2.0-only, theo ADR-PSIM-003, và có file `LICENSE` riêng. Không chép mã GPL hoặc AGPL vào phần theo Apache-2.0. Khi thêm mã của bên thứ ba vào repo, thêm nó vào `NOTICE`.

**Tổng kết §2.** PSIM theo NC-CUDP-009 ở mọi tên hằng ngày (Bảng 3), và giữ tên repo cùng cây thư mục đã duyệt (Hình 2). Tài liệu mới có chỗ rõ ràng (Bảng 4). Mục 3 đi vào tên trong mã.

---

## 3. Tên trong kiến trúc

**Ngữ cảnh.** NC-CUDP-003 đặt một mẫu tên cho port, adapter và use case. SAD 1.0 dùng tên khác, như `TraceVault`. Mục này là bảng đổi tên. Step R0-05 viết mã theo bảng này.

Bảng 5 đổi tên mười ba port của SAD, Bảng B4-2. Tên mới là `For`, cộng động từ dạng V-ing, cộng danh từ. Danh từ ở số nhiều khi port làm việc với nhiều thứ.

**Bảng 5 - Tên mới của mười ba port**

| Tên trong SAD 1.0 | Tên port | Module | Adapter mặc định |
|---|---|---|---|
| `TraceVault` | `ForStoringTraces` | `for_storing_traces` | `FilesystemTracesAdapter` |
| `KeyStore` | `ForStoringKeys` | `for_storing_keys` | `FilesystemKeysAdapter` |
| `ArtifactStore` | `ForStoringArtifacts` | `for_storing_artifacts` | `FilesystemArtifactsAdapter` |
| `IndexDecoder` | `ForDecodingMessageRecords` | `for_decoding_message_records` | `TsharkMessageRecordsAdapter` |
| `DetailDecoder` | `ForDecodingMessageDetails` | `for_decoding_message_details` | `SharkdMessageDetailsAdapter` |
| `NasDecipher` | `ForDecipheringNASMessages` | `for_deciphering_nas_messages` | `SubprocessNASMessagesAdapter` |
| `MessageIndex` | `ForIndexingMessages` | `for_indexing_messages` | `DuckDBMessagesAdapter` |
| `CatalogRepository` | `ForStoringCatalogEntries` | `for_storing_catalog_entries` | `PostgresCatalogEntriesAdapter` |
| `ContentRepository` | `ForRetrievingContent` | `for_retrieving_content` | `FilesystemContentAdapter` |
| `JobQueue` | `ForQueueingJobs` | `for_queueing_jobs` | `ProcrastinateJobsAdapter` |
| `IdentityProvider` | `ForValidatingIdentities` | `for_validating_identities` | `OIDCIdentitiesAdapter` |
| `EventPublisher` | `ForPublishingEvents` | `for_publishing_events` | `PostgresEventsAdapter` |
| `Clock` | `ForReadingTime` | `for_reading_time` | `SystemTimeAdapter` |

Bảng 5 cho thấy tên công nghệ chỉ có ở cột adapter. Vì vậy `psim_core` vẫn không biết công nghệ nào, đúng với Bảng B4-3 của SAD. Tên của khái niệm không đổi: Trace Vault, Key Store và Message Index vẫn là tên của kho dữ liệu trong tài liệu. Chỉ tên của port trong mã đổi.

Hình 3 vẽ một ví dụ đầy đủ, từ use case tới công cụ.

```mermaid
flowchart LR
    UC["RunDetailPassUseCase"] -->|"gọi"| P["ForDecodingMessageDetails"]
    A["SharkdMessageDetailsAdapter"] -->|"làm đúng theo"| P
    F["FakeMessageDetailsAdapter - trong test"] -->|"làm đúng theo"| P
    A --> S["sharkd"]
```

**Hình 3 - Use case, port và adapter của Detail pass**

Hình 3 cho thấy use case chỉ biết port. Test thay adapter thật bằng một adapter `Fake`. Bảng 6 ghi mẫu cho các phần tử còn lại.

**Bảng 6 - Mẫu tên của các phần tử khác**

| Phần tử | Mẫu | Ví dụ |
|---|---|---|
| Use case | `<Verb><Noun>UseCase`, một method `execute` | `RunDetailPassUseCase`, đổi từ `RunDetailPass` |
| Module của use case | `usecases/<verb>_<noun>_use_case.py` | `usecases/run_detail_pass_use_case.py` |
| Module của port | `ports/<tên port>.py`, trong context sở hữu port | `psim_core/decoding/ports/for_decoding_message_details.py` |
| Test double | `Mock`, `Stub` hoặc `Fake`, cộng danh từ của port, cộng `Adapter` | `FakeTracesAdapter`, `FakeTimeAdapter` |
| Method của port lưu trữ | `store`, `retrieve`, `remove`, `exists` | Không dùng `save`, `load`, `put` |
| Entity | Danh từ của Bảng A3-1 trong SAD | `ProcedureInstance` |
| Exception | Đuôi `Error`, một lớp gốc `PsimError` | `TraceFormatError` |
| Từ viết tắt trong class | Viết hoa toàn bộ, theo Abbreviation Register | `NASMessage`, `IMSIFilter` |
| Log, metric, config | Token của component | `psim_core_decode_...` |

Bảng 6 cho thấy phần lớn mẫu đến thẳng từ NC-CUDP-003 và NC-CUDP-006. Chỗ riêng của PSIM là lớp gốc `PsimError` và các token của component.

**Tổng kết §3.** Mười ba port có tên mới (Bảng 5), và một ví dụ cho thấy chúng ghép với nhau thế nào (Hình 3). SAD mục B.4.2 được sửa theo ở bản 1.1. Mục 4 nói về Python.

---

## 4. Python

**Ngữ cảnh.** NC-CUDP-006 chỉ cho Python nằm trong tool và test, vì sản phẩm CUDP viết bằng C. PSIM thì viết sản phẩm bằng Python. Mục này nói phần nào của quy ước vẫn dùng.

Bảng 7 ghi các giá trị của PSIM.

**Bảng 7 - Giá trị Python của PSIM**

| Tham số | Giá trị | Nguồn |
|---|---|---|
| Bản Python tối thiểu | `>=3.14` | QD-3 |
| Bản Python trong CI | 3.14; thêm 3.15 khi pycrate và CryptoMobile chạy được trên đó | QD-3 |
| Package | `psim_core`, `psim_adapters`, `psim_cli`, `psim_api`, `psim_worker` | SAD Bảng B4-3 |
| Cấu hình | Một `pyproject.toml` ở gốc cho ruff, mypy và pytest; mỗi thành viên workspace có một file nhỏ của mình | IMP Bảng 4 |
| Lockfile | `uv.lock`; xuất `pylock.toml` vào gói phát hành | QD-5, EXC-006 |
| Lệnh `psim` | `[project.scripts]` trong `packages/psim_cli` | EXC-005 |
| Format và lint | `ruff`, dòng tối đa 80 ký tự, bộ luật của template Python | Python Coding Convention |
| Kiểu | `mypy` ở chế độ strict | Python Coding Convention |
| Test | `test_given_<...>_when_<...>_then_<...>`; file `test_`, `it_`, `e2e_`, `bench_`; mỗi package có thư mục `test/` | NC-CUDP-006 |
| Cập nhật golden | Option `--update` | NC-CUDP-006 |

Bảng 7 cho thấy chỉ hai dòng cần ngoại lệ. Mọi quy tắc về tên module, class, hàm và test vẫn áp dụng cho mã sản phẩm.

**Tổng kết §4.** PSIM dùng Python 3.14 và giữ gần hết NC-CUDP-006 (Bảng 7). Phần TypeScript nằm ở Appendix A. Mục 5 nói máy kiểm các quy tắc này lúc nào.

---

## 5. CI

**Ngữ cảnh.** IMP mục 6 có tám bước CI nhưng chưa chọn hệ CI. NC-CUDP-009 có bốn pipeline và bảy stage. Mục này ghép hai bên lại và đặt tên cho từng job.

Hình 4 vẽ năm pipeline và thời điểm chúng chạy.

```mermaid
flowchart LR
    PR["Commit mới của pull request, hoặc push vào main"] --> CI["ci - lint, build, test, scan"]
    D["Pull request mở, hoặc đổi tiêu đề hay mô tả"] --> PU["pull-request - lint-commit-msg"]
    N["Mỗi đêm"] --> NI["nightly - test đầy đủ, scan"]
    T["Tag trên release branch"] --> RE["release - build, test, package, publish"]
    H["Người bấm"] --> MA["manual - deploy lên staging"]
```

**Hình 4 - Năm pipeline của PSIM**

Hình 4 cho thấy `prod` không có pipeline nào. Máy `prod` không có Internet, nên người vận hành cài bằng tay theo runbook. Bảng 8 đặt tên cho các job.

**Bảng 8 - Job của CI**

| Stage | Job | Bước của IMP | Có từ step |
|---|---|---|---|
| `lint` | `lint-branch-name`, `lint-commit-msg` | Mới | PRE-03 |
| `lint` | `lint-changed-paths` | Mới | ADR-PSIM-070 |
| `lint` | `lint-format`, `lint-names`, `lint-types`, `lint-imports` | 1 | R0-01 |
| `build` | `build-psim-api`, `build-psim-worker`, `build-psim-proxy` | 3 | R0-02, R0-16 |
| `build` | `build-runtime-wireshark` | 3 | ADR-PSIM-070 |
| `test` | `test-unit`, `test-unit-tools` | 2 | R0-01; PRE-03 cho tool |
| `test` | `test-unit-web` | 2 | R0-12 |
| `test` | `test-integration` | 4 | R0-08 |
| `test` | `test-golden` | 5 | R0-09 |
| `test` | `test-content` | 6 | R0-10a |
| `test` | `test-integration-database` | 4 | R0-05 |
| `test` | `test-e2e` | 7 | R0-16 |
| `test` | `test-e2e-viewer` | 7 | ADR-PSIM-070 |
| `test` | `test-staging`, `test-all-jobs` | 7 | ADR-PSIM-070 |
| `scan` | `scan-secrets` | Mới | PRE-03 |
| `scan` | `scan-deps`, `scan-sast` | Mới | R0-01 |
| `package` | `package-tarball` | 8 | Cuối R0 |
| `publish` | `publish-artifacts`, `publish-images` | 8 | Cuối R0 |
| `deploy` | `deploy-staging` | Mới | R0-16 |

Bảng 8 cho thấy mọi bước cũ còn đủ. Pipeline `nightly` chạy mọi job của `ci`. Mười hai tên việc `types`, `imports`, `content`, `golden`, `secrets`, `unit-tools`, `unit-web`, `changed-paths`, `runtime-wireshark`, `staging`, `e2e-viewer` và `all-jobs` chưa có trong danh sách của NC-CUDP-009; EXC-012 ghi điều đó. Các action của bên ngoài được ghim bằng SHA của commit, không bằng tag.

**Tổng kết §5.** Có năm pipeline (Hình 4) và mỗi job có một step tạo ra nó (Bảng 8). Mục 6 nói về nơi các image chạy.

---

## 6. Triển khai

**Ngữ cảnh.** NC-CUDP-008 viết cho Kubernetes. PSIM chạy bằng Docker Compose trên một máy chủ, theo ràng buộc X-5 của SAD. Mục này giữ lại phần không phụ thuộc Kubernetes.

Bảng 9 là cột PSIM của Bảng 4 trong NC-CUDP-008 Part 1. Nó trả lời điểm mở OD-DEP-16 cho dự án này.

**Bảng 9 - Tham số của NC-CUDP-008 cho PSIM**

| Tham số | Giá trị của PSIM |
|---|---|
| Project token | `psim` |
| Org token, org domain, region | Chưa cần. Chúng chỉ dùng cho tên cluster và label của Kubernetes |
| Profile của binary | Không có; tên binary là `psim-<unit>` |
| Binary | `psim`, `psim-api`, `psim-worker`, `psim-proxy`, `psim-keycloak`; từ R3 thêm `psim-agent` |
| Environment | `dev`, `test`, `staging`, `prod` |
| Registry | `ghcr.io/hoannd`; đường dẫn là `ghcr.io/hoannd/psim/<binary>` |
| Base image | `ghcr.io/hoannd/psim/base/runtime-wireshark` |

Bảng 9 cho thấy tên `production` và tên image `wireshark-base` của IMP 1.0 không còn. Tên mới là `prod` và `runtime-wireshark`. Registry chỉ cần có trước step R0-16; trước đó image nằm trên máy phát triển và trong CI.

Bảng 10 nêu quy tắc nào của NC-CUDP-008 được dùng. Cột cuối nói lý do khi không dùng.

**Bảng 10 - Phần của NC-CUDP-008 mà PSIM dùng**

| Chủ đề | PSIM dùng? | Chi tiết |
|---|---|---|
| Tên và tag image | Có | Tag là version không có `v`; không đẩy `latest` |
| Digest | Có | `staging` và `prod` gọi image bằng `<tag>@sha256:<digest>` |
| Thư mục build image | Có | `deploy/images/<binary>/Dockerfile`, `deploy/images/base/runtime-wireshark/Dockerfile` |
| Đuôi file YAML | Có | `.yaml` |
| File Compose | Riêng | `deploy/compose/compose.yaml`, `compose.dev.yaml`, `compose.keycloak.yaml` |
| Helm, namespace, label, Service | Không | EXC-007: một máy chủ, không có Kubernetes |
| Tham số vận hành qua file | Một phần | EXC-008: giữ biến `PSIM_*`; secret luôn là file |

Bảng 10 cho thấy một image build cho PSIM vẫn theo đúng quy ước. Nếu sau này PSIM chuyển lên Kubernetes, chỉ phần Compose phải viết lại.

**Tổng kết §6.** PSIM giữ Compose, và nhận mọi quy tắc về image và environment (Bảng 9, Bảng 10). Mục 7 nói mức bảo vệ mà mã cần.

---

## 7. Mức rủi ro

**Ngữ cảnh.** Common Coding Convention §9 yêu cầu mỗi dự án khai một mức rủi ro. Mức này quyết định lượng bằng chứng mà mỗi thay đổi phải có.

PSIM ở mức **Exposed**. Hai lý do: sản phẩm đọc file trace từ bên ngoài, và trace thật chứa định danh của thuê bao. PSIM không ở mức Critical, vì nó chỉ đọc và giải thích trace; lỗi của nó không làm dừng mạng nào.

Mức Exposed thêm năm việc so với mức Basic:

- **Quét thư viện và mã.** Job `scan-deps` và `scan-sast`, từ step R0-01.
- **Test mọi trường hợp lỗi.** Mỗi exception của một hàm công khai có một test.
- **Fuzz cho parser.** Thư viện `hypothesis` cho mọi mã đọc dữ liệu từ ngoài: đọc PCAP, đọc đầu ra của tshark và sharkd, đọc YAML.
- **Test quyền.** Mỗi API có test cho người có quyền và người không có quyền, từ R1.
- **Soát bảo mật ở biên.** Pull request chạm mã đọc dữ liệu từ ngoài, mã giữ key hoặc mã phân quyền có thêm một lần soát bảo mật.

Ngoại lệ ở mức này cần người phụ trách dự án duyệt. Danh sách lỗi bảo mật còn mở đi kèm mỗi bản phát hành.

**Tổng kết §7.** Mức Exposed đến từ dữ liệu, không đến từ độ lớn của dự án. Nó thêm năm việc, và việc đầu tiên bắt đầu ở R0-01.

---

## 8. Lựa chọn thêm đã được duyệt

**Ngữ cảnh.** Mười ba điểm QD đã được duyệt về hướng. Khi viết chi tiết, tôi phải chọn thêm vài giá trị. Mục này gom chúng lại để người đọc biết giá trị nào không đến từ mười ba điểm QD.

Bảng 11 liệt kê các lựa chọn đó. Owner đã duyệt cả bảng.

**Bảng 11 - Lựa chọn mới của tài liệu này**

| Mã | Lựa chọn | Lý do | Đổi sau này có khó không |
|---|---|---|---|
| PF-1 | Tên của mười hai port còn lại ở Bảng 5 (`ForStoringTraces` đã có trong QD-9) | Ghép từ trách nhiệm ghi ở SAD Bảng B4-2 | Dễ trước R0-05; sau đó phải sửa mã |
| PF-2 | Mã component trong Component Register, như `CORE-INTAKE` | Chín context, `model`, và mỗi app, tool, loại nội dung có một mã | Khó sau R0-01, vì commit dùng chúng làm scope |
| PF-3 | Image `wireshark-base` thành `runtime-wireshark` | Quy tắc tên của base image | Dễ trước R0-02 |
| PF-4 | Registry `ghcr.io/hoannd` | Đi kèm GitHub, không cần máy chủ riêng | Dễ trước R0-16 |
| PF-5 | ADR ở `docs/architecture/`, runbook ở `docs/guides/` | Cây thư mục của NC-CUDP-002 | Dễ |
| PF-6 | Merge là duyệt | GitHub không cho tự bấm Approve | Dễ; đổi khi có người review thứ hai |

Bảng 11 cho thấy chỉ PF-1 và PF-2 đáng đọc kỹ, vì chúng khó đổi sau khi có mã.

**Tổng kết §8.** Sáu lựa chọn đã được chốt. SAD và IMP bản 1.1 dùng đúng các tên này.

---

## Appendix A. Quy ước TypeScript

**Ngữ cảnh.** Bộ quy ước chưa có tài liệu cho TypeScript, mà `apps/web` viết bằng React và TypeScript. Phụ lục này đủ dùng cho R0. Nó áp dụng mười lăm quy tắc chung của Common Coding Convention vào ngôn ngữ này.

Bảng 12 nêu các quy tắc và cách kiểm chúng.

**Bảng 12 - Quy tắc TypeScript của PSIM**

| Mã | Quy tắc | Kiểm bằng |
|---|---|---|
| TS-1 | Bật `strict`, `noUncheckedIndexedAccess` và `exactOptionalPropertyTypes` | `tsc --noEmit` |
| TS-2 | Không dùng `any`; dữ liệu chưa biết kiểu là `unknown` | ESLint, bộ `strict-type-checked` của `typescript-eslint` |
| TS-3 | Prettier quyết định mọi khoảng trắng và dấu ngoặc | `prettier --check` |
| TS-4 | Component và type viết `PascalCase`; hàm và biến viết `camelCase`; hook bắt đầu bằng `use` | ESLint |
| TS-5 | File của component mang tên component, như `SequenceDiagram.tsx`; file khác viết `kebab-case` | Review |
| TS-6 | Type của dữ liệu sinh từ `schemas/`; không viết tay lại | CI sinh lại và so |
| TS-7 | Trường JSON giữ `snake_case` như trong lược đồ | Lược đồ |
| TS-8 | Mỗi `Promise` được chờ hoặc được xử lý lỗi | ESLint `no-floating-promises` |
| TS-9 | `switch` trên union có nhánh cuối báo lỗi | ESLint `switch-exhaustiveness-check` |
| TS-10 | Không dùng `dangerouslySetInnerHTML`, `eval` hay `innerHTML` với dữ liệu từ trace | ESLint, review |
| TS-11 | Không ghi định danh thuê bao vào console | ESLint `no-console`, review |
| TS-12 | Test đơn vị bằng Vitest, test đầu cuối bằng Playwright | CI |

Bảng 12 cho thấy mọi quy tắc trừ TS-5 có máy kiểm. TS-10 là quy tắc bảo mật, nên không có ngoại lệ: nội dung của một trace do người ngoài tạo ra được, và nó hiện thẳng trên trang.

Bản của từng công cụ được ghim trong `apps/web/package.json` và `package-lock.json`. TypeScript ở dòng 6.0, cho tới khi `typescript-eslint` nhận bản 7 (ADR-PSIM-006, điểm W-5).

**Tổng kết Appendix A.** TypeScript trong PSIM theo cùng tinh thần với Python: kiểu chặt, công cụ quyết định cách trình bày, và dữ liệu từ ngoài không bao giờ thành mã.
