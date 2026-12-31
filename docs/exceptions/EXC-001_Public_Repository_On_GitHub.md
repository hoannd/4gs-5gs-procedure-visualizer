# EXC-001 Public Repository On GitHub

Bản ghi này nói PSIM không theo một quy tắc ở đâu, vì sao, và cách giữ an toàn khi thiếu quy tắc đó. Dạng của nó theo Common Coding Convention, Annex C. Bảng 1 là nội dung của bản ghi.

**Bảng 1 - Bản ghi ngoại lệ EXC-001**

| Trường | Giá trị |
|---|---|
| Record ID | EXC-001 |
| Rule | OD-SCM-35 của NC-CUDP-009 (GitHub cho dự án open source, GitLab riêng cho dự án private) |
| Place | Cả repo |
| Reason | Repo ở GitHub và ở chế độ public, theo chủ ý của Owner ngày 2026-12-31. PSIM chưa là dự án open source: ngoài `tools/nas-decipher`, repo chưa có licence. Repo public có runner của GitHub Actions miễn phí và khoá được `main` |
| Risk | Trung bình: mọi người đọc và sao chép được cả lịch sử, gồm SAD, IMP và NC đang ghi mức Internal, và các Spec Entry sinh từ file của 3GPP. Không thu hồi được phần đã lộ |
| Protection | Không có trace thật, key thật, định danh thuê bao thật hay file spec 3GPP trong repo. Job `scan-secrets` quét commit của mỗi pull request, lịch sử của `main`, và mọi nhánh trong pipeline `nightly` |
| Open points | PD-02 (bản quyền của Message Spec Catalog) còn mở, và SAD G.5.3 nói dùng nội bộ trong lúc chờ. Licence của repo (QD-2, OW-03) và mức Classification của tài liệu cũng chờ Owner quyết |
| Proposed by | Author Agent (Claude), 2026-12-25 |
| Source | QD-1 của PLAN-PSIM-001, đã duyệt về hướng ngày 2026-12-25; quyết định của Owner ngày 2026-12-31 |
| Approved by | Platform Architect (Hoan), 2026-12-25; chế độ public ngày 2026-12-31 |
| End date | 2027-06-30, hoặc khi repo có licence open source, hoặc khi OW-07 chọn kho Git của tổ chức |
| Status | Approved |

Theo Bảng 1, chế độ public thay chế độ private mà QD-1 chọn ngày 2026-12-25. Các tài liệu cũ nhắc tới "repo private", như PLAN-PSIM-001, ADR-PSIM-003 và ADR-PSIM-028, ghi tình trạng ở ngày của chúng và không được sửa.

Bảng 1 có hiệu lực từ ngày Owner duyệt. Tới ngày ở dòng End date, Owner xem lại: hoặc bỏ ngoại lệ, hoặc gia hạn bằng một thay đổi mới.
