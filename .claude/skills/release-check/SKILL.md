---
name: release-check
description: Chạy tiêu chí nghiệm thu của một release và viết báo cáo nghiệm thu
disable-model-invocation: true
argument-hint: [release]
---
Nghiệm thu release $ARGUMENTS.

1. Lấy tiêu chí của release ở SAD G.3.6 và G.4, và ở IMP-PSIM-001 mục 5.
2. Chạy từng phép kiểm. Ghi lệnh, commit và đầu ra.
3. Viết báo cáo: đạt, không đạt, chưa đo. Số chưa đo được thì ghi "chưa đo", không thay bằng số khác.
4. Mở pull request cho báo cáo. Owner quyết định ở cổng.
