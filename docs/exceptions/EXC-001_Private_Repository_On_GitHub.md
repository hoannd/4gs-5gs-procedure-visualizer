# EXC-001 Private Repository On GitHub

Bản ghi này nói PSIM không theo một quy tắc ở đâu, vì sao, và cách giữ an toàn khi thiếu quy tắc đó. Dạng của nó theo Common Coding Convention, Annex C. Bảng 1 là nội dung của bản ghi.

**Bảng 1 - Bản ghi ngoại lệ EXC-001**

| Trường | Giá trị |
|---|---|
| Record ID | EXC-001 |
| Rule | OD-SCM-35 của NC-CUDP-009 (GitHub cho dự án open source, GitLab riêng cho dự án private) |
| Place | Cả repo |
| Reason | Owner đã có tài khoản và repo trên GitHub. Dựng một GitLab riêng tốn công mà R0 chưa cần |
| Risk | Trung bình: tài liệu mức Internal nằm trên máy chủ của bên thứ ba |
| Protection | Repo private. Không có trace thật, key, định danh thuê bao hay file spec 3GPP trong repo. Job `scan-secrets` quét cả lịch sử |
| Proposed by | Author Agent (Claude), 2026-12-25 |
| Source | QD-1 của PLAN-PSIM-001, đã duyệt về hướng ngày 2026-12-25 |
| Approved by | Platform Architect (Hoan), 2026-12-25 |
| End date | 2027-06-30, hoặc khi OW-07 chọn kho Git của tổ chức |
| Status | Approved |

Bảng 1 có hiệu lực từ ngày Owner duyệt. Tới ngày ở dòng End date, Owner xem lại: hoặc bỏ ngoại lệ, hoặc gia hạn bằng một thay đổi mới.
