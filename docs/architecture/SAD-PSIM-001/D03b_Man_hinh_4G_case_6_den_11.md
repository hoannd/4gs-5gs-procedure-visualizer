# Giải pháp kiến trúc chi tiết — Màn hình 4G, case 6 đến 11

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Màn hình 4G, case 6 đến 11 |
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
| Part | 25 of 50 |
| Sections In This Part | §D.3.7 đến §D.3.12 |
| Depends On | D03a |
| Creation Order | 28 of 50 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của part | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Không đổi nội dung; đồng bộ phiên bản với cả bộ, theo PROP-FM-001 §7.4 | D-2 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản khi phê duyệt; nội dung part này không đổi | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | QD-1 đến QD-13 | Platform Architect (Hoan) |
| 1.2 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.3 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-005 | Platform Architect (Hoan) |
| 1.4 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-004 | Platform Architect (Hoan) |
| 1.5 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-007 | Platform Architect (Hoan) |
| 1.6 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-006 | Platform Architect (Hoan) |
| 1.7 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-002 | Platform Architect (Hoan) |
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
| 1.21 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | Các bước của 6a, 7a, 8a, 9a và 10a theo nội dung đã duyệt | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Bảng D3-24 và D3-25: các bước của 11a theo nội dung đã duyệt; hai giả định của story | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## D.3 Đặc tả màn hình 4G EPS: 24 biến thể (tiếp theo)

Part này tiếp tục chương D.3 với các case 6 đến 11: sáu case về di chuyển, gồm 11 biến thể. Nó dùng mẫu phiếu ở Bảng D3-1 và ký hiệu ở Bảng D3-2. Mức tin cậy của nội dung giống part trước: các luồng viết theo hiểu biết của tôi về TS 23.401, có nhãn **Đề xuất — chờ duyệt**, và cần được đối chiếu khi soạn file YAML.

Các case của part này khác các case trước ở một điểm: UE đổi vị trí, nên nhiều màn hình có hai node cùng loại. Chúng dùng vai, theo Bảng D1-2: `source_enb` và `target_enb` cho handover, `old_mme` và `new_mme` cho case 11.

Hình D3-2 tóm tắt cách 11 biến thể được phân biệt. Cách đọc: giống Hình D3-1.

**Hình D3-2 – Câu hỏi phân biệt các biến thể của case 6 đến 11**

```mermaid
flowchart LR
  C6{"Case 6 và 8: handover đi đường nào?"}
  C8{"Sau handover, UE có ra khỏi TAI list không?"}
  C79{"Case 7 và 9: UE idle đổi cell, có ra khỏi TAI list không?"}
  C10{"Case 10: UE đang ở trạng thái nào khi rời vùng phủ?"}
  C11{"Case 11: MME mới có lấy được context từ MME cũ không?"}
  S1H["Qua MME: S1 handover"]
  X2H["Trực tiếp: X2 handover"]
  V6["Không: 6a hoặc 6b"]
  V8["Có: 8a hoặc 8b, thêm màn hình tau"]
  V7["Không: 7a, không có signalling lõi"]
  V9["Có: 9a"]
  V10A["Connected, mạng báo được: 10a"]
  V10B["Idle: 10b"]
  V10C["Connected, mất sóng trước: 10c"]
  V11A["Có: 11a"]
  V11B["Không: 11b"]
  C6 --> S1H
  C6 --> X2H
  S1H --> C8
  X2H --> C8
  C8 --> V6
  C8 --> V8
  C79 --> V7
  C79 --> V9
  C10 --> V10A
  C10 --> V10B
  C10 --> V10C
  C11 --> V11A
  C11 --> V11B
```

Theo Hình D3-2, case 6 và case 8 dùng chung một câu hỏi về đường đi của handover, và khác nhau ở câu hỏi thứ hai. Vì vậy 8a là 6a cộng một màn hình, và 8b là 6b cộng một màn hình.

### D.3.7 Case 6: 6a, 6b

Case 6 là handover khi UE đang dùng dữ liệu và vẫn ở trong TAI list. Trạng thái trước và sau đều là `connected`. Điều thay đổi là trạm phục vụ và đường đi của S1 bearer. Hai biến thể khác nhau ở việc hai eNB nói chuyện qua MME hay trực tiếp.

**Biến thể 6a.** Handover qua S1, cùng MME và cùng S-GW. Phạm vi P1. Có ba màn hình, theo ba giai đoạn của spec: `preparation`, `execution` và `completion`. Lifeline: `ue`, `source_enb`, `target_enb`, `mme`, `sgw`.

Hình D3-3 vẽ ba giai đoạn và tình trạng của đường dữ liệu ở mỗi giai đoạn. Cách đọc: mỗi khung màu là một màn hình.

**Hình D3-3 – Ba màn hình của S1 handover và đường dữ liệu**

```mermaid
sequenceDiagram
  participant UE
  participant S as Source eNB
  participant T as Target eNB
  participant M as MME
  participant G as S-GW
  rect rgb(235, 242, 250)
    Note over UE,G: preparation – dữ liệu vẫn đi qua Source eNB
    S->>M: Handover Required
    M->>T: Handover Request
    T->>M: Handover Request Acknowledge
  end
  rect rgb(250, 242, 230)
    Note over UE,G: execution – dữ liệu downlink được chuyển tiếp sang Target eNB
    M->>S: Handover Command
    S->>M: eNB Status Transfer
    M->>T: MME Status Transfer
  end
  rect rgb(235, 248, 238)
    Note over UE,G: completion – S-GW gửi thẳng tới Target eNB
    T->>M: Handover Notify
    M->>G: Modify Bearer Request
    G->>M: Modify Bearer Response
    M->>S: UE Context Release Command
  end
```

Theo Hình D3-3, mỗi màn hình có một câu để người xem nhớ: chuẩn bị chỗ ở đích, chuyển UE sang, rồi đổi đường và dọn nguồn. Dải trạng thái giữa các màn hình, theo Hình E3-2, hiện đúng ba tình trạng của đường dữ liệu này.

Bảng D3-15 liệt kê các bước của màn hình `preparation`.

**Bảng D3-15 – Biến thể 4g/6a, màn hình preparation**

| Bước | Loại | Từ và tới | Giao diện | Nội dung | Ghi chú |
|---|---|---|---|---|---|
| s1 | M | ue → source_enb | Uu | Measurement Report | kq |
| s2 | A | source_enb | — | Quyết định handover qua S1, vì không có X2 tới đích | |
| s3 | M | source_enb → mme | S1-MME | Handover Required | Mang container từ nguồn tới đích |
| s4 | M | mme → target_enb | S1-MME | Handover Request | Mang TEID uplink của S-GW và ngữ cảnh bảo mật |
| s5 | A | target_enb | — | Cấp tài nguyên vô tuyến | |
| s6 | M | target_enb → mme | S1-MME | Handover Request Acknowledge | Mang TEID của đích và container từ đích tới nguồn |
| s7 | M | mme → sgw | S11 | Create Indirect Data Forwarding Tunnel Request | tc: khi chuyển tiếp gián tiếp |
| s8 | M | sgw → mme | S11 | Create Indirect Data Forwarding Tunnel Response | tc |

Theo Bảng D3-15, bước s4 là nơi kết nối phía đích được mở trước khi UE tới. Mục C.6.4 đã nêu cách nối nó vào UE Context: qua TEID uplink của S-GW, là TEID đã biết của phiên.

Bảng D3-16 liệt kê các bước của màn hình `execution`.

**Bảng D3-16 – Biến thể 4g/6a, màn hình execution**

| Bước | Loại | Từ và tới | Giao diện | Nội dung | Ghi chú |
|---|---|---|---|---|---|
| s1 | M | mme → source_enb | S1-MME | Handover Command | Mang container từ đích tới nguồn |
| s2 | M | source_enb → ue | Uu | RRC Connection Reconfiguration, lệnh handover | kq |
| s3 | M | source_enb → mme | S1-MME | eNB Status Transfer | tc |
| s4 | M | mme → target_enb | S1-MME | MME Status Transfer | tc |
| s5 | U | source_enb, target_enb | — | Dữ liệu downlink được chuyển tiếp qua S-GW | |
| s6 | A | ue | — | Rời cell nguồn, đồng bộ với cell đích | |
| s7 | M | ue → target_enb | Uu | RRC Connection Reconfiguration Complete | kq |

Theo Bảng D3-16, màn hình này có ít gói nhất trên mạng lõi: ba message, trong đó hai Status Transfer là tuỳ chọn. Phần chính của nó xảy ra trên giao diện vô tuyến.

Bảng D3-17 liệt kê các bước của màn hình `completion`.

**Bảng D3-17 – Biến thể 4g/6a, màn hình completion**

| Bước | Loại | Từ và tới | Giao diện | Nội dung | Ghi chú |
|---|---|---|---|---|---|
| s1 | M | target_enb → mme | S1-MME | Handover Notify | UE đã tới đích |
| s2 | M | mme → sgw | S11 | Modify Bearer Request | Mang TEID downlink của eNB đích |
| s3 | M | sgw → mme | S11 | Modify Bearer Response | |
| s4 | U | target_enb, sgw | — | S1 bearer đi tới eNB đích | |
| s5 | M | sgw → source_enb | S1-U | End Marker | Đánh dấu hết dữ liệu trên đường cũ |
| s6 | M | mme → source_enb | S1-MME | UE Context Release Command | Cause là handover thành công |
| s7 | M | source_enb → mme | S1-MME | UE Context Release Complete | |
| s8 | M | mme → sgw | S11 | Delete Indirect Data Forwarding Tunnel Request | tc |
| s9 | M | sgw → mme | S11 | Delete Indirect Data Forwarding Tunnel Response | tc |
| s9a | U | source_enb, target_enb | — | Đường chuyển tiếp không còn | |

Theo Bảng D3-17, bước s5 là message duy nhất của user plane trong cả 24 biến thể. Nó là lý do stage Ingest giữ lại End Marker khi lọc gói G-PDU, theo mục C.2.2. Hai bước s6 và s7 giống một S1 Release; signature của họ `s1-release` loại chúng bằng `exclude`, như ví dụ ở mục C.7.1.

Ba màn hình của 6a có 25 bước, trong đó 16 bước là message quan sát được.

**Biến thể 6b.** Handover qua X2, cùng S-GW. Hai eNB chuẩn bị trực tiếp với nhau; MME chỉ được báo ở cuối để đổi đường. Phạm vi P2. Có ba màn hình cùng tên với 6a. Lifeline như 6a. Bảng D3-18 liệt kê các bước của cả ba màn hình. Cách đọc: cột đầu ghi màn hình; số bước đánh lại từ `s1` ở mỗi màn hình.

**Bảng D3-18 – Biến thể 4g/6b, ba màn hình**

| Màn hình | Bước | Loại | Từ và tới | Giao diện | Nội dung | Ghi chú |
|---|---|---|---|---|---|---|
| `preparation` | s1 | M | ue → source_enb | Uu | Measurement Report | kq |
| `preparation` | s2 | A | source_enb | — | Quyết định handover qua X2 | |
| `preparation` | s3 | M | source_enb → target_enb | X2 | Handover Request | |
| `preparation` | s4 | M | target_enb → source_enb | X2 | Handover Request Acknowledge | |
| `execution` | s1 | M | source_enb → ue | Uu | RRC Connection Reconfiguration, lệnh handover | kq |
| `execution` | s2 | M | source_enb → target_enb | X2 | SN Status Transfer | |
| `execution` | s3 | U | source_enb, target_enb | — | Dữ liệu được chuyển tiếp trực tiếp qua X2 | |
| `execution` | s4 | M | ue → target_enb | Uu | RRC Connection Reconfiguration Complete | kq |
| `completion` | s1 | M | target_enb → mme | S1-MME | Path Switch Request | Mang TEID downlink của eNB đích |
| `completion` | s2 | M | mme → sgw | S11 | Modify Bearer Request | |
| `completion` | s3 | M | sgw → mme | S11 | Modify Bearer Response | |
| `completion` | s4 | M | sgw → source_enb | S1-U | End Marker | |
| `completion` | s5 | M | mme → target_enb | S1-MME | Path Switch Request Acknowledge | |
| `completion` | s6 | M | target_enb → source_enb | X2 | UE Context Release | |

Theo Bảng D3-18, từ góc nhìn của mạng lõi, 6b chỉ là ba message: Path Switch Request, và cặp Modify Bearer. Bốn message X2 chỉ có trong trace khi X2 được bắt, điều ít gặp. Vì vậy signature của 6b lấy Path Switch Request làm điểm bắt đầu, và coi các message X2 là `expected`, theo mục C.7.1.

So với 6a, 6b không có Handover Required, không có tunnel chuyển tiếp gián tiếp, và việc giải phóng context ở nguồn do eNB đích yêu cầu qua X2, không phải do MME.

Nhu cầu trace của case 6: S1-MME cho cả hai; S11 để thấy việc đổi đường; S1-U nếu muốn có End Marker; X2 để hai màn hình đầu của 6b có gói.

### D.3.8 Case 7: 7a

Case 7 là việc UE đang idle đổi cell, và cell mới vẫn thuộc TAI list. Trạng thái trước và sau đều là `idle`. Có một biến thể, 7a, phạm vi P1, với một màn hình `main`. Lifeline: `ue`, `enb`, `mme`; `enb` là cell mới.

Điều đặc biệt của case này là không có gì xảy ra trên mạng lõi. UE tự chọn cell, đọc thông tin hệ thống của cell mới, thấy mã vùng thuộc danh sách của mình, và không báo cho ai. Bảng D3-19 liệt kê các bước.

**Bảng D3-19 – Biến thể 4g/7a, màn hình main**

| Bước | Loại | Từ và tới | Giao diện | Nội dung | Ghi chú |
|---|---|---|---|---|---|
| s1 | A | ue | — | Đo thấy cell lân cận tốt hơn | |
| s2 | A | ue | — | Chọn lại cell: từ eNB-2 sang eNB-3 | |
| s3 | M | enb → ue | Uu | System Information của cell mới | kq; chưa có Spec Entry |
| s4 | A | ue | — | So mã vùng của cell với TAI list: có trong danh sách | |
| s4a | N | mme | — | MME không biết UE đã đổi cell | |
| s5 | S | ue | — | Giữ nguyên: ECM-IDLE, RRC-IDLE | |

Theo Bảng D3-19, 7a không có bước nào bind được ngoài một message không quan sát được. Mọi Evidence Pack của nó sẽ rỗng; biến thể này không có signature, như mục C.7.3 đã nêu.

Màn hình này vẫn có giá trị, vì nó dạy bằng sự vắng mặt. Đặt cạnh case 9, nó cho thấy TAI list dùng để làm gì: giảm signalling khi UE idle di chuyển. Lifeline `mme` có mặt trong màn hình mà không có mũi tên nào. Bước s4a là một step `note`, nói rằng MME không biết UE đã đổi cell. Hệ quả của điều đó xuất hiện ở biến thể 4b: MME phải paging trên mọi eNB của TAI list.

Nhu cầu trace của case 7: không có.

### D.3.9 Case 8: 8a, 8b

Case 8 là handover đưa UE ra khỏi TAI list. Sau handover, UE phải cập nhật vùng trong khi vẫn đang connected. Hai biến thể ứng với hai đường handover của case 6.

**Biến thể 8a.** Phạm vi P1. Có bốn màn hình: ba màn hình của 6a, rồi màn hình `tau`. **Biến thể 8b.** Phạm vi P2. Có bốn màn hình: ba màn hình của 6b, rồi màn hình `tau`.

Ba màn hình đầu của mỗi biến thể giống 6a và 6b, với một khác biệt về nội dung: cell đích thuộc một vùng không nằm trong TAI list. Các bước được chép vào file của 8a và 8b, với nhãn `same_as` trỏ về bước gốc ở 6a và 6b, theo mục D.1.1. Phần khớp message không đổi. Chỉ lời về vùng của cell mới và về tên biến thể b được viết lại.

Bảng D3-20 liệt kê các bước của màn hình `tau`, dùng chung cho cả hai biến thể. Lifeline: `ue`, `target_enb`, `mme`.

**Bảng D3-20 – Biến thể 4g/8a và 4g/8b, màn hình tau**

| Bước | Loại | Từ và tới | Giao diện | Nội dung | Ghi chú |
|---|---|---|---|---|---|
| s1 | A | ue | — | Thấy mã vùng của cell mới không có trong TAI list | |
| s2 | M | ue → mme | NAS | Tracking Area Update Request | Loại là TA updating; đi trong Uplink NAS Transport |
| s3 | M | mme → ue | NAS | Tracking Area Update Accept | Mang TAI list mới; có thể cấp GUTI mới |
| s4 | M | ue → mme | NAS | Tracking Area Update Complete | tc: chỉ khi có GUTI mới |
| s5 | S | ue | — | Giữ nguyên ECM-CONNECTED; TAI list đã đổi | |

Theo Bảng D3-20, TAU ở đây ngắn hơn TAU của case 5 và case 9. UE đã có kết nối signalling và S1 bearer, nên không có Initial UE Message, không có việc dựng bearer, và không có S1 Release ở cuối. Sự khác nhau này là dấu hiệu ở Bảng C7-2: một TAU loại TA updating đi ngay sau một handover, trong Uplink NAS Transport. Màn hình `tau` đứng sau việc dọn trạm nguồn, nhưng Tracking Area Update Request có thể đến trước lệnh dọn đó.

Về tương quan: 8a và 8b là biến thể ghép, theo Bảng C7-4, gồm một instance của họ handover và một instance của họ TAU.

Nhu cầu trace của case 8: như case 6. Màn hình `tau` chỉ cần S1-MME.

### D.3.10 Case 9: 9a

Case 9 là việc UE đang idle đổi cell và ra khỏi TAI list. UE phải báo cho mạng. Trạng thái trước và sau đều là `idle`, nhưng UE sang connected trong chốc lát. Có một biến thể, 9a, phạm vi P1, với một màn hình `main`. Lifeline: `ue`, `enb`, `mme`, `sgw`.

Bảng D3-21 liệt kê các bước.

**Bảng D3-21 – Biến thể 4g/9a, màn hình main**

| Bước | Loại | Từ và tới | Giao diện | Nội dung | Ghi chú |
|---|---|---|---|---|---|
| s1 | A | ue | — | Chọn lại cell; mã vùng của cell mới không có trong TAI list | |
| s2 | M | ue → enb | Uu | RRC Connection Setup | kq |
| s3 | M | ue → mme | NAS | Tracking Area Update Request | Loại là TA updating; Active Flag bằng 0 |
| s4 | M | enb → mme | S1-MME | Initial UE Message | Mang s3; từ eNB mới |
| s4a | S | ue | — | ECM-CONNECTED, trong chốc lát | |
| s5 | M | mme → ue | NAS | Authentication Request và Response | tc |
| s6 | N | mme, sgw | — | Phiên PDN giữ nguyên | MME không đổi, nên không có Modify Bearer |
| s8 | M | mme → ue | NAS | Tracking Area Update Accept | Mang TAI list mới |
| s9 | M | ue → mme | NAS | Tracking Area Update Complete | tc |
| s10 | M | mme → enb | S1-MME | UE Context Release Command | |
| s11 | M | enb → ue | Uu | RRC Connection Release | kq |
| s12 | M | enb → mme | S1-MME | UE Context Release Complete | |
| s13 | S | ue | — | ECM-IDLE; TAI list đã đổi | |

Theo Bảng D3-21, 9a có cùng hình dạng với 5a ở Bảng D3-13: một TAU, rồi một S1 Release. Hai biến thể khác nhau ở nguyên nhân và ở một trường: 5a bắt đầu từ một timer và có loại cập nhật là periodic; 9a bắt đầu từ việc di chuyển và có loại là TA updating. Đặt hai màn hình cạnh nhau là một bài học tốt; trường `same_as` nối các bước chung. Bước s6 là một step `note`: nó nói rằng S-GW không nhận message nào.

So với TAU ở màn hình `tau` của case 8, TAU này dài hơn ở hai đầu: nó phải mở kết nối, và đóng lại khi xong.

Nhu cầu trace của case 9: S1-MME là đủ.

### D.3.11 Case 10: 10a, 10b, 10c

Case 10 là việc UE rời vùng phủ của mạng, trên đường sang thành phố khác. Kết quả ở cả ba biến thể là mạng xoá đăng ký của UE: trạng thái sau là `off`. Ba biến thể khác nhau ở trạng thái của UE lúc rời, và ở việc mạng có kịp báo UE không. Mỗi biến thể có một màn hình `main`.

**Biến thể 10b.** UE đang idle khi ra khỏi vùng phủ. Không ai biết, cho tới khi các timer hết hạn. Phạm vi P2. Tôi mô tả biến thể này trước, vì nó là biến thể riêng của case 10; hai biến thể còn lại dùng lại luồng đã có. Lifeline: `ue`, `enb`, `mme`, `sgw`, `pgw`, `pcrf`, `hss`. Bảng D3-22 liệt kê các bước.

**Bảng D3-22 – Biến thể 4g/10b, màn hình main**

| Bước | Loại | Từ và tới | Giao diện | Nội dung | Ghi chú |
|---|---|---|---|---|---|
| s1 | A | ue | — | Ra khỏi vùng phủ khi đang idle | |
| s2 | T | ue | — | T3412 hết hạn; UE không gửi được periodic TAU | |
| s3 | T | mme | — | Mobile Reachable timer hết hạn; MME ngừng paging UE | |
| s4 | T | mme | — | Implicit Detach timer hết hạn | |
| s5 | A | mme | — | Quyết định implicit detach | |
| s6 | M | mme → sgw | S11 | Delete Session Request | |
| s7 | M | sgw → pgw | S5/S8 | Delete Session Request | |
| s8 | M | pgw → pcrf | Gx | Credit Control Request, loại termination | |
| s9 | M | pcrf → pgw | Gx | Credit Control Answer | |
| s10 | M | pgw → sgw | S5/S8 | Delete Session Response | |
| s11 | M | sgw → mme | S11 | Delete Session Response | |
| s12 | M | mme → hss | S6a | Purge UE Request | tc |
| s13 | M | hss → mme | S6a | Purge UE Answer | tc |
| s14 | S | mme | — | EMM-DEREGISTERED tại MME | |

Theo Bảng D3-22, bốn bước đầu là timer và hành động; không gói tin nào cho thấy chúng. Phần có gói, từ s6 đến s11, giống hệt phần lõi của biến thể 2c ở Bảng D3-9. Hai biến thể không phân biệt được bằng trace, như mục C.7.3 đã nêu; chúng khác nhau ở câu chuyện. Step `state` ở s14 đặt tại `mme`, không tại `ue`: chỉ mạng biết UE đã bị xoá đăng ký.

Bảng D3-23 nêu hai biến thể còn lại. Cách đọc: mỗi biến thể được mô tả bằng các luồng đã có.

**Bảng D3-23 – Biến thể 4g/10a và 4g/10c**

| Biến thể | Tình huống | Luồng |
|---|---|---|
| 10a, P1 | UE đang connected; mạng quyết định cho UE rời mạng khi còn báo được, ví dụ theo lệnh của người vận hành | Như 2b ở Bảng D3-9: một step `action` tại `mme`, Detach Request từ MME, xoá phiên, Detach Accept, giải phóng S1 |
| 10c, P3 | UE đang connected và mất sóng đột ngột; mạng không kịp báo | Hai phần. Phần đầu như 3a ở mục D.1.8, với cause của UE Context Release Request là mất kết nối vô tuyến, và không có RRC Connection Release tới UE. Phần sau như s3 đến s14 của Bảng D3-22 |

Theo Bảng D3-23, 10a là biến thể của story, dù luồng của nó trùng với 2b. Điều đó có chủ ý: story cần một cách kể việc UE rời đi trong khi đang dùng dữ liệu, và luồng explicit detach là cách có nhiều message nhất để minh hoạ. Biến thể 10c là biến thể ghép, gồm một instance của họ `s1-release` và một instance implicit detach cách nhau một khoảng thời gian dài, bằng tổng của hai timer. Khoảng `within` của signature ghép vì vậy phải lớn; Phụ lục Z.3 nêu giá trị.

Nhu cầu trace của case 10: S1-MME cho 10a và phần đầu của 10c; S11 là bắt buộc cho 10b và phần sau của 10c.

### D.3.12 Case 11: 11a, 11b

Case 11 là việc UE bật lại ở thành phố khác. Nó là một Attach, như case 1, với một điểm khác: UE mang GUTI do MME của City 1 cấp, và gặp một MME mới. Trạng thái đi từ `off` sang `connected`. Hai biến thể khác nhau ở việc MME mới có lấy được context từ MME cũ hay không.

**Biến thể 11a.** MME cũ còn context và trả lời. Phạm vi P1. Có ba màn hình: `identification`, `session` và `completion`. Lifeline: `ue`, `enb`, `new_mme`, `old_mme`, `hss`, `sgw`, `pgw`, `pcrf`.

Bảng D3-24 liệt kê các bước của màn hình `identification`.

**Bảng D3-24 – Biến thể 4g/11a, màn hình identification**

| Bước | Loại | Từ và tới | Giao diện | Nội dung | Ghi chú |
|---|---|---|---|---|---|
| s1 | M | ue → enb | Uu | RRC Connection Setup | kq |
| s2 | M | ue → new_mme | NAS | Attach Request | Mang GUTI cũ; được bảo vệ toàn vẹn bằng ngữ cảnh cũ |
| s3 | M | enb → new_mme | S1-MME | Initial UE Message | Mang s2 |
| s4 | A | new_mme | — | Tìm MME cũ từ GUTI | |
| s5 | M | new_mme → old_mme | S10 | Identification Request | Mang GUTI và nguyên message Attach Request |
| s6 | A | old_mme | — | Kiểm toàn vẹn của Attach Request | |
| s7 | M | old_mme → new_mme | S10 | Identification Response | Mang IMSI và ngữ cảnh bảo mật |
| s8 | M | new_mme → ue | NAS | Authentication Request | tc |
| s8a | M | ue → new_mme | NAS | Authentication Response | tc |
| s9 | M | new_mme → ue | NAS | Security Mode Command | tc: khi MME mới đổi thuật toán |
| s10 | M | ue → new_mme | NAS | Security Mode Complete | tc |
| s11 | M | new_mme → ue | NAS | ESM Information Request | tc |
| s12 | M | ue → new_mme | NAS | ESM Information Response | tc |

Theo Bảng D3-24, hai bước trên S10 là dấu hiệu của case 11, theo Bảng C7-2. Chúng cũng là đường nối của stage Correlate khi UE đổi MME: Identification Response mang IMSI, theo Bảng C6-4.

Bảng D3-25 nêu phần khác của hai màn hình còn lại so với 1a. Cách đọc: so với Bảng D3-4 và Bảng D3-5.

**Bảng D3-25 – Biến thể 4g/11a, màn hình session và completion, thay đổi so với 1a**

| Màn hình | Vị trí | Thay đổi |
|---|---|---|
| `session` | s1 | Update Location Request đi từ `new_mme` |
| `session` | Sau s1 | Thêm `s1a`: Cancel Location Request, từ `hss` tới `old_mme` trên S6a |
| `session` | Sau `s1a` | Thêm `s1b`: Cancel Location Answer, từ `old_mme` tới `hss` |
| `session` | Sau `s1b` | Thêm `s1c`: step `action` tại `old_mme`, xoá context của UE |
| `session` | s3 đến s10 | Node là S-GW và P-GW của City 2 |
| `completion` | Mọi bước | `mme` thành `new_mme`; Attach Accept mang GUTI mới do MME mới cấp |

Theo Bảng D3-25, HSS là node duy nhất thấy cả hai MME. Cặp Cancel Location là cách nó báo cho MME cũ rằng UE đã đi nơi khác. Trên bản đồ Home, đây là lúc đường nối giữa hai thành phố sáng lên, theo Bảng E2-3.

Story của case 11 cần một giả định. Nếu story đi theo đúng thứ tự, UE đã bị xoá đăng ký ở case 10, và MME cũ có thể không còn context. Để 11a có nghĩa, story giả định hai điều. Lệnh rời mạng ở case 10 cho phép UE vào lại, nên UE còn giữ số tạm. MME cũ còn giữ context một thời gian sau khi detach. Lời kể của case nói rõ hai giả định đó. Trong trường hợp ngược lại, UE dùng danh tính thật, và luồng là 1a.

**Biến thể 11b.** MME cũ không trả được context: nó không còn, hoặc phép kiểm toàn vẹn thất bại. MME mới phải hỏi danh tính và xác thực lại từ đầu. Phạm vi P3. Ba màn hình như 11a. Bảng D3-26 nêu phần khác so với 11a.

**Bảng D3-26 – Biến thể 4g/11b, thay đổi so với 11a**

| Màn hình | Vị trí | Thay đổi |
|---|---|---|
| `identification` | s7 | Identification Response mang cause lỗi, không mang context |
| `identification` | Sau s7 | Thêm Identity Request, từ `new_mme` tới `ue`, và Identity Response mang IMSI |
| `identification` | Sau đó | Thêm Authentication Information Request và Answer trên S6a, giữa `new_mme` và `hss` |
| `identification` | s8 đến s10 | Xác thực và Security Mode không còn là tuỳ chọn |
| `session` | `s1a` đến `s1c` | Thành tuỳ chọn: chỉ có khi HSS còn ghi MME cũ |
| `completion` | — | Như 11a |

Theo Bảng D3-26, 11b là 11a bị trượt ở bước lấy context, rồi đi tiếp như 1c. Nó là biến thể dài nhất của 4G, và là biến thể duy nhất có đủ bốn cơ chế nhận diện: GUTI, hỏi MME cũ, hỏi UE, và xác thực với HSS.

Về outcome: Identification Response với cause lỗi không làm procedure thất bại. Failure signature của họ Attach đánh dấu nó là `final: false`, theo mục C.7.9. Instance của 11b có outcome `success`, và deviation engine không báo message này là sai lệch, vì scenario của 11b mong đợi nó.

Nhu cầu trace của case 11: S1-MME của City 2; S10 là bắt buộc để phân biệt case 11 với case 1; S6a để thấy cặp Cancel Location. Trace phải bắt ở cả hai MME, hoặc ở một điểm thấy được cả S10 và S6a.

Tóm lại, part này đặc tả 11 biến thể của sáu case về di chuyển, bằng 12 bảng. Cùng với part trước, chương D.3 chốt bộ khung của cả 24 biến thể 4G: 43 màn hình, đúng với Bảng A5-4. Các biến thể dùng lại nhau nhiều: 8a là 6a cộng một màn hình, 10a là 2b, 11a là 1a với phần đầu khác. Việc dùng lại đó được ghi bằng `same_as`, và là cơ sở để ước lượng khối lượng soạn thảo ở mục D.6.5. Chương D.4 tiếp theo làm việc tương tự cho 29 biến thể của 5GS.
