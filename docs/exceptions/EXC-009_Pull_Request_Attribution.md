# EXC-009 Pull Request Attribution

Bản ghi này nói PSIM không theo một quy tắc ở đâu, vì sao, và cách giữ an toàn khi thiếu quy tắc đó. Dạng của nó theo Common Coding Convention, Annex C. Bảng 1 là nội dung của bản ghi.

**Bảng 1 - Bản ghi ngoại lệ EXC-009**

| Trường | Giá trị |
|---|---|
| Record ID | EXC-009 |
| Rule | SCM.PR.02 (mô tả pull request chỉ có body và footer của commit) |
| Place | Pull request do Claude mở |
| Reason | Công cụ của dự án thêm hai dòng đầu và hai dòng cuối vào mô tả, để nói ai yêu cầu và phiên nào làm. GitHub chép cả mô tả vào squash commit |
| Risk | Thấp: commit trên `main` có thêm bốn dòng, và Git không đọc `Refs` như một footer nữa |
| Protection | `tools/ci/get_commit_message.py` bỏ các dòng này trước khi kiểm. Dòng `Refs: PSIM-<n>` vẫn tìm được bằng `git log --grep`. Người merge có thể xoá bốn dòng trong ô nội dung commit |
| Proposed by | Author Agent (Claude), 2026-12-25 |
| Source | QD-7 của PLAN-PSIM-001, đã duyệt về hướng ngày 2026-12-25 |
| Approved by | Platform Architect (Hoan), 2026-12-25 |
| End date | 2027-06-30 |
| Status | Approved |

Bảng 1 có hiệu lực từ ngày Owner duyệt. Tới ngày ở dòng End date, Owner xem lại: hoặc bỏ ngoại lệ, hoặc gia hạn bằng một thay đổi mới.
