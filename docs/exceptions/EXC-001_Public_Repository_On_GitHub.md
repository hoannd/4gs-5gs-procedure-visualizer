# EXC-001 Public Repository On GitHub

Bản ghi này nói PSIM không theo một quy tắc ở đâu, vì sao, và cách giữ an toàn khi thiếu quy tắc đó. Dạng của nó theo Common Coding Convention, Annex C. Bảng 1 là nội dung của bản ghi.

**Bảng 1 - Bản ghi ngoại lệ EXC-001**

| Trường | Giá trị |
|---|---|
| Record ID | EXC-001 |
| Rule | OD-SCM-35 của NC-CUDP-009 (GitHub cho dự án open source, GitLab riêng cho dự án private) |
| Place | Cả repo |
| Reason | Repo ở GitHub và ở chế độ public, theo chủ ý của Owner ngày 2026-12-31. Tới khi ADR-PSIM-072 merge, repo chưa có licence, nên PSIM chưa là dự án open source. Repo public có runner của GitHub Actions miễn phí và khoá được `main` |
| Risk | Trung bình: mọi người đọc và sao chép được cả lịch sử, gồm SAD, IMP và NC, và các Spec Entry sinh từ file của 3GPP. Không thu hồi được phần đã lộ |
| Protection | Không có trace thật, key thật, định danh thuê bao thật hay file spec 3GPP trong repo. Job `scan-secrets` quét commit của mỗi pull request, lịch sử của `main`, và mọi nhánh trong pipeline `nightly` |
| Decisions | Ngày 2026-12-31 Owner quyết giữ Message Spec Catalog trong repo public, và chọn Apache-2.0 cho repo (ADR-PSIM-072). `NOTICE` nói rằng licence đó không gồm `content/spec-catalog/` |
| Open points | PD-02 (bản quyền của Message Spec Catalog) còn mở: chưa có ý kiến pháp lý. SAD G.5.3 nói dùng nội bộ trong lúc chờ; quyết định giữ catalog ở dòng trên thay câu đó |
| Proposed by | Author Agent (Claude), 2026-12-25 |
| Source | QD-1 của PLAN-PSIM-001, đã duyệt về hướng ngày 2026-12-25; quyết định của Owner ngày 2026-12-31 |
| Approved by | Platform Architect (Hoan), 2026-12-25; chế độ public ngày 2026-12-31 |
| End date | 2027-06-30, hoặc khi repo có licence open source, hoặc khi OW-07 chọn kho Git của tổ chức |
| Status | Closed, từ lúc ADR-PSIM-072 merge |

Theo Bảng 1, chế độ public thay chế độ private mà QD-1 chọn ngày 2026-12-25. Các tài liệu cũ nhắc tới "repo private", như PLAN-PSIM-001, ADR-PSIM-003 và ADR-PSIM-028, ghi tình trạng ở ngày của chúng và không được sửa.

Ngoại lệ kết thúc theo điều kiện thứ hai ở dòng End date: repo đã có licence open source, nên GitHub là nền tảng đúng theo OD-SCM-35. Bản ghi được giữ lại vì nó chứa quyết định về catalog và điểm mở PD-02.
