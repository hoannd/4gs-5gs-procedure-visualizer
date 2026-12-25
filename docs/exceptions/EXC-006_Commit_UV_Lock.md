# EXC-006 Commit UV Lock

Bản ghi này nói PSIM không theo một quy tắc ở đâu, vì sao, và cách giữ an toàn khi thiếu quy tắc đó. Dạng của nó theo Common Coding Convention, Annex C. Bảng 1 là nội dung của bản ghi.

**Bảng 1 - Bản ghi ngoại lệ EXC-006**

| Trường | Giá trị |
|---|---|
| Record ID | EXC-006 |
| Rule | PY.PKG.02 (lockfile là `pylock.toml`, cấm `uv.lock`) |
| Place | `uv.lock` ở gốc và ở `tools/nas-decipher/` |
| Reason | Lệnh `uv sync --locked` của Python Coding Convention đọc `uv.lock`. Hai quy ước tự mâu thuẫn ở điểm này |
| Risk | Thấp: lockfile chỉ dùng được với uv |
| Protection | Gói phát hành có thêm `pylock.toml`, xuất bằng `uv export`, để công cụ khác đọc được |
| Proposed by | Author Agent (Claude), 2026-12-25 |
| Source | QD-5 của PLAN-PSIM-001, đã duyệt về hướng ngày 2026-12-25 |
| Approved by | Platform Architect (Hoan), 2026-12-25 |
| End date | 2027-12-25, hoặc khi uv dùng `pylock.toml` làm lockfile chính |
| Status | Approved |

Bảng 1 có hiệu lực từ ngày Owner duyệt. Tới ngày ở dòng End date, Owner xem lại: hoặc bỏ ngoại lệ, hoặc gia hạn bằng một thay đổi mới.
