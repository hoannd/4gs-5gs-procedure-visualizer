# deploy

- Không đổi `versions.env` ngoài quy trình đổi bản pin (SAD B.6).
- Container chạy không root, hệ file chỉ đọc.
- Secret luôn là file ở `secrets/`, thư mục này không vào Git.
- Tên image và tag theo NC-PSIM-001 mục 6. Không đẩy tag `latest`.
- Sửa Dockerfile của `runtime-wireshark` hoặc bản pin của nó thì đổi `RUNTIME_WIRESHARK_TAG`.
