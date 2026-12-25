# EXC-004 Top Level Directories

Bản ghi này nói PSIM không theo một quy tắc ở đâu, vì sao, và cách giữ an toàn khi thiếu quy tắc đó. Dạng của nó theo Common Coding Convention, Annex C. Bảng 1 là nội dung của bản ghi.

**Bảng 1 - Bản ghi ngoại lệ EXC-004**

| Trường | Giá trị |
|---|---|
| Record ID | EXC-004 |
| Rule | SCM.TREE.01, SCM.TREE.02, SCM.TREE.04 và SCM.TREE.05 (danh sách thư mục cấp cao, cấm `apps`, mã nằm trong `src/`) |
| Place | `apps/`, `packages/`, `content/`, `schemas/`, `lab/`, và các tên có dấu `-` bên trong như `tools/nas-decipher/` |
| Reason | Cây chuẩn dành cho mã C build bằng Meson. Cây của PSIM theo SAD mục B.4.3 và quyết định D-1, hợp với uv workspace và React |
| Risk | Thấp: người quen CUDP phải học một cây khác |
| Protection | Component Register ghi thư mục của từng component. Hợp đồng import kiểm ranh giới giữa các gói |
| Proposed by | Author Agent (Claude), 2026-12-25 |
| Source | QD-4 của PLAN-PSIM-001, đã duyệt về hướng ngày 2026-12-25 |
| Approved by | Platform Architect (Hoan), 2026-12-25 |
| End date | 2027-12-25, hoặc khi NC-CUDP-009 có cây cho dự án Python |
| Status | Approved |

Bảng 1 có hiệu lực từ ngày Owner duyệt. Tới ngày ở dòng End date, Owner xem lại: hoặc bỏ ngoại lệ, hoặc gia hạn bằng một thay đổi mới.
