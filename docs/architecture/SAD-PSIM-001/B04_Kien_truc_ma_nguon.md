# Giải pháp kiến trúc chi tiết — Kiến trúc mã nguồn

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Kiến trúc mã nguồn |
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
| Part | 7 of 50 |
| Sections In This Part | §B.4.1 đến §B.4.5 |
| Depends On | B02, B05, B06 |
| Creation Order | 8 of 50 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của part | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Bảng B4-1 thêm các lần chạy; profile Wireshark chuyển về `content/adapters/`; khoá idempotency theo mã băm; ghi năm thư mục thêm của IMP | D-1, D-2; D-3: P-16 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản khi phê duyệt; nội dung part này không đổi | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-25 | Author Agent (Claude) | Tên mười ba port và use case theo NC-PSIM-001 Bảng 5 và Bảng 6; ví dụ mã viết lại theo tên mới; `tests/` thành `test/` | QD-4, QD-9 | Platform Architect (Hoan) |
| 1.2 | 2026-12-25 | Author Agent (Claude) | Port dùng chung ở `psim_core/ports/`: cột mới ở Bảng B4-2, Bảng B4-3 và cây thư mục; ví dụ mã theo hai method mới | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.3 | 2026-12-28 | Author Agent (Claude) | Port thứ mười bốn, `ForRetrievingContentSources`, ở Bảng B4-2 | ADR-PSIM-005 | Platform Architect (Hoan) |
| 1.4 | 2026-12-28 | Author Agent (Claude) | Lớp `psim_core.pipeline` ở cây thư mục và Bảng B4-3; file báo cáo là dấu hiệu stage đã xong, ở mục B.4.5 | ADR-PSIM-004 | Platform Architect (Hoan) |
| 1.5 | 2026-12-28 | Author Agent (Claude) | Port thứ mười lăm và mười sáu, `ForMergingCaptures` và `ForDecodingProbeFrames`, ở Bảng B4-2 | ADR-PSIM-007 | Platform Architect (Hoan) |
| 1.6 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-006 | Platform Architect (Hoan) |
| 1.7 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-002 | Platform Architect (Hoan) |
| 1.8 | 2026-12-28 | Author Agent (Claude) | Port thứ mười bảy, `ForStoringUploads`, ở Bảng B4-2; Hình B4-3 dùng Caddy; mục B.4.5 thêm cách xử lý worker dừng giữa chừng | ADR-PSIM-009 | Platform Architect (Hoan) |
| 1.9 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-010 | Platform Architect (Hoan) |
| 1.10 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-003 | Platform Architect (Hoan) |
| 1.11 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-012 | Platform Architect (Hoan) |
| 1.12 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-008 | Platform Architect (Hoan) |
| 1.13 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013, T-1 | Platform Architect (Hoan) |
| 1.14 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013 | Platform Architect (Hoan) |
| 1.15 | 2026-12-28 | Author Agent (Claude) | Hai port `ForStoringTimelines` và `ForStoringInstances` ở Bảng B4-2 | ADR-PSIM-014 | Platform Architect (Hoan) |
| 1.16 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-015 | Platform Architect (Hoan) |
| 1.17 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.18 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Cổng G0 | Platform Architect (Hoan) |
| 1.19 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | K-07, K-09, K-10 | Platform Architect (Hoan) |
| 1.20 | 2026-12-30 | Author Agent (Claude) | Port `ForWritingDerivedTraces`; mô tả của `ForMergingCaptures`; nơi đặt hàm chính sách về quyền | ADR-PSIM-016, 017, 019, 020, 024, 025 | Platform Architect (Hoan) |
| 1.21 | 2026-12-30 | Author Agent (Claude) | Port `ForStoringAuditEvents`, gói `psim_core.policy` và `tools/spec-catalog`; hai mươi mốt outbound port | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Bảng B4-4: `api` đọc thư mục đã xuất bản | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## B.4 Kiến trúc mã nguồn

Chương này mô tả cách mã nguồn được tổ chức để giữ nguyên tắc N5: lõi không biết giao thức, và mỗi công nghệ thay được. Chương dành cho kỹ sư backend; kỹ sư frontend đọc thêm E.1.

### B.4.1 Bounded context và ngôn ngữ chung

Hệ thống được chia thành chín bounded context. Mỗi context có từ vựng riêng và sở hữu một nhóm thực thể của chương B.5.

Bảng B4-1 liệt kê chín context. Cách đọc: cột "Sở hữu" là các thực thể mà chỉ context đó được ghi; context khác chỉ được đọc.

**Bảng B4-1 – Chín bounded context**

| Context | Trách nhiệm | Sở hữu | Stage |
|---|---|---|---|
| Scenario Authoring | Kiểm và biên dịch nội dung | Case, Variant, Screen, Step, Spec Entry, Signature | — |
| Trace Intake | Nhận, gộp và lưu trace | Trace, Topology Map | S1 |
| Decoding | Probe, decipher, hai lượt dissect | Decode Manifest, Decode Report, Message Record, message detail | S2, S3, S4, S8 |
| Correlation | Gom message theo UE | Correlation Run, UE Context, UE Timeline | S5 |
| Detection | Tìm procedure, gán outcome, tính sai lệch | Detection Run, Procedure Instance, Deviation Report | S6 |
| Binding | Gán bước vào frame, giữ trạng thái duyệt | Binding, Annotation | S7 |
| Publication | Đóng gói và xuất bản, áp privacy profile | Evidence Pack | S9 |
| Access và Audit | Vai trò, quyền, key, nhật ký | Key reference, audit event | — |
| AI Access | Phục vụ AI client | Không sở hữu thực thể nào | — |

Theo Bảng B4-1, context AI Access không sở hữu dữ liệu. Nó chỉ gọi use case của các context khác, rồi cho kết quả đi qua privacy gate của Publication. Cách bố trí này thực thi quyết định AD-17.

Hình B4-1 vẽ quan hệ giữa các context. Cách đọc: mũi tên đi từ context cung cấp dữ liệu tới context dùng dữ liệu.

**Hình B4-1 – Bản đồ context**

```mermaid
flowchart LR
  SA["Scenario Authoring"] --> DT["Detection"]
  SA --> BD["Binding"]
  SA --> DC["Decoding"]
  TI["Trace Intake"] --> DC
  AA["Access và Audit"] --> DC
  DC --> CR["Correlation"]
  CR --> DT
  DT --> BD
  DC --> BD
  BD --> PB["Publication"]
  PB --> AI["AI Access"]
  DT --> AI
  AA --> PB
```

Theo Hình B4-1, dữ liệu chảy một chiều từ trái sang phải. Không context nào ở bên phải ghi ngược vào context ở bên trái. Scenario Authoring cung cấp cho ba context vì nó sở hữu ba loại cấu hình: adapter cho Decoding, signature cho Detection và step cho Binding.

Ngôn ngữ chung là các thuật ngữ ở Bảng A3-1. Tên class, tên bảng và tên trường JSON dùng đúng các từ đó, viết theo quy ước của từng ngôn ngữ: `ProcedureInstance` trong Python, `procedure_instance` trong PostgreSQL và JSON.

### B.4.2 Hexagonal architecture: port và adapter

Mỗi context có ba lớp. Lớp domain chứa thực thể và luật. Lớp application chứa use case. Lớp adapter nối với thế giới bên ngoài. Lớp trong không import lớp ngoài.

Hình B4-2 vẽ các port của hệ thống. Cách đọc: bên trái là inbound adapter, tức nơi yêu cầu đi vào; bên phải là outbound adapter, tức công nghệ mà lõi dùng.

**Hình B4-2 – Port và adapter**

```mermaid
flowchart LR
  subgraph IN["Inbound adapter"]
    I1["REST API"]
    I2["CLI psim"]
    I3["MCP server"]
    I4["Job handler"]
  end
  subgraph CORE["Lõi: domain và use case"]
    U1["Use case của chín context"]
  end
  subgraph OUT["Outbound adapter"]
    O1["tshark"]
    O2["sharkd"]
    O3["nas-decipher"]
    O4["PostgreSQL"]
    O5["DuckDB và Parquet"]
    O6["Hệ thống file"]
    O7["Procrastinate"]
    O8["OIDC"]
  end
  I1 --> U1
  I2 --> U1
  I3 --> U1
  I4 --> U1
  U1 --> O1
  U1 --> O2
  U1 --> O3
  U1 --> O4
  U1 --> O5
  U1 --> O6
  U1 --> O7
  U1 --> O8
```

Theo Hình B4-2, bốn inbound adapter gọi cùng một bộ use case. Một việc làm được qua Studio thì cũng làm được qua CLI, và kết quả giống nhau. Điều này có ích cho kiểm thử và cho việc chạy pipeline theo lô.

Bảng B4-2 liệt kê các outbound port. Cách đọc: cột "Adapter mặc định" là công nghệ ở Bảng B6-2; cột "Adapter thay" là phương án ở Bảng B6-5; cột cuối là "Chung" khi port nằm ở `psim_core/ports/`, hoặc là tên của context sở hữu port.

**Bảng B4-2 – Các outbound port**

| Port | Trách nhiệm | Adapter mặc định | Adapter thay | Nơi khai port |
|---|---|---|---|---|
| `ForStoringTraces` | Lưu và đọc file trace theo `trace_id` | Hệ thống file | Kho S3 tương thích | Chung |
| `ForStoringKeys` | Lưu và cấp key cho stage Decipher | File mã hoá | Kho bí mật của tổ chức | Chung |
| `ForStoringArtifacts` | Lưu Evidence Pack và file đã build | Hệ thống file | Kho S3 tương thích | Chung |
| `ForStoringUploads` | Giữ các phần của một file đang tải lên trong thư mục chờ, và kiểm SHA-256 khi đủ | Hệ thống file | — | `intake` |
| `ForMergingCaptures` | Kiểm file tải lên, đọc dấu của từng gói để so đồng hồ, chỉnh thời gian, lọc user plane, gộp file, và đọc dãy gói để tính `trace_id` | capinfos, tshark, editcap, mergecap | — | `intake` |
| `ForDecodingProbeFrames` | Đọc các field mà Probe cần, theo từng frame | tshark | — | `decoding` |
| `ForDecodingMessageRecords` | Chạy Index pass | tshark | — | `decoding` |
| `ForDecodingMessageDetails` | Chạy Detail pass | sharkd | `tshark -T json -x` | `decoding` |
| `ForDecipheringNASMessages` | Giải mã NAS vào PCAPNG dẫn xuất | CLI `nas-decipher` | — | `decoding` |
| `ForWritingDerivedTraces` | Ghi trace dẫn xuất: đổi một số byte của frame, giữ số frame, thời điểm và độ dài | Bộ ghi PCAPNG của dự án | — | `decoding` |
| `ForIndexingMessages` | Ghi và truy vấn Message Record | DuckDB trên Parquet | PostgreSQL | Chung |
| `ForStoringTimelines` | Ghi và đọc UE Context và UE Timeline của một lần chạy S5 | DuckDB trên Parquet | — | Chung |
| `ForStoringInstances` | Ghi các Procedure Instance của một lần chạy S6 | DuckDB trên Parquet | — | `detection` |
| `ForStoringCatalogEntries` | Đọc và ghi các bảng ở Bảng B5-7 | SQLAlchemy trên PostgreSQL | — | Chung |
| `ForStoringAuditEvents` | Ghi và đọc audit log | PostgreSQL | — | Chung |
| `ForRetrievingContent` | Đọc nội dung đã build theo `content_rev` | File JSON | — | Chung |
| `ForRetrievingContentSources` | Đọc file YAML mà Content Author viết, kèm số dòng của từng giá trị | Hệ thống file, `ruamel.yaml` | — | `authoring` |
| `ForQueueingJobs` | Xếp và theo dõi job | Procrastinate | Celery | Chung |
| `ForValidatingIdentities` | Xác minh token và vai trò | OIDC | — | `access` |
| `ForPublishingEvents` | Đẩy sự kiện tiến độ và sự kiện live | LISTEN và NOTIFY của PostgreSQL | Broker riêng | Chung |
| `ForReadingTime` | Lấy thời gian | Đồng hồ hệ thống | Đồng hồ giả trong kiểm thử | Chung |

Theo Bảng B4-2, hai mươi mốt port che toàn bộ công nghệ bên ngoài. Port `ForRetrievingContentSources` được thêm ở bản 1.3, theo ADR-PSIM-005. Hai port `ForMergingCaptures` và `ForDecodingProbeFrames` được thêm ở bản 1.5, theo ADR-PSIM-007. Port `ForStoringUploads` được thêm ở bản 1.8, theo ADR-PSIM-009. Hai port `ForStoringTimelines` và `ForStoringInstances` được thêm ở bản 1.15, theo ADR-PSIM-014. Port `ForWritingDerivedTraces` được thêm ở bản 1.20, theo ADR-PSIM-025. Port `ForStoringAuditEvents` được thêm ở bản 1.21, theo ADR-PSIM-026. Mười ba port còn lại có từ bản đầu. Tên port có dạng `For` cộng động từ dạng V-ing cộng danh từ, theo NC-CUDP-003; Bảng 5 của NC-PSIM-001 nối tên của bản 1.0 với tên mới, và nêu tên của từng adapter. Tên khái niệm như Trace Vault, Key Store và Message Index không đổi. Port `ForReadingTime` có vẻ thừa, nhưng nó làm cho kiểm thử của các luật về timer và timeout chạy được mà không phải chờ.

Mười một port ở cột "Chung" được nhiều context dùng, nên chúng nằm ở `psim_core/ports/`. Nếu đặt chúng trong một context thì context khác phải import context đó, trái với Bảng B4-3. Lý do và các phương án đã xét nằm ở ADR-PSIM-001, điểm P-1.

Hàm chính sách về quyền cũng được mọi context dùng. Vì vậy nó nằm ở `psim_core/model/access.py`, không nằm trong context Access và Audit. Context đó vẫn giữ key và audit log. Lý do nằm ở ADR-PSIM-017, điểm P-1.

Một port là một `Protocol` của Python. Ví dụ dưới đây là port `ForDecodingMessageDetails` và một use case dùng nó. Use case không biết sharkd tồn tại.

```python
# packages/psim_core/decoding/ports/for_decoding_message_details.py
from collections.abc import Iterable
from typing import Protocol

from psim_core.model import DecodeManifest, MessageDetail, MessageKey


class ForDecodingMessageDetails(Protocol):
    def decode(
        self, manifest: DecodeManifest, keys: Iterable[MessageKey]
    ) -> Iterable[MessageDetail]:
        """Trả về cây giao thức và byte cho từng message key."""
        ...


# packages/psim_core/decoding/usecases/run_detail_pass_use_case.py
# hai port còn lại được import theo cùng cách
class RunDetailPassUseCase:
    def __init__(
        self,
        decoder: ForDecodingMessageDetails,
        entries: ForStoringCatalogEntries,
        artifacts: ForStoringArtifacts,
    ) -> None:
        self._decoder = decoder
        self._entries = entries
        self._artifacts = artifacts

    def execute(self, instance_id: str) -> int:
        manifest = self._entries.retrieve_instance_manifest(instance_id)
        trace_id, manifest_id = manifest.inputs.trace_id, manifest.manifest_id
        keys = self._entries.retrieve_bound_keys(instance_id)  # chỉ frame đã bind
        count = 0
        for detail in self._decoder.decode(manifest, keys):
            path = get_message_detail_path(trace_id, manifest_id, detail.key)
            self._artifacts.store(path, detail.to_json())
            count += 1
        return count
```

Hai điểm của ví dụ được chốt ở ADR-PSIM-001. Port catalog có hai method: `retrieve_manifest` nhận `manifest_id`, và `retrieve_instance_manifest` nhận `instance_id`. Message detail được lưu theo `manifest_id` và message key, tại chỗ nêu ở mục B.5.5, nên hai instance dùng chung một message thì chỉ giải mã message đó một lần. Để ví dụ ngắn, nó bỏ qua bước kiểm message nào đã có kết quả.

### B.4.3 Bố cục monorepo và quy tắc phụ thuộc

Toàn bộ mã nằm trong một repo. Mục này nêu bố cục thư mục và quy tắc ai được import ai.

```text
psim/
├── apps/
│   ├── api/                  # FastAPI: inbound adapter REST
│   ├── worker/               # job handler của Procrastinate
│   └── web/                  # React: Viewer, Studio, Live
├── packages/
│   ├── psim_core/            # domain và use case, không phụ thuộc framework
│   │   ├── authoring/  intake/  decoding/  correlation/
│   │   ├── detection/  binding/  publication/  access/  ai_access/
│   │   ├── pipeline/         # phần chạy chung của các stage: ghi run.json
│   │   ├── policy/           # hỏi quyền và ghi audit cho mọi use case
│   │   ├── ports/            # port mà nhiều context dùng
│   │   └── model/            # thực thể dùng chung, theo chương B.5
│   ├── psim_adapters/        # outbound adapter: tshark, sharkd, postgres, duckdb, fs
│   └── psim_cli/             # Typer: lệnh psim, gồm cả psim mcp
├── tools/
│   ├── nas-decipher/         # CLI riêng, licence GPL, có test riêng
│   └── spec-catalog/         # bộ sinh Spec Entry, đọc file của 3GPP
├── content/
│   ├── scenario-packs/       # YAML của story, case, biến thể
│   ├── spec-catalog/         # nguồn và script sinh Spec Entry
│   ├── signatures/           # signature của biến thể và failure
│   └── adapters/             # protocol adapter: field và ánh xạ
│       └── wireshark-profile/  # profile `psim`; là đầu vào của manifest_id
├── deploy/                   # images, compose
└── test/
    ├── golden/               # golden trace và kết quả mong đợi
    └── e2e/
```

Từ bản 1.1, thư mục test mang tên `test/`, theo NC-CUDP-009. Repo thật có tên `4gs-5gs-procedure-visualizer`; `psim` là mã dự án. IMP-PSIM-001 thêm năm thư mục vào cây này: `.claude/`, `docs/`, `schemas/`, `lab/` và `tools/field-check/`. **Anh đã chốt** điều đó ở D-1. Không thư mục nào trong năm thư mục chứa mã của sản phẩm, nên quy tắc phụ thuộc dưới đây không đổi.

Bảng B4-3 nêu quy tắc phụ thuộc. Cách đọc: mỗi dòng là một gói; cột giữa là thứ gói đó được import.

**Bảng B4-3 – Quy tắc phụ thuộc giữa các gói**

| Gói | Được import | Không được import |
|---|---|---|
| `psim_core.model` | Thư viện chuẩn, Pydantic | Mọi gói khác của dự án |
| `psim_core.ports` | `psim_core.model` | Context, adapter, framework web, driver database |
| `psim_core.pipeline` | `psim_core.model`, `psim_core.ports` | Context, adapter, framework web, driver database |
| `psim_core.policy` | `psim_core.model`, `psim_core.ports` | Context, adapter, framework web, driver database |
| `psim_core.<context>` | `psim_core.model`, `psim_core.ports`, `psim_core.pipeline`, `psim_core.policy`, port của chính nó | Context khác, adapter, framework web, driver database |
| `psim_adapters` | `psim_core`, driver và thư viện ngoài | `apps` |
| `psim_cli`, `apps/api`, `apps/worker` | `psim_core`, `psim_adapters` | Lẫn nhau |
| `tools/nas-decipher` | pycrate, CryptoMobile | Bất kỳ gói nào của dự án |
| `tools/spec-catalog` | `psim_core`, `psim_adapters` và pycrate | CryptoMobile và `tools/nas-decipher` |
| `content/` | Không chứa mã Python của lõi | — |

Theo Bảng B4-3, `psim_core` không biết tên của bất kỳ công nghệ nào. Quy tắc này được kiểm tự động trong CI bằng một công cụ kiểm import. Dòng `psim_core.pipeline` có vì stage S3 đến S6 thuộc ba context mà cùng ghi `run.json`; lý do nằm ở ADR-PSIM-004, điểm F-1. Dòng `tools/nas-decipher` thực thi ranh giới licence ở Hình B6-2: công cụ này không import mã của dự án, và mã của dự án không import nó.

Thư mục `content/` là nơi nguyên tắc N5 hiện ra rõ nhất. Tên giao thức, tên field và loại message chỉ xuất hiện ở đây, không xuất hiện trong `psim_core`.

### B.4.4 Mô hình tiến trình và container

Mục này cho biết lúc chạy có những tiến trình nào, và tiến trình nào gọi tiến trình nào.

Hình B4-3 vẽ các container và tiến trình con. Cách đọc: khung là container; khối trong khung là tiến trình; mũi tên đứt là tiến trình con sống ngắn.

**Hình B4-3 – Container và tiến trình lúc chạy**

```mermaid
flowchart TB
  subgraph PX["proxy"]
    P1["Caddy"]
  end
  subgraph AP["api"]
    A1["Uvicorn chạy FastAPI"]
    A2["psim mcp"]
  end
  subgraph WK["worker"]
    W1["Tiến trình worker của Procrastinate"]
    W2["tshark"]
    W3["sharkd"]
    W4["nas-decipher"]
    W1 -.-> W2
    W1 -.-> W3
    W1 -.-> W4
  end
  subgraph DBC["postgres"]
    D1["PostgreSQL"]
  end
  subgraph KC["keycloak"]
    K1["Keycloak"]
  end
  P1 --> A1
  A1 --> D1
  W1 --> D1
  A1 --> K1
  SSH["AI client qua SSH hoặc docker exec"] -.-> A2
  A2 --> D1
```

Theo Hình B4-3, mọi công cụ giải mã chạy trong container `worker`. Tiến trình `psim mcp` chạy trong container `api`, là container không có Wireshark, không đọc được Trace Vault và không mở được key; mục E.7.1 nêu lý do. Container `api` không có Wireshark và không gắn Trace Vault ở chế độ ghi tuỳ ý: nó chỉ ghi file tải lên vào một thư mục chờ. Nhờ vậy một lỗi trong API không chạm được vào trace đã lưu.

Bảng B4-4 nêu quyền truy cập của từng container vào các kho. Cách đọc: "đọc", "ghi" hoặc "không".

**Bảng B4-4 – Quyền của container trên các kho dữ liệu**

| Container | Trace Vault | Key Store | Evidence Store | Static publish root | PostgreSQL |
|---|---|---|---|---|---|
| proxy | Không | Không | Không | Đọc | Không |
| api | Ghi vào thư mục chờ | Ghi key mới, không đọc lại | Đọc | Đọc | Đọc và ghi |
| worker | Đọc và ghi | Đọc | Đọc và ghi | Ghi | Đọc và ghi |
| capture-agent | Ghi vào thư mục chờ | Không | Không | Không | Không |

Theo Bảng B4-4, chỉ `worker` đọc được Key Store. Container `api` nhận key từ Trace Custodian, mã hoá rồi ghi, nhưng không có quyền đọc lại. Chương G.1 mô tả cơ chế mã hoá.

### B.4.5 Xử lý lỗi, idempotency và logging

Pipeline chạy lâu và gọi nhiều công cụ ngoài, nên lỗi là chuyện thường. Mục này nêu ba quy ước để lỗi không làm hỏng dữ liệu.

**Phân loại lỗi.** Bảng B4-5 chia lỗi thành bốn loại. Cách đọc: cột "Xử lý" là hành động của job handler.

**Bảng B4-5 – Phân loại lỗi của pipeline**

| Loại | Ví dụ | Xử lý |
|---|---|---|
| Lỗi đầu vào | File không phải PCAP; key sai định dạng | Dừng job; báo người dùng; không thử lại |
| Lỗi tạm thời | Hết dung lượng tạm; database mất kết nối | Thử lại có giãn cách, tối đa ba lần |
| Lỗi của công cụ | tshark thoát với mã lỗi; sharkd không trả lời | Ghi stderr vào kết quả job; thử lại một lần; rồi dừng |
| Lỗi dữ liệu cục bộ | Một frame hỏng; một message không giải mã được | Không dừng job; đánh dấu record đó và đi tiếp |

Theo Bảng B4-5, lỗi của một frame không bao giờ làm hỏng cả trace. Trace thật luôn có vài frame hỏng, và kết quả của phần còn lại vẫn có giá trị.

**Worker dừng giữa chừng.** Bảng B4-5 không gồm trường hợp tiến trình `worker` chết khi đang chạy một job. Mỗi phút, worker tìm các job của worker đã mất dấu nhịp và chạy lại từ đầu; làm vậy an toàn nhờ quy tắc idempotency dưới đây. Sau ba lần như thế, job dừng với mã lỗi `worker.stopped`, vì nhiều khả năng chính job làm worker chết. Các job S1 dùng chung một khoá và chạy lần lượt, vì lúc xếp job chưa có `trace_id` để khoá riêng từng trace. Hai điều này được chốt ở ADR-PSIM-009, điểm H-4 và H-6.

**Idempotency.** Mỗi stage nhận một khoá sinh từ đầu vào, theo Bảng C1-1: S3 và S4 dùng `manifest_id`, S5 dùng `correlation_rev`, S6 dùng `detection_rev`. Ba mã đó là hash của chính các đầu vào, theo mục B.5.6, nên cùng đầu vào thì cùng khoá. Kết quả được ghi vào một thư mục tạm, rồi đổi tên thành thư mục đích trong một thao tác. Chạy lại một stage với cùng khoá thì hoặc thấy kết quả đã có và bỏ qua, hoặc ghi lại đúng kết quả đó. Đây là cách hệ thống đạt yêu cầu QR-03.

Một stage ghi nhiều kết quả thì ghi file báo cáo của nó sau cùng. S3 ghi `decipher-report.json`, và S4 ghi `decode-report.json`. Có file đó nghĩa là stage đã xong; không có thì lần chạy sau làm lại stage từ đầu. Quy tắc này được chốt ở ADR-PSIM-004, điểm F-3.

**Logging.** Log ở dạng JSON, mỗi dòng một sự kiện, với các trường cố định: thời gian, mức, context, stage, `trace_id` rút gọn, `job_id` và thông điệp. Hai quy tắc không có ngoại lệ:

- Log không bao giờ chứa giá trị của key.
- Log không chứa định danh thuê bao. Khi cần chỉ tới một UE, log dùng `ue_id`.

Tóm lại, mã nguồn gồm chín context, hai mươi mốt outbound port và bốn inbound adapter, đặt trong một monorepo với quy tắc phụ thuộc một chiều. Band C đi vào từng context của evidence plane, bắt đầu bằng khung pipeline ở chương C.1.
