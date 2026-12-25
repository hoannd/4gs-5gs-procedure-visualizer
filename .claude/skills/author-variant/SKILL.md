---
name: author-variant
description: Soạn scenario, signature và verification.yaml của một biến thể
disable-model-invocation: true
argument-hint: [thế-hệ/biến-thể]
---
Soạn biến thể $ARGUMENTS.

1. Đọc phiếu của biến thể ở SAD D.3 hoặc D.4, và signature của nó ở Z.3.
2. Mở từng clause trong `~/psim-specs/`. Ghi doc, phiên bản và clause vào `verification.yaml`. Clause không mở được: để trống và báo.
3. Viết YAML theo SAD D.1, bằng lời của mình.
4. Chạy `psim scenario validate`, rồi `psim scenario build`.
5. Soạn signature và chạy thử trên trace lab, nếu có.
6. Giao `content-reviewer` soát. Owner là người duyệt nội dung (D-5).
