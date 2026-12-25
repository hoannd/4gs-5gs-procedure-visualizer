# EXC-008 Environment Variables

Bản ghi này nói PSIM không theo một quy tắc ở đâu, vì sao, và cách giữ an toàn khi thiếu quy tắc đó. Dạng của nó theo Common Coding Convention, Annex C. Bảng 1 là nội dung của bản ghi.

**Bảng 1 - Bản ghi ngoại lệ EXC-008**

| Trường | Giá trị |
|---|---|
| Record ID | EXC-008 |
| Rule | DEP.RUN.05 và DEP.RUN.01 (tham số vận hành đi qua file cấu hình, không qua biến môi trường) |
| Place | Biến `PSIM_*` trong `deploy/compose/` và `.env.example` |
| Reason | Compose đọc biến môi trường một cách tự nhiên, và IMP 1.0 đã đặt tên cho chúng |
| Risk | Trung bình: biến môi trường dễ lộ trong log hoặc trong danh sách tiến trình |
| Protection | Biến `PSIM_*` chỉ mang tham số không bí mật hoặc đường dẫn tới file. Key, mật khẩu và token luôn là file secret của Compose |
| Proposed by | Author Agent (Claude), 2026-12-25 |
| Source | QD-10 của PLAN-PSIM-001, đã duyệt về hướng ngày 2026-12-25 |
| Approved by | Platform Architect (Hoan), 2026-12-25 |
| End date | 2027-12-25, hoặc cùng lúc với EXC-007 |
| Status | Approved |

Bảng 1 có hiệu lực từ ngày Owner duyệt. Tới ngày ở dòng End date, Owner xem lại: hoặc bỏ ngoại lệ, hoặc gia hạn bằng một thay đổi mới.
