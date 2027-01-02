# Kế hoạch implement PSIM — Vòng kiểm, rủi ro và bước tiếp theo

## Document Control

| Field | Value |
|---|---|
| Document ID | IMP-PSIM-001 |
| Document Class | Plan |
| Title | Kế hoạch implement cho 4G EPS and 5GS Procedures Visualizer — Vòng kiểm, rủi ro và bước tiếp theo |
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
| Part | 10 of 13 |
| Sections In This Part | §10 đến §12, và Phụ lục A |
| Depends On | Các part từ 1_01 đến 1_09 |
| Creation Order | 9 of 13 |
| Parent Document | SAD-PSIM-001 |
| Parent Version | 1.30 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-30 | Author Agent (Claude) | Bản nháp đầu của part này | — | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Bảng 31 có trạng thái, thêm I-15 và I-16; RP-10; thêm Bảng 34; cập nhật các bước tiếp theo và nguồn | D-1, D-4, D-5; P-12, P-14, P-15 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | Bảng 31: đóng mười một điểm còn mở; sửa Mục 12 và câu kết theo trạng thái mới | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-25 | Author Agent (Claude) | Bảng 31: đóng phần CI của I-7; lời giao việc R0-01 và đường dẫn theo thư mục mới | QD-8, QD-10, QD-12 | Platform Architect (Hoan) |
| 1.2 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-009 | Platform Architect (Hoan) |
| 1.3 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | R0-18; Owner approval 2026-12-29 | Platform Architect (Hoan) |
| 1.4 | 2026-12-29 | Author Agent (Claude) | Bảng 31 và Bảng 34: các quyết định của cổng G0 | Cổng G0 | Platform Architect (Hoan) |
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

## 10. Vòng kiểm và cổng duyệt

Mục này gom các phép kiểm đã nhắc ở các mục trước vào một bảng, và nêu thế nào là "xong". Nó ngắn, vì chiến lược kiểm thử là của SAD chương G.3; plan chỉ nêu ai chạy phép kiểm nào và khi nào.

Bảng 29 liệt kê mười lớp kiểm. Cách đọc: đi từ trên xuống là đi từ nhanh và tự động tới chậm và do người làm.

**Bảng 29 – Mười lớp kiểm: lệnh, người chạy, thời điểm**

| Lớp kiểm | Lệnh hoặc cách làm | Ai chạy | Khi nào |
|---|---|---|---|
| Format | Hook `PostToolUse` | Claude Code | Sau mỗi lần sửa file |
| Lint, kiểu, luật import, test đơn vị | `make check` | Hook `Stop`; CI | Trước khi Claude Code dừng; mọi pull request |
| Test thành phần | `make test-component` | Claude Code; CI | Khi chạm adapter |
| Hồi quy golden và bất biến | `make test-golden` | Claude Code; CI | Khi chạm pipeline hoặc `content/` |
| Đầu cuối | `make e2e` | CI | Trước khi merge; hằng đêm |
| Soát diff độc lập | Subagent `plan-reviewer` | Claude Code | Trước khi mở pull request |
| Review | Pull request | Anh | Mọi pull request |
| Duyệt nội dung và pack | Mở clause trong kho spec, so từng bước; rồi duyệt pack trong Studio, từ R1 | Anh, theo D-5 | Mỗi biến thể; mỗi pack trước khi xuất bản |
| Phần riêng trên trace thật | Lệnh trên on-prem | Trace Custodian | Trước khi đổi bản giải mã; trước nghiệm thu |
| Nghiệm thu release | Skill `release-check` và báo cáo | Anh | Cổng G0, G1, G2 |

Theo Bảng 29, sáu lớp đầu chạy không cần Anh. Bốn lớp cuối là chỗ người quyết định, và không lớp tự động nào thay được chúng. Lớp "Duyệt nội dung và pack" là mới ở bản 0.2. Hệ thống ghi mọi lần duyệt vào audit, kèm `self_approved: true` khi người duyệt cũng là người chuẩn bị.

Một work package được coi là xong khi năm điều sau đúng:

1. Lệnh kiểm ở cột "Xong khi" của work package đạt, và đầu ra của lệnh nằm trong pull request.
2. `make check` đạt, gồm cả luật import.
3. `docs/plans/STATUS.md` đã được cập nhật: trạng thái, số phiên, thời gian thật, số lần làm lại.
4. Mọi điều SAD chưa nêu đã thành ADR ở trạng thái Proposed.
5. Anh đã merge pull request.

Với một biến thể, định nghĩa "xong" là của SAD mục G.3.6 và có bốn điều kiện: nội dung ở trạng thái "Đã duyệt"; có signature qua được phép đo; qua phép bind thử trên ít nhất một golden trace; và có ít nhất một pack đã xuất bản.

Tại mỗi cổng, Anh nhận một báo cáo nghiệm thu và quyết định bốn việc: release đạt hay chưa; ước lượng của release kế được sửa ra sao; tiêu chí nghiệm thu của release kế; và bộ work package của release kế. Riêng ở G0 có thêm một việc theo D-4: chọn giữa Wireshark 4.6.11 và dòng 5.0. SAD đề xuất duyệt tiêu chí của một release trước khi release đó bắt đầu; plan theo đề xuất đó.

Tóm lại, phép kiểm có mười lớp và ba cổng. Mục 11 nêu điều có thể làm hỏng plan này.

---

## 11. Rủi ro của plan và điểm cần Anh xác nhận

Mục này có ba bảng. Bảng thứ nhất nêu rủi ro riêng của việc implement bằng Claude Code; rủi ro của sản phẩm đã nằm ở SAD chương G.5. Bảng thứ hai gom mười sáu điểm mà Anh đã quyết định. Bảng thứ ba xếp các quyết định và đầu vào của SAD theo mốc, để không có việc nào phải chờ vì một câu hỏi đến muộn.

Bảng 30 nêu mười rủi ro. Cách đọc: cột "Dấu hiệu" là thứ Anh thấy được sớm; cột cuối là biện pháp đã có trong plan.

**Bảng 30 – Rủi ro riêng của plan**

| Mã | Rủi ro | Dấu hiệu | Biện pháp |
|---|---|---|---|
| RP-1 | Ngữ cảnh quá tải vì SAD dài | Claude Code bỏ sót một luật, hoặc hỏi lại điều đã có | `CLAUDE.md` ngắn; subagent `sad-reader`; một work package một phiên |
| RP-2 | Tên field hoặc hành vi của tshark khác trên bản pin | Test thành phần trượt hàng loạt | R0-03 đi trước mọi adapter; subagent `field-verifier` |
| RP-3 | Phép thử bị sửa để qua | `expected/` đổi trong một pull request thường | Hook `protect-paths`; review của Anh |
| RP-4 | Trace thật tới model cloud | Không có dấu hiệu sớm | Ba lớp chặn ở Mục 3.2 |
| RP-5 | Ranh giới GPL bị vỡ bằng một lệnh import | Công cụ kiểm import báo lỗi | Hợp đồng import; `tools/nas-decipher` nằm ngoài workspace |
| RP-6 | Nội dung sai về 3GPP nhưng qua mọi phép thử | Không có dấu hiệu tự động | Kho spec đúng phiên bản, ở Mục 4.5; `verification.yaml` ghi clause đã mở; Anh duyệt từng biến thể; `content-reviewer` chỉ soát sơ bộ |
| RP-7 | Thiếu trace cho nhóm di động và RRC_INACTIVE | Các dòng "chưa rõ" ở Bảng 23 không giảm | Xin trace thật từ ngày đầu; trạng thái "xong, chờ trace" |
| RP-8 | Tính năng của Claude Code đổi | File cấu hình báo lỗi khi mở phiên | `claude doctor`; đối chiếu tài liệu khi cập nhật |
| RP-9 | Việc review dồn lên một người | Pull request chờ lâu | Pull request nhỏ theo work package; bằng chứng đi kèm |
| RP-10 | Một người vừa soạn, vừa duyệt nội dung và pack, theo D-5; lỗi của người đó không có ai bắt lại | Lỗi chỉ lộ ra khi người học hoặc người phân tích báo | Hai lần đọc cách nhau ít nhất một ngày; `content-reviewer` đọc độc lập với kho spec; audit ghi `self_approved`; `PSIM_FOUR_EYES` có sẵn để bật khi có người thứ hai |

Theo Bảng 30, hai rủi ro không có dấu hiệu sớm là RP-4 và RP-6. Với RP-4, biện pháp là phòng trước. Với RP-6, không có biện pháp tự động; nó là lý do vai người duyệt nội dung nằm trên đường găng. RP-10 là cái giá đã biết của D-5: nó làm RP-6 khó bị phát hiện hơn. Các biện pháp ở dòng đó làm rủi ro nhỏ đi, không làm nó mất.

Bảng 31 gom mười sáu điểm. Năm điểm đã đóng từ trước; mười một điểm còn lại được Anh duyệt theo cột "Đề xuất" ngày 2026-12-25. Cách đọc: cột "Đề xuất" là giá trị plan đang dùng; cột "Trạng thái" cho biết điểm đó đã đóng bằng quyết định nào; cột cuối là mục chịu ảnh hưởng nếu Anh chọn khác.

**Bảng 31 – Điểm cần Anh xác nhận**

| Mã | Điểm | Đề xuất | Trạng thái | Ảnh hưởng |
|---|---|---|---|---|
| I-1 | Document ID và Document Class của plan | `IMP-PSIM-001`, lớp `Plan` | **Anh đã chốt**, 2026-12-25 | Phần đầu tài liệu |
| I-2 | Đưa 50 part của SAD vào repo | Có, ở `docs/architecture/SAD-PSIM-001/` | **Anh đã chốt**, D-1 | Mục 2, Mục 3 |
| I-3 | Năm thư mục thêm so với B.4.3 | `.claude/`, `docs/`, `schemas/`, `lab/`, `tools/field-check/` | **Anh đã chốt**, D-1 | Mục 2 |
| I-4 | Công cụ của repo ở Bảng 4 | uv workspace, npm, `Makefile`, import-linter | **Anh đã chốt**, D-1 | Mục 2, Mục 4, Mục 6 |
| I-5 | Bản pin của Wireshark | 4.6.11 cho R0, build từ mã nguồn; xét 5.0 ở cổng G0. Kết quả ở G0: giữ 4.6.11 cho R1 | **Anh đã chốt**, D-4 và cổng G0 | Mục 4, Mục 6 |
| I-6 | Chính sách chế độ quyền ở Bảng 8, và việc không chạy Claude Code trên máy có trace thật | Như Bảng 8 và Mục 3.2 | **Anh đã chốt**, 2026-12-25 | Mục 3 |
| I-7 | Kho Git và hệ CI của tổ chức | Kho Git: GitHub, `hoannd/4gs-5gs-procedure-visualizer`, do Anh tạo. CI: GitHub Actions | Kho Git: **Anh đã chốt**, 2026-12-25. CI: **Anh đã chốt**, QD-8 | Mục 6.2 |
| I-8 | Hệ điều hành của máy phát triển | Ubuntu 24.04, hoặc WSL2 | **Anh đã chốt**, 2026-12-25 | Mục 3.3, Mục 4 |
| I-9 | Container chạy `psim mcp` | `api` | Đóng: SAD đã nêu rõ, ở Hình B4-3, Hình G2-1 và mục E.7 | Mục 8.6 |
| I-10 | Cách hiểu về R0: S5 và S6 ở bản một UE một instance; Spec Entry của 3a viết tay | Như Mục 5.3 | **Anh đã chốt**, 2026-12-25 | Mục 5.3 |
| I-11 | Quy tắc version | R0 là 0.1; R1 là 0.2; R2 là 1.0 | **Anh đã chốt**, 2026-12-25 | Mục 7.3 |
| I-12 | Nơi giữ trace lab | Thẳng trong Git khi file nhỏ hơn 5 MB; lớn hơn thì dùng Git LFS | **Anh đã chốt**, 2026-12-25 | Mục 9.7 |
| I-13 | Thử PacketRusher cho handover của 5GS | Có, ở đầu R1 | **Anh đã chốt**, 2026-12-25 | Mục 9.3 |
| I-14 | Thứ tự của chuỗi bằng chứng ở R1 | E8 và E7 đứng trước E6 | **Anh đã chốt**, 2026-12-25 | Mục 5.4 |
| I-15 | Cho Claude Code, là model cloud, đọc kho spec | Có, chỉ đọc, từng clause; hỏi thêm ý kiến pháp lý cùng OW-03 | **Anh đã chốt**, 2026-12-25 | Mục 3.6, Mục 4.5 |
| I-16 | Nội dung của mười chín work package ở Bảng 14, và chín số đo ở Bảng 33 | Như Mục 5.3 | **Anh đã chốt**, 2026-12-25 | Mục 5.3 |

Theo Bảng 31, không còn điểm nào chặn R0-01. Hai điểm có việc phải làm tiếp. Ở I-7, Anh đã chọn kho trên GitHub và GitHub Actions; pipeline đầu tiên có từ step PRE-03 của PLAN-PSIM-001. Ở I-15, việc đọc spec bằng model cloud được phép theo từng clause, và câu hỏi về bản quyền vẫn đi cùng OW-03.

Plan không phải là nơi duy nhất có điểm mở. SAD chương G.5 còn hai danh sách: quyết định chờ duyệt, mã PD, và đầu vào mà Owner cung cấp, mã OW. Bản 0.1 của plan không nối chúng với lịch. Bảng 34 làm việc đó cho ba release đầu. Cách đọc: đi từ trên xuống theo thời gian; cột cuối là việc phải dừng nếu mốc tới mà mã chưa đóng.

**Bảng 34 – Quyết định và đầu vào của SAD, xếp theo mốc của R0 đến R2**

| Mốc | Quyết định | Đầu vào | Thiếu thì dừng việc gì |
|---|---|---|---|
| Ngày đầu của R0 | — | OW-01 và OW-04: bắt đầu xin. OW-08: hạ tầng lab | Không dừng ngay, nhưng trễ một ngày ở đây là trễ một ngày ở R1 |
| Giữa R0 | — | OW-08: lab chạy được | R0-04, rồi R0-07 và mọi work package sau nó |
| Cổng G0 | PD-04 về QR-02; PD-06 về khoá riêng của Key Store; PD-12 về mục tiêu sao lưu; PD-11 cho tiêu chí của R1. Cả bốn đã đóng ngày 2026-12-29 | OW-07: máy chủ, IdP, kho Git, đích sao lưu | Bản cài `prod` đầu tiên và hạng mục N6, vì OW-07 còn mở |
| Trước khi soạn C3, ở đầu R1 | PD-03 về bản đồ Home | OW-09: người biên soạn; theo D-5, người duyệt là Anh | P6; phần `story` của 23 biến thể |
| Bản cài `prod` đầu tiên | — | OW-02: các thời hạn giữ | Việc nhận dữ liệu vào `prod` |
| Trước trace thật đầu tiên | — | OW-01: xong đối chiếu pháp lý. Một lần phục hồi thử đạt | Nhận trace thật; C5 trên trace thật |
| Trước khi R1 xuất bản | PD-01 về quyền xem; PD-02 về bản quyền của catalog; PD-13 về trình duyệt đích | OW-03: ý kiến pháp lý về 3GPP và Netmanias | Xuất bản pack từ trace thật; tab Spec |
| Cổng G1 | PD-11 cho tiêu chí của R2; PD-05 về màn hình của kết cục lỗi | OW-05: key cho trace thật | E14, E15 |
| Trong R2 | PD-07, PD-09, PD-10, PD-14, PD-15 | OW-06: trace cho chỗ trống của lab. OW-10: AI client | N4, A1, E17, E18, C6 |
| Cổng G2 | PD-16 về story của từng pack; PD-20 về thứ tự R3 đến R5 | — | Mọi việc của R3 |

Theo Bảng 34, ba điều đáng thấy. PD-08 không có trong bảng, vì D-5 đã đóng nó. Hai mốc nặng nhất là cổng G0 và mốc trước khi R1 xuất bản; cả hai có phần nằm ở người khác trong tổ chức của Anh, như pháp chế và hạ tầng. Và OW-01 xuất hiện hai lần có chủ ý: giao việc ở ngày đầu, cần kết quả ở đầu R1. Bốn mã còn lại, là PD-17, PD-18, PD-19 và OW-11, thuộc R3 trở đi.

---

## 12. Bước tiếp theo

Sáu việc sau đưa plan từ giấy sang repo. Bốn việc đầu là của Anh; hai việc sau là hai work package đầu tiên.

1. **Xem các dòng mới của bản 0.2.** Đã xong: Anh duyệt ngày 2026-12-25.
2. **Duyệt tiêu chí nghiệm thu của R0** ở Bảng G3-8 của SAD. Đã xong, vì Anh duyệt toàn bộ nội dung của SAD.
3. **Gửi bảy yêu cầu về trace thật** ở Mục 9.5, và giao việc đối chiếu pháp lý OW-01.
4. **Tạo kho spec.** Tải mười tài liệu văn bản mà Bảng 32 ghi cho R0-10b. Việc này xong trước R0-10b là đủ.
5. **Chạy R0-01.** SAD và plan này đã nằm trong repo, ở `docs/architecture/SAD-PSIM-001/` và `docs/design/IMP-PSIM-001/`. Mở Claude Code ở chế độ plan với lời giao việc dưới đây.
6. **Dựng lab và bắt trace 3a,** là R0-04, song song với việc 5.

```text
Đọc docs/standards/ file NC-PSIM-001. Rồi đọc trong docs/design/IMP-PSIM-001/ ba file: 1_02 cho Mục 2, 1_03 cho Mục 3, và 1_05 cho dòng R0-01 của Bảng 14.
Lập kế hoạch cho work package R0-01: bố cục thư mục của Mục 2.1, Makefile với các lệnh của Bảng 12,
pyproject.toml của uv workspace, hợp đồng import theo Hình 2, pipeline ci theo Bảng 8 của NC-PSIM-001,
các file cấu hình Claude Code của Mục 3.4 đến Mục 3.7, gồm hai script hook của Mục 3.6,
và docs/plans/STATUS.md với một dòng cho mỗi work package của Bảng 14:
mã, trạng thái, nhánh, số phiên, thời gian thật, số lần làm lại.
Chưa viết mã của sản phẩm. Điều kiện xong: make check đạt trên repo rỗng.
Liệt kê mọi chỗ plan chưa đủ rõ thành câu hỏi, rồi dừng và chờ tôi duyệt kế hoạch.
```

Sau R0-01, mỗi work package bắt đầu bằng lệnh `/work-package` kèm mã của nó.

---

## Phụ lục A. Nguồn tham khảo

Phụ lục này liệt kê nguồn của các phát biểu mang nhãn "Theo SAD" và "Đã tra cứu". Nguồn công khai được xem trong hai phiên: ngày 2026-11-30 cho bản 0.1, và ngày 2026-12-25 cho các chỗ mới của bản 0.2.

**Tài liệu của dự án**

- SAD-PSIM-001 v0.2, Giải pháp kiến trúc chi tiết, 50 part và file `00_Khung_quan_tri.md`. Đọc đủ từ file.
- REV-PSIM-001, Báo cáo review SAD-PSIM-001 v0.1 và IMP-PSIM-001 v0.1, ngày 2026-12-25. Nguồn của các mã K, P và D.
- ASB-PSIM-001 v0.2, Tóm tắt giải pháp kiến trúc, gồm Phụ lục M.
- RTA-PSIM-001 v0.2, Phân tích VisualEther.
- SOU-PSIM-001 v0.3, Tóm lược hiểu biết dự án.
- PROP-FM-001 v0.5, Front Matter Standard; và Long Document Structuring Method v0.1.

**Claude Code**

- [Cài đặt](https://code.claude.com/docs/en/install.md)
- [CLAUDE.md và rule theo đường dẫn](https://code.claude.com/docs/en/memory.md)
- [Luật quyền và chế độ quyền](https://code.claude.com/docs/en/permissions.md)
- [Sandbox của lệnh shell](https://code.claude.com/docs/en/sandboxing.md)
- [Hook](https://code.claude.com/docs/en/hooks-guide.md)
- [Skill](https://code.claude.com/docs/en/skills.md)
- [Subagent](https://code.claude.com/docs/en/sub-agents.md)
- [Monorepo và codebase lớn](https://code.claude.com/docs/en/large-codebases.md)
- [Best practices](https://code.claude.com/docs/en/best-practices.md)
- [MCP server và biến môi trường trong .mcp.json](https://code.claude.com/docs/en/mcp), xem ngày 2026-12-25

Các trang về luật quyền, sandbox, hook và skill được xem lại ngày 2026-12-25, cho Mục 3.2 và Mục 3.6.

**Wireshark**

- [Ghi chú phát hành của Wireshark 4.6.8](https://www.wireshark.org/docs/relnotes/wireshark-4.6.8)
- [Ghi chú phát hành của Wireshark 4.6.10](https://www.wireshark.org/update/relnotes/wireshark-4.6.10.html)
- [Tin phát hành Wireshark 4.6.11](https://lists.wireshark.org/archives/wireshark-announce/202612/msg00002.html)
- [CMakeLists.txt của Wireshark 4.6.11](https://gitlab.com/wireshark/wireshark/-/raw/v4.6.11/CMakeLists.txt): thư viện bắt buộc và tuỳ chọn
- [File chữ ký của bản 4.6.11](https://www.wireshark.org/download/src/all-versions/SIGNATURES-4.6.11.txt): SHA-256 của gói mã nguồn
- [Vòng đời các dòng của Wireshark](https://endoflife.date/wireshark)

**Spec của 3GPP**

- [Kho spec theo release, ví dụ series 23 của Release 19](https://www.3gpp.org/FTP/Specs/latest/Rel-19/23_series)
- [Kho OpenAPI 5G_APIs trên 3GPP Forge](https://forge.3gpp.org/rep/all/5G_APIs/-/branches)
- [Điều khoản sử dụng của 3GPP](https://www.3gpp.org/terms-of-use)

**Công cụ của repo và của lab**

- [uv workspace](https://docs.astral.sh/uv/concepts/projects/workspaces)
- [PacketRusher](https://github.com/hewlettpackard/packetrusher)
- [srsRAN 4G, Intra-eNB và S1 Handover](https://docs.srsran.com/projects/4g/en/latest/app_notes/source/handover/source/index.html)
- [UERANSIM, Feature Set](https://github.com/aligungr/UERANSIM/wiki/Feature-Set), dẫn lại từ SAD Phụ lục Z.4
- [RFC 9850, định dạng SSLKEYLOGFILE](https://www.rfc-editor.org/rfc/rfc9850.txt)

---

*Hết phần chung của tài liệu. Anh đã duyệt toàn bộ nội dung ngày 2026-12-25; work package của R1 ở Mục 13 được duyệt ngày 2026-12-29. Các mã PD, OP và OW của SAD vẫn mở cho tới mốc của chúng ở Bảng 34.*

---

*Hết part 10 of 13.*
