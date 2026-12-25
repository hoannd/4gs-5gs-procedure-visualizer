# EXC-007 Docker Compose Deployment

Bản ghi này nói PSIM không theo một quy tắc ở đâu, vì sao, và cách giữ an toàn khi thiếu quy tắc đó. Dạng của nó theo Common Coding Convention, Annex C. Bảng 1 là nội dung của bản ghi.

**Bảng 1 - Bản ghi ngoại lệ EXC-007**

| Trường | Giá trị |
|---|---|
| Record ID | EXC-007 |
| Rule | DEP.FILE.01, DEP.FILE.02 và các nhóm DEP.HELM, DEP.WL, DEP.LBL, DEP.SVC (triển khai bằng Helm trên Kubernetes) |
| Place | `deploy/compose/`, `deploy/release/`, `deploy/versions.env` |
| Reason | Ràng buộc X-5 của SAD: một máy chủ on-prem. Kubernetes thêm việc vận hành mà không thêm giá trị ở quy mô này |
| Risk | Thấp: không tự phục hồi sang máy khác khi máy chủ hỏng |
| Protection | Tên image, tag, digest và environment vẫn theo NC-CUDP-008. Sao lưu tối thiểu có từ R1, theo D-6 |
| Proposed by | Author Agent (Claude), 2026-12-25 |
| Source | QD-10 của PLAN-PSIM-001, đã duyệt về hướng ngày 2026-12-25 |
| Approved by | Platform Architect (Hoan), 2026-12-25 |
| End date | 2027-12-25, hoặc khi cần hơn một máy chủ |
| Status | Approved |

Bảng 1 có hiệu lực từ ngày Owner duyệt. Tới ngày ở dòng End date, Owner xem lại: hoặc bỏ ngoại lệ, hoặc gia hạn bằng một thay đổi mới.
