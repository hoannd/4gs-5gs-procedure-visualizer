---
name: golden-trace
description: Nhập một trace lab vào bộ golden và tạo expected cho người duyệt
disable-model-invocation: true
argument-hint: [tên-trace]
---
Nhập trace lab $ARGUMENTS vào `test/golden/lab/`.

1. Kiểm phiếu bàn giao đủ trường theo IMP-PSIM-001 mục 9.7. Trace không ghi rõ là trace lab: dừng.
2. Tạo nhánh `test/PSIM-<n>-update-golden-<tên>`.
3. Chạy pipeline và tạo `expected/` bằng option `--update`.
4. So kết quả với bảng kiểm do người đọc trace lập. Liệt kê mọi khác biệt, không tự giải thích cho qua.
5. Giao `privacy-reviewer` quét, rồi mở pull request để Owner duyệt `expected/`.
