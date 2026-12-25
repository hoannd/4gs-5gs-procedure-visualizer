---
paths:
  - "packages/**/*.py"
  - "apps/api/**/*.py"
  - "apps/worker/**/*.py"
---
# Tên chuẩn của lõi

- Tên thực thể theo SAD Bảng A3-1, viết `PascalCase` tiếng Anh: `ProcedureInstance`, `DecodeManifest`, `EvidencePack`.
- Trạng thái binding chỉ có bốn: `BOUND`, `BOUND_MULTI`, `NO_PACKET`, `CIPHERED` (SAD B.5.3).
- `decode_quality` có hai giá trị; vòng đời duyệt của Binding ở SAD Hình B5-2. Mở B.5.3 trước khi dùng.
- Không trộn: Scenario Pack là nội dung soạn sẵn, Evidence Pack sinh từ trace.
- Không trộn: Procedure Instance là thứ quan sát được, biến thể là thứ được mong đợi.
- Tên port, adapter và use case theo NC-PSIM-001 Bảng 5 và Bảng 6.
- Log không chứa key hay định danh thuê bao; chỉ tới một UE bằng `ue_id`.
