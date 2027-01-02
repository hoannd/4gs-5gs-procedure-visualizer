# Giải pháp kiến trúc chi tiết — Outcome và deviation engine

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Outcome và deviation engine |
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
| Part | 21 of 50 |
| Sections In This Part | §C.11.1 đến §C.11.6 |
| Depends On | C07, C08 |
| Creation Order | 36 of 50 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của part | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Ví dụ dùng định danh mới | D-2: K-01 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản khi phê duyệt; nội dung part này không đổi | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | QD-1 đến QD-13 | Platform Architect (Hoan) |
| 1.2 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.3 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-005 | Platform Architect (Hoan) |
| 1.4 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-004 | Platform Architect (Hoan) |
| 1.5 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-007 | Platform Architect (Hoan) |
| 1.6 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-006 | Platform Architect (Hoan) |
| 1.7 | 2026-12-28 | Author Agent (Claude) | Mã băm của ví dụ được tính lại theo mục C.1.4 | ADR-PSIM-002 | Platform Architect (Hoan) |
| 1.8 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-009 | Platform Architect (Hoan) |
| 1.9 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-010 | Platform Architect (Hoan) |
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
| 1.20 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-016, 017, 019, 020, 024, 025 | Platform Architect (Hoan) |
| 1.21 | 2026-12-30 | Author Agent (Claude) | Mã băm của ví dụ, theo B.5.6; thiết kế không đổi | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## C.11 Outcome và deviation engine

Chương này mô tả deviation engine: thành phần so một Procedure Instance quan sát được với scenario mà nó được mong đợi đi theo, và liệt kê các chỗ khác. Kết quả là một Deviation Report. Chương này được thêm vào mục lục cùng với giải pháp AI, ở ASB-PSIM-001 v0.2; nó là nửa "ứng dụng tự tính" của giải pháp đó.

Outcome của instance đã được định nghĩa ở mục C.7.8, cùng failure signature ở mục C.7.9. Chương này không lặp lại. Nó bắt đầu ở chỗ stage Detect dừng: instance đã có outcome, và đã được bind với scenario theo chương C.8. Deviation engine thêm phần chi tiết: lệch ở bước nào, lệch thế nào.

Chương có sáu mục. Mục đầu đặt ranh giới giữa việc của máy tính và việc của model. Hai mục tiếp nêu cách căn và các loại sai lệch. Mục thứ tư nêu việc so hai instance. Mục thứ năm là lược đồ của báo cáo. Mục cuối nêu giới hạn.

Chương này là thiết kế; engine chưa được chạy. Lược đồ ở mục C.11.5 đã được kiểm bằng máy với một ví dụ, theo cùng cách với Phụ lục Z.2.

### C.11.1 Mục tiêu và ranh giới: máy tính sai lệch, model giải thích

Mục này nêu vì sao phần so sánh được đặt trong ứng dụng, không giao cho model.

Một công cụ chỉ có trace, khi dùng AI để phân tích sự cố, phải để model tự làm ba việc: nối các message của một UE qua các giao diện; biết luồng đúng trông ra sao; và so hai thứ với nhau. RTA-PSIM-001 đã ghi nhận model làm tốt việc sổ sách qua nhiều lớp, và yếu ở kết luận nhân quả. PSIM đã có sẵn cả ba thứ ở dạng dữ liệu: UE Timeline, scenario soạn sẵn, và binding. Vì vậy phép so là một phép tính, và phép tính thì nên do chương trình làm: nó xác định, lặp lại được, và kiểm thử được.

Hình C11-1 vẽ ranh giới. Cách đọc: bên trái đường nét đứt là việc của ứng dụng; bên phải là việc của model và của con người.

**Hình C11-1 – Ranh giới giữa deviation engine và model**

```mermaid
flowchart LR
  subgraph APP["Ứng dụng: tính, xác định, có bằng chứng"]
    S["Scenario: bước mong đợi"]
    B["Binding: bước nối với message"]
    T["UE Timeline: mọi message của UE"]
    E["Deviation engine"]
    R["Deviation Report: khác ở đâu"]
    S --> E
    B --> E
    T --> E
    E --> R
  end
  subgraph OUT["Người dùng báo cáo"]
    P["Popup và màn hình Scenario: vẽ dấu"]
    RV["Reviewer: mục 8 của danh sách kiểm"]
    M["Model, qua MCP: giải thích vì sao"]
  end
  R --> P
  R --> RV
  R --> M
```

Theo Hình C11-1, Deviation Report có ba người dùng, và model chỉ là một. Popup dùng nó để vẽ dấu khớp và dấu lệch trên key IE, theo Bảng E4-2. Màn hình Scenario dùng nó cho lớp sai lệch, theo mục E.3.4. Reviewer đọc nó trước khi duyệt, theo Bảng C8-5. Engine vì vậy có giá trị ngay cả khi không ai dùng AI.

Bảng C11-1 nêu sự phân công. Cách đọc: mỗi dòng là một câu hỏi của người phân tích sự cố.

**Bảng C11-1 – Phân công giữa engine, model và con người**

| Câu hỏi | Ai trả lời | Căn cứ |
|---|---|---|
| Procedure này kết thúc ra sao? | Stage Detect: outcome | Failure signature |
| Bước nào thiếu, thừa, sai thứ tự, chậm, bị gửi lại? | Deviation engine | Binding và UE Timeline |
| Giá trị của IE quan trọng có như mong đợi không? | Deviation engine | `expect` của `key_ies` |
| Lần này khác lần thành công ở đâu? | Deviation engine: so hai instance | Hai bộ binding |
| Cause này nghĩa là gì theo spec? | Message Spec Catalog, qua tool `lookup_spec` | Spec Entry |
| Vì sao điều đó xảy ra? Nguyên nhân gốc là gì? | Model đề xuất; con người kết luận | Các câu trả lời ở trên |

Theo Bảng C11-1, engine không trả lời câu hỏi cuối. Nó không có luật nào kiểu "cause này thường do cấu hình kia". Mọi dòng của báo cáo là một quan sát, kèm message key làm bằng chứng. Suy luận về nguyên nhân thuộc về model và người dùng, và được ghi là suy luận, theo kỷ luật bằng chứng ở mục E.7.5.

### C.11.2 Căn Procedure Instance theo scenario kỳ vọng

Muốn nói "bước này thiếu", phải biết message nào ứng với bước nào. Mục này nêu engine lấy phép căn đó từ đâu.

Engine không tự căn. Nó dùng Binding, là kết quả của stage S7 cùng các ghi đè của con người. Lý do: không nên có hai câu trả lời khác nhau cho câu hỏi "message này thuộc bước nào". Điều người xem thấy trên diagram và điều báo cáo nói phải là một.

Hình C11-2 vẽ đầu vào và các lượt của engine. Cách đọc: đi từ trên xuống; mỗi lượt sinh một loại sai lệch của Bảng C11-2.

**Hình C11-2 – Các lượt của deviation engine**

```mermaid
flowchart TD
  IN["Đầu vào: biến thể đã build, tập Binding, instance,<br/>và mọi message của UE trong khoảng của instance"]
  L1["Lượt 1, theo bước: trạng thái, thời điểm, độ trễ, số lần gửi lại"]
  L2["Lượt 2, theo bước: so key IE với expect"]
  L3["Lượt 3, theo cặp bước: kiểm thứ tự"]
  L4["Lượt 4, theo message chưa gán: thừa, hoặc thuộc procedure khác"]
  L5["Lượt 5, theo sự kiện của instance: cause lỗi và timeout"]
  L6["Lượt 6: ghi các giới hạn"]
  OUT["Deviation Report"]
  IN --> L1
  L1 --> L2
  L2 --> L3
  L3 --> L4
  L4 --> L5
  L5 --> L6
  L6 --> OUT
```

Theo Hình C11-2, engine là sáu lượt đơn giản trên dữ liệu đã có. Nó không gọi Wireshark. Thứ duy nhất nó cần ngoài Message Index là giá trị của các key IE, lấy từ Message Detail của các message đã bind.

Vì engine dựa vào Binding, nó chạy lại mỗi khi Binding đổi. Trong binding editor, sau mỗi thao tác ghi đè, báo cáo được tính lại, và lớp sai lệch trên diagram cập nhật. Trace Custodian thấy ngay rằng việc gán một message làm mất một dòng "bước thiếu" và một dòng "message thừa". Khi pack được đóng, báo cáo của thời điểm đó được ghi thành `deviation.json`, theo Bảng C8-6.

Một hệ quả cần nói rõ: chất lượng của báo cáo bằng chất lượng của binding. Một sai lệch dựa trên một binding có căn cứ yếu thì mang độ tin cậy thấp, và báo cáo ghi điều đó ở từng dòng.

### C.11.3 Các loại deviation: bước thiếu, message ngoài scenario, sai thứ tự, cause lỗi, timer, gửi lại, độ trễ

Mục này định nghĩa các loại sai lệch. Tên của mục liệt kê bảy loại đã nêu ở ASB-PSIM-001. Thiết kế chi tiết thêm hai loại: giá trị IE khác mong đợi, và message của procedure khác.

Bảng C11-2 định nghĩa chín loại. Cách đọc: cột "Điều kiện" là luật mà engine áp; cột "Mức" là mức mặc định.

**Bảng C11-2 – Chín loại sai lệch**

| Loại | Điều kiện | Mức |
|---|---|---|
| `missing_step` | Một step `message` không tuỳ chọn, quan sát được, ở trạng thái NO_PACKET với lý do `not_found` | Cảnh báo |
| `extra_message` | Một message của UE, trong khoảng của instance, trên giao diện mà scenario có dùng, không được gán cho bước nào, không thuộc instance khác, và không nằm trong danh sách message nền của họ | Cảnh báo |
| `concurrent_procedure` | Như trên, nhưng message thuộc một Procedure Instance khác của cùng UE | Thông tin |
| `out_of_order` | Hai bước đã bind, trên cùng một giao diện, có thứ tự thời gian ngược với thứ tự của scenario | Cảnh báo |
| `error_cause` | Một message đã bind có `cause_class` là reject; hoặc một message reject của failure signature | Lỗi khi kết thúc procedure; cảnh báo khi không |
| `ie_mismatch` | Một key IE có `expect`, và giá trị thật khác, hoặc IE vắng mặt | Cảnh báo |
| `timeout` | Một điều kiện timeout của failure signature đã khớp | Lỗi |
| `retransmission` | Một message đã bind có bản gửi lại, theo `retrans_of` hoặc cờ `retrans` | Thông tin; cảnh báo khi số lần vượt ngưỡng |
| `latency` | Khoảng thời gian giữa một request và response của nó, hoặc giữa hai bước liền nhau, vượt ngưỡng | Thông tin; cảnh báo khi vượt nhiều lần |

Theo Bảng C11-2, mọi loại đều dựa trên điều quan sát được. Bốn điểm cần giải thích.

**Bước thiếu so với không có gói.** Đây là phân biệt quan trọng nhất của engine. Một bước NO_PACKET có năm lý do, theo Bảng E4-6. Chỉ một lý do là sai lệch: `not_found`, tức giao diện có trong trace của UE mà message thì không. Bốn lý do còn lại nói về giới hạn của trace hoặc của sản phẩm, và đi vào phần `limits` của báo cáo. Hình C11-3 vẽ luật. Cách đọc: đi từ trên xuống.

**Hình C11-3 – Khi nào một bước không có gói là sai lệch**

```mermaid
flowchart TD
  A["Step loại message ở trạng thái NO_PACKET"]
  B{"observable là false?"}
  C{"Giao diện của bước có trong trace của UE?"}
  D{"optional là true?"}
  E{"Bước nằm sau một lỗi đã kết thúc procedure?"}
  N1["Không phải sai lệch"]
  N2["Giới hạn: interface_missing"]
  N3["Không phải sai lệch: bước tuỳ chọn"]
  N4["missing_step, có ghi after_final_error"]
  N5["missing_step"]
  A --> B
  B -->|"Có"| N1
  B -->|"Không"| C
  C -->|"Không"| N2
  C -->|"Có"| D
  D -->|"Có"| N3
  D -->|"Không"| E
  E -->|"Có"| N4
  E -->|"Không"| N5
```

Theo Hình C11-3, nhánh cuối xử lý một trường hợp thường gặp. Khi một Attach bị từ chối ở giữa, mọi bước phía sau đều thiếu. Liệt kê hai mươi dòng "bước thiếu" sẽ che mất dòng duy nhất quan trọng, là cause lỗi. Engine vì vậy đánh dấu các bước thiếu nằm sau một lỗi kết thúc, và giao diện gom chúng thành một dòng: "procedure dừng ở bước này; các bước sau không xảy ra".

**Message nền.** Một số message xuất hiện trong khoảng của bất kỳ procedure nào mà không thuộc nó: message giữ kết nối của GTPv2-C và PFCP, hoặc UE Capability Info Indication. Mỗi họ signature khai một danh sách message nền. Chúng không được báo là thừa.

**So giá trị của key IE.** Trường `expect` của `key_ies`, theo mục D.1.6, là một chuỗi do Content Author viết. Engine so nó với giá trị mà Wireshark hiện cho node có `spec_ie` tương ứng, theo mục D.5.7. Phép so bỏ qua chữ hoa, chữ thường và khoảng trắng thừa, và chấp nhận cả dạng tên lẫn dạng mã số. Bảng C11-3 nêu bốn kết quả. Cách đọc: cột cuối là dấu mà popup vẽ, theo Bảng E4-2.

**Bảng C11-3 – Kết quả so một key IE với giá trị mong đợi**

| Kết quả | Điều kiện | Sai lệch | Dấu trong popup |
|---|---|---|---|
| `match` | IE có mặt; giá trị bằng `expect` | Không | Dấu khớp |
| `mismatch` | IE có mặt; giá trị khác | `ie_mismatch` | Dấu lệch, kèm giá trị mong đợi |
| `absent` | Không node nào ghép được với IE | `ie_mismatch` | Dấu lệch trên dòng của tab Spec |
| `unreadable` | Message bị mã hoá, hoặc dissector không đọc được IE | Không; ghi vào `limits` | Không có dấu |

Theo Bảng C11-3, một key IE không có `expect` không được so; nó chỉ được đánh dấu ngôi sao. Kết quả `unreadable` không bao giờ thành sai lệch: không đọc được không có nghĩa là sai.

Ví dụ ở mục D.1.8 cho thấy cách dùng. Bước s2 của biến thể 3a mong đợi cause là user inactivity. Một S1 Release với cause khác vẫn được bind vào s2, và engine sinh một dòng `ie_mismatch`. Người xem thấy procedure đúng hình dạng nhưng khác lý do.

**Ngưỡng của độ trễ.** Engine ghi độ trễ của mọi bước, dù có vượt ngưỡng hay không; chúng nằm trong phần `steps` của báo cáo. Sai lệch `latency` chỉ được sinh khi vượt ngưỡng. Ngưỡng là cấu hình, theo giao diện, với giá trị khởi đầu do tôi đề xuất: một giây cho cặp request và response giữa các node lõi, và ba giây cho cặp có UE tham gia. Các giá trị này cần được chỉnh theo mạng của Anh. Cách dùng độ trễ đáng tin hơn là so với một instance khác, ở mục sau.

### C.11.4 So sánh hai instance

Câu hỏi hữu ích nhất khi phân tích sự cố thường là: lần hỏng này khác một lần tốt ở đâu. Mục này nêu phép so hai Procedure Instance. Nó phục vụ tool `compare_procedures` của MCP server, và một màn hình của Studio.

Hai instance được so khi chúng đã được bind với cùng một biến thể. Khi đó phép căn có sẵn: bước `s5` của instance này đứng cạnh bước `s5` của instance kia. Không cần thuật toán căn chuỗi nào.

Bảng C11-4 nêu các chiều được so. Cách đọc: mỗi dòng là một loại khác biệt mà phép so báo.

**Bảng C11-4 – Các chiều so sánh giữa hai instance**

| Chiều | So cái gì | Ví dụ khác biệt |
|---|---|---|
| Outcome | Chuỗi `category::reason` | Một bên `success`, một bên `failure` |
| Trạng thái của bước | Trạng thái binding của từng bước | Bước s8 có gói ở bên này, không có ở bên kia |
| Điểm rẽ | Bước đầu tiên mà hai bên khác nhau về trạng thái hoặc về cause | "Hai instance giống nhau tới s9; khác từ s10" |
| Cause | `cause` của các message đã bind | Accept ở bên này, reject với mã 73 ở bên kia |
| Key IE | Giá trị của từng key IE | Loại attach khác nhau |
| Độ trễ | Độ trễ của từng bước, tuyệt đối và theo tỉ lệ | s3 mất 12 mili giây ở bên này, 3 050 ở bên kia |
| Gửi lại | Số lần gửi lại của từng bước | Không ở bên này, hai lần ở bên kia |
| Message thừa | Tập message không gán | Bên kia có thêm một Authentication Failure |

Theo Bảng C11-4, dòng "điểm rẽ" là kết quả đáng giá nhất. Nó thu một procedure dài về một câu: hai lần chạy đi cùng nhau tới đâu, và tách ra ở bước nào. Đó thường là chỗ người phân tích cần nhìn đầu tiên.

Hình C11-4 minh hoạ điểm rẽ của hai instance của biến thể 4g/1a. Cách đọc: hai hàng là hai instance; các ô là các bước của màn hình `session`.

**Hình C11-4 – Điểm rẽ giữa một instance thành công và một instance lỗi**

```mermaid
flowchart LR
  subgraph OKI["Instance A: success"]
    A1["s1, s2<br/>Update Location: accept"]
    A2["s3<br/>Create Session Request"]
    A3["s10<br/>Create Session Response: accept, sau 12 ms"]
    A4["completion<br/>đủ các bước"]
    A1 --> A2
    A2 --> A3
    A3 --> A4
  end
  subgraph KOI["Instance B: failure"]
    B1["s1, s2<br/>Update Location: accept"]
    B2["s3<br/>Create Session Request, gửi lại một lần"]
    B3["s10<br/>Create Session Response: reject, sau 3 050 ms"]
    B4["completion<br/>không xảy ra"]
    B1 --> B2
    B2 --> B3
    B3 --> B4
  end
  A2 -.->|"điểm rẽ"| B2
```

Theo Hình C11-4, hai instance giống nhau ở cập nhật vị trí, và tách ra ở việc tạo phiên: bên B có gửi lại, trả lời chậm, rồi bị từ chối. Phép so báo ba khác biệt đó ở cùng một bước, kèm message key của cả hai bên. Nó không nói vì sao S-GW từ chối.

Ba quy tắc của phép so:

- **Định danh không được so theo giá trị.** Hai instance thường thuộc hai UE, nên IMSI, TEID và địa chỉ IP luôn khác. Phép so bỏ qua các IE thuộc danh mục ở Bảng C9-2, trừ khi cấu trúc của chúng khác: ví dụ một bên gửi IMSI, bên kia gửi GUTI.
- **Chỉ so cùng biến thể.** Hai instance của hai biến thể khác nhau có hai tập bước khác nhau. Phép so từ chối, và nêu lý do. Ngoại lệ là hai biến thể có các bước nối bằng `same_as`: các bước chung được so, các bước riêng được liệt kê.
- **Dùng được giữa hai trace.** Hai instance không cần cùng trace. Đây là cách kiểm một bản sửa: bắt trace trước và sau khi sửa, rồi so. Mục E.7.2 nêu cách tool dùng điều này.

Việc chọn instance "tốt" để so là việc của người dùng, hoặc của model qua tool `list_procedures`. Engine gợi ý một ứng viên: instance có outcome `success` của cùng biến thể, cùng trace, gần nhất về thời gian.

### C.11.5 Lược đồ Deviation Report

Mục này định nghĩa file `deviation.json` của Evidence Pack. Cùng lược đồ là định dạng mà tool `get_deviations` trả về.

Bảng C11-5 nêu các phần của báo cáo. Cách đọc: mỗi dòng là một trường ở gốc.

**Bảng C11-5 – Các phần của Deviation Report**

| Trường | Nội dung | Người dùng chính |
|---|---|---|
| `instance_id`, `variant`, `content_rev`, `manifest_id` | Báo cáo này nói về instance nào, so với bản scenario nào, theo lần giải mã nào | Mọi bên |
| `outcome` | Outcome của instance, chép từ stage Detect | Mọi bên |
| `summary` | Số sai lệch theo loại và theo mức | Dòng tóm tắt của màn hình; tool của MCP |
| `steps` | Một mục cho mỗi bước bind được: trạng thái, thời điểm tương đối, độ trễ, số lần gửi lại, kết quả so key IE | Popup; phép so hai instance |
| `deviations` | Danh sách sai lệch: loại, mức, độ tin cậy, bước, message key, chi tiết | Lớp sai lệch; Reviewer; model |
| `limits` | Những gì engine không xét được, và vì sao | Mọi bên |

Theo Bảng C11-5, báo cáo có hai phần dữ liệu. Phần `steps` là số đo, có cho mọi bước, không phán xét. Phần `deviations` là các phán xét theo luật của Bảng C11-2. Tách hai phần cho phép người dùng báo cáo áp ngưỡng của riêng mình lên số đo.

Lược đồ đầy đủ như sau, ở dạng YAML như Phụ lục Z.2.

```yaml
$schema: https://json-schema.org/draft/2020-12/schema
$id: https://psim.example/schemas/deviation-report-1.json
title: Deviation Report
type: object
required: [schema_version, instance_id, variant, content_rev, manifest_id, outcome, summary, steps, deviations, limits]
additionalProperties: false
properties:
  schema_version: {const: 1}
  instance_id: {type: string, pattern: "^pi-[0-9a-f]{12}-m?[0-9]+$"}
  variant: {type: string}
  content_rev: {type: string}
  manifest_id: {type: string, pattern: "^mf-[0-9a-f]{12}$"}
  outcome: {type: string, pattern: "^(success|failure|late|timeout|incomplete)::.+$"}
  summary:
    type: object
    required: [by_type, by_severity]
    additionalProperties: false
    properties:
      by_type: {type: object, additionalProperties: {type: integer, minimum: 0}}
      by_severity:
        type: object
        additionalProperties: false
        properties:
          error: {type: integer, minimum: 0}
          warning: {type: integer, minimum: 0}
          info: {type: integer, minimum: 0}
  steps:
    type: array
    items:
      type: object
      required: [step, state]
      additionalProperties: false
      properties:
        step: {type: string}
        state: {enum: [BOUND, BOUND_MULTI, CIPHERED, NO_PACKET]}
        t_rel_ms: {type: [number, "null"]}
        since_prev_ms: {type: [number, "null"]}
        response_ms: {type: [number, "null"]}
        retransmissions: {type: integer, minimum: 0}
        ie_results:
          type: array
          items:
            type: object
            required: [ie, expected, result]
            additionalProperties: false
            properties:
              ie: {type: string}
              expected: {type: string}
              actual: {type: [string, "null"]}
              result: {enum: [match, mismatch, absent, unreadable]}
  deviations:
    type: array
    items:
      type: object
      required: [id, type, severity, confidence, message_keys]
      additionalProperties: false
      properties:
        id: {type: string, pattern: "^d[0-9]+$"}
        type: {enum: [missing_step, extra_message, out_of_order, error_cause, ie_mismatch, timeout, retransmission, latency, concurrent_procedure]}
        severity: {enum: [error, warning, info]}
        confidence: {enum: [high, low]}
        step: {type: [string, "null"]}
        message_keys: {type: array, items: {type: string, pattern: "^[0-9]+\\.[0-9]+$"}}
        detail: {type: object}
      allOf:
        - if: {properties: {type: {enum: [extra_message, error_cause, retransmission, out_of_order, ie_mismatch]}}}
          then: {properties: {message_keys: {minItems: 1}}}
        - if: {properties: {type: {enum: [missing_step, ie_mismatch, latency, out_of_order]}}}
          then: {required: [step], properties: {step: {type: string}}}
  limits:
    type: array
    items:
      type: object
      required: [kind]
      additionalProperties: false
      properties:
        kind: {enum: [interface_missing, ciphered, weak_binding, trace_boundary, clock_tolerance, state_unknown]}
        detail: {type: string}
        steps: {type: array, items: {type: string}}
```

Lược đồ diễn đạt hai luật về bằng chứng ngay ở mức dữ liệu. Một sai lệch thuộc các loại nói về message phải có ít nhất một message key. Một sai lệch thuộc các loại nói về bước phải có bước. Một dòng "có lỗi" mà không trỏ được tới gói nào thì không hợp lệ.

Ví dụ dưới đây là báo cáo của instance B ở Hình C11-4, rút gọn còn ba bước.

```json
{
  "schema_version": 1,
  "instance_id": "pi-2086d6d72593-42",
  "variant": "4g/1a",
  "content_rev": "8c1f2ab",
  "manifest_id": "mf-eb691c2e8adc",
  "outcome": "failure::gtpv2.CreateSessionResponse:73",
  "summary": {
    "by_type": {"error_cause": 1, "missing_step": 1, "retransmission": 1, "latency": 1},
    "by_severity": {"error": 1, "warning": 1, "info": 2}
  },
  "steps": [
    {
      "step": "4g/1a/session/s3",
      "state": "BOUND",
      "t_rel_ms": 412.5,
      "since_prev_ms": 3.1,
      "response_ms": 3050.2,
      "retransmissions": 1,
      "ie_results": []
    },
    {
      "step": "4g/1a/session/s10",
      "state": "BOUND",
      "t_rel_ms": 3462.7,
      "since_prev_ms": 3050.2,
      "response_ms": null,
      "retransmissions": 0,
      "ie_results": [
        {
          "ie": "Cause",
          "expected": "Request accepted",
          "actual": "No resources available",
          "result": "mismatch"
        }
      ]
    },
    {
      "step": "4g/1a/completion/s1",
      "state": "NO_PACKET",
      "t_rel_ms": null,
      "since_prev_ms": null,
      "response_ms": null,
      "retransmissions": 0,
      "ie_results": []
    }
  ],
  "deviations": [
    {
      "id": "d1",
      "type": "error_cause",
      "severity": "error",
      "confidence": "high",
      "step": "4g/1a/session/s10",
      "message_keys": ["2210.0"],
      "detail": {"msg_type": "gtpv2.CreateSessionResponse", "cause": "73", "final": true}
    },
    {
      "id": "d2",
      "type": "retransmission",
      "severity": "info",
      "confidence": "high",
      "step": "4g/1a/session/s3",
      "message_keys": ["2184.0", "2201.0"],
      "detail": {"count": 1, "interval_ms": 3000.4}
    },
    {
      "id": "d3",
      "type": "latency",
      "severity": "info",
      "confidence": "high",
      "step": "4g/1a/session/s3",
      "message_keys": ["2184.0", "2210.0"],
      "detail": {"response_ms": 3050.2, "threshold_ms": 1000}
    },
    {
      "id": "d4",
      "type": "missing_step",
      "severity": "warning",
      "confidence": "high",
      "step": "4g/1a/completion/s1",
      "message_keys": [],
      "detail": {"expected": "s1ap.InitialContextSetupRequest", "interface": "S1-MME", "after_final_error": true}
    }
  ],
  "limits": [{"kind": "interface_missing", "detail": "Gx", "steps": ["4g/1a/session/s5", "4g/1a/session/s6"]}]
}
```

Trong ví dụ, mã cause 73 của GTPv2-C có tên là "No resources available" trong bảng giá trị của tshark 4.2.2, và mã 16 là "Request accepted"; hai tên đó đã được **Đã kiểm**. Sai lệch `d4` có `after_final_error`: bước Initial Context Setup Request không xảy ra vì procedure đã dừng. Phần `limits` ghi rằng trace không có Gx, nên hai bước trên Gx không được xét.

**Đã kiểm**: lược đồ hợp lệ theo JSON Schema bản 2020-12; ví dụ trên hợp lệ theo lược đồ; và hai ví dụ cố ý sai, một `error_cause` không có message key và một `missing_step` không có bước, bị từ chối.

Trường `detail` của mỗi sai lệch là một đối tượng mở, có nội dung theo loại. Nó mang số liệu, không mang câu văn. Câu hiển thị cho người, ví dụ "s10 trả lời với cause từ chối", được giao diện dựng từ loại và chi tiết, theo ngôn ngữ đang chọn. Model nhận dữ liệu có cấu trúc và tự diễn đạt.

Ở chế độ `pseudonymized`, báo cáo đi qua privacy filter như mọi file của pack. Giá trị trong `ie_results` là nơi cần chú ý: một key IE có thể là một định danh. Khi đó `actual` mang giá trị giả.

### C.11.6 Giới hạn: NO_PACKET, CIPHERED và giao diện thiếu

Một báo cáo sai lệch dễ bị đọc quá mức. Mục này nêu những gì engine không biết, và cách báo cáo nói điều đó ra.

Nguyên tắc: engine chỉ khẳng định một sai lệch khi trace đủ để khẳng định. Mọi chỗ trace không đủ đi vào phần `limits`, không đi vào phần `deviations`. Bảng C11-6 nêu các loại giới hạn. Cách đọc: cột "Hệ quả" là điều người đọc báo cáo không được suy ra.

**Bảng C11-6 – Các loại giới hạn của Deviation Report**

| Loại | Tình huống | Hệ quả cho người đọc |
|---|---|---|
| `interface_missing` | Trace của UE không có một giao diện mà scenario dùng | Không biết các bước trên giao diện đó có xảy ra không, có lỗi không, có chậm không |
| `ciphered` | Một số bước ở trạng thái CIPHERED | Biết có message, không biết loại, cause và giá trị IE của nó. Một message reject bị mã hoá sẽ không được nhận ra |
| `weak_binding` | Một số bước được bind theo vị trí, theo khoảng thời gian, hoặc khớp yếu | Sai lệch dựa trên các bước đó có độ tin cậy thấp |
| `trace_boundary` | Instance bắt đầu hoặc kết thúc sát đầu hoặc cuối trace | Bước thiếu ở hai đầu có thể chỉ là nằm ngoài trace |
| `clock_tolerance` | Hai bước ở hai điểm bắt gần nhau hơn sai số đồng hồ | Thứ tự và độ trễ giữa hai bước đó không đáng tin |
| `state_unknown` | Trace bắt đầu khi UE đã ở giữa một trạng thái | Các luật dựa trên trạng thái trước đó không xét được |

Theo Bảng C11-6, giới hạn `ciphered` có một hệ quả nặng. Khi NAS bị mã hoá và không có key, một Attach bị từ chối bằng một message NAS sau Security Mode sẽ trông như một Attach dừng giữa chừng. Outcome sẽ là `incomplete`, không phải `failure`. Báo cáo không sai, nhưng nó biết ít hơn. Dòng `limits` nói rõ có bao nhiêu message không đọc được trong khoảng của instance, để không ai kết luận "không có reject" từ việc "không thấy reject".

Ba giới hạn khác thuộc về bản chất của engine, không thuộc về trace:

- **Một UE, một procedure.** Engine nhìn một instance. Nó không thấy rằng một trăm UE cùng bị từ chối trong cùng một phút. Phân tích trên nhiều UE là việc của các truy vấn trên Message Index, qua tool `query_fields`, và nằm ngoài engine.
- **Scenario là chuẩn.** Engine coi scenario là luồng đúng. Nếu scenario sai, hoặc mạng dùng một tuỳ chọn hợp lệ của spec mà scenario không vẽ, engine sẽ báo sai lệch không có thật. Các dòng `extra_message` và `out_of_order` lặp lại ở nhiều trace tốt là dấu hiệu cần sửa nội dung, không phải cần sửa mạng. Nút "báo vấn đề nội dung" ở mục E.5.4 dành cho trường hợp này.
- **Ngưỡng là quy ước.** Ngưỡng của độ trễ và của số lần gửi lại là cấu hình. Một dòng `latency` nói rằng một con số vượt một ngưỡng, không nói rằng mạng có lỗi.

Độ tin cậy của từng sai lệch, ở trường `confidence`, gom các giới hạn lại ở mức từng dòng. Nó là `low` khi sai lệch dựa trên một binding có căn cứ yếu, khi nằm sát biên của trace, hoặc khi phụ thuộc thứ tự giữa hai điểm bắt trong phạm vi sai số đồng hồ. Giao diện vẽ các dòng `low` mờ hơn, và tool của MCP trả trường này để model biết mức chắc chắn của điều nó đang đọc.

Tóm lại, deviation engine biến ba dữ liệu đã có, là scenario, binding và timeline, thành một danh sách quan sát có bằng chứng: chín loại sai lệch, số đo của từng bước, và phép so hai instance với điểm rẽ. Nó không giải thích nguyên nhân, và nó nói rõ những gì trace không cho phép khẳng định. Chương E.7 tiếp theo, theo thứ tự tạo, mô tả MCP server: cách báo cáo này và các dữ liệu khác tới được AI client.
