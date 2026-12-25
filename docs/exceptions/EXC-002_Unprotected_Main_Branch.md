# EXC-002 Unprotected Main Branch

Bản ghi này nói PSIM không theo một quy tắc ở đâu, vì sao, và cách giữ an toàn khi thiếu quy tắc đó. Dạng của nó theo Common Coding Convention, Annex C. Bảng 1 là nội dung của bản ghi.

**Bảng 1 - Bản ghi ngoại lệ EXC-002**

| Trường | Giá trị |
|---|---|
| Record ID | EXC-002 |
| Rule | SCM.BR.02 và SCM.ENF.02 (`main`, `release/*` và tag `v*` phải được khoá) |
| Place | Branch `main`, `release/*`, tag `v*` |
| Reason | Gói GitHub Free không khoá được branch của repo private. API trả về lỗi 403 "Upgrade to GitHub Pro or make this repository public" ngày 2026-12-25 |
| Risk | Trung bình: một lệnh push nhầm vào `main` không bị chặn |
| Protection | Claude chỉ làm việc qua pull request và không merge. Pipeline `ci` chạy cả khi có push vào `main`, nên lỗi hiện ra ngay. Hook chặn commit thẳng vào `main`, và luật chặn lệnh push vào `main` của Claude Code, được thêm ở R0-01 |
| Proposed by | Author Agent (Claude), 2026-12-25 |
| Source | QD-1 của PLAN-PSIM-001, đã duyệt về hướng ngày 2026-12-25 |
| Approved by | Platform Architect (Hoan), 2026-12-25 |
| End date | 2027-06-30, hoặc khi có GitHub Pro |
| Status | Approved |

Bảng 1 có hiệu lực từ ngày Owner duyệt. Tới ngày ở dòng End date, Owner xem lại: hoặc bỏ ngoại lệ, hoặc gia hạn bằng một thay đổi mới.
