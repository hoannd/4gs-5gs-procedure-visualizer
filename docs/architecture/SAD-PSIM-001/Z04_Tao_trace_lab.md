# Giải pháp kiến trúc chi tiết — Tạo trace lab

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Tạo trace lab |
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
| Part | 49 of 50 |
| Sections In This Part | §Z.4.1 đến §Z.4.4 |
| Depends On | A05, C03b, B06 |
| Creation Order | 34 of 50 |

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
| 1.19 | 2026-12-29 | Author Agent (Claude) | Tình trạng của các công thức; Bảng Z4-10 | K-07, K-09, K-10 | Platform Architect (Hoan) |
| 1.20 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-016, 017, 019, 020, 024, 025 | Platform Architect (Hoan) |
| 1.21 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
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
## Z.4 Hướng dẫn tạo trace lab

Phụ lục này nêu cách tạo trace trong lab cho các biến thể chưa có trace thật. Anh đã chốt ở Q9: trace 5G SA thật là nguồn chính, và khi thiếu thì dùng trace lab. Yêu cầu FR-20 đòi một công thức cho mỗi biến thể mà lab làm được. Bảng Z4-10 cho biết biến thể nào có công thức, và vì sao các biến thể còn lại chưa có.

Trace lab có ba lợi thế so với trace thật. Mọi giao diện bắt được trên một máy, nên không có bước nào thiếu vì giao diện không được bắt. Key của SIM thử đã biết, nên NAS luôn giải mã được. Và định danh là định danh thử, nên trace thuộc loại `lab` và không chịu các ràng buộc về dữ liệu thuê bao thật. Nhược điểm là lab không làm được mọi procedure, và hành vi của phần mềm lab có thể khác thiết bị thương mại.

Cần nói rõ mức tin cậy của phụ lục này, vì nó thấp hơn các phụ lục khác. Bản đầu dựa trên hiểu biết của tôi về các công cụ mã nguồn mở, và trên vài trang công khai mà tôi dẫn link. Ở R0, lab của repo đã chạy được chuỗi 1a, 3a, 4a và 2a cho cả hai thế hệ, và 1b cho 5GS; cách chạy nằm ở `lab/README.md`. Chỉ trace 3a đã qua bảng kiểm. Các công thức khác ở mục Z.4.3 vẫn là gợi ý chưa thử, và R1-02 thử chúng.

Theo Bảng B6-4, các công cụ lab chạy ở môi trường riêng và không đi kèm sản phẩm. Dự án chỉ dùng file trace mà chúng sinh ra.

### Z.4.1 Môi trường lab 4G

Mục này nêu một lab 4G tối thiểu, và những gì nó làm được.

Lab gồm ba phần: một mạng lõi EPC, một hoặc hai eNB, và một UE. Cả ba chạy bằng phần mềm trên một máy, không cần thiết bị vô tuyến. Bảng Z4-1 nêu lựa chọn đề xuất. Cách đọc: cột "Ghi chú" nêu điều đã biết từ nguồn công khai.

**Bảng Z4-1 – Thành phần của lab 4G**

| Phần | Công cụ đề xuất | Vai trò | Ghi chú |
|---|---|---|---|
| Mạng lõi | Open5GS, phần EPC | MME, S-GW, P-GW, HSS, PCRF | Có đủ S1-MME, S11, S5, S6a và Gx trên một máy |
| eNB và UE | srsRAN 4G: srsENB và srsUE | Trạm và máy đầu cuối bằng phần mềm | Nối với nhau qua ZeroMQ thay cho sóng vô tuyến |
| Điều khiển tín hiệu | GNU Radio Companion | Thay đổi cường độ giả lập của từng cell | Dùng để gây handover |

Theo Bảng Z4-1, tổ hợp này có một điểm đã được tài liệu hoá: srsRAN có một hướng dẫn về handover trong cùng eNB và handover qua S1, dùng ZeroMQ làm sóng giả lập và GNU Radio Companion để điều khiển cường độ của cell. Nguồn: [srsRAN 4G, Intra-eNB và S1 Handover](https://docs.srsran.com/projects/4g/en/latest/app_notes/source/handover/source/index.html). Các bài nghiên cứu dùng cùng cách ghi rằng handover qua S1 cần Open5GS làm mạng lõi, vì mạng lõi đi kèm srsRAN không hỗ trợ. Nguồn: [Handover Experiments with UAVs](https://arxiv.org/pdf/2201.00779).

Hình Z4-1 vẽ lab và các điểm bắt gói. Cách đọc: mỗi đường là một giao diện; nhãn là giao thức và cổng.

**Hình Z4-1 – Lab 4G và các giao diện bắt được**

```mermaid
flowchart LR
  UE["srsUE"]
  E1["srsENB 1"]
  E2["srsENB 2"]
  MME["MME"]
  HSS["HSS"]
  SGW["S-GW"]
  PGW["P-GW"]
  PCRF["PCRF"]
  UE -.-|"ZeroMQ, không bắt"| E1
  UE -.-|"ZeroMQ, không bắt"| E2
  E1 ---|"S1-MME: SCTP 36412"| MME
  E2 ---|"S1-MME: SCTP 36412"| MME
  E1 ---|"S1-U: UDP 2152"| SGW
  MME ---|"S6a: Diameter 3868"| HSS
  MME ---|"S11: UDP 2123"| SGW
  SGW ---|"S5: UDP 2123"| PGW
  PGW ---|"Gx: Diameter 3868"| PCRF
```

Theo Hình Z4-1, mọi giao diện của mạng lõi nằm trên một máy, nên một lần bắt gói thấy được tất cả. Giao diện giữa UE và eNB không bắt được ở dạng mà pipeline dùng; điều này khớp với việc các bước RRC có `observable` là `false`.

Bảng Z4-2 nêu những gì lab này làm được và chưa làm được, theo hiểu biết của tôi. Cách đọc: cột "Tình trạng" có ba giá trị: có tài liệu, dự kiến được, hoặc chưa rõ.

**Bảng Z4-2 – Khả năng của lab 4G theo case**

| Case | Biến thể | Tình trạng | Ghi chú |
|---|---|---|---|
| 1 đến 5 | 1a, 2a, 3a, 4a, 4b, 5a | Dự kiến được | Là các procedure cơ bản của mọi mạng lõi |
| 1 | 1c, 1d | Chưa rõ | Cần điều khiển được việc MME giữ hay mất context |
| 2 | 2b, 2c, 2d | Chưa rõ | Cần cách ra lệnh detach từ MME, và xoá thuê bao ở HSS trong lúc UE đang attach |
| 6 | 6a | Có tài liệu | Handover qua S1 giữa hai srsENB, với Open5GS |
| 6 | 6b | Chưa rõ | Hướng dẫn của srsRAN không nói về handover qua X2 |
| 8, 9 | 8a, 9a | Dự kiến được | Hai eNB được cấu hình hai mã vùng khác nhau, một ngoài TAI list |
| 10 | 10a, 10b, 10c | Chưa rõ | 10b và 10c cần đặt timer ngắn và tắt UE đột ngột |
| 11 | 11a, 11b | Chưa rõ | Cần hai MME có S10 với nhau, dùng chung HSS |

Theo Bảng Z4-2, lab này phủ chắc các biến thể P1 của case 1 đến 6. Các dòng "chưa rõ" là việc khảo sát của R1. Với những biến thể mà lab mã nguồn mở không làm được, lựa chọn còn lại là trace thật, hoặc thiết bị đo kiểm thương mại nếu Anh có.

### Z.4.2 Môi trường lab 5GS

Mục này làm cùng việc cho 5GS. Lab 5GS dễ dựng hơn ở phần cơ bản, và khó hơn ở phần di động.

Bảng Z4-3 nêu lựa chọn đề xuất. Cách đọc: giống Bảng Z4-1.

**Bảng Z4-3 – Thành phần của lab 5GS**

| Phần | Công cụ đề xuất | Vai trò | Ghi chú |
|---|---|---|---|
| Mạng lõi | Open5GS, phần 5GC; hoặc free5GC | AMF, SMF, UPF, AUSF, UDM, PCF, NRF | SOU-PSIM-001 đã dùng flow của free5GC làm mẫu tham chiếu cho case 1 và 2 |
| gNB và UE | UERANSIM | Trạm và máy đầu cuối giả lập | Không hiện thực tầng vô tuyến dưới RRC; giao diện vô tuyến được giả lập qua UDP |

Theo Bảng Z4-3, UERANSIM là lựa chọn nhẹ nhất: nó không cần sóng giả lập. Trang tính năng của nó liệt kê các procedure NAS đã hiện thực, trong đó có đăng ký initial và periodic, huỷ đăng ký do UE và do mạng, thiết lập phiên do UE, giải phóng phiên, Service Request và Paging; và mọi thuật toán toàn vẹn và mã hoá của NAS. Ở tầng NGAP, nó liệt kê Initial Context Setup, PDU Session Resource Setup và Release, và UE Context Release do cả hai phía khởi đầu. Nguồn: [UERANSIM, Feature Set](https://github.com/aligungr/UERANSIM/wiki/Feature-Set). Danh sách đó không nhắc tới handover.

Hình Z4-2 vẽ lab. Cách đọc: giống Hình Z4-1.

**Hình Z4-2 – Lab 5GS và các giao diện bắt được**

```mermaid
flowchart LR
  UE["UERANSIM UE"]
  G["UERANSIM gNB"]
  AMF["AMF"]
  SMF["SMF"]
  UPF["UPF"]
  subgraph SBI["SBI: HTTP/2, TCP 7777 ở Open5GS"]
    AUSF["AUSF"]
    UDM["UDM"]
    PCF["PCF"]
    NRF["NRF"]
  end
  UE -.-|"giả lập qua UDP, không bắt"| G
  G ---|"N2: SCTP 38412"| AMF
  G ---|"N3: UDP 2152"| UPF
  SMF ---|"N4: UDP 8805"| UPF
  AMF --- SBI
  SMF --- SBI
```

Theo Hình Z4-2, lab cho đủ N2, N3, N4 và SBI. Cổng 7777 là cổng SBI thấy trong log và cấu hình mẫu của Open5GS; cổng thật phụ thuộc cấu hình, và báo cáo Probe ở mục E.5.1 gợi ý cổng cần khai.

Bảng Z4-4 nêu khả năng theo case. Cách đọc: giống Bảng Z4-2.

**Bảng Z4-4 – Khả năng của lab 5GS theo case**

| Case | Biến thể | Tình trạng | Ghi chú |
|---|---|---|---|
| 1 | 1a, 1b | Có tài liệu | Đăng ký và thiết lập phiên có trong danh sách tính năng của UERANSIM |
| 2 | 2a, 2b | Có tài liệu | Huỷ đăng ký do UE và do mạng có trong danh sách |
| 3 | 3a, 3b | Có tài liệu | UE Context Release do cả hai phía có trong danh sách |
| 4 | 4a, 4b | Có tài liệu | Service Request và Paging có trong danh sách |
| 5 | 5a | Có tài liệu | Đăng ký periodic có trong danh sách; cần đặt T3512 ngắn |
| 1, 2, 5, 9, 10 | 1c, 1d, 2c, 2d, 5b, 9a, 10b, 10c | Chưa rõ | Cần điều khiển trạng thái của AMF, hoặc hành vi mà danh sách tính năng không nói rõ |
| 6, 8 | 6a, 6b, 8a, 8b | Chưa rõ | Danh sách tính năng của UERANSIM không có handover; cần gNB khác |
| 3, 4, 7 | 3c, 4c, 4d, 7b | Chưa rõ | Tôi không biết công cụ mã nguồn mở nào hỗ trợ RRC_INACTIVE đủ cho các biến thể này |
| 11 | 11a, 11b | Chưa rõ | Cần hai AMF, và UE chuyển giữa hai vùng |

Theo Bảng Z4-4, lab 5GS phủ chắc các biến thể P1 của case 1 đến 5. Phần di động và phần RRC_INACTIVE là chỗ trống. Trang tính năng mà tôi dẫn được sửa lần cuối vào năm 2022; bản hiện hành của công cụ có thể đã khác, và cần được xem lại khi dựng lab. Với nhóm RRC_INACTIVE, đây là lý do nữa để coi trace thật là nguồn duy nhất thực tế; mục A.5.6 đã ghi nhận điều đó.

### Z.4.3 Công thức bắt gói cho từng biến thể

Mục này nêu cách bắt gói trong lab, và việc cần làm để gây ra từng biến thể. Mỗi công thức là gợi ý, trừ các công thức mà Bảng Z4-10 ghi là đã chạy.

**Bắt gói.** Bảng Z4-5 nêu các giao diện, cổng và giao thức truyền tải. Cách đọc: các cổng là cổng chuẩn của giao thức; cổng của SBI do cấu hình quyết định.

**Bảng Z4-5 – Giao diện, giao thức và cổng cần bắt**

| Giao diện | Giao thức | Truyền tải và cổng |
|---|---|---|
| S1-MME | S1AP | SCTP 36412 |
| X2 | X2AP | SCTP 36422 |
| N2 | NGAP | SCTP 38412 |
| Xn | XnAP | SCTP 38422 |
| S11, S5, S10 | GTPv2-C | UDP 2123 |
| N4, và Sx khi có | PFCP | UDP 8805 |
| S6a, Gx | Diameter | TCP hoặc SCTP 3868 |
| S1-U, N3 | GTP-U | UDP 2152 |
| SBI | HTTP/2 | TCP, cổng theo cấu hình |

Theo Bảng Z4-5, một bộ lọc bắt gói theo các cổng này lấy đủ signalling và bỏ phần lớn lưu lượng khác của máy. Lệnh có dạng sau, với `dumpcap` là công cụ bắt gói của Wireshark:

```bash
dumpcap -i br-core -i eth1 \
  -f "sctp or udp port 2123 or udp port 8805 or port 3868 or tcp port 7777 or udp port 2152" \
  -w lab-4g-3a.pcapng
```

Hình Z4-3 vẽ trình tự của một phiên bắt. Cách đọc: đi từ trên xuống; thứ tự của ba bước đầu là quan trọng.

**Hình Z4-3 – Trình tự của một phiên bắt gói trong lab**

```mermaid
flowchart TD
  A["1. Ghi lại cấu hình: thuật toán NAS, timer, cổng, key của SIM thử"]
  B["2. Bắt đầu bắt gói, trên từng interface cần thiết"]
  C["3. Khởi động, hoặc khởi động lại, các network function"]
  D["4. Đưa UE về trạng thái đầu của biến thể"]
  E["5. Gây ra procedure của biến thể"]
  F["6. Chờ procedure xong, cộng một khoảng lề"]
  G["7. Dừng bắt gói"]
  H["8. Giao trace kèm phiếu bàn giao"]
  A --> B
  B --> C
  C --> D
  D --> E
  E --> F
  F --> G
  G --> H
```

Theo Hình Z4-3, việc bắt gói bắt đầu trước khi các network function khởi động. Lý do nằm ở mục C.3.7: trace phải có phần đầu của mỗi kết nối HTTP/2, nếu không header nén bằng HPACK sẽ không đọc được. Cùng lý do áp cho TLS, theo Bảng C3-9.

Ba lưu ý khi bắt:

- **Bắt theo từng interface, không bắt trên mọi interface cùng lúc.** Trên một máy chạy container, cùng một gói đi qua nhiều interface ảo. Bắt trên mọi interface cho ra nhiều bản của mỗi gói trong cùng một điểm bắt. Với giao thức trên UDP, pipeline sẽ coi các bản đó là gửi lại ở tầng ứng dụng, theo Bảng C5-2, và deviation engine sẽ báo sai. Hãy chọn interface mà mỗi gói chỉ đi qua một lần.
- **Một biến thể, một file.** Đây là kiểu đầu vào "một PCAP mỗi case" của Q6. File chỉ chứa một UE và một procedure thì Studio mở thẳng instance, theo Bảng C7-7.
- **Giữ user plane ở mức nhỏ.** Một lệnh ping là đủ để gây Service Request. Pipeline lọc gói G-PDU, nhưng trace nhỏ thì nhanh hơn.

**Gây ra biến thể.** Bảng Z4-6 nêu việc cần làm cho mười biến thể P1 của 4G, và cho 4b. Cách đọc: cột "Trạng thái đầu" là bước 4 của Hình Z4-3; cột "Hành động" là bước 5.

**Bảng Z4-6 – Công thức gợi ý cho các biến thể P1 của 4G**

| Biến thể | Trạng thái đầu | Hành động | Cần cấu hình |
|---|---|---|---|
| 1a | UE tắt; MME không có context của SIM | Khởi động UE | UE gửi IMSI ở lần attach đầu |
| 2a | UE connected | Tắt UE theo cách bình thường | — |
| 3a | UE connected, không có lưu lượng | Chờ | Timer theo dõi hoạt động của eNB đặt ngắn |
| 4a | UE idle, sau 3a | Ping từ UE ra ngoài | — |
| 4b | UE idle, sau 3a | Ping từ phía mạng tới địa chỉ IP của UE | — |
| 5a | UE idle | Chờ | T3412 đặt ngắn ở MME |
| 6a | UE connected, ở eNB 1 | Giảm cường độ của cell 1, tăng của cell 2 | Hai eNB cùng mã vùng; không có X2 |
| 8a | UE connected, ở eNB 1 | Như 6a | eNB 2 có mã vùng ngoài TAI list |
| 9a | UE idle, ở eNB 1 | Như 6a, khi UE đang idle | Như 8a |
| 10a | UE connected | Ra lệnh detach từ MME | Cần tìm cách ra lệnh |
| 11a | UE đã attach ở MME 1, rồi tắt | Khởi động UE ở eNB nối với MME 2 | Hai MME có S10; UE giữ GUTI cũ |

Theo Bảng Z4-6, nhiều biến thể nối tiếp nhau tự nhiên: 1a, rồi 3a, rồi 4a là một chuỗi làm trong một phiên lab. Có thể bắt cả chuỗi vào một file dài và để stage Detect tách, hoặc dừng và bắt lại giữa các bước. Cách thứ hai cho file gọn hơn; cách thứ nhất nhanh hơn.

Bảng Z4-7 nêu công thức cho các biến thể P1 của 5GS mà Bảng Z4-4 ghi là có tài liệu.

**Bảng Z4-7 – Công thức gợi ý cho các biến thể P1 của 5GS**

| Biến thể | Trạng thái đầu | Hành động | Cần cấu hình |
|---|---|---|---|
| 1a | UE tắt; AMF không có context | Khởi động UE, không tự thiết lập phiên | UE không khai phiên mặc định, để 1a tách khỏi 1b |
| 1b | UE đã đăng ký, chưa có phiên | Ra lệnh thiết lập phiên từ công cụ điều khiển của UE | — |
| 2a | UE connected | Ra lệnh huỷ đăng ký từ UE | — |
| 3a | UE connected, không có lưu lượng | Chờ, hoặc ra lệnh giải phóng từ gNB | — |
| 4a | UE idle, sau 3a | Ping từ UE qua interface của phiên | — |
| 5a | UE idle | Chờ | T3512 đặt ngắn ở AMF |

Theo Bảng Z4-7, dòng 1a có một chi tiết quan trọng cho nội dung. Nhiều UE giả lập tự thiết lập phiên ngay sau khi đăng ký. Khi đó trace chứa 1a và 1b liền nhau; stage Detect vẫn tách được hai instance, vì chúng thuộc hai họ. Nhưng một trace mà 1a đứng riêng cho màn hình sạch hơn.

Sáu biến thể P1 còn lại của 5GS, là 6a, 7a, 8a, 9a, 10a và 11a, chưa có công thức. 7a không cần trace. Năm biến thể kia chờ kết quả khảo sát ở Bảng Z4-4, hoặc dùng trace thật.

**Độ phủ của công thức.** Bảng Z4-10 xếp cả 53 biến thể theo tình trạng của công thức, để FR-20 kiểm được. Cách đọc: mỗi biến thể nằm ở đúng một dòng; cột cuối nêu việc kế tiếp.

**Bảng Z4-10 – Công thức lab của 53 biến thể**

| Tình trạng | 4G | 5GS | Số | Việc kế tiếp |
|---|---|---|---|---|
| Có công thức, đã chạy ở lab | 1a, 2a, 3a, 4a | 1a, 1b, 2a, 3a, 4a | 9 | R1-02a bắt trace của từng biến thể; 3a đã có |
| Có công thức, chưa chạy | 4b, 5a, 6a, 8a, 9a, 10a, 11a | 5a | 8 | R1-02a, R1-02b và R1-02e; 4b ở R2 |
| Chưa có công thức: lab chưa chắc làm được | — | 6a, 8a, 9a, 10a, 11a | 5 | R1-02e khảo sát, rồi thêm công thức hoặc ghi "chờ trace" |
| Không cần công thức: không có message nào ở lõi | 7a | 7a | 2 | — |
| Chưa có công thức: phạm vi P2 hoặc P3 | 1c, 1d, 2b, 2c, 2d, 3b, 5b, 6b, 8b, 10b, 10c, 11b | 1c, 1d, 2b, 2c, 2d, 3b, 3c, 4b, 4c, 4d, 5b, 6b, 7b, 8b, 10b, 10c, 11b | 29 | Viết công thức ở R2, khi soạn biến thể |

Theo Bảng Z4-10, 17 biến thể có công thức và 9 trong số đó đã chạy. Trong 23 biến thể P1, năm biến thể 5GS về di động và rời mạng là chỗ trống thật sự của R1.

### Z.4.4 Lấy key log và key NAS trong lab

Trong lab, cách tốt nhất để có trace đọc được là không mã hoá. Mục này nêu cách làm điều đó, và cách lấy key khi Anh muốn thử chính việc giải mã.

Bảng Z4-8 nêu hai chế độ cho mỗi lớp bảo vệ. Cách đọc: chế độ "đơn giản" dành cho trace minh hoạ; chế độ "thử giải mã" dành cho việc kiểm pipeline ở chương C.3.

**Bảng Z4-8 – Hai chế độ bảo mật khi tạo trace lab**

| Lớp | Chế độ đơn giản | Chế độ thử giải mã |
|---|---|---|
| NAS | Đặt thuật toán mã hoá null đứng đầu danh sách ưu tiên của MME hoặc AMF. Trace thuộc tình huống 2 của Bảng C3-1 | Đặt một thuật toán có mã hoá đứng đầu. Nhập K và OPc của SIM thử vào Studio, ở mức 1 của Bảng C3-4 |
| SBI | Tắt TLS ở mọi network function. Trace thuộc tình huống 5 | Bật TLS, và lấy key log từ các network function. Trace thuộc tình huống 6 |

Theo Bảng Z4-8, với NAS, chế độ thử giải mã rất rẻ trong lab: K và OPc của SIM thử nằm ngay trong file cấu hình của UE giả lập và trong cơ sở dữ liệu thuê bao của mạng lõi. Vì trace có cả lần xác thực, mức 1 đủ để dẫn xuất mọi key, theo Hình C3-2. Một trace như vậy là golden trace lý tưởng cho việc kiểm `nas-decipher`, ở mục G.3.2.

Với SBI, hai chế độ khác nhau nhiều hơn. Việc tắt TLS là một lựa chọn cấu hình có tài liệu: cấu hình mẫu của Open5GS có tham số bật tắt TLS cho phía server và phía client của SBI. Nguồn: [thay đổi cấu hình trong bộ kiểm thử của Osmocom](https://lists.osmocom.org/hyperkitty/list/gerrit-log@lists.osmocom.org/thread/SGBGZUSQ37U2Z5Q3XGPBZHCOR6YHFSR7). Việc lấy key log thì tôi chưa tìm được tài liệu. Trong một trao đổi công khai, một người dùng hỏi tìm file key log ở đâu sau khi bật TLS, và không nhận được câu trả lời. Nguồn: [docker_open5gs, issue 267](https://www.github.com/herlesupreeth/docker_open5gs/issues/267). Vì vậy chế độ thử giải mã của SBI là một điểm mở; nó phụ thuộc thư viện TLS mà từng network function dùng có ghi key log hay không.

Về định dạng: key log mà pipeline nhận là định dạng SSLKEYLOGFILE, nay đã được mô tả trong RFC 9850. Tài liệu đó nói rõ định dạng này dành cho hệ thống mà TLS chỉ bảo vệ dữ liệu thử. Nguồn: [RFC 9850](https://www.rfc-editor.org/rfc/rfc9850.txt). Điều đó khớp với cách dự án dùng nó: key log là công cụ của lab, và với mạng thật thì việc có được key log là quyết định của nhà khai thác.

**Phiếu bàn giao.** Một trace lab chỉ có giá trị khi đi kèm thông tin để giải mã và hiểu nó. Bảng Z4-9 nêu nội dung của phiếu mà người làm lab giao cùng trace. Cách đọc: cột "Dùng ở" là nơi Studio cần thông tin đó.

**Bảng Z4-9 – Phiếu bàn giao của một trace lab**

| Mục | Nội dung | Dùng ở |
|---|---|---|
| Biến thể | Mã biến thể mà trace nhằm minh hoạ | Chọn instance, mục E.5.3 |
| File | Tên file, interface đã bắt, bộ lọc đã dùng | Tải trace, mục E.5.1 |
| Phần mềm | Tên và phiên bản của mạng lõi, trạm và UE | Ghi chú của pack; so hành vi giữa các bản |
| Topology | Địa chỉ IP và tên của từng node | Topology Map, mục C.2.3 |
| Cổng | Cổng của SBI và các cổng không chuẩn | Decode As, mục E.5.1 |
| Thuật toán NAS | Thuật toán mã hoá và toàn vẹn đã cấu hình | Đối chiếu với kết quả của Probe |
| Key | K và OPc của SIM thử; key log nếu có TLS | Nhập key, mục E.5.2 |
| Timer | Giá trị của các timer đã đổi so với mặc định | Lời giải thích của bước; giới hạn của failure signature |
| Thao tác | Các bước đã làm, theo thứ tự, kèm thời điểm | Chú thích của pack, mục E.5.5 |

Theo Bảng Z4-9, phiếu trả lời trước mọi câu hỏi mà Studio sẽ hỏi. Key của SIM thử đi theo kênh riêng với trace, và được nhập vào Key Store như mọi key khác; việc nó là key thử không miễn cho nó quy tắc ở mục C.3.9.

Dòng "thao tác" là nguồn của chú thích. Một câu như "ở giây 42, cường độ của cell 1 được hạ để gây handover" là loại thông tin không có trong trace và có giá trị cho người xem.

Tóm lại, lab mã nguồn mở phủ được các biến thể P1 cơ bản của cả hai thế hệ, với mọi giao diện trên một máy và key đã biết. Phần di động của 5GS, RRC_INACTIVE, và các biến thể cần điều khiển trạng thái của mạng lõi là chỗ trống cần khảo sát hoặc cần trace thật. Chín công thức đã chạy ở lab của repo; các công thức khác chưa được thử. Chương C.9 tiếp theo, theo thứ tự tạo, quay lại evidence plane với phần riêng tư và dữ liệu thuê bao.
