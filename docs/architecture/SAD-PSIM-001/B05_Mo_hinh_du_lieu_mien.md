# Giải pháp kiến trúc chi tiết — Mô hình dữ liệu miền

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Mô hình dữ liệu miền |
| Version | 1.30 |
| Status | Approved |
| Date | 2027-01-02 |
| Classification | Public |
| Phase | — *(chưa xác định; dự án chưa có mô hình phase)* |
| Abstraction Level | — *(chưa xác định; dự án chưa có khung abstraction level)* |
| Owner | Platform Architect (Hoan) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan) |
| Writing Convention | Tiếng Việt kỹ thuật, câu ngắn; thuật ngữ 3GPP và tên công cụ giữ nguyên tiếng Anh |
| Naming Convention | Long Document Structuring Method v0.1; quy tắc tên file ở `00_Khung_quan_tri.md` |
| Revision Method | patch-don't-rewrite |
| Part | 8 of 50 |
| Sections In This Part | §B.5.1 đến §B.5.6 |
| Depends On | B02, A05 |
| Creation Order | 6 of 50 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của part | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Hệ định danh mới; thực thể Correlation Run và Detection Run; cây thư mục theo lần chạy; thêm §B.5.6 | D-2: K-01 đến K-04 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản khi phê duyệt; nội dung part này không đổi | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | QD-1 đến QD-13 | Platform Architect (Hoan) |
| 1.2 | 2026-12-25 | Author Agent (Claude) | Cây thư mục có `messages/`; Bảng B5-7 thêm `ue_identifier`, `decode_manifest_key` và cột `manifest_id` của `detection_run` | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.3 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-005 | Platform Architect (Hoan) |
| 1.4 | 2026-12-28 | Author Agent (Claude) | Cây thư mục có `decipher-report.json` | ADR-PSIM-004 | Platform Architect (Hoan) |
| 1.5 | 2026-12-28 | Author Agent (Claude) | Cây thư mục có `ingest-report.json` và `probe-report.json`; Bảng B5-8: `adapter_rev` gồm `probe.yaml` | ADR-PSIM-007 | Platform Architect (Hoan) |
| 1.6 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-006 | Platform Architect (Hoan) |
| 1.7 | 2026-12-28 | Author Agent (Claude) | Ba mã băm của ví dụ được tính lại, vì ví dụ manifest ở mục C.1.4 đổi một preference; công thức không đổi | ADR-PSIM-002 | Platform Architect (Hoan) |
| 1.8 | 2026-12-28 | Author Agent (Claude) | Thư mục chờ `vault/incoming/`; bảng `job_outcome` ở Bảng B5-7 | ADR-PSIM-009 | Platform Architect (Hoan) |
| 1.9 | 2026-12-28 | Author Agent (Claude) | Bảng B5-8: `adapter_rev` gồm `dissection.yaml` | ADR-PSIM-010 | Platform Architect (Hoan) |
| 1.10 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-003 | Platform Architect (Hoan) |
| 1.11 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-012 | Platform Architect (Hoan) |
| 1.12 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-008 | Platform Architect (Hoan) |
| 1.13 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013, T-1 | Platform Architect (Hoan) |
| 1.14 | 2026-12-28 | Author Agent (Claude) | Dạng của `spec_key` cho RRC | ADR-PSIM-013 | Platform Architect (Hoan) |
| 1.15 | 2026-12-28 | Author Agent (Claude) | Bảng B5-7: `binding` giữ các message ứng viên khác | ADR-PSIM-014 | Platform Architect (Hoan) |
| 1.16 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-015 | Platform Architect (Hoan) |
| 1.17 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.18 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Cổng G0 | Platform Architect (Hoan) |
| 1.19 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | K-07, K-09, K-10 | Platform Architect (Hoan) |
| 1.20 | 2026-12-30 | Author Agent (Claude) | Cây thư mục: nội dung của `ingest-report.json` | ADR-PSIM-016, 017, 019, 020, 024, 025 | Platform Architect (Hoan) |
| 1.21 | 2026-12-30 | Author Agent (Claude) | Báo cáo Probe và bản nháp Topology Map trong kho file; `temporary/`; bảng `trace_person`; phạm vi của `adapter_rev` và mã băm của ví dụ | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | Cây thư mục có `nas-notes.json` và `keys/pseudonyms/` | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | Hình B5-2: trả lại và gỡ pack; Bảng B5-7: bốn bảng mới, và `trace_id` của `evidence_pack` | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## B.5 Mô hình dữ liệu miền

Chương này định nghĩa các thực thể mà mọi thành phần dùng chung. Nó là hợp đồng giữa ba nhóm: người soạn nội dung, người viết pipeline và người viết giao diện. Các chương C.5 đến C.8, D.1 và B.7 đều dựa vào tên và trường ở đây; JSON Schema đầy đủ nằm ở phụ lục Z.2.

### B.5.1 Thực thể và quan hệ

Mô hình có hai nửa, theo quyết định AD-01. Nửa nội dung mô tả điều được mong đợi. Nửa bằng chứng mô tả điều quan sát được. Thực thể Binding nối hai nửa.

Hình B5-1 vẽ các thực thể và quan hệ. Cách đọc: sáu dòng đầu là nửa nội dung, các dòng sau là nửa bằng chứng; BINDING đứng giữa hai nửa.

**Hình B5-1 – Thực thể và quan hệ của mô hình miền**

```mermaid
erDiagram
  CASE ||--|{ VARIANT : "có"
  VARIANT ||--|{ SCREEN : "gồm"
  SCREEN ||--|{ STEP : "gồm"
  STEP }o--o| SPEC_ENTRY : "tham chiếu"
  VARIANT ||--|{ SIGNATURE : "được nhận diện bằng"
  TRACE ||--|{ DECODE_MANIFEST : "được giải mã theo"
  DECODE_MANIFEST ||--|{ MESSAGE_RECORD : "sinh"
  DECODE_MANIFEST ||--o{ CORRELATION_RUN : "được tương quan bởi"
  CORRELATION_RUN ||--|{ UE_CONTEXT : "sinh"
  CORRELATION_RUN ||--o{ DETECTION_RUN : "được phát hiện bởi"
  DETECTION_RUN ||--o{ PROCEDURE_INSTANCE : "sinh"
  UE_CONTEXT ||--o{ PROCEDURE_INSTANCE : "có"
  SIGNATURE ||--o{ PROCEDURE_INSTANCE : "khớp"
  PROCEDURE_INSTANCE ||--o{ BINDING : "có"
  STEP ||--o{ BINDING : "được gán"
  BINDING }o--o{ MESSAGE_RECORD : "trỏ tới"
  PROCEDURE_INSTANCE ||--o{ EVIDENCE_PACK : "được đóng gói thành"
  EVIDENCE_PACK ||--o{ ANNOTATION : "kèm"
  PROCEDURE_INSTANCE ||--o| DEVIATION_REPORT : "có"
```

Theo Hình B5-1, một trace có thể có nhiều Decode Manifest. Điều này xảy ra khi cùng một trace được giải mã lại, ví dụ sau khi có thêm key hoặc sau khi đổi bản Wireshark. Mỗi Decode Manifest sinh ra một bộ Message Record riêng, và kết quả cũ không bị ghi đè.

Hai thực thể Correlation Run và Detection Run áp dụng cùng ý đó cho hai stage sau. Một Message Index có thể được tương quan lại khi luật liên kết đổi, và một kết quả tương quan có thể được phát hiện lại khi signature đổi. Mỗi lần chạy với đầu vào khác là một thực thể mới, nên Procedure Instance của lần trước còn nguyên khi một Binding hoặc một Evidence Pack đang trỏ tới nó.

Bảng B5-1 liệt kê các thực thể của nửa nội dung. Cách đọc: cột "Trường chính" chỉ nêu các trường mà chương khác dựa vào.

**Bảng B5-1 – Thực thể của nửa nội dung**

| Thực thể | Ý nghĩa | Trường chính |
|---|---|---|
| Case | Một tình huống của story | `case_no`, tiêu đề theo thế hệ |
| Variant | Một call flow của một case | `variant_key`, `generation`, `scope`, `spec_refs` |
| Screen | Một sequence diagram | `screen_key`, `order`, `lifelines`, `phases` |
| Step | Một phần tử của màn hình | `step_id`, `kind`, `label`, `from`, `to`, `interface`, `match`, `key_ies`, `spec_ref`, `optional` |
| Spec Entry | Cấu trúc của một loại message theo spec | `spec_key`, `protocol`, `release`, `ies` |
| Signature | Mẫu nhận diện một biến thể hoặc một kết cục lỗi | `signature_id`, `variant_key`, `start`, `required`, `discriminators`, `end`, `timeout` |

Bảng B5-2 liệt kê các thực thể của nửa bằng chứng. Cách đọc: như Bảng B5-1.

**Bảng B5-2 – Thực thể của nửa bằng chứng**

| Thực thể | Ý nghĩa | Trường chính |
|---|---|---|
| Trace | Một capture đã gộp | `trace_id`, `trace_class`, `capture_points`, `time_range`, `frame_count` |
| Decode Manifest | Công thức giải mã một trace; chỉ gồm đầu vào | `manifest_id`, và khối `inputs`: `trace_id`, bản của các công cụ, profile, tham chiếu key, `adapter_rev`, `topology_rev` |
| Message Record | Một PDU đã được chuẩn hoá | `frame`, `sub`, `ts`, `interface`, `protocol`, `msg_type`, `msg_name`, `src_node`, `dst_node`, `ids`, `cipher_state` |
| Correlation Run | Một lần tương quan trên một Message Index | `correlation_rev`, `manifest_id`, `link_rules_rev` |
| UE Context | Một UE trong một lần tương quan | `ue_id`, danh sách định danh kèm khoảng thời gian có hiệu lực |
| Detection Run | Một lần phát hiện trên một kết quả tương quan | `detection_rev`, `correlation_rev`, `signature_rev` |
| Procedure Instance | Một lần chạy của một signature | `instance_id`, `ue_id`, `signature_id`, `variant_key`, `outcome`, `confidence`, `t_start`, `t_end`, `message_keys` |
| Binding | Liên kết bước với message | `step_id`, `state`, `message_keys`, `decode_quality`, `method`, `confidence`, `reviewed_by` |
| Evidence Pack | Gói đã đóng của một instance | `pack_id`, `instance_id`, `content_rev`, `manifest_id`, `privacy_profile`, `status` |
| Annotation | Lời chú thích | `target`, `text`, `origin`, `status`, `evidence_keys` |
| Deviation Report | Sai lệch so với scenario | Danh sách mục, mỗi mục có `type` và frame key |

Theo Bảng B5-1 và Bảng B5-2, hai nửa chỉ chia sẻ ba khoá: `variant_key`, `step_id` và `spec_key`. Nhờ vậy người soạn nội dung không cần biết gì về trace, và pipeline không cần biết gì về bố cục màn hình.

Ba trường cần giải thích thêm:

- **`trace_class`** nhận giá trị `real` hoặc `lab`. Trường này được đặt khi ingest và quyết định model nào được dùng, theo quyết định AD-18.
- **`cipher_state`** nhận giá trị `plain`, `deciphered` hoặc `ciphered`. Giá trị `deciphered` nghĩa là payload đã được stage Decipher giải mã.
- **`origin`** của Annotation nhận giá trị `human` hoặc `ai_draft`. Chú thích `ai_draft` chỉ hiện trong popup sau khi được duyệt.

### B.5.2 Hệ định danh: trace, message key, step, biến thể, pack

Mọi artifact bất biến cần một định danh không phụ thuộc thời điểm tạo. Mục này cố định cách sinh định danh.

Bảng B5-3 liệt kê các định danh. Cách đọc: cột "Cách sinh" cho biết định danh đến từ nội dung hay từ bộ đếm; định danh sinh từ nội dung thì giống nhau ở mọi lần chạy và mọi máy. Công thức băm của từng mã nằm ở mục B.5.6.

**Bảng B5-3 – Hệ định danh**

| Định danh | Dạng | Cách sinh | Ví dụ |
|---|---|---|---|
| `trace_id` | `sha256:` kèm 64 ký tự hex | Hash của dãy gói tin trong trace đã gộp, không phải hash của file | `sha256:3f9a…`; dạng rút gọn là 12 ký tự đầu |
| `manifest_id` | `mf-` kèm 12 ký tự hex | Hash của khối `inputs` trong Decode Manifest | `mf-eb691c2e8adc` |
| Mã phiên bản cấu hình: `adapter_rev`, `topology_rev`, `link_rules_rev`, `signature_rev` | 12 ký tự hex | Hash của các file cấu hình tương ứng | `394fd9ea2f67` |
| `correlation_rev` | `cr-` kèm 12 ký tự hex | Hash của đầu vào của stage Correlate | `cr-c7527bbeeec0` |
| `detection_rev` | `dt-` kèm 12 ký tự hex | Hash của đầu vào của stage Detect | `dt-2086d6d72593` |
| Message key | `<frame>.<sub>` | Số frame trong trace đã gộp, và chỉ số PDU trong frame, bắt đầu từ 0 | `1532.0` |
| Message key đầy đủ | `<trace12>:<frame>.<sub>` | Ghép với `trace_id` rút gọn | `3f9a0c11d2e7:1532.0` |
| `ue_id` | `ue-<cr12>-<n>` | 12 ký tự hex của `correlation_rev`, và bộ đếm trong lần tương quan đó | `ue-c7527bbeeec0-17` |
| `instance_id` | `pi-<dt12>-<n>`; instance khai bằng tay là `pi-<dt12>-m<n>` | 12 ký tự hex của `detection_rev`, và bộ đếm trong lần phát hiện đó | `pi-2086d6d72593-204` |
| `variant_key` | `<thế hệ>/<biến thể>` | Người soạn đặt, theo A.5.1 | `4g/6a` |
| `step_id` | `<variant_key>/<màn hình>/<bước>` | Người soạn đặt | `4g/6a/completion/s22` |
| `spec_key` | `<giao thức>.<message>`, cùng dạng với `msg_type`; RRC dùng `lte-rrc.` và `nr-rrc.` | Sinh khi build Spec Catalog | `gtpv2.ModifyBearerRequest` |
| `content_rev` | Mã commit của Git | Từ kho nội dung | `c0ffee1` |
| `pack_id` | `ep-<trace12>-<n>` | Bộ đếm theo trace | `ep-3f9a0c11d2e7-3` |

Theo Bảng B5-3, message key là mảnh ghép trung tâm. Nó giữ nguyên qua ba file: trace đã gộp, trace dẫn xuất sau stage Decipher, và Evidence Pack. Điều này đúng vì stage Decipher không thêm, không bớt và không đổi thứ tự frame.

Mọi mã trong bảng đều duy nhất trong cả một hệ thống, trừ message key. Hai mã `ue_id` và `instance_id` có bộ đếm, nhưng mang kèm mã băm của lần chạy đã sinh ra chúng. Nhờ vậy một API, một dòng Binding hoặc một tool của MCP server chỉ cần đúng một mã để chỉ tới một instance, không cần kèm `manifest_id`. Bộ đếm được cấp theo một thứ tự cố định: thời điểm bắt đầu, rồi message key đầu tiên, rồi tên của signature. Hai lần chạy cùng đầu vào vì vậy cấp cùng một số cho cùng một instance.

Hai quy tắc giữ cho message key ổn định:

- **Trace đã gộp là gốc.** File gộp được tạo một lần ở stage Ingest và không bao giờ gộp lại. Mọi số frame tính trên file này. Khi các file gốc được gộp lại trên một máy khác, thứ tự gộp cố định ở mục C.2.2 cho cùng một dãy gói, nên cho cùng `trace_id` và cùng số frame.
- **Chỉ số con do Index pass đặt.** Một frame có thể chứa nhiều PDU, ví dụ một bản tin S1AP mang một bản tin NAS. Quy tắc đánh chỉ số nằm ở mục C.4.5.

### B.5.3 Trạng thái binding và chất lượng giải mã

Binding là nơi người dùng thấy kết quả của cả pipeline. Mục này định nghĩa chính xác bốn trạng thái mà Anh đã chốt ở Q5 và X-2, và cờ chất lượng đi kèm.

Bảng B5-4 nêu điều kiện của từng trạng thái. Cách đọc: các dòng được xét từ trên xuống; dòng đầu tiên đúng thì dừng.

**Bảng B5-4 – Quy tắc xác định trạng thái binding**

| Thứ tự xét | Điều kiện | Trạng thái |
|---|---|---|
| 1 | Không Message Record nào được gán cho bước | NO_PACKET |
| 2 | Có record được gán, và mọi record đều có `cipher_state` là `ciphered` | CIPHERED |
| 3 | Đúng một record đọc được | BOUND |
| 4 | Từ hai record đọc được trở lên | BOUND_MULTI |

Bảng B5-4 có một điểm tinh tế ở dòng 2. Khi một bản tin NAS bị ciphering, loại message nằm trong phần không đọc được, nên matcher của bước không thể khớp theo loại. Binder khi đó gán theo vị trí: một PDU NAS bị ciphering, đúng giao diện và đúng hướng, nằm giữa hai bước đã khớp. Binding loại này luôn có `method` là `positional` và độ tin cậy thấp hơn. Mục C.8.2 mô tả thuật toán.

Cờ `decode_quality` bổ sung cho trạng thái. Nó nhận hai giá trị:

- **`full`**: Wireshark giải mã trọn PDU.
- **`partial`**: PDU đọc được một phần. Ví dụ: header của HTTP/2 thiếu do HPACK, một IE của Release 19 mà dissector chưa biết, hoặc PDU bị cắt khi bắt.

Một bước ở trạng thái BOUND với `decode_quality` là `partial` vẫn mở được popup. Popup hiện phần đọc được và ghi rõ phần còn lại.

Ngoài trạng thái về bằng chứng, mỗi Binding còn có trạng thái về việc duyệt. Hình B5-2 vẽ vòng đời đó. Cách đọc: nhãn trên mũi tên là hành động gây chuyển trạng thái.

**Hình B5-2 – Vòng đời duyệt của một Binding**

```mermaid
stateDiagram-v2
  state "draft" as D
  state "approved" as A
  state "published" as P
  state "superseded" as S
  [*] --> D : Binder tạo
  D --> D : Reviewer sửa
  D --> A : Reviewer duyệt
  A --> D : Reviewer trả lại
  A --> P : đóng gói vào Evidence Pack
  P --> S : có pack mới thay thế, hoặc pack bị gỡ
  S --> P : pack mới bị gỡ
  S --> D : gửi duyệt lại sau khi gỡ
  S --> [*]
```

Theo Hình B5-2, một Binding chỉ tới được Viewer khi ở trạng thái `published`. Hai trục trạng thái độc lập với nhau: một bước NO_PACKET cũng phải được duyệt, vì "không có gói" là một kết luận cần người xác nhận. Pack có trạng thái riêng: khi một pack bị gỡ, pack đó là `withdrawn`, còn binding của nó là `superseded`.

### B.5.4 Phiên bản và tính bất biến

Nguyên tắc N3 đòi kết quả tái lập được. Mục này nêu thực thể nào bất biến, và điều gì xảy ra khi đầu vào thay đổi.

Bảng B5-5 phân loại các thực thể. Cách đọc: cột "Khi đầu vào đổi" là hành động của hệ thống; không dòng nào ghi đè dữ liệu cũ.

**Bảng B5-5 – Tính bất biến và cách xử lý thay đổi**

| Thực thể | Bất biến | Khi đầu vào đổi |
|---|---|---|
| Trace đã gộp | Có, theo hash của dãy gói tin | Dãy gói khác thì thành trace khác |
| Trace dẫn xuất | Có, theo `manifest_id` | Thêm key thì sinh Decode Manifest mới và trace dẫn xuất mới |
| Decode Manifest | Có | Đổi bản Wireshark, preference, key, adapter hoặc Topology Map thì sinh manifest mới |
| Message Index | Có, trong một manifest | Sinh lại dưới manifest mới |
| UE Context, UE Timeline | Có, trong một `correlation_rev` | Đổi luật liên kết hoặc thêm liên kết bằng tay thì sinh lần tương quan mới; kết quả cũ còn nguyên |
| Procedure Instance | Có, trong một `detection_rev` | Đổi signature thì sinh lần phát hiện mới; instance cũ còn nguyên |
| Binding ở trạng thái `draft` | Không | Reviewer sửa trực tiếp |
| Evidence Pack đã xuất bản | Có | Sinh pack mới; pack cũ chuyển sang `superseded` |
| Scenario Pack | Theo `content_rev` | Commit mới thì build mới |

Theo Bảng B5-5, chỉ Binding nháp và Annotation nháp là sửa được tại chỗ. Mọi thứ khác đều có phiên bản.

Giữ mọi lần chạy có một cái giá là dung lượng. Vì vậy mỗi manifest có đúng một lần tương quan và một lần phát hiện mang cờ "hiện hành"; Studio liệt kê instance của lần hiện hành. Một lần chạy cũ được giữ chừng nào còn Binding hoặc Evidence Pack trỏ tới instance của nó. Các lần khác được dọn theo kỳ hạn ở Bảng G2-4, mục G.2.2, và luôn tính lại được từ Message Index.

Một Evidence Pack ghi lại ba phiên bản đã tạo ra nó: `content_rev`, `manifest_id`, và phiên bản của lược đồ pack. Khi scenario đổi, hệ thống so `step_id` của bản mới với bản cũ. Bước không đổi thì giữ binding đã duyệt; bước mới hoặc bước đổi matcher thì quay về `draft`. Mục C.8.7 mô tả việc binding lại.

### B.5.5 Ánh xạ lưu trữ: PostgreSQL, Parquet, artifact store

Mục này cho biết mỗi thực thể nằm ở đâu. Quy tắc chung: dữ liệu lớn và bất biến nằm trong file; dữ liệu nhỏ và hay đổi nằm trong PostgreSQL.

Bảng B5-6 nêu nơi lưu của từng nhóm. Cách đọc: cột "Lý do" giải thích vì sao nhóm đó không nằm ở chỗ khác.

**Bảng B5-6 – Nơi lưu của từng nhóm dữ liệu**

| Nhóm | Nơi lưu | Lý do |
|---|---|---|
| Trace gốc, trace đã gộp, trace dẫn xuất | File trong Trace Vault | Lớn, bất biến, cần cho Wireshark đọc trực tiếp |
| Key NAS, key log | File đã mã hoá trong Key Store | Tách khỏi mọi kho khác, theo QR-04 |
| Message Index, UE Timeline | Parquet trong Evidence Store, truy vấn bằng DuckDB | Hàng triệu dòng; chỉ ghi một lần |
| Trace, Decode Manifest, UE Context, Procedure Instance | PostgreSQL | Cần lọc và phân trang trong Studio |
| Binding, Annotation, trạng thái duyệt | PostgreSQL | Hay đổi; cần giao dịch |
| Evidence Pack | Thư mục file JSON trong Evidence Store | Bất biến; Viewer đọc trực tiếp |
| Job queue, audit log | PostgreSQL | Một dịch vụ có trạng thái, theo AD-14 |
| Scenario đã build, Spec Catalog đã build | File JSON trong static publish root | Viewer đọc trực tiếp |

Theo Bảng B5-6, PostgreSQL không giữ một byte nào của gói tin. Nếu mất PostgreSQL mà còn file, hệ thống mất trạng thái duyệt chứ không mất bằng chứng.

Bố cục thư mục của các kho file như sau. Tên thư mục chứa định danh sinh từ nội dung, nên hai lần chạy giống nhau ghi vào cùng một chỗ.

```text
/data
├── vault/incoming/<upload_id>/   # thư mục chờ: file đang tải lên; S1 xong thì xoá
├── vault/<trace_id>/
│   ├── original/                 # các file như lúc tải lên
│   ├── merged.pcapng             # trace đã gộp; trace_id tính từ dãy gói của file này
│   └── derived/<manifest_id>.pcapng
├── keys/<key_id>.enc             # Key Store, mã hoá khi lưu
├── keys/pseudonyms/              # bí mật của từng trace ở R1, theo mục C.9.4
├── evidence/<trace_id>/
│   ├── ingest-report.json        # kết quả của S1: từng file gốc, số gói giữ lại, số gói bị cắt, độ lệch đồng hồ, nguồn của độ lệch và số gói chung
│   ├── probe/<probe_key>/
│   │   └── probe-report.json     # kết quả của S2; probe_key là khoá cache của S2
│   └── topology/<draft_key>/
│       └── topology-draft.json   # bản nháp Topology Map; draft_key đổi khi luật gợi ý đổi
├── evidence/<trace_id>/<manifest_id>/
│   ├── manifest.json             # Decode Manifest: chỉ có đầu vào
│   ├── topology.json             # Topology Map đã dùng; topology_rev tính từ file này
│   ├── decipher-report.json      # phần NAS, TLS và trace dẫn xuất, do S3 ghi
│   ├── nas-notes.json            # lý do của từng message NAS không đọc được, do S3 ghi
│   ├── decode-report.json        # kết quả của S2 đến S4: NAS, TLS, số đếm
│   ├── run.json                  # ghi chép của lần chạy: thời điểm, image; không so tái lập
│   ├── index/part-*.parquet      # Message Index
│   ├── messages/<frame>.<sub>.json   # Message detail của S8; S9 chép vào pack
│   ├── correlate/<correlation_rev>/
│   │   ├── correlation.json      # đầu vào và số đếm của lần tương quan
│   │   ├── contexts.parquet      # UE Context
│   │   └── timeline.parquet      # UE Timeline
│   └── detect/<detection_rev>/
│       ├── detection.json        # đầu vào và số đếm của lần phát hiện
│       └── instances.parquet     # Procedure Instance
├── temporary/                    # file tạm lớn của worker; trống khi không có job
├── packs/<pack_id>/              # Evidence Pack
│   ├── pack.json
│   ├── bindings.json
│   ├── messages/<frame>.<sub>.json
│   ├── deviation.json
│   └── annotations.md
└── publish/
    ├── scenario/<content_rev>/
    ├── spec/<content_rev>/
    └── evidence/<pack_id>/       # bản sao của pack đã xuất bản
```

Theo cây thư mục trên, mỗi file kết quả nằm dưới một thư mục mang mã băm của đầu vào đã sinh ra nó. Không lần chạy nào ghi vào thư mục của một lần chạy có đầu vào khác. Báo cáo của S1 và S2 nằm ngay dưới `trace_id`, vì hai stage này chạy trước khi có Decode Manifest.

Bảng B5-7 liệt kê các bảng chính của PostgreSQL. Cách đọc: cột "Khoá" là khoá chính; chi tiết cột nằm ở phụ lục Z.2.

**Bảng B5-7 – Các bảng chính của PostgreSQL**

| Bảng | Khoá | Nội dung |
|---|---|---|
| `trace` | `trace_id` | Thông tin trace, `trace_class`, trạng thái; `merged_sha256`, là hash của file để kiểm file còn nguyên |
| `trace_person` | `trace_id`, mã người, vai | Người của một trace, gồm mã, tên đăng nhập, vai và thời điểm vào danh sách |
| `trace_probe` | `trace_id` | Tên của báo cáo Probe và của bản nháp Topology Map mới nhất, theo trace |
| `trace_topology` | `trace_id` | Topology Map được lưu gần nhất, theo trace |
| `decode_manifest` | `manifest_id` | Tham số giải mã; người tạo và thời điểm tạo |
| `decode_manifest_key` | `manifest_id`, `key_id` | Các key mà một manifest dùng; tham chiếu tới `key_ref` |
| `key_ref` | `key_id` | Loại key, phạm vi áp dụng; không chứa giá trị key |
| `correlation_run` | `correlation_rev` | `manifest_id`, `link_rules_rev`, số đếm chất lượng, cờ hiện hành |
| `detection_run` | `detection_rev` | `correlation_rev`, `manifest_id`, `signature_rev`, số instance, cờ hiện hành |
| `ue_context` | `ue_id` | `correlation_rev`; tóm tắt một UE; định danh chi tiết ở bảng `ue_identifier` |
| `ue_identifier` | `ue_id`, vị trí | Loại, giá trị, phạm vi, khoảng thời gian có hiệu lực và message key làm căn cứ của một định danh |
| `procedure_instance` | `instance_id` | `detection_rev`, `ue_id`, biến thể, outcome, độ tin cậy, khoảng thời gian |
| `binding` | `instance_id`, `step_id`, `content_rev` | Trạng thái, phương pháp, người duyệt; `alternatives`, là các message ứng viên khác mà S7 thấy |
| `binding_message` | `binding`, message key | Các message của một binding |
| `binding_review` | `instance_id`, `content_rev` | Trạng thái `submitted`, `returned` hoặc `approved`; người gửi, người quyết định, thời điểm, nhận xét, các bước đã xác nhận |
| `annotation` | `annotation_id` | Chú thích, nguồn gốc, trạng thái duyệt |
| `evidence_pack` | `pack_id` | `trace_id`, là khoá ngoại tới `trace`; phiên bản, privacy profile, trạng thái. `instance_id` và `manifest_id` không phải là khoá ngoại |
| `content_revision` | `content_rev` | Các bản nội dung đã build; danh mục biến thể và bước |
| `job_outcome` | `job_id` | Kết quả của lần chạy cuối của một job: định danh kết quả và job kế tiếp, hoặc mã lỗi và lời giải thích |
| `reviewer_account` | Chỉ có một dòng | Tài khoản đang giữ vai Reviewer: mã người, tên đăng nhập, thời điểm bắt đầu |
| `audit_event` | `event_id` | Ai làm gì, khi nào, trên đối tượng nào, theo Bảng G1-6; `event_id` là `seq` của bảng đó |

Theo Bảng B5-7, bảng `key_ref` chỉ giữ siêu dữ liệu. Giá trị của key không bao giờ vào PostgreSQL, không vào Decode Manifest, và không vào Evidence Pack; ba nơi này chỉ giữ `key_id`.

Cột `alternatives` của `binding` giữ đúng danh sách mà người duyệt đã thấy, để `bindings.json` của pack chép lại, không tính lại. Cột được thêm theo ADR-PSIM-014, điểm U-8.

Bảng `job_outcome` tồn tại vì hàng đợi Procrastinate chỉ giữ trạng thái của job, không giữ kết quả hay lỗi. Lời giải thích trong bảng này không chứa key và không chứa định danh thuê bao. Bảng được thêm theo ADR-PSIM-009, điểm H-3.

Khoá của `ue_context`, `procedure_instance` và `binding` chỉ còn mã của chính đối tượng, vì các mã đó đã duy nhất trong cả hệ thống. Cột `manifest_id` vẫn tra được qua `detection_run` và `correlation_run`.

Cột `manifest_id` của `detection_run` lặp lại giá trị ở `correlation_run`, theo ADR-PSIM-001. Nhờ cột này, một unique index của database giữ luật ở mục B.5.4: mỗi manifest có nhiều nhất một lần phát hiện hiện hành. Một khoá ngoại trên cặp `correlation_rev` và `manifest_id` giữ cho hai bảng không lệch nhau.

### B.5.6 Cách tính các định danh sinh từ nội dung

Mục này được thêm ở bản 0.2. Nó trả lời một câu hỏi mà bản 0.1 để ngỏ: mỗi mã băm tính trên đúng những byte nào. Câu trả lời phải chính xác, vì hai máy tính ra hai mã khác nhau cho cùng một trace thì cache, phép thử tái lập và golden trace đều hỏng. Hướng sửa **Anh đã chốt** ở quyết định D-2; các chi tiết dưới đây là **Đề xuất — chờ duyệt**.

Ba quy tắc chung cho mọi mã băm:

- **Chỉ băm đầu vào.** Thời điểm chạy, người chạy, digest của image, tên máy và số đếm của kết quả không đi vào mã băm. Chúng nằm ở file khác hoặc ở PostgreSQL.
- **Băm nội dung, không băm vỏ.** Hai file có cùng gói tin nhưng khác phần mô tả của công cụ ghi file là một trace.
- **Một dạng chuẩn.** Dữ liệu JSON được đưa về dạng chuẩn của RFC 8785 trước khi băm: khoá xếp theo thứ tự, không khoảng trắng, không số thực. Khoá chỉ dùng ký tự ASCII.

Bảng B5-8 nêu công thức của từng mã. Cách đọc: cột giữa là toàn bộ thứ đi vào hàm băm; cột cuối là thứ dễ bị đưa nhầm vào.

**Bảng B5-8 – Đầu vào của từng mã băm**

| Mã | Đi vào hàm băm | Không đi vào hàm băm |
|---|---|---|
| `trace_id` | Dãy gói của `merged.pcapng`: với mỗi gói là thời điểm theo nano giây, số interface, link type, độ dài gốc, độ dài đã bắt, và các byte | Section Header, tên hệ điều hành, tên công cụ ghi file, comment, tuỳ chọn của interface |
| `topology_rev` | JSON chuẩn hoá của Topology Map | Comment và thứ tự khoá của file YAML |
| `adapter_rev` | Các file của adapter trong `content/adapters/`: bảng field, ánh xạ, bảng tra path, file luật `probe.yaml` của S1 và S2, và file luật `dissection.yaml` của S4 và S8 | Profile của Wireshark, đã có `profile.hash`; luật liên kết; danh mục riêng tư; file `frame-lists.yaml`, vì nó chỉ đổi tốc độ của S4; luật gợi ý loại node, `topology/node-types.yaml` |
| `link_rules_rev` | Các file luật liên kết của chương C.6 | Mọi file khác |
| `signature_rev` | Các file trong `content/signatures/` | Mọi file khác |
| `manifest_id` | Khối `inputs` của `manifest.json` | Chính `manifest_id`; mọi kết quả của S2 đến S6; digest của image; thời điểm |
| `correlation_rev` | `manifest_id`, `link_rules_rev`, danh sách liên kết bằng tay, `engine_rev` của S5 | Số đếm chất lượng |
| `detection_rev` | `correlation_rev`, `signature_rev`, các ngưỡng mà Trace Custodian ghi đè, `engine_rev` của S6 | Số instance tìm được |

Theo Bảng B5-8, mỗi mã chứa mã đứng trước nó. Khi một đầu vào đổi, mọi mã phía sau đổi theo và mọi mã phía trước giữ nguyên. Trường `engine_rev` là một số nguyên do người phát triển tăng khi mã của stage đổi cách tính kết quả. Nếu quên tăng, phép hồi quy trên golden trace ở mục G.3.2 báo khác biệt dưới một mã không đổi, nên lỗi này lộ ra trong CI.

Hình B5-3 vẽ chuỗi đó. Cách đọc: đi từ trái sang phải; ô bo tròn là cấu hình đi vào giữa chuỗi.

**Hình B5-3 – Chuỗi mã băm từ trace tới Procedure Instance**

```mermaid
flowchart LR
  P["Dãy gói của trace đã gộp"] --> T["trace_id"]
  T --> M["manifest_id"]
  C1(["Công cụ, profile, key, adapter_rev, topology_rev"]) --> M
  M --> R["correlation_rev"]
  C2(["link_rules_rev, liên kết bằng tay"]) --> R
  R --> U["ue_id"]
  R --> D["detection_rev"]
  C3(["signature_rev"]) --> D
  D --> I["instance_id"]
```

Theo Hình B5-3, sửa một signature chỉ đổi `detection_rev` và các `instance_id` sinh sau đó. `manifest_id`, Message Index và `ue_id` giữ nguyên, nên việc thử signature vẫn rẻ, đúng ý của Bảng C1-2.

Đoạn mã dưới đây là bản mẫu của ba hàm băm. Nó dùng để chốt nghĩa của công thức; mã của sản phẩm phải cho cùng kết quả.

```python
import hashlib, json, struct
from pathlib import Path

TRACE_TAG = b"psim-trace-v1\n"

def trace_id(frames) -> str:
    """frames: (ts_ns, interface_id, linktype, orig_len, data), đúng thứ tự trong merged.pcapng."""
    h = hashlib.sha256(TRACE_TAG)
    for ts_ns, interface_id, linktype, orig_len, data in frames:
        h.update(struct.pack(">QIIII", ts_ns, interface_id, linktype, orig_len, len(data)))
        h.update(data)
    return "sha256:" + h.hexdigest()

def json_rev(value) -> str:
    """12 ký tự hex của JSON chuẩn hoá theo RFC 8785. Đầu vào không chứa số thực."""
    text = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]

def tree_rev(root: Path) -> str:
    """12 ký tự hex của một cây file: mỗi dòng là đường dẫn tương đối và SHA-256 của file."""
    files = sorted((p.relative_to(root).as_posix(), p) for p in root.rglob("*") if p.is_file())
    lines = (f"{name}\t{hashlib.sha256(p.read_bytes()).hexdigest()}\n" for name, p in files)
    return hashlib.sha256("".join(lines).encode("utf-8")).hexdigest()[:12]
```

**Đã kiểm** với mergecap và editcap 4.2.2 trên trace tổng hợp:

- Cùng một dãy gói cho cùng `trace_id` ở bốn trường hợp: file gốc, một lần gộp lại, một bản chép qua editcap, và một bản có Section Header của hệ điều hành và phiên bản công cụ khác. SHA-256 của file thì khác ở trường hợp cuối.
- `trace_id` đổi khi một byte của một gói đổi, khi hai interface bị gộp làm một, và khi thứ tự của hai gói cùng thời điểm đổi.
- Trường hợp "máy khác" được mô phỏng bằng cách sửa Section Header; tôi chưa chạy trên hai máy thật. Phép thử đó thuộc R0.
- Chạy lại ngày 2026-12-25 trên bản pin 4.6.11, build từ mã nguồn: cùng hai file gốc cho cùng `trace_id` như trên 4.2.2, trong khi SHA-256 của hai file gộp khác nhau. Đây là một trường hợp thật của "phiên bản công cụ khác".

Các giá trị `mf-eb691c2e8adc`, `cr-c7527bbeeec0` và `dt-2086d6d72593` trong bộ tài liệu được tính thật bằng đoạn mã này, từ ví dụ ở mục C.1.4 và mục Z.2.8.

Có một giới hạn cần nhớ. `key_id` là số cấp trong một hệ thống, nên cùng một key có thể mang hai `key_id` trên hai hệ thống, và khi đó `manifest_id` khác nhau. Golden trace tránh điều này bằng cách khai `key_id` cố định trong gói của nó.

Tóm lại, chương B.5 cố định mười bảy thực thể, mười bốn loại định danh, bốn trạng thái binding và ba kho lưu trữ. Chương B.6 nêu công nghệ để xây các kho và thành phần này; chương B.4 nêu cách mã nguồn được tổ chức quanh mô hình.
