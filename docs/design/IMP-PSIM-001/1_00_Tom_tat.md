# Kế hoạch implement PSIM — Tóm tắt và mục lục

## Document Control

| Field | Value |
|---|---|
| Document ID | IMP-PSIM-001 |
| Document Class | Plan |
| Title | Kế hoạch implement cho 4G EPS and 5GS Procedures Visualizer — Tóm tắt và mục lục |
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
| Part | 1 of 13 |
| Sections In This Part | Tóm tắt, Mục lục, Cách đọc bộ file |
| Depends On | Tất cả part khác |
| Creation Order | 10 of 13 |
| Parent Document | SAD-PSIM-001 |
| Parent Version | 1.30 |

**Cách đọc bảng.** Khối này theo PROP-FM-001 §6.2 và §15.1: mười bảy trường lõi, bốn dòng EXT-PART, rồi hai dòng EXT-LINEAGE, vì plan này là tài liệu con của SAD-PSIM-001. `IMP` là Implementation Plan; `PSIM` là mã dự án Anh đã chốt ở X-7. Anh đã duyệt ID này ở điểm I-1, ngày 2026-12-25. Số Part là vị trí đọc; thứ tự viết nằm ở Creation Order. Hai bảng ở phần đầu của mỗi file không mang số, giống các tài liệu trước của dự án.

## Revision History

Bảng dưới đây là bản ghi của cả bộ tài liệu, vì part này đọc đầu tiên. Các part khác chỉ giữ dòng của riêng mình.

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-30 | Author Agent (Claude) | Bản nháp đầu — file khung quản trị và mười part, gồm mười hai mục và một phụ lục | — | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | **Bản vá của cả bộ, theo REV-PSIM-001 và SAD-PSIM-001 v0.2.** R0 từ mười lăm thành mười chín work package, không còn phụ thuộc vòng, có chín số đo (1_05). Kho spec của 3GPP ngoài repo (1_04). Dockerfile của Wireshark đã chạy thử (1_06). Phiếu bàn giao ghi `source_sha256`, không ghi `trace_id` (1_09). Sửa cấu hình Claude Code (1_03). R1 lên production với sao lưu và duyệt mức tối thiểu (1_08). Bảng mốc của PD và OW (1_10). Bảng 32 đến Bảng 35 và Hình 14 là mới | D-1 đến D-7; P-01 đến P-16 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | **Phê duyệt lần đầu của cả bộ.** Nội dung plan không đổi so với bản 0.2. Chỉ các câu nói về trạng thái duyệt và cột "Trạng thái" của Bảng 31 được sửa, ở 1_00, 1_01, 1_05, 1_10 và file band-0 | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-25 | Author Agent (Claude) | **Bản vá của cả bộ theo NC-PSIM-001.** Python 3.14, `test/`, tên nhánh, commit và port, GitHub Actions, thư mục của `docs/` và `deploy/`, tên `prod`. Bảng 14 giữ nguyên thứ tự và nội dung việc | QD-1 đến QD-13; PLAN-PSIM-001 | Platform Architect (Hoan) |
| 1.2 | 2026-12-28 | Author Agent (Claude) | **Bản vá theo ADR-PSIM-009.** Hình 5 và lệnh `make up` ở mục 4: máy phát triển chạy đúng image và file Compose của `staging` | ADR-PSIM-009 | Platform Architect (Hoan) |
| 1.3 | 2026-12-29 | Author Agent (Claude) | **Thêm work package của R1.** Mục 13 mới, ở ba part 1_11, 1_12 và 1_13, có 97 work package cho hai mươi lăm step của R1. Bảng 36 đến Bảng 49 và Hình 15 đến Hình 17 là mới. Các part khác chỉ đồng bộ phiên bản | R0-18; Owner approval 2026-12-29 | Platform Architect (Hoan) |
| 1.4 | 2026-12-29 | Author Agent (Claude) | **Bản ghi các quyết định của cổng G0.** Bảng 31, Bảng 34, Bảng 40 và mục 4.1 ghi câu trả lời của Owner. Work package không đổi | Cổng G0 | Platform Architect (Hoan) |
| 1.5 | 2026-12-30 | Author Agent (Claude) | **Bản vá theo ADR-PSIM-016 và ADR-PSIM-020.** Bảng 17, mục 7.2, mục 8.3 và mục 8.5 theo gói phát hành thật (1_02, 1_06, 1_08); Bảng 47: thêm phần việc cho R1-18b (1_13) | ADR-PSIM-016, ADR-PSIM-020 | Platform Architect (Hoan) |
| 1.6 | 2026-12-30 | Author Agent (Claude) | **Bản vá theo ADR-PSIM-033.** Thêm work package R1-06c, nối lại NAS sau idle, nên R1 có 98 work package (1_05, 1_11, 1_12). Phạm vi và các việc khác không đổi | ADR-PSIM-033 | Platform Architect (Hoan) |
| 1.7 | 2026-12-30 | Author Agent (Claude) | **Hai work package mới sau phép đo QR-02.** Thêm R1-09f và R1-09g, giảm bộ nhớ của S3 và S2, nên R1 có 100 work package (1_05, 1_11, 1_12). Phạm vi và các việc khác không đổi | TST-PSIM-004 bản 1.1 | Platform Architect (Hoan) |
| 1.8 | 2026-12-30 | Author Agent (Claude) | **Một work package mới: lệnh xoá trace.** Thêm R1-13e, nên R1 có 101 work package (1_05, 1_11, 1_13). Phạm vi và các việc khác không đổi | ADR-PSIM-054, Mục 6 | Platform Architect (Hoan) |
| 1.9 | 2026-12-31 | Author Agent (Claude) | **Tuỳ chọn của gói mang đi.** Gói mang đi có tuỳ chọn bỏ mọi IE khỏi các Spec Entry, thay cho bỏ thư mục `spec/` (1_06, 1_13). Phạm vi và số work package không đổi | ADR-PSIM-063, điểm PC-4 | Platform Architect (Hoan) |
| 1.10 | 2026-12-31 | Author Agent (Claude) | **Mức phân loại của bộ tài liệu.** Classification của cả 14 file đổi từ Internal thành Public, vì repo ở chế độ public theo chủ ý của Owner. Nội dung của plan không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.11 | 2026-12-31 | Author Agent (Claude) | **Thứ tự của các job CI.** CI có năm pipeline; các bước 4 đến 7 chạy song song; bước đầu cuối chạy ở mọi pull request, trừ khi chỉ sửa tài liệu (1_02, 1_06). Work package không đổi | ADR-PSIM-070 | Platform Architect (Hoan) |
| 1.12 | 2026-12-31 | Author Agent (Claude) | **Phép kiểm của R1-19c.** Request và response của SBI là hai bước, nên phép kiểm đi qua cả hai (1_13). Work package không đổi | Lời văn đề xuất, chưa có ADR; theo ADR-PSIM-079, Mục 4 | Platform Architect (Hoan) |
| 1.13 | 2027-01-02 | Author Agent (Claude) | **Cài và cập nhật staging.** Một lệnh cài, sửa và nâng cấp máy chủ; staging được cập nhật bằng tay (1_08). Work package không đổi | ADR-PSIM-095 | Platform Architect (Hoan) |

---

## Tóm tắt

Plan này biến SAD-PSIM-001 v0.2 thành trình tự việc mà Anh làm được bằng Claude Code. Bản 0.2 vá các lỗi mà báo cáo review REV-PSIM-001 đã nêu, theo các quyết định D-1 đến D-7. Tám câu hỏi của Anh được trả lời ở tám mục:

- **Monorepo (Mục 2).** Giữ bố cục của SAD mục B.4.3. Thêm năm thư mục: `.claude/`, `docs/`, `schemas/`, `lab/` và `tools/field-check/`. `tools/nas-decipher` là dự án riêng, nằm ngoài workspace, để giữ ranh giới licence.
- **Claude Code (Mục 3).** Một `CLAUDE.md` ngắn ở gốc, `CLAUDE.md` theo thư mục, sáu skill, năm subagent, ba hook. Trace thật không bao giờ tới model cloud, theo X-8; ba lớp chặn giữ điều đó.
- **Môi trường dev (Mục 4).** Mọi việc chạm tshark và sharkd chạy trong một image có Wireshark 4.6.11. `Makefile` là một cửa cho người, CI và Claude Code. Spec của 3GPP nằm trong một kho ngoài repo, có file khai nguồn.
- **Thứ tự implement (Mục 5).** Theo sáu release R0 đến R5 của SAD. R0 có mười chín work package, và chín số đo cho cổng G0. Work package của R1 được viết ở cuối R0, theo D-7, và nằm ở Mục 13. Mỗi component đi theo một khuôn tám bước: model, port, use case, adapter, CLI, golden, REST, giao diện.
- **Build (Mục 6).** Tám bước trong CI. Ba thành phần được pin bằng tay: Wireshark, pycrate và CryptoMobile. Dockerfile của Wireshark đã được chạy thử.
- **Đóng gói (Mục 7).** Ba loại gói: gói phát hành cài được không cần Internet, gói nội dung, và gói mang đi.
- **Triển khai (Mục 8).** Một máy chủ on-prem chạy Docker Compose; mười hai bước cài đặt lần đầu. R1 lên production, kèm sao lưu tối thiểu, theo D-6.
- **Bộ trace (Mục 9).** 51 trong 53 biến thể cần trace. Lab mã nguồn mở phủ chắc phần cơ bản; nhóm di động của 5GS và nhóm RRC_INACTIVE dựa vào trace thật.

Ba điều Anh nên biết trước khi đọc. Thứ nhất, tôi mới chạy thật một phần nhỏ của plan: Dockerfile của Wireshark, danh sách field và việc đọc TLS bằng key log. Các lệnh và file cấu hình khác là bản khởi đầu. Thứ hai, plan không đổi thiết kế; khi plan và SAD khác nhau thì SAD thắng. Thứ ba, Bảng 31 ở Mục 11 gom mười sáu điểm; năm điểm đã đóng, và không điểm nào còn chặn R0-01 về mặt thiết kế.

### Bản 0.2 đã vá những gì

Báo cáo review tìm thấy mười sáu lỗi của plan. Anh đã duyệt việc vá ở D-3. Bảng 35 nối từng lỗi với chỗ đã sửa. Cách đọc: cột "Đã sửa thành" nêu trạng thái mới; cột cuối là nơi cần mở để kiểm. Hướng sửa được duyệt ở D-3; câu chữ của từng bản sửa được duyệt cùng cả bộ ngày 2026-12-25.

**Bảng 35 – Mười sáu phát hiện của báo cáo review và chỗ đã vá**

| Mã | Lỗi ở bản 0.1 | Đã sửa thành | Nơi |
|---|---|---|---|
| P-01 | R0-08 và R0-09 chờ lẫn nhau | R0-08 kiểm field thô; phép so Message Index chuyển sang R0-09 | Bảng 14 |
| P-02 | R0-10 không qua được theo thứ tự đã ghi | Tách thành R0-10a, là công cụ, và R0-10b, là nội dung của 3a | Bảng 14, Hình 7 |
| P-03 | Không work package nào tạo `apps/api`, `apps/worker`, Compose, staging và `STATUS.md` | Thêm R0-16; R0-01 tạo `STATUS.md` | Bảng 14, Mục 2.4 |
| P-04 | Danh sách số đo thiếu, và không có trace đủ lớn để đo | Thêm R0-17; gom chín số đo; R0-03 đóng OP-02, OP-03, OP-04 | Bảng 14, Bảng 33 |
| P-05 | Dockerfile của Wireshark không qua được bước configure | Đủ thư viện, có stage chạy riêng, đã chạy thử; `make doctor` kiểm thư viện | Mục 6.1, Bảng 11 |
| P-06 | Coi mã băm của file là `trace_id` | Phiếu ghi `source_sha256`; `trace_id` do S1 tính; phiếu khớp Bảng Z4-9 | Mục 9.4, Mục 9.7 |
| P-07 | Không nói spec 3GPP lấy từ đâu | Kho spec ngoài repo, file khai nguồn, quyền chỉ đọc | Mục 4.5, Mục 3.6 |
| P-08 | R1 và R2 không có work package, và không có bước viết chúng | R0-18 viết của R1, theo D-7; của R2 viết trước G1 | Bảng 14, Mục 5.5 |
| P-09 | R1 xuất bản pack nhưng phần duyệt nằm ở R2 | Hạng mục E20 của SAD 0.2, ở R1 | Bảng 13, Hình 8 |
| P-10 | Plan có một người, còn SAD đòi hai | Theo D-5: một admin duyệt; thêm rủi ro RP-10 | Bảng 2, Bảng 30, Mục 8.2 |
| P-11 | R1 lên production mà chưa có sao lưu | Theo D-6: hạng mục N6 của SAD 0.2, ở R1 | Bảng 13, Bảng 21, Mục 8.5 |
| P-12 | Quyết định của SAD không gắn với lịch của plan | Thêm bảng mốc; thêm mũi tên từ C5 tới E10 | Bảng 34, Hình 8 |
| P-13 | Ba chỗ sai trong cấu hình Claude Code | Ngoại lệ cho `.env.example`; script của hook `Stop` có điều kiện thoát; sửa câu về skill | Mục 3.4, Mục 3.6 |
| P-14 | Bản pin chỉ là một mức sàn | 4.6.11, theo D-4; chạy `field-check` thêm trên 5.0 | Bảng 11, Bảng 31 |
| P-15 | I-9 để mở dù SAD đã trả lời | Đóng: container `api` | Mục 8.6, Bảng 31 |
| P-16 | Profile của Wireshark nằm sai thư mục | Chuyển sang `content/adapters/wireshark-profile/` | Mục 2.1 |

Theo Bảng 35, cả mười sáu lỗi đã được vá. Bảy lỗi đầu là các lỗi mà báo cáo xếp vào loại chặn R0. Phần thay đổi lớn nhất nằm ở Mục 5.3, nên đó là chỗ đáng đọc trước.

## Mục lục

Plan có mười ba mục và một phụ lục, chia thành mười ba part. Mục 13 được viết ở cuối R0, nên đứng sau phụ lục. Danh sách dưới đây ghi mỗi mục cùng file chứa nó. Tên file sắp theo bảng chữ cái trùng với thứ tự đọc.

- Tóm tắt và mục lục — `1_00_Tom_tat.md`, là file này
- 1. Mục đích, phạm vi và cách đọc — `1_01_Muc_dich_pham_vi.md`
- 2. Cấu trúc monorepo — `1_02_Cau_truc_monorepo.md`
- 3. Setup và config Claude Code — `1_03_Claude_Code.md`
- 4. Môi trường phát triển — `1_04_Moi_truong_phat_trien.md`
- 5. Thứ tự implement các component — `1_05_Thu_tu_implement.md`
- 6. Build source code — `1_06_Build_va_dong_goi.md`
- 7. Đóng gói ứng dụng — `1_06_Build_va_dong_goi.md`
- 8. Triển khai ứng dụng — `1_08_Trien_khai.md`
- 9. Thu thập bộ trace cho 11 scenario — `1_09_Thu_thap_trace.md`
- 10. Vòng kiểm và cổng duyệt — `1_10_Kiem_rui_ro_buoc_tiep_theo.md`
- 11. Rủi ro của plan và điểm cần Anh xác nhận — `1_10_Kiem_rui_ro_buoc_tiep_theo.md`
- 12. Bước tiếp theo — `1_10_Kiem_rui_ro_buoc_tiep_theo.md`
- Phụ lục A. Nguồn tham khảo — `1_10_Kiem_rui_ro_buoc_tiep_theo.md`
- 13. Work package của R1 — `1_11_Work_package_cua_R1.md` (13.1 đến 13.4), `1_12_Work_package_cua_R1_trace_toi_tuong_quan.md` (13.5 đến 13.8), `1_13_Work_package_cua_R1_nhan_dien_toi_nghiem_thu.md` (13.9 đến 13.12)

## Cách đọc bộ file

Bộ tài liệu theo mức S3 của Long Document Structuring Method: mười ba part và một file khung quản trị `0_00_Khung_quan_tri.md`. File khung quản trị không phải là một part; nó giữ quy ước, work plan, decision log và ID registry.

Số của bảng và hình là duy nhất trong cả bộ, từ Bảng 1 đến Bảng 49 và từ Hình 1 đến Hình 17. Vì vậy một chỗ dẫn như "Bảng 14" chỉ có một nghĩa, dù nó nằm ở part nào. Các bảng và hình thêm ở bản 0.2 nhận số kế tiếp, là Bảng 32 đến Bảng 35 và Hình 14, để mọi số cũ giữ nguyên. Hệ quả: khi đọc theo thứ tự part, các số này không tăng dần ở bốn chỗ. ID registry trong file khung quản trị cho biết bảng hoặc hình nào nằm ở file nào.

Bốn đường đọc đề xuất:

- **Để duyệt bản 0.2:** Bảng 35 ở file này, rồi Mục 5.3, Mục 4.5, và Bảng 31.
- **Để bắt đầu làm:** Mục 2, Mục 3 và Mục 4, rồi dòng R0-01 của Bảng 14 và lời giao việc ở Mục 12.
- **Để làm một việc của R1:** Mục 13.4, rồi dòng của việc đó ở Bảng 41 đến Bảng 48.
- **Để chuẩn bị trace:** Mục 9, đọc cùng Phụ lục Z.4 của SAD.

---

*Hết part 1 of 13. Part kế theo thứ tự đọc: `1_01_Muc_dich_pham_vi.md`.*
