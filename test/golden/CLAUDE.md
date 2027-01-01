# test/golden

- Không sửa `expected/` để phép thử qua. Một khác biệt là lỗi cho tới khi Owner quyết định khác.
- `expected/` chỉ đổi trên nhánh `test/PSIM-<n>-update-golden-<tên>`.
- Chỉ có trace lab và trace tổng hợp. Không bao giờ có trace thật.
- `lab/<4g|5g>/<biến thể>/`: mỗi trace một biến thể. `long/<4g|5g>/<tên>/`: mỗi trace nhiều biến thể.
- Mỗi trace có `handover.yaml`, `topology.yaml` và `checklist.yaml`; lược đồ ở `schemas/`. Kiểm bằng `make trace-check`.
- `expected/evidence.json` có mức 3 đến 6. Trace một case có `bindings` và `pack` của biến thể của nó. Trace dài có hai phần đó cho từng procedure, ở `procedures`.
- `checklist.yaml` chỉ thành `confirmed` khi một người đã đọc trace. Claude không tự đổi `status`.
- `labels.yaml` là câu trả lời đúng của trace, cho `make accuracy`. Như bảng kiểm, chỉ một người mới đưa `status` tới `confirmed`. Không chép nhãn từ kết quả của pipeline.
- `labels-blind.yaml` là câu trả lời mù của Owner, giữ nguyên như lúc nhận. Không sửa file này.
- Thêm trace, nhãn hoặc nội dung của một biến thể thì sửa dòng của nó ở `COVERAGE.md`.
