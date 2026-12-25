# EXC-005 Python Product Code

Bản ghi này nói PSIM không theo một quy tắc ở đâu, vì sao, và cách giữ an toàn khi thiếu quy tắc đó. Dạng của nó theo Common Coding Convention, Annex C. Bảng 1 là nội dung của bản ghi.

**Bảng 1 - Bản ghi ngoại lệ EXC-005**

| Trường | Giá trị |
|---|---|
| Record ID | EXC-005 |
| Rule | PY.SCOPE.01, PY.PKG.01, PY.PKG.03 và PY.CLI.06 (Python chỉ ở `tools/` và `test/`, một project cho mỗi area, không dùng `[project.scripts]`) |
| Place | `packages/`, `apps/api/`, `apps/worker/` |
| Reason | Sản phẩm PSIM viết bằng Python, theo SAD mục B.6. Lệnh `psim` là một phần của sản phẩm, nên nó cần được cài như một lệnh |
| Risk | Thấp: quy tắc gốc dành cho sản phẩm viết bằng C |
| Protection | Mọi quy tắc khác của NC-CUDP-006 vẫn áp dụng. `tools/naming` và `tools/ci` chỉ có script, và dùng cấu hình chung ở gốc |
| Proposed by | Author Agent (Claude), 2026-12-25 |
| Source | QD-4 của PLAN-PSIM-001, đã duyệt về hướng ngày 2026-12-25 |
| Approved by | Platform Architect (Hoan), 2026-12-25 |
| End date | 2027-12-25, hoặc khi NC-CUDP-006 có phần cho mã sản phẩm |
| Status | Approved |

Bảng 1 có hiệu lực từ ngày Owner duyệt. Tới ngày ở dòng End date, Owner xem lại: hoặc bỏ ngoại lệ, hoặc gia hạn bằng một thay đổi mới.
