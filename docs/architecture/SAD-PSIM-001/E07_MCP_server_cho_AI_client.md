# Giải pháp kiến trúc chi tiết — MCP server cho AI client

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — MCP server cho AI client |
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
| Part | 36 of 50 |
| Sections In This Part | §E.7.1 đến §E.7.7 |
| Depends On | C11, C09, B07, E05 |
| Creation Order | 37 of 50 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của part | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Định danh mới trong ví dụ; quy tắc chọn lần phát hiện | D-2: K-01, K-02 | — |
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
| 1.19 | 2026-12-29 | Author Agent (Claude) | Nêu rõ Bảng M-1 thuộc ASB-PSIM-001 | K-07, K-09, K-10 | Platform Architect (Hoan) |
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
## E.7 MCP server cho AI client

Chương này mô tả `psim mcp`: bề mặt mà một AI client dùng để đọc dữ liệu của PSIM khi phân tích một sự cố. Đây là chương chi tiết của giải pháp AI mà Anh đã duyệt ở Phụ lục M của ASB-PSIM-001 v0.2, và là nửa thứ hai của giải pháp đó. Nửa thứ nhất là deviation engine của chương C.11: ứng dụng tự tính "khác ở đâu". Chương này nêu cách kết quả đó, cùng các dữ liệu khác, tới được một model để model giải thích "vì sao".

Ba quyết định của Anh định khung cho chương. X-6: AI nối qua MCP stdio, từ R2. X-8: model được chọn theo loại trace. X-10: Studio không có panel hỏi AI. Chương này không mở lại ba điểm đó. Nó thêm phần chi tiết để implement: tham số của từng tool, giới hạn, mã lỗi, luật của bản nháp, và cấu hình.

Chương có bảy mục. Mục đầu nêu mô hình nối. Hai mục tiếp nêu tool, prompt và resource. Mục thứ tư nêu privacy gate và giới hạn. Mục thứ năm nêu kỷ luật bằng chứng. Mục thứ sáu nêu cấu hình và quy tắc chọn model. Mục cuối nêu audit và kiểm thử.

Về bằng chứng: hướng giải pháp mang nhãn **Anh đã chốt**. Các phát biểu về hành vi của gói `mcp` mang nhãn **Đã kiểm**; tôi đã chạy một server thử và một client thử qua stdio với bản 2.3.0 trong môi trường soạn thảo. Tên tham số, giá trị giới hạn và mã lỗi là **Đề xuất — chờ duyệt**.

### E.7.1 Mô hình nối: `psim mcp` qua stdio, ứng dụng không gọi model

Mục này nêu tiến trình nào chạy ở đâu, ai khởi chạy nó, và nó biết người dùng là ai bằng cách nào.

Mô hình có bốn điểm, theo AD-17:

- **Một subcommand.** `psim mcp` là một lệnh của CLI `psim`, cạnh `psim ingest` hay `psim bind`. Nó chạy một MCP server qua stdio: đọc message JSON-RPC từ stdin, ghi trả lời ra stdout.
- **AI client khởi chạy server.** Với stdio, server là tiến trình con của client. PSIM chạy trên máy chủ on-prem, còn AI client chạy trên máy của kỹ sư. Vì vậy lệnh mà client chạy là một lệnh từ xa: `ssh` tới máy chủ, hoặc `docker exec -i` vào container `api`. Kênh vẫn là stdin và stdout của tiến trình đó.
- **Ứng dụng không gọi model.** Model thuộc về AI client. PSIM không có khoá API của nhà cung cấp model nào, không có cấu hình model, và không có mã gọi model. Tính năng sampling của MCP, cho phép server nhờ model của client sinh văn bản, không được dùng.
- **Không có logic riêng.** MCP server là inbound adapter thứ ba của bounded context AI Access, cạnh REST API và CLI, theo mục B.4.2. Mỗi tool gọi một use case đã có. Điều tool thêm vào là privacy gate, giới hạn kích thước và audit.

Hình E7-1 vẽ vòng đời của một phiên. Cách đọc: đi từ trên xuống; phiên bắt đầu khi AI client chạy lệnh, và kết thúc khi stdin đóng.

**Hình E7-1 – Vòng đời của một phiên MCP**

```mermaid
sequenceDiagram
  autonumber
  participant C as AI client trên máy của kỹ sư
  participant H as Máy chủ PSIM qua SSH
  participant M as psim mcp
  participant A as Use case và privacy gate
  participant L as Audit log
  C->>H: Chạy lệnh từ xa, kèm token trong biến môi trường
  H->>M: Khởi chạy tiến trình với tham số của phiên
  M->>A: Kiểm token, lấy người dùng, vai và quyền của token
  M->>L: Ghi sự kiện mở phiên
  C->>M: Hỏi danh sách tool, prompt và resource
  M-->>C: Danh sách kèm lược đồ vào và ra
  loop Mỗi lời gọi tool
    C->>M: Gọi tool với tham số
    M->>A: Gọi use case, rồi lọc và cắt kết quả
    A-->>M: Kết quả đã qua privacy gate
    M->>L: Ghi lời gọi
    M-->>C: Kết quả có cấu trúc
  end
  C->>M: Đóng stdin
  M->>L: Ghi sự kiện đóng phiên
```

Theo Hình E7-1, danh tính của phiên được xác định một lần, ở bước 3, trước mọi lời gọi tool. Nó đến từ lúc khởi chạy, không đến từ nội dung của giao thức. Đây là một lựa chọn có chủ ý. **Đã kiểm:** client của SDK 2.3.0 mở phiên bằng bước initialize và thoả thuận revision 2025-11-25. ASB-PSIM-001 đã ghi rằng revision 2026-07-28 bỏ bước đó. Vì server không dựa vào trạng thái nào do bước mở phiên tạo ra, nó chạy được với cả hai kiểu client.

**Danh tính.** Tài khoản SSH không đủ để biết người dùng PSIM là ai, vì nhiều người có thể dùng chung một tài khoản hệ thống. Tôi đề xuất một token riêng cho MCP:

- Admin tạo token trong Studio, cho một người dùng và một AI client cụ thể. Token mang: người dùng, vai, các giá trị `model_locality` được phép, và hạn dùng.
- Ứng dụng chỉ lưu bản băm của token. Giá trị được hiện một lần, lúc tạo.
- Token được truyền qua biến môi trường `PSIM_MCP_TOKEN`, không qua tham số dòng lệnh, vì tham số dòng lệnh hiện trong danh sách tiến trình của máy chủ.
- Token chỉ được cấp cho người có vai Trace Custodian hoặc Reviewer, theo mục B.2.1. Các tool đọc Message Index và Procedure Instance, là dữ liệu mà một Viewer không thấy.
- Quyền của phiên là quyền của người dùng đó trên từng trace, và không bao giờ rộng hơn.

**Kỷ luật của stdout.** Với stdio, stdout chỉ được chứa message của giao thức. Một dòng log lọt ra stdout làm hỏng phiên. `psim mcp` vì vậy ghi log ra stderr và ra file, và có một kiểm thử riêng cho điều này ở mục E.7.7.

**Tiến trình.** Mỗi phiên là một tiến trình trong container `api`, sống cùng phiên. Container này không có Wireshark, không đọc được Trace Vault, và chỉ giữ khoá công khai của Key Store, theo Bảng B4-4 và mục G.1.3. Khi một tool cần message detail chưa có sẵn, nó gửi một job cho `worker` qua cùng use case mà Studio dùng. Nó không giữ dữ liệu nào ngoài bộ nhớ đệm của chính phiên. Tài khoản cơ sở dữ liệu của nó chỉ có quyền đọc, cộng quyền ghi vào hai bảng: bản nháp chú thích và audit. Nó không có quyền đọc Key Store, và thư mục của Trace Vault không được gắn vào đường mà nó thấy.

**Thư viện.** Gói `mcp`, dòng 2.x, được pin ở mục B.6.2. **Đã kiểm** với bản 2.3.0: lớp server có tên `MCPServer`; tên cũ `FastMCP` của dòng 1.x không còn dùng được. Một tool trả về một model của Pydantic thì danh sách tool mang lược đồ đầu ra, và kết quả mang dữ liệu có cấu trúc cạnh phần văn bản.

### E.7.2 Bộ tool: triage, chẩn đoán, tham chiếu, ghi nhận

Mục này định nghĩa mười một tool của Bảng M-1 trong ASB-PSIM-001, ở mức đủ để implement. Nguyên tắc thiết kế là: tóm tắt trước, chi tiết theo yêu cầu. Một model đọc ít mà đủ thì trả lời tốt hơn một model bị đổ cả trace vào ngữ cảnh.

Hình E7-2 vẽ bốn nhóm tool như một cái phễu. Cách đọc: đi từ trái sang phải, mỗi nhóm thu hẹp phạm vi mà nhóm sau nhìn vào.

**Hình E7-2 – Bốn nhóm tool và thứ tự dùng thông thường**

```mermaid
flowchart LR
  subgraph T["Triage: tìm chỗ cần nhìn"]
    T1["list_traces"]
    T2["list_ues"]
    T3["list_procedures"]
    T1 --> T2
    T2 --> T3
  end
  subgraph D["Chẩn đoán: nhìn một instance"]
    D1["get_procedure"]
    D2["get_deviations"]
    D3["compare_procedures"]
    D4["get_message"]
    D5["query_fields"]
  end
  subgraph R["Tham chiếu: luồng đúng và nghĩa của spec"]
    R1["get_scenario"]
    R2["lookup_spec"]
  end
  subgraph W["Ghi nhận: bản nháp"]
    W1["propose_annotation"]
  end
  T3 --> D1
  T3 --> D2
  D2 --> D4
  D2 --> D3
  D1 --> D5
  D4 --> R2
  D1 --> R1
  D3 --> W1
  R2 --> W1
```

Theo Hình E7-2, nhóm triage trả về bảng ngắn, nhóm chẩn đoán trả về một instance, và chỉ `get_message` đi tới mức IE. Model không bao giờ phải đọc một message mà nó chưa có lý do để đọc.

Bảng E7-1 nêu tham số và kết quả của từng tool. Cách đọc: tham số có dấu hỏi là tuỳ chọn; mọi tool dạng danh sách còn nhận `limit` và `cursor`, theo mục E.7.4.

**Bảng E7-1 – Mười một tool của `psim mcp`**

| Nhóm | Tool | Tham số chính | Kết quả |
|---|---|---|---|
| Triage | `list_traces` | `trace_class?`, `status?` | Mã trace, tên, loại, các giao diện có mặt, số message, khoảng thời gian, tóm tắt về mã hoá: số ngữ cảnh NAS đọc được và số kết nối TLS theo trạng thái |
| Triage | `list_ues` | `trace`, `outcome?` | Mã UE Context, các định danh giả theo loại, số Procedure Instance theo category của outcome, cờ liên kết yếu |
| Triage | `list_procedures` | `trace`, `ue?`, `family?`, `variant?`, `outcome?`, `min_confidence?`, `from?`, `to?` | Mã instance, UE, họ, biến thể, outcome, điểm tin cậy, thời điểm bắt đầu, thời lượng, `coverage`, số message mã hoá |
| Chẩn đoán | `get_procedure` | `trace`, `instance` | Bảng từng bước của biến thể: trạng thái binding và lý do, `method`, message key, thời điểm tương đối, độ trễ, giá trị của key IE; bảng gán vai |
| Chẩn đoán | `get_deviations` | `trace`, `instance`, `include_steps?` | Deviation Report theo mục C.11.5: `summary`, `deviations`, `limits`; phần `steps` chỉ kèm khi được yêu cầu |
| Chẩn đoán | `compare_procedures` | `a`, `b`: mỗi bên gồm `trace` và `instance` | Kết quả so theo Bảng C11-4: điểm rẽ, rồi khác biệt theo từng chiều |
| Chẩn đoán | `get_message` | `trace`, `message`, `path?`, `depth?` | Thông tin frame và cây IE rút gọn: nhãn, tên field, chất lượng, IE của spec đã ghép |
| Chẩn đoán | `query_fields` | `trace`, `select`, `where?`, `group_by?`, `order_by?` | Bảng từ Message Index, có trần số dòng |
| Tham chiếu | `get_scenario` | `variant`, `screen?` | Luồng mong đợi: bước, loại, hai đầu, giao diện, `msg_type`, key IE cùng `expect`, tham chiếu spec |
| Tham chiếu | `lookup_spec` | `spec_key?`, hoặc `protocol` cùng `message?`, `ie?`, `cause?` | Cấu trúc của message theo Spec Entry; tên và phân loại của một cause; clause nguồn |
| Ghi nhận | `propose_annotation` | `trace`, `instance`, `target`, `statements` | Mã của bản nháp, hoặc lỗi nêu rõ luật nào bị vi phạm |

Theo Bảng E7-1, mười tool chỉ đọc. Chúng được khai với gợi ý "chỉ đọc" của MCP, để AI client có thể cho chạy mà không hỏi người dùng từng lần; **Đã kiểm:** gợi ý này tới được client trong danh sách tool. Tool thứ mười một ghi, và chỉ ghi một bản nháp. Sáu điểm cần giải thích thêm.

**Instance của lần chạy nào.** Một trace có thể có nhiều Decode Manifest, và mỗi manifest có thể có nhiều lần phát hiện. `list_procedures` trả instance của lần phát hiện hiện hành, thuộc manifest mới nhất. Mã instance chứa mã của lần phát hiện, theo AD-21, nên nó chỉ trỏ tới một instance trong cả hệ thống. Một bản nháp chú thích viết tuần trước vẫn mở đúng instance của nó, dù signature đã đổi và trace đã được phát hiện lại.

**Instance chưa được bind.** `get_procedure` và `get_deviations` cần Binding. Một instance mà chưa ai chuẩn bị pack thì chưa có tập Binding đã lưu. Khi đó tool chạy phép bind tự động của stage S7 trong bộ nhớ, không ghi lại, và đánh dấu kết quả là `binding_origin: auto`. Phép bind là xác định, nên hai lời gọi cho cùng kết quả. Khi instance đã có một binding set đang soạn hoặc một pack, tool dùng bản đó, và ghi rõ nguồn.

**`query_fields` không nhận SQL.** Tool này cho model đặt câu hỏi ngoài một instance, ví dụ: có bao nhiêu Attach Reject trong trace, theo cause. Nó nhận một truy vấn có cấu trúc, không nhận một chuỗi SQL. Cột chọn được nằm trong một danh sách cho phép, lấy từ lược đồ Message Record ở mục C.5.1. Điều kiện dùng năm phép: bằng, thuộc tập, trong khoảng, có tiền tố, và tồn tại. Lý do có hai. Một chuỗi SQL từ model là một lối tiêm lệnh. Và một truy vấn tự do có thể đi vòng qua privacy gate, ví dụ bằng cách lấy từng chữ số của một định danh.

**`lookup_spec` trả cấu trúc, không trả văn bản của spec.** Kết quả là tên IE, sự có mặt, kiểu, và số clause. Nó không chép lời văn của 3GPP. Giới hạn này đi cùng quyết định về bản quyền còn chờ ở mục D.5.8.

**`get_scenario` không chạm vào trace.** Nó đọc Scenario Pack, là nội dung biên soạn. Kết quả của nó không cần qua privacy gate.

**Đường dẫn cho con người.** Mỗi kết quả có message key hoặc mã bước đều kèm một deep link theo mục B.7.5. Kỹ sư bấm vào để mở đúng popup đó trong trình duyệt và tự xem. Model chỉ ra chỗ; con người kiểm chỗ đó bằng mắt mình.

### E.7.3 MCP prompt và resource

Ngoài tool, MCP có hai loại đối tượng nữa. Prompt là một quy trình soạn sẵn mà người dùng chọn trong AI client. Resource là dữ liệu tham chiếu mà client có thể nạp vào ngữ cảnh. Mục này nêu PSIM dùng hai loại đó ra sao.

**Prompt.** Một kỹ sư không nên phải nhớ thứ tự gọi tool. Ba prompt đóng gói ba quy trình thường gặp. Bảng E7-2 liệt kê chúng. Cách đọc: cột "Quy trình" là thứ tự các bước mà văn bản của prompt yêu cầu model làm.

**Bảng E7-2 – Ba MCP prompt**

| Prompt | Tham số | Quy trình |
|---|---|---|
| `analyse_failed_procedure` | `trace`, `instance` | Gọi `get_deviations`; đọc các dòng mức lỗi trước; gọi `get_message` cho message mang cause; gọi `lookup_spec` cho cause đó; đọc `limits`; trả lời theo ba nhãn bằng chứng |
| `compare_good_and_bad` | `trace`, `instance`, `reference?` | Nếu không có `reference`, gọi `list_procedures` để tìm một instance `success` của cùng biến thể; gọi `compare_procedures`; nêu điểm rẽ trước, rồi các khác biệt |
| `explain_step` | `variant`, `step`, `trace?`, `instance?` | Gọi `get_scenario`; gọi `lookup_spec` cho message của bước; nếu có instance, gọi `get_procedure` và `get_message` để dẫn giá trị thật |

Theo Bảng E7-2, mỗi prompt kết thúc bằng cùng một yêu cầu về hình thức trả lời: mọi quan sát kèm message key, mọi suy luận được gọi là suy luận, và mọi chỗ trace không cho biết được nói ra. Mục E.7.5 định nghĩa ba nhãn đó. **Đã kiểm:** một prompt có tham số, khai bằng decorator của SDK, được client liệt kê và lấy về đúng văn bản.

Văn bản của prompt nằm trong mã nguồn của adapter, có đánh phiên bản, và là đối tượng của review như mọi nội dung khác. Một thay đổi về lời của prompt có thể đổi cách model làm việc, nên nó không phải là một thay đổi nhỏ.

**Resource.** Bảng E7-3 nêu các resource. Cách đọc: URI có phần trong ngoặc nhọn là một mẫu; client điền giá trị.

**Bảng E7-3 – Resource của `psim mcp`**

| URI | Nội dung |
|---|---|
| `psim://guide` | Hướng dẫn ngắn cho model: bốn trạng thái binding, dạng của outcome, chín loại sai lệch, ba nhãn bằng chứng |
| `psim://catalog` | Danh sách 53 biến thể: mã, tên, case, các màn hình |
| `psim://scenario/{gen}/{variant}` | Luồng mong đợi của một biến thể, ở dạng bảng |
| `psim://spec/{spec_key}` | Một Spec Entry rút gọn |

Theo Bảng E7-3, mọi resource đều thuộc content plane. Không resource nào mang dữ liệu của trace, và đây là một luật, không phải một sự tình cờ. Một AI client có thể nạp resource vào ngữ cảnh mà không có một lời gọi rõ ràng của model, và có thể giữ lại chúng. Dữ liệu dẫn xuất từ trace vì vậy chỉ đi qua tool: mỗi lần đi là một lời gọi, có tham số, có giới hạn, và có một dòng audit. **Đã kiểm:** một resource theo mẫu URI được client liệt kê và đọc được.

Server còn gửi một đoạn chỉ dẫn ngắn khi client kết nối, qua trường `instructions` của MCP. Đoạn này lặp lại ba điều: số liệu phải lấy từ tool; quan sát phải kèm message key; NO_PACKET và CIPHERED nghĩa là không biết, không nghĩa là không xảy ra.

### E.7.4 Privacy gate, giới hạn kích thước và phân trang

MCP server là đường duy nhất đưa dữ liệu dẫn xuất từ trace tới một model. Mục này nêu ba lớp kiểm soát trên đường đó: lọc định danh, cắt kích thước, và chia trang.

Hình E7-3 vẽ đường đi của một kết quả. Cách đọc: đi từ trên xuống; kết quả chỉ rời tiến trình ở ô cuối.

**Hình E7-3 – Đường đi của một kết quả tool qua privacy gate**

```mermaid
flowchart TD
  A["Lời gọi tool từ AI client"]
  B["Kiểm tham số theo lược đồ"]
  C["Kiểm quyền: vai, trace, và luật chọn model"]
  D["Đổi định danh giả trong tham số về giá trị thật"]
  E["Gọi use case"]
  F["Privacy filter lớp 1: thay theo danh mục field"]
  G["Privacy filter lớp 2: quét bằng định danh của UE"]
  H{"Lớp 2 thấy giá trị thật?"}
  I["Cắt theo giới hạn, ghi phần bị bỏ"]
  J["Ghi audit"]
  K["Trả kết quả"]
  X["Trả lỗi privacy_blocked, ghi audit"]
  A --> B
  B --> C
  C --> D
  D --> E
  E --> F
  F --> G
  G --> H
  H -->|"Không"| I
  H -->|"Có"| X
  I --> J
  J --> K
```

Theo Hình E7-3, privacy gate là privacy filter của chương C.9, đặt ở lối ra "kết quả tool của MCP" của Bảng C9-5. Nó có bốn tính chất riêng ở lối ra này.

- **Luôn là `pseudonymized`.** Không có chế độ `raw` qua MCP, kể cả khi người dùng có vai được mở pack `raw`. Quyền xem dữ liệu thật là quyền của một người trước một màn hình, không phải quyền của một model.
- **Lọc cả hai chiều.** Model chỉ biết các giá trị giả, nên nó gửi giá trị giả trong tham số. Gate đổi chúng về giá trị thật trước khi truy vấn. Một tham số trông giống định danh thật thì bị từ chối. Cách này giữ định danh thật khỏi cuộc hội thoại: nếu kỹ sư cần tìm một thuê bao theo số thật, họ tìm trong Studio, lấy mã UE Context, rồi đưa mã đó cho AI client.
- **Thời gian tương đối.** Thời điểm được trả theo cách dịch thời gian của mục C.9.4, và theo khoảng cách tới đầu của instance.
- **Lỗi thì chặn.** Nếu lớp quét thứ hai thấy một giá trị thật trong kết quả, tool trả lỗi, không trả kết quả đã sửa. Một lần chặn là một lỗi của danh mục field, và cần được sửa ở danh mục.

**Hex.** ASB-PSIM-001 nói hai điều về hex: Bảng M-1 nói "mặc định không kèm hex", còn mục M.5 nói hex không bao giờ được trả về. Thiết kế chi tiết giữ điều thứ nhất làm hợp đồng, và đặt cấu hình mặc định theo điều thứ hai. `get_message` có tham số `include_bytes`. Tham số này chỉ có tác dụng khi Admin bật `allow_bytes` cho token; mặc định là tắt. Khi bật, byte trả về là byte đã che theo mục C.9.4, chỉ của nhánh được hỏi, tối đa 256 byte. Lý do của mặc định: một model hiếm khi cần byte, và deep link cho con người xem byte trong popup.

**Ba thứ không bao giờ được trả**, ở mọi cấu hình: key và key log; nội dung người dùng thuộc lớp D của Bảng C9-1; và byte của trace gốc.

**Giới hạn kích thước.** Ngữ cảnh của model có hạn, và một kết quả quá dài đẩy các kết quả trước đó ra ngoài. Bảng E7-4 nêu các giới hạn. Cách đọc: cột "Mặc định" là giá trị khi model không nêu `limit`; cột "Trần" là giá trị lớn nhất mà model xin được.

**Bảng E7-4 – Giới hạn của kết quả tool**

| Đối tượng | Mặc định | Trần | Khi vượt |
|---|---|---|---|
| Số dòng của tool dạng danh sách | 50 | 200 | Trả trang đầu, kèm `next_cursor` |
| Số dòng của `query_fields` | 100 | 200 | Như trên; gợi ý dùng `group_by` |
| Độ sâu cây của `get_message` | 3 mức | 8 mức | Nhánh sâu hơn được thay bằng số node con |
| Số node của `get_message` | 200 | 400 | Cắt theo thứ tự của cây; ghi số node bị bỏ |
| Độ dài một giá trị chuỗi | 256 ký tự | 256 ký tự | Cắt, kèm dấu hiệu đã cắt |
| Kích thước một kết quả | 24 KB | 48 KB | Cắt ở ranh giới dòng hoặc node; `truncated` là đúng |
| Thời gian chạy một truy vấn | 5 giây | 5 giây | Lỗi `limit_exceeded` |

Theo Bảng E7-4, mọi phép cắt đều được nói ra. Kết quả mang `truncated`, và một mục `omitted` nêu cái gì bị bỏ và bao nhiêu. Model vì vậy biết nó đang đọc một phần, và biết cách xin phần còn lại: tham số `path` của `get_message` lấy riêng một nhánh, và `cursor` lấy trang kế. Các con số là giá trị khởi đầu; chúng cần được chỉnh sau khi thử với AI client mà Anh chọn.

**Phân trang.** Con trỏ trang là một chuỗi mà model không cần hiểu. Bên trong, nó mang truy vấn, vị trí, và revision của dữ liệu, có chữ ký. Thứ tự của các dòng là cố định: theo thời gian, rồi theo mã. Khi dữ liệu đổi giữa hai trang, ví dụ vì một binding set vừa được sửa, con trỏ cũ bị từ chối với lỗi `cursor_expired`, để model không ghép hai nửa của hai trạng thái khác nhau.

**Phong bì chung.** Mọi kết quả có cùng các trường ở gốc: phần dữ liệu; `next_cursor`; `truncated` và `omitted`; `limits`, là các giới hạn của trace theo Bảng C11-6; và `privacy`, luôn là `pseudonymized`. Trường `limits` có ở mọi tool chẩn đoán, không chỉ ở `get_deviations`. Một model đọc bảng bước của một instance cũng cần biết trace không có S11.

**Lỗi.** Bảng E7-5 nêu các mã lỗi của tool. Cách đọc: mã là ổn định và dành cho model; thông điệp đi kèm nói bằng lời điều cần làm khác đi.

**Bảng E7-5 – Mã lỗi của tool**

| Mã | Ý nghĩa | Model nên làm gì |
|---|---|---|
| `invalid_argument` | Tham số sai kiểu, thiếu, hoặc trông giống định danh thật | Sửa tham số |
| `not_found` | Trace, instance, message hoặc bước không tồn tại, hoặc người dùng không được thấy | Gọi tool dạng danh sách để lấy mã đúng |
| `not_ready` | Trace chưa qua stage cần thiết | Báo cho người dùng |
| `trace_not_allowed` | Luật chọn model không cho phiên này mở trace này | Báo cho người dùng; không thử lại |
| `limit_exceeded` | Truy vấn quá nặng | Thu hẹp bằng `where` hoặc `group_by` |
| `cursor_expired` | Dữ liệu đã đổi từ trang trước | Gọi lại từ trang đầu |
| `evidence_required` | Bản nháp thiếu bằng chứng hoặc dẫn mã không có thật | Sửa bản nháp; không bịa mã |
| `privacy_blocked` | Privacy gate chặn kết quả | Báo cho người dùng |

Theo Bảng E7-5, không mã nào phân biệt "không tồn tại" với "không được thấy". Một model, hoặc người đứng sau nó, không dò được sự tồn tại của một trace qua thông báo lỗi. **Đã kiểm:** một lỗi được báo bằng lớp `ToolError` của SDK thì thông điệp tới client nguyên văn, với cờ lỗi bật. Một exception khác thì client chỉ nhận một câu chung có tên tool, không có chi tiết. Hành vi thứ hai là điều mong muốn: lỗi bất ngờ không làm lộ đường dẫn hay câu truy vấn.

### E.7.5 Kỷ luật bằng chứng và bản nháp chú thích

RTA-PSIM-001 ghi nhận điểm yếu của model là kết luận nhân quả, không phải việc đọc số liệu. Mục này nêu cách thiết kế giữ ranh giới giữa điều trace cho thấy và điều model nghĩ.

**Ba nhãn bằng chứng.** Mọi phát biểu trong một chẩn đoán thuộc một trong ba loại ở Bảng E7-6. Cách đọc: cột "Phải kèm" là điều kiện để phát biểu được coi là hợp lệ.

**Bảng E7-6 – Ba nhãn bằng chứng của một chẩn đoán**

| Nhãn | Nghĩa | Phải kèm |
|---|---|---|
| `observed`, quan sát được | Điều đọc được trực tiếp từ trace hoặc từ Deviation Report | Ít nhất một message key, hoặc mã của một sai lệch |
| `inferred`, suy luận | Điều model kết luận từ các quan sát | Các quan sát mà nó dựa vào |
| `not_in_trace`, không có trong trace | Điều trace không cho biết | Mục `limits` hoặc mã lý do của bước liên quan |

Theo Bảng E7-6, nhãn thứ ba quan trọng ngang hai nhãn đầu. Một chẩn đoán tốt nói "trace không có S6a, nên không biết HSS trả lời gì". Một chẩn đoán tồi im lặng về điều đó, hoặc tệ hơn, đoán.

Server hỗ trợ kỷ luật này bằng bốn cách. Mọi dòng dữ liệu nó trả đều mang mã để dẫn. Các bước NO_PACKET và CIPHERED được trả về rõ ràng, kèm mã lý do của Bảng E4-6, không bị bỏ khỏi bảng. Mọi kết quả chẩn đoán mang `limits`. Và ba prompt cùng đoạn `instructions` yêu cầu ba nhãn.

Một giới hạn cần nói thẳng: server không kiểm được lời mà model nói với kỹ sư trong AI client. Cuộc hội thoại nằm ngoài ứng dụng. Chỗ duy nhất server ép được kỷ luật là chỗ model muốn ghi lại một điều vào PSIM. Vì vậy luật được đặt ở đó.

**Luật của `propose_annotation`.** Một bản nháp là một danh sách phát biểu, mỗi phát biểu có nhãn, lời, và bằng chứng. Ví dụ:

```json
{
  "trace": "3f9a0c11d2e7",
  "instance": "pi-2086d6d72593-42",
  "target": "step:4g/1a/session/s10",
  "statements": [
    {
      "label": "observed",
      "text": "S-GW trả lời Create Session Request với cause 73, sau 3 050 ms và một lần gửi lại.",
      "evidence": ["message:2210.0", "message:2184.0", "deviation:d1", "deviation:d3"]
    },
    {
      "label": "not_in_trace",
      "text": "Trace không có Gx, nên không biết PCRF có tham gia hay không.",
      "evidence": ["limit:interface_missing:Gx"]
    },
    {
      "label": "inferred",
      "text": "Độ trễ và cause gợi ý S-GW hoặc P-GW thiếu tài nguyên tại thời điểm đó.",
      "evidence": ["deviation:d1", "deviation:d3"]
    }
  ]
}
```

Bảng E7-7 nêu các luật mà server kiểm trước khi nhận. Cách đọc: một luật bị vi phạm làm cả bản nháp bị từ chối, với mã lỗi ở cột cuối.

**Bảng E7-7 – Luật kiểm một bản nháp chú thích**

| # | Luật | Mã lỗi khi vi phạm |
|---|---|---|
| 1 | `target` là một bước của biến thể đã bind, một message của instance, hoặc cả instance | `not_found` |
| 2 | Mỗi phát biểu có một trong ba nhãn | `invalid_argument` |
| 3 | Mỗi phát biểu có ít nhất một bằng chứng | `evidence_required` |
| 4 | Mỗi message key tồn tại trong trace và thuộc UE của instance | `evidence_required` |
| 5 | Mỗi mã sai lệch và mỗi mục giới hạn có trong Deviation Report hiện tại của instance | `evidence_required` |
| 6 | Phát biểu `observed` dẫn ít nhất một message key hoặc một mã sai lệch, không chỉ dẫn một giới hạn | `evidence_required` |
| 7 | Lời văn qua được phép kiểm riêng tư của chú thích, theo mục E.5.5 | `privacy_blocked` |
| 8 | Bản nháp không dài quá 2 000 ký tự, và instance không có quá 20 bản nháp đang chờ | `limit_exceeded` |

Theo Bảng E7-7, các luật 3 đến 6 kiểm sự tồn tại của bằng chứng, không kiểm sự đúng đắn của lập luận. Server không biết liệu cause 73 có thật sự do thiếu tài nguyên hay không. Nó chỉ bảo đảm rằng một người đọc bản nháp có thể bấm vào từng dẫn chứng và tự xét. Việc xét là của người đó.

Hình E7-4 vẽ đường đi của một bản nháp. Cách đọc: đi từ trên xuống; phần vòng đời sau khi vào hộp chờ đã được vẽ ở Hình E5-3 và không lặp lại ở đây.

**Hình E7-4 – Từ lời gọi `propose_annotation` tới hộp chờ**

```mermaid
sequenceDiagram
  autonumber
  participant E as Kỹ sư
  participant C as AI client và model
  participant M as psim mcp
  participant S as Studio
  participant R as Người chấp nhận
  E->>C: Yêu cầu lưu kết luận
  C->>M: propose_annotation với các phát biểu và bằng chứng
  M->>M: Kiểm tám luật
  alt Có luật bị vi phạm
    M-->>C: Lỗi nêu luật và mã không hợp lệ
    C-->>E: Báo lại, hoặc sửa rồi gửi lại
  else Hợp lệ
    M->>S: Ghi bản nháp, origin ai_draft, status pending
    M-->>C: Mã của bản nháp và deep link tới hộp chờ
    S-->>R: Bản nháp hiện trong hộp chờ của instance
    R->>S: Đọc từng dẫn chứng, rồi chấp nhận, sửa hoặc bỏ
  end
```

Theo Hình E7-4, bản nháp không bao giờ đi thẳng từ model tới popup. Nó dừng ở hộp chờ, theo nguyên tắc N4. Bản nháp gắn với instance, không gắn với một binding set, nên nó vẫn có chỗ ở khi chưa ai chuẩn bị pack; binding set nào của instance đó cũng thấy nó. Bản ghi của bản nháp còn mang mã phiên, người dùng của phiên, và giá trị `model_locality` đã khai. Khi bản nháp được chấp nhận, chú thích giữ `origin` là `ai_draft`, theo mục C.8.4.

Một chi tiết về hành vi: `propose_annotation` chỉ được gọi khi kỹ sư yêu cầu lưu. Văn bản của ba prompt nói rõ điều đó. Tool được khai là có ghi, nên AI client hỏi người dùng trước khi chạy nó. Tham số khởi chạy `--read-only` gỡ hẳn tool này khỏi danh sách, cho các phiên chỉ cần đọc.

### E.7.6 Quy tắc chọn model và cấu hình AI client

Mục này nêu cách quy tắc X-8 được thực thi ở lúc khởi chạy, và một AI client được cấu hình ra sao.

Quy tắc đã nêu ở Bảng C9-6: trace `lab` dùng được với mọi model; trace `real` chỉ dùng với model cục bộ, trừ khi Trace Custodian của trace đó cho phép riêng. Mục C.9.5 cũng đã nói thẳng mức bảo đảm: ứng dụng không gọi model, nên nó không tự biết model nào đang ở đầu kia. Điều nó làm được là bắt phiên phải khai, giới hạn điều được khai, và ghi lại.

Bảng E7-8 nêu tham số khởi chạy. Cách đọc: tham số bắt buộc thiếu thì tiến trình thoát ngay, trước khi nhận lời gọi nào.

**Bảng E7-8 – Tham số khởi chạy của `psim mcp`**

| Tham số | Bắt buộc | Ý nghĩa |
|---|---|---|
| Biến môi trường `PSIM_MCP_TOKEN` | Có | Token do Admin cấp; xác định người dùng, vai, và các giá trị `model_locality` được phép |
| `--model-locality local` hoặc `cloud` | Có | Lời khai về nơi model của phiên chạy. Phải nằm trong các giá trị mà token cho phép |
| `--model-name <tên>` | Không | Tên model, do người dùng khai, chỉ để ghi vào audit và vào bản nháp |
| `--traces <mã,...>` | Không | Thu hẹp phiên về một số trace |
| `--read-only` | Không | Gỡ `propose_annotation` |
| `--lang vi` hoặc `en` | Không | Ngôn ngữ của văn bản prompt và của `psim://guide` |

Theo Bảng E7-8, lời khai `model_locality` có hai chốt. Token giới hạn điều được khai: một AI client mà Admin biết là dùng model cloud nhận một token chỉ cho phép `cloud`. Và giá trị đã khai quyết định trace nào mở được. **Đã kiểm:** một tham số dòng lệnh riêng đọc được trước khi server của SDK chạy, và một tool từ chối được một trace theo giá trị đó.

Hình E7-5 vẽ luật mở trace. Cách đọc: đi từ trên xuống; luật được xét ở mọi lời gọi tool có tham số `trace`, không chỉ ở lời gọi đầu.

**Hình E7-5 – Phiên MCP có mở được một trace hay không**

```mermaid
flowchart TD
  A["Lời gọi tool có tham số trace"]
  B{"Người dùng của token được thấy trace?"}
  C{"trace_class là lab?"}
  D{"Phiên khai model_locality là local?"}
  E{"Trace Custodian đã cho phép model cloud cho trace này?"}
  OK["Được: tiếp tục tới use case"]
  N1["Lỗi not_found"]
  N2["Lỗi trace_not_allowed"]
  A --> B
  B -->|"Không"| N1
  B -->|"Có"| C
  C -->|"Có"| OK
  C -->|"Không"| D
  D -->|"Có"| OK
  D -->|"Không"| E
  E -->|"Có"| OK
  E -->|"Không"| N2
```

Theo Hình E7-5, một phiên khai `cloud` vẫn làm việc được với mọi trace lab, và với các trace thật đã được cho phép riêng. Việc cho phép là một thao tác của Trace Custodian trong Studio, có lý do, có hạn dùng, và sinh audit event. `list_traces` của một phiên `cloud` không liệt kê các trace thật chưa được cho phép; model không biết chúng tồn tại.

Điều còn rời mạng nội bộ khi dùng model cloud, sau privacy gate, đã được nêu ở mục C.9.5: loại message, cause, thời gian tương đối, PLMN, mã vùng, DNN. Với trace lab, đó là dữ liệu của lab. Đó là lý do quy tắc chia theo `trace_class`.

**Cấu hình AI client.** Phần lớn AI client hỗ trợ MCP nhận cấu hình của một server stdio ở dạng: một lệnh, danh sách tham số, và các biến môi trường. Ví dụ dưới đây theo dạng đó, cho một máy chủ có tên `psim-host`. Tên file cấu hình và vị trí của nó tuỳ AI client; ví dụ cần được kiểm với client mà Anh chọn.

```json
{
  "mcpServers": {
    "psim": {
      "command": "ssh",
      "args": [
        "-o", "SendEnv=PSIM_MCP_TOKEN",
        "psim-mcp@psim-host",
        "psim", "mcp", "--model-locality", "local", "--lang", "vi"
      ],
      "env": { "PSIM_MCP_TOKEN": "<token do Admin cấp>" }
    }
  }
}
```

Ba ghi chú về ví dụ. Tài khoản `psim-mcp` trên máy chủ là một tài khoản hạn chế: lệnh duy nhất nó chạy được là `psim mcp`, qua cấu hình lệnh bắt buộc của SSH, theo mục G.1.5. Máy chủ SSH phải được cấu hình để nhận biến `PSIM_MCP_TOKEN`. Và khi PSIM và AI client ở cùng một máy, lệnh là `docker exec -i` vào container `api`, với cùng các tham số.

**Phía Studio.** Theo X-10, Studio không có ô hỏi AI. Nó có hai thứ phục vụ MCP. Trang của Admin cấp và thu hồi token, và hiện đoạn cấu hình mẫu để chép. Trang của một instance có nút "chép mã cho AI client", đưa mã trace và mã instance vào clipboard, để kỹ sư dán vào cuộc hội thoại.

### E.7.7 Audit và kiểm thử

Mục cuối nêu điều được ghi lại về mỗi phiên, và cách một adapter nói chuyện với model được kiểm thử mà không cần model.

**Audit.** Bảng E5-6 đã có sự kiện "mở phiên MCP trên một trace". Bảng E7-9 nêu đầy đủ các sự kiện của MCP. Cách đọc: cột "Nội dung" là các trường ngoài người dùng và thời điểm, vốn có ở mọi audit event.

**Bảng E7-9 – Audit event của MCP server**

| Sự kiện | Nội dung |
|---|---|
| Cấp hoặc thu hồi token | Người cấp; người nhận; `model_locality` được phép; hạn dùng |
| Mở phiên | Mã phiên; mã token; `model_locality` và tên model đã khai; tên và phiên bản của AI client nếu client gửi |
| Gọi tool | Mã phiên; tên tool; trace và instance; bản băm của tham số; số dòng và số byte trả về; `truncated`; mã lỗi; thời gian chạy |
| Bị chặn | Như trên, với `trace_not_allowed` hoặc `privacy_blocked`, là sự kiện mức cảnh báo |
| Ghi bản nháp | Mã bản nháp; `target`; danh sách bằng chứng |
| Cho phép model cloud trên một trace thật | Người cho phép; trace; lý do; hạn dùng |
| Đóng phiên | Số lời gọi; tổng số byte đã trả |

Theo Bảng E7-9, audit ghi tham số ở dạng băm và ghi kích thước của kết quả, không ghi nội dung của kết quả. Nội dung dựng lại được từ dữ liệu, và ghi nó sẽ nhân đôi dữ liệu dẫn xuất từ trace vào một nơi khó xoá. Với một trace bất kỳ, Admin trả lời được: phiên nào đã đọc nó, với lời khai model nào, và bao nhiêu dữ liệu đã đi ra.

**Kiểm thử.** Adapter này kiểm thử được gần như hoàn toàn mà không cần model, vì nó chỉ là tool nhận tham số và trả dữ liệu. Bảng E7-10 nêu các nhóm kiểm thử. Cách đọc: mọi nhóm trừ nhóm cuối chạy tự động trong CI, với một client theo kịch bản thay cho model.

**Bảng E7-10 – Kiểm thử của MCP server**

| Nhóm | Kiểm điều gì | Cách làm |
|---|---|---|
| Hợp đồng | Danh sách tool, prompt, resource và lược đồ của chúng không đổi ngoài ý muốn | So với một bản chụp đã duyệt |
| Kết quả | Mỗi tool trả đúng dữ liệu | Chạy trên golden trace của mục G.3.2; so với kết quả mong đợi |
| Riêng tư | Không định danh thật nào xuất hiện trong bất kỳ kết quả nào | Gọi mọi tool, mọi trang, trên một golden trace có định danh đã biết; quét toàn bộ đầu ra |
| Giới hạn | Trần kích thước, phân trang, con trỏ hết hạn | Trace lớn; sửa binding set giữa hai trang |
| Bằng chứng | Tám luật của Bảng E7-7 | Một bản nháp sai cho mỗi luật; một bản nháp đúng |
| Luật chọn model | Hình E7-5 | Phiên `cloud` với trace thật; token không cho phép giá trị đã khai |
| Giao thức | Stdout chỉ có message của giao thức; tiến trình thoát sạch khi stdin đóng | Chạy tiến trình thật qua stdio; bật log ở mức chi tiết nhất |
| Đầu cuối | Phiên mẫu của Hình M-2 trong ASB-PSIM-001 | Client theo kịch bản gọi đúng chuỗi tool; kiểm bản nháp tới hộp chờ |
| Với model thật | Model có dẫn message key không; có nêu giới hạn không; có kết luận quá mức không | Thủ công, trên một bộ câu hỏi cố định; một người chấm |

Theo Bảng E7-10, nhóm riêng tư là nhóm quan trọng nhất, và nó là một phép kiểm vét cạn: mọi tool, mọi trang. Nhóm cuối không chạy trong CI. Kết quả của một model thay đổi giữa các lần chạy và giữa các phiên bản model, nên nó không làm tiêu chí đạt hoặc trượt tự động được. Nó là một phép đo định kỳ, làm lại khi đổi model, đổi lời của prompt, hoặc đổi tool. Mục G.3.6 đặt nó vào tiêu chí nghiệm thu của R2.

Phép thử tôi đã chạy khi soạn chương này là bản thu nhỏ của nhóm giao thức và nhóm luật chọn model: một server có một tool, một prompt và một resource; một client nối qua stdio. Nó xác nhận các phát biểu **Đã kiểm** ở trên với bản 2.3.0 của SDK. Các phát biểu đó cần được chạy lại trên bản được pin khi implement.

Tóm lại, `psim mcp` là một adapter mỏng: mười tool đọc và một tool ghi bản nháp, trên các use case đã có. Điều nó thêm là kiểm soát: danh tính và lời khai model ở lúc khởi chạy, privacy gate hai chiều, trần kích thước có nói rõ phần bị cắt, luật bằng chứng ở chỗ ghi, và audit cho mọi lời gọi. Model đứng ngoài ứng dụng, đọc ít mà đủ, và không ghi được điều gì mà một người chưa duyệt. Chương G.1 tiếp theo, theo thứ tự tạo, đặt MCP server cùng các bề mặt khác vào mô hình đe doạ và kiểm soát truy cập của cả hệ thống.
