# test/golden

- Không sửa `expected/` để phép thử qua. Một khác biệt là lỗi cho tới khi Owner quyết định khác.
- `expected/` chỉ đổi trên nhánh `test/PSIM-<n>-update-golden-<tên>`.
- Chỉ có trace lab và trace tổng hợp. Không bao giờ có trace thật.
- Mỗi trace có `handover.yaml`, `topology.yaml` và `checklist.yaml`; lược đồ ở `schemas/`. Kiểm bằng `make trace-check`.
- `checklist.yaml` chỉ thành `confirmed` khi một người đã đọc trace. Claude không tự đổi `status`.
