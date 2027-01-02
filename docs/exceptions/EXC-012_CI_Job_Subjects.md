# EXC-012 CI Job Subjects

Bản ghi này nói PSIM không theo một quy tắc ở đâu, vì sao, và cách giữ an toàn khi thiếu quy tắc đó. Dạng của nó theo Common Coding Convention, Annex C. Bảng 1 là nội dung của bản ghi.

**Bảng 1 - Bản ghi ngoại lệ EXC-012**

| Trường | Giá trị |
|---|---|
| Record ID | EXC-012 |
| Rule | SCM.CI.03 (tên việc của job theo Bảng 3 trong NC-CUDP-009 Part 3) |
| Place | Job `lint-types`, `lint-imports`, `test-content`, `test-golden`, `test-unit-tools`, `test-unit-web`, `scan-secrets`, `lint-changed-paths`, `build-runtime-wireshark`, `test-staging`, `test-all-jobs`, `test-e2e-viewer` |
| Reason | PSIM có những việc mà CUDP không có: kiểm kiểu của Python, luật import, nội dung và golden trace. Năm tên cuối chọn job, chuẩn bị image chung, thử cài đặt, gom kết quả, và thử Viewer trên từng trình duyệt. Quét secret đến từ Common Coding Convention |
| Risk | Thấp: tên vẫn theo dạng `<stage>-<subject>` |
| Protection | Bảng 8 của NC-PSIM-001 là danh sách đóng. Thêm một tên mới thì sửa bảng đó |
| Proposed by | Author Agent (Claude), 2026-12-25 |
| Source | QD-8 của PLAN-PSIM-001, đã duyệt về hướng ngày 2026-12-25 |
| Approved by | Platform Architect (Hoan), 2026-12-25; `test-unit-web` ngày 2026-12-28, theo ADR-PSIM-006; bốn tên tiếp theo ngày 2026-12-31, theo ADR-PSIM-070; `test-e2e-viewer` khi merge bản 1.2 của ADR đó |
| End date | 2027-12-25, hoặc khi NC-CUDP-009 thêm các tên này |
| Status | Approved |

Bảng 1 có hiệu lực từ ngày Owner duyệt. Tới ngày ở dòng End date, Owner xem lại: hoặc bỏ ngoại lệ, hoặc gia hạn bằng một thay đổi mới.
