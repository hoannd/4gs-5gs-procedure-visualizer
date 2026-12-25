# EXC-011 Missing CODEOWNERS

Bản ghi này nói PSIM không theo một quy tắc ở đâu, vì sao, và cách giữ an toàn khi thiếu quy tắc đó. Dạng của nó theo Common Coding Convention, Annex C. Bảng 1 là nội dung của bản ghi.

**Bảng 1 - Bản ghi ngoại lệ EXC-011**

| Trường | Giá trị |
|---|---|
| Record ID | EXC-011 |
| Rule | SCM.PR.06 và SCM.PR.07 (`CODEOWNERS` ở gốc repo, chỉ có tên nhóm) |
| Place | Gốc repo |
| Reason | Repo thuộc một tài khoản cá nhân. GitHub chỉ có nhóm người dùng trong một tổ chức, và quy ước cấm ghi tên người |
| Risk | Thấp: dự án hiện có một Owner, và người đó xem mọi pull request |
| Protection | Mỗi pull request được giao cho Owner. Chỉ Owner merge |
| Proposed by | Author Agent (Claude), 2026-12-25 |
| Source | Phát sinh khi viết NC-PSIM-001 |
| Approved by | Platform Architect (Hoan), 2026-12-25 |
| End date | 2027-12-25, hoặc khi repo chuyển sang một tổ chức |
| Status | Approved |

Bảng 1 có hiệu lực từ ngày Owner duyệt. Tới ngày ở dòng End date, Owner xem lại: hoặc bỏ ngoại lệ, hoặc gia hạn bằng một thay đổi mới.
