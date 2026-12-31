# Kế hoạch implement PSIM theo giai đoạn và step

## Document Control

| Field | Value |
|---|---|
| Document ID | PLAN-PSIM-001 *(provisional - pending owner approval)* |
| Document Class | Plan |
| Title | Kế hoạch implement PSIM theo giai đoạn và step |
| Short Name | PLAN-STEP |
| Version | 0.2 |
| Status | Draft |
| Date | 2026-12-31 |
| Classification | Public |
| Phase | — *(dự án chưa có mô hình phase)* |
| Abstraction Level | — *(không áp dụng; tài liệu kế hoạch)* |
| Owner | Platform Architect (Hoan) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan) |
| Writing Convention | Tiếng Việt câu đơn giản; giữ thuật ngữ kỹ thuật tiếng Anh |
| Naming Convention | NC-CUDP-002 v1.1 |
| Revision Method | patch-don't-rewrite |
| Parent Document | IMP-PSIM-001 |
| Parent Version | 1.0 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-12-25 | Author Agent (Claude) | Bản nháp đầu: bảy giai đoạn, 87 step, mười ba chỗ lệch với bộ quy ước | Owner instruction 2026-12-25 | — |
| 0.2 | 2026-12-31 | Author Agent (Claude) | Classification là Public, vì repo ở chế độ public; nội dung không đổi | Quyết định CL-1 của SAD-PSIM-001, mở rộng cho tài liệu này | — |

---

## 0. Cách tổ chức tài liệu

Tài liệu này trả lời đúng hai câu hỏi của Owner: dự án có những giai đoạn nào, và mỗi giai đoạn có những step nào, với input và output của từng cái. Người đọc tra theo mục, không cần đọc từ đầu tới cuối.

**Mục lục**

- [1. Tóm tắt](#1-tóm-tắt)
- [2. Bảy giai đoạn: input, output và cổng](#2-bảy-giai-đoạn-input-output-và-cổng)
- [3. Quy ước mới và các chỗ lệch](#3-quy-ước-mới-và-các-chỗ-lệch)
- [4. Cách làm một step](#4-cách-làm-một-step)
- [5. Giai đoạn 0: Chuẩn bị](#5-giai-đoạn-0-chuẩn-bị)
- [6. Giai đoạn 1: R0, bộ khung đi được](#6-giai-đoạn-1-r0-bộ-khung-đi-được)
- [7. Giai đoạn 2: R1, story P1 có bằng chứng](#7-giai-đoạn-2-r1-story-p1-có-bằng-chứng)
- [8. Giai đoạn 3: R2, đủ 53 biến thể, Studio và AI](#8-giai-đoạn-3-r2-đủ-53-biến-thể-studio-và-ai)
- [9. Giai đoạn 4 đến 6: live và Extension Pack](#9-giai-đoạn-4-đến-6-live-và-extension-pack)
- [10. Quyết định và đầu vào mà Owner giữ](#10-quyết-định-và-đầu-vào-mà-owner-giữ)
- [11. Việc làm ngay](#11-việc-làm-ngay)
- [Phụ lục A. Đối chiếu WBS với step](#phụ-lục-a-đối-chiếu-wbs-với-step)
- [Phụ lục B. Nguồn và phép kiểm](#phụ-lục-b-nguồn-và-phép-kiểm)

**Ba từ dễ nhầm.** "Giai đoạn" (viết tắt GĐ) là một chặng của dự án, và là "stage" trong câu hỏi của Owner. "Stage S1 đến S9" là chín bước xử lý của pipeline trong sản phẩm. "Step" là một việc giao được, có mã riêng, như `R0-07`.

**Nội dung nào đã duyệt.** Owner đã duyệt SAD-PSIM-001 và IMP-PSIM-001 ngày 2026-12-25. Hai tài liệu được đóng dấu bản 1.0 cùng ngày. Release, hạng mục WBS, work package của R0, cổng duyệt và tiêu chí nghiệm thu trong plan này chép từ hai tài liệu đó, nên đã chốt. Năm thứ sau là mới, và là **Đề xuất - chờ duyệt**:

- Giai đoạn 0 và mười step `PRE`.
- Cột "Input" và cột "Output" của mọi step.
- Mã step và phụ thuộc của R1 đến R5, ở những chỗ IMP chưa nêu.
- Mười ba cách xử lý ở Bảng 2.
- Document ID `PLAN-PSIM-001`.

**Tổng kết §0.** Phần khung đã được duyệt; phần chi tiết của step là đề xuất. Mục 1 tóm tắt cả hai.

---

## 1. Tóm tắt

Mục này cho người chỉ có vài phút. Nó nêu kết quả, việc cần Owner quyết, và rủi ro lớn nhất.

Dự án có **bảy giai đoạn và 87 step**. Giai đoạn 0 chuẩn bị repo, quy ước, spec và lab. Giai đoạn 1 đến 6 là sáu release R0 đến R5 của SAD. Ba cổng G0, G1, G2 đứng sau R0, R1, R2; ở mỗi cổng, Owner quyết định có đi tiếp hay không.

Ba điều cần biết trước khi bắt đầu:

1. **Repo có thể lộ tài liệu nội bộ.** Lần kiểm của project ngày 2026-12-25 ghi rằng repo đang public, với file `LICENSE` GPL-3.0. SAD và IMP mang mức Internal. Câu hỏi bản quyền 3GPP, là PD-02, cũng chưa đóng. Chưa nên commit tài liệu trước khi Owner chọn ở QD-1.
2. **Bộ quy ước mới lệch với SAD và IMP ở mười ba chỗ.** Bảng 2 nêu cách xử lý từng chỗ. Phần lớn chỉ đổi tên, và rẻ nhất khi làm trước step R0-01.
3. **Đường găng của R1 và R2 là trace, key và việc duyệt nội dung.** Mã không phải là điểm nghẽn. Vì vậy bốn việc của Owner ở Giai đoạn 0 nên bắt đầu trong ngày đầu: kho spec, lab, yêu cầu trace, và đối chiếu pháp lý.

**Tổng kết §1.** Việc đầu tiên là chọn chế độ của repo và duyệt Bảng 2. Mục 2 vẽ toàn bộ đường đi.

---

## 2. Bảy giai đoạn: input, output và cổng

Mục này trả lời câu hỏi thứ nhất: có những giai đoạn nào, và mỗi giai đoạn nhận gì, giao gì. Output của một giai đoạn là input của giai đoạn sau, nên bảng ở đây cũng là hợp đồng giữa các giai đoạn.

Hình 1 vẽ thứ tự. Cách đọc: khối chữ nhật là giai đoạn; hình thoi là cổng mà Owner quyết định.

```mermaid
flowchart LR
  A["GĐ0<br/>Chuẩn bị"]
  B["GĐ1 - R0<br/>Bộ khung đi được"]
  G0{"Cổng G0"}
  C["GĐ2 - R1<br/>Story P1 có bằng chứng"]
  G1{"Cổng G1"}
  D["GĐ3 - R2<br/>53 biến thể, Studio, AI"]
  G2{"Cổng G2"}
  E["GĐ4 - R3<br/>Live, n26, nsa"]
  F["GĐ5 - R4<br/>roaming, slicing, non3gpp"]
  H["GĐ6 - R5<br/>ims, charging"]
  A --> B
  B --> G0
  G0 -->|"đạt"| C
  G0 -->|"chưa đạt"| B
  C --> G1
  G1 --> D
  D --> G2
  G2 --> E
  G2 --> F
  G2 --> H
```

**Hình 1 - Bảy giai đoạn và ba cổng**

Hình 1 cho thấy bốn giai đoạn đầu đi tuần tự. Ba giai đoạn cuối đổi chỗ được cho nhau sau G2, theo quyết định PD-20.

Bảng 1 nêu hợp đồng của từng giai đoạn. Cách đọc: cột "Input" là thứ phải có trước khi bắt đầu; cột "Output" là thứ được giao và kiểm được; cột cuối ghi số step và khối lượng theo SAD.

**Bảng 1 - Input và output của bảy giai đoạn**

| Giai đoạn | Input | Output | Xong khi | Step; tháng công |
|---|---|---|---|---|
| **GĐ0 Chuẩn bị** | SAD 1.0, IMP 1.0; bộ quy ước NC và Coding Convention; repo GitHub mới tạo | Repo có luật bảo vệ và issue; PSIM profile; SAD và IMP 1.1 khớp quy ước; máy phát triển; kho spec; lab chạy được; bốn yêu cầu gửi ra ngoài | Step R0-01 bắt đầu được mà không phải hỏi thêm | 10 step; ngoài WBS |
| **GĐ1 - R0** | Output của GĐ0 | Bản `0.1.0` ở staging; hai Evidence Pack của biến thể 3a, cho 4G và 5GS; popup ba tab; báo cáo chín số đo; work package của R1 | Tiêu chí R0 của Bảng G3-8 đạt; Owner qua cổng G0 | 19 step; 13,5 |
| **GĐ2 - R1** | Quyết định G0; work package của R1; trace lab P1; OW-01, OW-02, OW-07, OW-09 | Bản `0.2.0` ở production; 23 biến thể P1 đã duyệt, có pack `pseudonymized`; Home, popup, Studio tối thiểu; gói mang đi; sao lưu hằng ngày; số đo độ chính xác đầu tiên | Tiêu chí R1 đạt; Owner qua cổng G1 | 25 step; 37,1 |
| **GĐ3 - R2** | Quyết định G1; key NAS và key log; trace P2, P3 và trace lỗi; AI client | Bản `1.0.0`; đủ 53 biến thể; NAS có key; Studio sáu bước; Deviation Report; `psim mcp`; lõi sẵn cho Extension Pack | Tiêu chí R2 đạt; Owner qua cổng G2 | 15 step; 25,6 |
| **GĐ4 - R3** | Story của `n26` và `nsa` đã duyệt; lab có cả EPC và 5GC | Bản `1.1.0`; live capture; hai pack; 7 biến thể | 95 phần trăm message live hiện trong mục tiêu; hai pack đạt mười hai tiêu chí của Bảng F1-6 | 7 step; 9,6 |
| **GĐ5 - R4** | Story của ba pack đã duyệt; key của IPsec; trace của ba miền | Bản `1.2.0`; pack `roaming`, `slicing`, `non3gpp`; 16 biến thể | Ba pack đạt Bảng F1-6; IKEv2 và ESP giải mã được với key đã khai | 6 step; 7,5 |
| **GĐ6 - R5** | Story của hai pack đã duyệt; trace có SIP và giao diện charging; OW-11 | Bản `1.3.0`; pack `ims`, `charging`; 18 biến thể | Hai pack đạt Bảng F1-6 | 5 step; 7,3 |

Bảng 1 cho thấy mỗi giai đoạn kết thúc bằng một thứ chạy được, không phải bằng một tài liệu. GĐ0 là ngoại lệ duy nhất, vì nó tạo điều kiện chứ không tạo sản phẩm.

Hình 2 so khối lượng của sáu release. Cách đọc: con số là tháng công của SAD Bảng G4-5, có sai số cộng trừ một nửa.

```mermaid
pie showData
  title Khối lượng theo giai đoạn, tính bằng tháng công
  "GĐ1 - R0" : 13.5
  "GĐ2 - R1" : 37.1
  "GĐ3 - R2" : 25.6
  "GĐ4 - R3" : 9.6
  "GĐ5 - R4" : 7.5
  "GĐ6 - R5" : 7.3
```

**Hình 2 - Khối lượng theo giai đoạn**

Hình 2 cho thấy R1 chiếm hơn một phần ba. Các con số này giả định một nhóm người làm; IMP không đổi chúng sang tốc độ của Claude Code, vì chưa có số đo. R0 sẽ cho số đo đó, và cổng G0 dùng nó để lập lịch cho R1.

**Tổng kết §2.** Bảy giai đoạn, ba cổng, sáu bản phát hành. Trước khi vào từng step, Mục 3 xử lý bộ quy ước mới, vì nó đổi tên của nhiều thứ mà các step tạo ra.

---

## 3. Quy ước mới và các chỗ lệch

Owner đã tải lên hai bộ quy ước sau khi SAD và IMP 0.2 được viết: Coding Convention (chung và Python, v0.1, Draft) và năm tài liệu Naming Convention đã Approved. Mục này nêu chỗ chúng khác với SAD và IMP, và cách xử lý. Nếu bỏ qua, step R0-01 sẽ tạo ra một repo sai tên ngay từ đầu.

**Cách làm.** Tôi đọc các phần quy tắc của bảy tài liệu, rồi so với SAD 1.0 và IMP 1.0 theo từng chủ đề. Bộ Naming Convention được viết cho dự án CUDP; cột PSIM của nó chỉ là ví dụ, và đang chờ người phụ trách PSIM điền, ở điểm OD-SCM-17 và OD-DEP-16. Vì vậy cách xử lý chung là viết một **PSIM profile**: áp dụng quy ước ở mọi chỗ làm được, và ghi ngoại lệ có lý do ở chỗ không làm được.

Bảng 2 liệt kê mười ba chỗ lệch. Cách đọc: cột "Đề xuất" là giá trị plan này đang dùng; dòng có dấu ● đổi điều Owner đã duyệt, hoặc khó đảo lại sau này, nên cần đọc kỹ.

**Bảng 2 - Mười ba chỗ lệch giữa quy ước và SAD, IMP**

| Mã | Quy ước nói | SAD, IMP 1.0 nói | Đề xuất - chờ duyệt |
|---|---|---|---|
| QD-1 ● Chế độ repo | GitHub cho dự án open source; GitLab riêng cho dự án private (OD-SCM-35) | Không nêu. Tài liệu mang mức Internal | Chuyển repo sang **private** cho tới khi PD-02 và OW-03 đóng. Ghi ngoại lệ với OD-SCM-35. Lưu ý: với tài khoản GitHub Free, repo private không khoá được nhánh `main`; cần GitHub Pro |
| QD-2 ● Licence của repo | Không nêu | Chỉ `tools/nas-decipher` là GPL (B.6.4) | Đặt GPL trong `tools/nas-decipher`; licence của phần còn lại do Owner quyết cùng OW-03. Tôi không phải luật sư |
| QD-3 ● Bản Python | Dùng một trong hai bản mới nhất, là 3.14 và 3.15; test trên bản cũ nhất và mới nhất | 3.13 | **3.14**. Bản 3.13 chỉ còn nhận vá bảo mật. Đã chạy thử ngày 2026-12-25: pycrate 0.8.1 và CryptoMobile chạy trên 3.14.6, và CryptoMobile cho đúng một vector thử EEA2 của TS 33.401. Trên bản thử 3.15.0b4, phần mã hoá chưa nạp được. Thêm 3.15 vào CI khi thư viện theo kịp |
| QD-4 ● Tên repo và cây thư mục | Repo tên `psim`; cấp cao chỉ có `src test tools yang deploy docs subprojects`; Python chỉ ở `tools/` và `test/` | Repo `4gs-5gs-procedure-visualizer`; `apps/ packages/ content/ schemas/ lab/ tests/`, theo B.4.3 và D-1 | Giữ tên repo và cây thư mục đã duyệt, ghi ngoại lệ. Lý do: PSIM là sản phẩm Python và TypeScript, còn cây kia dành cho mã C. Riêng `tests/` đổi thành `test/` |
| QD-5 Lockfile | NC-PY: commit `pylock.toml`, cấm `uv.lock`. Coding Convention: `uv sync --locked`. Hai quy ước tự mâu thuẫn | `uv.lock` của uv workspace | Commit `uv.lock`, ghi ngoại lệ. Xuất thêm `pylock.toml` vào gói phát hành |
| QD-6 Mã issue | `<KEY>-<N>`; cấm `#123` | Không nêu | Dùng GitHub Issues. Issue số 12 được viết là `PSIM-12` trong branch và commit. Mã step như `R0-07` nằm ở tiêu đề issue |
| QD-7 Branch, commit, tag | `feat/PSIM-12-add-ingest`; Conventional Commits bằng tiếng Anh; squash merge; tag `v0.1.0` trên `release/0.1` | `wp/<mã>-<tên>`, `golden/`; tiêu đề commit tiếng Việt; tag trên `main` | Theo quy ước. Việc cập nhật golden dùng branch `test/PSIM-<n>-update-golden-<tên>`; hook `protect-paths` sửa theo. Step dài hơn hai ngày tách thành nhiều pull request |
| QD-8 CI | Bốn pipeline `ci`, `release`, `nightly`, `manual`; bảy stage; thêm quét thư viện, secret và mã | Tám bước, chưa chọn hệ CI | GitHub Actions; ánh xạ theo Bảng 3 |
| QD-9 ● Tên trong mã | Port là `For` cộng động từ dạng V-ing cộng danh từ; adapter ghi tên công nghệ; use case có đuôi `UseCase` | Mười ba port như `TraceVault`, `CatalogRepository`; use case như `RunDetailPass` | Theo quy ước. Ví dụ `TraceVault` thành `ForStoringTraces`. PSIM profile giữ bảng đổi tên của cả mười ba port; SAD B.4.2 sửa ở bản 1.1 |
| QD-10 Triển khai | Kubernetes và Helm; `deploy/images/<binary>/`; môi trường `dev test staging prod`; đuôi `.yaml`; tham số vận hành đi qua file | Docker Compose trên một máy chủ (X-5); `deploy/docker/`; `production`; biến `PSIM_*` | Giữ Compose và biến `PSIM_*`, ghi ngoại lệ. Nhận phần còn lại: tên và tag image, digest, thư mục `deploy/images/`, đuôi `.yaml`, tên `prod` |
| QD-11 Mức rủi ro của mã | Dự án tự khai Basic, Exposed hoặc Critical | Không nêu | Khai **Exposed**, vì sản phẩm đọc file từ ngoài và giữ dữ liệu cá nhân. Hệ quả: quét thư viện, thử fuzz cho parser, thử quyền, và một lần soát bảo mật cho mã ở biên |
| QD-12 Tài liệu | Tên file, caption và thư mục theo NC-CUDP-002; có Document Register | Kiểu cũ; `docs/sad/`, `docs/plan/` | Tài liệu mới theo ngay, như chính plan này. SAD và IMP giữ kiểu cũ cho tới lần sửa lớn kế tiếp. Thư mục: `docs/architecture/SAD-PSIM-001/`, `docs/design/IMP-PSIM-001/`, `docs/plans/` |
| QD-13 TypeScript | Chưa có quy ước nào | `apps/web` bằng React và TypeScript | Dùng chế độ strict, ESLint và Prettier. Viết một phụ lục ngắn trong PSIM profile trước step R0-12 |

Bảng 2 cho thấy hai loại dòng. Các dòng về tên, là QD-6 đến QD-10 và QD-12, chỉ tốn công sửa chữ khi làm trước R0-01, nhưng tốn công sửa mã nếu để sau. Năm dòng có dấu ● cần Owner xem riêng. Trong đó QD-1 gấp nhất, vì một lần push lên repo public không thu hồi được.

Bảng 3 đặt tám bước CI của IMP vào khung của NC-SCM. Cách đọc: mỗi dòng là một stage của quy ước; cột giữa là phần việc lấy từ IMP Bảng 18.

**Bảng 3 - Tám bước CI của IMP trong bốn pipeline của quy ước**

| Stage của quy ước | Việc | Pipeline |
|---|---|---|
| `lint` | Bước 1: format, lint, kiểu, luật import; thêm kiểm tên branch và commit | `ci` |
| `build` | Bước 3: image `wireshark-base`, worker, api, proxy | `ci`, `release` |
| `test` | Bước 2, 4, 5, 6, 7: đơn vị, thành phần, golden, nội dung, đầu cuối | `ci`; chạy đủ ở `nightly` |
| `scan` | Mới: quét thư viện, quét secret, phân tích tĩnh | `ci`, `nightly` |
| `package` | Bước 8: gói phát hành, SBOM, checksum | `release` |
| `publish` | Đẩy image và gói lên nơi lưu | `release` |
| `deploy` | Cài lên staging. Máy `prod` cài bằng tay theo runbook, vì nó không có Internet | `manual` |

Bảng 3 cho thấy tám bước cũ còn nguyên; điều mới là stage `scan`, đến từ mức Exposed ở QD-11.

**Tổng kết §3.** Không chỗ lệch nào đổi kiến trúc. Mười ba dòng của Bảng 2 thành PSIM profile ở step PRE-04. Mục 4 dùng các tên đã đổi.

---

## 4. Cách làm một step

Mục này nêu một step đi từ lúc giao tới lúc xong ra sao. Nó đứng trước các bảng step, vì các bảng đó chỉ ghi phần riêng của từng step, không lặp lại phần chung.

Hình 3 vẽ vòng làm việc. Cách đọc: đi từ trên xuống; Owner quyết định ở hai chỗ, là duyệt kế hoạch và merge.

```mermaid
sequenceDiagram
  autonumber
  participant OW as Owner
  participant IS as Issue trên GitHub
  participant CC as Claude Code
  participant RP as Repo và CI
  OW->>IS: Mở issue của step, ghi mã step và phép kiểm
  OW->>CC: Gọi skill work-package với mã step
  CC->>CC: Đọc input, đọc đúng chương của SAD
  CC-->>OW: Kế hoạch gồm file, phép thử, lệnh kiểm
  OW->>CC: Duyệt, hoặc sửa
  CC->>RP: Viết phép thử, rồi viết mã trên branch ngắn hạn
  CC->>RP: Mở pull request, kèm đầu ra của lệnh kiểm
  RP-->>OW: Kết quả CI
  OW->>RP: Review, rồi squash merge
  CC->>RP: Cập nhật STATUS.md
```

**Hình 3 - Vòng làm việc của một step**

Hình 3 giữ nguyên vòng của IMP Mục 3.8, và thêm issue ở đầu theo QD-6. Claude Code không tự merge.

Một step phần mềm được làm theo khuôn tám bước của IMP Hình 6: model, port, use case, adapter, lệnh CLI, golden, REST và job, giao diện. Một step chỉ được coi là xong khi năm điều sau đúng:

1. Phép kiểm ở cột "Xong khi" đạt, và đầu ra của lệnh nằm trong pull request.
2. `make check` đạt, và CI xanh.
3. `STATUS.md` ghi số phiên, thời gian thật và số lần làm lại.
4. Mọi điều SAD chưa nêu đã thành một ADR ở trạng thái Proposed.
5. Owner đã merge.

Năm điều này là điều kiện chung, nên các bảng ở Mục 5 đến Mục 9 không lặp lại chúng.

**Cách đọc các bảng step.** Mọi bảng có cùng sáu cột. Chữ trong ngoặc sau mã là người làm chính: **O** là Owner, **C** là Claude Code, **T** là Trace Custodian. Cột "Chờ" ghi step phải xong trước; dấu gạch nghĩa là bắt đầu được ngay khi giai đoạn mở.

**Tổng kết §4.** Mỗi step có một issue, một hay vài pull request, và một phép kiểm chạy được. Mục 5 bắt đầu với các step phải xong trước dòng mã đầu tiên.

---

## 5. Giai đoạn 0: Chuẩn bị

Giai đoạn này không có trong SAD. Tôi tách nó ra vì step R0-01 cần một repo có luật, một bộ tên đã chốt và một máy phát triển; và vì ba việc của Owner có thời gian chờ dài. Đọc xong mục này, Owner biết mình phải làm gì trong tuần đầu.

**Input của giai đoạn:** SAD 1.0, IMP 1.0, bộ quy ước, và repo GitHub đã tạo.
**Output của giai đoạn:** repo có luật bảo vệ, PSIM profile, SAD và IMP 1.1, máy phát triển, kho spec, lab, và bốn yêu cầu đã gửi.

Hình 4 vẽ phụ thuộc. Cách đọc: mũi tên nghĩa là "phải xong trước"; ô viền đứt là việc của Owner ở ngoài repo.

```mermaid
flowchart LR
  P01["PRE-01<br/>Quyền và chế độ repo"]
  P02["PRE-02<br/>Duyệt Bảng 2"]
  P03["PRE-03<br/>Luật của repo"]
  P04["PRE-04<br/>PSIM profile"]
  P05["PRE-05<br/>Commit tài liệu gốc"]
  P06["PRE-06<br/>SAD và IMP 1.1"]
  P07["PRE-07<br/>Máy phát triển"]:::ext
  P08["PRE-08<br/>Kho spec"]:::ext
  P09["PRE-09<br/>Lab"]:::ext
  P10["PRE-10<br/>Yêu cầu ra ngoài"]:::ext
  R01["R0-01"]
  R04["R0-04"]
  R10["R0-10b"]
  R1X["R1"]
  P01 --> P03
  P03 --> P04
  P02 --> P04
  P03 --> P05
  P04 --> P06
  P05 --> P06
  P06 --> R01
  P07 --> R01
  P09 --> R04
  P08 --> R10
  P10 --> R1X
  classDef ext stroke-dasharray: 5 5
```

**Hình 4 - Phụ thuộc của Giai đoạn 0**

Hình 4 cho thấy chỉ một chuỗi chặn R0-01: PRE-01, 03, 04, 06. Ba việc PRE-08, 09, 10 chạy song song và chặn các step muộn hơn.

Bảng 4 nêu mười step.

**Bảng 4 - Mười step của Giai đoạn 0**

| Mã | Step và việc chính | Input | Output | Xong khi | Chờ |
|---|---|---|---|---|---|
| PRE-01 (O) | Chọn chế độ của repo; cấp quyền ghi cho Claude GitHub App | QD-1, QD-2; repo hiện có | Repo ở chế độ đã chọn; quyền ghi | Một branch thử đẩy lên được, rồi xoá đi | — |
| PRE-02 (O) | Duyệt mười ba cách xử lý | Bảng 2 | Danh sách QD đã chốt | Mỗi mã QD có một câu trả lời | — |
| PRE-03 (C) | Cài luật của repo: khoá `main`, squash merge, tự xoá branch, nhãn, quét secret; tạo milestone và issue cho 19 step của R0 | Quyền từ PRE-01; quy tắc NC-SCM §4 và §9 | Repo có luật; 19 issue | Push thẳng vào `main` bị từ chối, hoặc có bản ghi ngoại lệ nếu gói GitHub không cho khoá; mỗi step của R0 có một issue | PRE-01 |
| PRE-04 (C) | Viết PSIM profile, ba Register, và bản ghi ngoại lệ | Danh sách QD; NC-SCM Bảng 4, NC-DEPLOY Bảng 4 | Tài liệu profile; `docs/register/` với file component, document, abbreviation; `docs/exceptions/EXC-nnn` | Mỗi dòng của Bảng 2 có một giá trị trong profile hoặc một bản ghi EXC; Owner merge | PRE-02, PRE-03 |
| PRE-05 (C) | Commit tài liệu gốc | SAD 1.0, IMP 1.0, plan này, báo cáo review | Các thư mục `docs/` của QD-12 | Số file và mã băm khớp gói zip bản 1.0 | PRE-03 |
| PRE-06 (C) | Vá SAD và IMP lên 1.1 theo profile: bản Python, `test/`, tên port, branch, CI, `CLAUDE.md` mẫu | Profile từ PRE-04; tài liệu ở PRE-05 | SAD 1.1, IMP 1.1 | Phép kiểm chéo giữa hai tài liệu đạt; Owner duyệt | PRE-04, PRE-05 |
| PRE-07 (O) | Dựng máy phát triển | IMP Mục 3.3 và Mục 4 | Ubuntu 24.04 hoặc WSL2, có Docker, Claude Code và sandbox | `claude doctor` đạt; Docker chạy được một image | — |
| PRE-08 (O) | Tạo kho spec ngoài repo | IMP Bảng 32; trang tải của 3GPP | `~/psim-specs/` với mười spec văn bản và file OpenAPI của TS 29.502; danh sách phiên bản và SHA-256 | Mở được mọi file; mỗi file có phiên bản và mã băm | — |
| PRE-09 (O) | Dựng lab 4G và lab 5GS | SAD Phụ lục Z.4; hạ tầng OW-08 | Open5GS, srsRAN 4G và UERANSIM chạy được; cấu hình lưu để đưa vào `lab/` | UE của mỗi lab đăng ký được và ping ra ngoài được | — |
| PRE-10 (O) | Gửi bốn yêu cầu có thời gian chờ dài | IMP Mục 9.5; SAD Bảng G5-4 | Yêu cầu trace thật (OW-04), đối chiếu pháp lý (OW-01), ý kiến về bản quyền (OW-03), hạ tầng (OW-07); mỗi yêu cầu có người nhận và ngày hẹn | Bốn yêu cầu đã gửi và được theo dõi bằng issue | — |

Bảng 4 cho thấy sáu step của Owner và bốn step của Claude Code. Phần của Claude Code chờ đúng hai thứ: quyền ghi vào repo, và câu trả lời cho Bảng 2.

**Tổng kết §5.** Khi PRE-06 và PRE-07 xong, R0-01 bắt đầu được. PRE-08 đến PRE-10 không chặn R0-01, nhưng mỗi ngày trễ ở đó dễ thành một ngày trễ ở R1.

---

## 6. Giai đoạn 1: R0, bộ khung đi được

R0 trả lời một câu hỏi: các giả định kỹ thuật có đúng không. Nó làm điều đó bằng một lát mỏng đi hết sản phẩm: một biến thể, là 3a, cho hai thế hệ, từ file PCAP tới popup. Mười chín step ở đây là mười chín work package mà Owner đã duyệt ở điểm I-16. Bảng 14 của IMP vẫn là bản gốc cho phép kiểm; plan này thêm input và output.

**Input của giai đoạn:** output của GĐ0.
**Output của giai đoạn:** bản `0.1.0` ở staging, hai Evidence Pack của 3a, popup ba tab, báo cáo chín số đo, và work package của R1.

Hình 5 cho thấy sản phẩm của step này thành đầu vào của step kia, dọc theo chín stage của pipeline. Cách đọc: tên trên mũi tên là thứ được chuyển giao.

```mermaid
flowchart LR
  T["R0-04<br/>Trace 3a"]
  A["R0-07<br/>S1 Ingest, S2 Probe"]
  B["R0-08<br/>Dissection engine"]
  C["R0-09<br/>Adapter, S4 Index, S8 Detail"]
  D["R0-10b<br/>Nội dung 3a"]
  E["R0-11<br/>S5, S6, S7, S9"]
  F["R0-14<br/>Popup ba tab"]
  K["R0-10a<br/>Công cụ DSL"]
  V["R0-12, R0-13<br/>Khung web, renderer"]
  T -->|"PCAPNG và phiếu"| A
  A -->|"merged.pcapng, báo cáo Probe"| B
  B -->|"field thô, cây field"| C
  C -->|"Message Index"| D
  K -->|"lược đồ, validate, build"| D
  D -->|"scenario, signature, Spec Entry"| E
  C -->|"Message Index, message detail"| E
  K -->|"scenario đã build"| V
  E -->|"Evidence Pack"| F
  V -->|"diagram"| F
```

**Hình 5 - Dòng sản phẩm giữa các step của R0**

Hình 5 cho thấy hai nhánh: nhánh bằng chứng ở trên, nhánh nội dung và giao diện ở dưới. Hai nhánh gặp nhau ở R0-10b và R0-14. Hình không vẽ stage S3 Decipher: ở R0 nó tạo Decode Manifest nhưng không phải mở khoá gì, vì trace lab 3a dùng chế độ bảo mật đơn giản của IMP Bảng 26.

### 6.1 Nền, công cụ và trace

Nhóm này dựng nơi làm việc và lấy dữ liệu thử. Bảng 5 nêu bảy step. Step R0-03 đáng chú ý nhất: nó kiểm lại mọi phát biểu về tshark trên đúng bản sẽ dùng.

**Bảng 5 - R0: nền, công cụ và trace**

| Mã | Step và việc chính | Input | Output | Xong khi | Chờ |
|---|---|---|---|---|---|
| R0-01 (C) | Khởi tạo repo | IMP Mục 2, Mục 3; PSIM profile | Cây thư mục, `Makefile`, `pyproject.toml`, lockfile, `.importlinter`, `CLAUDE.md`, `.claude/`, pipeline `ci`, `STATUS.md` | `make check` đạt; CI xanh; `STATUS.md` có đủ 19 dòng | PRE-06, PRE-07 |
| R0-02 (C) | Bản pin và image | Dockerfile của IMP Mục 6.1; mã nguồn Wireshark 4.6.11 và mã băm của nó | `versions.env`; image `wireshark-base` và `worker-dev`; `make doctor` | `make doctor` báo đúng bản 4.6.11 và đủ thư viện | R0-01 |
| R0-03 (C) | Kiểm lại field và hành vi trên bản pin; đóng OP-02, OP-03, OP-04 | Danh mục field Z.1; các câu "Đã kiểm" ở C.3, C.4; image R0-02 | Công cụ `field-check`; báo cáo field cho 4.6.11 và 5.0; bảng dissector theo bản spec; kết quả build CryptoMobile | Mỗi điểm lệch có một ADR; licence của CryptoMobile đã đọc | R0-02 |
| R0-04 (O) | Bắt trace 3a của 4G và 5GS | Lab từ PRE-09; công thức Z.4; image R0-02 | Hai trace PCAPNG, hai phiếu bàn giao, hai bảng kiểm do người đọc trace lập | tshark của bản pin đọc được; phiếu đủ trường | PRE-09, R0-02 |
| R0-05 (C) | Model và khung hexagonal | SAD B.4.2, B.5, Z.2 | Thực thể, port, kho file theo mã băm, lược đồ database, hàng đợi job; tám JSON Schema | Test đơn vị đạt; migration chạy trên database rỗng; schema nhận và từ chối đúng các ví dụ | R0-01 |
| R0-06 (C) | Khung pipeline | Model từ R0-05; SAD C.1 | Chín lệnh `psim`; `manifest.json`, `run.json`; khoá cache; phép thử tái lập | Chạy hai lần cho cùng đầu ra từng byte, trừ `run.json` | R0-05 |
| R0-17 (C) | Tạo trace lớn để đo | Trace lab từ R0-04 và các trace bắt thêm trong R0 | File khoảng 1 GB ngoài Git; script tạo ra nó; mã băm, số frame, tỉ lệ giao thức | Script chạy lại cho cùng mã băm | R0-04 |

Bảng 5 cho thấy R0-04 là step duy nhất ngoài tay Claude Code. Nếu lab chậm, chuỗi bằng chứng dừng ở R0-07, nhưng R0-05, 06, 10a, 12 và 13 vẫn đi tiếp được.

### 6.2 Pipeline và nội dung

Nhóm này biến trace thành bằng chứng. Bảng 6 nêu sáu step. Cách đọc: output của mỗi dòng gần như là input của dòng sau, nên nhóm này không chia cho hai phiên làm song song, trừ R0-10a.

**Bảng 6 - R0: pipeline và nội dung**

| Mã | Step và việc chính | Input | Output | Xong khi | Chờ |
|---|---|---|---|---|---|
| R0-07 (C) | S1 Ingest và S2 Probe, bản tối thiểu | Trace 3a; khung pipeline | `merged.pcapng`; bản ghi trace có `trace_id`; báo cáo Probe | Đưa file vào theo hai thứ tự cho cùng `trace_id`; Probe nêu đúng giao thức và cổng | R0-06, R0-04 |
| R0-08 (C) | Dissection engine: Index pass và Detail pass | `merged.pcapng`; image có tshark và sharkd | Field thô của tshark; cây field của sharkd; cách xử lý frame nhiều PDU | Số PDU và field khớp bảng kiểm của R0-04 | R0-07 |
| R0-09 (C) | Adapter của 3a, hai thế hệ | Field thô; báo cáo field từ R0-03 | Adapter ở `content/adapters/`; Message Index dạng Parquet; message detail; kết quả mong đợi của golden | Mọi message có đúng `msg_type`, hai node và giao diện; khớp golden ở mức 1 và 2 | R0-08, R0-03 |
| R0-10a (C) | Công cụ của DSL | Model; SAD D.1, D.5.6, Z.2 | Năm JSON Schema; `psim scenario validate`, `psim scenario build`, `psim spec build`; `make spec-check`; scenario 4g/3a đã build | Ví dụ 4g/3a đạt; mọi phép thử âm bị từ chối | R0-05 |
| R0-10b (C) | Nội dung của 3a, hai thế hệ | Công cụ R0-10a; Message Index; kho spec | Scenario, signature, Spec Entry viết tay; `verification.yaml` ghi clause đã mở | Mỗi bước có clause và khớp message thật; Owner duyệt nội dung | R0-10a, R0-09, PRE-08 |
| R0-11 (C) | S5, S6 cho một UE; bind, đóng pack, xuất bản tĩnh | Nội dung 3a; Message Index; message detail | UE Context, Procedure Instance, binding; hai Evidence Pack ở `/static/evidence/` | Mỗi bước của 3a mang một trạng thái binding | R0-10b |

Bảng 6 cho thấy R0-10b là nút thắt: nó chờ bốn thứ, trong đó có kho spec và lần duyệt đầu tiên của Owner về mặt 3GPP. Nó cũng là lần đo đầu tiên cho công biên soạn.

### 6.3 Giao diện, ứng dụng và nghiệm thu

Nhóm này cho người xem thấy kết quả, rồi đo và nghiệm thu. Bảng 7 nêu sáu step.

**Bảng 7 - R0: giao diện, ứng dụng và nghiệm thu**

| Mã | Step và việc chính | Input | Output | Xong khi | Chờ |
|---|---|---|---|---|---|
| R0-12 (C) | Khung frontend | Scenario đã build; `schemas/`; phụ lục TypeScript của QD-13 | `apps/web`: route, lớp dữ liệu, chế độ static, kiểu sinh từ schema | Mở được 4g/3a từ file tĩnh; Vitest đạt | R0-10a |
| R0-13 (C) | Renderer cơ bản | Khung web; bảng bước của handover ở D.3.7 | Renderer SVG: layout, mũi tên, trạng thái binding | Diagram 3a vẽ đúng; màn hình handover dài không chồng nhãn; test so ảnh đạt | R0-12 |
| R0-14 (C) | Popup ba tab | Renderer; Evidence Pack; Spec Entry | Popup có tab cây IE, tab hex, tab Spec | Bấm một message mở đủ ba tab, cho cả hai thế hệ; Playwright đạt | R0-13, R0-11 |
| R0-16 (C) | Khung ứng dụng và staging | Chín lệnh `psim`; các image | `apps/api`, `apps/worker`; hai file Compose; `make up`, `make e2e`; bản staging | Một job gửi qua REST được worker chạy xong; cùng bộ image chạy ở staging | R0-06, R0-02 |
| R0-15 (C) | Chín số đo và báo cáo nghiệm thu | Toàn bộ stack; file lớn từ R0-17; tiêu chí R0 của Bảng G3-8 | Báo cáo chín số đo; đề xuất về QR-02; bảng tiêu chí; bản `0.1.0-rc.1` | Mọi số đo có giá trị, hoặc ghi "chưa đo" kèm lý do | R0-14, R0-16, R0-17 |
| R0-18 (C) | Viết work package của R1 | Số đo từ R0-15; số phiên thật trong `STATUS.md`; Mục 7 của plan này | Bảng work package của R1 trong IMP | Mỗi dòng có một phép kiểm chạy được; Owner nhận cùng báo cáo G0 | R0-15 |

Bảng 7 cho thấy hai step cuối không tạo tính năng. Chúng biến những gì R0 học được thành kế hoạch cho R1, theo quyết định D-7.

**Cổng G0.** Owner nhận báo cáo từ R0-15 và bảng từ R0-18, rồi quyết định sáu việc:

- R0 đạt hay chưa. Khi đạt, bản `0.1.0` được gắn tag.
- QR-02 giữ hay sửa (PD-04).
- Wireshark giữ 4.6.11 hay sang 5.0 (D-4).
- Khoá riêng của Key Store, và mục tiêu sao lưu (PD-06, PD-12).
- Tiêu chí nghiệm thu của R1 (PD-11).
- Work package của R1.

**Tổng kết §6.** Làm một mình thì thứ tự là 01, 02, 03, 05, 06, 10a, 07, 08, 09, 12, 10b, 11, 13, 16, 14, 17, 15, 18, với R0-04 chạy song song. Kết quả của G0 mở Giai đoạn 2.

---

## 7. Giai đoạn 2: R1, story P1 có bằng chứng

R1 làm ra sản phẩm mà người học dùng được: đi hết story mười một case, với bằng chứng thật. Đây là giai đoạn lớn nhất, và là lần đầu hệ thống chạy ở production. Hai mươi lăm step dưới đây phủ đủ hai mươi hạng mục WBS của R1, cộng năm việc mà WBS không đánh mã.

**Input của giai đoạn:** các quyết định của G0; work package của R1; trace lab P1; bốn đầu vào OW-01, 02, 07, 09.
**Output của giai đoạn:** bản `0.2.0` ở production; 23 biến thể P1 đã duyệt và có pack; Home, popup và Studio tối thiểu; gói mang đi; báo cáo độ chính xác đầu tiên.

Các step ở đây ở mức hạng mục. Step R0-18 sẽ tách mỗi step thành các work package nhỏ hơn, dùng số đo của R0, và thêm chữ cái vào mã, ví dụ `R1-08a`.

Hình 6 vẽ ba chuỗi chạy song song. Cách đọc: mũi tên có nhãn là chỗ một chuỗi chờ chuỗi khác.

```mermaid
flowchart LR
  subgraph EV["Chuỗi bằng chứng"]
    S05["R1-05<br/>Ingest, Probe"] --> S06["R1-06<br/>NAS null"]
    S06 --> S07["R1-07<br/>TLS, HTTP/2"]
    S07 --> S08["R1-08<br/>Adapter"]
    S08 --> S10["R1-10<br/>Correlate"]
    S10 --> S11["R1-11<br/>Detect"]
    S11 --> S12["R1-12<br/>Bind"]
    S12 --> S13["R1-13<br/>Privacy filter"]
    S13 --> S14["R1-14<br/>Duyệt, xuất bản"]
  end
  subgraph CT["Chuỗi nội dung"]
    S15["R1-15<br/>Spec Catalog"] --> S16["R1-16<br/>23 biến thể"]
    S16 --> S17["R1-17<br/>Golden và nhãn"]
  end
  subgraph PR["Chuỗi nền tảng và trình bày"]
    S03["R1-03<br/>OIDC, vai, audit"] --> S18["R1-18 đến R1-21<br/>Renderer, popup, Home, Studio"]
    S03 --> S04["R1-04<br/>Sao lưu"]
  end
  S22["R1-22<br/>Hồi quy, bất biến"]
  S23["R1-23<br/>Cài production"]
  S24["R1-24<br/>Trace thật đầu tiên"]
  S25["R1-25<br/>Nghiệm thu"]
  S16 -->|"signature"| S11
  S17 -->|"nhãn"| S11
  S16 -->|"bước, matcher"| S12
  S03 -->|"vai, audit"| S14
  S14 --> S22
  S17 --> S22
  S18 --> S22
  S04 --> S23
  S13 --> S23
  S23 --> S24
  S22 --> S25
  S24 -.-> S25
```

**Hình 6 - Ba chuỗi việc của R1**

Hình 6 cho thấy chuỗi bằng chứng dài nhất và không chia được. Để dễ đọc, hình bỏ R1-01, R1-02 và R1-09; cột "Chờ" của các bảng dưới mới là danh sách đủ. Mũi tên đứt ở cuối nghĩa là R1 vẫn nghiệm thu được khi chưa có trace thật; khi đó pack dùng trace lab.

### 7.1 Khởi động, trace lab và nền tảng

Nhóm này mở đường cho ba chuỗi. Bảng 8 nêu bốn step.

**Bảng 8 - R1: khởi động, trace lab và nền tảng**

| Mã | Step và việc chính | Input | Output | Xong khi | Chờ |
|---|---|---|---|---|---|
| R1-01 (C) | Khởi động R1 | Quyết định G0; work package của R1 | Issue và milestone của R1; bản pin đã chọn; chế độ quyền mới của Claude Code | Golden của R0 vẫn đạt trên bản pin đã chọn | — |
| R1-02 (O) | Bắt trace lab đợt R1 | Lab; công thức ở IMP Bảng 27; PacketRusher | Trace của các biến thể P1 mà lab làm được; một trace SBI qua TLS kèm key log; kết quả thử PacketRusher | Mỗi trace có phiếu bàn giao; các dòng "chưa rõ" của IMP Bảng 23 có câu trả lời | — |
| R1-03 (C) | N3: đăng nhập OIDC, vai, audit cơ bản | IdP của tổ chức, hoặc Keycloak cho dev | Đăng nhập; hàm chính sách; audit log | Mỗi ô quyền có một phép thử được phép và một phép thử bị từ chối | R1-01 |
| R1-04 (C) | N6: sao lưu mức tối thiểu | Audit log; đích sao lưu (OW-07); mục tiêu PD-12 | `psim backup`, `psim restore`; biên bản sao lưu; cảnh báo sau 26 giờ | Một lần phục hồi trên máy trống đạt | R1-03 |

Bảng 8 cho thấy R1-02 nên bắt đầu trong ngày đầu của R1. Nếu lab không xuất được key log, step R1-07 dùng một trace tổng hợp giữa một client và một server TLS.

### 7.2 Chuỗi bằng chứng

Đây là đường găng phần mềm của R1. Bảng 9 nêu mười step. Hai step NAS và TLS đứng trước step adapter, theo điểm I-14: adapter chỉ viết được khi message đã đọc được.

**Bảng 9 - R1: chuỗi bằng chứng**

| Mã | Step và việc chính | Input | Output | Xong khi | Chờ |
|---|---|---|---|---|---|
| R1-05 (C) | E2: Ingest và Probe đầy đủ | Bản tối thiểu của R0-07; nhiều PCAP có đồng hồ lệch | Gộp nhiều file; chỉnh lệch đồng hồ; bản nháp Topology Map; tự nhận kiểu đầu vào | Hai kiểu đầu vào của Q6 được nhận đúng trên golden | R1-01 |
| R1-06 (C) | E8: NAS với EEA0 và NEA0 | Báo cáo Probe; trace dùng thuật toán null | Trace dẫn xuất ở S3; phần NAS của `decode-report.json` | Mọi NAS không mã hoá của golden đọc được; NAS mã hoá mang trạng thái CIPHERED | R1-05 |
| R1-07 (C) | E7: TLS với key log; HTTP/2 | Trace SBI qua TLS và key log từ R1-02 | SBI đã mở; cách xử lý HPACK thiếu và multipart | TLS 1.2 và 1.3 mở được; phần không mở được có mã lý do | R1-06, R1-02 |
| R1-08 (C) | E6: adapter còn lại của 4G và 5GS | Trace đọc được; danh mục Z.1 | Adapter cho mọi giao diện của P1; bảng operation của SBI | `make field-check` đạt; mọi message P1 có `msg_type` | R1-07 |
| R1-09 (C) | E4: trace lớn | Số đo của R0; quyết định PD-04 | Hai làn xử lý; chia dải frame | Message Index giống nhau khi đổi số dải; đạt QR-02 | R1-01 |
| R1-10 (C) | E9: Correlate | Message Index đủ giao diện | Identity graph; UE Context; UE Timeline; `correlation.json` | Không gộp sai UE nào; tỉ lệ tách dưới 5 phần trăm | R1-08 |
| R1-11 (C) | E10: Detect | UE Timeline; signature từ R1-16; nhãn từ R1-17 | Procedure Instance; điểm tin cậy; `detection.json` | Độ phủ P1 từ 95 phần trăm; đúng biến thể từ 90 phần trăm | R1-10, R1-16, R1-17 |
| R1-12 (C) | E12: Bind đầy đủ và static publish | Procedure Instance; scenario; message detail | Binding qua sáu pha; Evidence Pack và chỉ mục; gói mang đi | Binding loại `anchor` và `typed` đúng từ 99 phần trăm; gói mang đi mở được trên máy không mạng | R1-11 |
| R1-13 (C) | E13: privacy filter | Pack chưa lọc; danh mục định danh | Pack `pseudonymized` | Quét mọi file của pack, kể cả byte: không còn định danh nào | R1-12 |
| R1-14 (C) | E20: duyệt và xuất bản bởi một admin | Pack đã lọc; vai và audit từ R1-03 | Trạng thái duyệt; lệnh xuất bản; audit event có `self_approved` | Pack chưa duyệt không xuất bản được | R1-13, R1-03 |

Bảng 9 cho thấy ba con số chất lượng của R1 nằm ở R1-10, 11 và 12. Chúng đo được chỉ khi golden có nhãn, nên R1-17 là input thật sự của chuỗi này, không phải việc làm sau.

### 7.3 Nội dung và trình bày

Hai chuỗi này chạy song song với chuỗi bằng chứng, vì một scenario soạn và duyệt được khi chưa có trace. Bảng 10 nêu bảy step.

**Bảng 10 - R1: nội dung và trình bày**

| Mã | Step và việc chính | Input | Output | Xong khi | Chờ |
|---|---|---|---|---|---|
| R1-15 (C) | C2: bộ sinh Message Spec Catalog | Kho spec, thêm module ASN.1, OpenAPI và spec Diameter | Bốn bộ sinh; Spec Entry; phép ghép IE với field | Mọi message của P1 có Spec Entry; `make spec-check` đạt | R1-01 |
| R1-16 (C) | C3: soạn 23 biến thể P1 | Spec Catalog; phiếu ở D.3, D.4; bản đồ Home (PD-03); người biên soạn (OW-09) | Scenario, story, signature, `verification.yaml` | 23 biến thể ở trạng thái "Đã duyệt"; công thật được đo sau ba biến thể đầu | R1-15 |
| R1-17 (O) | C5: golden trace và nhãn của P1 | Trace từ R1-02; biến thể đã soạn | Golden trace có nhãn; kết quả mong đợi; pack bằng chứng | Mỗi biến thể có golden, hoặc mang trạng thái "xong, chờ trace" | R1-16, R1-02 |
| R1-18 (C) | P3: renderer đầy đủ | Renderer của R0 | Phase, bàn phím, so sánh hai thế hệ, xuất hình, tiếp cận | Đạt ngân sách hiệu năng của band E | R1-03 |
| R1-19 (C) | P5: popup đầy đủ | Popup của R0; trạng thái từ R1-06, R1-07 | Nhiều nguồn dữ liệu; "No packet"; CIPHERED; nhiều frame | Mỗi trạng thái có một phép thử Playwright | R1-18 |
| R1-20 (C) | P6: Home | Story và bản đồ từ R1-16; PD-03 | Bản đồ, story, công tắc 4G và 5GS | Từ Home mở được mọi biến thể P1 | R1-19 |
| R1-21 (C) | P7: Studio tối thiểu | API; vai từ R1-03 | Tải trace, chạy pipeline, chọn instance, xuất bản | Một trace lab đi từ tải lên tới xuất bản chỉ bằng giao diện | R1-20 |

Bảng 10 cho thấy R1-16 là việc của người hiểu 3GPP. Claude Code soạn nháp từ kho spec, nhưng Owner là người duyệt duy nhất, theo D-5. Trước khi duyệt từng biến thể, bảng bước ở D.3 và D.4 phải được so với TS 23.401 và TS 23.502; đó là phát hiện K-06 còn mở của SAD.

### 7.4 Kiểm, cài production và nghiệm thu

Nhóm này đưa R1 ra khỏi máy phát triển. Bảng 11 nêu bốn step. Thời điểm của R1-23 là đề xuất của tôi: sau privacy filter, để không có lúc nào production chứa trace thật mà chưa lọc được định danh.

**Bảng 11 - R1: kiểm, cài production và nghiệm thu**

| Mã | Step và việc chính | Input | Output | Xong khi | Chờ |
|---|---|---|---|---|---|
| R1-22 (C) | T2: hồi quy, bất biến, đầu cuối | Golden P1; toàn bộ pipeline và giao diện | Bộ hồi quy sáu mức; phép thử bất biến của Bảng G3-2; bộ đầu cuối | Mọi bất biến đạt | R1-04, R1-09, R1-14, R1-17, R1-21 |
| R1-23 (O) | Cài production lần đầu | Gói phát hành; máy chủ và IdP (OW-07); thời hạn giữ (OW-02) | Bản production theo mười hai bước của IMP Hình 11; sao lưu hằng ngày | Kiểm nhanh đạt; một lần phục hồi thử đạt | R1-04, R1-13 |
| R1-24 (T) | Nhận trace thật đầu tiên | Kết quả đối chiếu pháp lý (OW-01); trace thật (OW-04) | Trace trong Trace Vault; phần golden riêng ở on-prem; pack `pseudonymized` từ trace thật | Phép quét định danh đạt trên pack; trace không rời máy chủ | R1-14, R1-23 |
| R1-25 (C) | Nghiệm thu R1 và viết work package của R2 | Mọi output của R1; PD-01, PD-02, PD-13, OW-03 | Báo cáo nghiệm thu; số đo đầu tiên của Bảng G3-5; work package của R2; bản `0.2.0` | Tiêu chí R1 của Bảng G3-8 đạt; danh sách "chờ trace" được ghi rõ | R1-22, R1-23 |

Bảng 11 cho thấy ba điều kiện đứng trước trace thật: đối chiếu pháp lý, một lần phục hồi thử, và privacy filter. Cả ba phải đạt; thiếu một thì R1-24 dừng, còn R1-25 vẫn đi tiếp bằng trace lab.

**Cổng G1.** Owner xem công biên soạn thật và số đo độ chính xác đầu tiên, rồi quyết định: R1 đạt hay chưa; tiêu chí của R2 (PD-11); cách hiện kết cục lỗi (PD-05); và work package của R2. Key cho trace thật (OW-05) cần có ở đây.

**Tổng kết §7.** R1 có ba chuỗi song song, và gặp nhau ở Detect, Bind và R1-22. Sau R1, sản phẩm dùng được cho người học. Giai đoạn 3 làm cho nó dùng được cho người phân tích.

---

## 8. Giai đoạn 3: R2, đủ 53 biến thể, Studio và AI

R2 thêm bốn thứ mà người phân tích cần: NAS có key, kết cục lỗi, Studio đầy đủ, và lối vào cho AI. Nó cũng chuẩn bị lõi cho các Extension Pack. Phụ thuộc trong mỗi nhóm lấy từ IMP Bảng 16.

**Input của giai đoạn:** các quyết định của G1; key NAS và key log (OW-05); trace cho chỗ trống của lab (OW-06); AI client (OW-10).
**Output của giai đoạn:** bản `1.0.0`; 53 biến thể đã duyệt; Deviation Report; `psim mcp`; lõi đã tổng quát hoá.

Hình 7 vẽ các nhóm việc. Cách đọc: mỗi hàng là một nhóm chạy độc lập, và mọi nhóm dồn về nghiệm thu.

```mermaid
flowchart LR
  T["R2-01<br/>Trace và key"]
  K["R2-02<br/>Key Store, gia cố"] --> N["R2-03<br/>NAS có key"]
  T --> N
  T --> O["R2-04<br/>Outcome lỗi"]
  O --> V["R2-05<br/>Deviation engine"]
  V --> M["R2-06<br/>MCP server"]
  R["R2-07<br/>Review đầy đủ"] --> S["R2-08<br/>Studio đầy đủ"]
  K --> S
  S --> I["R2-09<br/>RRC_INACTIVE"]
  C["R2-10<br/>30 biến thể"] --> G["R2-11<br/>Golden P2, P3"]
  T --> G
  X["R2-12<br/>Tổng quát hoá lõi"]
  W["R2-13<br/>Giám sát, nâng cấp"]
  Q["R2-14<br/>Đo độ chính xác, quyền"]
  Z["R2-15<br/>Nghiệm thu 1.0.0"]
  N --> Q
  M --> Q
  I --> Q
  G --> Q
  X --> Z
  W --> Z
  Q --> Z
```

**Hình 7 - Các nhóm việc của R2**

Hình 7 cho thấy R2-01 nuôi ba nhóm cùng lúc. Trace và key đến chậm thì R2 chậm, dù mã xong sớm.

Bảng 12 nêu mười lăm step. Work package chi tiết của R2 được viết ở step R1-25.

**Bảng 12 - Mười lăm step của R2**

| Mã | Step và việc chính | Input | Output | Xong khi | Chờ |
|---|---|---|---|---|---|
| R2-01 (O) | Thu trace và key cho R2 | OW-05, OW-06; lab với NAS mã hoá | Trace NAS mã hoá kèm K và OPc của SIM thử; trace có reject và timeout; trace P2, P3; key log của trace thật | Mỗi trace có phiếu; chỗ còn thiếu được ghi tên | — |
| R2-02 (C) | N4: Key Store và gia cố | PD-06, PD-07; audit từ R1 | Key được mã hoá lai; chuỗi hash của audit; container gia cố; sao lưu đầy đủ | Quét log, manifest và pack: không có giá trị key nào | — |
| R2-03 (C) | E14: NAS có key | Key Store; trace và key từ R2-01 | `tools/nas-decipher` với ba mức key; trace dẫn xuất | Ba phép thử giải mã của mục G.3.2 đạt | R2-01, R2-02 |
| R2-04 (C) | E15: outcome và failure signature | Trace lỗi; quyết định PD-05 | Outcome cho mỗi instance; signature của reject và timeout | Đúng outcome từ 95 phần trăm | R2-01 |
| R2-05 (C) | E17: deviation engine | Scenario, binding, timeline, outcome | Deviation Report; phép so hai instance | Không báo sai lệch giả nào trên bộ đã dán nhãn | R2-04 |
| R2-06 (C) | A1: MCP server | Deviation Report; AI client (OW-10); PD-09, PD-10 | `psim mcp` với mười một tool; privacy gate; token | Các nhóm tự động của Bảng E7-10 đạt; có báo cáo đo với model thật | R2-05 |
| R2-07 (C) | E16: ghi đè, review, bind lại | Binding và pack của R1 | Ghi đè binding; danh sách kiểm; kế thừa khi bind lại | Đổi một scenario rồi bind lại: phần còn đúng được giữ | — |
| R2-08 (C) | P8: Studio đầy đủ | Review từ R2-07; Key Store từ R2-02 | Nhập key; binding editor; chú thích; trang audit | Đi hết sáu bước bằng giao diện | R2-07, R2-02 |
| R2-09 (C) | P9: RRC_INACTIVE | Đồ thị trạng thái ở D.2.5 | Trạng thái mới trên Home và trên diagram | Các biến thể có RRC_INACTIVE hiện đúng trạng thái | R2-08 |
| R2-10 (C) | C4: soạn 30 biến thể P2 và P3 | Biến thể P1; Spec Catalog; kho spec | 30 biến thể, kèm signature và clause | Đủ 53 biến thể "Đã duyệt"; 51 có signature | — |
| R2-11 (O) | C6: golden của P2, P3 và kết cục lỗi | Trace từ R2-01; biến thể từ R2-10 | Golden có nhãn; pack bằng chứng | Mỗi biến thể có golden, hoặc "xong, chờ trace" | R2-10, R2-01 |
| R2-12 (C) | E18: tổng quát hoá lõi | PD-14, PD-15; tám việc của Bảng F1-4 | Mã thế hệ và biến thể mở; sổ định danh, node, giao diện mở; bước dẫn xuất do pack khai | Một pack thử thêm được mà không sửa mã lõi | — |
| R2-13 (C) | N5: giám sát và nâng cấp | Bản production của R1 | Số đo, trang trạng thái, lệnh nâng cấp, phép kiểm nhất quán | Nâng cấp thử trên staging đạt, và lùi lại được | — |
| R2-14 (C) | T3: đo độ chính xác, thử Studio, thử quyền | Golden đủ; mọi tính năng của R2 | Báo cáo theo Bảng G3-5; ma trận quyền đã kiểm | Các mức được Owner duyệt | R2-03, R2-06, R2-09, R2-11 |
| R2-15 (C) | Nghiệm thu và nâng cấp production | Mọi output của R2 | Báo cáo nghiệm thu; bản `1.0.0`; hồ sơ story của bảy pack; work package của R3 | Tiêu chí R2 đạt; một lần phục hồi thử đạt | R2-12, R2-13, R2-14 |

Bảng 12 có một phụ thuộc mà IMP chưa ghi: Studio đầy đủ chờ Key Store, vì màn hình nhập key cần nơi giữ key.

**Cổng G2.** Owner duyệt story của từng pack (PD-16) và thứ tự của R3 đến R5 (PD-20). Pack nào chưa có story được duyệt thì chưa được soạn.

**Tổng kết §8.** Sau R2, sản phẩm lõi hoàn chỉnh ở bản `1.0.0`. Ba giai đoạn còn lại mở rộng nó.

---

## 9. Giai đoạn 4 đến 6: live và Extension Pack

Ba giai đoạn cuối có cùng một khuôn: lấy trace của miền mới, làm luật và adapter, soạn biến thể, rồi nghiệm thu. Vì vậy chúng nằm chung một mục. Chi tiết ở đây mỏng hơn có chủ ý: theo X-4, nội dung của mỗi pack chỉ chốt khi Owner duyệt story ở cổng G2.

**Input chung:** lõi đã tổng quát hoá từ R2-12; story đã duyệt; trace và key của miền.
**Output chung:** một bản phát hành nhỏ, và các Extension Pack cài được mà không sửa lõi.

Hình 8 vẽ khuôn chung. Cách đọc: đi từ trái sang phải; hình thoi là chỗ một pack có thể dừng lại.

```mermaid
flowchart LR
  A{"Story đã duyệt?"}
  B["Trace và key<br/>của miền"]
  C["Luật, adapter,<br/>node của pack"]
  D["Soạn biến thể<br/>và signature"]
  E["Golden, nhãn,<br/>bind thử"]
  F["Mười hai tiêu chí<br/>của Bảng F1-6"]
  G["Bản phát hành"]
  H["Pack chờ"]
  A -->|"có"| B
  A -->|"chưa"| H
  B --> C
  C --> D
  D --> E
  E --> F
  F --> G
```

**Hình 8 - Khuôn chung của một Extension Pack**

Hình 8 cho thấy một pack chưa có story không chặn pack khác. Đó là lý do ba giai đoạn này đổi chỗ được cho nhau.

Bảng 13 nêu mười tám step của ba giai đoạn.

**Bảng 13 - Mười tám step của R3, R4 và R5**

| Mã | Step và việc chính | Input | Output | Xong khi | Chờ |
|---|---|---|---|---|---|
| R3-01 (O) | Trace và lab cho R3 | Lab có cả EPC và 5GC, hoặc trace thật | Trace N26 và NSA; câu trả lời cho OP-12, OP-13 | Mỗi trace có phiếu | — |
| R3-02 (C) | E19: live capture | Pipeline theo lô; PD-19 | Capture Agent; pipeline tăng dần; kênh sự kiện | Đo được độ trễ từng chặng; phiên dừng thành một trace thường | — |
| R3-03 (C) | P10: màn hình Live | Kênh sự kiện từ R3-02 | Timeline live; scenario sáng dần | 95 phần trăm message hiện trong mục tiêu | R3-02 |
| R3-04 (C) | X1: pack `n26` | Lõi từ R2-12; story đã duyệt | Luật ánh xạ GUTI; dẫn xuất key qua hai hệ | Không gộp sai UE trên golden của pack | R3-01 |
| R3-05 (C) | X2: pack `nsa` | Lõi từ R2-12; story đã duyệt | Loại node mới; luật của NSA option 3x | Như trên | R3-01 |
| R3-06 (C) | X3: soạn 7 biến thể | Hai pack; kho spec | 7 biến thể, signature, golden | Đủ mười hai tiêu chí F1-6 | R3-04, R3-05 |
| R3-07 (C) | Nghiệm thu R3 | Output của R3 | Báo cáo; bản `1.1.0`; Capture Agent ở điểm bắt gói | Tiêu chí R3 đạt | R3-03, R3-06 |
| R4-01 (O) | Trace và key cho R4 | Trace roaming, slicing, non-3GPP; key của IPsec (OP-17) | Trace có phiếu; key đã nhập Key Store | Mỗi trace có phiếu | — |
| R4-02 (C) | X4: pack `roaming` | Lõi; PD-18 | Chuỗi node trung gian; thuộc tính PLMN; bản đồ hai PLMN | Nối đúng hai chặng qua agent hoặc SEPP | R4-01 |
| R4-03 (C) | X5: pack `slicing` | Lõi; PD-17 | Ba network function mới; kết cục từ chối | Biến thể từ chối hiện đúng | R4-01 |
| R4-04 (C) | X6: pack `non3gpp` | Key của IKE và ESP; PD-18 | Ba adapter; bước tách NAS khỏi tunnel | IKEv2 và ESP giải mã được với key đã khai | R4-01 |
| R4-05 (C) | X7: soạn 16 biến thể | Ba pack; kho spec | 16 biến thể, signature, golden | Đủ mười hai tiêu chí F1-6 | R4-02, R4-03, R4-04 |
| R4-06 (C) | Nghiệm thu R4 | Output của R4 | Báo cáo; bản `1.2.0` | Tiêu chí R4 đạt | R4-05 |
| R5-01 (O) | Trace cho R5 | Lab VoLTE hoặc trace thật; OW-11 | Trace có SIP và giao diện charging | Mỗi trace có phiếu | — |
| R5-02 (C) | X8: pack `ims` | Lõi; trace SIP | Adapter SIP; key của ESP trên Gm; ngữ cảnh cuộc gọi | Một cuộc gọi nối đúng với bearer của nó | R5-01 |
| R5-03 (C) | X9: pack `charging` | Lõi; trace charging | Quan hệ `extends`; luật nối phiên tính cước | Phiên tính cước nối đúng phiên dữ liệu | R5-01 |
| R5-04 (C) | X10: soạn 18 biến thể | Hai pack; kho spec | 18 biến thể, signature, golden | Đủ mười hai tiêu chí F1-6 | R5-02, R5-03 |
| R5-05 (C) | Nghiệm thu R5 | Output của R5 | Báo cáo; bản `1.3.0` | Tiêu chí R5 đạt | R5-04 |

Bảng 13 cho thấy bước đầu của mỗi giai đoạn đều là trace, và đều là việc của Owner. Ở R4 còn thêm key của IPsec, là thứ không dẫn xuất được từ key của SIM.

**Tổng kết §9.** Ba giai đoạn này độc lập với nhau, và chỉ phụ thuộc vào R2. Mục 10 gom mọi thứ mà Owner giữ, từ đầu tới cuối dự án.

---

## 10. Quyết định và đầu vào mà Owner giữ

Các mục trước rải quyết định và đầu vào vào từng step. Mục này gom chúng lại theo giai đoạn, để Owner thấy mình phải trả lời gì và trước khi nào. Nội dung lấy từ IMP Bảng 34. Việc duyệt SAD và IMP không đóng các mã PD: SAD mục G.5.3 đã cố ý tách chúng ra khỏi việc duyệt chung.

Bảng 14 xếp chúng theo mốc. Cách đọc: cột cuối là step dừng lại nếu mốc tới mà mã chưa đóng.

**Bảng 14 - Quyết định và đầu vào theo giai đoạn**

| Mốc | Quyết định | Đầu vào | Step dừng nếu thiếu |
|---|---|---|---|
| Trong GĐ0 | QD-1 đến QD-13 | Quyền ghi vào repo; OW-08 bắt đầu; OW-01, OW-03, OW-04, OW-07 đã gửi | PRE-03, PRE-04 |
| Giữa R0 | Duyệt nội dung 3a | OW-08: lab chạy | R0-04, R0-10b |
| Cổng G0 | PD-04, PD-06, PD-11 cho R1, PD-12 | OW-07 | Mọi step của R1; R1-04 |
| Đầu R1 | PD-03 | OW-09 | R1-16, R1-20 |
| Trước bản production đầu tiên | — | OW-02 | R1-23 |
| Trước trace thật đầu tiên | — | OW-01 xong; OW-04 có trace | R1-24 |
| Trước khi R1 xuất bản | PD-01, PD-02, PD-13 | OW-03 | R1-25, phần xuất bản |
| Cổng G1 | PD-05, PD-11 cho R2 | OW-05 | R2-03, R2-04 |
| Trong R2 | PD-07, PD-09, PD-10, PD-14, PD-15 | OW-06, OW-10 | R2-02, R2-06, R2-11, R2-12 |
| Cổng G2 | PD-16, PD-20 | — | Mọi step của R3 đến R5 |
| Theo từng giai đoạn sau G2 | PD-17, PD-18, PD-19; PD-11 cho từng release | Trace của từng miền; OW-11 | R3-02, R4-02 đến R4-04, R5-03 |

Bảng 14 cho thấy hai mốc nặng nhất là cổng G0 và mốc trước khi R1 xuất bản. Cả hai cần người khác trong tổ chức, như pháp chế và hạ tầng, nên yêu cầu phải gửi từ PRE-10.

Bốn rủi ro sau có khả năng làm lệch plan nhiều nhất. Rủi ro đầu là mới; ba rủi ro sau đã có ở IMP Bảng 30 và SAD Bảng G5-1.

- **Tài liệu nội bộ hoặc nội dung của 3GPP lộ ra qua repo public.** Không thu hồi được. Biện pháp: QD-1 trước, commit sau.
- **Trace hoặc key đến chậm.** Biện pháp: gửi yêu cầu ở PRE-10; dùng trạng thái "xong, chờ trace".
- **Một người duyệt tất cả.** Pull request, biến thể và pack đều chờ Owner. Biện pháp: pull request nhỏ, kèm bằng chứng.
- **Nội dung sai về 3GPP mà vẫn qua mọi phép thử.** Biện pháp: mỗi bước dẫn một clause đã mở, và Owner đọc lại sau ít nhất một ngày.

**Tổng kết §10.** Phần lớn câu trả lời của Owner rơi vào GĐ0, G0 và nửa đầu của R1. Mục 11 nêu các câu cần trả lời ngay.

---

## 11. Việc làm ngay

Mục này là danh sách ngắn để bắt đầu. Thứ tự ở đây đi theo Hình 4.

Phần của Owner:

1. Chọn chế độ của repo (QD-1), và cấp quyền ghi cho Claude GitHub App. Đây là PRE-01.
2. Duyệt hoặc sửa Bảng 2. Đây là PRE-02. Một câu "duyệt cột Đề xuất" là đủ; nếu khác, nêu mã QD.
3. Bắt đầu PRE-07 đến PRE-10: máy phát triển, kho spec, lab, và bốn yêu cầu.

Phần của Claude Code, ngay khi có quyền và câu trả lời:

4. PRE-03 đến PRE-06: luật của repo, PSIM profile, commit tài liệu, vá SAD và IMP lên 1.1.
5. R0-01, với lời giao việc ở IMP Mục 12.

Hai việc khác không chặn gì: duyệt Document ID `PLAN-PSIM-001`, và xác nhận tên đầy đủ của TYPE `IMP`, là điểm OD-DOC-02 của NC-CUDP-002.

**Tổng kết §11.** Hai câu trả lời của Owner, ở QD-1 và Bảng 2, mở toàn bộ Giai đoạn 0.

---

## Phụ lục A. Đối chiếu WBS với step

Phụ lục này chứng minh plan không bỏ sót hạng mục nào của SAD. Bảng 15 đặt từng hạng mục của Bảng G4-2 vào step làm ra nó.

**Bảng 15 - Năm mươi sáu hạng mục WBS và step tương ứng**

| Release | Hạng mục WBS và step |
|---|---|
| R0, 11 hạng mục | N1: R0-01, R0-02, R0-03, R0-16. N2: R0-05, R0-06, R0-16. E1: R0-07. E3: R0-08. E5: R0-09. E11: R0-11. C1: R0-10a, R0-10b. P1: R0-12. P2: R0-13. P4: R0-14. T1: R0-06, R0-15, R0-17 |
| R1, 20 hạng mục | N3: R1-03. N6: R1-04. E2: R1-05. E8: R1-06. E7: R1-07. E6: R1-08. E4: R1-09. E9: R1-10. E10: R1-11. E12: R1-12. E13: R1-13. E20: R1-14. C2: R1-15. C3: R1-16. C5: R1-17. P3: R1-18. P5: R1-19. P6: R1-20. P7: R1-21. T2: R1-22 |
| R2, 13 hạng mục | N4: R2-02. E14: R2-03. E15: R2-04. E17: R2-05. A1: R2-06. E16: R2-07. P8: R2-08. P9: R2-09. C4: R2-10. C6: R2-11. E18: R2-12. N5: R2-13. T3: R2-14 |
| R3, 5 hạng mục | E19: R3-02. P10: R3-03. X1: R3-04. X2: R3-05. X3: R3-06 |
| R4, 4 hạng mục | X4: R4-02. X5: R4-03. X6: R4-04. X7: R4-05 |
| R5, 3 hạng mục | X8: R5-02. X9: R5-03. X10: R5-04 |

Bảng 15 cho thấy đủ 56 hạng mục. Các step không có mã WBS là việc chuẩn bị, việc lấy trace, việc cài đặt, và việc nghiệm thu.

---

## Phụ lục B. Nguồn và phép kiểm

Phụ lục này cho biết plan dựa vào đâu và đã được kiểm thế nào.

**Tài liệu của dự án**

- SAD-PSIM-001 v1.0: B.4, C.1, D.3, D.4, F.1, G.2 đến G.5, Z.2, Z.4.
- IMP-PSIM-001 v1.0: Mục 2 đến Mục 12.
- NC-CUDP-002 v1.1, NC-CUDP-003 v1.2, NC-CUDP-006 v1.1, NC-CUDP-008 v1.0, NC-CUDP-009 v1.0. Tôi đọc mọi dòng quy tắc của bốn tài liệu đầu. Với NC-CUDP-009, tôi đọc đủ Part 1, đọc §5 và §6 của Part 2, và §8, §9 cùng một phần §10 của Part 3.
- Coding Convention chung và Python, v0.1; riêng Annex B và C của phần Python chỉ đọc một phần.

**Nguồn công khai, xem ngày 2026-12-25**

- [Trạng thái các bản Python](https://devguide.python.org/versions/): 3.13 ở mức security; 3.14 và 3.15 ở mức bugfix.
- [Các gói của GitHub](https://docs.github.com/get-started/learning-about-github/githubs-products): với repo private, khoá nhánh, reviewer bắt buộc và code owner cần GitHub Pro trở lên.

**Phép kiểm đã chạy trên file này**

- Mọi step của R0 có cùng phụ thuộc với IMP Bảng 14, cộng các phụ thuộc vào GĐ0.
- Đồ thị phụ thuộc của 87 step không có vòng, và mọi mã ở cột "Chờ" có thật.
- Đủ 56 hạng mục WBS, đúng release của SAD Bảng G4-2.
- Mọi khối Mermaid qua trình phân tích cú pháp; số bảng và số hình liên tục.

**Điều chưa kiểm**

- Tôi không tự mở được repo trong phiên này. Trạng thái public và licence của nó lấy từ ghi chú kiểm tra của project cùng ngày.
- CryptoMobile mới được thử với một vector EEA2 và lệnh gọi EEA3, UEA2; chưa thử toàn bộ.

---

*Hết tài liệu. Plan này là bản nháp 0.1. Phần chép từ SAD và IMP 1.0 đã được duyệt; mọi phần khác chờ Owner duyệt.*
