# ADR-PSIM-070 Thứ tự và phạm vi của các job CI

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-070 |
| Version | 1.1 |
| Status | Approved |
| Date | 2026-12-31 |
| Work package | Ngoài bảng của R1 (`PSIM-258`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt CI-1 đến CI-7 ngày 2026-12-31; ba điểm ở Bảng 2 được duyệt khi merge (PF-6); Mục 5 duyệt trên thẻ ngày 2026-12-31 (`PSIM-285`) |
| Bản vá của IMP | Chưa làm; văn bản ở Mục 4 |
| Nguồn | IMP-PSIM-001 bản 1.9, mục 6.2; NC-PSIM-001, mục 5; báo cáo đánh giá CI ngày 2026-12-31 |

## 1. Bối cảnh

Một pull request chờ CI khoảng 22 phút. `test-e2e` chờ `build-psim-worker`, dù nó chỉ cần image trong cache. Một lần sửa mô tả cũng chạy lại mọi job. Số liệu đến từ 620 lần chạy từ 2026-12-25 tới 2026-12-31.

## 2. Quyết định

Bảng 1 nêu bảy điểm đã duyệt. Cách đọc: cột cuối nói điểm đó nằm ở đâu trong repo.

**Bảng 1 - Bảy điểm đã duyệt**

| Mã | Quyết định | Nơi làm |
|---|---|---|
| CI-1 | Job `build-runtime-wireshark` lo image chung. Mọi job cần image chỉ chờ job này | `ci.yaml` |
| CI-2 | Tiêu đề và mô tả được kiểm ở pipeline riêng; `ci` không chạy lại khi chúng đổi | `pull-request.yaml` |
| CI-3 | Khoá `main`. Owner bật trong Settings | `docs/guides/protect_main_branch.md` |
| CI-4 | Pull request chỉ có tài liệu bỏ `test-e2e`. `test-staging` là job riêng, chạy khi phần triển khai đổi, trên `main` và hằng đêm | `tools/ci/choose_jobs.py` |
| CI-5 | `scan-secrets` quét commit của pull request, lịch sử của `main`, và mọi nhánh vào ban đêm | `ci.yaml` |
| CI-6 | `test-integration` và `test-golden` là hai job riêng | `ci.yaml` |
| CI-7 | Pipeline `nightly` chạy mọi job của `ci` lúc 02:17 giờ Bangkok | `nightly.yaml` |

Theo Bảng 1, không phép thử nào bị bỏ hẳn. CI-4 chỉ đổi lúc chạy của `test-staging`, và CI-7 bù phần đó.

Hình 1 vẽ thứ tự mới. Cách đọc: mũi tên nghĩa là "phải chờ".

**Hình 1 - Thứ tự job sau ADR này**

```mermaid
flowchart LR
  P["lint-changed-paths"] --> E["test-e2e"]
  P --> S["test-staging"]
  W["build-runtime-wireshark"] --> B["build-psim-worker"]
  W --> I["test-integration"]
  W --> G["test-golden"]
  W --> E
  W --> S
  F["Các job ngắn"] --> A["test-all-jobs"]
  B --> A
  I --> A
  G --> A
  E --> A
  S --> A
```

Theo Hình 1, các job dài chạy cạnh nhau, và `test-all-jobs` là kết quả chung của cả pipeline.

Bảng 2 nêu ba điểm phát sinh khi viết mã.

**Bảng 2 - Ba điểm thêm khi viết mã**

| Mã | Điểm | Lý do |
|---|---|---|
| CI-8 | Rule của `main` chỉ đòi `test-all-jobs` và `lint-commit-msg` | GitHub coi job bị bỏ qua là đạt. `test-all-jobs` luôn chạy, và trượt khi một job trượt hoặc bị huỷ. Thêm job mới thì không phải sửa rule |
| CI-9 | Job được chọn bằng `if`, không bằng `paths` của workflow | Workflow bị bỏ qua giữ check ở trạng thái chờ và chặn merge |
| CI-10 | Pipeline thứ năm, `pull-request`, chỉ có `lint-commit-msg` | Trigger `edited` áp cho cả workflow, nên phải tách file |

Theo Bảng 2, CI-8 là điểm quan trọng nhất: thiếu nó, một job chuẩn bị bị trượt có thể làm `test-e2e` bị bỏ qua mà vẫn hiện là đạt.

## 3. Hệ quả

- **Lỗi cài đặt có thể lộ muộn.** Nếu mã ngoài phần triển khai làm hỏng việc cài đặt, `test-staging` báo trên `main`, không báo trước khi merge.
- **Đổi nhánh đích của pull request không chạy lại `ci`.** Trường hợp này chỉ có ở các pull request xếp chồng; đẩy một commit mới, ví dụ khi nhập `main`, sẽ chạy lại.
- **Phần còn lại của R1-22a không đổi.** ADR này chỉ làm trước pipeline `nightly`; các phép thử bất biến vẫn thuộc R1-22a.

## 4. Văn bản cần đổi trong IMP

Bảng 3 liệt kê chỗ cần sửa trong bản IMP kế tiếp.

**Bảng 3 - Chỗ cần sửa trong IMP-PSIM-001**

| Vị trí | Văn bản mới |
|---|---|
| Mục 2.1, dòng `.github/workflows/` | "năm pipeline: ci, pull-request, nightly, release, manual" |
| Mục 6.2, Bảng 18, dòng 7 | "Mọi pull request, trừ khi chỉ sửa tài liệu; phần cài đặt chỉ khi `deploy/`, migration hoặc lockfile đổi; và hằng đêm" |
| Mục 6.2, câu sau Bảng 18 | "Tám bước nằm trong năm pipeline `ci`, `pull-request`, `nightly`, `release` và `manual`" |
| Mục 6.2, câu trước Hình 9 | Thêm: "Trong `ci`, các bước 4 đến 7 chạy song song để giảm thời gian chờ" |

Theo Bảng 3, thiết kế tám bước không đổi; chỉ thứ tự chạy và điều kiện chạy đổi.

## 5. Build nội dung một lần trong test-golden

Mục này thêm ở bản 1.1. Nó nêu vì sao `test-golden` chậm dần, và cách sửa đã chọn. Job mất 13 đến 19 phút vào ngày 2026-12-31, và một lần đã chạm giới hạn 20 phút.

Nguyên nhân là mỗi trace golden build lại toàn bộ `content/`. Một lần chạy build 22 lần với cùng đầu vào và cùng `content_rev`. Với trace `lab/4g/1a`, build chiếm 33 trong 46 giây, còn bốn stage S1 đến S4 chỉ mất 3,6 giây. Vì vậy, dùng lại kết quả giải mã không giúp được nhiều.

Bảng 4 so các cách trên cùng một máy cloud có 4 nhân, với đủ 491 phép thử. Cách đọc: số giây là thời gian của pytest; mọi lần chạy đều đạt.

**Bảng 4 - Thời gian của test-golden theo từng cách**

| Cách | Giây |
|---|---:|
| Build 22 lần, một tiến trình | khoảng 1020 (tính từ dòng thứ ba và thời gian của một lần build) |
| Build 22 lần, bốn tiến trình | 419 |
| Build một lần, một tiến trình | 332 |
| Build một lần, bốn tiến trình (được chọn) | 129 |

Theo Bảng 4, chỉ chạy song song thì chưa đủ, vì các lần build tranh nhau CPU. Chia thành nhiều job trên GitHub có cùng nhược điểm đó.

Quyết định gồm ba điểm:

- Tiến trình đầu tiên build `content/` bằng đúng hai lệnh `psim scenario build` và `psim spec build`. Mỗi trace nhận một bản sao riêng, nên các trace không ảnh hưởng nhau.
- `pytest-xdist` chạy bốn tiến trình. Phép thử của một trace nằm trong một tiến trình, nên pipeline chạy một lần cho mỗi trace. `make test-golden GOLDEN_PROCESSES=1` dùng một tiến trình.
- Giới hạn của job là 15 phút, để một lần tăng bất thường lộ ra sớm.

Không phép thử nào bị bỏ, và `expected/` không đổi. Có một điểm mất đi: trước đây 22 lần build ngầm cho thấy lệnh build không phụ thuộc vào thư mục dữ liệu. Không phép thử nào kiểm điều đó một cách tường minh.
