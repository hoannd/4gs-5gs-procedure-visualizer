# Kế hoạch implement PSIM — Mục đích, phạm vi và cách đọc

## Document Control

| Field | Value |
|---|---|
| Document ID | IMP-PSIM-001 |
| Document Class | Plan |
| Title | Kế hoạch implement cho 4G EPS and 5GS Procedures Visualizer — Mục đích, phạm vi và cách đọc |
| Short Name | Kế hoạch implement PSIM |
| Version | 1.13 |
| Status | Approved |
| Date | 2027-01-02 |
| Classification | Public |
| Phase | — *(chưa xác định; dự án chưa có mô hình phase)* |
| Abstraction Level | — *(chưa xác định; dự án chưa có khung abstraction level)* |
| Owner | Platform Architect (Hoan) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan) |
| Writing Convention | Tiếng Việt kỹ thuật, câu ngắn; thuật ngữ 3GPP và tên công cụ giữ nguyên tiếng Anh |
| Naming Convention | Long Document Structuring Method v0.1; quy tắc tên file ở `0_00_Khung_quan_tri.md` |
| Revision Method | patch-don't-rewrite |
| Part | 2 of 13 |
| Sections In This Part | §1.1 đến §1.4 |
| Depends On | — *(part nền)* |
| Creation Order | 1 of 13 |
| Parent Document | SAD-PSIM-001 |
| Parent Version | 1.30 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-30 | Author Agent (Claude) | Bản nháp đầu của part này | — | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Nhãn "Đã kiểm"; phân biệt duyệt việc vá với duyệt câu chữ; hai giới hạn của bản 0.1 đã xử lý; GD-1 theo D-5; Hình 1 thêm REV-PSIM-001 | D-3, D-5 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | Mục 1.3: nêu cách đọc nhãn "Đề xuất — chờ duyệt" sau khi cả bộ được duyệt | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-25 | Author Agent (Claude) | Đường dẫn của SAD và plan trong repo; GD-3 nói GitHub Actions | QD-8, QD-12 | Platform Architect (Hoan) |
| 1.2 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-009 | Platform Architect (Hoan) |
| 1.3 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | R0-18; Owner approval 2026-12-29 | Platform Architect (Hoan) |
| 1.4 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Cổng G0 | Platform Architect (Hoan) |
| 1.5 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-016, ADR-PSIM-020 | Platform Architect (Hoan) |
| 1.6 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-033 | Platform Architect (Hoan) |
| 1.7 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | TST-PSIM-004 bản 1.1 | Platform Architect (Hoan) |
| 1.8 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-054, Mục 6 | Platform Architect (Hoan) |
| 1.9 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-063, điểm PC-4 | Platform Architect (Hoan) |
| 1.10 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.11 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-070 | Platform Architect (Hoan) |
| 1.12 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Lời văn đề xuất, chưa có ADR; theo ADR-PSIM-079, Mục 4 | Platform Architect (Hoan) |
| 1.13 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095 | Platform Architect (Hoan) |

---

## 1. Mục đích, phạm vi và cách đọc

Mục này cho biết plan làm gì, dựa vào đâu, và phần nào của nó đã chốt. Đọc mục này trước, vì các nhãn bằng chứng ở Bảng 1 được dùng trong cả tài liệu.

### 1.1 Mục đích

SAD-PSIM-001 trả lời câu hỏi "hệ thống là gì". Plan này trả lời câu hỏi "làm theo thứ tự nào, bằng công cụ nào, và kiểm bằng cách nào". Người đọc chính là Anh, trong vai người điều khiển Claude Code và người duyệt.

Plan không thiết kế lại. Nó chỉ thêm những thứ SAD chưa nêu mà việc implement cần: cấu hình Claude Code, công cụ của repo, lệnh build, bố cục gói, và quy trình nhập trace.

### 1.2 Quan hệ với các tài liệu trước

Plan này là tài liệu thứ năm của dự án. Hình 1 vẽ thứ mỗi tài liệu chuyển cho tài liệu sau. Cách đọc: nhãn trên mũi tên là thứ được chuyển giao; khối cuối là repo mà Claude Code làm việc.

**Hình 1 – Vị trí của plan trong bộ tài liệu dự án**

```mermaid
flowchart LR
  SOU["SOU-PSIM-001 v0.3<br/>Tóm lược hiểu biết"]
  RTA["RTA-PSIM-001 v0.2<br/>Phân tích VisualEther"]
  ASB["ASB-PSIM-001 v0.2<br/>Tóm tắt giải pháp"]
  SAD["SAD-PSIM-001 v0.2<br/>Giải pháp chi tiết, 50 part"]
  REV["REV-PSIM-001<br/>Báo cáo review hai tài liệu"]
  IMP["IMP-PSIM-001 v0.2<br/>Kế hoạch implement"]
  REPO["Monorepo psim<br/>mã, nội dung, cấu hình Claude Code"]
  SOU -->|"Q1 đến Q12, 53 biến thể"| ASB
  RTA -->|"bài học từ VisualEther"| ASB
  ASB -->|"mục lục, X-1 đến X-10"| SAD
  SAD -->|"thiết kế, WBS, release R0 đến R5"| IMP
  REV -->|"K-01 đến K-05"| SAD
  REV -->|"P-01 đến P-16, D-1 đến D-7"| IMP
  IMP -->|"work package và cổng duyệt"| REPO
  SAD -->|"50 part làm nguồn thiết kế trong repo"| REPO
```

Theo Hình 1, repo nhận hai thứ: thiết kế từ SAD và trình tự việc từ plan này. Vì vậy cả hai tài liệu nằm trong repo, ở `docs/architecture/SAD-PSIM-001/` và `docs/design/IMP-PSIM-001/`, để Claude Code đọc được đúng phần nó cần. Đó cũng là lý do plan được chia thành nhiều file: một work package chỉ nạp file của mục liên quan.

Khối REV-PSIM-001 là mới ở bản 0.2. Đó là báo cáo review ngày 2026-12-25, và là nguồn của mọi thay đổi ở bản này. SAD được vá lên 0.2 trước, rồi plan được vá theo SAD 0.2. Bảng 35 ở `1_00_Tom_tat.md` nối từng phát hiện với chỗ đã sửa.

### 1.3 Nhãn bằng chứng và quy tắc propose-then-lock

Dự án theo quy tắc propose-then-lock: không nội dung nào là đã chốt cho tới khi Anh duyệt rõ ràng. Bảng 1 nêu năm nhãn mà plan dùng. Cách đọc: đoạn nào không ghi nhãn thì mang nhãn ở dòng cuối.

**Bảng 1 – Năm nhãn bằng chứng của plan**

| Nhãn | Nghĩa | Ví dụ trong plan |
|---|---|---|
| **Anh đã chốt** | Quyết định của Owner: Q1 đến Q12, X-1 đến X-10, D-1 đến D-7, mục lục và kế hoạch part của SAD | Stack ở X-5; quy tắc chọn model ở X-8; bản pin 4.6.11 ở D-4 |
| **Theo SAD** | Nội dung lấy từ SAD-PSIM-001, đã được Anh duyệt ngày 2026-12-25 ở bản 1.0 | Bố cục monorepo ở B.4.3; sáu release ở G.4.1 |
| **Đã tra cứu** | Tôi đã đối chiếu nguồn công khai, trong phiên ngày 2026-11-30 hoặc 2026-12-25. Nguồn nằm ở Phụ lục A | Định dạng file cấu hình của Claude Code |
| **Đã kiểm** | Tôi đã chạy thật trong môi trường soạn thảo, ngày 2026-12-25. Câu văn nêu đã chạy cái gì, và trên phiên bản nào | Build Wireshark 4.6.11 ở Mục 6.1 |
| **Đề xuất — chờ duyệt** | Điểm mới của plan này. Đây là nhãn mặc định | Các skill; mười chín work package của R0; kho spec |

Theo Bảng 1, nhãn "Theo SAD" là nhãn mới so với các tài liệu trước. Nó tách hai việc: plan chép đúng SAD, và Anh đã duyệt SAD. Từ ngày 2026-12-25, cả hai việc đã xong.

**Cách đọc từ bản 1.0.** Anh đã duyệt toàn bộ nội dung của plan ngày 2026-12-25, cùng mười sáu điểm của Bảng 31. Vì vậy, nhãn "Đề xuất — chờ duyệt" trong thân plan đọc là "đề xuất, đã duyệt ngày 2026-12-25". Lần duyệt này không đóng các quyết định PD và các đầu vào OW của SAD; Bảng 34 cho biết mỗi mã cần có trước mốc nào.

Hai giới hạn của bản 0.1 đã được xử lý một phần:

- **Đối chiếu với SAD.** Bản 0.1 được viết khi tôi không có 50 file của SAD trên đĩa. Trong đợt review ngày 2026-12-25, tôi đã đọc đủ 50 part và đối chiếu plan với chúng. Bản 0.2 sửa các chỗ lệch tìm được. Giới hạn này không còn.
- **Chạy thử.** Bản 0.1 chưa chạy lệnh nào. Tới bản 0.2, tôi đã chạy thật ba thứ: Dockerfile của Wireshark ở Mục 6.1; danh sách field mà SAD dùng, trên bản pin; và việc đọc TLS bằng key log. Mọi lệnh, script và file cấu hình khác vẫn là bản khởi đầu. R0-01 là nơi chúng được chạy lần đầu.

### 1.4 Giả định của plan

Plan dựa trên sáu giả định về hoàn cảnh làm việc. Bảng 2 liệt kê chúng. Cách đọc: cột cuối cho biết mục nào phải sửa nếu giả định sai.

**Bảng 2 – Sáu giả định của plan**

| Mã | Giả định | Nếu sai thì sửa |
|---|---|---|
| GD-1 | Một kỹ sư, là Anh, điều khiển Claude Code và duyệt mọi pull request. Theo D-5, Anh cũng là người duy nhất duyệt nội dung 3GPP và duyệt pack | Mục 3.9 và Mục 5: thêm quy tắc chia việc giữa nhiều người |
| GD-2 | Máy phát triển chạy Linux, hoặc Windows với WSL2 | Mục 3.3 và Mục 4: sandbox của Claude Code không chạy trên Windows gốc |
| GD-3 | Kho trên GitHub có GitHub Actions chạy được container | Mục 6.2 |
| GD-4 | Máy phát triển không chứa trace thật và key thật | Mục 3.2: đây là điều kiện để giữ X-8 |
| GD-5 | Có một máy lab riêng để chạy Open5GS, srsRAN 4G và UERANSIM | Mục 9 |
| GD-6 | Máy chủ on-prem chạy Docker Compose, theo X-5 | Mục 8 |

Theo Bảng 2, hai giả định gắn với quyết định đã chốt: GD-4 theo X-8, và phần sau của GD-1 theo D-5. Bốn giả định còn lại là về hoàn cảnh; Anh sửa chúng ở Bảng 31. GD-1 có một hệ quả cần thấy trước: mọi pull request, mọi biến thể và mọi pack đều chờ cùng một người. Đó là rủi ro RP-9 và RP-10 của Bảng 30.

Tóm lại, plan này là tài liệu con của SAD: nó thêm trình tự và công cụ, không thêm thiết kế. Mục 2 bắt đầu với nơi mọi thứ sẽ nằm: cấu trúc của repo.

---

*Hết part 2 of 13. Part kế theo thứ tự đọc: `1_02_Cau_truc_monorepo.md`.*
