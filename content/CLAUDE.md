# content

- Mỗi bước dẫn clause của spec, kèm phiên bản lấy từ `spec-catalog/sources.yaml`. Không tự nhớ số clause.
- Không chép nguyên văn của 3GPP và Netmanias. Không đặt file spec vào đây.
- Mọi YAML theo YAML 1.2, đọc bằng `ruamel.yaml`, và qua `psim scenario validate`.
- Đây là nơi duy nhất chứa tên giao thức, tên field và loại message.
- Spec Entry: bộ sinh viết `spec-catalog/generated/`; người soạn chỉ thêm ở `spec-catalog/overrides/<spec_key>.yaml`. `entries/` chỉ dành cho message không có bộ sinh.
- Không ghi tên của Claude ở `review`: `reviewed` là việc của người (ADR-PSIM-013, T-4).
