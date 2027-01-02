# Khung quản trị của bộ tài liệu SAD-PSIM-001

## Document Control

Khối dưới đây theo định dạng lõi của PROP-FM-001 §6.2. File này là file band-0 theo Long Document Structuring Method. Nó không phải là một Part, nên không mang khối EXT-PART.

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Khung quản trị bộ tài liệu |
| Version | 1.30 |
| Status | Approved |
| Date | 2027-01-02 |
| Classification | Public |
| Phase | — *(chưa xác định; dự án chưa có mô hình phase)* |
| Abstraction Level | — *(không áp dụng; file quản trị của bộ tài liệu)* |
| Owner | Platform Architect (Hoan) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan) |
| Writing Convention | Tiếng Việt kỹ thuật, câu ngắn; thuật ngữ 3GPP và tên công cụ giữ nguyên tiếng Anh |
| Naming Convention | Long Document Structuring Method v0.1; quy tắc tên file ở Mục 3 của file này |
| Revision Method | patch-don't-rewrite |

*Context.* File này giữ nội dung quản trị của bộ tài liệu: quy ước, work plan, decision log và ID registry. Nội dung kiến trúc nằm ở 50 file part. File này đổi sau mỗi phiên làm việc; các file part thì không.

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản đầu — quy ước, work plan cho 50 part, decision log, ID registry | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Thêm D-1 đến D-7 vào decision log; thêm Bảng 0-8; chạy lại các phép kiểm; đo lại số từ; sinh lại registry | D-2 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | Ghi lần phê duyệt vào decision log, Bảng 0-1 và Bảng 0-5 | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-25 | Author Agent (Claude) | Thêm dòng QD vào decision log, dòng 1.1 vào Bảng 0-5; cập nhật Bảng 0-1 và K-10 | QD-1 đến QD-13 | Platform Architect (Hoan) |
| 1.2 | 2026-12-25 | Author Agent (Claude) | Thêm dòng ADR-1 vào decision log, dòng 1.2 vào Bảng 0-5; cập nhật Bảng 0-1 | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.3 | 2026-12-28 | Author Agent (Claude) | Thêm dòng ADR-5 vào decision log, dòng 1.3 vào Bảng 0-5; cập nhật Bảng 0-1 và danh mục bảng | ADR-PSIM-005 | Platform Architect (Hoan) |
| 1.4 | 2026-12-28 | Author Agent (Claude) | Thêm dòng ADR-4 vào decision log, dòng 1.4 vào Bảng 0-5; cập nhật Bảng 0-1 | ADR-PSIM-004 | Platform Architect (Hoan) |
| 1.5 | 2026-12-28 | Author Agent (Claude) | Thêm dòng ADR-7 vào decision log, dòng 1.5 vào Bảng 0-5; cập nhật Bảng 0-1 | ADR-PSIM-007 | Platform Architect (Hoan) |
| 1.6 | 2026-12-28 | Author Agent (Claude) | Thêm dòng ADR-6 vào decision log, dòng 1.6 vào Bảng 0-5; cập nhật Bảng 0-1 và danh mục bảng | ADR-PSIM-006 | Platform Architect (Hoan) |
| 1.7 | 2026-12-28 | Author Agent (Claude) | Thêm dòng ADR-2 vào decision log, dòng 1.7 vào Bảng 0-5; cập nhật Bảng 0-1 và danh mục bảng | ADR-PSIM-002 | Platform Architect (Hoan) |
| 1.8 | 2026-12-28 | Author Agent (Claude) | Thêm dòng ADR-9 vào decision log, dòng 1.8 vào Bảng 0-5; cập nhật Bảng 0-1 | ADR-PSIM-009 | Platform Architect (Hoan) |
| 1.9 | 2026-12-28 | Author Agent (Claude) | Thêm dòng ADR-10 vào decision log, dòng 1.9 vào Bảng 0-5; cập nhật Bảng 0-1 | ADR-PSIM-010 | Platform Architect (Hoan) |
| 1.10 | 2026-12-28 | Author Agent (Claude) | Thêm dòng ADR-3 vào decision log, dòng 1.10 vào Bảng 0-5; cập nhật Bảng 0-1 | ADR-PSIM-003 | Platform Architect (Hoan) |
| 1.11 | 2026-12-28 | Author Agent (Claude) | Thêm dòng ADR-12 vào decision log, dòng 1.11 vào Bảng 0-5; cập nhật Bảng 0-1 | ADR-PSIM-012 | Platform Architect (Hoan) |
| 1.12 | 2026-12-28 | Author Agent (Claude) | Thêm dòng ADR-8 vào decision log, dòng 1.12 vào Bảng 0-5; cập nhật Bảng 0-1 | ADR-PSIM-008 | Platform Architect (Hoan) |
| 1.13 | 2026-12-28 | Author Agent (Claude) | Thêm dòng ADR-13 vào decision log, dòng 1.13 vào Bảng 0-5; cập nhật Bảng 0-1 | ADR-PSIM-013, T-1 | Platform Architect (Hoan) |
| 1.14 | 2026-12-28 | Author Agent (Claude) | Cập nhật dòng ADR-13 ở decision log, dòng 1.14 vào Bảng 0-5; cập nhật Bảng 0-1 | ADR-PSIM-013 | Platform Architect (Hoan) |
| 1.15 | 2026-12-28 | Author Agent (Claude) | Thêm dòng ADR-14 vào decision log, dòng 1.15 vào Bảng 0-5; cập nhật Bảng 0-1 | ADR-PSIM-014 | Platform Architect (Hoan) |
| 1.16 | 2026-12-29 | Author Agent (Claude) | Thêm dòng ADR-15 vào decision log, dòng 1.16 vào Bảng 0-5; cập nhật Bảng 0-1 | ADR-PSIM-015 | Platform Architect (Hoan) |
| 1.17 | 2026-12-29 | Author Agent (Claude) | Thêm dòng ADR-1b vào decision log, dòng 1.17 vào Bảng 0-5; cập nhật Bảng 0-1 và số phép thử của lược đồ | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.18 | 2026-12-29 | Author Agent (Claude) | Thêm dòng G0-1 đến G0-5 vào decision log, dòng 1.18 vào Bảng 0-5; cập nhật Bảng 0-1 | Cổng G0 | Platform Architect (Hoan) |
| 1.19 | 2026-12-29 | Author Agent (Claude) | Thêm dòng REV-1 vào decision log, dòng 1.19 vào Bảng 0-5; cập nhật Bảng 0-1, Bảng 0-8, phép kiểm C6 và registry | K-07, K-09, K-10 | Platform Architect (Hoan) |
| 1.20 | 2026-12-30 | Author Agent (Claude) | Thêm sáu dòng ADR-16 đến ADR-25 vào decision log, dòng 1.20 vào Bảng 0-5; cập nhật Bảng 0-1 và tên Bảng C3-7 trong registry | ADR-PSIM-016, 017, 019, 020, 024, 025 | Platform Architect (Hoan) |
| 1.21 | 2026-12-30 | Author Agent (Claude) | Thêm hai mươi dòng ADR-26 đến ADR-45 vào decision log, dòng 1.21 vào Bảng 0-5; cập nhật Bảng 0-1 và tên Bảng Z2-1 trong registry | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | Thêm tám dòng ADR-46 đến ADR-54 vào decision log, dòng 1.22 vào Bảng 0-5; cập nhật Bảng 0-1; thêm Bảng C9-7 vào registry | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | Thêm mười một dòng ADR-55 đến ADR-65 vào decision log, dòng 1.23 vào Bảng 0-5; cập nhật Bảng 0-1; thêm Bảng C9-8 vào registry và sửa số bảng ở câu sau Bảng 0-7 | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Thêm dòng CL-1 vào decision log, dòng 1.24 vào Bảng 0-5; Bảng 0-1 ghi thêm Classification là Public | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Thêm bảy dòng ADR-66 đến ADR-69 và ADR-71 đến ADR-73 vào decision log, dòng 1.25 vào Bảng 0-5; cập nhật Bảng 0-1 | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | Thêm mười bốn dòng ADR-74 đến ADR-85, ADR-87 và ADR-88 vào decision log, dòng 1.26 vào Bảng 0-5; cập nhật Bảng 0-1; đổi tên Bảng Z3-4 và thêm Bảng D2-8 trong registry, sửa số bảng ở câu sau Bảng 0-7 | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Thêm dòng ADR-86 vào decision log, dòng 1.27 vào Bảng 0-5; cập nhật Bảng 0-1 | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Thêm ba dòng ADR-89 đến ADR-91 vào decision log, bổ sung dòng ADR-87, thêm dòng 1.28 vào Bảng 0-5; cập nhật Bảng 0-1 | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Thêm ba dòng ADR-92 đến ADR-94 vào decision log, dòng 1.29 vào Bảng 0-5; cập nhật Bảng 0-1 | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Thêm hai dòng ADR-95 và ADR-96 vào decision log, dòng 1.30 vào Bảng 0-5; cập nhật Bảng 0-1 | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---

## 1. Mục đích và cách dùng file này

File này trả lời bốn câu hỏi về bộ tài liệu, không phải về hệ thống: các file được đặt tên thế nào, file nào đã viết xong, quyết định nào đã chốt, và bảng hay hình nào nằm ở đâu.

Người đọc kiến trúc bắt đầu từ `A01_Tom_tat_dieu_hanh.md`. Người bảo trì tài liệu bắt đầu từ file này. Thư mục `SAD-PSIM-001/` sắp theo tên file trùng với thứ tự đọc; file này đứng đầu vì tên bắt đầu bằng `00`.

## 2. Quy ước front matter

Mục này ghi các giá trị dùng chung, để mỗi file part không phải giải thích lại.

Bảng 0-1 liệt kê các trường và giá trị dùng chung của bộ tài liệu. Cách đọc: cột cuối cho biết trường đó giống nhau ở mọi file hay đổi theo file.

**Bảng 0-1 – Giá trị front matter của bộ tài liệu**

| Trường | Giá trị | Phạm vi |
|---|---|---|
| Document ID | SAD-PSIM-001 | Giống nhau. Anh đã chốt ở X-7 ngày 2026-11-28 |
| Document Class | Design | Giống nhau |
| Classification | Public | Giống nhau; từ bản 1.24, theo CL-1. Tới bản 1.23 là Internal |
| Version | 1.30 | Giống nhau; cả bộ có một phiên bản, theo PROP-FM-001 §7.4 |
| Status | Approved | Giống nhau; Anh duyệt bản 1.0, bản 1.1 và các thay đổi của bản 1.2 ngày 2026-12-25; các thay đổi của bản 1.3, bản 1.4, bản 1.5, bản 1.6, bản 1.7, bản 1.8, bản 1.9, bản 1.10, bản 1.11, bản 1.12, bản 1.13, bản 1.14 và bản 1.15 ngày 2026-12-28; các thay đổi của bản 1.16, bản 1.17, bản 1.18 và bản 1.19 ngày 2026-12-29; các quyết định của bản 1.20 cùng ngày, và lời văn của bản đó ngày 2026-12-30, khi merge; các quyết định của bản 1.21 ngày 2026-12-29 và 2026-12-30, và lời văn của bản đó ngày 2026-12-30, khi merge; các quyết định của bản 1.22 ngày 2026-12-30, và lời văn của bản đó cùng ngày, khi merge; các quyết định của bản 1.23 ngày 2026-12-30 và 2026-12-31, và lời văn của bản đó ngày 2026-12-31, khi merge; bản 1.24 ngày 2026-12-31, khi merge; các quyết định của bản 1.25 cùng ngày, và lời văn của bản đó cùng ngày, khi merge; các quyết định của bản 1.26 cùng ngày, và lời văn của bản đó cùng ngày, khi merge; các quyết định của bản 1.27 cùng ngày, và lời văn của bản đó cùng ngày, khi merge; các quyết định của bản 1.28 cùng ngày, và lời văn của bản đó ngày 2027-01-01, khi merge; các quyết định của bản 1.29 ngày 2027-01-01, và lời văn của bản đó cùng ngày, khi merge; các quyết định của bản 1.30 ngày 2027-01-01 và 2027-01-02, và lời văn của bản đó được duyệt khi merge, theo PF-6 |
| Part | Vị trí đọc, dạng n of 50 | Đổi theo file |
| Sections In This Part | Dải mục con của file | Đổi theo file |
| Depends On | Các part phải viết trước, ghi bằng mã file | Đổi theo file |
| Creation Order | Thứ tự viết, dạng n of 50 | Đổi theo file |
| Revision History | Bản đầy đủ ở `A01`; file khác chỉ giữ dòng của riêng mình | Theo PROP-FM-001 §7.4 và §15.4 |

Theo Bảng 0-1, một file chỉ khác file khác ở bốn trường EXT-PART. Số Part là vị trí đọc; thứ tự viết nằm ở Creation Order.

## 3. Quy ước tên file và định danh

Mục này cố định cách đặt tên, để thứ tự viết không bao giờ lọt vào tên file.

**Tên file.** Tên có bốn trường: `<band><vị trí hai chữ số><hậu tố>_<Chủ_đề>.md`. Band là một chữ cái: A đến G cho nội dung, Z cho phụ lục, `00` cho file này. Vị trí là số chương đầu tiên mà file chứa. Hậu tố `a`, `b`, `c` chỉ dùng khi một chương được chia thành nhiều file. Tên file không đổi vì lý do thứ tự viết, và không mang hậu tố trạng thái.

**Định danh trong nội dung.** Bảng 0-2 liệt kê các loại định danh. Cách đọc: cột giữa là dạng viết, cột cuối là nơi định nghĩa.

**Bảng 0-2 – Các loại định danh trong bộ tài liệu**

| Loại | Dạng viết | Nơi định nghĩa |
|---|---|---|
| Chương và mục con | `C.4`, `C.4.3` | Mục lục đã duyệt, ASB-PSIM-001 v0.2 Mục 13 |
| Bảng và hình | `Bảng C4-2`, `Hình C4-1`; số chạy theo chương | Mục 8 của file này |
| Yêu cầu | `FR-nn`, `QR-nn`, `CR-nn`, `AS-nn` | Chương A.4 |
| Nguyên tắc và quyết định kiến trúc | `N1` đến `N5`; `AD-nn` | Chương B.1 |
| Quyết định của Owner | `Q1` đến `Q12`; `X-1` đến `X-10`; `D-1` đến `D-7` | Mục 5 của file này |
| Phát hiện của báo cáo review | `K-nn` cho SAD; `P-nn` cho IMP | REV-PSIM-001 |
| Rủi ro và điểm mở | `R-nn`, `OP-nn` | Chương G.5 |
| Quyết định chờ duyệt; việc cần Owner cung cấp | `PD-nn`; `OW-nn` | Chương G.5 |
| Biến thể | Số case kèm chữ cái, ví dụ `6a`; có tiền tố thế hệ khi cần, ví dụ `4g/6a` | Chương A.5 |

Theo Bảng 0-2, ID của bảng và hình đi theo chương chứ không theo file. Vì vậy ID không đổi khi một file bị chia tiếp.

**Nhãn bằng chứng.** Mỗi phát biểu mang một trong ba nhãn. Đoạn không ghi nhãn là **Đề xuất — chờ duyệt**.

- **Anh đã chốt**: quyết định của Owner, có trong Mục 5.
- **Đã kiểm**: tôi đã chạy thử trong môi trường soạn thảo, hoặc đã đối chiếu nguồn công khai. Môi trường soạn thảo có tshark 4.2.2, pycrate 0.8.1 và gói `mcp` 2.3.0. Đây chưa phải bản pin của dự án.
- **Đề xuất — chờ duyệt**: thiết kế hoặc suy luận của tôi.

## 4. Work plan

Mục này cho biết file nào đã viết và viết theo thứ tự nào. Thứ tự viết lấy từ Bảng 10 của ASB-PSIM-001 v0.2, đã được Anh duyệt.

Bảng 0-3 liệt kê 50 part theo Creation Order. Cách đọc: cột "Trạng thái" là "Trống" hoặc "Xong"; cột cuối là số từ đo trên file, không tính code và diagram.

**Bảng 0-3 – Work plan theo thứ tự viết**

| Creation Order | Đợt | File | Chương | Depends On | Trạng thái | Số từ đo được |
|---|---|---|---|---|---|---|
| 1 of 50 | 1 — Nền tảng | `A02_Muc_dich_pham_vi_thuat_ngu.md` | A.2 đến A.3 | — | Xong | 2795 |
| 2 of 50 | 1 — Nền tảng | `A04_Yeu_cau_va_rang_buoc.md` | A.4 | A02 | Xong | 2414 |
| 3 of 50 | 1 — Nền tảng | `A05_Pham_vi_noi_dung_va_danh_muc_man_hinh.md` | A.5 | A04 | Xong | 2606 |
| 4 of 50 | 1 — Nền tảng | `B01_Nguyen_tac_va_quyet_dinh_kien_truc.md` | B.1 | A04 | Xong | 2304 |
| 5 of 50 | 2 — Xương sống kiến trúc | `B02_Boi_canh_va_kien_truc_logic.md` | B.2 đến B.3 | B01 | Xong | 2251 |
| 6 of 50 | 2 — Xương sống kiến trúc | `B05_Mo_hinh_du_lieu_mien.md` | B.5 | B02, A05 | Xong | 3402 |
| 7 of 50 | 2 — Xương sống kiến trúc | `B06_Technology_stack_va_third_party.md` | B.6 | B01, B02 | Xong | 1956 |
| 8 of 50 | 2 — Xương sống kiến trúc | `B04_Kien_truc_ma_nguon.md` | B.4 | B02, B05, B06 | Xong | 1657 |
| 9 of 50 | 3 — Evidence lõi | `C01_Tong_quan_pipeline_va_nhan_trace.md` | C.1 đến C.2 | B05, B06 | Xong | 3873 |
| 10 of 50 | 3 — Evidence lõi | `C04_Dissection_engine.md` | C.4 | C01 | Xong | 4174 |
| 11 of 50 | 3 — Evidence lõi | `C03a_Giai_ma_bao_mat_NAS.md` | C.3.1 đến C.3.5 | C04 | Xong | 3509 |
| 12 of 50 | 3 — Evidence lõi | `C03b_Giai_ma_bao_mat_TLS_HTTP2_IPsec.md` | C.3.6 đến C.3.10 | C03a, C04 | Xong | 3060 |
| 13 of 50 | 3 — Evidence lõi | `C05_Message_Index.md` | C.5 | C04 | Xong | 3516 |
| 14 of 50 | 3 — Evidence lõi | `Z01_Danh_muc_field_tshark.md` | Z.1 | C05 | Xong | 4669 |
| 15 of 50 | 3 — Evidence lõi | `C06_Tuong_quan_UE.md` | C.6 | C05 | Xong | 3624 |
| 16 of 50 | 4 — Nội dung, detection và binding | `D01_Scenario_Pack_va_DSL.md` | D.1 | B05, A05 | Xong | 4033 |
| 17 of 50 | 4 — Nội dung, detection và binding | `C07_Phat_hien_procedure.md` | C.7 | C06, A05 | Xong | 5088 |
| 18 of 50 | 4 — Nội dung, detection và binding | `C08_Binding_va_Evidence_Pack.md` | C.8 | C07, D01 | Xong | 4056 |
| 19 of 50 | 4 — Nội dung, detection và binding | `B07_Hop_dong_API_va_dinh_dang.md` | B.7 | B05, C08, D01 | Xong | 3830 |
| 20 of 50 | 4 — Nội dung, detection và binding | `Z02_JSON_Schema.md` | Z.2 | B07 | Xong | 4685 |
| 21 of 50 | 5 — Trình bày | `D02_Story_va_ban_do_Home.md` | D.2 | D01 | Xong | 3002 |
| 22 of 50 | 5 — Trình bày | `D05_Message_Spec_Catalog.md` | D.5 | D01, C04 | Xong | 4442 |
| 23 of 50 | 5 — Trình bày | `E01_Kien_truc_frontend_va_Home.md` | E.1 đến E.2 | B07, D02 | Xong | 4693 |
| 24 of 50 | 5 — Trình bày | `E03_Man_hinh_Scenario_va_renderer.md` | E.3 | E01, D01, C08 | Xong | 3892 |
| 25 of 50 | 5 — Trình bày | `E04_Popup_message.md` | E.4 | B07, D05, C03b | Xong | 4334 |
| 26 of 50 | 5 — Trình bày | `E05_Studio.md` | E.5 | E01, C08, C03b | Xong | 3676 |
| 27 of 50 | 6 — Danh mục nội dung | `D03a_Man_hinh_4G_case_1_den_5.md` | D.3.1 đến D.3.6 | D01, A05 | Xong | 3737 |
| 28 of 50 | 6 — Danh mục nội dung | `D03b_Man_hinh_4G_case_6_den_11.md` | D.3.7 đến D.3.12 | D03a | Xong | 3694 |
| 29 of 50 | 6 — Danh mục nội dung | `D04a_Man_hinh_5GS_case_1_den_3.md` | D.4.1 đến D.4.4 | D01, A05, D03a | Xong | 3093 |
| 30 of 50 | 6 — Danh mục nội dung | `D04b_Man_hinh_5GS_case_4_den_7.md` | D.4.5 đến D.4.8 | D04a | Xong | 3285 |
| 31 of 50 | 6 — Danh mục nội dung | `D04c_Man_hinh_5GS_case_8_den_11.md` | D.4.9 đến D.4.12 | D04b | Xong | 2564 |
| 32 of 50 | 6 — Danh mục nội dung | `Z03_Signature_cua_53_bien_the.md` | Z.3 | C07, D03b, D04c | Xong | 4804 |
| 33 of 50 | 6 — Danh mục nội dung | `D06_Quy_trinh_bien_soan.md` | D.6 | D01, C08 | Xong | 2846 |
| 34 of 50 | 6 — Danh mục nội dung | `Z04_Tao_trace_lab.md` | Z.4 | A05, C03b, B06 | Xong | 3141 |
| 35 of 50 | 7 — Chủ đề chéo và vận hành | `C09_Rieng_tu_va_du_lieu_thue_bao.md` | C.9 | C05, C08 | Xong | 3334 |
| 36 of 50 | 7 — Chủ đề chéo và vận hành | `C11_Outcome_va_deviation_engine.md` | C.11 | C07, C08 | Xong | 3560 |
| 37 of 50 | 7 — Chủ đề chéo và vận hành | `E07_MCP_server_cho_AI_client.md` | E.7 | C11, C09, B07, E05 | Xong | 5821 |
| 38 of 50 | 7 — Chủ đề chéo và vận hành | `G01_Bao_mat_va_kiem_soat_truy_cap.md` | G.1 | C03b, C09, E07 | Xong | 4833 |
| 39 of 50 | 7 — Chủ đề chéo và vận hành | `C10_Live_capture.md` | C.10 | C01, C08 | Xong | 4096 |
| 40 of 50 | 7 — Chủ đề chéo và vận hành | `E06_Man_hinh_Live.md` | E.6 | C10, E03 | Xong | 2349 |
| 41 of 50 | 7 — Chủ đề chéo và vận hành | `G02_Trien_khai_va_van_hanh.md` | G.2 | B06, C10, G01 | Xong | 4395 |
| 42 of 50 | 7 — Chủ đề chéo và vận hành | `G03_Chien_luoc_kiem_thu.md` | G.3 | C08, E04, Z04 | Xong | 4822 |
| 43 of 50 | 8 — Mở rộng theo Q10 | `F01_Khung_mo_rong_N26_va_NSA.md` | F.1 đến F.2 | C05, C06, C07, D01 | Xong | 5121 |
| 44 of 50 | 8 — Mở rộng theo Q10 | `F03_Roaming_va_slicing.md` | F.3 | F01 | Xong | 3611 |
| 45 of 50 | 8 — Mở rộng theo Q10 | `F04_Non_3GPP_access.md` | F.4 | F01, C03b | Xong | 3704 |
| 46 of 50 | 8 — Mở rộng theo Q10 | `F05_IMS_VoNR_va_charging.md` | F.5 đến F.6 | F01, C03b | Xong | 5363 |
| 47 of 50 | 9 — Kết | `G04_Lo_trinh_va_WBS.md` | G.4 | G02, G03, F05 | Xong | 4042 |
| 48 of 50 | 9 — Kết | `G05_Rui_ro_diem_mo_quyet_dinh.md` | G.5 | G04 | Xong | 3841 |
| 49 of 50 | 9 — Kết | `Z05_Nguon_tham_khao.md` | Z.5 | G05 | Xong | 2251 |
| 50 of 50 | 9 — Kết | `A01_Tom_tat_dieu_hanh.md` | A.1 | Tất cả part khác | Xong | 2671 |

Theo Bảng 0-3, 50 trên 50 part đã có nội dung, với tổng cộng 182.519 từ đo được ở bản 0.2; bản 0.1 có 174.390 từ. Con số ước lượng ở ASB-PSIM-001 v0.2 là 185.500 từ. Bản 0.2 vá trên các part đã có, theo cách patch-don't-rewrite, nên Creation Order không đổi.

## 5. Decision log

Mục này ghi mọi quyết định của Owner mà bộ tài liệu dựa vào. Theo propose-then-lock, chỉ những dòng ở đây mới được coi là đã chốt.

Bảng 0-4 liệt kê các quyết định. Cách đọc: cột "Giá trị đã chốt" là nội dung có hiệu lực; cột cuối là nơi Owner đưa ra quyết định.

**Bảng 0-4 – Decision log**

| ID | Quyết định | Giá trị đã chốt | Ngày | Nguồn |
|---|---|---|---|---|
| Q1 | Bản chất hệ thống | Trực quan hoá và replay; không phải emulator | 2026-11-27 | Trả lời Bảng 3 của SOU-PSIM-001 |
| Q2 | Story 5GS | Kể lại cùng 11 cases theo Bảng 1 của SOU-PSIM-001 | 2026-11-27 | Như trên |
| Q3 | Phạm vi biến thể | P1 + P2 + P3 cho cả 4G và 5GS: 53 biến thể. Giữ ba lựa chọn P1 ở case 2, case 6 và 8, case 10 | 2026-11-27 | Như trên |
| Q4 | Nội dung popup | Cây IE, hex và cấu trúc theo spec | 2026-11-27 | Như trên |
| Q5 | Bước không có gói | Popup hiện "No packet" | 2026-11-27 | Như trên |
| Q6 | Kiểu đầu vào | Tự nhận diện: một PCAP mỗi case, hoặc một trace dài | 2026-11-27 | Như trên |
| Q7 | NAS và SBI | NAS với EEA0 hoặc NEA0, và NAS có key; SBI có TLS, có key log | 2026-11-27 | Như trên |
| Q8 | Ẩn danh | Trace đầu vào không ẩn danh | 2026-11-27 | Như trên |
| Q9 | Trace 5G SA | Có trace thật; thiếu thì dùng trace lab | 2026-11-27 | Như trên |
| Q10 | Phạm vi mở rộng | Gồm N26, roaming, slicing, non-3GPP, IMS/VoNR, charging, NSA option 3x, live capture | 2026-11-27 | Như trên |
| Q11 | RRC_INACTIVE | Có màn hình riêng | 2026-11-27 | Như trên |
| Q12 | Quy ước tài liệu | Áp dụng PROP-FM-001 và Long Document Structuring Method | 2026-11-27 | Như trên |
| RTA-T4 | Đề xuất ở Bảng 4 của RTA-PSIM-001 | Đồng ý cả sáu dòng | 2026-11-27 | Lời nhắn của Owner |
| X-6 | AI trong phạm vi | Có. AI client nối vào ứng dụng qua MCP server stdio, từ R2 | 2026-11-27 | Duyệt giải pháp AI |
| TOC | Mục lục và kế hoạch part | Duyệt Mục 13 và Bảng 9 của ASB-PSIM-001 v0.2: 52 chương, 50 part | 2026-11-28 | Lời nhắn của Owner |
| X-1 | Cách hiểu Q8 | Trace đầu vào là trace thô. Evidence Pack mặc định `pseudonymized`; `raw` chỉ cho vai trò được cấp quyền | 2026-11-28 | Duyệt Bảng 7 của ASB-PSIM-001 v0.2 |
| X-2 | Trạng thái "Ciphered" | Có, bên cạnh "No packet" | 2026-11-28 | Như trên |
| X-3 | Dạng key NAS | Hỗ trợ ba mức: K cộng OPc, KASME hoặc KAMF, và KNASenc | 2026-11-28 | Như trên |
| X-4 | Story cho bảy miền của Q10 | Tôi đề xuất story từng miền; Owner duyệt | 2026-11-28 | Như trên |
| X-5 | Stack và triển khai | Stack ở Bảng 3 của ASB-PSIM-001 v0.2; chạy on-prem | 2026-11-28 | Như trên |
| X-7 | Mã dự án và Document ID | Giữ PSIM; ASB-PSIM-001 và SAD-PSIM-001 | 2026-11-28 | Như trên |
| X-8 | Vị trí của model | Theo loại trace: trace mạng thật chỉ dùng model cục bộ, trừ khi Trace Custodian cho phép khác; trace lab được dùng model cloud | 2026-11-28 | Như trên |
| X-9 | Failure trong phạm vi | Bắt đầu với reject và timeout của các procedure trong 11 cases | 2026-11-28 | Như trên |
| X-10 | Panel hỏi AI trong Studio | Chưa làm | 2026-11-28 | Như trên |
| D-1 | Ba điểm I-2, I-3, I-4 của IMP-PSIM-001 | Duyệt cả ba, để bắt đầu R0-01 | 2026-12-25 | Duyệt cột "Đề xuất" của Bảng RV-9, REV-PSIM-001 |
| D-2 | Vá SAD-PSIM-001 lên 0.2 | Có, với K-01 đến K-05 | 2026-12-25 | Như trên |
| D-3 | Vá IMP-PSIM-001 lên 0.2 | Có, với P-01 đến P-07 và các điểm nhỏ; làm sau SAD 0.2 | 2026-12-25 | Như trên |
| D-4 | Bản Wireshark được ghim | 4.6.11 cho R0; xét dòng 5.0 ở cổng G0 | 2026-12-25 | Như trên |
| D-5 | Ai duyệt nội dung 3GPP và duyệt pack | Chỉ một admin duyệt nội dung 3GPP và duyệt pack | 2026-12-25 | Lời nhắn của Owner; khác với cột "Đề xuất" của Bảng RV-9 |
| D-6 | Môi trường của R1 | Production, kèm sao lưu tối thiểu ngay trong R1 | 2026-12-25 | Duyệt cột "Đề xuất" của Bảng RV-9, REV-PSIM-001 |
| D-7 | Thời điểm viết work package của R1 | Vào cuối R0, trước cổng G0 | 2026-12-25 | Như trên |
| QD | Quy ước đặt tên và viết mã | Duyệt đề xuất của mười ba điểm QD-1 đến QD-13: Python 3.14, `test/`, tên port dạng `For...`, GitHub Actions, thư mục tài liệu | 2026-12-25 | Lời nhắn của Owner, duyệt Bảng 2 của PLAN-PSIM-001 |
| ADR-1 | Port và nơi lưu của lõi | Duyệt cả tám điểm P-1 đến P-8 của ADR-PSIM-001 | 2026-12-25 | Lựa chọn của Owner trong project: "Duyệt cả tám điểm" |
| ADR-5 | Công cụ của DSL cho scenario | Duyệt cả mười điểm P-1 đến P-10 của ADR-PSIM-005 | 2026-12-28 | Lựa chọn của Owner trong project: "Duyệt cả mười điểm" |
| ADR-4 | Khung pipeline | Duyệt cả sáu điểm F-1 đến F-6 của ADR-PSIM-004 | 2026-12-28 | Lựa chọn của Owner trong project: "Duyệt cả sáu điểm" |
| ADR-7 | Stage Ingest và stage Probe | Duyệt cả tám điểm G-1 đến G-8 của ADR-PSIM-007 | 2026-12-28 | Lựa chọn của Owner trong project: "Duyệt cả tám điểm" |
| ADR-6 | Khung giao diện web | Duyệt cả sáu điểm W-1 đến W-6 của ADR-PSIM-006 | 2026-12-28 | Lựa chọn của Owner trong project: "Duyệt cả sáu điểm" |
| ADR-2 | NAS message container trên bản Wireshark được pin | Duyệt mọi đề xuất của ADR-PSIM-002: bật `nas-5gs.null_decipher` kèm luật cho adapter, và bốn điểm W-1 đến W-4 | 2026-12-28 | Lời nhắn của Owner: "Duyệt tất cả các "Đề xuất" trong ADR-PSIM-002" |
| ADR-9 | Khung ứng dụng và staging | Duyệt cả mười điểm H-1 đến H-10 của ADR-PSIM-009 | 2026-12-28 | Lời nhắn của Owner: "Duyệt tất cả các "Đề xuất" trong ADR-PSIM-009" |
| ADR-10 | Dissection engine | Duyệt cả tám điểm K-1 đến K-8 của ADR-PSIM-010 | 2026-12-28 | Lời nhắn của Owner: "Duyệt tất cả các "Đề xuất" trong ADR-PSIM-010" |
| ADR-3 | Licence của `nas-decipher` | Duyệt mọi đề xuất L-1 đến L-3 của ADR-PSIM-003: GPL-2.0-only, và không build `pycomp128` | 2026-12-28 | Lời nhắn của Owner: "Duyệt tất cả các "Đề xuất" trong ADR-PSIM-003" |
| ADR-12 | Message Index | Duyệt cả chín điểm N-1 đến N-9 của ADR-PSIM-012 | 2026-12-28 | Lời nhắn của Owner: "Duyệt tất cả các "Đề xuất" trong ADR-PSIM-012" |
| ADR-8 | Renderer cơ bản của sequence diagram | Duyệt cả tám điểm V-1 đến V-8 của ADR-PSIM-008 | 2026-12-28 | Lời nhắn của Owner: "Duyệt tất cả các "Đề xuất" trong ADR-PSIM-008" |
| ADR-13 | Nội dung của biến thể 3a | Duyệt cả sáu điểm T-1 đến T-6 của ADR-PSIM-013, và nội dung 3GPP của 4g/3a và 5g/3a | 2026-12-28 | Owner chọn "Theo TS 23.502" rồi "Duyệt cả ba" trên hai thẻ quyết định |
| ADR-14 | Từ Message Index tới Evidence Pack cho một UE | Duyệt cả tám điểm U-1 đến U-8 của ADR-PSIM-014 | 2026-12-28 | Owner chọn "Cho phép, chỉ trace lab" (U-7) rồi "Duyệt cả bảy điểm" trên hai thẻ quyết định |
| ADR-15 | Popup ba tab của một message | Duyệt cả tám điểm Y-1 đến Y-8 của ADR-PSIM-015 | 2026-12-29 | Owner viết "Duyệt tất cả các "Đề xuất" trong ADR-PSIM-015" trong project chat |
| ADR-1b | Trường `reason` của binding | Cấm `reason` rỗng ở NO_PACKET và CIPHERED, theo mục 4 của ADR-PSIM-001 | 2026-12-29 | Owner viết "lược đồ cấm để trống trường `reason` để chỗ nào cần lý do cũng có lý do đọc được" trong project chat |
| G0-1 | Nghiệm thu R0 | R0 đạt. Số đo 4 còn thiếu, chờ trace thật. Owner đồng ý đóng cổng G0 | 2026-12-29 | Owner viết "giai đoạn R0 đạt", rồi "Đồng ý đóng G0" trong project chat |
| G0-2 | Mục tiêu QR-02 (PD-04) | Giữ 10 phút cho 1 GB; đạt mức này trong R1 | 2026-12-29 | Owner chọn "Giữ 10 phút cho 1 GB ở R1" trên thẻ quyết định |
| G0-3 | Bản Wireshark của R1 (D-4) | Giữ 4.6.11 | 2026-12-29 | Owner viết "giữ Wireshark 4.6.11" trong project chat |
| G0-4 | Khoá của Key Store, sao lưu, tiêu chí R1 (PD-06, PD-12, PD-11) | Theo cột "Đề xuất" của Bảng G5-3. Với PD-11, chỉ phần của R1 | 2026-12-29 | Owner viết "ba câu còn lại: theo đề xuất trong SAD" trong project chat |
| G0-5 | Môi trường phát triển của R1 | Gia hạn EXC-013, dùng máy cloud, tới cổng G1 | 2026-12-29 | Owner chọn "Gia hạn tới cổng G1" trên thẻ quyết định |
| REV-1 | Ba phát hiện K-07, K-09, K-10 | FR-20 đổi thành "biến thể mà lab làm được"; story có bảy chặng nối và hai luật kiểm; các lỗi nhỏ được sửa | 2026-12-29 | Work package R1-01c, Owner duyệt cùng Mục 13 của IMP-PSIM-001; nội dung bản vá được duyệt khi merge, theo PF-6 |
| ADR-16 | Gói phát hành và Keycloak tuỳ chọn | Duyệt cả bảy điểm K-1 đến K-7 của ADR-PSIM-016 | 2026-12-29 | Owner chọn "Duyệt cả bảy điểm" trên thẻ quyết định |
| ADR-17 | Vai và hàm chính sách về quyền | Duyệt cả năm điểm P-1 đến P-5 của ADR-PSIM-017 | 2026-12-29 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-19 | Cách tính số đo độ chính xác | Duyệt cả bảy điểm A-1 đến A-7 của ADR-PSIM-019 | 2026-12-29 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-20 | Tương tác trên sequence diagram | Duyệt cả tám điểm KB-1 đến KB-8 của ADR-PSIM-020 | 2026-12-29 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-24 | Gộp nhiều điểm bắt, lệch đồng hồ và mảnh IP | Duyệt cả chín điểm N-1 đến N-9 của ADR-PSIM-024 | 2026-12-29 | Owner duyệt trên hai thẻ quyết định; ghi ở đầu ADR |
| ADR-25 | Đọc NAS dùng thuật toán null | Duyệt cả sáu điểm N-1 đến N-6 của ADR-PSIM-025 | 2026-12-29 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-26 | Audit log và chuỗi hash | Duyệt cả bảy điểm A-1 đến A-7 của ADR-PSIM-026 | 2026-12-29 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-27 | Đăng nhập OIDC và người tải trace | Duyệt cả tám điểm L-1 đến L-8 của ADR-PSIM-027 | 2026-12-29 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-28 | Sinh Spec Entry từ file của 3GPP | Duyệt cả mười lăm điểm G-1 đến G-15 của ADR-PSIM-028. Điểm G-9 được thay bằng điểm V-4 của ADR-PSIM-038 | 2026-12-29 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-29 | Sinh Spec Entry từ bảng của spec | Duyệt cả mười bốn điểm, N-1 đến N-6 và T-1 đến T-8, của ADR-PSIM-029 | 2026-12-29 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-30 | Tách frame HTTP/2 không đọc cây | Duyệt cả năm điểm H-1 đến H-5 của ADR-PSIM-030 | 2026-12-30 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-31 | Nhận diện message của case 1 đến 5 | Duyệt cả ba điểm N-1 đến N-3 của ADR-PSIM-031 | 2026-12-30 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-32 | Bản nháp Topology Map | Duyệt cả tám điểm T-1 đến T-8 của ADR-PSIM-032 | 2026-12-30 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-33 | Nối lại ngữ cảnh NAS sau idle | Duyệt cả bốn điểm K-1 đến K-4 của ADR-PSIM-033 | 2026-12-30 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-34 | Đăng nhập trên web và quyền xem file đã xuất bản | Duyệt cả bảy điểm V-1 đến V-7 của ADR-PSIM-034, và PD-01: mặc định đòi đăng nhập | 2026-12-30 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-35 | Đọc TLS của SBI bằng key log | Duyệt cả mười hai điểm K-1 đến K-12 của ADR-PSIM-035 | 2026-12-30 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-36 | Identity graph cho nhiều UE | Duyệt cả sáu điểm G-1 đến G-6 của ADR-PSIM-036 | 2026-12-30 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-37 | Đọc một trace lớn theo nhiều phần | Duyệt cả sáu điểm P-1 đến P-6 của ADR-PSIM-037 | 2026-12-30 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-38 | File ghi đè của Spec Entry | Duyệt cả bảy điểm V-1 đến V-7 của ADR-PSIM-038 | 2026-12-30 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-39 | File tạm và bộ nhớ khi đọc trace lớn | Duyệt cả sáu điểm Q-1 đến Q-6 của ADR-PSIM-039 | 2026-12-30 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-40 | Thời gian hiệu lực của định danh | Duyệt cả sáu điểm E-1 đến E-6 của ADR-PSIM-040 | 2026-12-30 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-41 | Tên service operation và notification của SBI | Duyệt cả bảy điểm S-1 đến S-7 của ADR-PSIM-041 | 2026-12-30 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-42 | Tương quan UE của 5GS qua SBI và PFCP | Duyệt cả bảy điểm L-1 đến L-7 của ADR-PSIM-042 | 2026-12-30 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-43 | Nội dung của ba biến thể đầu của R1 | Duyệt cả bảy điểm C-1 đến C-7 của ADR-PSIM-043, và nội dung 3GPP của 4g/1a, 4g/4a và 5g/4a | 2026-12-30 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-44 | Message của di động: handover, S10 và GTP-U | Duyệt cả tám điểm M-1 đến M-8 của ADR-PSIM-044 | 2026-12-30 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-45 | Ngôn ngữ signature đầy đủ và signature ghép | Duyệt cả tám điểm S-1 đến S-8 của ADR-PSIM-045 | 2026-12-30 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-46 | Chọn biến thể và điểm tin cậy | Duyệt cả tám điểm T-1 đến T-8 của ADR-PSIM-046 | 2026-12-30 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-47 | Tương quan khi đổi MME hoặc AMF, và luật yếu | Duyệt cả tám điểm H-1 đến H-8 của ADR-PSIM-047 | 2026-12-30 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-48 | Nhận kiểu đầu vào và xếp hạng instance | Duyệt cả sáu điểm V-1 đến V-6 của ADR-PSIM-048 | 2026-12-30 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-49 | S3 chỉ đọc frame SCTP | Duyệt cả bốn điểm R-1 đến R-4 của ADR-PSIM-049 | 2026-12-30 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-51 | Bản trùng, bản gửi lại và cờ của Message Record | Duyệt cả bảy điểm D-1 đến D-7 của ADR-PSIM-051 | 2026-12-30 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-52 | Lý do của NAS còn mã hoá | Duyệt cả sáu điểm C-1 đến C-6 của ADR-PSIM-052 | 2026-12-30 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-53 | S2 đọc trace theo nhiều phần | Duyệt cả năm điểm T-1 đến T-5 của ADR-PSIM-053 | 2026-12-30 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-54 | Định danh giả và bí mật theo trace | Duyệt cả tám điểm P-1 đến P-8 của ADR-PSIM-054 | 2026-12-30 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-55 | Lớp một của bộ lọc riêng tư | Duyệt cả bảy điểm L-1 đến L-7 của ADR-PSIM-055 | 2026-12-30 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-56 | Gán message đầy đủ | Duyệt cả sáu điểm B-1 đến B-6 của ADR-PSIM-056 | 2026-12-30 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-57 | Lớp hai của bộ lọc riêng tư và dịch thời gian | Duyệt cả bảy điểm S-1 đến S-7 của ADR-PSIM-057 | 2026-12-30 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-58 | Chạy S3 đến S6 và đọc kết quả qua API | Duyệt cả sáu điểm J-1 đến J-6 của ADR-PSIM-058 | 2026-12-30 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-59 | Xuất bản nhiều Evidence Pack | Duyệt cả sáu điểm J-1 đến J-6 của ADR-PSIM-059 | 2026-12-30 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-60 | Studio: tải trace và Topology Map | Duyệt cả bảy điểm T-1 đến T-7 của ADR-PSIM-060 | 2026-12-31 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-61 | Bộ lọc riêng tư khi xuất bản và ở log | Duyệt cả bảy điểm M-1 đến M-7 của ADR-PSIM-061 | 2026-12-31 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-62 | Quy trình duyệt pack | Duyệt cả bảy điểm P-1 đến P-7 của ADR-PSIM-062 | 2026-12-31 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-63 | Gói mang đi | Duyệt cả sáu điểm PC-1 đến PC-6 của ADR-PSIM-063 | 2026-12-31 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-64 | Lệnh xoá trace | Duyệt cả chín điểm Y-1 đến Y-9 của ADR-PSIM-064 | 2026-12-31 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-65 | Một tài khoản Reviewer, luật hai người và pack `raw` | Duyệt cả bảy điểm R-1 đến R-7 của ADR-PSIM-065 | 2026-12-31 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| CL-1 | Mức phân loại của SAD và IMP | Classification là Public, vì repo ở chế độ public theo chủ ý của Owner | 2026-12-31 | Lời nhắn của Owner: "Cập nhật mức Internal cho SAD, IMP"; mức Public được duyệt khi merge, theo PF-6 |
| ADR-66 | Gán binding, duyệt và xuất bản pack qua API | Duyệt cả bảy điểm V-1 đến V-7 của ADR-PSIM-066 | 2026-12-31 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-67 | Chọn instance, duyệt và xuất bản trong Studio | Duyệt cả bảy điểm W-1 đến W-7 của ADR-PSIM-067 | 2026-12-31 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-68 | Sao lưu hằng ngày | Duyệt cả tám điểm B-1 đến B-8 của ADR-PSIM-068 | 2026-12-31 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-69 | Nội dung của case 1 và case 2 | Duyệt cả chín điểm N-1 đến N-9 của ADR-PSIM-069 | 2026-12-31 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-71 | Phục hồi và cảnh báo sao lưu | Duyệt cả tám điểm P-1 đến P-8 của ADR-PSIM-071 | 2026-12-31 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-72 | Licence của repo | Chọn Apache-2.0, theo ADR-PSIM-072 | 2026-12-31 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-73 | Gập, tìm và dải trạng thái trên diagram | Duyệt cả bảy điểm DG-1 đến DG-7 của ADR-PSIM-073 | 2026-12-31 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-74 | Nội dung của case 5 và case 9 | Duyệt cả tám điểm U-1 đến U-8 của ADR-PSIM-074 | 2026-12-31 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-75 | Quyền và giới hạn của API | Duyệt cả tám điểm Q-1 đến Q-8 của ADR-PSIM-075 | 2026-12-31 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-76 | Bộ chọn pack và dải outcome | Duyệt cả sáu điểm PK-1 đến PK-6 của ADR-PSIM-076 | 2026-12-31 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-77 | Nội dung của case 6 | Duyệt cả tám điểm H-1 đến H-8 của ADR-PSIM-077 | 2026-12-31 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-78 | Màn hình so sánh 4G và 5GS | Duyệt cả sáu điểm CM-1 đến CM-6 của ADR-PSIM-078 | 2026-12-31 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-79 | Bước có nhiều message và message bao ngoài | Duyệt cả sáu điểm SM-1 đến SM-6 của ADR-PSIM-079 | 2026-12-31 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-80 | Nội dung của case 7 và case 10 | Duyệt cả bảy điểm L-1 đến L-7 của ADR-PSIM-080 | 2026-12-31 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-81 | Ghép IE của spec với node của cây | Duyệt cả bảy điểm GH-1 đến GH-7 của ADR-PSIM-081 | 2026-12-31 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-82 | Nội dung của case 8 | Duyệt cả bốn điểm K-1 đến K-4 của ADR-PSIM-082 | 2026-12-31 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-83 | Khối byte gốc, mảnh của message và dạng văn bản của JSON | Duyệt cả bảy điểm DS-1 đến DS-7 của ADR-PSIM-083 | 2026-12-31 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-84 | Xuất và in diagram | Duyệt cả sáu điểm EX-1 đến EX-6 của ADR-PSIM-084 | 2026-12-31 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-85 | Giá trị ở tab Spec, thông tin frame và sao chép | Duyệt cả tám điểm VC-1 đến VC-8 của ADR-PSIM-085 | 2026-12-31 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-86 | Nội dung của case 11 | Duyệt cả tám điểm N-1 đến N-8 của ADR-PSIM-086 | 2026-12-31 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-87 | Câu lý do của No packet và Ciphered | Duyệt cả sáu điểm CR-1 đến CR-6 của ADR-PSIM-087; sau đó duyệt thêm bốn điểm CR-7 đến CR-10 của bản 1.1 | 2026-12-31 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-88 | Bố cục của bản đồ Home | Chọn bố cục có khung dùng chung, và duyệt bốn điểm MP-1 đến MP-4 của ADR-PSIM-088; đóng PD-03 | 2026-12-31 | Owner chọn trên thẻ quyết định; ghi ở đầu ADR |
| ADR-89 | Story và hai bản đồ của màn hình Home | Duyệt lời kể và cả tám điểm S-1 đến S-8 của ADR-PSIM-089 | 2026-12-31 | Owner duyệt; ghi ở đầu ADR |
| ADR-90 | Cách vẽ bản đồ Home | Duyệt cả bảy điểm HM-1 đến HM-7 của ADR-PSIM-090 | 2026-12-31 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-91 | Phân biệt 5g/1d với 5g/11a khi mạng không xác thực | Thêm điều kiện "không có UEContextTransfer" cho 5g/1d, theo ADR-PSIM-091 | 2026-12-31 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-92 | Hoạt cảnh của story và bảng của case | Duyệt cả tám điểm ST-1 đến ST-8 của ADR-PSIM-092, tên của 30 biến thể đang soạn, và câu về RRC_INACTIVE | 2027-01-01 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-93 | Luật của phép bind thử | Duyệt cả bốn điểm T-1 đến T-4 của ADR-PSIM-093 | 2027-01-01 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-94 | Gán response theo request của nó | Duyệt ba luật AN-1 đến AN-3 của ADR-PSIM-094 | 2027-01-01 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-95 | Cài và cập nhật máy chủ bằng một lệnh | Duyệt cả bảy điểm SV-1 đến SV-7 của ADR-PSIM-095 | 2027-01-01 | Owner duyệt trên thẻ quyết định; ghi ở đầu ADR |
| ADR-96 | Trình duyệt đích và phép kiểm tiếp cận của Viewer | Duyệt cả bảy điểm TB-1 đến TB-7 của ADR-PSIM-096; TB-1 đóng PD-13 | TB-1 ngày 2027-01-01; TB-2 đến TB-7 ngày 2027-01-02 | Owner viết câu trả lời cho PD-13 trong project chat, và duyệt các điểm còn lại trên thẻ quyết định; ghi ở đầu ADR |
| APR-1 | Nội dung của SAD-PSIM-001 và IMP-PSIM-001 | Duyệt toàn bộ nội dung bản 0.2 của hai tài liệu; phát hành thành bản 1.0 theo PROP-FM-001 §7.3 | 2026-12-25 | Lời nhắn của Owner: "Duyệt toàn bộ nội dung của hai tài liệu IMP-PSIM-001 và SAD-PSIM-001" |

Bảng 0-4 có một chỗ cần nói rõ cách tôi hiểu. Ở X-4, Anh duyệt quy trình "tôi đề xuất story, Anh duyệt trước khi tôi viết band F". Cùng lúc, Anh yêu cầu viết đủ 50 part rồi mới giao. Tôi hiểu như sau: story của từng miền được viết ngay trong các part của band F và mang nhãn **Đề xuất — chờ duyệt**. Khi Anh sửa story, tôi patch các part đó.

D-2 cũng cần nói rõ. Anh duyệt việc vá năm lỗi K-01 đến K-05. Cách vá cụ thể, tức AD-19 đến AD-22, công thức băm ở mục B.5.6, và nội dung của từng lược đồ mới, là thiết kế của tôi. Chúng được duyệt cùng cả bộ, ở dòng APR-1. Dòng APR-1 không đóng mười chín quyết định PD còn lại: mục G.5.3 đã cố ý tách chúng ra khỏi việc duyệt từng part. D-5 đóng quyết định PD-08; hệ quả của nó được ghi thành rủi ro R-21 ở mục G.5.1.

Báo cáo review có năm phát hiện về SAD không được vá ở bản 0.2. Bảng 0-8 giữ chúng ở đây để không bị quên. Cách đọc: cột cuối là bản đã vá, hoặc thời điểm muộn nhất nên xử lý, theo đề xuất của tôi.

**Bảng 0-8 – Phát hiện của REV-PSIM-001 chưa vá ở bản 0.2**

| Mã | Phát hiện | Đã vá, hoặc nên xử lý trước |
|---|---|---|
| K-06 | Các bảng bước ở D.3 và D.4 chưa được đối chiếu với TS 23.401 và TS 23.502 | Trước khi admin duyệt từng biến thể ở R1 |
| K-07 | FR-20 đòi công thức lab cho mọi biến thể; Phụ lục Z.4 có 17 công thức cho 53 biến thể | Đã vá ở bản 1.19: FR-20 theo khả năng của lab, và Bảng Z4-10 |
| K-08 | Mọi câu **Đã kiểm** dựa trên tshark 4.2.2; giải mã NAS bằng key chưa từng chạy | Mới xong một phần: tên field, `trace_id` và TLS đã chạy lại trên 4.6.11, theo Bảng Z5-3. Phần còn lại ở R0, bằng OP-02 và OP-04 |
| K-09 | Story nhảy trạng thái giữa case 4 và 5, 6 và 7, 8 và 9; bản đồ thiếu đường X2 giữa eNB-3 và eNB-4 | Đã vá ở bản 1.19: bảy chặng nối ở Bảng D2-7, luật kiểm khi build, và đường X2, Xn thứ hai |
| K-10 | Lỗi nhỏ: step của scenario không cấm trường lạ; mục E.4.6 đếm bốn lý do còn bảng có năm; `NasCodec` không có trong 13 port; ba tham chiếu tới bảng và hình của tài liệu ngoài bộ | Đã vá: `NasCodec` ở bản 1.1, step ở bản 1.3, phần còn lại ở bản 1.19 |

Theo Bảng 0-8, còn hai phát hiện mở là K-06 và K-08; không phát hiện nào chặn việc bắt đầu R0. K-06 nặng nhất, và càng nặng hơn sau D-5, vì chỉ một người đọc các bảng bước đó với spec trong tay.

Mọi nội dung khác trong 50 part là thiết kế chi tiết của tôi dựa trên các quyết định trên. Chúng ở trạng thái Approved từ ngày 2026-12-25, theo dòng APR-1.

## 6. Lịch sử phiên bản của cả bộ

Bảng 0-5 ghi các phiên bản của cả bộ tài liệu. Cách đọc: mỗi phiên bản phát hành có một dòng; mọi part mang cùng số phiên bản.

**Bảng 0-5 – Phiên bản của bộ tài liệu**

| Version | Date | Nội dung | Driver |
|---|---|---|---|
| 0.1 | 2026-11-28 | Bản nháp đầu: file band-0 và 50 part, viết theo Creation Order | Owner instruction |
| 0.2 | 2026-12-25 | Vá năm lỗi K-01 đến K-05 về định danh và lược đồ; đưa D-4 đến D-7 vào thiết kế. 33 part đổi nội dung, 17 part chỉ đồng bộ phiên bản | D-2; REV-PSIM-001 |
| 1.0 | 2026-12-25 | Phê duyệt lần đầu. Nội dung thiết kế không đổi so với bản 0.2; chỉ sửa các câu nói về trạng thái duyệt | Owner approval 2026-12-25 |
| 1.1 | 2026-12-25 | Đổi tên và phiên bản theo NC-PSIM-001: tên port, use case, `test/`, Python 3.14. 8 part đổi nội dung, các part khác chỉ đồng bộ phiên bản | QD-3, QD-4, QD-9; PLAN-PSIM-001 |
| 1.2 | 2026-12-25 | Vá theo ADR-PSIM-001: port dùng chung, nơi lưu message detail, lược đồ database, khoá của job, psycopg. 4 part đổi thiết kế, 2 part ghi lại việc duyệt, các part khác chỉ đồng bộ phiên bản | ADR-PSIM-001 |
| 1.3 | 2026-12-28 | Vá theo ADR-PSIM-005: port đọc file nội dung, luật kiểm và build của DSL, lược đồ thêm. 5 part đổi thiết kế, 2 part ghi lại việc duyệt, các part khác chỉ đồng bộ phiên bản | ADR-PSIM-005 |
| 1.4 | 2026-12-28 | Vá theo ADR-PSIM-004: lớp chung của pipeline, `decipher-report.json`, nội dung của `run.json`, đầu vào của `psim decipher`, hai biến môi trường. 5 part đổi thiết kế, 2 part ghi lại việc duyệt, các part khác chỉ đồng bộ phiên bản | ADR-PSIM-004 |
| 1.5 | 2026-12-28 | Vá theo ADR-PSIM-007: hai port cho S1 và S2, nơi lưu hai báo cáo, khoá cache của S1 và S2, S3 đọc báo cáo Probe, file luật `probe.yaml`. 4 part đổi thiết kế, 2 part ghi lại việc duyệt, các part khác chỉ đồng bộ phiên bản | ADR-PSIM-007 |
| 1.6 | 2026-12-28 | Vá theo ADR-PSIM-006: dòng phiên bản của TypeScript, lược đồ của `current.json`, file cấu hình của ứng dụng web. 4 part đổi thiết kế, 2 part ghi lại việc duyệt, các part khác chỉ đồng bộ phiên bản | ADR-PSIM-006 |
| 1.7 | 2026-12-28 | Vá theo ADR-PSIM-002: bật `nas-5gs.null_decipher` kèm luật cho PDU còn header loại 2 hoặc 4, giá trị của `gtp.dissect_tpdu_as`, số đo của `-2`, danh mục field trên bản pin; mã băm của ví dụ được tính lại. 11 part đổi nội dung, 2 part ghi lại việc duyệt, các part khác chỉ đồng bộ phiên bản | ADR-PSIM-002 |
| 1.8 | 2026-12-28 | Vá theo ADR-PSIM-009: port và thư mục chờ cho file tải lên, bảng `job_outcome`, các endpoint tải trace, worker dừng giữa chừng, Caddy, image `psim-proxy`, tham số cấu hình. 5 part đổi thiết kế, 2 part ghi lại việc duyệt, các part khác chỉ đồng bộ phiên bản | ADR-PSIM-009 |
| 1.9 | 2026-12-28 | Vá theo ADR-PSIM-010: file luật `dissection.yaml`, cách đếm PDU, chỉ số con của HTTP/2 và của NGAP trong SBI, thư mục profile tạm, `psim decipher` tự lập khối `inputs`. 6 part đổi thiết kế, 2 part ghi lại việc duyệt, các part khác chỉ đồng bộ phiên bản | ADR-PSIM-010 |
| 1.10 | 2026-12-28 | Vá theo ADR-PSIM-003: licence của `nas-decipher` và phần CryptoMobile không được build. 1 part đổi nội dung, 2 part ghi lại việc duyệt, các part khác chỉ đồng bộ phiên bản | ADR-PSIM-003 |
| 1.11 | 2026-12-28 | Vá theo ADR-PSIM-012: hai trường mới của Message Record, một bản ghi cho một message SBI, giao diện `SBI`, các trường mới của file adapter, tên chuẩn mới, tự kiểm của worker, mức 1 và mức 2 của hồi quy. 8 part đổi thiết kế, 2 part ghi lại việc duyệt, các part khác chỉ đồng bộ phiên bản | ADR-PSIM-012 |
| 1.12 | 2026-12-28 | Vá theo ADR-PSIM-008: renderer cơ bản của sequence diagram. 5 part đổi nội dung, 2 part ghi lại việc duyệt, các part khác chỉ đồng bộ phiên bản | ADR-PSIM-008 |
| 1.13 | 2026-12-28 | Vá theo điểm T-1 của ADR-PSIM-013: thứ tự của 5g/3a. 2 part đổi nội dung, 2 part ghi lại việc duyệt, các part khác chỉ đồng bộ phiên bản | ADR-PSIM-013, T-1 |
| 1.14 | 2026-12-28 | Vá theo điểm T-2 đến T-6 của ADR-PSIM-013: cách viết nội dung. 6 part đổi nội dung, 2 part ghi lại việc duyệt, các part khác chỉ đồng bộ phiên bản | ADR-PSIM-013 |
| 1.15 | 2026-12-28 | Vá theo ADR-PSIM-014: phạm vi của S5, S6, S7 và S9 ở R0, hai port mới, ngoại lệ có hạn cho pack của trace lab. 8 part đổi nội dung, 2 part ghi lại việc duyệt, các part khác chỉ đồng bộ phiên bản | ADR-PSIM-014 |
| 1.16 | 2026-12-29 | Vá theo ADR-PSIM-015: popup ba tab, gồm lúc mở, tiêu điểm, cách mở cây, cách tìm node từ byte và cách ghi `ie`. 5 part đổi nội dung, 2 part ghi lại việc duyệt, các part khác chỉ đồng bộ phiên bản | ADR-PSIM-015 |
| 1.17 | 2026-12-29 | Vá theo mục 4 của ADR-PSIM-001: cấm `reason` rỗng của binding. 1 part đổi nội dung, 2 part ghi lại việc duyệt, các part khác chỉ đồng bộ phiên bản | ADR-PSIM-001, mục 4 |
| 1.18 | 2026-12-29 | Ghi các quyết định của cổng G0. Thiết kế không đổi. 5 part đổi nội dung, 2 part ghi lại việc duyệt, các part khác chỉ đồng bộ phiên bản | Cổng G0 |
| 1.19 | 2026-12-29 | Vá ba phát hiện K-07, K-09 và K-10 của REV-PSIM-001: chặng nối của story, FR-20 theo khả năng của lab, các lỗi nhỏ. 7 part đổi nội dung, 2 part ghi lại việc duyệt, các part khác chỉ đồng bộ phiên bản | K-07, K-09, K-10 |
| 1.20 | 2026-12-30 | Vá theo sáu ADR của đợt 1 giai đoạn R1: gói phát hành và Keycloak, vai và quyền, độ chính xác, tương tác trên diagram, lệch đồng hồ và mảnh IP, NAS dùng thuật toán null; thêm lúc tải popup theo R1-19a. 13 part đổi nội dung, 2 part ghi lại việc duyệt, các part khác chỉ đồng bộ phiên bản | ADR-PSIM-016, 017, 019, 020, 024, 025; R1-19a |
| 1.21 | 2026-12-30 | Vá theo hai mươi ADR của đợt 2 và đợt 3 giai đoạn R1: audit log và đăng nhập, bộ sinh Spec Entry, TLS và HTTP/2, đọc trace lớn, bản nháp Topology Map, NAS sau idle, tên message, tương quan UE, signature ghép, nội dung của ba biến thể. 25 part đổi nội dung, 2 part chỉ đổi mã băm của ví dụ, 2 part ghi lại việc duyệt, các part khác chỉ đồng bộ phiên bản | ADR-PSIM-026 đến 045 |
| 1.22 | 2026-12-30 | Vá theo tám ADR duyệt sau bản 1.21: điểm tin cậy, tương quan khi đổi MME và AMF, kiểu đầu vào, S2 và S3 đọc trace lớn, bản trùng và bản gửi lại, lý do của NAS còn mã hoá, định danh giả. 15 part đổi nội dung, 2 part ghi lại việc duyệt, các part khác chỉ đồng bộ phiên bản | ADR-PSIM-046 đến 049, 051 đến 054 |
| 1.23 | 2026-12-31 | Vá theo mười một ADR duyệt sau bản 1.22: hai lớp của bộ lọc riêng tư, gán bước mã hoá, job và API của pipeline, nhiều pack, Studio tải trace, quy trình duyệt pack, gói mang đi, xoá trace, một tài khoản Reviewer. 14 part đổi nội dung, 2 part ghi lại việc duyệt, các part khác chỉ đồng bộ phiên bản | ADR-PSIM-055 đến 065 |
| 1.24 | 2026-12-31 | Classification đổi từ Internal thành Public. 2 part ghi lại việc đổi; các part khác chỉ đổi front matter | Owner instruction |
| 1.25 | 2026-12-31 | Vá theo bảy ADR duyệt sau bản 1.23: gán binding, duyệt và xuất bản qua API và Studio, sao lưu và phục hồi, nội dung của case 1 và case 2, tương tác trên diagram, licence của repo; sửa câu về hai chế độ của pack ở mục C.9.3. 14 part đổi nội dung, 2 part ghi lại việc duyệt, các part khác chỉ đồng bộ phiên bản | ADR-PSIM-066 đến 069, 071 đến 073 |
| 1.26 | 2026-12-31 | Vá theo mười bốn ADR duyệt sau bản 1.25: nội dung của case 5 đến 10, họ `5g/registration-update`, quyền và giới hạn của API, bộ chọn pack, màn hình so sánh, bước có nhiều message, ghép IE của spec và giá trị ở tab Spec, khối byte gốc và mảnh của message, xuất và in diagram, câu lý do của No packet và Ciphered, bố cục bản đồ Home. 22 part đổi nội dung, 2 part ghi lại việc duyệt, các part khác chỉ đồng bộ phiên bản | ADR-PSIM-074 đến 085, 087, 088 |
| 1.27 | 2026-12-31 | Vá theo ADR-PSIM-086, duyệt trước khi bản 1.26 được merge nhưng chưa kịp vào bản đó: nội dung của case 11, và message mở đầu của họ `4g/attach`. 4 part đổi nội dung, 2 part ghi lại việc duyệt, các part khác chỉ đồng bộ phiên bản | ADR-PSIM-086 |
| 1.28 | 2026-12-31 | Vá theo ba ADR duyệt sau bản 1.27, là 089 đến 091, và hai phần để lại của ADR-PSIM-085 (VC-5) và ADR-PSIM-087 (CR-7 đến CR-10): story và hai bản đồ của màn hình Home, tóm tắt của kết nối TLS không đọc được, phiên bản Wireshark trong pack, điều kiện mới của 5g/1d. 10 part đổi nội dung, 2 part ghi lại việc duyệt, các part khác chỉ đồng bộ phiên bản | ADR-PSIM-085, 087, 089 đến 091 |
| 1.29 | 2027-01-01 | Vá theo ba ADR duyệt sau bản 1.28: hoạt cảnh của story và bảng của case ở màn hình Home, luật của phép bind thử, và cách gán response theo request của nó. 5 part đổi nội dung, 2 part ghi lại việc duyệt, các part khác chỉ đồng bộ phiên bản | ADR-PSIM-092 đến 094 |
| 1.30 | 2027-01-02 | Vá theo hai ADR duyệt sau bản 1.29: cài, sửa và nâng cấp máy chủ bằng một lệnh; trình duyệt đích, phép kiểm tiếp cận và ba chỗ của giao diện đi cùng nó. 7 part đổi nội dung, 2 part ghi lại việc duyệt, các part khác chỉ đồng bộ phiên bản | ADR-PSIM-095, 096 |

Theo Bảng 0-5, bộ tài liệu có ba mươi hai phiên bản. Bản 1.0 là đường gốc để implement; mọi thay đổi sau đó là một bản vá 1.1 trở đi. Bản 0.2 đi theo cách patch-don't-rewrite: mỗi part ghi thay đổi của riêng nó ở một dòng của Revision History, và bản ghi của cả bộ nằm ở `A01`.

## 7. Sáu phép kiểm tuân thủ

Mục này ghi kết quả sáu phép kiểm C1 đến C6 của Long Document Structuring Method, chạy trước khi giao.

Sáu phép kiểm được chạy lần đầu ngày 2026-11-28, trên bản 0.1. Chúng được chạy lại ngày 2026-12-25, trên bản 0.2, sau khi mọi chỗ vá đã xong; bảng dưới đây ghi kết quả của lần sau. Mỗi phép kiểm là một đoạn script ngắn chạy trên chính các file; không phép nào dựa vào trí nhớ của người viết.

Bảng 0-6 ghi kết quả. Cách đọc: cột "Cách kiểm" là thao tác đã chạy; cột "Kết quả" ghi con số đo được.

**Bảng 0-6 – Kết quả sáu phép kiểm tuân thủ**

| Mã | Phép kiểm | Cách kiểm | Kết quả |
|---|---|---|---|
| C1 | Thứ tự thư mục trùng mục lục | Sắp 51 tên file theo tên, so từng dòng với thứ tự đọc của kế hoạch part | Đạt: hai danh sách trùng nhau |
| C2 | Trường vị trí có độ rộng đều | So mọi tên file với mẫu một chữ cái band cộng hai chữ số | Đạt: 51 trên 51 file dùng hai chữ số |
| C3 | Mỗi file chứa các chương liền nhau | Với mỗi part, kiểm các chương của nó đứng liền nhau trong mục lục | Đạt: không file nào chứa một tập chương bị hở. 7 part là phần chia của một chương, cắt ở ranh giới mục con |
| C4 | Không file nào vượt trần | Trần của kế hoạch là "một part viết trọn trong một lượt"; đo số từ của từng part | Đạt: cả 50 part được viết trọn trong một lượt ở bản 0.1, và không part nào phải chia lại sau khi vá. Part dài nhất là `E07_MCP_server_cho_AI_client.md`, 5.821 từ; ngắn nhất là `B04_Kien_truc_ma_nguon.md`, 1.657 từ |
| C5 | File band-0 giữ nội dung quản trị | Đối chiếu bảy mục của Bảng 5 trong Long Document Structuring Method | Đạt: sáu mục có mặt, ở Mục 2 đến Mục 6 và Mục 8. Mục thứ bảy, chỉ mục thứ tự đọc, không cần: ID được cấp theo chương, tức theo đúng thứ tự đọc |
| C6 | Mọi ID của bảng và hình được định nghĩa và duy nhất | So registry ở Mục 8 với các dòng chú thích trong file; tìm mọi chỗ dẫn tới một ID | Đạt: 382 bảng và 135 hình, không ID nào trùng. Ba chỗ dẫn trỏ ra ngoài bộ: Bảng B-2, Bảng M-1 và Hình M-2 thuộc SOU-PSIM-001 và ASB-PSIM-001 |

Theo Bảng 0-6, cả sáu phép kiểm đạt. Hai con số của C4 đáng được nói thêm, vì phương pháp cảnh báo đúng về chúng. Ở bản 0.1, tổng số từ đo được là 174.390, so với 185.500 từ ước lượng ở kế hoạch: tổng thì gần, nhưng từng part thì lệch. Có 8 part dài hơn ước lượng của mình trên một phần tư, nhiều nhất là `A01_Tom_tat_dieu_hanh.md`, và 10 part ngắn hơn trên một phần tư. Bản 0.2 thêm 8.129 từ. Số từ là thước đo thô; ràng buộc thật, viết trọn trong một lượt, được giữ ở mọi part.

Ngoài sáu phép kiểm của phương pháp, sáu phép kiểm riêng của bộ tài liệu này cũng được chạy trên cả 50 part. Bốn phép đầu có từ bản 0.1; hai phép cuối được thêm ở bản 0.2:

- **Tiêu đề.** Mọi tiêu đề chương và mục con của bản 0.1 trùng từng chữ với mục lục đã duyệt, và đứng đúng thứ tự. Bản 0.2 thêm sáu mục con ở cuối hai chương: B.5.6, và Z.2.7 đến Z.2.11. Sáu mục này được duyệt cùng cả bộ, ở dòng APR-1. Bản 1.3 thêm mục con Z.2.12, theo dòng ADR-5.
- **Chỗ dẫn.** Mọi chỗ dẫn tới một mục, một chương, một bảng hoặc một hình trỏ tới thứ có thật. Mỗi bảng và mỗi hình được dẫn ít nhất hai lần: một lần trước nó, một lần sau nó.
- **Mã.** Mọi mã yêu cầu, quyết định, rủi ro, điểm mở và quyết định chờ duyệt được dùng trong văn bản nằm trong dải đã định nghĩa.
- **Mermaid.** Mọi khối Mermaid qua được trình phân tích cú pháp; nhãn nằm trong ngoặc kép và không chứa ký tự bị cấm.
- **Lược đồ.** Mười ba JSON Schema hợp lệ theo bản 2020-12. Các ví dụ YAML và JSON của SAD được trích thẳng từ file và kiểm với lược đồ: 50 phép thử ở Bảng Z2-4 và Bảng Z2-8, gồm cả các file cố ý sai.
- **Mã băm.** Các mã trong ví dụ được tính lại bằng đoạn mã ở mục B.5.6, và khớp với giá trị in trong tài liệu.

Sáu phép kiểm này đều đạt. Chúng kiểm hình thức, không kiểm nội dung: chúng không thay được việc Anh đọc và duyệt từng part.

## 8. ID registry

Mục này liệt kê mọi bảng và hình của 50 part, kèm file chứa nó. Registry được sinh tự động từ các file, nên không lệch so với nội dung.

Bảng 0-7 là registry. Cách đọc: tìm theo ID; cột cuối là file cần mở.

**Bảng 0-7 – ID registry của bảng và hình**

| ID | Tên | File |
|---|---|---|
| Bảng A1-5 | Các thay đổi của bản 0.2 | `A01_Tom_tat_dieu_hanh.md` |
| Hình A1-1 | Hai dòng dữ liệu và ba mặt phẳng của PSIM | `A01_Tom_tat_dieu_hanh.md` |
| Bảng A1-1 | Tám quyết định kiến trúc chính | `A01_Tom_tat_dieu_hanh.md` |
| Bảng A1-2 | Stack theo tầng | `A01_Tom_tat_dieu_hanh.md` |
| Bảng A1-3 | Sáu release | `A01_Tom_tat_dieu_hanh.md` |
| Bảng A1-4 | Đường đọc theo người đọc | `A01_Tom_tat_dieu_hanh.md` |
| Bảng A2-1 | Người đọc và đường đọc đề xuất | `A02_Muc_dich_pham_vi_thuat_ngu.md` |
| Hình A2-1 | Tám band của bộ tài liệu và thứ tự đọc | `A02_Muc_dich_pham_vi_thuat_ngu.md` |
| Bảng A2-2 | Phạm vi của bộ tài liệu | `A02_Muc_dich_pham_vi_thuat_ngu.md` |
| Hình A2-2 | Bốn tài liệu của dự án và thứ được chuyển giao | `A02_Muc_dich_pham_vi_thuat_ngu.md` |
| Bảng A2-3 | Các loại định danh và nơi định nghĩa | `A02_Muc_dich_pham_vi_thuat_ngu.md` |
| Bảng A3-1 | Thuật ngữ của dự án | `A02_Muc_dich_pham_vi_thuat_ngu.md` |
| Bảng A3-2 | Cặp khái niệm của 4G EPS và 5GS | `A02_Muc_dich_pham_vi_thuat_ngu.md` |
| Bảng A3-3 | Thuật ngữ công cụ | `A02_Muc_dich_pham_vi_thuat_ngu.md` |
| Bảng A3-4 | Chữ viết tắt | `A02_Muc_dich_pham_vi_thuat_ngu.md` |
| Hình A4-1 | Chuỗi truy vết từ quyết định tới chương thiết kế | `A04_Yeu_cau_va_rang_buoc.md` |
| Bảng A4-1 | Quyết định đầu vào và yêu cầu sinh ra | `A04_Yeu_cau_va_rang_buoc.md` |
| Bảng A4-2 | Hoà giải giữa hai nguồn quyết định | `A04_Yeu_cau_va_rang_buoc.md` |
| Bảng A4-3 | Yêu cầu chức năng | `A04_Yeu_cau_va_rang_buoc.md` |
| Bảng A4-4 | Yêu cầu chất lượng | `A04_Yeu_cau_va_rang_buoc.md` |
| Bảng A4-5 | Ràng buộc | `A04_Yeu_cau_va_rang_buoc.md` |
| Bảng A4-6 | Giả định | `A04_Yeu_cau_va_rang_buoc.md` |
| Bảng A4-7 | Truy vết từ yêu cầu chức năng sang chương | `A04_Yeu_cau_va_rang_buoc.md` |
| Hình A5-1 | Năm tầng định danh của nội dung | `A05_Pham_vi_noi_dung_va_danh_muc_man_hinh.md` |
| Bảng A5-1 | Quy tắc định danh | `A05_Pham_vi_noi_dung_va_danh_muc_man_hinh.md` |
| Bảng A5-2 | 24 biến thể của 4G EPS | `A05_Pham_vi_noi_dung_va_danh_muc_man_hinh.md` |
| Bảng A5-3 | 29 biến thể của 5GS | `A05_Pham_vi_noi_dung_va_danh_muc_man_hinh.md` |
| Bảng A5-4 | Số màn hình theo case và biến thể | `A05_Pham_vi_noi_dung_va_danh_muc_man_hinh.md` |
| Bảng A5-5 | Giao diện theo case của 4G EPS | `A05_Pham_vi_noi_dung_va_danh_muc_man_hinh.md` |
| Bảng A5-6 | Giao diện theo case của 5GS | `A05_Pham_vi_noi_dung_va_danh_muc_man_hinh.md` |
| Bảng A5-7 | Khả năng có gói tin theo loại bước | `A05_Pham_vi_noi_dung_va_danh_muc_man_hinh.md` |
| Bảng A5-8 | Điểm bắt tối thiểu và chỗ yếu theo case | `A05_Pham_vi_noi_dung_va_danh_muc_man_hinh.md` |
| Bảng B1-1 | Năm nguyên tắc kiến trúc | `B01_Nguyen_tac_va_quyet_dinh_kien_truc.md` |
| Hình B1-1 | Từ nguyên tắc tới quyết định kiến trúc | `B01_Nguyen_tac_va_quyet_dinh_kien_truc.md` |
| Bảng B1-2 | Sổ quyết định kiến trúc | `B01_Nguyen_tac_va_quyet_dinh_kien_truc.md` |
| Bảng B1-3 | Phương án đã loại | `B01_Nguyen_tac_va_quyet_dinh_kien_truc.md` |
| Bảng B1-4 | Đánh đổi và nợ kỹ thuật được chấp nhận | `B01_Nguyen_tac_va_quyet_dinh_kien_truc.md` |
| Bảng B2-1 | Năm vai trò và quyền hạn | `B02_Boi_canh_va_kien_truc_logic.md` |
| Bảng B2-2 | Hệ thống bên ngoài | `B02_Boi_canh_va_kien_truc_logic.md` |
| Hình B2-1 | Sơ đồ bối cảnh của PSIM | `B02_Boi_canh_va_kien_truc_logic.md` |
| Bảng B2-3 | Các use case chính | `B02_Boi_canh_va_kien_truc_logic.md` |
| Hình B3-1 | Thành phần và kho dữ liệu của PSIM | `B02_Boi_canh_va_kien_truc_logic.md` |
| Bảng B3-1 | Chín stage của evidence plane | `B02_Boi_canh_va_kien_truc_logic.md` |
| Bảng B3-2 | Danh mục thành phần | `B02_Boi_canh_va_kien_truc_logic.md` |
| Hình B3-2 | Luồng dữ liệu đầu cuối | `B02_Boi_canh_va_kien_truc_logic.md` |
| Bảng B3-3 | Ba chế độ vận hành | `B02_Boi_canh_va_kien_truc_logic.md` |
| Bảng B4-1 | Chín bounded context | `B04_Kien_truc_ma_nguon.md` |
| Hình B4-1 | Bản đồ context | `B04_Kien_truc_ma_nguon.md` |
| Hình B4-2 | Port và adapter | `B04_Kien_truc_ma_nguon.md` |
| Bảng B4-2 | Các outbound port | `B04_Kien_truc_ma_nguon.md` |
| Bảng B4-3 | Quy tắc phụ thuộc giữa các gói | `B04_Kien_truc_ma_nguon.md` |
| Hình B4-3 | Container và tiến trình lúc chạy | `B04_Kien_truc_ma_nguon.md` |
| Bảng B4-4 | Quyền của container trên các kho dữ liệu | `B04_Kien_truc_ma_nguon.md` |
| Bảng B4-5 | Phân loại lỗi của pipeline | `B04_Kien_truc_ma_nguon.md` |
| Hình B5-1 | Thực thể và quan hệ của mô hình miền | `B05_Mo_hinh_du_lieu_mien.md` |
| Bảng B5-1 | Thực thể của nửa nội dung | `B05_Mo_hinh_du_lieu_mien.md` |
| Bảng B5-2 | Thực thể của nửa bằng chứng | `B05_Mo_hinh_du_lieu_mien.md` |
| Bảng B5-3 | Hệ định danh | `B05_Mo_hinh_du_lieu_mien.md` |
| Bảng B5-4 | Quy tắc xác định trạng thái binding | `B05_Mo_hinh_du_lieu_mien.md` |
| Hình B5-2 | Vòng đời duyệt của một Binding | `B05_Mo_hinh_du_lieu_mien.md` |
| Bảng B5-5 | Tính bất biến và cách xử lý thay đổi | `B05_Mo_hinh_du_lieu_mien.md` |
| Bảng B5-6 | Nơi lưu của từng nhóm dữ liệu | `B05_Mo_hinh_du_lieu_mien.md` |
| Bảng B5-7 | Các bảng chính của PostgreSQL | `B05_Mo_hinh_du_lieu_mien.md` |
| Bảng B5-8 | Đầu vào của từng mã băm | `B05_Mo_hinh_du_lieu_mien.md` |
| Hình B5-3 | Chuỗi mã băm từ trace tới Procedure Instance | `B05_Mo_hinh_du_lieu_mien.md` |
| Bảng B6-1 | Tiêu chí lựa chọn công nghệ | `B06_Technology_stack_va_third_party.md` |
| Hình B6-1 | Stack theo tầng | `B06_Technology_stack_va_third_party.md` |
| Bảng B6-2 | Dòng phiên bản đề xuất | `B06_Technology_stack_va_third_party.md` |
| Bảng B6-3 | Third party nằm trong sản phẩm | `B06_Technology_stack_va_third_party.md` |
| Bảng B6-4 | Bên thứ ba không nằm trong sản phẩm | `B06_Technology_stack_va_third_party.md` |
| Hình B6-2 | Ranh giới tiến trình quanh mã GPL | `B06_Technology_stack_va_third_party.md` |
| Bảng B6-5 | Phương án thay thế | `B06_Technology_stack_va_third_party.md` |
| Hình B6-3 | Quy trình nâng bản của thành phần giải mã | `B06_Technology_stack_va_third_party.md` |
| Bảng B6-6 | Chính sách nâng cấp theo loại thành phần | `B06_Technology_stack_va_third_party.md` |
| Bảng B7-1 | Nguyên tắc của API | `B07_Hop_dong_API_va_dinh_dang.md` |
| Hình B7-1 | Chuỗi đọc dữ liệu của Viewer | `B07_Hop_dong_API_va_dinh_dang.md` |
| Bảng B7-2 | File tĩnh mà Viewer đọc | `B07_Hop_dong_API_va_dinh_dang.md` |
| Bảng B7-3 | Các nhóm endpoint của Studio | `B07_Hop_dong_API_va_dinh_dang.md` |
| Hình B7-2 | Thứ tự ghi khi xuất bản | `B07_Hop_dong_API_va_dinh_dang.md` |
| Bảng B7-4 | Chính sách cache của static publish | `B07_Hop_dong_API_va_dinh_dang.md` |
| Bảng B7-5 | Các phần của deep link | `B07_Hop_dong_API_va_dinh_dang.md` |
| Bảng B7-6 | Độ bền của deep link | `B07_Hop_dong_API_va_dinh_dang.md` |
| Bảng B7-7 | Mã trạng thái và tình huống lỗi | `B07_Hop_dong_API_va_dinh_dang.md` |
| Bảng B7-8 | Các loại sự kiện | `B07_Hop_dong_API_va_dinh_dang.md` |
| Hình C1-1 | Đồ thị stage của pipeline | `C01_Tong_quan_pipeline_va_nhan_trace.md` |
| Bảng C1-1 | Hợp đồng vào ra của chín stage | `C01_Tong_quan_pipeline_va_nhan_trace.md` |
| Bảng C1-2 | Khoá cache của từng stage | `C01_Tong_quan_pipeline_va_nhan_trace.md` |
| Bảng C1-3 | Các nhóm trường của Decode Manifest | `C01_Tong_quan_pipeline_va_nhan_trace.md` |
| Bảng C1-4 | Các nhóm trường của Decode Report | `C01_Tong_quan_pipeline_va_nhan_trace.md` |
| Hình C1-2 | Vòng đời của một trace trong Trace Vault | `C01_Tong_quan_pipeline_va_nhan_trace.md` |
| Bảng C2-1 | Các bước kiểm một file đầu vào | `C01_Tong_quan_pipeline_va_nhan_trace.md` |
| Hình C2-1 | Các bước gộp nhiều file thành một trace | `C01_Tong_quan_pipeline_va_nhan_trace.md` |
| Bảng C2-2 | Luật gợi ý loại node từ vai trò trong giao thức | `C01_Tong_quan_pipeline_va_nhan_trace.md` |
| Hình C2-2 | Luật nhận diện kiểu đầu vào | `C01_Tong_quan_pipeline_va_nhan_trace.md` |
| Bảng C2-3 | Biện pháp cho trace lớn | `C01_Tong_quan_pipeline_va_nhan_trace.md` |
| Bảng C3-1 | Ma trận tình huống bảo mật | `C03a_Giai_ma_bao_mat_NAS.md` |
| Hình C3-1 | Quyết định về NAS cho một ngữ cảnh bảo mật | `C03a_Giai_ma_bao_mat_NAS.md` |
| Bảng C3-2 | Field của Security Mode Command mà Probe đọc | `C03a_Giai_ma_bao_mat_NAS.md` |
| Bảng C3-3 | Security header type của NAS-EPS và cách xử lý | `C03a_Giai_ma_bao_mat_NAS.md` |
| Hình C3-2 | Chuỗi dẫn xuất key NAS của 4G và ba mức nhập | `C03a_Giai_ma_bao_mat_NAS.md` |
| Bảng C3-4 | Ba mức nhập key NAS của 4G | `C03a_Giai_ma_bao_mat_NAS.md` |
| Bảng C3-5 | Ba mức nhập key NAS của 5GS | `C03a_Giai_ma_bao_mat_NAS.md` |
| Bảng C3-6 | Hành vi của Wireshark 4.6.11 với NAS message container | `C03a_Giai_ma_bao_mat_NAS.md` |
| Hình C3-6 | Cách đọc một PDU NAS-5GS trong trace dẫn xuất | `C03a_Giai_ma_bao_mat_NAS.md` |
| Hình C3-3 | Luồng của nas-decipher | `C03a_Giai_ma_bao_mat_NAS.md` |
| Bảng C3-7 | Quy tắc sửa frame của stage Decipher | `C03a_Giai_ma_bao_mat_NAS.md` |
| Bảng C3-8 | Các dòng của key log theo phiên bản TLS | `C03b_Giai_ma_bao_mat_TLS_HTTP2_IPsec.md` |
| Bảng C3-9 | Điều kiện để giải mã một kết nối TLS | `C03b_Giai_ma_bao_mat_TLS_HTTP2_IPsec.md` |
| Bảng C3-10 | Mức độ thiếu header của HTTP/2 và kết quả | `C03b_Giai_ma_bao_mat_TLS_HTTP2_IPsec.md` |
| Bảng C3-11 | Dữ liệu key cho IKEv2 và ESP | `C03b_Giai_ma_bao_mat_TLS_HTTP2_IPsec.md` |
| Bảng C3-12 | Các loại key trong Key Store | `C03b_Giai_ma_bao_mat_TLS_HTTP2_IPsec.md` |
| Hình C3-4 | Đường đi của một key | `C03b_Giai_ma_bao_mat_TLS_HTTP2_IPsec.md` |
| Bảng C3-13 | Thông tin còn lại của một message không giải mã được | `C03b_Giai_ma_bao_mat_TLS_HTTP2_IPsec.md` |
| Hình C3-5 | Chọn giữa NO_PACKET, CIPHERED và BOUND cho một bước | `C03b_Giai_ma_bao_mat_TLS_HTTP2_IPsec.md` |
| Bảng C4-1 | Cách gọi các công cụ của Wireshark | `C04_Dissection_engine.md` |
| Hình C4-1 | Tự kiểm của worker khi khởi động | `C04_Dissection_engine.md` |
| Bảng C4-2 | Preference được profile psim đặt tường minh | `C04_Dissection_engine.md` |
| Hình C4-2 | Luồng dữ liệu của Index pass | `C04_Dissection_engine.md` |
| Hình C4-3 | Một phiên sharkd của Detail pass | `C04_Dissection_engine.md` |
| Bảng C4-3 | Các khoá trong câu trả lời frame của sharkd | `C04_Dissection_engine.md` |
| Bảng C4-4 | Các trường hợp một frame chứa nhiều PDU | `C04_Dissection_engine.md` |
| Hình C4-4 | Chỉ số con trong một frame có hai DATA chunk | `C04_Dissection_engine.md` |
| Hình C4-5 | Chia Index pass thành nhiều tiến trình | `C04_Dissection_engine.md` |
| Bảng C4-5 | Biện pháp hiệu năng của dissection engine | `C04_Dissection_engine.md` |
| Bảng C4-6 | Số đo cần lấy ở R0 | `C04_Dissection_engine.md` |
| Bảng C4-7 | Dạng khoảng cách của dissector và cách xử lý | `C04_Dissection_engine.md` |
| Bảng C5-1 | Các trường của Message Record | `C05_Message_Index.md` |
| Bảng C5-2 | Nhận diện bản trùng và bản gửi lại | `C05_Message_Index.md` |
| Bảng C5-3 | Protocol adapter của 4G EPS | `C05_Message_Index.md` |
| Bảng C5-4 | Protocol adapter của 5GS | `C05_Message_Index.md` |
| Hình C5-1 | Dựng Message Record cho một message SBI | `C05_Message_Index.md` |
| Bảng C5-5 | Ví dụ ánh xạ từ method và path sang service operation | `C05_Message_Index.md` |
| Bảng C5-6 | Luật suy ra giao diện | `C05_Message_Index.md` |
| Bảng C5-7 | Lựa chọn lưu trữ của Message Index | `C05_Message_Index.md` |
| Bảng C6-1 | Định danh của 4G EPS | `C06_Tuong_quan_UE.md` |
| Bảng C6-2 | Định danh của 5GS | `C06_Tuong_quan_UE.md` |
| Bảng C6-3 | Các loại luật liên kết | `C06_Tuong_quan_UE.md` |
| Hình C6-1 | Identity graph của một UE sau Attach | `C06_Tuong_quan_UE.md` |
| Hình C6-2 | Xử lý một message trong stage Correlate | `C06_Tuong_quan_UE.md` |
| Bảng C6-4 | Tình huống khó của tương quan và cách xử lý | `C06_Tuong_quan_UE.md` |
| Hình C6-3 | Chuỗi nối định danh của 5GS | `C06_Tuong_quan_UE.md` |
| Bảng C6-5 | Nguồn định danh trên SBI và PFCP | `C06_Tuong_quan_UE.md` |
| Bảng C6-6 | Đầu ra của stage Correlate | `C06_Tuong_quan_UE.md` |
| Bảng C7-1 | Các phần của một signature | `C07_Phat_hien_procedure.md` |
| Hình C7-1 | Vòng đời của một ứng viên trong bộ máy so khớp | `C07_Phat_hien_procedure.md` |
| Bảng C7-2 | Discriminator chính của các biến thể 4G | `C07_Phat_hien_procedure.md` |
| Bảng C7-3 | Discriminator chính của các biến thể 5GS | `C07_Phat_hien_procedure.md` |
| Bảng C7-4 | Quan hệ giữa các Procedure Instance | `C07_Phat_hien_procedure.md` |
| Hình C7-2 | Instance lồng nhau và nối tiếp trên một đoạn timeline | `C07_Phat_hien_procedure.md` |
| Bảng C7-5 | Thành phần của điểm tin cậy | `C07_Phat_hien_procedure.md` |
| Bảng C7-6 | Ba mức tin cậy và cách hiển thị | `C07_Phat_hien_procedure.md` |
| Bảng C7-7 | Stage Detect ở hai kiểu đầu vào | `C07_Phat_hien_procedure.md` |
| Bảng C7-8 | Các trường của Procedure Instance | `C07_Phat_hien_procedure.md` |
| Bảng C7-9 | Năm category của outcome | `C07_Phat_hien_procedure.md` |
| Bảng C7-10 | Ba loại failure signature | `C07_Phat_hien_procedure.md` |
| Bảng C8-1 | Bốn phép kiểm của step matcher | `C08_Binding_va_Evidence_Pack.md` |
| Hình C8-1 | Các pha của thuật toán binding | `C08_Binding_va_Evidence_Pack.md` |
| Bảng C8-2 | Giá trị của method và độ tin cậy của binding | `C08_Binding_va_Evidence_Pack.md` |
| Bảng C8-3 | Ý nghĩa và hiển thị của bốn trạng thái | `C08_Binding_va_Evidence_Pack.md` |
| Bảng C8-4 | Thao tác ghi đè binding | `C08_Binding_va_Evidence_Pack.md` |
| Hình C8-2 | Quy trình review và phê duyệt một Evidence Pack | `C08_Binding_va_Evidence_Pack.md` |
| Bảng C8-5 | Danh sách kiểm của Reviewer | `C08_Binding_va_Evidence_Pack.md` |
| Bảng C8-6 | Các file của một Evidence Pack | `C08_Binding_va_Evidence_Pack.md` |
| Bảng C8-7 | Loại thay đổi và cách bind lại | `C08_Binding_va_Evidence_Pack.md` |
| Hình C8-3 | Một bước CIPHERED sau khi trace được giải mã lại với key mới | `C08_Binding_va_Evidence_Pack.md` |
| Bảng C9-1 | Bảy loại dữ liệu trong trace | `C09_Rieng_tu_va_du_lieu_thue_bao.md` |
| Bảng C9-2 | Danh mục định danh và cách thay | `C09_Rieng_tu_va_du_lieu_thue_bao.md` |
| Bảng C9-3 | So sánh chế độ raw và chế độ pseudonymized | `C09_Rieng_tu_va_du_lieu_thue_bao.md` |
| Hình C9-1 | Privacy filter đứng ở mọi lối ra | `C09_Rieng_tu_va_du_lieu_thue_bao.md` |
| Hình C9-2 | Tính giá trị giả của một định danh | `C09_Rieng_tu_va_du_lieu_thue_bao.md` |
| Bảng C9-4 | Xử lý giá trị trong Message Detail | `C09_Rieng_tu_va_du_lieu_thue_bao.md` |
| Hình C9-3 | Hai lớp của privacy filter | `C09_Rieng_tu_va_du_lieu_thue_bao.md` |
| Bảng C9-5 | Lối ra của dữ liệu và quy tắc | `C09_Rieng_tu_va_du_lieu_thue_bao.md` |
| Bảng C9-6 | Quy tắc chọn model theo loại trace | `C09_Rieng_tu_va_du_lieu_thue_bao.md` |
| Bảng C9-7 | Quy tắc thay cho từng loại định danh | `C09_Rieng_tu_va_du_lieu_thue_bao.md` |
| Bảng C9-8 | Các dạng mà lớp thứ hai tìm | `C09_Rieng_tu_va_du_lieu_thue_bao.md` |
| Bảng C10-1 | Cấu hình của một phiên live | `C10_Live_capture.md` |
| Hình C10-1 | Pipeline tăng dần của một phiên live | `C10_Live_capture.md` |
| Bảng C10-2 | Các stage ở chế độ lô và chế độ live | `C10_Live_capture.md` |
| Bảng C10-3 | Giải mã trong phiên live theo tình huống | `C10_Live_capture.md` |
| Bảng C10-4 | Ngân sách độ trễ của phiên live | `C10_Live_capture.md` |
| Hình C10-2 | Sự kiện live đi từ worker tới trình duyệt | `C10_Live_capture.md` |
| Hình C10-3 | Trạng thái của một phiên live | `C10_Live_capture.md` |
| Bảng C10-5 | Rủi ro của live capture và biện pháp | `C10_Live_capture.md` |
| Hình C11-1 | Ranh giới giữa deviation engine và model | `C11_Outcome_va_deviation_engine.md` |
| Bảng C11-1 | Phân công giữa engine, model và con người | `C11_Outcome_va_deviation_engine.md` |
| Hình C11-2 | Các lượt của deviation engine | `C11_Outcome_va_deviation_engine.md` |
| Bảng C11-2 | Chín loại sai lệch | `C11_Outcome_va_deviation_engine.md` |
| Hình C11-3 | Khi nào một bước không có gói là sai lệch | `C11_Outcome_va_deviation_engine.md` |
| Bảng C11-3 | Kết quả so một key IE với giá trị mong đợi | `C11_Outcome_va_deviation_engine.md` |
| Bảng C11-4 | Các chiều so sánh giữa hai instance | `C11_Outcome_va_deviation_engine.md` |
| Hình C11-4 | Điểm rẽ giữa một instance thành công và một instance lỗi | `C11_Outcome_va_deviation_engine.md` |
| Bảng C11-5 | Các phần của Deviation Report | `C11_Outcome_va_deviation_engine.md` |
| Bảng C11-6 | Các loại giới hạn của Deviation Report | `C11_Outcome_va_deviation_engine.md` |
| Hình D1-1 | Các cấp của nội dung và file chứa | `D01_Scenario_Pack_va_DSL.md` |
| Bảng D1-1 | Trường của case, biến thể và màn hình | `D01_Scenario_Pack_va_DSL.md` |
| Bảng D1-2 | Lifeline, vai và nhóm | `D01_Scenario_Pack_va_DSL.md` |
| Bảng D1-3 | Sáu loại step | `D01_Scenario_Pack_va_DSL.md` |
| Bảng D1-4 | Thành phần của trường match | `D01_Scenario_Pack_va_DSL.md` |
| Bảng D1-5 | Phân biệt optional và observable | `D01_Scenario_Pack_va_DSL.md` |
| Bảng D1-6 | Các chiều trạng thái của UE | `D01_Scenario_Pack_va_DSL.md` |
| Hình D1-2 | Kiểm tra nhất quán của trạng thái | `D01_Scenario_Pack_va_DSL.md` |
| Bảng D1-7 | Ba loại tham chiếu của một step | `D01_Scenario_Pack_va_DSL.md` |
| Hình D1-3 | Luồng validate và build của Scenario Pack | `D01_Scenario_Pack_va_DSL.md` |
| Bảng D1-8 | Các quy tắc kiểm của Scenario Pack | `D01_Scenario_Pack_va_DSL.md` |
| Hình D1-4 | Luồng của biến thể 4g/3a, S1 Release do eNB khởi tạo | `D01_Scenario_Pack_va_DSL.md` |
| Bảng D1-9 | Đối chiếu ví dụ 4g/3a với các khái niệm của chương | `D01_Scenario_Pack_va_DSL.md` |
| Hình D2-1 | Topology hai thành phố của 4G | `D02_Story_va_ban_do_Home.md` |
| Bảng D2-1 | Phần tử của bản đồ 4G và lý do có mặt | `D02_Story_va_ban_do_Home.md` |
| Bảng D2-2 | Hành trình của UE A qua 11 case | `D02_Story_va_ban_do_Home.md` |
| Hình D2-2 | Topology của 5GS | `D02_Story_va_ban_do_Home.md` |
| Bảng D2-3 | Phần tử tương ứng giữa bản đồ 4G và bản đồ 5GS | `D02_Story_va_ban_do_Home.md` |
| Hình D2-3 | Trạng thái của UE và các case gây chuyển, ở 4G | `D02_Story_va_ban_do_Home.md` |
| Bảng D2-4 | Trạng thái của UE và cách hiển thị | `D02_Story_va_ban_do_Home.md` |
| Hình D2-4 | Điều hướng từ bản đồ Home tới màn hình Scenario | `D02_Story_va_ban_do_Home.md` |
| Bảng D2-5 | Thông tin của một biến thể trong bảng của case | `D02_Story_va_ban_do_Home.md` |
| Hình D2-5 | Trạng thái của UE ở 5GS, có RRC_INACTIVE | `D02_Story_va_ban_do_Home.md` |
| Bảng D2-6 | RRC_INACTIVE trên bản đồ Home của 5GS | `D02_Story_va_ban_do_Home.md` |
| Bảng D2-7 | Bảy chặng nối của story | `D02_Story_va_ban_do_Home.md` |
| Bảng D2-8 | Vị trí của node trên bản đồ | `D02_Story_va_ban_do_Home.md` |
| Bảng D3-1 | Các phần của phiếu đặc tả biến thể | `D03a_Man_hinh_4G_case_1_den_5.md` |
| Bảng D3-2 | Ký hiệu trong bảng bước | `D03a_Man_hinh_4G_case_1_den_5.md` |
| Hình D3-1 | Câu hỏi phân biệt các biến thể của case 1 đến 5 | `D03a_Man_hinh_4G_case_1_den_5.md` |
| Bảng D3-3 | Biến thể 4g/1a, màn hình security | `D03a_Man_hinh_4G_case_1_den_5.md` |
| Bảng D3-4 | Biến thể 4g/1a, màn hình session | `D03a_Man_hinh_4G_case_1_den_5.md` |
| Bảng D3-5 | Biến thể 4g/1a, màn hình completion | `D03a_Man_hinh_4G_case_1_den_5.md` |
| Bảng D3-6 | Biến thể 4g/1c, thay đổi so với 1a | `D03a_Man_hinh_4G_case_1_den_5.md` |
| Bảng D3-7 | Biến thể 4g/1d, thay đổi so với 1a | `D03a_Man_hinh_4G_case_1_den_5.md` |
| Bảng D3-8 | Biến thể 4g/2a, màn hình main | `D03a_Man_hinh_4G_case_1_den_5.md` |
| Bảng D3-9 | Biến thể 4g/2b, 2c, 2d, thay đổi so với 2a | `D03a_Man_hinh_4G_case_1_den_5.md` |
| Bảng D3-10 | Biến thể 4g/3b, thay đổi so với 3a | `D03a_Man_hinh_4G_case_1_den_5.md` |
| Bảng D3-11 | Biến thể 4g/4a, màn hình main | `D03a_Man_hinh_4G_case_1_den_5.md` |
| Bảng D3-12 | Biến thể 4g/4b, các bước đứng trước luồng của 4a | `D03a_Man_hinh_4G_case_1_den_5.md` |
| Bảng D3-13 | Biến thể 4g/5a, màn hình main | `D03a_Man_hinh_4G_case_1_den_5.md` |
| Bảng D3-14 | Biến thể 4g/5b, thay đổi so với 5a | `D03a_Man_hinh_4G_case_1_den_5.md` |
| Hình D3-2 | Câu hỏi phân biệt các biến thể của case 6 đến 11 | `D03b_Man_hinh_4G_case_6_den_11.md` |
| Hình D3-3 | Ba màn hình của S1 handover và đường dữ liệu | `D03b_Man_hinh_4G_case_6_den_11.md` |
| Bảng D3-15 | Biến thể 4g/6a, màn hình preparation | `D03b_Man_hinh_4G_case_6_den_11.md` |
| Bảng D3-16 | Biến thể 4g/6a, màn hình execution | `D03b_Man_hinh_4G_case_6_den_11.md` |
| Bảng D3-17 | Biến thể 4g/6a, màn hình completion | `D03b_Man_hinh_4G_case_6_den_11.md` |
| Bảng D3-18 | Biến thể 4g/6b, ba màn hình | `D03b_Man_hinh_4G_case_6_den_11.md` |
| Bảng D3-19 | Biến thể 4g/7a, màn hình main | `D03b_Man_hinh_4G_case_6_den_11.md` |
| Bảng D3-20 | Biến thể 4g/8a và 4g/8b, màn hình tau | `D03b_Man_hinh_4G_case_6_den_11.md` |
| Bảng D3-21 | Biến thể 4g/9a, màn hình main | `D03b_Man_hinh_4G_case_6_den_11.md` |
| Bảng D3-22 | Biến thể 4g/10b, màn hình main | `D03b_Man_hinh_4G_case_6_den_11.md` |
| Bảng D3-23 | Biến thể 4g/10a và 4g/10c | `D03b_Man_hinh_4G_case_6_den_11.md` |
| Bảng D3-24 | Biến thể 4g/11a, màn hình identification | `D03b_Man_hinh_4G_case_6_den_11.md` |
| Bảng D3-25 | Biến thể 4g/11a, màn hình session và completion, thay đổi so với 1a | `D03b_Man_hinh_4G_case_6_den_11.md` |
| Bảng D3-26 | Biến thể 4g/11b, thay đổi so với 11a | `D03b_Man_hinh_4G_case_6_den_11.md` |
| Bảng D4-1 | Điểm khác của phiếu 5GS so với 4G | `D04a_Man_hinh_5GS_case_1_den_3.md` |
| Hình D4-1 | Câu hỏi phân biệt các biến thể 5GS của case 1 đến 3 | `D04a_Man_hinh_5GS_case_1_den_3.md` |
| Bảng D4-2 | Biến thể 5g/1a, màn hình security | `D04a_Man_hinh_5GS_case_1_den_3.md` |
| Bảng D4-3 | Biến thể 5g/1a, màn hình registration | `D04a_Man_hinh_5GS_case_1_den_3.md` |
| Bảng D4-4 | Biến thể 5g/1b, màn hình main | `D04a_Man_hinh_5GS_case_1_den_3.md` |
| Bảng D4-5 | Biến thể 5g/1c và 5g/1d, thay đổi so với 1a | `D04a_Man_hinh_5GS_case_1_den_3.md` |
| Bảng D4-6 | Biến thể 5g/2a, màn hình main | `D04a_Man_hinh_5GS_case_1_den_3.md` |
| Bảng D4-7 | Biến thể 5g/2b, 2c, 2d, thay đổi so với 2a | `D04a_Man_hinh_5GS_case_1_den_3.md` |
| Bảng D4-8 | Biến thể 5g/3a, màn hình main | `D04a_Man_hinh_5GS_case_1_den_3.md` |
| Hình D4-2 | Thứ tự giải phóng ở 4g/3a và 5g/3a | `D04a_Man_hinh_5GS_case_1_den_3.md` |
| Bảng D4-9 | Biến thể 5g/3b và 5g/3c | `D04a_Man_hinh_5GS_case_1_den_3.md` |
| Hình D4-3 | Câu hỏi phân biệt các biến thể 5GS của case 4 đến 7 | `D04b_Man_hinh_5GS_case_4_den_7.md` |
| Bảng D4-10 | Biến thể 5g/4a, màn hình main | `D04b_Man_hinh_5GS_case_4_den_7.md` |
| Bảng D4-11 | Biến thể 5g/4b, các bước đứng trước luồng của 4a | `D04b_Man_hinh_5GS_case_4_den_7.md` |
| Bảng D4-12 | Biến thể 5g/4c, màn hình main | `D04b_Man_hinh_5GS_case_4_den_7.md` |
| Bảng D4-13 | Biến thể 5g/4d, thay đổi so với 4c | `D04b_Man_hinh_5GS_case_4_den_7.md` |
| Bảng D4-14 | Biến thể 5g/5a, màn hình main | `D04b_Man_hinh_5GS_case_4_den_7.md` |
| Bảng D4-15 | Biến thể 5g/5b, thay đổi so với 5a | `D04b_Man_hinh_5GS_case_4_den_7.md` |
| Bảng D4-16 | Biến thể 5g/6a, màn hình preparation | `D04b_Man_hinh_5GS_case_4_den_7.md` |
| Bảng D4-17 | Biến thể 5g/6a, màn hình execution | `D04b_Man_hinh_5GS_case_4_den_7.md` |
| Bảng D4-18 | Biến thể 5g/6b, màn hình main | `D04b_Man_hinh_5GS_case_4_den_7.md` |
| Hình D4-4 | Ba vùng lồng nhau và loại cập nhật khi UE ra khỏi mỗi vùng | `D04b_Man_hinh_5GS_case_4_den_7.md` |
| Bảng D4-19 | Biến thể 5g/7b, màn hình main | `D04b_Man_hinh_5GS_case_4_den_7.md` |
| Hình D4-5 | Câu hỏi phân biệt các biến thể 5GS của case 8 đến 11 | `D04c_Man_hinh_5GS_case_8_den_11.md` |
| Bảng D4-20 | Biến thể 5g/8a và 5g/8b, màn hình registration | `D04c_Man_hinh_5GS_case_8_den_11.md` |
| Bảng D4-21 | Biến thể 5g/9a, màn hình main | `D04c_Man_hinh_5GS_case_8_den_11.md` |
| Bảng D4-22 | Biến thể 5g/10b, màn hình main | `D04c_Man_hinh_5GS_case_8_den_11.md` |
| Bảng D4-23 | Biến thể 5g/10a và 5g/10c | `D04c_Man_hinh_5GS_case_8_den_11.md` |
| Bảng D4-24 | Biến thể 5g/11a, màn hình context | `D04c_Man_hinh_5GS_case_8_den_11.md` |
| Bảng D4-25 | Biến thể 5g/11a, màn hình registration, thay đổi so với 1a | `D04c_Man_hinh_5GS_case_8_den_11.md` |
| Bảng D4-26 | Biến thể 5g/11b, thay đổi so với 11a | `D04c_Man_hinh_5GS_case_8_den_11.md` |
| Hình D4-6 | Số màn hình theo case, 4G và 5GS | `D04c_Man_hinh_5GS_case_8_den_11.md` |
| Bảng D4-27 | Khác biệt chính giữa 4G và 5GS qua 11 case | `D04c_Man_hinh_5GS_case_8_den_11.md` |
| Bảng D5-1 | Ba việc của tab Spec | `D05_Message_Spec_Catalog.md` |
| Hình D5-1 | Từ nguồn của 3GPP tới tab Spec | `D05_Message_Spec_Catalog.md` |
| Bảng D5-2 | Ba cách lấy cấu trúc message của NAS | `D05_Message_Spec_Catalog.md` |
| Bảng D5-3 | IE của S1AP UE Context Release Request, lấy từ module ASN.1 qua pycrate | `D05_Message_Spec_Catalog.md` |
| Bảng D5-4 | Nguồn của GTPv2-C, PFCP và Diameter | `D05_Message_Spec_Catalog.md` |
| Bảng D5-5 | Các bước của pipeline sinh catalog | `D05_Message_Spec_Catalog.md` |
| Bảng D5-6 | Khoá ghép IE của spec với node của cây giải mã | `D05_Message_Spec_Catalog.md` |
| Bảng D5-7 | Năm tình trạng của một IE sau khi ghép | `D05_Message_Spec_Catalog.md` |
| Bảng D5-8 | Phương án xử lý bản quyền của catalog | `D05_Message_Spec_Catalog.md` |
| Hình D6-1 | Luồng của một thay đổi nội dung | `D06_Quy_trinh_bien_soan.md` |
| Bảng D6-1 | Trạng thái của một biến thể về nội dung | `D06_Quy_trinh_bien_soan.md` |
| Bảng D6-2 | Quy tắc trình bày diagram | `D06_Quy_trinh_bien_soan.md` |
| Hình D6-2 | Chuỗi kiểm tra tự động của một merge request nội dung | `D06_Quy_trinh_bien_soan.md` |
| Bảng D6-3 | Kiểm tra tự động thêm trong CI | `D06_Quy_trinh_bien_soan.md` |
| Hình D6-3 | Vòng đời của một tham chiếu spec | `D06_Quy_trinh_bien_soan.md` |
| Bảng D6-4 | Đơn vị công việc của pack lõi | `D06_Quy_trinh_bien_soan.md` |
| Bảng D6-5 | Ước lượng công biên soạn của pack lõi | `D06_Quy_trinh_bien_soan.md` |
| Hình D6-4 | Cơ cấu công biên soạn của pack lõi, tính bằng giờ | `D06_Quy_trinh_bien_soan.md` |
| Hình E1-1 | Module của frontend và quan hệ phụ thuộc | `E01_Kien_truc_frontend_va_Home.md` |
| Bảng E1-1 | Trách nhiệm của các module frontend | `E01_Kien_truc_frontend_va_Home.md` |
| Bảng E1-2 | Bảng route của frontend | `E01_Kien_truc_frontend_va_Home.md` |
| Bảng E1-3 | Ba loại trạng thái của frontend | `E01_Kien_truc_frontend_va_Home.md` |
| Hình E1-2 | Luồng dữ liệu khi mở popup | `E01_Kien_truc_frontend_va_Home.md` |
| Bảng E1-4 | Ngân sách hiệu năng của frontend | `E01_Kien_truc_frontend_va_Home.md` |
| Bảng E1-5 | Biện pháp accessibility | `E01_Kien_truc_frontend_va_Home.md` |
| Hình E1-3 | Khởi động và chọn chế độ | `E01_Kien_truc_frontend_va_Home.md` |
| Bảng E1-6 | Chức năng theo chế độ | `E01_Kien_truc_frontend_va_Home.md` |
| Hình E2-1 | Bố cục của màn hình Home | `E01_Kien_truc_frontend_va_Home.md` |
| Bảng E2-1 | Thành phần của màn hình Home | `E01_Kien_truc_frontend_va_Home.md` |
| Bảng E2-2 | Hành vi khi đổi công tắc 4G và 5GS | `E01_Kien_truc_frontend_va_Home.md` |
| Hình E2-2 | Hoạt cảnh của một chặng của story | `E01_Kien_truc_frontend_va_Home.md` |
| Bảng E2-3 | Cách diễn các loại chặng | `E01_Kien_truc_frontend_va_Home.md` |
| Hình E3-1 | Bốn bước của việc render một màn hình | `E03_Man_hinh_Scenario_va_renderer.md` |
| Bảng E3-1 | Cách tính lưới của layout | `E03_Man_hinh_Scenario_va_renderer.md` |
| Bảng E3-2 | Quy tắc vẽ khi lifeline bị ẩn hoặc nhóm bị gập | `E03_Man_hinh_Scenario_va_renderer.md` |
| Bảng E3-3 | Cách vẽ sáu loại step | `E03_Man_hinh_Scenario_va_renderer.md` |
| Bảng E3-4 | Cách vẽ trạng thái binding trên mũi tên | `E03_Man_hinh_Scenario_va_renderer.md` |
| Hình E3-2 | Dải trạng thái trong một biến thể nhiều màn hình | `E03_Man_hinh_Scenario_va_renderer.md` |
| Bảng E3-5 | Phím tắt của màn hình Scenario | `E03_Man_hinh_Scenario_va_renderer.md` |
| Hình E3-3 | Căn hàng hai diagram trong chế độ so sánh | `E03_Man_hinh_Scenario_va_renderer.md` |
| Bảng E3-6 | Tuỳ chọn khi xuất diagram | `E03_Man_hinh_Scenario_va_renderer.md` |
| Hình E4-1 | Bố cục của popup | `E04_Popup_message.md` |
| Bảng E4-1 | Nội dung của phần đầu popup | `E04_Popup_message.md` |
| Bảng E4-2 | Dấu trên một dòng của cây IE | `E04_Popup_message.md` |
| Bảng E4-3 | Các lớp tô của tab Hex | `E04_Popup_message.md` |
| Hình E4-2 | Tô vùng byte theo hai chiều | `E04_Popup_message.md` |
| Bảng E4-4 | Các loại data source | `E04_Popup_message.md` |
| Hình E4-3 | Data source của một message NAS đã giải mã | `E04_Popup_message.md` |
| Bảng E4-5 | Cột của tab Spec | `E04_Popup_message.md` |
| Hình E4-4 | Chọn tab mở sẵn theo trạng thái của bước | `E04_Popup_message.md` |
| Bảng E4-6 | Mã lý do và câu hiển thị | `E04_Popup_message.md` |
| Bảng E4-7 | Nội dung popup ở trạng thái CIPHERED | `E04_Popup_message.md` |
| Bảng E4-8 | Lý do một bước có nhiều message | `E04_Popup_message.md` |
| Bảng E4-9 | Thông tin frame trong popup | `E04_Popup_message.md` |
| Bảng E4-10 | Thao tác sao chép trong popup | `E04_Popup_message.md` |
| Hình E5-1 | Luồng công việc của một trace trong Studio | `E05_Studio.md` |
| Bảng E5-1 | Màn hình của Studio, vai và endpoint | `E05_Studio.md` |
| Bảng E5-2 | Các phần của báo cáo Probe | `E05_Studio.md` |
| Bảng E5-3 | Biểu mẫu nhập key | `E05_Studio.md` |
| Bảng E5-4 | Cột của danh sách Procedure Instance | `E05_Studio.md` |
| Hình E5-2 | Bố cục của binding editor | `E05_Studio.md` |
| Bảng E5-5 | Thao tác ghi đè trong binding editor | `E05_Studio.md` |
| Hình E5-3 | Vòng đời của một bản nháp chú thích do AI đề xuất | `E05_Studio.md` |
| Bảng E5-6 | Các nhóm audit event | `E05_Studio.md` |
| Hình E6-1 | Bố cục của màn hình Live | `E06_Man_hinh_Live.md` |
| Bảng E6-1 | Từ sự kiện tới màn hình | `E06_Man_hinh_Live.md` |
| Hình E6-2 | Theo dõi một instance đang chạy | `E06_Man_hinh_Live.md` |
| Bảng E6-2 | Trạng thái hiển thị của một bước trong phiên live | `E06_Man_hinh_Live.md` |
| Bảng E6-3 | Giới hạn của màn hình Live | `E06_Man_hinh_Live.md` |
| Hình E7-1 | Vòng đời của một phiên MCP | `E07_MCP_server_cho_AI_client.md` |
| Hình E7-2 | Bốn nhóm tool và thứ tự dùng thông thường | `E07_MCP_server_cho_AI_client.md` |
| Bảng E7-1 | Mười một tool của `psim mcp` | `E07_MCP_server_cho_AI_client.md` |
| Bảng E7-2 | Ba MCP prompt | `E07_MCP_server_cho_AI_client.md` |
| Bảng E7-3 | Resource của `psim mcp` | `E07_MCP_server_cho_AI_client.md` |
| Hình E7-3 | Đường đi của một kết quả tool qua privacy gate | `E07_MCP_server_cho_AI_client.md` |
| Bảng E7-4 | Giới hạn của kết quả tool | `E07_MCP_server_cho_AI_client.md` |
| Bảng E7-5 | Mã lỗi của tool | `E07_MCP_server_cho_AI_client.md` |
| Bảng E7-6 | Ba nhãn bằng chứng của một chẩn đoán | `E07_MCP_server_cho_AI_client.md` |
| Bảng E7-7 | Luật kiểm một bản nháp chú thích | `E07_MCP_server_cho_AI_client.md` |
| Hình E7-4 | Từ lời gọi `propose_annotation` tới hộp chờ | `E07_MCP_server_cho_AI_client.md` |
| Bảng E7-8 | Tham số khởi chạy của `psim mcp` | `E07_MCP_server_cho_AI_client.md` |
| Hình E7-5 | Phiên MCP có mở được một trace hay không | `E07_MCP_server_cho_AI_client.md` |
| Bảng E7-9 | Audit event của MCP server | `E07_MCP_server_cho_AI_client.md` |
| Bảng E7-10 | Kiểm thử của MCP server | `E07_MCP_server_cho_AI_client.md` |
| Bảng F1-1 | Thành phần của một Extension Pack | `F01_Khung_mo_rong_N26_va_NSA.md` |
| Bảng F1-2 | Bảy Extension Pack đề xuất | `F01_Khung_mo_rong_N26_va_NSA.md` |
| Hình F1-1 | Extension Pack cắm vào lõi ở đâu | `F01_Khung_mo_rong_N26_va_NSA.md` |
| Bảng F1-3 | Các điểm mở rộng và ranh giới | `F01_Khung_mo_rong_N26_va_NSA.md` |
| Bảng F1-4 | Việc tổng quát hoá của lõi mà band F cần | `F01_Khung_mo_rong_N26_va_NSA.md` |
| Bảng F1-5 | Story đề xuất cho bảy miền (Đề xuất — chờ duyệt) | `F01_Khung_mo_rong_N26_va_NSA.md` |
| Bảng F1-6 | Tiêu chí hoàn thành một Extension Pack | `F01_Khung_mo_rong_N26_va_NSA.md` |
| Bảng F2-1 | Biến thể đề xuất của pack N26 (Đề xuất — chờ duyệt) | `F01_Khung_mo_rong_N26_va_NSA.md` |
| Hình F2-1 | Khung của handover từ 5GS sang EPS qua N26 (Đề xuất — chờ duyệt) | `F01_Khung_mo_rong_N26_va_NSA.md` |
| Bảng F2-2 | Những gì pack N26 thêm | `F01_Khung_mo_rong_N26_va_NSA.md` |
| Bảng F2-3 | Luật tương quan giữa EPS và 5GS | `F01_Khung_mo_rong_N26_va_NSA.md` |
| Hình F2-2 | Identity graph nối hai hệ | `F01_Khung_mo_rong_N26_va_NSA.md` |
| Bảng F2-4 | Biến thể đề xuất của pack NSA (Đề xuất — chờ duyệt) | `F01_Khung_mo_rong_N26_va_NSA.md` |
| Hình F2-3 | Khung của SgNB Addition với bearer chia ở gNB (Đề xuất — chờ duyệt) | `F01_Khung_mo_rong_N26_va_NSA.md` |
| Bảng F2-5 | Nhu cầu trace của pack N26 và pack NSA | `F01_Khung_mo_rong_N26_va_NSA.md` |
| Bảng F3-1 | Biến thể đề xuất của roaming 4G (Đề xuất — chờ duyệt) | `F03_Roaming_va_slicing.md` |
| Bảng F3-2 | Field của Diameter dùng cho roaming | `F03_Roaming_va_slicing.md` |
| Bảng F3-3 | Biến thể đề xuất của roaming 5GS (Đề xuất — chờ duyệt) | `F03_Roaming_va_slicing.md` |
| Hình F3-1 | Một request SBI đi qua hai SEPP (Đề xuất — chờ duyệt) | `F03_Roaming_va_slicing.md` |
| Bảng F3-4 | Hai kiểu bảo vệ của N32-f và khả năng đọc | `F03_Roaming_va_slicing.md` |
| Hình F3-2 | Bản đồ hai PLMN của pack roaming (Đề xuất — chờ duyệt) | `F03_Roaming_va_slicing.md` |
| Bảng F3-5 | Biến thể đề xuất của pack slicing (Đề xuất — chờ duyệt) | `F03_Roaming_va_slicing.md` |
| Hình F3-3 | Khung của xác thực riêng cho slice (Đề xuất — chờ duyệt) | `F03_Roaming_va_slicing.md` |
| Bảng F3-6 | Nhu cầu trace của pack roaming và pack slicing | `F03_Roaming_va_slicing.md` |
| Hình F4-1 | Khung của Registration qua N3IWF (Đề xuất — chờ duyệt) | `F04_Non_3GPP_access.md` |
| Bảng F4-1 | Biến thể đề xuất của pack non-3GPP access (Đề xuất — chờ duyệt) | `F04_Non_3GPP_access.md` |
| Hình F4-2 | Các lớp bảo mật của NAS qua non-3GPP access | `F04_Non_3GPP_access.md` |
| Bảng F4-2 | Khả năng của Wireshark theo từng lớp | `F04_Non_3GPP_access.md` |
| Hình F4-3 | Bước tách NAS của pack non-3GPP access | `F04_Non_3GPP_access.md` |
| Bảng F4-3 | Trạng thái của các bước theo key có sẵn | `F04_Non_3GPP_access.md` |
| Bảng F4-4 | Lifeline và giao diện của pack non-3GPP access | `F04_Non_3GPP_access.md` |
| Bảng F4-5 | Luật tương quan của pack non-3GPP access | `F04_Non_3GPP_access.md` |
| Bảng F4-6 | Nhu cầu trace của pack non-3GPP access | `F04_Non_3GPP_access.md` |
| Bảng F5-1 | Biến thể đề xuất của pack IMS (Đề xuất — chờ duyệt) | `F05_IMS_VoNR_va_charging.md` |
| Hình F5-1 | Khung của cuộc gọi đi VoLTE với bearer dành riêng (Đề xuất — chờ duyệt) | `F05_IMS_VoNR_va_charging.md` |
| Bảng F5-2 | Giao thức của pack IMS | `F05_IMS_VoNR_va_charging.md` |
| Bảng F5-3 | Luật tương quan của pack IMS | `F05_IMS_VoNR_va_charging.md` |
| Hình F5-2 | Dẫn xuất key cho ESP trên Gm (Đề xuất — chờ duyệt) | `F05_IMS_VoNR_va_charging.md` |
| Bảng F5-4 | Ba trường hợp của ESP trên Gm | `F05_IMS_VoNR_va_charging.md` |
| Bảng F5-5 | Lifeline của pack IMS | `F05_IMS_VoNR_va_charging.md` |
| Bảng F5-6 | Nhu cầu trace của pack IMS | `F05_IMS_VoNR_va_charging.md` |
| Bảng F6-1 | Giao diện charging của 4G | `F05_IMS_VoNR_va_charging.md` |
| Hình F6-1 | Vòng đời của một phiên charging online trên Gy (Đề xuất — chờ duyệt) | `F05_IMS_VoNR_va_charging.md` |
| Bảng F6-2 | Biến thể đề xuất của pack charging (Đề xuất — chờ duyệt) | `F05_IMS_VoNR_va_charging.md` |
| Hình F6-2 | Biến thể charging là một lớp mở rộng của biến thể lõi (Đề xuất — chờ duyệt) | `F05_IMS_VoNR_va_charging.md` |
| Bảng F6-3 | Luật tương quan của pack charging | `F05_IMS_VoNR_va_charging.md` |
| Bảng F6-4 | Nhu cầu trace của pack charging | `F05_IMS_VoNR_va_charging.md` |
| Bảng G1-1 | Tài sản cần bảo vệ | `G01_Bao_mat_va_kiem_soat_truy_cap.md` |
| Hình G1-1 | Ranh giới tin cậy của PSIM | `G01_Bao_mat_va_kiem_soat_truy_cap.md` |
| Bảng G1-2 | Mối đe doạ và biện pháp | `G01_Bao_mat_va_kiem_soat_truy_cap.md` |
| Bảng G1-3 | Ba lựa chọn về quyền xem | `G01_Bao_mat_va_kiem_soat_truy_cap.md` |
| Bảng G1-4 | Ma trận quyền theo vai | `G01_Bao_mat_va_kiem_soat_truy_cap.md` |
| Hình G1-2 | Mã hoá key trong Key Store | `G01_Bao_mat_va_kiem_soat_truy_cap.md` |
| Bảng G1-5 | Hai phương án giữ khoá riêng của Key Store | `G01_Bao_mat_va_kiem_soat_truy_cap.md` |
| Bảng G1-6 | Các trường của một audit event | `G01_Bao_mat_va_kiem_soat_truy_cap.md` |
| Hình G1-3 | Chuỗi hash của audit log và điểm neo | `G01_Bao_mat_va_kiem_soat_truy_cap.md` |
| Bảng G1-7 | Gia cố theo container | `G01_Bao_mat_va_kiem_soat_truy_cap.md` |
| Hình G1-4 | Vùng mạng và các cổng mở | `G01_Bao_mat_va_kiem_soat_truy_cap.md` |
| Bảng G2-1 | Bốn dạng triển khai | `G02_Trien_khai_va_van_hanh.md` |
| Hình G2-1 | Triển khai on-prem trên một máy chủ | `G02_Trien_khai_va_van_hanh.md` |
| Bảng G2-2 | Container của một bản cài đặt | `G02_Trien_khai_va_van_hanh.md` |
| Bảng G2-3 | Tham số cấu hình chính | `G02_Trien_khai_va_van_hanh.md` |
| Bảng G2-4 | Thời hạn giữ đề xuất | `G02_Trien_khai_va_van_hanh.md` |
| Bảng G2-5 | Ba cỡ máy chủ đề xuất | `G02_Trien_khai_va_van_hanh.md` |
| Bảng G2-6 | Dữ liệu cần sao lưu | `G02_Trien_khai_va_van_hanh.md` |
| Hình G2-2 | Thủ tục phục hồi sau khi mất máy chủ | `G02_Trien_khai_va_van_hanh.md` |
| Bảng G2-7 | Số đo và ngưỡng cảnh báo | `G02_Trien_khai_va_van_hanh.md` |
| Bảng G2-8 | Năm loại nâng cấp | `G02_Trien_khai_va_van_hanh.md` |
| Hình G2-3 | Thủ tục nâng cấp một bản phát hành | `G02_Trien_khai_va_van_hanh.md` |
| Hình G3-1 | Các tầng kiểm thử | `G03_Chien_luoc_kiem_thu.md` |
| Bảng G3-1 | Các tầng kiểm thử | `G03_Chien_luoc_kiem_thu.md` |
| Bảng G3-2 | Phép thử bất biến | `G03_Chien_luoc_kiem_thu.md` |
| Bảng G3-3 | Nguồn của golden trace | `G03_Chien_luoc_kiem_thu.md` |
| Bảng G3-4 | Sáu mức so sánh của hồi quy pipeline | `G03_Chien_luoc_kiem_thu.md` |
| Hình G3-2 | Vòng hồi quy trên golden trace | `G03_Chien_luoc_kiem_thu.md` |
| Bảng G3-5 | Số đo độ chính xác | `G03_Chien_luoc_kiem_thu.md` |
| Hình G3-3 | Vòng đo và hiệu chỉnh | `G03_Chien_luoc_kiem_thu.md` |
| Bảng G3-6 | Kiểm thử của nội dung | `G03_Chien_luoc_kiem_thu.md` |
| Bảng G3-7 | Kiểm thử của giao diện | `G03_Chien_luoc_kiem_thu.md` |
| Bảng G3-8 | Tiêu chí nghiệm thu theo release | `G03_Chien_luoc_kiem_thu.md` |
| Bảng G4-1 | Sáu release và mục đích của chúng | `G04_Lo_trinh_va_WBS.md` |
| Hình G4-1 | Sáu release và các cổng quyết định | `G04_Lo_trinh_va_WBS.md` |
| Bảng G4-2 | Cấu trúc phân rã công việc | `G04_Lo_trinh_va_WBS.md` |
| Hình G4-2 | Cơ cấu khối lượng theo nhóm, tính bằng tháng công | `G04_Lo_trinh_va_WBS.md` |
| Hình G4-3 | Phụ thuộc chính của R0 đến R2 | `G04_Lo_trinh_va_WBS.md` |
| Bảng G4-3 | Phụ thuộc bên ngoài | `G04_Lo_trinh_va_WBS.md` |
| Bảng G4-4 | Vai trò trong nhóm phát triển | `G04_Lo_trinh_va_WBS.md` |
| Bảng G4-5 | Khối lượng theo nhóm và theo release, tính bằng tháng công | `G04_Lo_trinh_va_WBS.md` |
| Bảng G4-6 | Khoảng bất định và thời gian minh hoạ | `G04_Lo_trinh_va_WBS.md` |
| Bảng G5-1 | Sổ rủi ro | `G05_Rui_ro_diem_mo_quyet_dinh.md` |
| Hình G5-1 | Rủi ro theo khả năng và tác động | `G05_Rui_ro_diem_mo_quyet_dinh.md` |
| Bảng G5-2 | Điểm mở | `G05_Rui_ro_diem_mo_quyet_dinh.md` |
| Bảng G5-3 | Quyết định chờ duyệt | `G05_Rui_ro_diem_mo_quyet_dinh.md` |
| Hình G5-2 | Quyết định theo mốc của lộ trình | `G05_Rui_ro_diem_mo_quyet_dinh.md` |
| Bảng G5-4 | Việc cần Owner cung cấp | `G05_Rui_ro_diem_mo_quyet_dinh.md` |
| Hình Z1-1 | Quy trình sinh và kiểm danh mục field | `Z01_Danh_muc_field_tshark.md` |
| Bảng Z1-1 | Ý nghĩa của cột Dùng cho | `Z01_Danh_muc_field_tshark.md` |
| Bảng Z1-2 | Field chung về frame và tầng truyền tải | `Z01_Danh_muc_field_tshark.md` |
| Bảng Z1-3 | Field của S1AP | `Z01_Danh_muc_field_tshark.md` |
| Bảng Z1-4 | Field của NAS-EPS | `Z01_Danh_muc_field_tshark.md` |
| Bảng Z1-5 | Field của GTPv2-C | `Z01_Danh_muc_field_tshark.md` |
| Bảng Z1-6 | Field của Diameter | `Z01_Danh_muc_field_tshark.md` |
| Bảng Z1-7 | Field của X2AP và GTP-U | `Z01_Danh_muc_field_tshark.md` |
| Bảng Z1-8 | Mã message của 4G dùng trong 24 biến thể | `Z01_Danh_muc_field_tshark.md` |
| Bảng Z1-9 | Field của NGAP | `Z01_Danh_muc_field_tshark.md` |
| Bảng Z1-10 | Field của NAS-5GS | `Z01_Danh_muc_field_tshark.md` |
| Bảng Z1-11 | Field của HTTP/2, JSON, multipart và TLS | `Z01_Danh_muc_field_tshark.md` |
| Bảng Z1-12 | Field của PFCP | `Z01_Danh_muc_field_tshark.md` |
| Bảng Z1-13 | Field của XnAP | `Z01_Danh_muc_field_tshark.md` |
| Bảng Z1-14 | Mã message của 5GS dùng trong 29 biến thể | `Z01_Danh_muc_field_tshark.md` |
| Bảng Z1-15 | Field của SIP, SDP và RTP | `Z01_Danh_muc_field_tshark.md` |
| Bảng Z1-16 | Field của IKEv2, ESP và EAP | `Z01_Danh_muc_field_tshark.md` |
| Bảng Z1-17 | Field của Diameter Rx, charging và EN-DC | `Z01_Danh_muc_field_tshark.md` |
| Bảng Z1-18 | Mã message của các miền mở rộng | `Z01_Danh_muc_field_tshark.md` |
| Bảng Z2-1 | Mười sáu lược đồ và vai trò của chúng | `Z02_JSON_Schema.md` |
| Hình Z2-1 | Tham chiếu giữa các loại dữ liệu | `Z02_JSON_Schema.md` |
| Bảng Z2-2 | Trường của node và nguồn từ sharkd | `Z02_JSON_Schema.md` |
| Bảng Z2-3 | Thuộc tính riêng của IE theo họ giao thức | `Z02_JSON_Schema.md` |
| Bảng Z2-4 | Kết quả kiểm sáu lược đồ | `Z02_JSON_Schema.md` |
| Bảng Z2-5 | Các phần tuỳ chọn của file adapter | `Z02_JSON_Schema.md` |
| Bảng Z2-6 | Từ khoá ngữ cảnh của signature | `Z02_JSON_Schema.md` |
| Bảng Z2-7 | Bảy loại file nội dung và phần lược đồ không kiểm được | `Z02_JSON_Schema.md` |
| Bảng Z2-8 | Kết quả kiểm bảy lược đồ mới | `Z02_JSON_Schema.md` |
| Bảng Z2-9 | Bốn định nghĩa của lược đồ nội dung đã build | `Z02_JSON_Schema.md` |
| Hình Z3-1 | Họ procedure và biến thể của 4G | `Z03_Signature_cua_53_bien_the.md` |
| Bảng Z3-1 | Bảy họ procedure của 4G | `Z03_Signature_cua_53_bien_the.md` |
| Bảng Z3-2 | Năm signature ghép của 4G | `Z03_Signature_cua_53_bien_the.md` |
| Bảng Z3-3 | Sổ tên chuẩn của message 4G, đã đối chiếu với tshark | `Z03_Signature_cua_53_bien_the.md` |
| Hình Z3-2 | Họ procedure và biến thể của 5GS | `Z03_Signature_cua_53_bien_the.md` |
| Bảng Z3-4 | Mười họ procedure của 5GS | `Z03_Signature_cua_53_bien_the.md` |
| Bảng Z3-5 | Sổ tên chuẩn của message 5GS, đã đối chiếu với tshark | `Z03_Signature_cua_53_bien_the.md` |
| Bảng Z3-6 | Service operation của SBI dùng trong 29 biến thể, chưa đối chiếu | `Z03_Signature_cua_53_bien_the.md` |
| Bảng Z3-7 | Quy ước trọng số của discriminator | `Z03_Signature_cua_53_bien_the.md` |
| Bảng Z3-8 | Discriminator của các biến thể 4G, kèm trọng số | `Z03_Signature_cua_53_bien_the.md` |
| Bảng Z3-9 | Discriminator của các biến thể 5GS, kèm trọng số | `Z03_Signature_cua_53_bien_the.md` |
| Bảng Z3-10 | Failure signature loại reject và cause | `Z03_Signature_cua_53_bien_the.md` |
| Bảng Z3-11 | Failure signature loại timeout | `Z03_Signature_cua_53_bien_the.md` |
| Bảng Z4-1 | Thành phần của lab 4G | `Z04_Tao_trace_lab.md` |
| Hình Z4-1 | Lab 4G và các giao diện bắt được | `Z04_Tao_trace_lab.md` |
| Bảng Z4-2 | Khả năng của lab 4G theo case | `Z04_Tao_trace_lab.md` |
| Bảng Z4-3 | Thành phần của lab 5GS | `Z04_Tao_trace_lab.md` |
| Hình Z4-2 | Lab 5GS và các giao diện bắt được | `Z04_Tao_trace_lab.md` |
| Bảng Z4-4 | Khả năng của lab 5GS theo case | `Z04_Tao_trace_lab.md` |
| Bảng Z4-5 | Giao diện, giao thức và cổng cần bắt | `Z04_Tao_trace_lab.md` |
| Hình Z4-3 | Trình tự của một phiên bắt gói trong lab | `Z04_Tao_trace_lab.md` |
| Bảng Z4-6 | Công thức gợi ý cho các biến thể P1 của 4G | `Z04_Tao_trace_lab.md` |
| Bảng Z4-7 | Công thức gợi ý cho các biến thể P1 của 5GS | `Z04_Tao_trace_lab.md` |
| Bảng Z4-8 | Hai chế độ bảo mật khi tạo trace lab | `Z04_Tao_trace_lab.md` |
| Bảng Z4-9 | Phiếu bàn giao của một trace lab | `Z04_Tao_trace_lab.md` |
| Bảng Z4-10 | Công thức lab của 53 biến thể | `Z04_Tao_trace_lab.md` |
| Hình Z5-1 | Bốn loại nguồn và mức tin cậy | `Z05_Nguon_tham_khao.md` |
| Bảng Z5-1 | Spec của 3GPP được dẫn trong bộ tài liệu | `Z05_Nguon_tham_khao.md` |
| Bảng Z5-2 | Tài liệu của Netmanias | `Z05_Nguon_tham_khao.md` |
| Bảng Z5-3 | Công cụ đã chạy trong môi trường soạn thảo | `Z05_Nguon_tham_khao.md` |
| Bảng Z5-4 | Nguồn thứ cấp và nhận định dựa trên chúng | `Z05_Nguon_tham_khao.md` |

Theo Bảng 0-7, bộ tài liệu có 385 bảng và 136 hình. Mỗi ID chỉ xuất hiện một lần. Các bảng thêm ở bản 0.2 lấy số kế tiếp của chương, nên ID cũ không đổi; vì vậy Bảng A1-5 đứng trước Bảng A1-1 trong part A01.

---

*Hết file band-0. Chỉ các dòng trong Bảng 0-4 là đã chốt.*
