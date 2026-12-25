# EXC-003 Repository Name

Bản ghi này nói PSIM không theo một quy tắc ở đâu, vì sao, và cách giữ an toàn khi thiếu quy tắc đó. Dạng của nó theo Common Coding Convention, Annex C. Bảng 1 là nội dung của bản ghi.

**Bảng 1 - Bản ghi ngoại lệ EXC-003**

| Trường | Giá trị |
|---|---|
| Record ID | EXC-003 |
| Rule | SCM.REPO.01 (monorepo mang tên project token, là `psim`) |
| Place | Repo `4gs-5gs-procedure-visualizer` |
| Reason | Repo đã có tên này và nhiều tài liệu đã ghi địa chỉ của nó |
| Risk | Thấp: tên dài hơn, nhưng không trùng với repo nào |
| Protection | Mọi tên khác, như image, package và biến môi trường, vẫn dùng token `psim` |
| Proposed by | Author Agent (Claude), 2026-12-25 |
| Source | QD-4 của PLAN-PSIM-001, đã duyệt về hướng ngày 2026-12-25 |
| Approved by | Platform Architect (Hoan), 2026-12-25 |
| End date | 2027-12-25, hoặc khi repo chuyển sang tổ chức khác |
| Status | Approved |

Bảng 1 có hiệu lực từ ngày Owner duyệt. Tới ngày ở dòng End date, Owner xem lại: hoặc bỏ ngoại lệ, hoặc gia hạn bằng một thay đổi mới.
