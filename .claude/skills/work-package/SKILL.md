---
name: work-package
description: Thực hiện một work package của IMP-PSIM-001 từ đầu tới pull request
disable-model-invocation: true
argument-hint: [mã-work-package]
---
Thực hiện work package $ARGUMENTS.

1. Đọc dòng của $ARGUMENTS trong docs/plans/STATUS.md và mục tương ứng trong docs/design/IMP-PSIM-001/. Tìm issue PSIM-<n> có mã này ở tiêu đề.
2. Giao subagent `sad-reader` đọc các chương SAD ở cột Nguồn. Nhận lại: hợp đồng, tên chuẩn, ràng buộc.
3. Lập kế hoạch: file sẽ tạo, port và use case, phép thử, lệnh kiểm. Dừng và chờ Owner duyệt.
4. Tạo nhánh `<type>/PSIM-<n>-<mô tả>`. Viết phép thử trước, rồi viết mã, theo khuôn tám bước của plan.
5. Chạy `make check` và lệnh kiểm của work package. Sửa cho tới khi đạt.
6. Giao subagent `plan-reviewer` soát diff. Chỉ sửa điểm ảnh hưởng tới đúng sai hoặc tới yêu cầu.
7. Commit theo Conventional Commits và mở pull request; footer có `Refs: PSIM-<n>`. Ghi đầu ra của lệnh kiểm vào một comment. Cập nhật STATUS.md.
8. Liệt kê điều SAD chưa nêu thành ADR ở trạng thái Proposed.
