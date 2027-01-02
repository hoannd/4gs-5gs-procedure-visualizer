# Kế hoạch implement PSIM — Khung quản trị

## Document Control

| Field | Value |
|---|---|
| Document ID | IMP-PSIM-001 |
| Document Class | Plan |
| Title | Kế hoạch implement cho 4G EPS and 5GS Procedures Visualizer — Khung quản trị |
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
| Parent Document | SAD-PSIM-001 |
| Parent Version | 1.30 |

**Cách đọc bảng.** Đây là file band-0 của bộ tài liệu. Nó không phải là một part, nên không mang khối EXT-PART và không có số trong mục lục.

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-30 | Author Agent (Claude) | Bản nháp đầu của file khung quản trị | — | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Cập nhật quy ước số hiệu, decision log với D-1 đến D-7, phép kiểm và ID registry | D-1 đến D-7 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | Ghi lần phê duyệt vào decision log, Bảng 0-1, Bảng 0-3 và Bảng 0-5 | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-25 | Author Agent (Claude) | Thêm QD-1 đến QD-13 vào decision log, dòng 1.1 vào Bảng 0-5; cập nhật Bảng 0-1 và Bảng 0-3 | QD-1 đến QD-13 | Platform Architect (Hoan) |
| 1.2 | 2026-12-28 | Author Agent (Claude) | Thêm dòng ADR-9 vào decision log, dòng 1.2 vào Bảng 0-5; cập nhật Bảng 0-1 và Bảng 0-3 | ADR-PSIM-009 | Platform Architect (Hoan) |
| 1.3 | 2026-12-29 | Author Agent (Claude) | Thêm dòng W-1 đến W-11 vào decision log, dòng 1.3 vào Bảng 0-5; cập nhật Bảng 0-1, 0-3, 0-6 và 0-7 | R0-18; Owner approval 2026-12-29 | Platform Architect (Hoan) |
| 1.4 | 2026-12-29 | Author Agent (Claude) | Thêm dòng G0 vào decision log, dòng 1.4 vào Bảng 0-5; cập nhật Bảng 0-1 và Bảng 0-3 | Cổng G0 | Platform Architect (Hoan) |
| 1.5 | 2026-12-30 | Author Agent (Claude) | Thêm hai dòng ADR-16 và ADR-20 vào decision log, dòng 1.5 vào Bảng 0-5; cập nhật Bảng 0-1, Bảng 0-3 và Bảng 0-7 | ADR-PSIM-016, ADR-PSIM-020 | Platform Architect (Hoan) |
| 1.6 | 2026-12-30 | Author Agent (Claude) | Thêm dòng ADR-33 vào decision log, dòng 1.6 vào Bảng 0-5; cập nhật Bảng 0-1 và Bảng 0-3 | ADR-PSIM-033 | Platform Architect (Hoan) |
| 1.7 | 2026-12-30 | Author Agent (Claude) | Thêm dòng QR-02 vào decision log, dòng 1.7 vào Bảng 0-5; cập nhật Bảng 0-1 và Bảng 0-3 | TST-PSIM-004 bản 1.1 | Platform Architect (Hoan) |
| 1.8 | 2026-12-30 | Author Agent (Claude) | Thêm dòng ADR-54 vào decision log, dòng 1.8 vào Bảng 0-5; cập nhật Bảng 0-1 và Bảng 0-3 | ADR-PSIM-054, Mục 6 | Platform Architect (Hoan) |
| 1.9 | 2026-12-31 | Author Agent (Claude) | Thêm dòng ADR-63 vào decision log, dòng 1.9 vào Bảng 0-5; cập nhật Bảng 0-1 và Bảng 0-3; Parent Version là 1.23 | ADR-PSIM-063, điểm PC-4 | Platform Architect (Hoan) |
| 1.10 | 2026-12-31 | Author Agent (Claude) | Thêm dòng CL-1 vào decision log, dòng 1.10 vào Bảng 0-5; Bảng 0-1 ghi thêm Classification là Public; cập nhật Bảng 0-3; Parent Version là 1.24 | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.11 | 2026-12-31 | Author Agent (Claude) | Thêm dòng ADR-70 vào decision log, dòng 1.11 vào Bảng 0-5; cập nhật Bảng 0-1 và Bảng 0-3; Parent Version là 1.25 | ADR-PSIM-070 | Platform Architect (Hoan) |
| 1.12 | 2026-12-31 | Author Agent (Claude) | Thêm dòng 1.12 vào Bảng 0-5; cập nhật Bảng 0-1 và Bảng 0-3; Parent Version là 1.26 | Lời văn đề xuất, chưa có ADR; theo ADR-PSIM-079, Mục 4 | Platform Architect (Hoan) |
| 1.13 | 2027-01-02 | Author Agent (Claude) | Thêm dòng ADR-95 vào decision log, dòng 1.13 vào Bảng 0-5; cập nhật Bảng 0-1 và Bảng 0-3; Parent Version là 1.30 | ADR-PSIM-095 | Platform Architect (Hoan) |

---

## 1. Mục đích của file này

File này giữ nội dung quản trị của bộ tài liệu IMP-PSIM-001: quy ước, work plan, decision log, lịch sử phiên bản, kết quả các phép kiểm và ID registry. Theo quy tắc R5 của Long Document Structuring Method, các nội dung này không nằm trong file nội dung.

Người đọc plan không cần mở file này. Người bảo trì tài liệu bắt đầu từ đây. Tên file bắt đầu bằng `0`, nên nó đứng đầu thư mục.

## 2. Mức quy mô và quy ước front matter

Bộ tài liệu có khoảng 40.700 từ ngoài mã và diagram, 49 bảng và 17 hình. Con số này thuộc mức S3 của phương pháp, tức từ 10.000 đến 50.000 từ. Vì vậy plan được chia thành 13 part và có file band-0 này.

Một ghi chú về cách làm: tôi soạn bản nháp thành một file trước, đo, thấy nó vượt ngưỡng 10.000 từ của mức S2b, rồi chia theo mức S3 trước khi giao. Số từ được đếm theo khoảng trắng, nên với tiếng Việt nó đếm theo tiếng.

Bảng 0-1 liệt kê các trường front matter. Cách đọc: cột cuối cho biết trường đó giống nhau ở mọi file hay đổi theo file.

**Bảng 0-1 – Giá trị front matter của bộ tài liệu**

| Trường | Giá trị | Phạm vi |
|---|---|---|
| Document ID | IMP-PSIM-001 | Giống nhau; Anh đã duyệt ở điểm I-1 |
| Document Class | Plan | Giống nhau |
| Classification | Public | Giống nhau; từ bản 1.10, theo CL-1. Tới bản 1.9 là Internal |
| Version, Status | 1.13, Approved | Giống nhau; cả bộ có một phiên bản, theo PROP-FM-001 §7.4 |
| Part | Vị trí đọc, dạng n of 13 | Đổi theo file |
| Sections In This Part | Dải mục của file | Đổi theo file |
| Depends On | Các part phải viết trước, ghi bằng mã file | Đổi theo file |
| Creation Order | Thứ tự viết, dạng n of 13 | Đổi theo file |
| Parent Document, Parent Version | SAD-PSIM-001, 1.30 | Giống nhau; khối EXT-LINEAGE |
| Revision History | Bản đầy đủ ở `1_00_Tom_tat.md`; file khác giữ dòng của riêng mình | Theo PROP-FM-001 §7.4 và §15.4 |

Theo Bảng 0-1, một part chỉ khác part khác ở bốn trường EXT-PART. Khối EXT-LINEAGE là điểm mới so với SAD: nó ghi rằng bản 0.2 của plan được viết theo SAD-PSIM-001 v0.2.

## 3. Quy ước tên file và định danh

Tên file có ba trường: `<band>_<vị trí hai chữ số>_<Chủ_đề>.md`. Plan có mục lục phẳng, không chia phần, nên theo Bảng 3 của phương pháp: band `0` cho file này và band `1` cho mọi nội dung. Vị trí là số của mục đầu tiên mà file chứa; `00` dành cho phần tóm tắt, là phần viết cuối nhưng đọc đầu, theo quy tắc R7. Tên file không mang trạng thái và không đổi vì thứ tự viết.

Bảng 0-2 liệt kê các loại định danh. Cách đọc: cột cuối là nơi định nghĩa loại đó.

**Bảng 0-2 – Các loại định danh trong bộ tài liệu**

| Loại | Dạng viết | Nơi định nghĩa |
|---|---|---|
| Mục và mục con | `5`, `5.3` | Mục lục ở `1_00_Tom_tat.md` |
| Bảng và hình của nội dung | `Bảng 14`, `Hình 7`; số là duy nhất trong cả bộ | Mục 8 của file này |
| Bảng của file này | `Bảng 0-3` | File này |
| Work package | `R0-01` đến `R0-18`; R0-10 tách thành `R0-10a` và `R0-10b` | Mục 5.3 của plan |
| Giả định | `GD-1` đến `GD-6` | Mục 1.4 của plan |
| Rủi ro của plan | `RP-1` đến `RP-10` | Mục 11 của plan |
| Điểm cần Anh xác nhận | `I-1` đến `I-16` | Mục 11 của plan |
| Định danh thừa hưởng từ SAD | `Q1` đến `Q12`; `X-1` đến `X-10`; mã WBS như `E3`; `OW-nn`; `PD-nn`; `OP-nn`; `Bảng G4-2` | SAD-PSIM-001 |
| Mã của báo cáo review | `P-01` đến `P-16`; `K-01` đến `K-10`; `D-1` đến `D-7` | REV-PSIM-001 |

Theo Bảng 0-2, định danh của plan và của SAD không trùng dạng: bảng của SAD có chữ cái của chương, bảng của plan chỉ có số. Số của bảng và hình đi theo nội dung, không theo file, nên không đổi khi một file bị chia tiếp.

Bản 0.2 thêm một quy tắc cho số mới. Bảng hoặc hình thêm vào giữa tài liệu nhận số kế tiếp của cả bộ, không chen số và không đánh số lại. Lý do: mã `R0-01 của Bảng 14` đã nằm trong lời giao việc, trong báo cáo review và trong SAD; đánh số lại sẽ làm mọi chỗ dẫn đó sai. Hệ quả là dãy số không có lỗ hổng, nhưng Bảng 32, Bảng 33, Bảng 35 và Hình 14 đứng trước các số nhỏ hơn khi đọc theo thứ tự part.

## 4. Work plan

Bảng 0-3 liệt kê mười ba part theo thứ tự đọc. Cách đọc: cột Part là vị trí đọc; cột Creation Order là thứ tự viết; hai số này khác nhau ở mười part đầu, và bằng nhau ở ba part của Mục 13.

**Bảng 0-3 – Work plan của mười ba part**

| Part | File | Mục | Depends On | Creation Order | Trạng thái |
|---|---|---|---|---|---|
| 1 of 13 | `1_00_Tom_tat.md` | Tóm tắt, Mục lục, Cách đọc bộ file | Tất cả part khác | 10 of 13 | Bản 1.13, duyệt khi merge |
| 2 of 13 | `1_01_Muc_dich_pham_vi.md` | §1.1 đến §1.4 | — *(part nền)* | 1 of 13 | Bản 1.13, duyệt khi merge |
| 3 of 13 | `1_02_Cau_truc_monorepo.md` | §2.1 đến §2.4 | 1_01 | 2 of 13 | Bản 1.13, duyệt khi merge |
| 4 of 13 | `1_03_Claude_Code.md` | §3.1 đến §3.10 | 1_02 | 3 of 13 | Bản 1.13, duyệt khi merge |
| 5 of 13 | `1_04_Moi_truong_phat_trien.md` | §4.1 đến §4.5 | 1_02, 1_03 | 4 of 13 | Bản 1.13, duyệt khi merge |
| 6 of 13 | `1_05_Thu_tu_implement.md` | §5.1 đến §5.6 | 1_02, 1_04 | 5 of 13 | Bản 1.13, duyệt khi merge |
| 7 of 13 | `1_06_Build_va_dong_goi.md` | §6.1 đến §7.3 | 1_04, 1_05 | 6 of 13 | Bản 1.13, duyệt khi merge |
| 8 of 13 | `1_08_Trien_khai.md` | §8.1 đến §8.6 | 1_06 | 7 of 13 | Bản 1.13, duyệt khi merge |
| 9 of 13 | `1_09_Thu_thap_trace.md` | §9.1 đến §9.8 | 1_05 | 8 of 13 | Bản 1.13, duyệt khi merge |
| 10 of 13 | `1_10_Kiem_rui_ro_buoc_tiep_theo.md` | §10 đến §12, và Phụ lục A | Các part từ 1_01 đến 1_09 | 9 of 13 | Bản 1.13, duyệt khi merge |
| 11 of 13 | `1_11_Work_package_cua_R1.md` | §13.1 đến §13.4 | 1_05, 1_10 | 11 of 13 | Bản 1.13, duyệt khi merge |
| 12 of 13 | `1_12_Work_package_cua_R1_trace_toi_tuong_quan.md` | §13.5 đến §13.8 | 1_11 | 12 of 13 | Bản 1.13, duyệt khi merge |
| 13 of 13 | `1_13_Work_package_cua_R1_nhan_dien_toi_nghiem_thu.md` | §13.9 đến §13.12 | 1_11, 1_12 | 13 of 13 | Bản 1.13, duyệt khi merge |

Theo Bảng 0-3, part đọc đầu tiên là part viết cuối cùng của bản 0.1. Mọi part đã được duyệt ở bản 1.0 đến bản 1.12; lời văn của bản 1.13 được duyệt khi merge, theo PF-6; khi Anh sửa một điểm, tôi patch đúng part đó và thêm một dòng vào Revision History của nó.

## 5. Decision log

Ngày 2026-12-25, Anh đã duyệt cột "Đề xuất" của các quyết định D-1 đến D-7 trong báo cáo review REV-PSIM-001, trừ D-5; ở D-5, Anh chọn chỉ một admin duyệt nội dung 3GPP và duyệt pack. Các quyết định đó đóng năm điểm của Bảng 31. Cùng ngày, Anh duyệt cột "Đề xuất" của mười một điểm còn lại, và duyệt toàn bộ nội dung của SAD-PSIM-001 và IMP-PSIM-001.

Bảng 0-4 liệt kê các quyết định Anh đã chốt mà plan dựa vào trực tiếp. Cách đọc: cột cuối là nơi plan dùng quyết định đó. Các dòng Q và X chép từ decision log của SAD-PSIM-001; các dòng D chép từ Bảng RV-9 của REV-PSIM-001.

**Bảng 0-4 – Quyết định đã chốt mà plan dựa vào**

| ID | Quyết định | Dùng ở |
|---|---|---|
| Q6 | Hệ thống tự nhận cả hai kiểu đầu vào: một PCAP mỗi case, và một trace dài | Mục 9.1 |
| Q9 | Trace 5G SA thật có sẵn; trace lab là phương án dự phòng | Mục 9 |
| Q12 | Tài liệu dự án theo PROP-FM-001 và Long Document Structuring Method | Cả bộ |
| X-1 | Trace đầu vào là trace thô; Evidence Pack mặc định `pseudonymized` | Mục 3.2, Mục 8 |
| X-3 | Key NAS được hỗ trợ ở ba mức | Mục 9.5 |
| X-4 | Story của bảy miền mở rộng do tôi đề xuất, Anh duyệt | Mục 5.5 |
| X-5 | Stack ở Bảng 3 của ASB-PSIM-001 v0.2; chạy on-prem | Mục 4, Mục 6, Mục 8 |
| X-6 | AI client nối vào ứng dụng qua MCP server stdio, từ R2 | Mục 8.6 |
| X-7 | Giữ mã dự án PSIM | Document ID |
| X-8 | Trace mạng thật chỉ dùng model cục bộ, trừ khi Trace Custodian cho phép khác; trace lab được dùng model cloud | Mục 3.2, Mục 8.1 |
| X-9 | Failure trong phạm vi bắt đầu với reject và timeout của các procedure trong 11 cases | Mục 5.5, Mục 9 |
| D-1 | Duyệt I-2, I-3 và I-4 | Mục 2; Bảng 31 |
| D-2 | Vá SAD lên 0.2, với K-01 đến K-05 | Cả bộ, qua Parent Version |
| D-3 | Vá plan lên 0.2, với P-01 đến P-07 và các điểm nhỏ, sau SAD 0.2 | Bảng 35 |
| D-4 | Ghim Wireshark 4.6.11 cho R0; xét dòng 5.0 ở cổng G0 | Mục 4.1, Mục 6.1, Bảng 13 |
| D-5 | Chỉ một admin duyệt nội dung 3GPP và duyệt pack | Bảng 2, Bảng 15, Bảng 30, Mục 8.2 |
| D-6 | R1 lên production, kèm sao lưu tối thiểu ngay trong R1 | Bảng 13, Bảng 21, Mục 8.5 |
| D-7 | Viết work package của R1 ở cuối R0, trước cổng G0 | R0-18 ở Bảng 14 |
| I-1 đến I-16 | Duyệt cột "Đề xuất" của Bảng 31; ở I-7, kho Git là GitHub `hoannd/4gs-5gs-procedure-visualizer` | Bảng 31 |
| QD-1 đến QD-13 | Duyệt đề xuất cho mười ba chỗ lệch với quy ước, ở Bảng 2 của PLAN-PSIM-001 | Cả bộ, qua NC-PSIM-001 |
| ADR-9 | Duyệt cả mười điểm H-1 đến H-10 của ADR-PSIM-009; điểm H-9 đổi cách chạy của `make up` | Mục 4.2 |
| W-1 đến W-11 | Duyệt 97 work package của R1 và mười một chỗ khác plan ở Bảng 39, ngày 2026-12-29; gồm trạng thái "xong, chờ trace" cho tối đa bảy biến thể | Mục 13 |
| G0 | Đóng cổng G0 ngày 2026-12-29: R0 đạt; QR-02 giữ 10 phút cho 1 GB; giữ Wireshark 4.6.11; PD-06, PD-12 và phần R1 của PD-11 theo SAD; gia hạn EXC-013 tới cổng G1. Chi tiết ở decision log của SAD, G0-1 đến G0-5 | Mục 4.1, Bảng 31, Bảng 34, Bảng 40 |
| ADR-16 | Duyệt cả bảy điểm K-1 đến K-7 của ADR-PSIM-016, ngày 2026-12-29 | Bảng 17, Mục 7.2, Mục 8.3, Mục 8.5 |
| ADR-20 | Duyệt cả tám điểm KB-1 đến KB-8 của ADR-PSIM-020, ngày 2026-12-29; điểm KB-8 thêm việc cho R1-18b | Bảng 47 |
| ADR-33 | Duyệt cả bốn điểm K-1 đến K-4 của ADR-PSIM-033, ngày 2026-12-30; ADR này theo điểm N-3 của ADR-PSIM-031, là điểm mở work package R1-06c | Bảng 38, Bảng 43 |
| QR-02 | Duyệt TST-PSIM-004 bản 1.1, và sửa cả hai stage S2 và S3 bằng R1-09f và R1-09g, ngày 2026-12-30 | Bảng 38, Bảng 43 |
| ADR-54 | Duyệt cả tám điểm P-1 đến P-8 của ADR-PSIM-054, và thêm lệnh xoá trace vào R1 bằng R1-13e, ngày 2026-12-30 | Bảng 38, Bảng 45, Bảng 48 |
| ADR-63 | Duyệt cả sáu điểm PC-1 đến PC-6 của ADR-PSIM-063, ngày 2026-12-31; điểm PC-4 đổi tuỳ chọn của gói mang đi | Mục 7.1, Bảng 45 |
| CL-1 | Classification của SAD và IMP là Public, vì repo ở chế độ public theo chủ ý của Owner, ngày 2026-12-31; được duyệt khi merge, theo PF-6 | Front matter của cả bộ |
| ADR-70 | Duyệt bảy điểm CI-1 đến CI-7 của ADR-PSIM-070, ngày 2026-12-31; ba điểm CI-8 đến CI-10 được duyệt khi merge ADR, theo PF-6 | Mục 2.1, Mục 6.2, Bảng 18 |
| ADR-95 | Duyệt cả bảy điểm SV-1 đến SV-7 của ADR-PSIM-095, ngày 2027-01-01; điểm SV-2 chốt cách cập nhật staging | Mục 8.3, Mục 8.5 |
| APR-1 | Duyệt toàn bộ nội dung bản 0.2 của SAD-PSIM-001 và IMP-PSIM-001; phát hành thành bản 1.0 | Cả bộ |

Theo Bảng 0-4, quyết định có ảnh hưởng rộng nhất tới cách dùng Claude Code là X-8. Nó quyết định Claude Code được thấy dữ liệu nào. Trong nhóm mới, D-5 có ảnh hưởng dài nhất: từ đây mọi việc duyệt đều qua một người.

## 6. Lịch sử phiên bản của cả bộ

Bảng 0-5 ghi các phiên bản của cả bộ. Cách đọc: mỗi phiên bản phát hành có một dòng; mọi part mang cùng số phiên bản.

**Bảng 0-5 – Phiên bản của bộ tài liệu**

| Version | Date | Nội dung | Driver |
|---|---|---|---|
| 0.1 | 2026-11-30 | Bản nháp đầu: file band-0 và mười part | Owner instruction |
| 0.2 | 2026-12-25 | Bản vá theo báo cáo review: mười sáu phát hiện P-01 đến P-16; đồng bộ với SAD-PSIM-001 v0.2; thêm bốn bảng và một hình | D-1 đến D-7 |
| 1.0 | 2026-12-25 | Phê duyệt lần đầu. Nội dung plan không đổi so với bản 0.2; chỉ sửa các câu nói về trạng thái duyệt và Bảng 31 | Owner approval 2026-12-25 |
| 1.1 | 2026-12-25 | Theo NC-PSIM-001: Python 3.14, `test/`, tên nhánh, commit và port, GitHub Actions, thư mục của `docs/` và `deploy/`. Thứ tự và nội dung của work package không đổi | QD-3 đến QD-12 |
| 1.2 | 2026-12-28 | Theo ADR-PSIM-009: `make up` chạy image và file Compose của `staging`; Hình 5 vẽ lại. Các part khác chỉ đồng bộ phiên bản | ADR-PSIM-009 |
| 1.3 | 2026-12-29 | Thêm Mục 13, work package của R1, ở ba part mới. Các part khác chỉ đồng bộ phiên bản; part 1_05 thêm chỗ trỏ tới Mục 13 | R0-18; Owner approval 2026-12-29 |
| 1.4 | 2026-12-29 | Ghi các quyết định của cổng G0. Work package không đổi | Cổng G0 |
| 1.5 | 2026-12-30 | Theo ADR-PSIM-016: image `psim-keycloak`, bố cục gói, lệnh cài đặt và nâng cấp. Theo ADR-PSIM-020: R1-18b có thêm việc. 4 part đổi nội dung, 2 part ghi lại việc duyệt, các part khác chỉ đồng bộ phiên bản | ADR-PSIM-016, ADR-PSIM-020 |
| 1.6 | 2026-12-30 | Theo ADR-PSIM-033: thêm work package R1-06c, nên R1 có 98 work package. 3 part đổi nội dung, 2 part ghi lại việc duyệt, các part khác chỉ đồng bộ phiên bản | ADR-PSIM-033 |
| 1.7 | 2026-12-30 | Sau phép đo QR-02: thêm R1-09f và R1-09g, nên R1 có 100 work package. 3 part đổi nội dung, 2 part ghi lại việc duyệt, các part khác chỉ đồng bộ phiên bản | TST-PSIM-004 bản 1.1 |
| 1.8 | 2026-12-30 | Thêm R1-13e, lệnh xoá trace, nên R1 có 101 work package. 3 part đổi nội dung, 2 part ghi lại việc duyệt, các part khác chỉ đồng bộ phiên bản | ADR-PSIM-054, Mục 6 |
| 1.9 | 2026-12-31 | Tuỳ chọn của gói mang đi bỏ mọi IE khỏi các Spec Entry, thay cho bỏ thư mục `spec/`. 2 part đổi nội dung, 2 part ghi lại việc duyệt, các part khác chỉ đồng bộ phiên bản | ADR-PSIM-063, điểm PC-4 |
| 1.10 | 2026-12-31 | Classification đổi từ Internal thành Public, theo SAD-PSIM-001 bản 1.24. 2 part ghi lại việc đổi; các part khác chỉ đổi front matter | Owner instruction |
| 1.11 | 2026-12-31 | Theo ADR-PSIM-070: năm pipeline của CI, các bước chạy song song, lúc chạy của bước đầu cuối. 2 part đổi nội dung, 2 part ghi lại việc duyệt, các part khác chỉ đồng bộ phiên bản | ADR-PSIM-070 |
| 1.12 | 2026-12-31 | Sửa phép kiểm của R1-19c: request và response của SBI là hai bước. 1 part đổi nội dung, 2 part ghi lại việc duyệt, các part khác chỉ đồng bộ phiên bản | Lời văn đề xuất, chưa có ADR; theo ADR-PSIM-079, Mục 4 |
| 1.13 | 2027-01-02 | Theo ADR-PSIM-095: cài, sửa và nâng cấp máy chủ bằng một lệnh; staging được cập nhật bằng tay. 1 part đổi nội dung, 2 part ghi lại việc duyệt, các part khác chỉ đồng bộ phiên bản | ADR-PSIM-095 |

Theo Bảng 0-5, bộ tài liệu có mười sáu phiên bản. Bản 1.0 là đường gốc để implement. Bản 0.2 đi theo cách patch-don't-rewrite: mọi part đều có đổi nội dung, và mỗi part ghi thay đổi của riêng nó ở Revision History. Bản 1.3 đến từ R0-18, với work package của R1. Bản 1.4 ghi kết quả của cổng G0. Bản 1.5 theo hai ADR của đợt 1 giai đoạn R1. Bản 1.6 thêm work package R1-06c. Bản 1.7 thêm R1-09f và R1-09g. Bản 1.8 thêm R1-13e. Bản 1.9 đổi tuỳ chọn của gói mang đi. Bản 1.10 đổi mức phân loại thành Public. Bản 1.11 đổi thứ tự của các job CI. Bản 1.12 sửa phép kiểm của R1-19c. Bản 1.13 thêm cách cài và cập nhật máy chủ bằng một lệnh. Bản kế tiếp dự kiến đến từ R1-25b, với work package của R2.

## 7. Phép kiểm tuân thủ

Mục này ghi kết quả các phép kiểm chạy trước khi giao. Bảng 0-6 nêu sáu phép kiểm C1 đến C6 của phương pháp. Cách đọc: cột "Cách kiểm" nêu điều script đã đo.

**Bảng 0-6 – Sáu phép kiểm C1 đến C6**

| Mã | Phép kiểm | Cách kiểm | Kết quả |
|---|---|---|---|
| C1 | Thứ tự thư mục trùng mục lục | Sắp 14 tên file theo bảng chữ cái, so với thứ tự đọc | Đạt |
| C2 | Trường vị trí có độ rộng đều | Mọi tên file có một chữ số band và hai chữ số vị trí | Đạt |
| C3 | Mỗi file chỉ chứa mục liền kề | Mười ba mục thuộc các dãy liền nhau; Mục 13 chia theo mục con cho ba file, không mục con nào nằm ở hai file | Đạt |
| C4 | Không file nào vượt trần | File dài nhất là `1_05_Thu_tu_implement.md`, có 3906 từ ngoài mã và diagram; trần tôi đặt là 5000 | Đạt |
| C5 | File band-0 giữ nội dung quản trị | Có đủ năm mục mà mức S3 yêu cầu: quy ước front matter, quy ước tên, work plan, decision log, lịch sử phiên bản | Đạt |
| C6 | Mọi ID của bảng và hình được định nghĩa một lần | 49 bảng và 17 hình; registry sinh từ chính các file | Đạt |

Theo Bảng 0-6, cả sáu phép kiểm đều đạt. Phép C6 chỉ bắt buộc từ mức S4; tôi vẫn làm ID registry, vì bộ tài liệu có hơn ba mươi bảng và hình, là ngưỡng mà phương pháp nêu.

Ngoài sáu phép trên, script còn chạy các phép kiểm hình thức sau. Chúng kiểm hình thức, không kiểm nội dung; chúng không thay được việc Anh đọc và duyệt.

- Đạt: Số bảng là dãy 1 đến 49, không trùng và không có lỗ hổng.
- Đạt: Số hình là dãy 1 đến 17, không trùng và không có lỗ hổng.
- Đạt: Mỗi caption đứng ngay trên bảng hoặc hình của nó.
- Đạt: Mỗi bảng và hình được giới thiệu bằng ID trước khi xuất hiện.
- Đạt: Mỗi bảng và hình có đoạn tổng hợp dẫn ID ngay sau.
- Đạt: Không bảng hoặc hình nào trong thân tài liệu thiếu caption.
- Đạt: Mọi bảng có số cột nhất quán.
- Đạt: Số khối Mermaid bằng số hình.
- Đạt: Nhãn Mermaid theo luật an toàn.
- Đạt: Mọi chỗ dẫn tới Bảng trỏ tới ID có thật, kể cả bảng của SAD 0.2.
- Đạt: Mọi chỗ dẫn tới Hình trỏ tới ID có thật, kể cả hình của SAD 0.2.
- Đạt: Mọi chỗ dẫn tới Mục trỏ tới tiêu đề có thật.
- Đạt: Mục lục ở part 1 khớp tiêu đề và file thật.
- Đạt: Mọi khối Mermaid qua trình phân tích cú pháp.
- Đạt: Front matter của mười ba part có đủ trường, và mang Version 1.13 cùng Parent Version 1.30.
- Đạt: Không part nào được viết trước part nó phụ thuộc.
- Đạt: Creation Order là một hoán vị của 1 đến N.

Bản 0.2 thêm bảy phép kiểm về nội dung:

- Đạt: Bảng 14 và Hình 7 nêu cùng một tập phụ thuộc giữa các work package, và tập đó không có vòng.
- Đạt: Thứ tự làm một mình ở Mục 5.3 thoả mọi phụ thuộc của Bảng 14.
- Đạt: Danh sách hạng mục WBS ở Bảng 13 khớp Bảng G4-2 của SAD 0.2, gồm 56 hạng mục.
- Đạt: Mọi khối JSON, YAML và TOML đọc được; hai script hook qua phép kiểm cú pháp của bash.
- Đạt: Script `stop-check.sh` thoát với mã 0 khi `stop_hook_active` là `true`, và với mã 2 khi `make check` trượt; `protect-paths.sh` chặn đúng hai nhóm đường dẫn.
- Đạt: Dockerfile ở Mục 6.1 build xong trong container sạch, trừ bước tải mã nguồn, là bước chưa chạy.
- Đạt: Mười sáu mã P của REV-PSIM-001 đều có dòng ở Bảng 35.

## 8. ID registry

Bảng 0-7 liệt kê mọi bảng và hình của mười ba part, kèm file chứa nó. Registry được sinh tự động từ các file, nên không lệch so với nội dung. Cách đọc: tìm theo ID; cột cuối là file cần mở.

**Bảng 0-7 – ID registry của bảng và hình**

| ID | Tên | File |
|---|---|---|
| Bảng 1 | Năm nhãn bằng chứng của plan | `1_01_Muc_dich_pham_vi.md` |
| Bảng 2 | Sáu giả định của plan | `1_01_Muc_dich_pham_vi.md` |
| Bảng 3 | Thư mục cấp cao, vai trò và nguồn | `1_02_Cau_truc_monorepo.md` |
| Bảng 4 | Sáu lựa chọn về công cụ của repo | `1_02_Cau_truc_monorepo.md` |
| Bảng 5 | File cấu hình của Claude Code trong repo | `1_03_Claude_Code.md` |
| Bảng 6 | CLAUDE.md theo thư mục | `1_03_Claude_Code.md` |
| Bảng 7 | Ba hook của repo | `1_03_Claude_Code.md` |
| Bảng 8 | Chế độ quyền theo giai đoạn | `1_03_Claude_Code.md` |
| Bảng 9 | Sáu skill của dự án | `1_03_Claude_Code.md` |
| Bảng 10 | Năm subagent của dự án | `1_03_Claude_Code.md` |
| Bảng 11 | Công cụ của môi trường phát triển | `1_04_Moi_truong_phat_trien.md` |
| Bảng 12 | Các lệnh make của repo | `1_04_Moi_truong_phat_trien.md` |
| Bảng 13 | Sáu release, hạng mục WBS và cổng duyệt | `1_05_Thu_tu_implement.md` |
| Bảng 14 | Work package của R0 | `1_05_Thu_tu_implement.md` |
| Bảng 15 | Ba chuỗi của R1: phép kiểm và phụ thuộc ngoài | `1_05_Thu_tu_implement.md` |
| Bảng 16 | Sáu nhóm việc của R2 | `1_05_Thu_tu_implement.md` |
| Bảng 17 | Tám sản phẩm của việc build | `1_06_Build_va_dong_goi.md` |
| Bảng 18 | Tám bước của CI: khi nào chạy và chặn gì | `1_06_Build_va_dong_goi.md` |
| Bảng 19 | Ba loại gói của dự án | `1_06_Build_va_dong_goi.md` |
| Bảng 20 | Bốn môi trường và dữ liệu được phép | `1_08_Trien_khai.md` |
| Bảng 21 | Triển khai theo release | `1_08_Trien_khai.md` |
| Bảng 22 | Nhu cầu trace theo release | `1_09_Thu_thap_trace.md` |
| Bảng 23 | Mười một scenario, biến thể và khả năng của lab | `1_09_Thu_thap_trace.md` |
| Bảng 24 | Năm nguồn trace | `1_09_Thu_thap_trace.md` |
| Bảng 25 | Giao diện, giao thức và cổng cần bắt | `1_09_Thu_thap_trace.md` |
| Bảng 26 | Hai chế độ bảo mật khi tạo trace lab | `1_09_Thu_thap_trace.md` |
| Bảng 27 | Công thức gợi ý cho các biến thể P1, theo scenario | `1_09_Thu_thap_trace.md` |
| Bảng 28 | Thứ tự thu thập trace | `1_09_Thu_thap_trace.md` |
| Bảng 29 | Mười lớp kiểm: lệnh, người chạy, thời điểm | `1_10_Kiem_rui_ro_buoc_tiep_theo.md` |
| Bảng 30 | Rủi ro riêng của plan | `1_10_Kiem_rui_ro_buoc_tiep_theo.md` |
| Bảng 31 | Điểm cần Anh xác nhận | `1_10_Kiem_rui_ro_buoc_tiep_theo.md` |
| Bảng 32 | Nguồn spec trong kho và thời điểm cần | `1_04_Moi_truong_phat_trien.md` |
| Bảng 33 | Chín số đo của R0, dữ liệu để đo và quyết định đi kèm | `1_05_Thu_tu_implement.md` |
| Bảng 34 | Quyết định và đầu vào của SAD, xếp theo mốc của R0 đến R2 | `1_10_Kiem_rui_ro_buoc_tiep_theo.md` |
| Bảng 35 | Mười sáu phát hiện của báo cáo review và chỗ đã vá | `1_00_Tom_tat.md` |
| Bảng 36 | Cỡ của work package: R0 đã làm và R1 dự kiến | `1_11_Work_package_cua_R1.md` |
| Bảng 37 | Tám nhóm work package của R1 | `1_11_Work_package_cua_R1.md` |
| Bảng 38 | Sáu đợt làm việc của R1 | `1_11_Work_package_cua_R1.md` |
| Bảng 39 | Mười một chỗ khác plan, đã duyệt | `1_11_Work_package_cua_R1.md` |
| Bảng 40 | Quyết định về work package của R1 | `1_11_Work_package_cua_R1.md` |
| Bảng 41 | Work package khởi động và trace | `1_12_Work_package_cua_R1_trace_toi_tuong_quan.md` |
| Bảng 42 | Work package của quyền, audit và sao lưu | `1_12_Work_package_cua_R1_trace_toi_tuong_quan.md` |
| Bảng 43 | Work package của phần đọc trace | `1_12_Work_package_cua_R1_trace_toi_tuong_quan.md` |
| Bảng 44 | Work package của adapter và tương quan | `1_12_Work_package_cua_R1_trace_toi_tuong_quan.md` |
| Bảng 45 | Work package của nhận diện, bind, riêng tư và duyệt | `1_13_Work_package_cua_R1_nhan_dien_toi_nghiem_thu.md` |
| Bảng 46 | Work package của spec, nội dung và nhãn | `1_13_Work_package_cua_R1_nhan_dien_toi_nghiem_thu.md` |
| Bảng 47 | Work package của Viewer và Studio | `1_13_Work_package_cua_R1_nhan_dien_toi_nghiem_thu.md` |
| Bảng 48 | Work package của phần kiểm và phát hành | `1_13_Work_package_cua_R1_nhan_dien_toi_nghiem_thu.md` |
| Bảng 49 | Lệnh mới mà các phép kiểm cần | `1_13_Work_package_cua_R1_nhan_dien_toi_nghiem_thu.md` |
| Hình 1 | Vị trí của plan trong bộ tài liệu dự án | `1_01_Muc_dich_pham_vi.md` |
| Hình 2 | Hướng phụ thuộc giữa các gói của monorepo | `1_02_Cau_truc_monorepo.md` |
| Hình 3 | Ba lớp chặn giữ trace thật ngoài tầm Claude Code | `1_03_Claude_Code.md` |
| Hình 4 | Vòng làm việc của một work package với Claude Code | `1_03_Claude_Code.md` |
| Hình 5 | Môi trường phát triển trên một máy | `1_04_Moi_truong_phat_trien.md` |
| Hình 6 | Khuôn tám bước để implement một component | `1_05_Thu_tu_implement.md` |
| Hình 7 | Phụ thuộc giữa các work package của R0 | `1_05_Thu_tu_implement.md` |
| Hình 8 | Ba chuỗi việc của R1 và các điểm gặp | `1_05_Thu_tu_implement.md` |
| Hình 9 | Tám bước build và kiểm trong CI | `1_06_Build_va_dong_goi.md` |
| Hình 10 | Từ tag phát hành tới gói đã kiểm | `1_06_Build_va_dong_goi.md` |
| Hình 11 | Mười hai bước cài đặt lần đầu trên máy chủ on-prem | `1_08_Trien_khai.md` |
| Hình 12 | Chọn nguồn trace cho một biến thể | `1_09_Thu_thap_trace.md` |
| Hình 13 | Vòng đời của một trace lab | `1_09_Thu_thap_trace.md` |
| Hình 14 | Đường đi của một spec, từ trang nguồn tới Spec Entry | `1_04_Moi_truong_phat_trien.md` |
| Hình 15 | Tám nhóm việc của R1 và hướng phụ thuộc chính | `1_11_Work_package_cua_R1.md` |
| Hình 16 | Chuỗi dài nhất của R1, mười sáu work package | `1_11_Work_package_cua_R1.md` |
| Hình 17 | Đường đi tới mức 10 phút cho 1 GB | `1_12_Work_package_cua_R1_trace_toi_tuong_quan.md` |

Theo Bảng 0-7, bộ tài liệu có 49 bảng và 17 hình, và mỗi ID chỉ được định nghĩa một lần.

---

*Hết file band-0. Chỉ các dòng trong Bảng 0-4 là đã chốt.*
