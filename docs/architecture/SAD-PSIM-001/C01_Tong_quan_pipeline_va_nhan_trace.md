# Giải pháp kiến trúc chi tiết — Pipeline, Decode Manifest, nhận trace

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Pipeline, Decode Manifest, nhận trace |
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
| Part | 11 of 50 |
| Sections In This Part | §C.1.1 đến §C.2.5 |
| Depends On | B05, B06 |
| Creation Order | 9 of 50 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của part | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Decode Manifest chỉ chứa đầu vào; thêm Decode Report và Bảng C1-4; `trace_id` theo dãy gói tin; `mergecap -I none` | D-2: K-03, K-04 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản khi phê duyệt; nội dung part này không đổi | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-25 | Author Agent (Claude) | Tên port `ForPublishingEvents` | QD-9 | Platform Architect (Hoan) |
| 1.2 | 2026-12-25 | Author Agent (Claude) | Mục C.1.2: khoá theo trace dùng trường `lock` của Procrastinate | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.3 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-005 | Platform Architect (Hoan) |
| 1.4 | 2026-12-28 | Author Agent (Claude) | Bảng C1-1: S3 ghi `decipher-report.json`, S4 ghi `decode-report.json`; mục C.1.4 nêu file này, nội dung của `run.json` và đầu vào của `psim decipher` | ADR-PSIM-004 | Platform Architect (Hoan) |
| 1.5 | 2026-12-28 | Author Agent (Claude) | Bảng C1-1: báo cáo của S1 và S2, S3 đọc báo cáo Probe; Bảng C1-2: khoá của S1 và S2; Bảng C2-1: bước 4 thuộc S2; mục C.2.1 nêu `probe.yaml` và file có key | ADR-PSIM-007 | Platform Architect (Hoan) |
| 1.6 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-006 | Platform Architect (Hoan) |
| 1.7 | 2026-12-28 | Author Agent (Claude) | Mục C.1.4: ví dụ manifest đặt `nas-5gs.null_decipher` là TRUE, và `manifest_id` được tính lại | ADR-PSIM-002 | Platform Architect (Hoan) |
| 1.8 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-009 | Platform Architect (Hoan) |
| 1.9 | 2026-12-28 | Author Agent (Claude) | Mục C.1.4: `psim decipher` tự lập khối `inputs`; giá trị `none` khi trace không có key NAS | ADR-PSIM-010 | Platform Architect (Hoan) |
| 1.10 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-003 | Platform Architect (Hoan) |
| 1.11 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-012 | Platform Architect (Hoan) |
| 1.12 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-008 | Platform Architect (Hoan) |
| 1.13 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013, T-1 | Platform Architect (Hoan) |
| 1.14 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013 | Platform Architect (Hoan) |
| 1.15 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-014 | Platform Architect (Hoan) |
| 1.16 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-015 | Platform Architect (Hoan) |
| 1.17 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.18 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Cổng G0 | Platform Architect (Hoan) |
| 1.19 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | K-07, K-09, K-10 | Platform Architect (Hoan) |
| 1.20 | 2026-12-30 | Author Agent (Claude) | Mục C.2.2: cách ước lượng lệch đồng hồ, luật cho mảnh IP; Bảng C1-2: khoá của S3 | ADR-PSIM-016, 017, 019, 020, 024, 025 | Platform Architect (Hoan) |
| 1.21 | 2026-12-30 | Author Agent (Claude) | Bản nháp Topology Map ở S2 và các trạng thái của nó; chia trace theo kết nối và theo dải frame; trạng thái TLS trong Decode Report | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | Hình C2-2 và luật nhận kiểu đầu vào; S2 đọc trace theo nhiều phần; `nas-notes.json` ở Bảng C1-1 | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | Chuỗi job dừng sau S2 khi chưa có Topology Map; Hình C1-2 và thứ tự xoá trace; một địa chỉ thuộc nhiều nhất một node | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## C.1 Tổng quan pipeline và Decode Manifest

Chương này mở đầu band C. Nó mô tả khung chung của pipeline: các stage nối với nhau thế nào, job được điều phối ra sao, và vì sao hai lần chạy giống nhau cho cùng kết quả. Các chương C.2 đến C.8 sau đó đi vào từng stage.

### C.1.1 Các stage và hợp đồng vào ra

Pipeline có chín stage, đã liệt kê ở Bảng B3-1. Mục này thêm hợp đồng vào ra của từng stage, tức thứ mà stage đọc và ghi.

Hình C1-1 vẽ đồ thị phụ thuộc giữa các stage. Cách đọc: nửa trên chạy một lần cho cả trace; nửa dưới chạy cho từng Procedure Instance được chọn.

**Hình C1-1 – Đồ thị stage của pipeline**

```mermaid
flowchart LR
  subgraph T["Theo trace"]
    S1["S1 Ingest"] --> S2["S2 Probe"]
    S2 --> S3["S3 Decipher"]
    S3 --> S4["S4 Index pass"]
    S4 --> S5["S5 Correlate"]
    S5 --> S6["S6 Detect"]
  end
  subgraph I["Theo Procedure Instance"]
    S7["S7 Bind"] --> S8["S8 Detail pass"]
    S8 --> S9["S9 Review và Publish"]
  end
  S6 --> PICK{"Trace Custodian chọn instance"}
  PICK --> S7
  KEYS["Key mới được khai"] -.-> S3
  CONTENT["Nội dung mới được build"] -.-> S6
  CONTENT -.-> S7
```

Theo Hình C1-1, có hai sự kiện làm pipeline chạy lại một phần. Key mới làm chạy lại từ S3. Nội dung mới làm chạy lại S6 hoặc S7, tuỳ thứ đổi là signature hay scenario. Không sự kiện nào làm chạy lại S1.

Bảng C1-1 nêu hợp đồng của từng stage. Cách đọc: cột "Lệnh" là lệnh CLI tương ứng; Studio gọi đúng các use case đó qua API.

**Bảng C1-1 – Hợp đồng vào ra của chín stage**

| Stage | Đọc | Ghi | Lệnh |
|---|---|---|---|
| S1 Ingest | File tải lên; Topology Map nếu có | `merged.pcapng`; `ingest-report.json`; bản ghi `trace` | `psim ingest` |
| S2 Probe | Trace đã gộp; file luật `probe.yaml`; file luật `node-types.yaml` | `probe-report.json`: giao thức và cổng, thuật toán NAS theo UE, kết nối TLS; `topology-draft.json`: loại node gợi ý cho từng địa chỉ | `psim probe` |
| S3 Decipher | Trace đã gộp; `probe-report.json`; key từ Key Store; khai báo của Trace Custodian | `manifest.json`; trace dẫn xuất; `decipher-report.json`, gồm phần NAS và TLS; `nas-notes.json` | `psim decipher` |
| S4 Index pass | Trace dẫn xuất; protocol adapter; Topology Map | Message Index dạng Parquet; `decode-report.json`, gồm phần của S3 và phần chất lượng | `psim index` |
| S5 Correlate | Message Index; luật liên kết | UE Context, UE Timeline, `correlation.json`, dưới một `correlation_rev` | `psim correlate` |
| S6 Detect | UE Timeline; signature | Procedure Instance kèm outcome, `detection.json`, dưới một `detection_rev` | `psim detect` |
| S7 Bind | Một instance; scenario đã build | Binding ở trạng thái `draft` | `psim bind` |
| S8 Detail pass | Trace dẫn xuất; message key đã bind | Message detail | `psim detail` |
| S9 Review và Publish | Binding đã duyệt; message detail | Evidence Pack | `psim review`, `psim publish` |

Theo Bảng C1-1, mỗi stage chỉ đọc đầu ra của stage trước và cấu hình từ content plane. Không stage nào đọc ngược. S3 chép phần NAS và TLS từ báo cáo Probe vào `decipher-report.json`. Khi chưa có báo cáo đó, S3 dừng và nhắc chạy `psim probe`; nó không tự chạy Probe. Nhờ vậy một stage có thể được chạy lại mà không ảnh hưởng stage trước nó. Decode Manifest được chốt ở đầu S3, khi Trace Custodian bấm "giải mã" và mọi đầu vào đã biết. Từ lúc đó không stage nào ghi vào nó nữa; kết quả đi vào các file khác.

### C.1.2 Điều phối job, retry và idempotency

Mỗi lần chạy một stage là một job trong queue. Mục này nêu cách job được xếp, khoá và thử lại.

Bốn quy tắc điều phối:

- **Một job, một stage, một phạm vi.** Phạm vi là một trace với S1 đến S6, và một Procedure Instance với S7 đến S9.
- **Chuỗi tự nối.** Khi một job xong, handler xếp job của stage kế tiếp. Chuỗi dừng sau S2 khi chưa có Topology Map, và dừng sau S6 để chờ Trace Custodian chọn instance.
- **Khoá theo trace.** Hai job nặng trên cùng một trace không chạy đồng thời. Khoá là trường `lock` của Procrastinate, với giá trị là `trace_id`. Một job đang chờ khoá không giữ worker, và các job của cùng một trace bắt đầu đúng thứ tự được xếp. Lựa chọn này được chốt ở ADR-PSIM-001, điểm P-5.
- **Giới hạn song song.** Số job gọi tshark hoặc sharkd cùng lúc được giới hạn theo số nhân CPU, vì mỗi tiến trình Wireshark dùng trọn một nhân và nhiều bộ nhớ.

Việc thử lại theo phân loại lỗi ở Bảng B4-5. Lỗi đầu vào không thử lại. Lỗi tạm thời thử lại tối đa ba lần, có giãn cách. Lỗi của công cụ thử lại một lần.

Idempotency đến từ cách ghi kết quả, đã nêu ở mục B.4.5: ghi vào thư mục tạm, rồi đổi tên trong một thao tác. Một job bị ngắt giữa chừng không để lại kết quả dở. Job chạy lại sẽ bắt đầu sạch.

Tiến độ được báo qua port `ForPublishingEvents`. Studio hiện tên stage đang chạy, số frame đã xử lý và thời gian còn lại ước tính. Với trace dài, Index pass báo tiến độ theo số frame, vì đây là stage lâu nhất.

### C.1.3 Content addressing và cache

Yêu cầu QR-03 đòi cùng đầu vào thì cùng đầu ra. Mục này nêu cách hệ thống nhận ra "cùng đầu vào".

Mỗi stage có một khoá cache, tính bằng hash của mọi thứ ảnh hưởng tới kết quả. Bảng C1-2 liệt kê các thành phần của khoá. Cách đọc: nếu không thành phần nào ở cột giữa thay đổi thì stage không cần chạy lại.

**Bảng C1-2 – Khoá cache của từng stage**

| Stage | Thành phần của khoá | Hệ quả khi đổi |
|---|---|---|
| S1 | Nội dung các file tải lên; độ lệch đồng hồ đã chỉnh; luật lọc user plane; thứ tự gộp | Khi dãy gói đổi: thành trace khác, với `trace_id` khác |
| S2 | `trace_id`; bản Wireshark; key log đã khai; hash của `probe.yaml`; `engine_rev` của Probe | Chạy lại Probe; chưa sinh manifest |
| S3 | `trace_id`; danh sách `key_id`; thuật toán khai bằng tay; phiên bản `nas-decipher`; `engine_rev` | Sinh Decode Manifest mới và trace dẫn xuất mới |
| S4 | `manifest_id`, đã gồm bản Wireshark, profile, key, `adapter_rev` và `topology_rev` | Sinh Message Index mới dưới manifest mới |
| S5 | `correlation_rev`: `manifest_id`, `link_rules_rev`, liên kết bằng tay | Sinh UE Context mới; lần cũ còn nguyên |
| S6 | `detection_rev`: `correlation_rev`, `signature_rev`, các ngưỡng được ghi đè | Sinh Procedure Instance mới; lần cũ còn nguyên |
| S7 | `instance_id`; `content_rev` của scenario | Binding quay về `draft` cho bước bị ảnh hưởng |
| S8 | `manifest_id`; tập message key đã bind | Chỉ giải mã thêm các key mới |
| S9 | Binding đã duyệt; privacy profile; phiên bản lược đồ pack | Sinh Evidence Pack mới |

Theo Bảng C1-2, tên điểm bắt không nằm trong khoá của S1, vì `trace_id` chỉ tính trên dãy gói, theo Bảng B5-8. Nếu danh mục đã có một trace với cùng dãy gói mà tên điểm bắt hoặc `trace_class` khác, S1 từ chối lần nhận mới và nêu lý do. Luật này được chốt ở ADR-PSIM-007, điểm G-6.

Cũng theo Bảng C1-2, việc đổi signature không làm chạy lại Index pass, stage tốn thời gian nhất. Người soạn signature có thể thử nhiều lần trên cùng một trace với chi phí thấp. Đây là một lý do nữa để tách Index pass khỏi các stage sau.

Khoá của S3 hẹp hơn `manifest_id`. Khi chỉ adapter hoặc Topology Map đổi, manifest mới dùng lại trace dẫn xuất đã có bằng một hard link, và chỉ S4 chạy lại.

Tên thư mục trong Evidence Store chứa `trace_id`, `manifest_id`, `correlation_rev` và `detection_rev`, như bố cục ở mục B.5.5. Vì vậy kết quả của hai lần chạy khác nhau nằm cạnh nhau và so sánh được. Khoá cache và tên thư mục là cùng một mã, nên không có trường hợp khoá đổi mà kết quả ghi đè chỗ cũ.

### C.1.4 Decode Manifest: các trường, ví dụ, tính tái lập

Decode Manifest là bản ghi đầy đủ của "công thức giải mã" một trace. Đề xuất này đến từ RTA-PSIM-001 Mục 1, nơi tôi ghi nhận VisualEther đặt công thức giải mã cạnh trace. Nó thực thi nguyên tắc N3.

Từ bản 0.2, Decode Manifest chỉ chứa đầu vào, theo AD-20. Bản 0.1 đặt cả kết quả vào cùng một file: số message đã giải mã, trạng thái của kết nối TLS, thời điểm tạo. Khi đó mã `manifest_id` là hash của một thứ chỉ biết sau khi chạy xong, và hai lần chạy giống nhau cho hai mã khác nhau. Nay ba loại thông tin nằm ở ba file:

- **`manifest.json`**: đầu vào. Mọi thứ làm đổi kết quả nằm trong khối `inputs`; `manifest_id` là hash của khối đó.
- **`decode-report.json`**: kết quả của S2 đến S4. Hai lần chạy cùng manifest cho cùng nội dung. S4 ghi file này một lần, khi đã có số đếm. Trước đó, phần của S3 nằm ở `decipher-report.json`.
- **`run.json`**: ghi chép của lần chạy, gồm thời điểm, digest của image và thời gian của từng stage. File này không tham gia phép so tái lập. Trường `created_at` là lúc chạy đầu tiên; `image` là image của stage chạy gần nhất. Chỉ S3 đến S6 ghi thời gian vào đây: S1 và S2 chạy khi chưa có manifest, còn S7 đến S9 chạy theo từng instance.

Lệnh `psim decipher` nhận Topology Map và tự lập khối `inputs` của manifest. Tuỳ chọn `--decode-as` nhận cổng riêng của trace, ví dụ `tcp.port==8080,http2`. Để lặp lại một lần chạy cũ, tuỳ chọn `--inputs` nhận khối `inputs` của manifest cũ; khi đó không dùng `--decode-as`. Khối này và Topology Map cũng là thành phần của gói golden trace ở mục G.3.2, nên một golden trace chạy lại được mà không cần đổi dạng. Cách ghi hai báo cáo và nội dung của `run.json` được chốt ở ADR-PSIM-004; cách lập khối `inputs` được chốt ở ADR-PSIM-010.

Bảng C1-3 liệt kê các nhóm trường. Cách đọc: cột "Vì sao cần" cho biết kết quả sẽ lệch thế nào nếu thiếu trường đó.

**Bảng C1-3 – Các nhóm trường của Decode Manifest**

| Nhóm | Trường | Vì sao cần |
|---|---|---|
| Định danh | `manifest_id`; và trong `inputs`: `trace_id`, `trace_class` | Nối manifest với trace; phân biệt trace thật và trace lab |
| Công cụ | Bản Wireshark và SHA-256 của gói mã nguồn; bản `nas-decipher`, pycrate, commit của CryptoMobile; `engine_rev` | Đổi bản thì cây IE có thể đổi |
| Profile | Hash của profile; danh sách preference khác mặc định; các luật Decode As | Cổng không chuẩn và cách reassemble quyết định giao thức nào được nhận ra |
| Key | Danh sách `key_id` kèm loại và phạm vi; không có giá trị key | Biết message nào đã được giải mã bằng key nào |
| Khai báo NAS | `nas_declared`: thuật toán do Trace Custodian khai bằng tay, theo mục C.3.2 | Khai báo khác thì kết quả giải mã khác |
| Cấu hình | `adapter_rev`; `topology_rev`; luật lọc user plane | Message Index sinh lại được |

Theo Bảng C1-3, manifest không còn thông tin nào chỉ biết sau khi chạy. Digest của image `psim-worker` cũng không nằm ở đây, vì digest đổi ở mỗi lần build, kể cả khi bộ giải mã không đổi; nó nằm ở `run.json`. Bản Wireshark được nhận ra bằng số phiên bản và hash của gói mã nguồn, là hai giá trị ở `deploy/versions.env`. Khi trace không có key NAS, ba bản của nhóm giải mã NAS (`nas-decipher`, pycrate, CryptoMobile) đều ghi `none`, vì không công cụ nào trong số đó được chạy.

Ví dụ dưới đây là một Decode Manifest đầy đủ. Các hash là giá trị minh hoạ; riêng `topology_rev` và `manifest_id` được tính thật bằng công thức ở mục B.5.6, nên có thể dùng ví dụ này làm phép thử đầu tiên cho mã.

```json
{
  "schema_version": 1,
  "manifest_id": "mf-eb691c2e8adc",
  "inputs": {
    "trace_id": "sha256:3f9a0c11d2e7c88f7210ce4e1e9294b5741c16431e30533bb5fe097ae01d0ae0",
    "trace_class": "lab",
    "tools": {
      "wireshark": {
        "version": "4.6.11",
        "source_sha256": "8db83491788fa4fe50af8910e91cb19b1e72eaed55baaa9985be2e56b18c1c2e"
      },
      "nas_decipher": {
        "version": "0.1.0",
        "pycrate": "0.8.1",
        "cryptomobile": "git:c73bbbe0d730"
      },
      "engine_rev": 1
    },
    "profile": {
      "hash": "sha256:9859ab1531daeff8118c7360bb7491d0baebc1dc4dfbd965541f3cc25bd762ac",
      "preferences": {
        "nas-eps.null_decipher": "FALSE",
        "nas-5gs.null_decipher": "TRUE",
        "sctp.association_index": "TRUE",
        "tcp.reassemble_out_of_order": "TRUE"
      },
      "decode_as": [
        "tcp.port==7777,http2"
      ]
    },
    "user_plane_filter": "drop-gpdu-keep-end-marker",
    "keys": [
      {
        "key_id": "k-0012",
        "kind": "kamf",
        "scope": {
          "context": "nas-0003"
        }
      },
      {
        "key_id": "k-0013",
        "kind": "tls_keylog",
        "scope": {
          "trace": "sha256:3f9a0c11d2e7c88f7210ce4e1e9294b5741c16431e30533bb5fe097ae01d0ae0"
        }
      }
    ],
    "nas_declared": [],
    "adapter_rev": "394fd9ea2f67",
    "topology_rev": "70bfcbb76abe"
  }
}
```

File kết quả đi kèm là `decode-report.json`. Bảng C1-4 nêu các nhóm trường của nó. Cách đọc: mỗi nhóm trả lời một câu hỏi mà Reviewer thường gặp.

**Bảng C1-4 – Các nhóm trường của Decode Report**

| Nhóm | Trường | Trả lời câu hỏi |
|---|---|---|
| NAS | Một mục cho mỗi ngữ cảnh bảo mật NAS: thuật toán, nguồn của thuật toán, `key_id`, số message đã giải mã và chưa giải mã | Vì sao một bước là CIPHERED? |
| TLS | Một mục cho mỗi kết nối: hai đầu, phiên bản, trạng thái giải mã, và lý do khi không đọc được | Vì sao một bước SBI không đọc được? |
| Trace dẫn xuất | `derived_trace`: mã của dãy gói, tính như `trace_id`, và tên file | Detail pass đọc file nào? |
| Chất lượng | Số frame, số message, số message hỏng | Trace này tốt tới đâu? |

Theo Bảng C1-4, Decode Report không chứa đầu vào nào, và không có mã riêng: nó nằm trong thư mục của manifest và mang `manifest_id`. Ba dòng đầu của bảng đến từ `decipher-report.json`: file đó có cùng các trường, trừ `quality`. Ví dụ rút gọn:

```json
{
  "schema_version": 1,
  "manifest_id": "mf-eb691c2e8adc",
  "nas": [
    {
      "context": "nas-0003",
      "ue_ref": "ngap:12/7",
      "rat": "5gs",
      "ciphering": "NEA2",
      "source": "smc",
      "key_id": "k-0012",
      "deciphered": 41,
      "ciphered": 0
    }
  ],
  "tls": [
    {
      "stream": 4,
      "client": "10.30.1.2:41822",
      "server": "10.30.2.4:7777",
      "version": "TLS 1.3",
      "state": "decrypted"
    }
  ],
  "derived_trace": {
    "id": "sha256:9b1e08f0be883564cbf2d0031e32d0b433425a4ca7b3bc87dbcd9b1b12571be9",
    "file": "derived/mf-eb691c2e8adc.pcapng"
  },
  "quality": {
    "frames": 2210,
    "messages": 2874,
    "malformed": 0
  }
}
```

Manifest trong ví dụ đặt tường minh bốn preference. **Đã kiểm** trên tshark 4.2.2: `nas-eps.null_decipher` mặc định là TRUE, còn `nas-5gs.null_decipher` mặc định là FALSE; `sctp.association_index` và `tcp.reassemble_out_of_order` mặc định là FALSE. Manifest ghi cả bốn giá trị một cách tường minh, để kết quả không phụ thuộc mặc định của từng bản Wireshark. Lý do tắt preference này cho 4G và bật nó cho 5GS nằm ở mục C.3.2 và C.3.4.

Tính tái lập có một giới hạn cần nói rõ. Manifest bảo đảm cùng công cụ, cùng cấu hình và cùng dãy gói thì cho cùng kết quả. Nó không bảo đảm hai bản Wireshark khác nhau cho cùng kết quả; việc đó do quy trình ở Hình B6-3 kiểm soát.

### C.1.5 Trace Vault và vòng đời của trace

Trace là dữ liệu nhạy cảm nhất của hệ thống, theo ràng buộc CR-03. Mục này nêu vòng đời của một trace từ lúc tải lên tới lúc bị xoá.

Hình C1-2 vẽ vòng đời đó. Cách đọc: nhãn trên mũi tên là sự kiện gây chuyển trạng thái.

**Hình C1-2 – Vòng đời của một trace trong Trace Vault**

```mermaid
stateDiagram-v2
  state "uploaded" as U
  state "ingested" as G
  state "decoded" as D
  state "archived" as A
  state "purged" as P
  [*] --> U : Trace Custodian tải file
  U --> G : S1 xong
  U --> P : file không hợp lệ
  G --> D : S2 đến S6 xong
  D --> D : giải mã lại với key hoặc bản pin mới
  D --> A : hết thời gian làm việc
  A --> D : mở lại
  G --> P : Trace Custodian hoặc Admin yêu cầu xoá
  D --> P : Trace Custodian hoặc Admin yêu cầu xoá
  A --> P : Trace Custodian hoặc Admin yêu cầu xoá
  P --> [*]
```

Theo Hình C1-2, một trace có thể được giải mã lại nhiều lần mà không rời trạng thái `decoded`. Mỗi lần sinh một Decode Manifest mới.

Năm quy tắc của Trace Vault:

- **Không sửa.** File gốc và file đã gộp chỉ được ghi một lần. Mọi biến đổi tạo ra file mới trong thư mục `derived/`.
- **Một người chịu trách nhiệm.** Mỗi trace ghi tên Trace Custodian đã tải nó. Chỉ người đó, hoặc Admin theo yêu cầu, mới xoá được.
- **Xoá là xoá hết.** Trạng thái `purged` xoá file gốc, file gộp, mọi file dẫn xuất và Message Index. Evidence Pack đã xuất bản ở chế độ `pseudonymized` được giữ lại, vì chúng không còn chứa định danh thật. Pack ở chế độ `raw`, và pack chưa xuất bản hoặc đã gỡ, bị xoá cùng trace.
- **Lưu trữ có kỳ hạn.** Thời gian giữ trace ở trạng thái `decoded` và `archived` là tham số cấu hình. Giá trị cụ thể do Anh quyết định theo quy định nội bộ; chương G.2 nêu giá trị đề xuất.
- **Thứ tự xoá.** Việc xoá đi theo thứ tự: ghi audit, rồi xoá pack `raw`, key và bí mật, file, và sau đó là catalog. Trạng thái `purged` được ghi sau cùng, nên lệnh bị ngắt thì chạy lại được. Trace có job đang chạy thì không xoá được. Trace đã xoá không nhận lại được.

Tóm lại, pipeline là một chuỗi stage có hợp đồng rõ, khoá cache theo nội dung, và một bản ghi công thức giải mã cho mỗi lần chạy. Chương C.2 mô tả stage đầu tiên.

## C.2 Nhận trace và chuẩn hoá

Chương này mô tả stage S1. Stage này nhận file từ người dùng và tạo ra một trace đã gộp, có định danh ổn định. Mọi số frame về sau tính trên file này, nên các quyết định ở đây không sửa lại được về sau.

### C.2.1 Định dạng đầu vào và kiểm tra

Hệ thống nhận file PCAP và PCAPNG, có nén hoặc không nén, theo yêu cầu FR-07. Wireshark tự đọc file nén gzip; các kiểu nén khác phụ thuộc cách build, nên được kiểm trên image pin.

Mỗi file tải lên qua ba bước kiểm ở S1, và một bước ở S2. Bảng C2-1 liệt kê chúng. Cách đọc: cột "Khi không đạt" là hành động của stage.

**Bảng C2-1 – Các bước kiểm một file đầu vào**

| Bước | Công cụ | Kiểm gì | Khi không đạt |
|---|---|---|---|
| 1 | `capinfos -T -M` | File đọc được; loại file; link type; số gói; thời điểm đầu và cuối | Từ chối file |
| 2 | `capinfos -H` | SHA-256 của file gốc | — chỉ ghi lại; dùng để sắp thứ tự gộp và để đối chiếu với phiếu bàn giao |
| 3 | `capinfos -l` và field `frame.cap_len` | Gói có bị cắt bởi snaplen không | Nhận file; đặt cờ cảnh báo; các PDU bị cắt sẽ có `decode_quality` là `partial` |
| 4 | S2 Probe, chạy ngay sau S1, trên cả trace đã gộp | Có giao thức signalling nào được nhận ra không, và ở cổng nào | Cảnh báo; gợi ý khai Decode As cho cổng không chuẩn |

Theo Bảng C2-1, chỉ bước 1 từ chối file. Các bước còn lại cảnh báo sớm, để Trace Custodian biết chất lượng trace trước khi chờ cả pipeline. Từ bản 1.5, bước 4 thuộc S2: Probe đọc cả trace, nên cho câu trả lời đầy đủ hơn một nghìn gói đầu.

Tên giao thức signalling, luật lọc user plane và các field mà Probe đọc nằm ở một file, `content/adapters/probe.yaml`. S1 và S2 dùng chung file này. Khi chưa có Key Store, S1 từ chối file PCAPNG có key bên trong và chỉ cách bỏ key; khi có Key Store, luật ở mục C.3.6 được áp dụng.

Trace Custodian khai hai thông tin khi tải: `trace_class` là `real` hay `lab`, và các file có thuộc cùng một phiên bắt hay không. Thông tin đầu quyết định model nào được dùng về sau, theo AD-18. Thông tin sau quyết định có gộp file hay không.

### C.2.2 Gộp capture từ nhiều điểm bắt: lệch đồng hồ, gói trùng

Một procedure đi qua nhiều giao diện, và mỗi giao diện thường được bắt ở một điểm riêng. Mục này nêu cách nhiều file thành một trace.

Hình C2-1 vẽ các bước gộp. Cách đọc: đi từ trên xuống; kết quả cuối là file `merged.pcapng`.

**Hình C2-1 – Các bước gộp nhiều file thành một trace**

```mermaid
flowchart TD
  A["Các file của cùng một phiên bắt"] --> B["Ước lượng độ lệch đồng hồ giữa các điểm bắt"]
  B --> C["Chỉnh timestamp bằng editcap -t"]
  C --> D["Lọc bỏ gói user plane, giữ End Marker"]
  D --> E["Sắp thứ tự file, rồi gộp bằng mergecap -I none"]
  E --> F["Tính hash của dãy gói: đây là trace_id"]
  F --> G["Ghi merged.pcapng vào Trace Vault"]
```

Theo Hình C2-1, thứ tự các bước là cố định, vì mỗi bước làm đổi dãy gói và do đó đổi `trace_id`. Bốn điểm cần giải thích.

**Lệch đồng hồ.** Hai điểm bắt hiếm khi có đồng hồ trùng nhau. Nếu không chỉnh, một response có thể đứng trước request của nó sau khi gộp. Stage ước lượng độ lệch bằng các gói xuất hiện ở cả hai điểm: cùng địa chỉ, cùng `ip.id`, cùng số thứ tự của giao thức truyền tải. UDP không có số thứ tự, nên với UDP, stage dùng mã giao dịch của GTPv2-C và PFCP, đọc từ trường `txn` của adapter. Chỉ gói có đúng một lần ở mỗi điểm được dùng. Độ lệch thuộc về một điểm bắt, tính bằng nano giây; số dương nghĩa là đồng hồ chạy nhanh, và stage trừ số đó khỏi thời gian của mỗi gói. Giá trị ước lượng là trung vị của các hiệu thời gian; khi số gói là số chẵn, stage lấy trung vị thấp. Mốc là điểm bắt có tên đứng đầu theo thứ tự gộp, hoặc là các điểm mà Trace Custodian đã khai độ lệch. Hai điểm không có gói chung vẫn nối được qua điểm thứ ba. Giả định AS-08 coi độ lệch là hằng số trong một trace.

**Khi không ước lượng được.** Stage không dừng. Nó giữ thời gian gốc và ghi nguồn `unknown` vào `ingest-report.json`. Trace Custodian nhập độ lệch bằng tay, qua `--clock-offset` của CLI, tính bằng giây, hoặc `clock_offsets_ns` của API. Giá trị khai luôn thắng giá trị ước lượng. Stage từ chối tên điểm bắt không có file và độ lệch trên 100 ngày. Các điểm này được chốt ở ADR-PSIM-024, điểm N-1 đến N-6.

**Lọc user plane.** Gói G-PDU của GTP-U chiếm phần lớn dung lượng và không mang signalling. Stage bỏ các gói này trước khi gộp, và giữ lại End Marker, vì End Marker là một bước của các màn hình handover. Việc lọc làm trace nhỏ đi nhiều lần và giảm dữ liệu cá nhân phải lưu. Luật lọc là một phần của khoá cache ở Bảng C1-2. File gốc chưa lọc vẫn nằm trong thư mục `original/`.

Gói bị chia mảnh IP cần thêm một luật, vì chỉ mảnh đầu có header GTP-U. Bộ lọc chạy khi tshark không ghép mảnh, nên nó bỏ mảnh đầu của G-PDU. Sau đó stage bỏ mọi mảnh IPv4 hoặc IPv6 không nối liền được với một mảnh đầu đã giữ. Hệ quả: khi mảnh đầu của một gói signalling bị mất lúc bắt, các mảnh còn lại của gói đó cũng bị bỏ. Luật này được chốt ở ADR-PSIM-024, điểm N-7.

**Gói trùng.** Cùng một gói có thể được bắt ở hai điểm, ví dụ ở cả MME và S-GW cho giao diện S11. Stage không xoá gói trùng khỏi file, vì `editcap -d` so cả frame, mà hai bản bắt ở hai điểm thường khác nhau ở header lớp 2. Thay vào đó, Index pass đánh dấu bản trùng trong Message Index bằng trường `dup_of`. Cách đánh dấu nằm ở mục C.5.1.

**Thứ tự gộp và interface.** Lệnh gộp là `mergecap -I none -w merged.pcapng` với các file đã chỉnh, xếp theo tên điểm bắt, rồi theo SHA-256 của file gốc. Cả hai phần của câu này đều cần. **Đã kiểm** trên mergecap 4.2.2 và 4.6.11, với trace tổng hợp:

- Với mặc định, mergecap gộp hai interface có mô tả giống nhau thành một. Khi đó `frame.interface_id` bằng 0 cho cả hai điểm bắt, và luật tìm bản trùng ở mục C.5.1 không phân biệt được hai điểm. Tham số `-I none` giữ mỗi file một interface.
- Khi hai gói có cùng thời điểm, thứ tự của chúng trong file gộp phụ thuộc thứ tự file trên dòng lệnh. Vì vậy thứ tự đó phải cố định; nếu không, số frame đổi theo cách người dùng chọn file.

**Tính `trace_id`.** Mergecap ghi tên hệ điều hành và phiên bản của nó vào đầu file. Cùng các file gốc, gộp trên hai máy, cho hai file khác nhau về byte. Vì vậy `trace_id` tính trên dãy gói, theo công thức ở mục B.5.6, không tính trên file. Hash của chính file được ghi vào cột `merged_sha256` của bảng `trace`; nó chỉ dùng để kiểm file trong Trace Vault còn nguyên.

### C.2.3 Topology map: từ địa chỉ sang node

Diagram vẽ tên node, còn trace chỉ có địa chỉ. Topology Map nối hai thứ đó. Ý tưởng đến từ file `hosts.txt` của VisualEther, đã phân tích ở RTA-PSIM-001 Mục 3.

Một Topology Map là một file YAML đi kèm trace. Ví dụ:

```yaml
schema_version: 1
trace: sha256:3f9a0c11d2e7c88f7210ce4e1e9294b5741c16431e30533bb5fe097ae01d0ae0
nodes:
  - name: MME-1
    type: mme
    group: City 1
    addresses: ["10.10.1.5", "10.10.1.6"]
  - name: eNB-A
    type: enb
    group: City 1
    addresses: ["10.20.0.11"]
  - name: SMF-1
    type: smf
    group: City 1
    addresses: ["10.30.2.4:7777", "10.30.2.4:8805"]
```

Một node có thể có nhiều địa chỉ. Một địa chỉ thuộc nhiều nhất một node. Địa chỉ có thể kèm cổng, khi nhiều network function dùng chung một IP. Trường `type` dùng từ vựng cố định; pipeline dùng nó để gán lifeline. Lược đồ của file nằm ở mục Z.2.7.

Topology Map quyết định `src_node`, `dst_node` và giao diện của mỗi message, nên nó là một đầu vào của Decode Manifest, qua `topology_rev`. Sửa một tên node sinh một manifest mới; trace dẫn xuất được dùng lại, và chỉ Index pass chạy lại.

Trace Custodian không phải viết file này từ đầu. Stage S2 suy ra bản nháp từ vai trò của mỗi địa chỉ trong giao thức, trong cùng lượt đọc với báo cáo Probe, và ghi vào `topology-draft.json`. Luật nằm ở `content/adapters/topology/node-types.yaml`. Bảng C2-2 liệt kê các luật suy luận. Cách đọc: mỗi luật cho một gợi ý về `type`; Trace Custodian xác nhận hoặc sửa.

**Bảng C2-2 – Luật gợi ý loại node từ vai trò trong giao thức**

| Quan sát | Gợi ý |
|---|---|
| Bên nhận kết nối SCTP mang S1AP, hoặc bên nhận S1AP Initial UE Message | `mme`; bên kia là `enb` |
| Bên nhận kết nối SCTP mang NGAP, hoặc bên nhận NGAP Initial UE Message | `amf`; bên kia là `gnb` |
| Bên gửi Create Session Request mà đầu kia sau đó gửi tiếp một Create Session Request khác | Bên gửi đầu là `mme`; bên giữa là `sgw`; bên cuối là `pgw` |
| Bên gửi PFCP Session Establishment Request | Ở 5GS: `smf`, bên nhận là `upf`. Ở 4G: bên nhận có cùng loại với bên gửi, `sgw` hoặc `pgw` |
| Bên nhận request của S6a: Update Location, Authentication Information, Purge UE, Notify | `hss` |
| Bên nhận Credit Control Request của Gx | `pcrf` |
| Bên nhận request HTTP/2 có path bắt đầu bằng tên service, ví dụ `/nudm-uecm/`; không tính path có chữ `notify` hoặc `callback` | Network function tương ứng, ví dụ `udm` |
| Hai bên của kết nối SCTP mang X2AP hoặc XnAP | `enb` hoặc `gnb` |

Theo Bảng C2-2, phần lớn node được nhận ra tự động. Ba trường hợp cần người xử lý: node gộp nhiều chức năng trên một địa chỉ, node đứng sau NAT hoặc load balancer, và DRA hay SCP đứng giữa hai node.

Bản nháp liệt kê mọi địa chỉ có signalling, có TLS, hoặc có dữ liệu mà không dissector nào đọc được. Khi dấu hiệu không đủ, loại để trống và địa chỉ mang một trong bốn trạng thái: `several_types` khi các dấu hiệu chỉ nhiều loại; `relay` khi node vừa nhận vừa gửi cùng một loại request; `uncertain` khi còn vài loại có thể; `no_hint` khi không luật nào khớp. Với CLI, `psim probe --topology-draft` ghi bản nháp thành file YAML để sửa. Các điểm này được chốt ở ADR-PSIM-032.

Topology Map gán tên node, không gán vai trò trong scenario. Vai trò như "source eNB" hay "target eNB" đổi theo từng Procedure Instance, và do stage Bind quyết định, ở mục C.8.2.

### C.2.4 Tự nhận diện kiểu đầu vào: một PCAP mỗi case hoặc một trace dài

Anh đã chốt ở Q6 rằng hệ thống tự nhận diện hai kiểu đầu vào. Mục này nêu luật nhận diện. Kết quả chỉ thay đổi cách Studio trình bày; pipeline chạy cùng các stage cho cả hai kiểu.

Việc nhận diện chạy sau S6, khi đã biết trace có bao nhiêu UE và bao nhiêu Procedure Instance. Hình C2-2 vẽ luật. Cách đọc: đi từ trên xuống; mỗi hình thoi là một phép thử.

**Hình C2-2 – Luật nhận diện kiểu đầu vào**

```mermaid
flowchart TD
  A["Kết quả của S5 và S6, bỏ instance con"]
  B{"Có đúng một UE?"}
  C{"Có case nào quay lại sau một case khác?"}
  L["Trace dài: hiện danh sách instance"]
  P["Một PCAP mỗi case: mở biến thể cuối"]
  A --> B
  B -->|"Không"| L
  B -->|"Có"| C
  C -->|"Có"| L
  C -->|"Không"| P
```

Theo Hình C2-2, một trace là "một PCAP mỗi case" khi nó có một UE, và không case nào quay lại sau một case khác. Các case ở trước case cuối là phần đưa UE tới trạng thái đầu.

Hai điểm bổ sung. Tên file không được dùng làm căn cứ, vì tên file không đáng tin. Kết quả nhận diện là một gợi ý: Trace Custodian có thể đổi kiểu trong Studio mà không phải chạy lại stage nào.

### C.2.5 Giới hạn kích thước và chia đoạn

Giả định AS-07 coi một trace dài có thể tới vài chục gigabyte. Mục này nêu giới hạn của thiết kế và cách xử lý trace lớn.

Bảng C2-3 nêu ba biện pháp theo thứ tự áp dụng. Cách đọc: biện pháp sau chỉ dùng khi biện pháp trước chưa đủ.

**Bảng C2-3 – Biện pháp cho trace lớn**

| Thứ tự | Biện pháp | Tác dụng | Giá phải trả |
|---|---|---|---|
| 1 | Lọc user plane ở S1, như mục C.2.2 | Thường giảm dung lượng nhiều lần | Không xem được payload của người dùng; đây là điều mong muốn |
| 2 | Tách theo giao thức truyền tải ở S4: một làn cho SCTP và UDP, một làn cho TCP; làn TCP được chia theo kết nối | Hai lượt chạy song song | Hai lượt phải dùng cùng preference; chỉ khác danh sách giao thức được bật |
| 3 | Chia lượt SCTP và UDP theo dải frame, mỗi dải một tiến trình tshark | Tận dụng nhiều nhân CPU | Mỗi dải cần thêm một số frame trước nó, theo mục C.4.6 |

Theo Bảng C2-3, làn TCP không bao giờ bị cắt theo thời gian. Lý do: TLS, HPACK và reassembly của HTTP/2 đều có trạng thái theo kết nối, và một kết nối SBI có thể sống suốt cả trace. Vì vậy làn TCP được chia theo kết nối: mọi frame của một kết nối nằm trong một phần.

PSIM đọc header của từng frame và tự ghi các file tạm. Cách chia chỉ phụ thuộc vào trace, nên kết quả giống nhau với mọi số tiến trình. Số frame và số kết nối trong file tạm được đổi về số của trace gốc, nên message key không đổi. Trace tới 50 000 frame được đọc nguyên. S2 dùng cùng cách chia, rồi trộn các frame lại theo số frame trước khi phân tích, vì kết quả của nó phụ thuộc thứ tự. Mục C.4.6 mô tả chi tiết và nêu số đo cần lấy ở R0.

Tóm lại, stage S1 biến các file tải lên thành một trace đã gộp, đã chỉnh đồng hồ, đã lọc user plane, có Topology Map và có `trace_id`. Chương C.4 mô tả engine giải mã đọc trace này; chương C.3 mô tả việc giải mã bảo mật diễn ra trước đó.
