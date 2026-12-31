# Khoá nhánh main trên GitHub

Hướng dẫn này giúp Owner bật rule cho repo. Claude không có quyền đổi Settings. Làm **sau khi** pull request của ADR-PSIM-070 đã merge và các pull request đang mở đã nhập `main`: một nhánh cũ không có hai check dưới đây, nên không merge được.

## 1. Rule cho main

Rule này chặn push thẳng, xoá nhánh, và merge khi CI chưa đạt.

1. Mở **Settings**, rồi **Rules**, rồi **Rulesets**. Bấm **New ruleset**, chọn **New branch ruleset**.
2. **Ruleset Name**: `main`. **Enforcement status**: **Active**. Để trống **Bypass list**.
3. **Target branches**: bấm **Add target**, chọn **Include default branch**.
4. Bật **Restrict deletions** và **Block force pushes**.
5. Bật **Require a pull request before merging**. Để **Required approvals** là `0`: GitHub không cho Owner duyệt pull request do chính tài khoản của mình tạo.
6. Bật **Require status checks to pass**. Bấm **Add checks**, tìm và thêm đúng hai tên: `test-all-jobs` và `lint-commit-msg`. Để tắt **Require branches to be up to date before merging**.
7. Bấm **Create**.

Chỉ cần hai check, vì `test-all-jobs` trượt khi bất kỳ job nào của pipeline `ci` trượt.

## 2. Rule cho nhánh release và tag

Hai rule này giữ bản phát hành không bị đổi. Chúng không cản việc đẩy một tag mới.

1. Tạo thêm một branch ruleset tên `release`. Target: **Include by pattern**, `release/*`. Bật **Restrict deletions** và **Block force pushes**.
2. Bấm **New ruleset**, chọn **New tag ruleset**, tên `version-tags`. Target: **Include by pattern**, `v*`. Bật **Restrict updates**, **Restrict deletions** và **Block force pushes**.

## 3. Kiểm

Lệnh sau phải in `true`:

```bash
gh api repos/hoannd/4gs-5gs-procedure-visualizer/branches/main --jq .protected
```

Khi lệnh đạt, EXC-002 có thể đóng.
