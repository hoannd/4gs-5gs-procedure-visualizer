# ADR-PSIM-001 Port và nơi lưu của lõi

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-001 |
| Version | 0.1 |
| Status | Proposed |
| Date | 2026-12-25 |
| Work package | R0-05 (`PSIM-13`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan) |

## 1. Bối cảnh

R0-05 viết mô hình dữ liệu, mười ba port, kho file, lược đồ database và hàng đợi job theo SAD-PSIM-001 bản 1.1. Khi viết mã, có tám điểm mà SAD chưa nêu, hoặc nêu ở hai chỗ khác nhau. Tài liệu này ghi tám điểm đó, cách mã đang làm, và lý do. Người đọc là Owner; mục đích là để Owner duyệt hoặc đổi từng điểm.

Cách tìm ra tám điểm: tôi viết mã theo đúng chữ của SAD, và ghi lại mỗi chỗ phải chọn. Mỗi lựa chọn đã có trong mã và có test. Không điểm nào được coi là chốt trước khi Owner duyệt.

## 2. Quyết định đề xuất

Bảng 1 nêu tám điểm. Cách đọc: cột "SAD nói" là chữ hiện có; cột "Mã đang làm" là đề xuất; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Tám điểm cần duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| P-1 | Bảng B4-3: một context chỉ import `psim_core.model` và port của chính nó. Ví dụ ở B.4.2: use case của Decoding dùng cả `ForStoringCatalogEntries` và `ForStoringArtifacts` | Chín port mà nhiều context dùng nằm ở `psim_core/ports/`. Bốn port còn lại nằm trong context của chúng: ba ở `decoding`, một ở `access` | Khó, vì mọi context import các port này |
| P-2 | B.4.2: `store_message_detail(instance_id, detail)`. Bảng C1-2: khoá của S8 là `manifest_id` và message key. Cây ở B.5.5 không có chỗ cho kết quả của S8 trước khi đóng gói | Message detail nằm ở `evidence/<trace_id>/<manifest_id>/messages/<frame>.<sub>.json`. S9 chép chúng vào pack. Hai instance dùng chung một message thì chỉ giải mã một lần | Dễ trong R0 |
| P-3 | B.4.2: `retrieve_manifest(instance_id)` | Hai method: `retrieve_manifest(manifest_id)` và `retrieve_instance_manifest(instance_id)` | Dễ |
| P-4 | B.5.4: mỗi manifest có đúng một lần phát hiện hiện hành. Bảng B5-7: `detection_run` không có cột `manifest_id` | Thêm cột `manifest_id` vào `detection_run`, để một index của database giữ luật đó. Một khoá ngoại giữ cho cột này luôn khớp với `correlation_run` | Dễ, cần một migration |
| P-5 | C.1.2: khoá theo trace dùng advisory lock của PostgreSQL | Dùng trường `lock` của Procrastinate, với giá trị là `trace_id`. Job chờ không giữ một worker, và các job của một trace chạy đúng thứ tự | Dễ, sau port `ForQueueingJobs` |
| P-6 | Bảng B5-7 có mười ba bảng | Thêm hai bảng con: `ue_identifier`, mà Bảng B5-7 đã nhắc tên, và `decode_manifest_key`, nối manifest với `key_ref` | Dễ |
| P-7 | Mục B.6 không có driver của PostgreSQL trong danh sách bên thứ ba | Dùng psycopg 3, licence LGPL-3.0. PSIM dùng nó như thư viện và không sửa mã, giống cách dùng pycrate ở mục B.6.4 | Khó, vì Procrastinate cũng cần psycopg |
| P-8 | Không nêu cách cài bảng của Procrastinate | Chép lược đồ SQL của Procrastinate 3.12.0 (MIT) vào một migration, kèm lời licence. Bản Procrastinate được khoá đúng số đó; một test báo lỗi khi hai bên khác nhau | Dễ |

Theo Bảng 1, hai điểm khó đổi là P-1 và P-7. Ba điểm P-2, P-3 và P-5 làm khác chữ của SAD, nên nếu được duyệt thì SAD cần một bản vá. Các điểm còn lại chỉ thêm chi tiết.

Hình 1 vẽ luật import sau P-1. Cách đọc: mũi tên đi từ nơi import tới nơi được import.

```mermaid
flowchart TB
    CLI["psim_cli, psim_api, psim_worker"] --> AD["psim_adapters"]
    CLI --> CTX["Chín context của psim_core"]
    AD --> CTX
    CTX --> PORTS["psim_core.ports - chín port dùng chung"]
    PORTS --> MODEL["psim_core.model"]
    CTX --> MODEL
```

**Hình 1 - Luật import với lớp port dùng chung**

Hình 1 cho thấy các context vẫn không import lẫn nhau. `import-linter` kiểm luật này ở mỗi pull request.

## 3. Các phương án khác

Phần này nêu phương án đã xét cho hai điểm khó đổi, để Owner thấy cái giá của việc chọn khác. Bảng 2 so các phương án.

**Bảng 2 - Phương án khác cho P-1 và P-7**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| P-1 | Mỗi port thuộc một context, và context khác được import port đó | Các context phụ thuộc nhau, trái với Bảng B4-3 |
| P-1 | Mỗi context tự khai một `Protocol` nhỏ cho phần nó cần | Mười ba port của Bảng B4-2 thành vài chục, và tên ở Bảng 5 của NC-PSIM-001 không còn đúng |
| P-7 | asyncpg (Apache-2.0) cho catalog | Procrastinate dùng psycopg, nên vẫn có psycopg và thêm một driver nữa |

Bảng 2 cho thấy phương án nào cũng làm hệ thống lớn hơn mà không bỏ được ràng buộc ban đầu.

## 4. Một đề nghị cho SAD

Mục Z.2.4 bắt một bước `NO_PACKET` hoặc `CIPHERED` có trường `reason`, nhưng cho phép giá trị `null`. Một lý do rỗng không giúp người xem. Mô hình hiện theo đúng Z.2.4. Tôi đề nghị bản SAD sau đòi một chuỗi có nội dung, trước khi có Evidence Pack đầu tiên ở R0-11.

## 5. Hệ quả

Nếu Owner duyệt cả tám điểm, mã không đổi, và SAD cần vá ở B.4.2, B.4.3, B.5.5, B.6 và C.1.2. Nếu Owner chọn khác ở P-2 đến P-6 hoặc P-8, thay đổi nằm gọn trong một adapter hoặc một migration. Điểm P-1 nên được quyết trước R0-06, vì R0-06 viết use case cho nhiều context.
