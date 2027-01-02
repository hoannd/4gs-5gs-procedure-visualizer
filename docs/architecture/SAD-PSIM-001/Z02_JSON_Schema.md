# Giải pháp kiến trúc chi tiết — JSON Schema

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — JSON Schema |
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
| Part | 47 of 50 |
| Sections In This Part | §Z.2.1 đến §Z.2.11 |
| Depends On | B07 |
| Creation Order | 20 of 50 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của part | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Lược đồ manifest mới; thêm §Z.2.7 đến §Z.2.11 với bảy lược đồ và 29 phép thử; lược đồ nằm ở `schemas/` | D-1; D-2: K-01, K-03, K-05 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản khi phê duyệt; nội dung part này không đổi | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | QD-1 đến QD-13 | Platform Architect (Hoan) |
| 1.2 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.3 | 2026-12-28 | Author Agent (Claude) | Step của Z.2.1 không nhận trường lạ, thêm `carries_over`; `pack_yaml` và `interfaces_yaml` ở Z.2.10; mục Z.2.12 với hai lược đồ thêm | ADR-PSIM-005 | Platform Architect (Hoan) |
| 1.4 | 2026-12-28 | Author Agent (Claude) | Định nghĩa `decipher_report` ở mục Z.2.8 | ADR-PSIM-004 | Platform Architect (Hoan) |
| 1.5 | 2026-12-28 | Author Agent (Claude) | Mục Z.2.10: hợp đồng của `probe.yaml` | ADR-PSIM-007 | Platform Architect (Hoan) |
| 1.6 | 2026-12-28 | Author Agent (Claude) | Bảng Z2-1 và Bảng Z2-9: định nghĩa `current_json` của file `current.json` | ADR-PSIM-006 | Platform Architect (Hoan) |
| 1.7 | 2026-12-28 | Author Agent (Claude) | Ba mã băm của ví dụ được tính lại theo mục C.1.4 | ADR-PSIM-002 | Platform Architect (Hoan) |
| 1.8 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-009 | Platform Architect (Hoan) |
| 1.9 | 2026-12-28 | Author Agent (Claude) | Mục Z.2.10: hợp đồng của `dissection.yaml` | ADR-PSIM-010 | Platform Architect (Hoan) |
| 1.10 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-003 | Platform Architect (Hoan) |
| 1.11 | 2026-12-28 | Author Agent (Claude) | Mục Z.2.3: `parent_frame` và `body_sub`; mục Z.2.7: các trường mới của file adapter, bỏ `json_paths`; Bảng Z2-5 | ADR-PSIM-012 | Platform Architect (Hoan) |
| 1.12 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-008 | Platform Architect (Hoan) |
| 1.13 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013, T-1 | Platform Architect (Hoan) |
| 1.14 | 2026-12-28 | Author Agent (Claude) | `attrs.ie_type` trong lược đồ Spec Entry và Bảng Z2-3 | ADR-PSIM-013 | Platform Architect (Hoan) |
| 1.15 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-014 | Platform Architect (Hoan) |
| 1.16 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-015 | Platform Architect (Hoan) |
| 1.17 | 2026-12-29 | Author Agent (Claude) | Mục Z.2.4: cấm `reason` rỗng ở NO_PACKET và CIPHERED; ba phép thử mới ở Bảng Z2-4 | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.18 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Cổng G0 | Platform Architect (Hoan) |
| 1.19 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | K-07, K-09, K-10 | Platform Architect (Hoan) |
| 1.20 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-016, 017, 019, 020, 024, 025 | Platform Architect (Hoan) |
| 1.21 | 2026-12-30 | Author Agent (Claude) | Lược đồ adapter, luật liên kết, báo cáo và signature theo các ADR; dòng "File ghi đè" ở Bảng Z2-1; sáu dòng mới ở Bảng Z2-5 | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | `cipher_reason`, `multi_ue`, hai số đếm của `correlation.json`; `inside` và `interface` của signature | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | Mục Z.2.8: `interface` và `activity` trong `tls` của hai báo cáo | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Lược đồ có `through` và `passes`; ví dụ `4g/detach` theo signature đang dùng | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | `signature` tuỳ chọn; ví dụ của `spec_ie` theo cấp; dòng "Luật ghép IE" ở Bảng Z2-1; `note`, `fragments` và `bodies` của Message Detail | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | `wireshark` và `hidden_connections` ở Z.2.4; `records` và `size` của `activity` ở Z.2.8; các trường mới của `topology_yaml` ở Z.2.10 | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | `branches` và `planned` của `story_yaml` ở Z.2.10; `states_between` ở Z.2.12 | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## Z.2 JSON Schema

Phụ lục này nêu mười sáu lược đồ chính thức: sáu lược đồ của bản 0.1, bảy lược đồ thêm ở bản 0.2, hai lược đồ thêm ở bản 1.3, và một lược đồ thêm ở bản 1.21. Chúng phủ dữ liệu mà các thành phần trao đổi với nhau, và các file YAML do người soạn. Các chương trước mô tả từng loại bằng bảng và ví dụ; phụ lục này là bản mà máy kiểm được. Khi một bảng ở chương khác và lược đồ ở đây khác nhau, lược đồ ở đây đúng, và bảng cần được sửa.

Phụ lục phục vụ ba nhóm. Người viết backend viết model Pydantic theo các lược đồ này. File trong `schemas/` được xuất từ model, theo điểm I-4 đã chốt ở D-1, và CI kiểm rằng file xuất ra nhận và từ chối đúng các ví dụ của Bảng Z2-4 và Bảng Z2-8. Người viết frontend dùng nó để sinh kiểu TypeScript. Content Author gặp nó gián tiếp, qua thông báo lỗi của lệnh `psim scenario validate`.

Bản 0.2 mở rộng phụ lục theo quyết định AD-22; hướng này **Anh đã chốt** ở D-2, còn nội dung của từng lược đồ là **Đề xuất — chờ duyệt**. Lý do: Content Author viết signature, lifeline, topology, story và trạng thái bằng tay, mà bản 0.1 chưa có lược đồ cho các file đó. Hai ví dụ trong cùng tài liệu vì vậy đã viết `start` của signature theo hai cách. Bốn loại file còn lại chưa có ví dụ nên chưa có lược đồ: `pack.yaml` của pack lõi, danh mục riêng tư, luật suy ra giao diện và file khai nguồn của Spec Catalog. Mỗi file được viết lược đồ ở work package đầu tiên dùng nó.

Về phương pháp: các lược đồ dưới đây không chỉ được viết ra. Chúng đã được **Đã kiểm** trong môi trường soạn thảo bằng thư viện `jsonschema` của Python, theo chuẩn JSON Schema bản 2020-12. Mỗi lược đồ được thử với ít nhất một ví dụ hợp lệ, và các quy tắc quan trọng được thử với ví dụ sai. Bảng Z2-4 và Bảng Z2-8 ghi kết quả.

Về cách trình bày: lược đồ được in ở dạng YAML, vì YAML ngắn và dễ đọc hơn JSON cho cùng nội dung. File trong repo, ở `schemas/`, là JSON tương đương; vị trí này theo điểm I-3 của IMP-PSIM-001, **Anh đã chốt** ở D-1. Tên miền `psim.example` trong `$id` là tên giữ chỗ.

**Bản YAML.** Mọi file YAML của dự án được đọc theo YAML 1.2. **Đã kiểm** bằng Python: thư viện PyYAML theo bản 1.1, nên nó đọc khoá `on` thành `True` và khoá `no` thành `False`; nội dung dùng cả hai khoá này. Thư viện `ruamel.yaml` đọc theo bản 1.2 và giữ chúng là chuỗi. Bảng B6-2 vì vậy ghi `ruamel.yaml`. Một điểm nữa thuộc về người viết: số clause như `5.3` là một số thực trong mọi bản YAML, nên phải đặt trong dấu nháy; lược đồ bắt lỗi này, vì nó đòi kiểu chuỗi.

Bảng Z2-1 liệt kê mười sáu lược đồ. Cách đọc: cột "Viết bởi" và "Đọc bởi" cho biết lược đồ là hợp đồng giữa ai với ai.

**Bảng Z2-1 – Mười sáu lược đồ và vai trò của chúng**

| Mục | Lược đồ | File được kiểm | Viết bởi | Đọc bởi |
|---|---|---|---|---|
| Z.2.1 | Scenario | File biến thể trong Scenario Pack | Content Author | Lệnh build; frontend, sau khi build |
| Z.2.2 | Decode Manifest | `manifest.json` | Lệnh giải mã, ở đầu stage S3 | Stage S3, S4 và S8; Studio; Reviewer |
| Z.2.3 | Message Record | Một dòng của Message Index | Stage S4 | Stage S5, S6, S7; Studio; MCP server |
| Z.2.4 | Binding và Evidence Pack | `pack.json`, `bindings.json`, `annotations.json`, `evidence/index.json` | Stage S7 và S9 | Frontend |
| Z.2.5 | Message Detail | `messages/<frame>.<sub>.json` | Stage S8 | Popup |
| Z.2.6 | Spec Entry | `spec/<spec_key>.json` | Pipeline sinh của chương D.5 | Tab Spec của popup |
| Z.2.7 | Topology Map | Topology Map của trace, và `topology.json` | Stage S2 gợi ý; Trace Custodian sửa | Stage S4 |
| Z.2.7 | Protocol adapter | `content/adapters/*.yaml` | Người viết adapter | Stage S4 |
| Z.2.7 | Luật liên kết | `content/adapters/correlation/*.yaml` | Người viết adapter | Stage S5 |
| Z.2.8 | Bản ghi của các lần chạy | `decipher-report.json`, `decode-report.json`, `run.json`, `correlation.json`, `detection.json` | Stage S2 đến S6 | Studio; Reviewer |
| Z.2.9 | Signature | `content/signatures/**/*.yaml` | Content Author | Stage S6; lệnh build |
| Z.2.9 | Failure signature | `content/signatures/**/*.failures.yaml` | Content Author | Stage S6 |
| Z.2.10 | File dùng chung của nội dung | `lifelines.yaml`, `topology-4g.yaml`, `topology-5g.yaml`, `story.yaml`, `states.yaml`, `verification.yaml`, `pack.yaml`, `interfaces.yaml` | Content Author; lệnh `psim scenario verify` với `verification.yaml` | Lệnh build; CI |
| Z.2.12 | Nguồn spec | `content/spec-catalog/sources.yaml` | Content Author | `make spec-check`; lệnh build |
| Z.2.12 | Nội dung đã build | `scenario/<content_rev>/`, `spec/<content_rev>/index.json`, và `current.json` | Lệnh build; bước xuất bản với `current.json` | Frontend |
| Z.2.12 | File ghi đè | `content/spec-catalog/overrides/*.yaml` | Content Author | Lệnh build |
| D.5.7 | Luật ghép IE | `content/spec-catalog/match-rules.yaml` | Content Author | S8 |

Theo Bảng Z2-1, mỗi file có đúng một bên viết. Đây là hệ quả của việc pipeline chia thành stage có hợp đồng, ở Bảng C1-1. Từ dòng Topology Map đến dòng Z.2.10 là phần thêm ở bản 0.2: ba loại file cấu hình của pipeline, bốn bản ghi do máy viết, và các file do Content Author viết. Hai dòng đầu của Z.2.12 được thêm ở bản 1.3; dòng "File ghi đè" được thêm ở bản 1.21, theo ADR-PSIM-038. Dòng "Luật ghép IE" được thêm ở bản 1.26, theo ADR-PSIM-081. File này chưa có lược đồ ở phụ lục: model trong mã kiểm nó khi S8 đọc.

Hình Z2-1 vẽ cách các loại dữ liệu trỏ tới nhau. Cách đọc: mũi tên đi từ dữ liệu chứa tham chiếu tới dữ liệu được tham chiếu; nhãn là trường mang tham chiếu.

**Hình Z2-1 – Tham chiếu giữa các loại dữ liệu**

```mermaid
flowchart LR
  SC["Scenario<br/>biến thể, màn hình, bước"]
  SE["Spec Entry"]
  DM["Decode Manifest"]
  MR["Message Record"]
  BD["bindings.json"]
  PK["pack.json"]
  MD["Message Detail"]
  IX["evidence/index.json"]
  SC -->|"spec"| SE
  BD -->|"step"| SC
  BD -->|"message_keys"| MD
  MD -->|"spec_ie"| SE
  MD -.->|"cùng message key"| MR
  PK -->|"manifest_id"| DM
  PK -->|"content_rev"| SC
  IX -->|"pack_id"| PK
  PK -->|"instance_id"| DE["detection.json<br/>Procedure Instance"]
  DE -->|"correlation_rev"| CO["correlation.json<br/>UE Context"]
  CO -->|"manifest_id"| DM
  DR["decode-report.json"] -->|"manifest_id"| DM
  DM -->|"topology_rev"| TM["Topology Map"]
  DM -->|"adapter_rev"| AD["Adapter"]
  CO -->|"link_rules_rev"| LR["Luật liên kết"]
  DE -->|"signature_rev"| SG["Signature"]
  SC -->|"signature"| SG
```

Theo Hình Z2-1, `bindings.json` là điểm nối giữa nội dung và bằng chứng, đúng như Hình B5-1. Message Record không nằm trong Evidence Pack; đường nét đứt cho biết Message Detail và Message Record chỉ chung nhau message key. Nửa dưới của hình là chuỗi mã băm của Hình B5-3, nhìn từ phía dữ liệu: đi ngược từ một `instance_id` luôn tới đúng một Decode Manifest.

Mọi file do máy viết, và Topology Map, có trường `schema_version`. `sources.yaml` và Spec Entry cũng có trường này. Các file nội dung khác do người viết thì không: phiên bản lược đồ của chúng được ghi một lần trong `pack.yaml` của pack lõi. Quy tắc tiến hoá theo mục B.7.1: trong một phiên bản, chỉ được thêm trường tuỳ chọn.

### Z.2.1 Scenario

Lược đồ này kiểm một file biến thể, như ví dụ ở mục D.1.8. Nó là lớp kiểm đầu tiên trong bốn lớp của Bảng D1-8.

```yaml
$schema: https://json-schema.org/draft/2020-12/schema
$id: https://psim.example/schemas/scenario-variant-1.json
title: Scenario variant
type: object
required: [variant, title, summary, scope, spec_refs, before, after, screens]
additionalProperties: false
properties:
  variant: {type: string, pattern: "^(4g|5g)/([1-9]|1[01])[a-d]$"}
  title: {$ref: "#/$defs/text"}
  summary: {$ref: "#/$defs/text"}
  scope: {enum: [P1, P2, P3]}
  spec_refs: {type: array, minItems: 1, items: {$ref: "#/$defs/spec_ref"}}
  sources:
    type: array
    items: {type: object, required: [kind, ref], additionalProperties: false,
            properties: {kind: {type: string}, ref: {type: string}}}
  signature: {type: string}
  counterpart: {type: string}
  before: {$ref: "#/$defs/ue_state"}
  after: {$ref: "#/$defs/ue_state"}
  tunnels:
    type: object
    additionalProperties: false
    properties:
      before: {$ref: "#/$defs/tunnel_state"}
      after: {$ref: "#/$defs/tunnel_state"}
  screens: {type: array, minItems: 1, items: {$ref: "#/$defs/screen"}}
$defs:
  text:
    oneOf:
      - {type: string, minLength: 1}
      - {type: object, required: [vi], additionalProperties: {type: string}}
  spec_ref:
    type: object
    required: [doc, clause]
    additionalProperties: false
    properties:
      doc: {type: string, pattern: "^TS [0-9]{2}\\.[0-9]{3}$"}
      clause: {type: string}
      step: {type: [integer, string]}
      title: {type: string}
      release: {type: string}
  ue_state:
    type: object
    minProperties: 1
    additionalProperties: false
    properties:
      emm: {enum: [EMM-DEREGISTERED, EMM-REGISTERED]}
      ecm: {enum: [ECM-IDLE, ECM-CONNECTED]}
      rm: {enum: [RM-DEREGISTERED, RM-REGISTERED]}
      cm: {enum: [CM-IDLE, CM-CONNECTED]}
      rrc: {enum: [RRC-IDLE, RRC-CONNECTED, RRC_IDLE, RRC_INACTIVE, RRC_CONNECTED]}
  tunnel_state:
    type: object
    additionalProperties: {enum: [none, established, released, buffering]}
  screen:
    type: object
    required: [key, title, lifelines, steps]
    additionalProperties: false
    properties:
      key: {type: string, pattern: "^[a-z][a-z0-9_]*$"}
      title: {$ref: "#/$defs/text"}
      lifelines:
        type: array
        minItems: 2
        items:
          oneOf:
            - {type: string}
            - {type: object, required: [key], additionalProperties: false,
               properties: {key: {type: string}, collapsed: {type: boolean}}}
      phases:
        type: array
        items:
          type: object
          required: [key, title, from, to]
          additionalProperties: false
          properties:
            key: {type: string}
            title: {$ref: "#/$defs/text"}
            from: {$ref: "#/$defs/step_id"}
            to: {$ref: "#/$defs/step_id"}
      steps: {type: array, minItems: 1, items: {$ref: "#/$defs/step"}}
  step_id: {type: string, pattern: "^s[0-9]+[a-z]?$"}
  step:
    type: object
    required: [id, kind, label]
    unevaluatedProperties: false
    properties:
      id: {$ref: "#/$defs/step_id"}
      kind: {enum: [message, action, timer, state, note, tunnel]}
      label: {$ref: "#/$defs/text"}
      text: {$ref: "#/$defs/text"}
      spec_ref: {$ref: "#/$defs/spec_ref"}
      counterpart: {type: string}
      same_as: {type: string}
    allOf:
      - if: {properties: {kind: {const: message}}}
        then:
          required: [from, to, interface, spec_ref]
          properties:
            from: {type: string}
            to: {type: string}
            interface: {type: string}
            match: {$ref: "#/$defs/match"}
            spec: {type: string}
            key_ies: {type: array, items: {$ref: "#/$defs/key_ie"}}
            optional: {type: boolean, default: false}
            observable: {type: boolean, default: true}
            through: {type: string}
      - if: {properties: {kind: {const: message}, observable: {const: false}}, required: [observable]}
        then: {not: {required: [match]}}
        else:
          if: {properties: {kind: {const: message}}}
          then: {required: [match, spec]}
      - if: {properties: {kind: {enum: [action, state, timer]}}}
        then: {required: [at], properties: {at: {type: string}}}
      - if: {properties: {kind: {const: state}}}
        then: {required: [set], properties: {set: {$ref: "#/$defs/ue_state"}}}
      - if: {properties: {kind: {const: timer}}}
        then:
          required: [timer, event]
          properties:
            timer: {type: string}
            event: {enum: [start, stop, expire]}
            carries_over: {type: boolean, default: false}
      - if: {properties: {kind: {const: note}}}
        then: {required: [over, text], properties: {over: {type: array, items: {type: string}}}}
      - if: {properties: {kind: {const: tunnel}}}
        then:
          required: [between, name, event]
          properties:
            between: {type: array, minItems: 2, maxItems: 2, items: {type: string}}
            name: {type: string}
            event: {enum: [established, modified, released, buffering]}
  match:
    type: object
    additionalProperties: false
    oneOf:
      - required: [msg_type]
      - required: [any]
    properties:
      msg_type: {type: string, pattern: "^[a-z0-9-]+\\.[A-Za-z0-9_.]+$"}
      where: {type: object, additionalProperties: {type: string}}
      any: {type: array, minItems: 2, items: {$ref: "#/$defs/match"}}
      multi: {type: boolean}
      via: {type: array, items: {type: string}}
  key_ie:
    type: object
    required: [ie]
    additionalProperties: false
    properties:
      ie: {type: string}
      expect: {type: string}
      why: {$ref: "#/$defs/text"}
```

Bốn điểm của lược đồ cần giải thích. Thứ nhất, khối `allOf` trong `step` làm cho các trường bắt buộc phụ thuộc vào `kind`: một step loại `timer` phải có `at`, `timer` và `event`; một step loại `tunnel` phải có `between`, `name` và `event`. Thứ hai, quy tắc về `observable` được diễn đạt trực tiếp: một message có `observable` là `false` không được có `match`; mọi message khác phải có `match` và `spec`. Thứ ba, `text` nhận một chuỗi hoặc một bảng theo mã ngôn ngữ, trong đó `vi` là bắt buộc. Thứ tư, `unevaluatedProperties` làm cho một step từ chối mọi trường không thuộc `kind` của nó; `additionalProperties` không dùng được ở đây, vì nó không thấy các trường khai trong `allOf`.

Trường `signature` chỉ được vắng khi không bước nào của biến thể quan sát được, như hai biến thể 7a. Lệnh build báo lỗi khi biến thể có bước quan sát được mà thiếu trường này.

Lược đồ không diễn đạt được mọi quy tắc. Các quy tắc về tham chiếu, ngữ nghĩa và tính ổn định ở Bảng D1-8 cần biết nội dung của các file khác; chúng được kiểm bằng mã. Ví dụ: lược đồ chỉ kiểm `from` là một chuỗi; việc chuỗi đó có trong danh sách lifeline của màn hình là việc của lớp kiểm thứ hai.

File mà lệnh build ghi ra có cùng cấu trúc, với ba khác biệt: các trường `text` đã được chuyển hết sang dạng bảng theo ngôn ngữ; mỗi lifeline là một đối tượng đầy đủ với nhãn, loại và nhóm; và có thêm `content_rev` ở gốc.

### Z.2.2 Decode Manifest

Lược đồ này kiểm bản ghi công thức giải mã, đã mô tả ở mục C.1.4. Từ bản 0.2, file chỉ chứa đầu vào, theo AD-20; phần kết quả chuyển sang Decode Report ở mục Z.2.8. Ví dụ ở mục C.1.4 khớp với lược đồ này.

```yaml
$schema: https://json-schema.org/draft/2020-12/schema
$id: https://psim.example/schemas/decode-manifest-1.json
title: Decode Manifest
type: object
required: [schema_version, manifest_id, inputs]
additionalProperties: false
properties:
  schema_version: {const: 1}
  manifest_id: {type: string, pattern: "^mf-[0-9a-f]{12}$"}
  inputs:
    type: object
    required: [trace_id, trace_class, tools, profile, user_plane_filter, keys, nas_declared, adapter_rev, topology_rev]
    additionalProperties: false
    properties:
      trace_id: {type: string, pattern: "^sha256:[0-9a-f]{64}$"}
      trace_class: {enum: [real, lab]}
      tools:
        type: object
        required: [wireshark, nas_decipher, engine_rev]
        additionalProperties: false
        properties:
          wireshark:
            type: object
            required: [version, source_sha256]
            additionalProperties: false
            properties: {version: {type: string}, source_sha256: {type: string, pattern: "^[0-9a-f]{64}$"}}
          nas_decipher:
            type: object
            required: [version, pycrate, cryptomobile]
            additionalProperties: false
            properties: {version: {type: string}, pycrate: {type: string}, cryptomobile: {type: string}}
          engine_rev: {type: integer, minimum: 1}
      profile:
        type: object
        required: [hash, preferences, decode_as]
        additionalProperties: false
        properties:
          hash: {type: string, pattern: "^sha256:[0-9a-f]{64}$"}
          preferences: {type: object, additionalProperties: {type: string}}
          decode_as: {type: array, items: {type: string}}
      user_plane_filter: {type: string}
      keys:
        type: array
        items:
          type: object
          required: [key_id, kind, scope]
          additionalProperties: false
          properties:
            key_id: {type: string, pattern: "^k-[0-9]+$"}
            kind: {enum: [sim, kasme, kamf, knas, tls_keylog, ikev2, esp]}
            scope: {type: object}
      nas_declared:
        type: array
        items:
          type: object
          required: [context, ciphering]
          additionalProperties: false
          properties: {context: {type: string}, ciphering: {type: string}, integrity: {type: string}}
      adapter_rev: {$ref: "#/$defs/rev"}
      topology_rev: {$ref: "#/$defs/rev"}
$defs:
  rev: {type: string, pattern: "^[0-9a-f]{12}$"}
```

Trường `keys` chỉ có `key_id`, loại và phạm vi. Lược đồ đặt `additionalProperties` là `false` cho từng mục của `keys`; một trường mang giá trị key sẽ làm file không hợp lệ. Đây là một lớp bảo vệ nữa cho quy tắc ở mục C.3.9.

Cùng cách đó giữ cho manifest không chứa kết quả. Ở gốc và ở `inputs`, lược đồ không nhận trường lạ; một `created_at` hay một số đếm message lọt vào file sẽ bị từ chối. Trường `engine_rev` là số nguyên của mã S2 đến S4, theo mục B.5.6. Trường `nas_declared` thường rỗng; nó chỉ có nội dung khi Trace Custodian khai thuật toán bằng tay, theo mục C.3.2.

Lược đồ không kiểm được rằng `manifest_id` đúng là hash của `inputs`. Việc đó do mã kiểm, mỗi lần đọc file.

### Z.2.3 Message Record

Lược đồ này mô tả một dòng của Message Index, theo Bảng C5-1. Message Index được lưu ở Parquet, không ở JSON. Lược đồ dưới đây là dạng JSON của một dòng, dùng khi bản ghi đi qua API hoặc qua MCP server; kiểu cột của Parquet được sinh từ cùng định nghĩa.

```yaml
$schema: https://json-schema.org/draft/2020-12/schema
$id: https://psim.example/schemas/message-record-1.json
title: Message Record
type: object
required: [frame, sub, ts, transport, protocol, msg_type, kind, cipher_state, decode_quality]
additionalProperties: false
properties:
  frame: {type: integer, minimum: 1}
  sub: {type: integer, minimum: 0}
  parent_frame: {type: integer, minimum: 1}
  parent_sub: {type: [integer, "null"], minimum: 0}
  ts: {type: integer, description: Nano giây từ epoch}
  capture_point: {type: integer, minimum: 0}
  src_ip: {type: [string, "null"]}
  dst_ip: {type: [string, "null"]}
  src_port: {type: [integer, "null"]}
  dst_port: {type: [integer, "null"]}
  transport: {enum: [sctp, udp, tcp, none]}
  conn_id: {type: [string, "null"]}
  src_node: {type: [string, "null"]}
  dst_node: {type: [string, "null"]}
  interface: {type: [string, "null"]}
  protocol: {type: string}
  msg_type: {type: string}
  msg_name: {type: string}
  msg_code: {type: [string, "null"]}
  kind: {enum: [request, response, reject, indication]}
  ids:
    type: array
    items:
      type: object
      required: [kind, value]
      additionalProperties: false
      properties:
        kind: {type: string}
        value: {type: string}
        role: {type: [string, "null"]}
        scope: {type: [string, "null"]}
  txn: {type: [string, "null"]}
  cause: {type: [string, "null"]}
  cause_class: {enum: [accept, reject, null]}
  attrs: {type: object, additionalProperties: {type: string}}
  cipher_state: {enum: [plain, deciphered, ciphered]}
  cipher_reason: {enum: [nas_no_key, nas_no_context, nas_fragmented, nas_partly_ciphered]}
  decode_quality: {enum: [full, partial]}
  flags:
    type: array
    uniqueItems: true
    items: {enum: [malformed, truncated, unreassembled, retrans, hpack_missing, multi_ue, unknown_ie]}
  dup_of: {type: [string, "null"], pattern: "^[0-9]+\\.[0-9]+$"}
  retrans_of: {type: [string, "null"], pattern: "^[0-9]+\\.[0-9]+$"}
  body_frame: {type: [integer, "null"]}
  body_sub: {type: integer, minimum: 0}
  len: {type: integer, minimum: 0}
```

Ví dụ dưới đây là bản ghi của message ở bước s2 của biến thể 4g/3a. Địa chỉ và thời điểm là giá trị minh hoạ.

```json
{
  "frame": 1532,
  "sub": 0,
  "parent_sub": null,
  "ts": 1796117400123456000,
  "capture_point": 0,
  "src_ip": "10.20.0.11",
  "dst_ip": "10.10.1.5",
  "src_port": 36412,
  "dst_port": 36412,
  "transport": "sctp",
  "conn_id": "sctp:10.10.1.5:36412-10.20.0.11:36412",
  "src_node": "eNB-A",
  "dst_node": "MME-1",
  "interface": "S1-MME",
  "protocol": "s1ap",
  "msg_type": "s1ap.UEContextReleaseRequest",
  "msg_name": "UE Context Release Request",
  "msg_code": "18,0",
  "kind": "indication",
  "ids": [
    {"kind": "mme_ue_s1ap_id", "value": "11", "role": null, "scope": "MME-1"},
    {"kind": "enb_ue_s1ap_id", "value": "100", "role": null, "scope": "eNB-A"}
  ],
  "txn": null,
  "cause": "radioNetwork:user-inactivity",
  "cause_class": null,
  "attrs": {},
  "cipher_state": "plain",
  "decode_quality": "full",
  "flags": [],
  "dup_of": null,
  "retrans_of": null,
  "body_frame": null,
  "len": 38
}
```

Trong ví dụ, `kind` là `indication`, vì UE Context Release Request không có message trả lời trực tiếp. `cause_class` rỗng, vì cause ở đây là lý do của một yêu cầu, không phải kết quả của một giao dịch. Trường `body_frame` chỉ có giá trị với message của SBI, theo mục C.3.7.

Hai trường `parent_frame` và `body_sub` là tuỳ chọn, và ví dụ không có chúng. `parent_frame` chỉ có mặt khi message chứa bản ghi nằm ở frame khác. `body_sub` chỉ có mặt cùng `body_frame`, và cho biết PDU nào của frame đó có body. Trường `cipher_reason` cũng tuỳ chọn, và chỉ có khi `cipher_state` là `ciphered`.

Trường `flags` nhận một tập giá trị đóng. Giá trị `multi_ue` đánh dấu message nói về nhiều UE, theo dòng cuối của Bảng C6-4. Giá trị `unknown_ie` đánh dấu message có IE mà dissector không đọc được tên, theo Bảng C4-7. Giá trị `unreassembled` đánh dấu message mà phần cuối không có trong trace.

### Z.2.4 Binding và Evidence Pack

Một Evidence Pack gồm nhiều file, theo Bảng C8-6. Lược đồ dưới đây gom định nghĩa của bốn file JSON vào một chỗ, vì chúng dùng chung các kiểu nhỏ như message key và tham chiếu tới bước. File `deviation.json` có lược đồ riêng ở mục C.11.5.

```yaml
$schema: https://json-schema.org/draft/2020-12/schema
$id: https://psim.example/schemas/evidence-pack-1.json
title: Evidence Pack
description: Bốn file của một pack và file chỉ mục, mỗi file một định nghĩa trong $defs.
$defs:
  message_key: {type: string, pattern: "^[0-9]+\\.[0-9]+$"}
  step_ref: {type: string, pattern: "^(4g|5g)/[0-9]+[a-d]/[a-z][a-z0-9_]*/s[0-9]+[a-z]?$"}
  pack_json:
    type: object
    required: [schema_version, pack_id, variant, instance_id, outcome, content_rev, manifest_id,
               trace_id12, privacy_profile, status, prepared_by, approved_by, approved_at, counts, files]
    additionalProperties: false
    properties:
      schema_version: {const: 1}
      pack_id: {type: string, pattern: "^ep-[0-9a-f]{12}-[0-9]+$"}
      variant: {type: string}
      instance_id: {type: string, pattern: "^pi-[0-9a-f]{12}-m?[0-9]+$"}
      outcome: {type: string, pattern: "^(success|failure|late|timeout|incomplete)::.+$"}
      content_rev: {type: string}
      manifest_id: {type: string, pattern: "^mf-[0-9a-f]{12}$"}
      wireshark: {type: string}
      trace_id12: {type: string, pattern: "^[0-9a-f]{12}$"}
      trace_class: {enum: [real, lab]}
      privacy_profile: {enum: [raw, pseudonymized]}
      status: {enum: [approved, published, superseded, withdrawn]}
      supersedes: {type: [string, "null"]}
      prepared_by: {type: string}
      approved_by: {type: string}
      approved_at: {type: string, format: date-time}
      counts:
        type: object
        required: [BOUND, BOUND_MULTI, CIPHERED, NO_PACKET]
        additionalProperties: {type: integer, minimum: 0}
      files:
        type: array
        items:
          type: object
          required: [path, sha256]
          additionalProperties: false
          properties: {path: {type: string}, sha256: {type: string, pattern: "^[0-9a-f]{64}$"}}
  bindings_json:
    type: object
    required: [schema_version, pack_id, roles, bindings]
    additionalProperties: false
    properties:
      schema_version: {const: 1}
      pack_id: {type: string}
      roles: {type: object, additionalProperties: {type: string}}
      bindings:
        type: array
        items:
          type: object
          required: [step, state, message_keys, method, confidence]
          additionalProperties: false
          properties:
            step: {$ref: "#/$defs/step_ref"}
            state: {enum: [BOUND, BOUND_MULTI, CIPHERED, NO_PACKET]}
            message_keys: {type: array, items: {$ref: "#/$defs/message_key"}}
            decode_quality: {enum: [full, partial, null]}
            method: {enum: [anchor, typed, typed_first, typed_weak, positional, window, manual, none]}
            confidence: {type: number, minimum: 0, maximum: 1}
            reason: {type: [string, "null"], pattern: "\\S"}
            alternatives: {type: array, items: {$ref: "#/$defs/message_key"}}
            hidden_connections:
              type: array
              minItems: 1
              items:
                type: object
                required: [client, server]
                additionalProperties: false
                properties:
                  client: {type: string}
                  server: {type: string}
                  server_name: {type: string}
                  version: {type: string}
                  records: {type: integer, minimum: 0}
                  size: {type: integer, minimum: 0}
            carried: {type: boolean}
            reviewed_by: {type: [string, "null"]}
          allOf:
            - if: {properties: {state: {const: NO_PACKET}}}
              then: {required: [reason], properties: {message_keys: {maxItems: 0}, reason: {type: string}}}
            - if: {properties: {state: {const: BOUND}}}
              then: {properties: {message_keys: {minItems: 1}}}
            - if: {properties: {state: {const: BOUND_MULTI}}}
              then: {properties: {message_keys: {minItems: 2}}}
            - if: {properties: {state: {const: CIPHERED}}}
              then: {required: [reason], properties: {method: {enum: [positional, window, manual]}, reason: {type: string}}}
  annotations_json:
    type: object
    required: [schema_version, pack_id, annotations]
    additionalProperties: false
    properties:
      schema_version: {const: 1}
      pack_id: {type: string}
      annotations:
        type: array
        items:
          type: object
          required: [target, origin, author, text]
          additionalProperties: false
          properties:
            target: {type: string, pattern: "^(pack|step:.+|message:[0-9]+\\.[0-9]+)$"}
            origin: {enum: [human, ai_draft]}
            author: {type: string}
            accepted_by: {type: [string, "null"]}
            text: {type: string}
          if: {properties: {origin: {const: ai_draft}}}
          then: {required: [accepted_by], properties: {accepted_by: {type: string}}}
  index_json:
    type: object
    required: [schema_version, version, variants]
    additionalProperties: false
    properties:
      schema_version: {const: 1}
      version: {type: integer, minimum: 1}
      variants:
        type: object
        additionalProperties:
          type: object
          required: [default, packs]
          additionalProperties: false
          properties:
            default: {type: [string, "null"]}
            packs:
              type: array
              items:
                type: object
                required: [pack_id, outcome, privacy_profile, content_rev, counts]
                additionalProperties: false
                properties:
                  pack_id: {type: string}
                  outcome: {type: string}
                  privacy_profile: {enum: [raw, pseudonymized]}
                  content_rev: {type: string}
                  status: {enum: [published, superseded]}
                  label: {type: string}
                  counts: {type: object, additionalProperties: {type: integer}}
```

Bốn quy tắc về trạng thái được diễn đạt ngay trong lược đồ, ở khối `allOf` của một binding. Một bước NO_PACKET không có message key và phải có lý do. Một bước BOUND có ít nhất một message key. Một bước BOUND_MULTI có ít nhất hai. Một bước CIPHERED phải có lý do, và `method` của nó chỉ có thể là `positional`, `window` hoặc `manual`. Các quy tắc này lặp lại Bảng B5-4 ở dạng máy kiểm được.

Lý do phải đọc được. Ở hai trạng thái NO_PACKET và CIPHERED, `reason` là một chuỗi có ít nhất một ký tự khác khoảng trắng; lược đồ từ chối `null`, chuỗi rỗng và chuỗi chỉ có khoảng trắng. Ở hai trạng thái BOUND và BOUND_MULTI, bước đã có message, nên `reason` được vắng hoặc là `null`; khi có một chuỗi, chuỗi đó cũng không được rỗng. Mô hình `Binding` của catalog giữ cùng luật, nên một binding thiếu lý do bị chặn ở S7, trước khi đóng pack.

Ví dụ dưới đây là `bindings.json` rút gọn của biến thể 4g/3a, với ba trong sáu bước bind được.

```json
{
  "schema_version": 1,
  "pack_id": "ep-3f9a0c11d2e7-1",
  "roles": {"enb": "eNB-A", "mme": "MME-1", "sgw": "SGW-1"},
  "bindings": [
    {
      "step": "4g/3a/main/s2",
      "state": "BOUND",
      "message_keys": ["1532.0"],
      "decode_quality": "full",
      "method": "anchor",
      "confidence": 1.0,
      "reason": null,
      "reviewed_by": "reviewer02"
    },
    {
      "step": "4g/3a/main/s3",
      "state": "BOUND",
      "message_keys": ["1533.0"],
      "decode_quality": "full",
      "method": "typed",
      "confidence": 0.9,
      "reason": null,
      "reviewed_by": "reviewer02"
    },
    {
      "step": "4g/3a/main/s7",
      "state": "NO_PACKET",
      "message_keys": [],
      "decode_quality": null,
      "method": "none",
      "confidence": 1.0,
      "reason": "not_observable:Uu",
      "reviewed_by": "reviewer02"
    }
  ]
}
```

Trong ví dụ, `roles` nối khoá lifeline với tên node của Topology Map. Bước s7 là message RRC; nó ở trạng thái NO_PACKET với lý do `not_observable:Uu`, và `method` là `none`.

Hai trường của pack được phép vắng, vì pack cũ không có chúng. `wireshark` trong `pack.json` là phiên bản Wireshark đã giải mã trace. `hidden_connections` của một binding nêu mọi kết nối TLS không đọc được mà hợp với bước, khi bước được gán theo khoảng thời gian. `client` và `server` là tên node của Topology Map, không phải địa chỉ.

Về `annotations.json`: lược đồ đòi một chú thích có `origin` là `ai_draft` phải có `accepted_by` là tên một người. Một bản nháp của AI chưa ai chấp nhận vì vậy không thể nằm trong một pack hợp lệ. Đây là cách lược đồ thực thi quy tắc ở mục C.8.4.

Về `evidence/index.json`: trường `version` tăng mỗi lần xuất bản; `current.json` chép lại nó, theo Bảng B7-2. Một biến thể chưa có bằng chứng có `default` rỗng và danh sách `packs` rỗng.

### Z.2.5 Message Detail

Lược đồ này mô tả dữ liệu của popup cho một message: thông tin frame, cây IE, và byte. Nó là kết quả của việc chuẩn hoá câu trả lời của sharkd, theo mục C.4.4.

```yaml
$schema: https://json-schema.org/draft/2020-12/schema
$id: https://psim.example/schemas/message-detail-1.json
title: Message Detail
type: object
required: [schema_version, key, frame, summary, cipher_state, decode_quality, sources, pdu, tree]
additionalProperties: false
properties:
  schema_version: {const: 1}
  key: {type: string, pattern: "^[0-9]+\\.[0-9]+$"}
  parent: {type: [string, "null"]}
  frame:
    type: object
    required: [number, ts, len, cap_len]
    additionalProperties: false
    properties:
      number: {type: integer}
      ts: {type: integer}
      len: {type: integer}
      cap_len: {type: integer}
      capture_point: {type: [string, "null"]}
  summary:
    type: object
    required: [protocol, msg_type, msg_name]
    additionalProperties: false
    properties:
      protocol: {type: string}
      msg_type: {type: string}
      msg_name: {type: string}
      interface: {type: [string, "null"]}
      src_node: {type: [string, "null"]}
      dst_node: {type: [string, "null"]}
      src: {type: [string, "null"]}
      dst: {type: [string, "null"]}
  cipher_state: {enum: [plain, deciphered, ciphered]}
  cipher_note: {type: [string, "null"]}
  decode_quality: {enum: [full, partial]}
  flags: {type: array, items: {type: string}}
  sources:
    type: array
    minItems: 1
    items:
      type: object
      required: [id, name, length, bytes]
      additionalProperties: false
      properties:
        id: {type: integer, minimum: 0}
        name: {type: string}
        kind: {enum: [frame, reassembled, decrypted, deciphered, original]}
        length: {type: integer, minimum: 0}
        bytes: {type: string, contentEncoding: base64}
        note: {type: string}
        fragments:
          type: array
          minItems: 1
          items:
            type: object
            required: [frame, offset, length]
            additionalProperties: false
            properties:
              frame: {type: integer, minimum: 0}
              offset: {type: integer, minimum: 0}
              length: {type: integer, minimum: 0}
              place:
                type: object
                required: [source, offset]
                additionalProperties: false
                properties:
                  source: {type: integer, minimum: 0}
                  offset: {type: integer, minimum: 0}
  pdu:
    type: object
    required: [source, offset, length]
    additionalProperties: false
    properties:
      source: {type: integer}
      offset: {type: integer}
      length: {type: integer}
  carrier: {type: array, items: {$ref: "#/$defs/node"}}
  tree: {type: array, items: {$ref: "#/$defs/node"}}
  bodies:
    type: array
    minItems: 1
    items:
      type: object
      required: [source, offset, length, format]
      additionalProperties: false
      properties:
        source: {type: integer, minimum: 0}
        offset: {type: integer, minimum: 0}
        length: {type: integer, minimum: 0}
        format: {enum: [json]}
  privacy:
    type: object
    required: [profile]
    additionalProperties: false
    properties:
      profile: {enum: [raw, pseudonymized]}
      masked:
        type: array
        items:
          type: object
          required: [source, offset, length]
          properties: {source: {type: integer}, offset: {type: integer}, length: {type: integer}}
$defs:
  node:
    type: object
    required: [label]
    additionalProperties: false
    properties:
      label: {type: string}
      field: {type: [string, "null"]}
      kind: {enum: [proto, field, generated, expert]}
      source: {type: integer, minimum: 0}
      offset: {type: integer, minimum: 0}
      length: {type: integer, minimum: 0}
      quality: {enum: [ok, malformed, unknown, ciphered]}
      spec_ie: {type: [string, "null"]}
      masked: {type: boolean}
      children: {type: array, items: {$ref: "#/$defs/node"}}
```

Bảng Z2-2 nối các trường của một node với nguồn của chúng trong câu trả lời của sharkd, ở Bảng C4-3. Cách đọc: cột giữa là khoá của sharkd; dấu gạch nghĩa là trường do hệ thống thêm.

**Bảng Z2-2 – Trường của node và nguồn từ sharkd**

| Trường của node | Khoá của sharkd | Ghi chú |
|---|---|---|
| `label` | `l` | Giữ nguyên; ở chế độ `pseudonymized`, giá trị định danh trong nhãn được thay |
| `field` | `fn` | Tên field của Wireshark |
| `kind` | `t`, `g` | `proto` khi `t` là `proto`; `generated` khi `g` có mặt; còn lại là `field` |
| `offset`, `length` | `h` | Vị trí trong data source |
| `source` | Chỉ số của data source | 0 là frame |
| `children` | `n` | Đệ quy |
| `quality` | — | Do Detail pass đặt: `malformed`, `unknown` hoặc `ciphered`, theo Bảng C4-7 và Bảng C3-6 |
| `spec_ie` | — | Mã IE trong Spec Entry, theo mục D.5.7 |
| `masked` | — | Node chứa định danh đã được thay, theo chương C.9 |

Theo Bảng Z2-2, ba trường cuối là giá trị mà hệ thống thêm vào so với Wireshark. Chúng là lý do Message Detail có lược đồ riêng thay vì dùng thẳng định dạng của sharkd.

Ví dụ dưới đây là Message Detail rút gọn của cùng message ở bước s2. Byte bị cắt ngắn cho dễ đọc.

```json
{
  "schema_version": 1,
  "key": "1532.0",
  "parent": null,
  "frame": {"number": 1532, "ts": 1796117400123456000, "len": 102, "cap_len": 102, "capture_point": "s1-mme"},
  "summary": {
    "protocol": "s1ap",
    "msg_type": "s1ap.UEContextReleaseRequest",
    "msg_name": "UE Context Release Request",
    "interface": "S1-MME",
    "src_node": "eNB-A",
    "dst_node": "MME-1",
    "src": "10.20.0.11:36412",
    "dst": "10.10.1.5:36412"
  },
  "cipher_state": "plain",
  "cipher_note": null,
  "decode_quality": "full",
  "flags": [],
  "sources": [{"id": 0, "name": "Frame", "kind": "frame", "length": 102, "bytes": "AvwAAAAFAvwAAAAB"}],
  "pdu": {"source": 0, "offset": 62, "length": 38},
  "carrier": [
    {
      "label": "SCTP, DATA chunk, TSN 2001",
      "field": "sctp",
      "kind": "proto",
      "source": 0,
      "offset": 34,
      "length": 28
    }
  ],
  "tree": [
    {
      "label": "S1 Application Protocol",
      "field": "s1ap",
      "kind": "proto",
      "source": 0,
      "offset": 62,
      "length": 38,
      "quality": "ok",
      "children": [
        {
          "label": "procedureCode: id-UEContextReleaseRequest (18)",
          "field": "s1ap.procedureCode",
          "kind": "field",
          "source": 0,
          "offset": 63,
          "length": 1,
          "quality": "ok"
        },
        {
          "label": "MME-UE-S1AP-ID: 11",
          "field": "s1ap.MME_UE_S1AP_ID",
          "kind": "field",
          "source": 0,
          "offset": 73,
          "length": 1,
          "quality": "ok",
          "spec_ie": "MME-UE-S1AP-ID",
          "masked": false
        },
        {
          "label": "Cause: radioNetwork (0)",
          "field": "s1ap.Cause",
          "kind": "field",
          "source": 0,
          "offset": 85,
          "length": 1,
          "quality": "ok",
          "spec_ie": "Cause",
          "children": [
            {
              "label": "radioNetwork: user-inactivity (20)",
              "field": "s1ap.radioNetwork",
              "kind": "field",
              "source": 0,
              "offset": 85,
              "length": 1,
              "quality": "ok",
              "spec_ie": "radioNetwork"
            }
          ]
        }
      ]
    }
  ],
  "privacy": {"profile": "pseudonymized", "masked": []}
}
```

Ba trường cần chú ý. `pdu` chỉ ra vùng byte của đúng PDU này trong frame; tab Hex tô vùng đó. `carrier` là các tầng bên dưới ở dạng thu gọn. `sources` là danh sách khối byte; với một message NAS đã giải mã, danh sách có thêm một mục loại `original`, theo mục C.3.5.

Ba trường được phép vắng: `note` và `fragments` của một khối byte, và `bodies` của message. Tên field để tìm mảnh và body nằm ở hai khoá `fragment_fields` và `text_bodies` của `dissection.yaml`, theo mục C.4.4.

### Z.2.6 Spec Entry

Lược đồ này mô tả cấu trúc của một loại message theo spec. Nó là dữ liệu của tab Spec. Chương D.5 mô tả cách các Spec Entry được sinh từ bốn loại nguồn; lược đồ ở đây là đích chung của cả bốn.

```yaml
$schema: https://json-schema.org/draft/2020-12/schema
$id: https://psim.example/schemas/spec-entry-1.json
title: Spec Entry
type: object
required: [schema_version, spec_key, protocol, name, release, source, ies, generated]
additionalProperties: false
properties:
  schema_version: {const: 1}
  spec_key: {type: string, pattern: "^[a-z0-9-]+\\.[A-Za-z0-9_.]+$"}
  protocol: {type: string}
  name: {type: string}
  release: {type: string, pattern: "^Rel-[0-9]+$"}
  direction: {type: [string, "null"]}
  source:
    type: object
    required: [doc, version, kind]
    additionalProperties: false
    properties:
      doc: {type: string}
      version: {type: string}
      clause: {type: [string, "null"]}
      kind: {enum: [ie_table, asn1, openapi, manual]}
      file: {type: [string, "null"]}
  ies: {type: array, items: {$ref: "#/$defs/ie"}}
  generated:
    type: object
    required: [tool_rev, at, reviewed]
    additionalProperties: false
    properties:
      tool_rev: {type: string}
      at: {type: string, format: date-time}
      reviewed: {type: boolean}
$defs:
  ie:
    type: object
    required: [id, name, presence]
    additionalProperties: false
    properties:
      id: {type: string}
      name: {type: string}
      presence: {enum: [M, O, C]}
      type: {type: [string, "null"]}
      ref: {type: [string, "null"]}
      condition: {type: [string, "null"]}
      attrs:
        type: object
        properties:
          iei: {type: string}
          format: {type: string}
          length: {type: string}
          ie_id: {type: integer}
          criticality: {enum: [reject, ignore, notify]}
          json_type: {type: string}
          instance: {type: integer}
          ie_type: {type: integer}
      field_hints: {type: array, items: {type: string}}
      children: {type: array, items: {$ref: "#/$defs/ie"}}
```

Một IE có ba trường chung cho mọi giao thức: `name`, `presence` và `type`. Phần riêng của từng giao thức nằm trong `attrs`. Bảng Z2-3 nêu các thuộc tính đó. Cách đọc: mỗi dòng là một họ giao thức.

**Bảng Z2-3 – Thuộc tính riêng của IE theo họ giao thức**

| Họ | Nguồn | Thuộc tính trong `attrs` |
|---|---|---|
| NAS | Bảng nội dung message của TS 24.301 và TS 24.501 | `iei`, `format`, `length` |
| ASN.1: S1AP, NGAP, X2AP, XnAP | Module ASN.1 của spec | `ie_id`, `criticality` |
| GTPv2-C, PFCP | Bảng IE của TS 29.274 và TS 29.244 | `ie_type`, và `instance` với GTPv2-C. `type` giữ tên của kiểu, để người đọc |
| Diameter | Định nghĩa command của spec | `avp_code`, `vendor_id`, `repeat`. `type` giữ kiểu giá trị |
| SBI | File OpenAPI của 3GPP | `json_type` |

Theo Bảng Z2-3, `presence` được quy về ba giá trị: bắt buộc, tuỳ chọn và có điều kiện. Với giá trị thứ ba, trường `condition` giữ điều kiện ở dạng tham chiếu, không chép lời của spec, theo ràng buộc CR-04. Với NAS, tham chiếu đó là clause nêu điều kiện, ví dụ `clause 8.2.1.2`.

Ví dụ dưới đây là Spec Entry của UE Context Release Request. Mã IE trong ví dụ đã được **Đã kiểm** với bảng giá trị của tshark 4.2.2: 0, 8 và 2. Số clause và phiên bản tài liệu là giá trị minh hoạ, chưa đối chiếu với bản Release 19.

```json
{
  "schema_version": 1,
  "spec_key": "s1ap.UEContextReleaseRequest",
  "protocol": "s1ap",
  "name": "UE CONTEXT RELEASE REQUEST",
  "release": "Rel-19",
  "direction": "eNB to MME",
  "source": {
    "doc": "TS 36.413",
    "version": "19.0.0",
    "clause": "9.1.4.5",
    "kind": "asn1",
    "file": "S1AP-PDU-Contents.asn"
  },
  "ies": [
    {
      "id": "MME-UE-S1AP-ID",
      "name": "MME UE S1AP ID",
      "presence": "M",
      "type": "MME-UE-S1AP-ID",
      "ref": "9.2.3.3",
      "attrs": {"ie_id": 0, "criticality": "reject"},
      "field_hints": ["s1ap.MME_UE_S1AP_ID"]
    },
    {
      "id": "eNB-UE-S1AP-ID",
      "name": "eNB UE S1AP ID",
      "presence": "M",
      "type": "ENB-UE-S1AP-ID",
      "ref": "9.2.3.4",
      "attrs": {"ie_id": 8, "criticality": "reject"},
      "field_hints": ["s1ap.ENB_UE_S1AP_ID"]
    },
    {
      "id": "Cause",
      "name": "Cause",
      "presence": "M",
      "type": "Cause",
      "ref": "9.2.1.3",
      "attrs": {"ie_id": 2, "criticality": "ignore"},
      "field_hints": ["s1ap.radioNetwork", "s1ap.transport", "s1ap.nas", "s1ap.protocol", "s1ap.misc"]
    }
  ],
  "generated": {"tool_rev": "0.1.0", "at": "2026-12-01T00:00:00Z", "reviewed": false}
}
```

Trường `field_hints` là cầu nối tới Wireshark: nó liệt kê các field mà IE này thường thành. Stage Detail pass dùng nó để điền `spec_ie` của node, theo mục D.5.7. Trường `reviewed` trong `generated` cho biết một người đã đối chiếu entry với spec hay chưa; tab Spec hiện một dấu cho entry chưa được đối chiếu.

**Kết quả kiểm của sáu lược đồ đầu.** Bảng Z2-4 ghi các phép thử đã chạy trên các lược đồ từ Z.2.1 tới Z.2.6. Cả bảng được chạy lại ở bản 0.2, với lược đồ mới của Decode Manifest và mẫu mới của `instance_id`. Ba dòng cuối được thêm ở bản 1.17, và chạy tự động trong repo. Cách đọc: phép thử có chữ "thiếu", "sai" hoặc mô tả một vi phạm là phép thử âm, tức ví dụ cố ý sai.

**Bảng Z2-4 – Kết quả kiểm sáu lược đồ**

| # | Phép thử | Kết quả |
|---|---|---|
| 1 | scenario 4g/3a (từ D01) | Hợp lệ |
| 2 | scenario: message thiếu match | Bị từ chối, đúng như mong đợi |
| 3 | scenario: observable false mà có match | Bị từ chối, đúng như mong đợi |
| 4 | scenario: variant sai dạng | Bị từ chối, đúng như mong đợi |
| 5 | manifest | Hợp lệ |
| 6 | record | Hợp lệ |
| 7 | pack.json | Hợp lệ |
| 8 | bindings.json | Hợp lệ |
| 9 | bindings: NO_PACKET có message | Bị từ chối, đúng như mong đợi |
| 10 | bindings: BOUND không có message | Bị từ chối, đúng như mong đợi |
| 11 | annotations.json | Hợp lệ |
| 12 | annotations: ai_draft chưa có người chấp nhận | Bị từ chối, đúng như mong đợi |
| 13 | evidence/index.json | Hợp lệ |
| 14 | message detail | Hợp lệ |
| 15 | spec entry | Hợp lệ |
| 16 | manifest: có `created_at` ở gốc | Bị từ chối, đúng như mong đợi |
| 17 | manifest: mục `keys` có thêm giá trị key | Bị từ chối, đúng như mong đợi |
| 18 | pack.json: `instance_id` theo dạng cũ `pi-42` | Bị từ chối, đúng như mong đợi |
| 19 | bindings: NO_PACKET có `reason` là `null` | Bị từ chối, đúng như mong đợi |
| 20 | bindings: CIPHERED có `reason` là `null` | Bị từ chối, đúng như mong đợi |
| 21 | bindings: `reason` rỗng hoặc chỉ có khoảng trắng | Bị từ chối, đúng như mong đợi |

Theo Bảng Z2-4, ví dụ 4g/3a ở mục D.1.8 hợp lệ theo lược đồ Scenario, và mọi phép thử âm đều bị từ chối. Điều này xác nhận hai việc: lược đồ tự nó đúng cú pháp, và các ví dụ rải ở các chương khác nhất quán với nó. Nó không xác nhận rằng lược đồ đủ cho mọi biến thể; việc đó chỉ biết được khi soạn xong các biến thể P1.

Các phép thử này sẽ thành kiểm thử tự động trong repo, và chạy ở mọi thay đổi của lược đồ. Một thay đổi làm một ví dụ đã hợp lệ thành không hợp lệ là thay đổi phá tương thích, và đòi tăng `schema_version`.

### Z.2.7 Topology Map, protocol adapter và luật liên kết

Ba lược đồ của mục này kiểm phần cấu hình mà stage S4 và S5 đọc. Chúng quyết định `msg_type`, tên node và cách nối UE, nên một lỗi gõ ở đây làm sai cả Message Index mà không báo gì. Lược đồ biến lỗi đó thành một thông báo lúc nạp file.

**Topology Map.** Ví dụ ở mục C.2.3 khớp với lược đồ này. Trường `type` nhận một loại, hoặc một danh sách loại khi một node gộp nhiều chức năng, theo mục C.5.5.

```yaml
$schema: https://json-schema.org/draft/2020-12/schema
$id: https://psim.example/schemas/topology-map-1.json
title: Topology Map
type: object
required: [schema_version, trace, nodes]
additionalProperties: false
properties:
  schema_version: {const: 1}
  trace: {type: string, pattern: "^sha256:[0-9a-f]{64}$"}
  nodes:
    type: array
    minItems: 1
    items:
      type: object
      required: [name, type, addresses]
      additionalProperties: false
      properties:
        name: {type: string, minLength: 1}
        type:
          oneOf:
            - {$ref: "#/$defs/node_type"}
            - {type: array, minItems: 2, uniqueItems: true, items: {$ref: "#/$defs/node_type"}}
        group: {type: string}
        addresses: {type: array, minItems: 1, uniqueItems: true, items: {$ref: "#/$defs/address"}}
$defs:
  node_type: {type: string, pattern: "^[a-z][a-z0-9_]*$"}
  address:
    type: string
    anyOf:
      - {pattern: "^[0-9]{1,3}(\\.[0-9]{1,3}){3}(:[0-9]{1,5})?$"}
      - {pattern: "^[0-9a-f]*:[0-9a-f:]+$"}
      - {pattern: "^\\[[0-9a-f:]+\\](:[0-9]{1,5})?$"}
```

**Protocol adapter.** Ví dụ ở mục C.5.2 khớp với lược đồ này. Phần bắt buộc là tên, tầng truyền tải, dấu hiệu nhận ra giao thức, cách đặt `msg_type` và các định danh.

```yaml
$schema: https://json-schema.org/draft/2020-12/schema
$id: https://psim.example/schemas/protocol-adapter-1.json
title: Protocol adapter
type: object
required: [adapter, transport, detect, message, ids]
additionalProperties: false
properties:
  adapter: {type: string, pattern: "^[a-z0-9-]+$"}
  transport:
    oneOf:
      - {$ref: "#/$defs/transport"}
      - {type: array, minItems: 2, uniqueItems: true, items: {$ref: "#/$defs/transport"}}
  detect: {type: string}
  message:
    type: object
    required: [key]
    additionalProperties: false
    anyOf:
      - required: [types]
      - required: [operations]
    properties:
      key: {type: array, minItems: 1, items: {$ref: "#/$defs/field"}}
      types: {type: object, minProperties: 1, additionalProperties: {$ref: "#/$defs/typed"}}
      rules:
        type: array
        items:
          type: object
          required: [when, set]
          additionalProperties: false
          properties:
            when: {type: object, minProperties: 1, additionalProperties: {type: string}}
            set: {$ref: "#/$defs/typed"}
      operations:
        type: array
        items:
          type: object
          required: [method, path, operation]
          additionalProperties: false
          properties:
            method: {enum: [GET, POST, PUT, PATCH, DELETE]}
            path: {type: string, pattern: "^/"}
            operation: {type: string, pattern: "^[A-Za-z0-9_]+$"}
            ids: {type: array, items: {type: string}}
      ciphered: {$ref: "#/$defs/typed"}
      keyless: {$ref: "#/$defs/typed"}
      parts:
        type: object
        required: [field, start, body, last]
        additionalProperties: false
        properties:
          field: {$ref: "#/$defs/field"}
          start: {type: array, minItems: 1, items: {type: string}}
          body: {type: array, minItems: 1, items: {type: string}}
          last: {$ref: "#/$defs/field"}
      lost:
        type: object
        required: [field, value, body_field]
        additionalProperties: false
        properties:
          field: {$ref: "#/$defs/field"}
          value: {type: string, minLength: 1}
          body_field: {$ref: "#/$defs/field"}
      notifications:
        type: object
        required: [header, name_field, value_field, authority_field, body_field, types]
        additionalProperties: false
        properties:
          header: {type: string, pattern: "^[a-z0-9-]+$"}
          name_field: {$ref: "#/$defs/field"}
          value_field: {$ref: "#/$defs/field"}
          authority_field: {$ref: "#/$defs/field"}
          body_field: {$ref: "#/$defs/field"}
          types:
            type: array
            minItems: 1
            items:
              type: object
              required: [operation, method, after, uri, callbacks]
              additionalProperties: false
              properties:
                operation: {type: string, pattern: "^[A-Za-z0-9_]+$"}
                method: {enum: [GET, POST, PUT, PATCH, DELETE]}
                after: {type: array, minItems: 1, items: {type: string, pattern: "^[A-Za-z0-9_]+$"}}
                uri: {type: string, pattern: "^/"}
                endings: {type: array, items: {type: string, pattern: "^/"}}
                callbacks: {type: array, minItems: 1, items: {type: string}}
                id: {type: string}
  ids: {type: object, additionalProperties: {$ref: "#/$defs/id_source"}}
  txn: {type: array, minItems: 1, items: {$ref: "#/$defs/field"}}
  cause:
    type: object
    required: [fields]
    additionalProperties: false
    properties:
      fields: {type: array, minItems: 1, items: {$ref: "#/$defs/field"}}
      accept: {type: array, items: {type: string}}
      names:
        type: object
        additionalProperties: false
        patternProperties:
          "^[A-Za-z0-9_-]+(\\.[A-Za-z0-9_-]+)*$":
            {type: object, additionalProperties: {type: string}}
  attrs:
    type: object
    additionalProperties:
      oneOf:
        - {$ref: "#/$defs/field"}
        - type: object
          required: [field]
          additionalProperties: false
          properties:
            field: {$ref: "#/$defs/field"}
            map: {type: object, additionalProperties: {type: string}}
            pattern: {type: string, minLength: 1}
  nested:
    type: array
    items:
      type: object
      required: [field, adapter]
      additionalProperties: false
      properties:
        field: {$ref: "#/$defs/field"}
        adapter: {type: string}
        elements:
          type: object
          required: [field, pattern, names]
          additionalProperties: false
          properties:
            field: {$ref: "#/$defs/field"}
            pattern: {type: string, minLength: 1}
            names: {type: object, minProperties: 1, additionalProperties: {type: string}}
  direction:
    type: object
    required: [uplink, downlink]
    additionalProperties: false
    properties:
      uplink: {type: array, items: {type: string}}
      downlink: {type: array, items: {type: string}}
$defs:
  transport: {enum: [sctp, udp, tcp, nested]}
  field: {type: string, pattern: "^[A-Za-z0-9_-]+(\\.[A-Za-z0-9_-]+)*$"}
  typed:
    type: object
    required: [type, kind]
    additionalProperties: false
    properties:
      type: {type: string, pattern: "^[a-z0-9-]+\\.[A-Za-z0-9_.]+$"}
      kind: {enum: [request, response, reject, indication]}
      name: {type: string}
      multi_ue: {type: boolean}
  id_source:
    oneOf:
      - {$ref: "#/$defs/field"}
      - {$ref: "#/$defs/id_source_object"}
      - {type: array, minItems: 1, items: {$ref: "#/$defs/id_source_object"}}
  id_source_object:
    type: object
    required: [field]
    additionalProperties: false
    properties:
      field: {$ref: "#/$defs/field"}
      with: {$ref: "#/$defs/field"}
      with_form: {enum: [address_bytes]}
      role: {type: string}
      role_from: {$ref: "#/$defs/field"}
      roles: {type: object, additionalProperties: {type: string}}
      occurrence: {type: integer, minimum: 1}
      pattern: {type: string, minLength: 1}
      template:
        type: string
        pattern: "^([^{}]|\\{[A-Za-z0-9_-]+(\\.[A-Za-z0-9_-]+)*\\})*\\{value\\}([^{}]|\\{[A-Za-z0-9_-]+(\\.[A-Za-z0-9_-]+)*\\})*$"
      prefix: {type: string}
      omit: {type: array, items: {type: string}}
      scope:
        oneOf:
          - {enum: [sender, receiver, server]}
          - type: object
            required: [node]
            additionalProperties: false
            properties:
              node: {type: string, pattern: "^[a-z][a-z0-9_]*$"}
```

Ví dụ S1AP chỉ dùng một phần của lược đồ. Bảng Z2-5 nêu các phần còn lại và adapter cần chúng. Cách đọc: cột "Dùng ở" dẫn tới dòng của Bảng C5-3 hoặc Bảng C5-4 đã mô tả nhu cầu đó bằng lời.

**Bảng Z2-5 – Các phần tuỳ chọn của file adapter**

| Phần | Ý nghĩa | Dùng ở |
|---|---|---|
| `message.rules` | Luật riêng cho message không có mã loại; được xét trước `types` | NAS-EPS: Service Request nhận ra qua security header loại 12 |
| `message.types.*.name` | Tên cho người đọc, khi tên chuẩn không tách được thành từ đúng | S1AP: E-RAB; PFCP |
| `message.types.*.multi_ue` | Message nói về nhiều UE; bản ghi có cờ `multi_ue` | S1AP: Reset; NGAP: NG Reset |
| `message.ciphered` | Tên của message bị mã hoá | NAS-EPS, NAS-5GS: `nas.ciphered` |
| `message.keyless` | Tên của message không có field khoá | NGAP trong thân SBI; SBI khi HPACK thiếu |
| `message.parts` | Cách ghép HEADERS với DATA: field loại frame, giá trị bắt đầu, giá trị của body, và cờ kết thúc | SBI |
| `message.lost` | Dấu hiệu của một header không đọc được: field tên header, giá trị báo mất, và field của body | SBI |
| `message.notifications` | Cách nhận ra notification: header, các field cần đọc, và địa chỉ callback đã học | SBI, theo mục C.5.4 |
| `nested[].elements` | Tên của phần PDU lồng, lấy từ mã của phần JSON quanh nó | NGAP trong thân SBI |
| `message.operations` | Bảng method và path sang tên service operation; `ids` là các tham số trong path thành định danh | SBI, theo Bảng C5-5 |
| `ids.*.role_from` | Field cho biết vai trò của định danh | GTPv2-C: loại giao diện của F-TEID |
| `ids.*.occurrence` | Lần xuất hiện thứ mấy của field, khi hai ID dùng chung tên field | X2AP; PFCP: SEID ở header và ở F-SEID |
| `ids.*.roles` | Tên của các giá trị vai trò | GTPv2-C: loại giao diện 10 thành `s11_mme` |
| `ids.*.scope` | Đầu đã cấp định danh: bên gửi, bên nhận, bên trả lời, hoặc một loại node | S1AP, NGAP, GTPv2-C, PFCP, SBI |
| `ids.*.pattern`, `attrs.*.pattern` | Biểu thức chính quy; nhóm đầu tiên là giá trị được lấy | SBI: một thuộc tính JSON, hoặc đoạn cuối của `Location` |
| `ids.*.template` | Cách ghép một định danh từ nhiều field; `{value}` là giá trị của `field` | NAS-5GS: chuỗi SUCI |
| `ids.*.with_form` | Dạng của giá trị ở `with`; `address_bytes` là địa chỉ ở dạng byte | S1AP: địa chỉ của tunnel chuyển dữ liệu |
| `ids.*` là một danh sách | Nhiều nguồn cho cùng một loại định danh | S1AP: ba nguồn của `s1u_teid` |
| `ids.*.prefix` | Chuỗi thêm vào trước giá trị | S1AP, NGAP: `0x` của TEID |
| `ids.*.omit` | Các giá trị nghĩa là chưa có định danh | GTPv2-C: TEID bằng 0; PFCP: SEID bằng 0 |
| `txn` | Các field tạo thành khoá giao dịch; bỏ trống thì S5 ghép theo cặp ID của UE và mã procedure | GTPv2-C, Diameter, PFCP, SBI |
| `cause.accept` | Các giá trị cause được coi là chấp nhận; giá trị khác là từ chối | Mọi giao thức có cause trong response |
| `cause.names` | Tên của mã cause, theo từng field | S1AP: `20` thành `user-inactivity`; NGAP |
| `attrs.*.map` | Đổi giá trị số của Wireshark thành tên mà signature dùng, ví dụ `"3": periodic` | NAS-EPS, NAS-5GS |

Theo Bảng Z2-5, mọi điểm riêng mà chương C.5 nêu bằng lời đều có chỗ khai trong file. Không adapter nào cần mã riêng. Việc ghép HEADERS với body của SBI cũng chỉ đọc phần `message.parts`. Phần lớn trường của `ids` có chung một mục đích: hai giao thức nói về cùng một thứ thì phải ghi cùng một giá trị.

**Luật liên kết.** Ba luật ở mục C.6.2 khớp với lược đồ này. Mỗi loại luật của Bảng C6-3 là một giá trị của `kind`; ba giá trị cuối là luật kết thúc, luật thay thế và luật cấp.

```yaml
$schema: https://json-schema.org/draft/2020-12/schema
$id: https://psim.example/schemas/link-rules-1.json
title: Link rules
type: array
minItems: 1
items:
  type: object
  required: [rule, kind]
  additionalProperties: false
  properties:
    rule: {type: string, pattern: "^[a-z0-9-]+$"}
    kind: {enum: [same_message, request_response, addressed, shared_value, adjacent, expire, replace, assign]}
    adapters: {type: array, minItems: 1, items: {type: string}}
    ids: {type: array, minItems: 1, items: {type: string}}
    left: {$ref: "#/$defs/side"}
    right: {$ref: "#/$defs/side"}
    match: {type: array, minItems: 1, items: {enum: [value, address, scope]}}
    on: {oneOf: [{$ref: "#/$defs/msg_type"}, {type: array, minItems: 1, items: {$ref: "#/$defs/msg_type"}}]}
    expire: {type: array, minItems: 1, items: {type: string}}
    id: {type: string}
    within: {type: string, pattern: "^[0-9]+(ms|s|m|h)$"}
    strength: {enum: [strong, weak]}
    roles: {type: array, minItems: 1, items: {type: string}}
    permanent: {type: boolean}
    after: {type: string, pattern: "^[0-9]+(ms|s|m|h)$"}
  allOf:
    - if: {properties: {kind: {enum: [same_message, request_response, addressed]}}}
      then: {required: [adapters, ids, strength]}
    - if: {properties: {kind: {const: shared_value}}}
      then: {required: [left, right, match, strength]}
    - if: {properties: {kind: {const: adjacent}}}
      then: {required: [adapters, within, strength], properties: {strength: {const: weak}}}
    - if: {properties: {kind: {const: expire}}}
      then: {required: ["on", expire]}
    - if: {properties: {kind: {const: replace}}}
      then: {required: ["on", id]}
    - if: {properties: {kind: {const: assign}}}
      then: {required: ["on", id]}
$defs:
  msg_type: {type: string, pattern: "^[a-z0-9-]+\\.[A-Za-z0-9_.]+$"}
  side:
    type: object
    required: [adapter, id]
    additionalProperties: false
    properties:
      adapter: {type: string}
      id: {type: string}
      role: {type: string}
      in: {type: array, minItems: 1, items: {$ref: "#/$defs/msg_type"}}
```

Khối `allOf` buộc mỗi loại luật có đúng các phần nó cần. Luật `adjacent`, tức luật kề nhau về thời gian, chỉ được có `strength` là `weak`: đây là cách lược đồ giữ quy tắc "liên kết yếu không gộp hai UE Context".

### Z.2.8 Bản ghi của các lần chạy

Lược đồ này gom năm file mà pipeline ghi cạnh kết quả: báo cáo của S3, Decode Report, ghi chép của lần chạy, và bản ghi của một lần tương quan, một lần phát hiện. Chúng nhỏ, và chúng là nơi người đọc nhìn vào đầu tiên khi một kết quả trông lạ.

```yaml
$schema: https://json-schema.org/draft/2020-12/schema
$id: https://psim.example/schemas/run-records-1.json
title: Run records
description: Năm file ghi kết quả và ghi chép của các lần chạy, mỗi file một định nghĩa trong $defs.
$defs:
  rev: {type: string, pattern: "^[0-9a-f]{12}$"}
  manifest_id: {type: string, pattern: "^mf-[0-9a-f]{12}$"}
  correlation_rev: {type: string, pattern: "^cr-[0-9a-f]{12}$"}
  detection_rev: {type: string, pattern: "^dt-[0-9a-f]{12}$"}
  count: {type: integer, minimum: 0}
  decipher_report:
    type: object
    required: [schema_version, manifest_id, nas, tls, derived_trace]
    additionalProperties: false
    properties:
      schema_version: {const: 1}
      manifest_id: {$ref: "#/$defs/manifest_id"}
      nas:
        type: array
        items:
          type: object
          required: [context, ue_ref, rat, ciphering, source, deciphered, ciphered]
          additionalProperties: false
          properties:
            context: {type: string}
            ue_ref: {type: string}
            rat: {enum: [eps, 5gs]}
            ciphering: {type: string}
            integrity: {type: string}
            source: {enum: [smc, declared, verified, inferred]}
            key_id: {type: [string, "null"]}
            first_frame: {type: integer}
            last_frame: {type: integer}
            deciphered: {$ref: "#/$defs/count"}
            ciphered: {$ref: "#/$defs/count"}
            ciphered_reasons: {type: object, additionalProperties: {type: integer}}
      tls:
        type: array
        items:
          type: object
          required: [stream, client, server, state]
          additionalProperties: false
          properties:
            stream: {type: integer}
            client: {type: string}
            server: {type: string}
            sni: {type: string}
            version: {type: string}
            state: {enum: [decryptable, no_handshake, no_secret, failed, decrypted, cleartext]}
            reason: {enum: [tls_no_handshake, tls_no_client_hello, tls_no_secret, tls_verify_failed]}
            interface: {type: string}
            activity:
              type: array
              items:
                type: object
                required: [first_ts, last_ts, frames]
                additionalProperties: false
                properties:
                  first_ts: {$ref: "#/$defs/count"}
                  last_ts: {$ref: "#/$defs/count"}
                  frames: {$ref: "#/$defs/count"}
                  records: {$ref: "#/$defs/count"}
                  size: {$ref: "#/$defs/count"}
      derived_trace:
        type: object
        required: [id, file]
        additionalProperties: false
        properties: {id: {type: string, pattern: "^sha256:[0-9a-f]{64}$"}, file: {type: string}}
  decode_report:
    type: object
    required: [schema_version, manifest_id, nas, tls, derived_trace, quality]
    additionalProperties: false
    properties:
      schema_version: {const: 1}
      manifest_id: {$ref: "#/$defs/manifest_id"}
      nas:
        type: array
        items:
          type: object
          required: [context, ue_ref, rat, ciphering, source, deciphered, ciphered]
          additionalProperties: false
          properties:
            context: {type: string}
            ue_ref: {type: string}
            rat: {enum: [eps, 5gs]}
            ciphering: {type: string}
            integrity: {type: string}
            source: {enum: [smc, declared, verified, inferred]}
            key_id: {type: [string, "null"]}
            first_frame: {type: integer}
            last_frame: {type: integer}
            deciphered: {$ref: "#/$defs/count"}
            ciphered: {$ref: "#/$defs/count"}
            ciphered_reasons: {type: object, additionalProperties: {type: integer}}
      tls:
        type: array
        items:
          type: object
          required: [stream, client, server, state]
          additionalProperties: false
          properties:
            stream: {type: integer}
            client: {type: string}
            server: {type: string}
            sni: {type: string}
            version: {type: string}
            state: {enum: [decryptable, no_handshake, no_secret, failed, decrypted, cleartext]}
            reason: {enum: [tls_no_handshake, tls_no_client_hello, tls_no_secret, tls_verify_failed]}
            interface: {type: string}
            activity:
              type: array
              items:
                type: object
                required: [first_ts, last_ts, frames]
                additionalProperties: false
                properties:
                  first_ts: {$ref: "#/$defs/count"}
                  last_ts: {$ref: "#/$defs/count"}
                  frames: {$ref: "#/$defs/count"}
                  records: {$ref: "#/$defs/count"}
                  size: {$ref: "#/$defs/count"}
      derived_trace:
        type: object
        required: [id, file]
        additionalProperties: false
        properties: {id: {type: string, pattern: "^sha256:[0-9a-f]{64}$"}, file: {type: string}}
      quality:
        type: object
        required: [frames, messages, malformed]
        additionalProperties: {$ref: "#/$defs/count"}
  run_json:
    type: object
    required: [schema_version, manifest_id, created_at, image]
    additionalProperties: false
    properties:
      schema_version: {const: 1}
      manifest_id: {$ref: "#/$defs/manifest_id"}
      created_at: {type: string, format: date-time}
      image: {type: string}
      stage_seconds: {type: object, additionalProperties: {type: number, minimum: 0}}
  correlation_json:
    type: object
    required: [schema_version, correlation_rev, inputs, quality]
    additionalProperties: false
    properties:
      schema_version: {const: 1}
      correlation_rev: {$ref: "#/$defs/correlation_rev"}
      inputs:
        type: object
        required: [manifest_id, link_rules_rev, engine_rev, manual_links]
        additionalProperties: false
        properties:
          manifest_id: {$ref: "#/$defs/manifest_id"}
          link_rules_rev: {$ref: "#/$defs/rev"}
          engine_rev: {type: integer, minimum: 1}
          manual_links:
            type: array
            items:
              type: object
              required: [message_key, ue]
              additionalProperties: false
              properties:
                message_key: {type: string, pattern: "^[0-9]+\\.[0-9]+$"}
                ue: {type: string, description: Một định danh lâu dài hoặc message key đã thuộc UE đó}
      quality:
        type: object
        required: [contexts, orphan_messages, correlation_conflicts]
        properties:
          node_messages: {$ref: "#/$defs/count"}
          weak_links: {$ref: "#/$defs/count"}
        additionalProperties: {$ref: "#/$defs/count"}
  detection_json:
    type: object
    required: [schema_version, detection_rev, inputs, quality]
    additionalProperties: false
    properties:
      schema_version: {const: 1}
      detection_rev: {$ref: "#/$defs/detection_rev"}
      inputs:
        type: object
        required: [correlation_rev, signature_rev, engine_rev, overrides]
        additionalProperties: false
        properties:
          correlation_rev: {$ref: "#/$defs/correlation_rev"}
          signature_rev: {$ref: "#/$defs/rev"}
          engine_rev: {type: integer, minimum: 1}
          overrides: {type: object, additionalProperties: {type: string}}
      quality:
        type: object
        required: [instances, incomplete]
        additionalProperties: {$ref: "#/$defs/count"}
```

Ba file đầu nằm ở thư mục của manifest. Định nghĩa `decipher_report` giống `decode_report`, trừ `quality`: S3 chưa biết các số đếm đó, nên chúng chỉ có trong file mà S4 ghi. Ví dụ của `decode-report.json` nằm ở mục C.1.4. Trường `ue_ref` trong nhóm `nas` là liên kết tạm của stage Probe, ví dụ cặp ID của NGAP; nó không phải mã của UE Context, vì stage Correlate chạy sau. Trường `source` nhận bốn giá trị: `smc`, `declared`, `verified` và `inferred`. Trạng thái của mỗi kết nối TLS gồm ba giá trị trước khi giải mã, theo mục C.3.6, và ba giá trị sau: `decrypted`, `failed`, hoặc `cleartext` cho kết nối không có TLS. Trong `quality` của `correlation.json`, hai số đếm là tuỳ chọn: `node_messages` là số message không thuộc UE nào, và `weak_links` là số message được nối bằng luật yếu.

Ví dụ của `correlation.json`, cho manifest ở mục C.1.4:

```json
{
  "schema_version": 1,
  "correlation_rev": "cr-c7527bbeeec0",
  "inputs": {
    "manifest_id": "mf-eb691c2e8adc",
    "link_rules_rev": "34008f5ecc0e",
    "engine_rev": 1,
    "manual_links": []
  },
  "quality": {
    "contexts": 3,
    "orphan_messages": 2,
    "correlation_conflicts": 0
  }
}
```

Và `detection.json` của lần phát hiện chạy trên kết quả đó:

```json
{
  "schema_version": 1,
  "detection_rev": "dt-2086d6d72593",
  "inputs": {
    "correlation_rev": "cr-c7527bbeeec0",
    "signature_rev": "86e6b1399f29",
    "engine_rev": 1,
    "overrides": {}
  },
  "quality": {
    "instances": 5,
    "incomplete": 1
  }
}
```

Hai file có cùng hình dạng: một mã, khối `inputs` sinh ra mã đó, và khối `quality` nằm ngoài mã. Hai giá trị `correlation_rev` và `detection_rev` trong ví dụ được tính thật bằng hàm `json_rev` ở mục B.5.6. Trường `overrides` giữ các ngưỡng mà Trace Custodian ghi đè, ví dụ `4g/tau.window` hoặc `limit` của một timeout; nó là đầu vào, nên đổi nó cho một lần phát hiện mới.

### Z.2.9 Signature và failure signature

Signature là loại file do người viết có cú pháp nhiều nhất. Mục này cố định cú pháp đó cho cả bốn cách dùng: họ đơn, signature ghép, discriminator và failure signature.

```yaml
$schema: https://json-schema.org/draft/2020-12/schema
$id: https://psim.example/schemas/signature-family-1.json
title: Signature family
type: object
required: [family]
additionalProperties: false
oneOf:
  - {required: [start, end], not: {required: [sequence]}}
  - {required: [sequence, variants], not: {anyOf: [{required: [start]}, {required: [end]}, {required: [required]}, {required: [ue_state_after]}]}}
properties:
  family: {$ref: "#/$defs/family"}
  start: {$ref: "#/$defs/any_of"}
  required: {type: array, items: {$ref: "#/$defs/condition"}}
  expected: {type: array, items: {$ref: "#/$defs/condition"}}
  end: {$ref: "#/$defs/any_of"}
  exclude: {type: array, items: {$ref: "#/$defs/condition"}}
  window: {$ref: "#/$defs/duration"}
  ue_state_after: {type: array, minItems: 1, items: {$ref: "#/$defs/ue_state"}}
  sequence:
    type: array
    minItems: 2
    items:
      type: object
      required: [ref, family]
      additionalProperties: false
      properties:
        ref: {$ref: "#/$defs/ref"}
        family: {$ref: "#/$defs/family"}
        where: {$ref: "#/$defs/where"}
        ue_state: {$ref: "#/$defs/ue_state"}
        start_ref: {$ref: "#/$defs/ref"}
        within: {$ref: "#/$defs/duration"}
  variants:
    type: array
    minItems: 1
    items:
      type: object
      required: [variant, signature]
      additionalProperties: false
      properties:
        variant: {type: string, pattern: "^(4g|5g)/([1-9]|1[01])[a-d]$"}
        signature: {type: string}
        when: {type: array, minItems: 1, items: {$ref: "#/$defs/evidence"}}
  failures: {type: array, items: {type: string}}
$defs:
  family: {type: string, pattern: "^(4g|5g)/[a-z0-9]+(-[a-z0-9]+)*$"}
  ref: {type: string, pattern: "^[a-z][a-z0-9_]*$"}
  duration: {type: string, pattern: "^[0-9]+(ms|s|m|h)$"}
  msg_type: {type: string, pattern: "^[a-z0-9-]+\\.[A-Za-z0-9_.]+$"}
  ue_state: {enum: [idle, connected, registered, deregistered]}
  where:
    type: object
    minProperties: 1
    propertyNames: {pattern: "^(cause|cause_class|kind|attrs\\.[a-z0-9_]+)$"}
    additionalProperties: {type: string}
  neighbour:
    type: object
    required: [within]
    additionalProperties: false
    oneOf:
      - required: [msg_type]
      - required: [protocol]
    properties:
      msg_type: {$ref: "#/$defs/msg_type"}
      protocol: {type: string}
      within: {$ref: "#/$defs/duration"}
  condition:
    type: object
    required: [msg_type]
    additionalProperties: false
    properties:
      ref: {$ref: "#/$defs/ref"}
      msg_type: {$ref: "#/$defs/msg_type"}
      where: {$ref: "#/$defs/where"}
      inside: {type: array, minItems: 1, items: {$ref: "#/$defs/msg_type"}}
      interface: {type: string}
      after: {$ref: "#/$defs/ref"}
      count: {type: integer, minimum: 1, default: 1}
      ue_state: {$ref: "#/$defs/ue_state"}
      without_prior: {$ref: "#/$defs/neighbour"}
      without_next: {$ref: "#/$defs/neighbour"}
      fallback: {type: boolean, default: false}
      last: {type: boolean, default: false}
  any_of:
    type: object
    required: [any]
    additionalProperties: false
    properties:
      any: {type: array, minItems: 1, items: {allOf: [{$ref: "#/$defs/condition"}, {required: [ref]}]}}
  target:
    oneOf:
      - {$ref: "#/$defs/ref"}
      - type: object
        required: [msg_type, before]
        additionalProperties: false
        properties:
          msg_type: {$ref: "#/$defs/msg_type"}
          where: {$ref: "#/$defs/where"}
          interface: {type: string}
          before: {$ref: "#/$defs/duration"}
  test:
    type: object
    oneOf:
      - required: [present]
      - required: [absent]
      - required: ["on", where]
      - required: [ue_state]
      - required: [any]
    properties:
      present: {$ref: "#/$defs/target"}
      absent: {$ref: "#/$defs/target"}
      on: {$ref: "#/$defs/ref"}
      where: {$ref: "#/$defs/where"}
      ue_state: {$ref: "#/$defs/ue_state"}
      any: {type: array, minItems: 2, items: {$ref: "#/$defs/test", unevaluatedProperties: false}}
  evidence:
    allOf:
      - {$ref: "#/$defs/test"}
      - {required: [weight], properties: {weight: {type: integer, minimum: 1, maximum: 3}}}
    unevaluatedProperties: false
```

Một file là họ đơn hoặc signature ghép, không thể là cả hai. Họ đơn có `start` và `end`. Signature ghép có `sequence` và `variants`. Trường `window` có thể vắng khi `end` nêu đúng `ref` của `start`, như họ `5g/inactive-transition`: instance khi đó đóng ngay.

Bảng Z3-1, Bảng Z3-4, Bảng Z3-8 và Bảng Z3-9 mô tả nhiều điều kiện bằng lời, ví dụ "khi UE đang idle" hoặc "trong 10 giây trước". Bảng Z2-6 cho từ khoá tương ứng. Cách đọc: cột cuối là một chỗ trong Phụ lục Z.3 cần từ khoá đó.

**Bảng Z2-6 – Từ khoá ngữ cảnh của signature**

| Từ khoá | Ý nghĩa | Cần cho |
|---|---|---|
| `after` | Message phải đến sau message mang `ref` này. `after` cần message đầu tiên | Mọi họ |
| `count` | Số lần message phải có mặt. Điều kiện chỉ được coi là đủ khi có đủ `count` | UpdateSMContext hai lần, ở `5g/service-request` |
| `inside` | Loại của message bao trực tiếp quanh message này | Attach Accept trong Initial Context Setup Request, ở `4g/attach` |
| `ue_state` | Trạng thái của UE ngay trước message, theo bộ theo dõi ở mục C.7.3. Trạng thái chưa biết không loại message nào | Delete Session Request khi UE đang idle, ở `4g/detach` |
| `without_prior` | Trong khoảng `within` trước đó không có message này, hoặc không có message nào của giao thức này | "Không có message NAS đi trước", ở `4g/detach` và `5g/deregistration` |
| `without_next` | Trong khoảng `within` sau đó không có message này. Điều kiện chỉ đúng khi trace còn kéo dài hết `within` | Paging không có Service Request theo sau, ở `4g/service-request` |
| `fallback` | Mục này chỉ được dùng khi hết `window` mà không lựa chọn nào khác khớp. `fallback` cũng dùng khi trace hết, hoặc khi có một `start` mới. Instance dừng ở message của `fallback`; message sau đó bị bỏ. Chỉ đặt trong `end` | "Accept khi không có Complete", ở `4g/tau`, `5g/registration` và `5g/registration-update` |
| `last` | Lấy lần khớp cuối cùng trong `window`, không phải lần đầu. Chỉ đặt trong `end`. Khi họ có `last`, một message `start` lặp lại thì nhập vào instance đang mở | "Response cuối của việc giải phóng", ở `5g/deregistration` |
| `start_ref` | Thành phần của signature ghép phải được mở bằng lựa chọn `start` này | Detach không có message NAS, ở 10c |
| `before` | Có hoặc không có message này trong khoảng thời gian trước khi instance mở. `interface` nêu giao diện của message đó. Phép thử không xét được khi trace không có `interface` của phép thử, hoặc khi trace bắt đầu muộn hơn khoảng `before` | "Paging trong 10 giây trước", ở 4a và 4b |
| `any` trong `when` | Một trong các phép thử đúng là đủ | "Report hoặc Path Switch Request", ở 4c |

Theo Bảng Z2-6, mọi điều kiện của Phụ lục Z.3 viết được bằng lược đồ này. Ví dụ dưới đây là họ `4g/detach`, là họ dùng nhiều từ khoá ngữ cảnh nhất. Cấu trúc của nó theo Bảng Z3-1 và Bảng Z3-8.

```yaml
family: 4g/detach
start:
  any:
    - {ref: det_req, msg_type: nas-eps.DetachRequest}
    - {ref: clr, msg_type: diameter.s6a.CancelLocationRequest, interface: S6a, where: {attrs.cancellation_type: subscription_withdrawal}}
    - ref: ds_req
      msg_type: gtpv2.DeleteSessionRequest
      interface: S11
      ue_state: idle
      without_prior: {protocol: nas-eps, within: 10s}
expected:
  - {ref: ds_req, msg_type: gtpv2.DeleteSessionRequest, interface: S11}
  - {ref: ds_rsp, msg_type: gtpv2.DeleteSessionResponse, interface: S11, after: ds_req}
  - {ref: ccr_t, msg_type: diameter.gx.CreditControlRequest, interface: Gx, where: {attrs.cc_request_type: termination}}
end:
  any:
    - {ref: rel_cpl, msg_type: s1ap.UEContextReleaseComplete}
    - {ref: det_acc, msg_type: nas-eps.DetachAccept, after: det_req, fallback: true}
    - {ref: ds_rsp, msg_type: gtpv2.DeleteSessionResponse, after: ds_req, fallback: true}
ue_state_after: [idle, deregistered]
window: 15s
variants:
  - variant: 4g/2a
    signature: 4g/2a
    when:
      - {on: det_req, where: {attrs.direction: uplink}, weight: 3}
  - variant: 4g/2b
    signature: 4g/2b
    when:
      - {on: det_req, where: {attrs.direction: downlink}, weight: 3}
      - {absent: {msg_type: diameter.s6a.CancelLocationRequest, before: 10s}, weight: 1}
  - variant: 4g/2c
    signature: 4g/2c
    when:
      - {absent: det_req, weight: 1}
      - {ue_state: idle, weight: 1}
  - variant: 4g/2d
    signature: 4g/2d
    when:
      - {present: clr, weight: 3}
failures: [4g/detach/cause, 4g/detach/timeout]
```

Hai biến thể 10a và 10b có cùng điều kiện với 2b và 2c, theo Bảng Z3-8, nên được bỏ khỏi ví dụ cho ngắn.

**Failure signature** nằm ở file riêng, cạnh file của họ, với đuôi `.failures.yaml`. File của họ chỉ liệt kê mã của chúng. Ví dụ ở mục C.7.9 khớp với lược đồ này.

```yaml
$schema: https://json-schema.org/draft/2020-12/schema
$id: https://psim.example/schemas/failure-signature-1.json
title: Failure signature
type: object
required: [family, failures]
additionalProperties: false
properties:
  family: {type: string, pattern: "^(4g|5g)/(\\*|[a-z0-9]+(-[a-z0-9]+)*)$"}
  failures:
    type: array
    minItems: 1
    items:
      type: object
      required: [id, kind, when, reason]
      additionalProperties: false
      properties:
        id: {type: string}
        kind: {enum: [reject, cause, timeout]}
        when:
          type: object
          required: [any]
          additionalProperties: false
          properties: {any: {type: array, minItems: 1}}
        reason: {type: string}
      allOf:
        - if: {properties: {kind: {const: timeout}}}
          then: {properties: {when: {properties: {any: {items: {$ref: "#/$defs/no_answer"}}}}}}
          else: {properties: {when: {properties: {any: {items: {$ref: "#/$defs/bad_message"}}}}}}
$defs:
  message: {type: string, pattern: "^[a-z0-9-]+\\.([A-Za-z0-9_.]+|\\*)$"}
  bad_message:
    type: object
    required: [msg_type]
    additionalProperties: false
    properties:
      msg_type: {$ref: "#/$defs/message"}
      where:
        type: object
        propertyNames: {pattern: "^(cause|cause_class|kind|attrs\\.[a-z0-9_]+)$"}
        additionalProperties: {type: string}
      final: {type: boolean, default: true}
  no_answer:
    type: object
    required: [request, response, limit]
    additionalProperties: false
    properties:
      request: {$ref: "#/$defs/message"}
      response: {$ref: "#/$defs/message"}
      timer: {type: string}
      limit: {oneOf: [{type: string, pattern: "^[0-9]+(ms|s|m|h)$"}, {const: operator}]}
      attempts: {type: integer, minimum: 1, default: 1}
```

Ba giá trị cần giải thích. `family` nhận dạng `4g/*` cho một luật áp cho mọi họ của một thế hệ, và `request` nhận dạng `gtpv2.*` cho mọi request của một giao thức; Bảng Z3-11 có cả hai trường hợp. `limit` nhận giá trị `operator` khi thời hạn do nhà khai thác đặt; điều kiện đó không được xét cho tới khi Trace Custodian khai một giá trị. `final` là `false` với message lỗi không kết thúc procedure, theo mục C.7.9.

### Z.2.10 File dùng chung của nội dung

Mục này gom lược đồ của bảy loại file mà mọi biến thể dùng chung. Chúng đổi ít, nhưng một lỗi trong chúng hiện ra ở hàng chục màn hình.

```yaml
$schema: https://json-schema.org/draft/2020-12/schema
$id: https://psim.example/schemas/content-files-1.json
title: Content files
description: Bảy loại file dùng chung của nội dung, mỗi loại một định nghĩa trong $defs.
$defs:
  key: {type: string, pattern: "^[a-z][a-z0-9_-]*$"}
  text:
    oneOf:
      - {type: string, minLength: 1}
      - {type: object, required: [vi], additionalProperties: {type: string}}
  variant: {type: string, pattern: "^(4g|5g)/([1-9]|1[01])[a-d]$"}
  cell: {type: array, minItems: 2, maxItems: 2, items: {type: integer, minimum: 0}}
  ue_state:
    type: object
    minProperties: 1
    additionalProperties: false
    properties:
      emm: {enum: [EMM-DEREGISTERED, EMM-REGISTERED]}
      ecm: {enum: [ECM-IDLE, ECM-CONNECTED]}
      rm: {enum: [RM-DEREGISTERED, RM-REGISTERED]}
      cm: {enum: [CM-IDLE, CM-CONNECTED]}
      rrc: {enum: [RRC-IDLE, RRC-CONNECTED, RRC_IDLE, RRC_INACTIVE, RRC_CONNECTED]}
  lifelines_yaml:
    type: object
    required: [lifelines, groups]
    additionalProperties: false
    properties:
      lifelines:
        type: object
        minProperties: 1
        propertyNames: {$ref: "#/$defs/key"}
        additionalProperties:
          type: object
          required: [label, type, group]
          additionalProperties: false
          properties: {label: {type: string}, type: {$ref: "#/$defs/key"}, group: {$ref: "#/$defs/key"}}
      roles:
        type: object
        propertyNames: {$ref: "#/$defs/key"}
        additionalProperties:
          type: object
          required: [label, base]
          additionalProperties: false
          properties: {label: {type: string}, base: {$ref: "#/$defs/key"}}
      groups:
        type: object
        propertyNames: {$ref: "#/$defs/key"}
        additionalProperties:
          type: object
          required: [label]
          additionalProperties: false
          properties: {label: {$ref: "#/$defs/text"}}
      passes:
        type: object
        additionalProperties: {type: array, minItems: 1, items: {$ref: "#/$defs/key"}}
  topology_yaml:
    type: object
    required: [generation, grid, areas, nodes, links, ue, hotspots]
    additionalProperties: false
    properties:
      generation: {enum: [4g, 5g]}
      grid:
        type: object
        required: [cols, rows]
        additionalProperties: false
        properties: {cols: {type: integer, minimum: 1}, rows: {type: integer, minimum: 1}}
      areas:
        type: array
        items:
          type: object
          required: [key, label, cells]
          additionalProperties: false
          properties:
            key: {$ref: "#/$defs/key"}
            label: {$ref: "#/$defs/text"}
            cells: {type: array, minItems: 4, maxItems: 4, items: {type: integer, minimum: 0}}
            parent: {$ref: "#/$defs/key"}
            shared: {type: boolean}
      nodes:
        type: array
        minItems: 1
        items:
          type: object
          required: [key, lifeline, label, at]
          additionalProperties: false
          properties:
            key: {$ref: "#/$defs/key"}
            lifeline: {$ref: "#/$defs/key"}
            label: {$ref: "#/$defs/text"}
            at: {$ref: "#/$defs/cell"}
            area: {$ref: "#/$defs/key"}
            hidden: {type: boolean}
      points:
        type: array
        items:
          type: object
          required: [key, at]
          additionalProperties: false
          properties: {key: {$ref: "#/$defs/key"}, at: {$ref: "#/$defs/cell"}}
      links:
        type: array
        items:
          type: object
          required: [from, to, interface]
          additionalProperties: false
          properties:
            from: {$ref: "#/$defs/key"}
            to: {$ref: "#/$defs/key"}
            interface: {type: string}
            via: {type: array, minItems: 1, items: {$ref: "#/$defs/cell"}}
            only_for: {type: array, minItems: 1, items: {$ref: "#/$defs/variant"}}
            hidden: {type: boolean}
      buses:
        type: array
        items:
          type: object
          required: [interface, row, cols, nodes]
          additionalProperties: false
          properties:
            interface: {type: string}
            row: {type: integer, minimum: 0}
            cols: {$ref: "#/$defs/cell"}
            nodes: {type: array, minItems: 2, items: {$ref: "#/$defs/key"}}
      ue:
        type: object
        required: [start, tai_list]
        additionalProperties: false
        properties:
          start:
            type: object
            required: [at, state]
            additionalProperties: false
            properties: {at: {$ref: "#/$defs/key"}, state: {$ref: "#/$defs/ue_state"}}
          tai_list: {type: array, minItems: 1, items: {$ref: "#/$defs/key"}}
      hotspots:
        type: array
        items:
          type: object
          required: [case, label]
          additionalProperties: false
          oneOf:
            - required: [at]
            - required: [path]
          properties:
            case: {type: integer, minimum: 1, maximum: 11}
            label: {$ref: "#/$defs/text"}
            at: {$ref: "#/$defs/key"}
            path: {type: array, minItems: 2, items: {$ref: "#/$defs/key"}}
            tai_list: {type: array, minItems: 1, items: {$ref: "#/$defs/key"}}
  story_yaml:
    type: object
    required: [cases, journey]
    additionalProperties: false
    properties:
      cases:
        type: array
        minItems: 1
        items:
          type: object
          required: ["no", title, story]
          additionalProperties: false
          properties:
            no: {type: integer, minimum: 1, maximum: 11}
            title: {type: object, required: [4g, 5g], additionalProperties: {$ref: "#/$defs/text"}}
            story: {$ref: "#/$defs/text"}
      journey:
        type: array
        minItems: 1
        items:
          type: object
          required: [case]
          additionalProperties: false
          properties:
            case: {type: integer, minimum: 1, maximum: 11}
            variants:
              type: object
              propertyNames: {enum: [4g, 5g]}
              additionalProperties: {type: array, minItems: 1, items: {$ref: "#/$defs/variant"}}
            note: {$ref: "#/$defs/text"}
      exceptions:
        type: array
        items:
          type: object
          required: [variant, reason]
          additionalProperties: false
          properties: {variant: {$ref: "#/$defs/variant"}, reason: {$ref: "#/$defs/text"}}
      branches:
        type: array
        items:
          type: object
          required: [state, title, text, variants]
          additionalProperties: false
          properties:
            state: {$ref: "#/$defs/key"}
            title: {$ref: "#/$defs/text"}
            text: {$ref: "#/$defs/text"}
            variants: {type: array, minItems: 1, items: {$ref: "#/$defs/variant"}}
      planned:
        type: array
        items:
          type: object
          required: [variant, title]
          additionalProperties: false
          properties: {variant: {$ref: "#/$defs/variant"}, title: {$ref: "#/$defs/text"}}
  states_yaml:
    type: object
    required: [states]
    additionalProperties: false
    properties:
      states:
        type: object
        minProperties: 1
        propertyNames: {$ref: "#/$defs/key"}
        additionalProperties:
          type: object
          required: [label, color, shape, when]
          additionalProperties: false
          properties:
            label: {$ref: "#/$defs/text"}
            color: {$ref: "#/$defs/key"}
            shape: {enum: [dashed_outline, solid_wave, solid, half_wave]}
            when:
              type: object
              minProperties: 1
              propertyNames: {enum: [4g, 5g]}
              additionalProperties: {$ref: "#/$defs/ue_state"}
  verification_yaml:
    type: array
    items:
      type: object
      required: [step, step_hash, spec, verified_by, verified_on]
      additionalProperties: false
      properties:
        step: {type: string, pattern: "^(4g|5g)/([1-9]|1[01])[a-d]/[a-z][a-z0-9_]*/s[0-9]+[a-z]?$"}
        step_hash: {type: string, pattern: "^[0-9a-f]{12}$"}
        spec:
          type: object
          required: [doc, version, clause]
          additionalProperties: false
          properties:
            doc: {type: string, pattern: "^TS [0-9]{2}\\.[0-9]{3}$"}
            version: {type: string}
            clause: {type: string}
            step: {type: [integer, string]}
        verified_by: {type: string}
        verified_on: {type: string, format: date}
        note: {$ref: "#/$defs/text"}
  pack_yaml:
    type: object
    required: [pack, schema_version, baseline_release, languages]
    additionalProperties: false
    properties:
      pack: {type: string, pattern: "^[a-z][a-z0-9]*$"}
      schema_version: {const: 1}
      baseline_release: {type: integer, minimum: 1}
      languages: {type: array, minItems: 1, items: {type: string}}
  interfaces_yaml:
    type: object
    required: [interfaces]
    additionalProperties: false
    properties:
      interfaces:
        type: array
        minItems: 1
        items:
          type: object
          required: [interface]
          additionalProperties: false
          oneOf:
            - required: [between]
            - required: [among]
          properties:
            interface: {type: string}
            between:
              type: array
              minItems: 1
              items: {type: array, minItems: 2, maxItems: 2, items: {$ref: "#/$defs/key"}}
            among: {type: array, minItems: 2, items: {$ref: "#/$defs/key"}}
```

Bảng Z2-7 nối từng định nghĩa với file của nó. Cách đọc: cột "Lược đồ không kiểm được" là phần của ba lớp kiểm sau ở Bảng D1-8.

**Bảng Z2-7 – Bảy loại file nội dung và phần lược đồ không kiểm được**

| Định nghĩa | File | Ví dụ ở | Lược đồ không kiểm được |
|---|---|---|---|
| `lifelines_yaml` | `lifelines.yaml` | D.1.3 | `group`, `base` và mọi loại node trong `passes` có tồn tại |
| `topology_yaml` | `story/topology-4g.yaml`, `story/topology-5g.yaml` | D.2.1 và D.2.4 | Node và điểm được nhắc trong `links` và `hotspots` có tồn tại; ô nằm trong lưới |
| `story_yaml` | `story/story.yaml` | D.2.4 | Đủ 11 case; `after` của một chặng khớp `before` của chặng sau; mã trong `planned` chưa có file và không lặp lại; `state` của `branches` có trong `states.yaml`, và mỗi biến thể của nó có file hoặc có trong `planned` |
| `states_yaml` | `story/states.yaml` | D.2.3 | Hai trạng thái không trùng tổ hợp; tên token màu có trong theme |
| `verification_yaml` | `verification.yaml`, cạnh các file biến thể | D.6.4 | `step_hash` còn khớp với bước hiện tại |
| `pack_yaml` | `pack.yaml` của pack lõi | D.1.1 | — |
| `interfaces_yaml` | `content/adapters/interfaces.yaml` | D.1.4 | Loại node có trong `lifelines.yaml` |

Hai file luật `content/adapters/probe.yaml` và `content/adapters/dissection.yaml` không có dòng ở Bảng Z2-7. Hợp đồng của chúng là hai model `ProbeRules` và `DissectionRules` trong `psim_core.model`, và lệnh build kiểm chúng bằng hai model đó. File `content/adapters/topology/node-types.yaml` cũng vậy, với model `NodeTypeRules`. tshark của bản pin từ chối một tên field không có thật.

Theo Bảng Z2-7, lược đồ chỉ là lớp kiểm đầu. Nó bắt lỗi gõ và lỗi cấu trúc; lỗi tham chiếu và lỗi nghĩa vẫn cần mã, như với file biến thể. Trong `interfaces_yaml`, `between` nêu các cặp loại node mà giao diện nối, không kể chiều; `among` nêu một nhóm loại node mà hai loại bất kỳ nối được với nhau, ví dụ các chức năng trên một bus dịch vụ.

Trong `topology_yaml`, các trường sau là tuỳ chọn:

- `shared` của một vùng: khung quanh các node phục vụ cả hai thành phố.
- `hidden` của một node: node chỉ hiện khi người xem bật, như NRF.
- `via` của một đường nối: các ô mà đường rẽ qua, theo thứ tự từ `from` tới `to`.
- `only_for` của một đường nối: các biến thể dùng đường này. Bản đồ vẽ nó bằng nét đứt, như S10.

Trong `story_yaml`, hai trường sau là tuỳ chọn:

- `branches`: các nhóm biến thể rời luồng chính của story, như RRC_INACTIVE. Mỗi nhóm có trạng thái, tiêu đề và một câu giải thích.
- `planned`: mã và tên của các biến thể chưa có file. Bảng của case hiện chúng với ghi chú "đang soạn".
- `hidden` của một đường nối: đường chỉ hiện khi người xem mở một biến thể của `only_for`, như X2 và Xn.
- `buses`: các đường ngang, như SBI. `row` là hàng của đường, `cols` là cột đầu và cột cuối; mỗi node trong `nodes` nối tới nó bằng một đường dọc.
- `tai_list` của một hotspot: danh sách vùng mới của UE, khi case thay danh sách cũ.

### Z.2.11 Kết quả kiểm của các lược đồ thêm ở bản 0.2

Mục này ghi các phép thử đã chạy trên bảy lược đồ mới, bằng cùng cách với Bảng Z2-4. Mọi ví dụ được một script lấy thẳng từ các file của bộ tài liệu này, không chép tay, nên phép thử kiểm đúng thứ người đọc thấy.

Bảng Z2-8 ghi kết quả. Cách đọc: giống Bảng Z2-4.

**Bảng Z2-8 – Kết quả kiểm bảy lược đồ mới**

| # | Phép thử | Kết quả |
|---|---|---|
| 1 | Topology Map ở mục C.2.3 | Hợp lệ |
| 2 | Topology Map: gõ nhầm `address` thay cho `addresses` | Bị từ chối, đúng như mong đợi |
| 3 | adapter S1AP ở mục C.5.2 | Hợp lệ |
| 4 | adapter: `kind` ngoài bốn giá trị | Bị từ chối, đúng như mong đợi |
| 5 | ba luật liên kết ở mục C.6.2 | Hợp lệ |
| 6 | luật liên kết: `adjacent` có `strength` là `strong` | Bị từ chối, đúng như mong đợi |
| 7 | decode-report.json ở mục C.1.4 | Hợp lệ |
| 8 | run.json | Hợp lệ |
| 9 | correlation.json ở mục Z.2.8 | Hợp lệ |
| 10 | detection.json ở mục Z.2.8 | Hợp lệ |
| 11 | correlation.json: số đếm nằm trong `inputs` | Bị từ chối, đúng như mong đợi |
| 12 | signature `4g/s1-release` ở mục C.7.1 | Hợp lệ |
| 13 | signature ghép của 5a ở mục C.7.4 | Hợp lệ |
| 14 | signature `4g/attach` ở mục Z.3.1 | Hợp lệ |
| 15 | signature `5g/pdu-session-establishment` ở mục Z.3.2 | Hợp lệ |
| 16 | signature `4g/detach` ở mục Z.2.9 | Hợp lệ |
| 17 | signature: `start` viết thẳng thành danh sách, như bản 0.1 | Bị từ chối, đúng như mong đợi |
| 18 | signature: vừa có `start` vừa có `sequence` | Bị từ chối, đúng như mong đợi |
| 19 | signature: gõ nhầm `weigth` | Bị từ chối, đúng như mong đợi |
| 20 | failure signature của `4g/attach` ở mục C.7.9 | Hợp lệ |
| 21 | failure signature: timeout không có `limit` | Bị từ chối, đúng như mong đợi |
| 22 | lifelines.yaml ở mục D.1.3 | Hợp lệ |
| 23 | topology-4g.yaml, ghép hai đoạn ở mục D.2.1 và D.2.4 | Hợp lệ |
| 24 | topology: hotspot có cả `at` và `path` | Bị từ chối, đúng như mong đợi |
| 25 | story.yaml ở mục D.2.4 | Hợp lệ |
| 26 | states.yaml ở mục D.2.3 | Hợp lệ |
| 27 | verification.yaml ở mục D.6.4 | Hợp lệ |
| 28 | verification.yaml: thiếu `step_hash` | Bị từ chối, đúng như mong đợi |
| 29 | verification.yaml: số clause không có dấu nháy | Bị từ chối, đúng như mong đợi |

Theo Bảng Z2-8, mọi ví dụ hợp lệ và mọi phép thử âm bị từ chối. Dòng về `start` viết thành danh sách là phép thử quan trọng nhất với người soạn: cách viết cũ nay bị báo lỗi ngay. Các phép thử này là hình thức. Chúng không chứng minh rằng signature nhận ra đúng procedure; điều đó cần golden trace, ở mục G.3.3.

### Z.2.12 Nguồn spec và nội dung đã build

Mục này thêm hai lược đồ mà R0-10a cần, theo ADR-PSIM-005. Lược đồ đầu ghi nội dung dựa trên bản nào của từng spec. Lược đồ sau là hợp đồng giữa lệnh build và frontend.

**Nguồn spec.** File spec nằm ngoài repo, vì lý do bản quyền. `sources.yaml` ghi phiên bản và mã băm của từng file, để `make spec-check` biết hai máy có đúng cùng một bản hay không.

```yaml
$schema: https://json-schema.org/draft/2020-12/schema
$id: https://psim.example/schemas/spec-sources-1.json
title: Spec sources
type: object
required: [schema_version, baseline_release, sources]
additionalProperties: false
properties:
  schema_version: {const: 1}
  baseline_release: {type: integer, minimum: 1}
  sources:
    type: array
    minItems: 1
    items:
      type: object
      required: [doc, version, file, sha256, fetched_on]
      additionalProperties: false
      properties:
        doc: {type: string, pattern: "^TS [0-9]{2}\\.[0-9]{3}$"}
        version: {type: string, pattern: "^[0-9]+\\.[0-9]+\\.[0-9]+$"}
        file: {type: string}
        sha256: {type: string, pattern: "^[0-9a-f]{64}$"}
        fetched_on: {type: string, format: date}
```

Có ba điều lược đồ này không kiểm được, và mã kiểm: một file không được liệt kê hai lần; mọi file của một tài liệu có cùng phiên bản; đường dẫn không ra ngoài thư mục spec.

**Nội dung đã build.** Lược đồ này nằm ở file `schemas/built-content-1.json` của repo, do lệnh `make schemas` xuất từ mô hình. Nó không được chép vào đây, vì phần lớn trùng với mục Z.2.1. Cũng vậy, lược đồ của danh sách message, file chỗ lệch và file ghi đè của Spec Catalog nằm ở `schemas/spec-generation-1.json`, theo ADR-PSIM-028 và ADR-PSIM-038. Bảng Z2-9 nêu bốn định nghĩa của nó. Cách đọc: cột cuối là phần khác với file mà người soạn viết.

**Bảng Z2-9 – Bốn định nghĩa của lược đồ nội dung đã build**

| Định nghĩa | File | Khác với file nguồn |
|---|---|---|
| `variant_json` | `scenario/<content_rev>/<gen>/<variant>.json` | Có `schema_version` và `content_rev`; mỗi lifeline mang sẵn nhãn, loại và nhóm; mọi `text` là một bảng theo mã ngôn ngữ |
| `scenario_index_json` | `scenario/<content_rev>/index.json` | Gộp story, topology, trạng thái và danh sách biến thể cho Home. Phần story và trạng thái là `null` khi nội dung chưa có. Mỗi biến thể có thêm `states_between`: các trạng thái mà UE đi qua giữa `before` và `after`; trường này vắng khi không có trạng thái nào |
| `spec_index_json` | `spec/<content_rev>/index.json` | Danh sách Spec Entry, kèm cờ `reviewed` |
| `current_json` | `current.json` | Không có file nguồn; bước xuất bản ghi nó sau cùng, theo Hình B7-2. Bốn trường: `schema_version`; `content_rev`; `evidence_version`, chép từ `version` của `evidence/index.json`; `min_app_version`, dạng `x.y.z` |

Theo Bảng Z2-9, frontend đọc một biến thể mà không phải nạp thêm file nào khác, đúng như mục D.1.7 yêu cầu.

Tóm lại, mười sáu lược đồ này là hợp đồng dữ liệu của hệ thống, và đã được kiểm bằng máy với ví dụ thật của tài liệu. Chương D.2 tiếp theo, theo thứ tự tạo, quay lại nội dung: story và bản đồ Home.
