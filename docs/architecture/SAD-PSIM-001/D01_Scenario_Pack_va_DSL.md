# Giải pháp kiến trúc chi tiết — Scenario Pack và DSL

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Scenario Pack và DSL |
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
| Part | 22 of 50 |
| Sections In This Part | §D.1.1 đến §D.1.8 |
| Depends On | B05, A05 |
| Creation Order | 16 of 50 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của part | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Bốn lớp kiểm gồm lược đồ của mọi file YAML; đọc theo YAML 1.2 | D-2: K-05 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản khi phê duyệt; nội dung part này không đổi | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | QD-1 đến QD-13 | Platform Architect (Hoan) |
| 1.2 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.3 | 2026-12-28 | Author Agent (Claude) | Cấm alias của YAML; trường `carries_over`; bảng giao diện `interfaces.yaml`; bốn quy tắc của Bảng D1-8 viết rõ hơn; `content_rev` có đuôi `-dirty` | ADR-PSIM-005 | Platform Architect (Hoan) |
| 1.4 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-004 | Platform Architect (Hoan) |
| 1.5 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-007 | Platform Architect (Hoan) |
| 1.6 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-006 | Platform Architect (Hoan) |
| 1.7 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-002 | Platform Architect (Hoan) |
| 1.8 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-009 | Platform Architect (Hoan) |
| 1.9 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-010 | Platform Architect (Hoan) |
| 1.10 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-003 | Platform Architect (Hoan) |
| 1.11 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-012 | Platform Architect (Hoan) |
| 1.12 | 2026-12-28 | Author Agent (Claude) | Mục D.1.4: node thứ hai của `between` giữ dữ liệu khi `buffering`; `interfaces.yaml` sẽ có trường nêu loại node được đi xuyên qua | ADR-PSIM-008 | Platform Architect (Hoan) |
| 1.13 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013, T-1 | Platform Architect (Hoan) |
| 1.14 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013 | Platform Architect (Hoan) |
| 1.15 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-014 | Platform Architect (Hoan) |
| 1.16 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-015 | Platform Architect (Hoan) |
| 1.17 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.18 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Cổng G0 | Platform Architect (Hoan) |
| 1.19 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | K-07, K-09, K-10 | Platform Architect (Hoan) |
| 1.20 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-016, 017, 019, 020, 024, 025 | Platform Architect (Hoan) |
| 1.21 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Trường `passes` ở mục D.1.3 và trường `through` ở mục D.1.4 | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | Bảng D1-1: `signature` được vắng khi không bước nào quan sát được | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## D.1 Scenario Pack: mô hình nội dung và DSL

Chương này mở đầu band D, band về nội dung. Nó định nghĩa Scenario Pack: tập file mô tả điều mà người xem thấy trên màn hình Scenario. Theo quyết định AD-01, diagram được soạn sẵn; trace chỉ cấp bằng chứng. Vì vậy Scenario Pack là nguồn của mọi diagram, và chất lượng của sản phẩm phụ thuộc trực tiếp vào nó.

Chương mô tả một ngôn ngữ khai báo nhỏ, viết bằng YAML. Tôi gọi nó là DSL của scenario. Người soạn là Content Author: một kỹ sư hiểu 3GPP, không nhất thiết là lập trình viên. Mục tiêu của DSL là người đó viết được một biến thể bằng trình soạn văn bản, và máy kiểm được phần lớn lỗi trước khi ai đó nhìn thấy diagram.

Chương có tám mục. Hai mục đầu nêu bố cục file và lược đồ ở mức cao. Bốn mục tiếp nêu từng phần của một màn hình: lifeline, step, phase và tham chiếu spec. Mục thứ bảy nêu việc kiểm tra và build. Mục cuối là một ví dụ đầy đủ.

Mọi tên trường ở đây khớp với các thực thể ở Bảng B5-1. JSON Schema chính thức nằm ở Phụ lục Z.2.1.

### D.1.1 Bố cục thư mục và file

Scenario Pack nằm trong Git, tại `content/scenario-packs/`. Mục này nêu file nào chứa gì.

Pack lõi, tên `core`, chứa 11 case và 53 biến thể. Cây thư mục của nó như sau.

```text
content/scenario-packs/core/
  pack.yaml                # tên, phiên bản lược đồ, release baseline, ngôn ngữ
  story/
    story.yaml             # 11 case: số, tiêu đề, mô tả, thứ tự trong story
    topology-4g.yaml       # node, nhóm và vị trí trên bản đồ Home của 4G
    topology-5g.yaml       # như trên, cho 5GS
    states.yaml            # trạng thái của UE và mã màu
  lifelines.yaml           # từ vựng lifeline dùng chung
  4g/
    case-01/1a.yaml  1c.yaml  1d.yaml
    case-03/3a.yaml  3b.yaml
    ...
  5g/
    case-01/1a.yaml  1b.yaml  1c.yaml  1d.yaml
    case-03/3a.yaml  3b.yaml  3c.yaml
    ...
```

Bốn quy tắc của bố cục:

- **YAML 1.2.** Mọi file được đọc theo YAML bản 1.2. Bản 1.1, mặc định của một số thư viện, đọc khoá `on` và `no` thành giá trị đúng sai, và nội dung dùng cả hai khoá này. Mục Z.2 nêu cách chọn thư viện.
- **Một file cho một biến thể.** File mang tên của biến thể, theo Bảng A5-1. Mọi màn hình và mọi bước của biến thể nằm trong file đó. Một thay đổi của một biến thể là một diff trong một file, nên việc review dễ.
- **Phần dùng chung nằm ở gốc.** Lifeline, topology và trạng thái được khai một lần. File biến thể chỉ tham chiếu bằng tên.
- **Không có cơ chế include.** Một đoạn lặp lại ở nhiều biến thể, ví dụ phần xác thực, được chép vào từng file. Lý do: mỗi bước cần một step id riêng, ổn định, và có thể cần ghi chú riêng theo biến thể. Để các bản chép không lệch nhau, một bước có thể mang nhãn `same_as` trỏ tới bước gốc; kiểm tra tự động báo khi hai bước khác nhau ở phần khớp message. Alias và merge key của YAML cũng là một dạng include, nên bị từ chối.
- **Dấu nháy cho ngày và số.** Ngày, và khoá có dạng số, được viết trong dấu nháy. JSON không có hai loại giá trị này, nên lệnh `validate` từ chối file nếu thiếu dấu nháy.

Signature và Message Spec Catalog không nằm trong Scenario Pack. Chúng ở `content/signatures/` và `content/spec-catalog/`, và được tham chiếu bằng khoá. Cách tách này cho phép sửa signature mà không đổi diagram, và ngược lại.

Extension Pack của bảy miền ở Q10 dùng đúng bố cục này, mỗi pack một thư mục cạnh `core`. Chương F.1 mô tả.

### D.1.2 Lược đồ: story, case, biến thể, màn hình

Nội dung có bốn cấp, theo Hình A5-1: story, case, biến thể và màn hình. Mục này nêu các trường của từng cấp. Cấp thứ năm, bước, ở mục D.1.4.

Hình D1-1 vẽ các cấp và file chứa chúng. Cách đọc: mũi tên là quan hệ "gồm"; tên file nằm trong mỗi ô.

**Hình D1-1 – Các cấp của nội dung và file chứa**

```mermaid
flowchart TD
  ST["Story<br/>story.yaml"]
  CA["Case 1 đến 11<br/>story.yaml"]
  V4["Biến thể của 4G<br/>4g/case-nn/*.yaml"]
  V5["Biến thể của 5GS<br/>5g/case-nn/*.yaml"]
  SC["Màn hình<br/>trong file biến thể"]
  SP["Step<br/>trong file biến thể"]
  LL["Lifeline<br/>lifelines.yaml"]
  SIG["Signature<br/>content/signatures"]
  SE["Spec Entry<br/>content/spec-catalog"]
  ST --> CA
  CA --> V4
  CA --> V5
  V4 --> SC
  V5 --> SC
  SC --> SP
  SC -.-> LL
  V4 -.-> SIG
  V5 -.-> SIG
  SP -.-> SE
```

Theo Hình D1-1, đường nét đứt là tham chiếu ra ngoài file. Có ba loại tham chiếu, và cả ba đều được kiểm khi build.

Bảng D1-1 liệt kê các trường của ba cấp trên. Cách đọc: cột "Bắt buộc" đánh dấu trường mà kiểm tra tự động đòi phải có.

**Bảng D1-1 – Trường của case, biến thể và màn hình**

| Cấp | Trường | Ý nghĩa | Bắt buộc |
|---|---|---|---|
| Case | `no` | Số case, từ 1 đến 11 | Có |
| Case | `title` | Tiêu đề theo thế hệ, ví dụ "S1 Release" và "AN Release" | Có |
| Case | `story` | Một đoạn kể tình huống của UE | Có |
| Biến thể | `variant` | Khoá, ví dụ `4g/3a` | Có |
| Biến thể | `title`, `summary` | Tên và mô tả ngắn | Có |
| Biến thể | `scope` | `P1`, `P2` hoặc `P3` | Có |
| Biến thể | `spec_refs` | Danh sách spec và clause mô tả procedure | Có |
| Biến thể | `sources` | Nguồn tham khảo ngoài spec, ví dụ tài liệu của Netmanias; chỉ ghi tham chiếu | Không |
| Biến thể | `signature` | Khoá của signature nhận diện biến thể | Có, trừ khi không bước nào quan sát được |
| Biến thể | `before`, `after` | Trạng thái của UE trước và sau, theo mục D.1.5 | Có |
| Biến thể | `counterpart` | Biến thể tương ứng ở thế hệ kia, ví dụ `5g/3a` | Không |
| Màn hình | `key` | Tên màn hình, ví dụ `main` | Có |
| Màn hình | `title` | Tiêu đề hiển thị | Có |
| Màn hình | `lifelines` | Danh sách lifeline, theo thứ tự vẽ từ trái sang phải | Có |
| Màn hình | `phases` | Danh sách phase, theo mục D.1.5 | Không |
| Màn hình | `steps` | Danh sách bước, theo thứ tự vẽ từ trên xuống | Có |

Theo Bảng D1-1, thứ tự trong file là thứ tự vẽ. Không có trường toạ độ. Renderer tự tính vị trí, ở mục E.3.1. Người soạn chỉ quyết định hai thứ tự: lifeline từ trái sang phải, và bước từ trên xuống.

Trường `counterpart` phục vụ chế độ so sánh 4G và 5GS, ở mục E.3.7. Nó có ở cấp biến thể, và cũng có ở cấp bước: một bước của 4G có thể trỏ tới bước tương ứng của 5GS. Anh đã chốt ở Q2 rằng 5GS kể lại cùng 11 case; trường này là nơi ánh xạ đó được ghi.

Về ngôn ngữ: tên message và tên IE giữ tiếng Anh, theo spec. Các trường mô tả, như `story` và `summary`, viết bằng tiếng Việt. Một trường mô tả có thể là một chuỗi, hoặc một bảng theo mã ngôn ngữ khi cần thêm tiếng Anh. Mục E.1.5 nêu cách giao diện chọn ngôn ngữ.

### D.1.3 Lifeline, nhóm và topology

Lifeline là cột dọc của sequence diagram. Mục này nêu cách khai lifeline một lần và dùng ở mọi màn hình.

File `lifelines.yaml` là từ vựng. Mỗi mục có một khoá ngắn, một tên hiển thị, một loại node và một nhóm. Lược đồ của file nằm ở mục Z.2.10. Ví dụ:

```yaml
lifelines:
  ue:   {label: UE,    type: ue,   group: radio}
  enb:  {label: eNB,   type: enb,  group: radio}
  mme:  {label: MME,   type: mme,  group: epc}
  sgw:  {label: S-GW,  type: sgw,  group: epc}
  pgw:  {label: P-GW,  type: pgw,  group: epc}
  hss:  {label: HSS,   type: hss,  group: subscriber}
  pcrf: {label: PCRF,  type: pcrf, group: policy}
roles:
  source_enb: {label: Source eNB, base: enb}
  target_enb: {label: Target eNB, base: enb}
  old_mme:    {label: Old MME,    base: mme}
  new_mme:    {label: New MME,    base: mme}
groups:
  radio:      {label: E-UTRAN}
  epc:        {label: EPC}
  subscriber: {label: Subscriber data}
  policy:     {label: Policy}
```

Ba khái niệm trong ví dụ cần phân biệt. Bảng D1-2 nêu chúng. Cách đọc: cột "Nối với trace qua" cho biết khái niệm đó gặp dữ liệu thật ở đâu.

**Bảng D1-2 – Lifeline, vai và nhóm**

| Khái niệm | Ý nghĩa | Nối với trace qua |
|---|---|---|
| Lifeline | Một loại node trong diagram | Trường `type`, là cùng từ vựng với Topology Map ở mục C.2.3 |
| Vai | Một lifeline xuất hiện nhiều lần với nhiệm vụ khác nhau trong cùng màn hình | Stage Bind gán node thật cho từng vai, ở mục C.8.2 |
| Nhóm | Một khung bao nhiều lifeline, để ẩn hoặc hiện cùng lúc | Không nối với trace; chỉ để trình bày |

Theo Bảng D1-2, từ vựng `type` là điểm nối duy nhất giữa nội dung và trace ở mức node. Scenario không bao giờ chứa địa chỉ IP hay tên node thật. Nhờ vậy cùng một Scenario Pack dùng được với trace của bất kỳ mạng nào.

Vai cần cho các màn hình có hai node cùng loại. Một màn hình handover khai `lifelines: [ue, source_enb, target_enb, mme, sgw]`. Hai vai `source_enb` và `target_enb` cùng có `base` là `enb`. Khi bind, node gửi Handover Required được gán vai nguồn; node nhận Handover Request được gán vai đích.

Một số node của 5GC ít khi là trọng tâm: NRF, SCP, và đôi khi PCF. Màn hình có thể đánh dấu một lifeline là `collapsed`. Renderer khi đó ẩn nó lúc mở màn hình, và người xem bật lên khi muốn. Mục E.3.2 mô tả.

Trường `passes` của `lifelines.yaml` nối tên giao diện với danh sách loại node mà message của giao diện đó đi xuyên qua, ví dụ `passes: {NAS: [enb]}`. Renderer dùng nó để vẽ chấm của message NAS, theo mục E.3.2.

Topology của bản đồ Home, ở hai file `topology-4g.yaml` và `topology-5g.yaml`, dùng cùng từ vựng lifeline. Nó thêm vị trí trên bản đồ và các hotspot của case. Chương D.2 mô tả.

### D.1.4 Các loại step: message, action, timer, state, note, tunnel

Một màn hình là một danh sách step. Mục này định nghĩa sáu loại step. Chỉ loại đầu nối với trace.

Bảng D1-3 liệt kê sáu loại. Cách đọc: cột "Bind được" cho biết step có nhận trạng thái binding ở Bảng B5-4 hay không.

**Bảng D1-3 – Sáu loại step**

| Loại | Vẽ thành | Trường riêng | Bind được |
|---|---|---|---|
| `message` | Mũi tên giữa hai lifeline | `from`, `to`, `interface`, `match`, `spec`, `key_ies`, `optional`, `observable`; tuỳ chọn `through` | Có |
| `action` | Hộp trên một lifeline | `at`, `text` | Không |
| `timer` | Ký hiệu đồng hồ trên một lifeline | `at`, `timer`, `event`: `start`, `stop` hoặc `expire`; tuỳ chọn `carries_over` | Không |
| `state` | Nhãn đổi trạng thái trên một lifeline | `at`, `set` | Không |
| `note` | Khung ghi chú, trên một hoặc nhiều lifeline | `over`, `text` | Không |
| `tunnel` | Dải ngang giữa hai lifeline | `between`, `name`, `event`: `established`, `modified`, `released` hoặc `buffering` | Không |

Theo Bảng D1-3, năm loại sau không có gói tin tương ứng. Chúng giải thích điều xảy ra giữa các message: một node quyết định gì, timer nào chạy, trạng thái nào đổi, tunnel nào được dựng. Đây là phần mà một trace thô không cho thấy, và là giá trị chính của diagram soạn sẵn. Với step `tunnel` có `event` là `buffering`, thứ tự của `between` có nghĩa: node thứ hai là node đang giữ dữ liệu, ví dụ `between: [enb, sgw]` khi S-GW giữ dữ liệu downlink. Với các sự kiện khác, thứ tự không có nghĩa.

Mọi step có ba trường chung: `id`, theo quy tắc ở Bảng A5-1; `label`, là dòng chữ hiển thị; và `spec_ref`, theo mục D.1.6. Một step không nhận trường nào ngoài lược đồ ở mục Z.2.1, nên lỗi gõ tên trường được báo ngay. Một timer còn chạy khi biến thể kết thúc mang `carries_over: true` ở step `start` của nó. Phần còn lại của mục này nói về step loại `message`.

**Hai đầu và giao diện.** `from` và `to` là khoá lifeline hoặc khoá vai. `interface` là tên giao diện, theo từ vựng ở Bảng C5-6. Kiểm tra tự động đối chiếu ba trường này: một message có `interface` là S11 phải đi giữa một lifeline loại `mme` và một lifeline loại `sgw`. Các cặp loại node của mỗi giao diện được khai trong `content/adapters/interfaces.yaml`, với lược đồ ở mục Z.2.10.

**Message NAS.** Diagram vẽ một message NAS thành một mũi tên từ UE tới MME hoặc AMF, đi xuyên qua eNB hoặc gNB. Trong trace, message đó nằm trong một message S1AP hoặc NGAP. Step khai đúng điều người xem thấy: `from: ue`, `to: mme`. Bằng chứng là bản ghi NAS, theo mục C.5.5. Message S1AP mang nó hiện trong popup, như phần bao ngoài. Khi màn hình có hai node cùng loại, bước nêu node mà message đi qua bằng `through`; thiếu trường này thì phép kiểm nghĩa báo lỗi.

**Trường `match`.** Trường này nói message nào của trace là bằng chứng cho step. Dạng đơn giản nhất chỉ có loại message:

```yaml
match: {msg_type: gtpv2.ReleaseAccessBearersRequest}
```

Bảng D1-4 nêu các thành phần của `match`. Cách đọc: mọi thành phần trừ `msg_type` là tuỳ chọn.

**Bảng D1-4 – Thành phần của trường match**

| Thành phần | Ý nghĩa | Ví dụ |
|---|---|---|
| `msg_type` | Tên chuẩn của loại message, theo mục C.5.1 | `s1ap.UEContextReleaseCommand` |
| `where` | Điều kiện trên `cause`, `attrs` hoặc `kind` của Message Record | `{cause: "radioNetwork:user-inactivity"}` |
| `any` | Danh sách các lựa chọn; một trong số đó khớp là đủ | Hai message thay thế nhau theo cấu hình mạng |
| `multi` | Step chờ nhiều message, ví dụ một message cho mỗi bearer | `true` |
| `via` | Lifeline trung gian được phép, ví dụ DRA hoặc SCP | `[scp]` |

Theo Bảng D1-4, `match` chỉ dùng các trường của Message Record. Nó không dùng tên field của Wireshark. Nhờ vậy Scenario Pack không phụ thuộc bản Wireshark; chỉ adapter phụ thuộc. Mục C.8.1 mô tả cách step matcher dùng trường này.

**Trường `optional` và `observable`.** Hai trường này khác nhau và hay bị nhầm. Bảng D1-5 so sánh. Cách đọc: cột cuối là điều popup hiện khi không có gói.

**Bảng D1-5 – Phân biệt optional và observable**

| Trường | Giá trị | Ý nghĩa | Khi không có gói |
|---|---|---|---|
| `optional` | `true` | Spec cho phép bỏ qua message này | NO_PACKET, không phải là sai lệch |
| `optional` | `false`, mặc định | Spec đòi message này | NO_PACKET, và deviation engine báo bước thiếu |
| `observable` | `false` | Message đi trên giao diện mà trace mạng lõi không bao giờ có, ví dụ RRC trên Uu | NO_PACKET, kèm lý do "giao diện vô tuyến không nằm trong trace" |
| `observable` | `true`, mặc định | Message có thể có trong trace | NO_PACKET |

Theo Bảng D1-5, Anh đã chốt ở Q5 rằng popup hiện "No packet". Hai trường này không đổi quyết định đó. Chúng chỉ thêm lý do vào popup và giúp deviation engine không báo sai. Message RRC vẫn được vẽ đầy đủ; người xem cần chúng để hiểu procedure.

### D.1.5 Phase, dải before và after, badge trạng thái

Một sequence diagram dài khó đọc nếu chỉ là một dãy mũi tên. Mục này nêu ba phương tiện để cấu trúc màn hình: phase, dải before và after, và badge trạng thái.

**Phase.** Một phase là một đoạn liên tiếp các bước, có tên. Ví dụ, màn hình `preparation` của handover có thể gồm ba phase: quyết định, chuẩn bị phía đích, tạo tunnel chuyển tiếp. Phase được khai bằng bước đầu và bước cuối:

```yaml
phases:
  - {key: detect,  title: eNB phát hiện UE không hoạt động, from: s1, to: s2}
  - {key: release, title: Giải phóng S1 bearer,              from: s3, to: s5}
```

Renderer vẽ mỗi phase thành một khung có tiêu đề, gập lại được. Các phase của một màn hình không được chồng nhau và phải theo thứ tự.

Cần phân biệt phase với màn hình. Theo mục A.5.4, handover được chia thành ba màn hình theo ba giai đoạn của spec. Phase là mức chia nhỏ hơn, bên trong một màn hình.

**Dải before và after.** Tài liệu của Netmanias mô tả mỗi case bằng trạng thái của UE trước và sau procedure. Hệ thống giữ ý đó: đầu màn hình đầu tiên có một dải "before", và cuối màn hình cuối cùng có một dải "after". Dải hiện hai nhóm thông tin: trạng thái của UE, và tình trạng của các tunnel.

Bảng D1-6 nêu các chiều trạng thái. Cách đọc: mỗi chiều là một khoá trong `before`, `after` và trong step loại `state`.

**Bảng D1-6 – Các chiều trạng thái của UE**

| Thế hệ | Khoá | Giá trị |
|---|---|---|
| 4G | `emm` | `EMM-DEREGISTERED`, `EMM-REGISTERED` |
| 4G | `ecm` | `ECM-IDLE`, `ECM-CONNECTED` |
| 4G | `rrc` | `RRC-IDLE`, `RRC-CONNECTED` |
| 5GS | `rm` | `RM-DEREGISTERED`, `RM-REGISTERED` |
| 5GS | `cm` | `CM-IDLE`, `CM-CONNECTED` |
| 5GS | `rrc` | `RRC_IDLE`, `RRC_INACTIVE`, `RRC_CONNECTED` |

Theo Bảng D1-6, 5GS có thêm giá trị `RRC_INACTIVE`. Ở trạng thái này UE vẫn là `CM-CONNECTED` đối với mạng lõi. Bốn biến thể 3c, 4c, 4d và 7b, theo quyết định Q11, được phân biệt với các biến thể khác chính ở chiều này. File `states.yaml` gán màu cho từng giá trị, dùng chung cho bản đồ Home và cho badge.

**Badge trạng thái.** Một step loại `state` đổi một hoặc nhiều chiều tại một lifeline. Renderer vẽ nó thành một badge nhỏ trên lifeline của UE, hoặc của node giữ trạng thái đó. Ví dụ: `{id: s6, kind: state, at: ue, set: {ecm: ECM-IDLE, rrc: RRC-IDLE}}`.

Ba phương tiện này tạo ra một phép kiểm có giá trị. Hình D1-2 vẽ phép kiểm đó. Cách đọc: đi từ trái sang phải.

**Hình D1-2 – Kiểm tra nhất quán của trạng thái**

```mermaid
flowchart LR
  B["before của biến thể"]
  S["Áp lần lượt các step loại state<br/>của mọi màn hình"]
  R["Trạng thái tính được"]
  A["after của biến thể"]
  Q{"Bằng nhau?"}
  OK["Đạt"]
  ERR["Lỗi: nêu chiều bị lệch"]
  B --> S
  S --> R
  R --> Q
  A --> Q
  Q -->|"Có"| OK
  Q -->|"Không"| ERR
```

Theo Hình D1-2, một biến thể chỉ hợp lệ khi các bước đổi trạng thái của nó dẫn từ `before` tới đúng `after`. Phép kiểm này bắt được một lỗi soạn thảo thường gặp: quên một lần đổi trạng thái. Nó cũng mở đường cho một phép kiểm ở mức story: `after` của một case nên khớp với `before` của case kế tiếp trong story. Chương D.2 dùng phép kiểm đó.

Step loại `tunnel` theo cùng nguyên tắc. Dải before và after hiện tình trạng của từng tunnel, ví dụ S1 bearer và S5 bearer. Các step `tunnel` trong màn hình phải dẫn từ tình trạng đầu tới tình trạng cuối.

### D.1.6 Tham chiếu spec và key IE

Mỗi bước phải truy được về spec. Đây là yêu cầu QR-08. Mục này nêu ba loại tham chiếu của một step, và cách đánh dấu IE quan trọng.

Bảng D1-7 nêu ba loại tham chiếu. Cách đọc: ba trường trả lời ba câu hỏi khác nhau.

**Bảng D1-7 – Ba loại tham chiếu của một step**

| Trường | Trả lời câu hỏi | Dạng | Ví dụ |
|---|---|---|---|
| `spec_ref` | Bước này được mô tả ở đâu trong spec của procedure? | Tài liệu, clause, và số bước trong hình của spec | `{doc: TS 23.401, clause: 5.3.5, step: 2}` |
| `spec` | Message này có cấu trúc thế nào? | Khoá của một Spec Entry | `gtpv2.ReleaseAccessBearersRequest` |
| `key_ies` | Trong message, IE nào đáng chú ý ở bước này? | Danh sách IE, theo tên trong Spec Entry | Xem ví dụ dưới |

Theo Bảng D1-7, `spec_ref` trỏ tới spec ở stage 2, tức mô tả luồng. `spec` trỏ tới spec ở stage 3, tức định dạng message, qua Message Spec Catalog ở chương D.5. Tab Spec của popup dùng `spec`. Phần chú giải của bước dùng `spec_ref`.

Trường `key_ies` là nơi Content Author truyền hiểu biết. Một message có thể có hàng chục IE; ở một bước cụ thể, chỉ vài IE mang ý nghĩa. Ví dụ:

```yaml
key_ies:
  - ie: Cause
    expect: "radioNetwork: user-inactivity"
    why: Cho MME biết lý do eNB xin giải phóng. Giá trị này phân biệt 3a với các trường hợp mất sóng.
  - ie: MME UE S1AP ID
    why: Cùng với eNB UE S1AP ID, xác định kết nối S1 của UE.
```

Mỗi mục có ba phần. `ie` là tên IE theo Spec Entry, không phải tên field của Wireshark; mục D.5.7 mô tả cách ghép hai thứ đó. `expect`, tuỳ chọn, là giá trị mong đợi; popup tô IE theo việc giá trị thật có khớp hay không, và deviation engine dùng nó. `why` là lời giải thích, hiện cạnh IE trong popup.

Hai ràng buộc về nội dung, theo CR-04:

- **Không chép spec.** `spec_ref` chỉ chứa định danh: tài liệu, clause, số bước. Lời mô tả bước, ở `label` và `why`, do Content Author tự viết. Mục D.5.8 nêu cách xử lý bản quyền của nội dung 3GPP.
- **Không chép hình và lời của Netmanias.** Trường `sources` chỉ ghi tên tài liệu và số case. Cấu trúc 11 case là ý tưởng được tham khảo; hình vẽ và câu chữ là của dự án.

Release làm chuẩn được ghi một lần trong `pack.yaml`. Một `spec_ref` có thể ghi đè release khi một bước cần trỏ tới bản khác. Số clause trong tài liệu này và trong các file ví dụ là theo hiểu biết của tôi; chúng phải được đối chiếu với đúng bản spec của release làm chuẩn khi soạn nội dung thật. Mục D.6.4 đặt bước đối chiếu này vào quy trình review.

### D.1.7 Kiểm tra hợp lệ và build

Scenario Pack là văn bản do người viết, nên sẽ có lỗi. Mục này nêu hai lệnh biến văn bản đó thành dữ liệu đáng tin: `psim scenario validate` và `psim scenario build`.

Hình D1-3 vẽ luồng. Cách đọc: đi từ trái sang phải; lệnh `build` luôn chạy `validate` trước.

**Hình D1-3 – Luồng validate và build của Scenario Pack**

```mermaid
flowchart LR
  Y["File YAML trong Git"]
  V1["Kiểm lược đồ"]
  V2["Kiểm tham chiếu"]
  V3["Kiểm ngữ nghĩa"]
  V4["Kiểm ổn định của định danh"]
  B["Build: sinh JSON cho từng biến thể"]
  P[("Thư mục publish của scenario<br/>theo content_rev")]
  E["Báo lỗi: file, dòng, quy tắc"]
  Y --> V1
  V1 --> V2
  V2 --> V3
  V3 --> V4
  V4 --> B
  B --> P
  V1 -.-> E
  V2 -.-> E
  V3 -.-> E
  V4 -.-> E
```

Theo Hình D1-3, có bốn lớp kiểm. Bảng D1-8 nêu nội dung của từng lớp. Cách đọc: mỗi dòng là một quy tắc mà một file phải qua. Một lớp chỉ chạy khi các lớp trước không có lỗi; một cảnh báo không dừng việc build.

**Bảng D1-8 – Các quy tắc kiểm của Scenario Pack**

| Lớp | Quy tắc |
|---|---|
| Lược đồ | File biến thể khớp JSON Schema ở Phụ lục Z.2.1; `lifelines.yaml`, topology, `story.yaml`, `states.yaml` và `verification.yaml` khớp lược đồ ở Z.2.10; signature khớp lược đồ ở Z.2.9 |
| Tham chiếu | Mọi lifeline và vai có trong `lifelines.yaml`; `from`, `to`, `at` thuộc danh sách lifeline của màn hình |
| Tham chiếu | Mọi `msg_type` trong `match` có trong danh sách loại message của các adapter |
| Tham chiếu | Mọi `spec` có trong Message Spec Catalog; mọi `ie` trong `key_ies` có trong Spec Entry đó |
| Tham chiếu | `signature` tồn tại; `counterpart` và `same_as` trỏ tới biến thể hoặc bước tồn tại. Khi cả file của biến thể đích chưa có, đó là cảnh báo; khi file đã có mà không có bước đó, đó là lỗi |
| Ngữ nghĩa | `interface` khớp với loại của hai lifeline, theo Bảng C5-6 và file `interfaces.yaml` |
| Ngữ nghĩa | Trạng thái nhất quán, theo Hình D1-2; tunnel nhất quán theo cùng cách |
| Ngữ nghĩa | Mọi step loại `message` có `spec_ref`; step có `observable: false` không có `match` |
| Ngữ nghĩa | Phase không chồng nhau; mỗi `timer` có `start` thì có `stop` hoặc `expire`, trong cùng biến thể, hoặc có `carries_over: true` |
| Ngữ nghĩa | Mỗi message bắt buộc của signature là một bước `message` bắt buộc của biến thể; có bước cho message đầu và message cuối của signature |
| Ổn định | Không step id nào của bản đã xuất bản bị đổi nghĩa: so với `content_rev` gần nhất, một id còn tồn tại phải giữ `kind` và `msg_type` |

Theo Bảng D1-8, lớp cuối bảo vệ deep link và Evidence Pack. Một Evidence Pack đã xuất bản trỏ tới step id. Nếu `s4` hôm nay là một message khác với `s4` hôm qua, bằng chứng cũ sẽ gắn vào sai bước. Quy tắc này buộc người soạn làm theo Bảng A5-1: chèn bước mới bằng hậu tố chữ, không đánh số lại.

Quy tắc áp chót nối nội dung với signature. Nó bắt trường hợp diagram và signature mô tả hai luồng khác nhau cho cùng một biến thể. Quy tắc chỉ đi một chiều: một bước không cần có trong signature, vì signature ngắn có chủ ý, theo mục C.7.1.

**Build.** Lệnh `build` đọc các file đã qua kiểm và ghi JSON vào `/data/publish/scenario/<content_rev>/`. Mỗi biến thể thành một file; có thêm một file chỉ mục cho Home. `content_rev` là mã commit của Git; khi file nội dung có thay đổi chưa commit, nó có thêm đuôi `-dirty`. Build lại cùng một `content_rev` với nội dung khác là lỗi, và bản đã có không bị ghi đè. JSON đầu ra đã được giải mọi tham chiếu nội bộ: mỗi màn hình mang sẵn nhãn và nhóm của lifeline, để frontend không phải nạp thêm file. Mục B.7.4 nêu bố cục của thư mục publish.

Build không tính layout và không sinh hình. Hai việc đó thuộc renderer, ở chương E.3. Lý do: cùng một JSON phải vẽ được ở nhiều kích thước màn hình và ở cả bản in.

Cả hai lệnh chạy trong CI ở mọi merge request của nội dung. Content Author cũng chạy chúng tại máy mình. Thông báo lỗi nêu file, dòng và mã của quy tắc, để người không lập trình sửa được.

### D.1.8 Ví dụ đầy đủ: biến thể 3a, S1 Release

Mục này trình bày một file biến thể hoàn chỉnh. Tôi chọn 3a của 4G vì nó ngắn mà dùng gần hết các loại step, và vì R0 dùng chính biến thể này làm skeleton.

Trước tiên là luồng mà file mô tả. Hình D1-4 vẽ nó. Cách đọc: đây là hình minh hoạ bằng Mermaid cho tài liệu này; sản phẩm vẽ bằng renderer riêng, theo AD-11.

**Hình D1-4 – Luồng của biến thể 4g/3a, S1 Release do eNB khởi tạo**

```mermaid
sequenceDiagram
  participant UE
  participant eNB
  participant MME
  participant SGW as S-GW
  Note over eNB: s1 – Phát hiện UE không hoạt động
  eNB->>MME: s2 – UE Context Release Request
  MME->>SGW: s3 – Release Access Bearers Request
  SGW->>MME: s4 – Release Access Bearers Response
  Note over SGW: s5 – Xoá thông tin S1-U của eNB, bắt đầu buffer
  MME->>eNB: s6 – UE Context Release Command
  eNB->>UE: s7 – RRC Connection Release
  eNB->>MME: s8 – UE Context Release Complete
  Note over UE,MME: s9 – ECM-IDLE và RRC-IDLE
```

Theo Hình D1-4, luồng có năm message trên mạng lõi và một message trên giao diện vô tuyến. Thứ tự các bước theo hiểu biết của tôi về clause 5.3.5 của TS 23.401; nó cần được đối chiếu với bản spec của release làm chuẩn trước khi xuất bản.

File của biến thể như sau.

```yaml
variant: 4g/3a
title: S1 Release do eNB khởi tạo
summary: eNB thấy UE không truyền dữ liệu và xin MME giải phóng kết nối S1. UE về ECM-IDLE; phiên PDN được giữ.
scope: P1
spec_refs:
  - {doc: TS 23.401, clause: 5.3.5, title: S1 release procedure}
sources:
  - {kind: netmanias, ref: "EMM Procedure, case 3"}
signature: 4g/3a
counterpart: 5g/3a
before: {emm: EMM-REGISTERED, ecm: ECM-CONNECTED, rrc: RRC-CONNECTED}
after:  {emm: EMM-REGISTERED, ecm: ECM-IDLE,      rrc: RRC-IDLE}
tunnels:
  before: {s1_bearer: established, s5_bearer: established}
  after:  {s1_bearer: released,    s5_bearer: established}

screens:
  - key: main
    title: S1 Release
    lifelines: [ue, enb, mme, sgw, pgw]
    phases:
      - {key: detect,  title: eNB xin giải phóng,        from: s1, to: s2}
      - {key: bearer,  title: Giải phóng S1 bearer,      from: s3, to: s5}
      - {key: release, title: Giải phóng kết nối của UE, from: s6, to: s9}
    steps:
      - id: s1
        kind: action
        at: enb
        label: Phát hiện UE không hoạt động
        text: Timer theo dõi hoạt động của UE tại eNB hết hạn.
        spec_ref: {doc: TS 23.401, clause: 5.3.5, step: 1}

      - id: s2
        kind: message
        from: enb
        to: mme
        interface: S1-MME
        label: UE Context Release Request
        match:
          msg_type: s1ap.UEContextReleaseRequest
        spec: s1ap.UEContextReleaseRequest
        spec_ref: {doc: TS 23.401, clause: 5.3.5, step: 1}
        key_ies:
          - ie: Cause
            expect: "radioNetwork: user-inactivity"
            why: Lý do eNB xin giải phóng. Giá trị này là dấu hiệu của biến thể 3a.
          - ie: MME UE S1AP ID
            why: Cùng với eNB UE S1AP ID, xác định kết nối S1 của UE.

      - id: s3
        kind: message
        from: mme
        to: sgw
        interface: S11
        label: Release Access Bearers Request
        match: {msg_type: gtpv2.ReleaseAccessBearersRequest}
        spec: gtpv2.ReleaseAccessBearersRequest
        spec_ref: {doc: TS 23.401, clause: 5.3.5, step: 2}

      - id: s4
        kind: message
        from: sgw
        to: mme
        interface: S11
        label: Release Access Bearers Response
        match: {msg_type: gtpv2.ReleaseAccessBearersResponse}
        spec: gtpv2.ReleaseAccessBearersResponse
        spec_ref: {doc: TS 23.401, clause: 5.3.5, step: 3}
        key_ies:
          - ie: Cause
            expect: Request accepted

      - id: s5
        kind: tunnel
        between: [enb, sgw]
        name: s1_bearer
        event: released
        label: S1 bearer được giải phóng; S-GW buffer dữ liệu downlink
        spec_ref: {doc: TS 23.401, clause: 5.3.5, step: 3}

      - id: s6
        kind: message
        from: mme
        to: enb
        interface: S1-MME
        label: UE Context Release Command
        match: {msg_type: s1ap.UEContextReleaseCommand}
        spec: s1ap.UEContextReleaseCommand
        spec_ref: {doc: TS 23.401, clause: 5.3.5, step: 4}
        key_ies:
          - ie: Cause
            why: MME chép lại lý do giải phóng.

      - id: s7
        kind: message
        from: enb
        to: ue
        interface: Uu
        label: RRC Connection Release
        observable: false
        spec_ref: {doc: TS 23.401, clause: 5.3.5, step: 5}

      - id: s8
        kind: message
        from: enb
        to: mme
        interface: S1-MME
        label: UE Context Release Complete
        match: {msg_type: s1ap.UEContextReleaseComplete}
        spec: s1ap.UEContextReleaseComplete
        spec_ref: {doc: TS 23.401, clause: 5.3.5, step: 6}

      - id: s9
        kind: state
        at: ue
        label: UE về trạng thái idle
        set: {ecm: ECM-IDLE, rrc: RRC-IDLE}
```

Bảng D1-9 đối chiếu ví dụ với các mục của chương. Cách đọc: mỗi dòng chỉ ra một khái niệm và nơi nó xuất hiện trong file.

**Bảng D1-9 – Đối chiếu ví dụ 4g/3a với các khái niệm của chương**

| Khái niệm | Xuất hiện ở | Mục |
|---|---|---|
| Bốn trong sáu loại step | `action` ở s1; `message` ở s2, s3, s4, s6, s7, s8; `tunnel` ở s5; `state` ở s9 | D.1.4 |
| `match` có và không có điều kiện | s2 đến s8; điều kiện về cause nằm ở `key_ies` của s2, không ở `match` | D.1.4 |
| `observable: false` | s7, message RRC | D.1.4 |
| Phase | Ba phase bao chín bước | D.1.5 |
| Nhất quán trạng thái | `before` cộng s9 cho đúng `after` | D.1.5 |
| Nhất quán tunnel | `s1_bearer` từ `established` qua s5 thành `released` | D.1.5 |
| Ba loại tham chiếu spec | Mọi step có `spec_ref`; step `message` quan sát được có `spec`; s2, s4, s6 có `key_ies` | D.1.6 |
| Lifeline không tham gia | `pgw` có trong danh sách nhưng không có mũi tên nào | D.1.3 |

Theo Bảng D1-9, có hai lựa chọn soạn thảo đáng nêu. Thứ nhất, cause `user-inactivity` được đặt ở `key_ies` với `expect`, không ở `match.where`. Nhờ vậy một S1 Release với cause khác vẫn bind được vào s2, và popup tô rõ rằng cause khác mong đợi; việc phân biệt biến thể là việc của signature. Thứ hai, lifeline `pgw` được giữ dù không có mũi tên. Nó cho người xem thấy một điều quan trọng của case này: phiên PDN và S5 bearer không bị đụng tới.

Khi ví dụ này được bind với một trace có đủ S1-MME và S11, năm bước s2, s3, s4, s6 và s8 ở trạng thái BOUND. Bước s7 luôn ở trạng thái NO_PACKET, với lý do về giao diện vô tuyến. Ba bước s1, s5 và s9 không có trạng thái binding.

Tóm lại, Scenario Pack là một tập file YAML, mỗi biến thể một file, với sáu loại step và ba loại tham chiếu spec. Bốn lớp kiểm biến văn bản thành dữ liệu đáng tin, và giữ cho định danh ổn định qua thời gian. Chương C.7 tiếp theo, theo thứ tự tạo, định nghĩa signature: phần nhận ra trong trace một lần chạy của biến thể mà chương này vừa mô tả.
