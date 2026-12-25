---
name: add-adapter
description: Thêm một protocol adapter ở content/adapters, có kiểm field trên bản pin
disable-model-invocation: true
argument-hint: [giao-thức]
---
Thêm protocol adapter cho $ARGUMENTS.

1. Giao `sad-reader` đọc SAD C.5 và phần của giao thức này trong Z.1.
2. Giao `field-verifier` kiểm mọi field sẽ dùng. Field thiếu trên bản pin: dừng và báo Owner.
3. Viết bảng field và bảng ánh xạ ở `content/adapters/$ARGUMENTS/`. Không đặt tên field vào `psim_core`.
4. Viết test thành phần trước, rồi chạy `make test-component`.
5. Chạy `make check` và `make test-golden`. Khác biệt ở golden: báo Owner, không sửa `expected/`.
