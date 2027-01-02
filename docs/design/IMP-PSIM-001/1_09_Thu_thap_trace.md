# Kế hoạch implement PSIM — Thu thập bộ trace cho 11 scenario

## Document Control

| Field | Value |
|---|---|
| Document ID | IMP-PSIM-001 |
| Document Class | Plan |
| Title | Kế hoạch implement cho 4G EPS and 5GS Procedures Visualizer — Thu thập bộ trace cho 11 scenario |
| Short Name | Kế hoạch implement PSIM |
| Version | 1.13 |
| Status | Approved |
| Date | 2027-01-02 |
| Classification | Public |
| Phase | — *(chưa xác định; dự án chưa có mô hình phase)* |
| Abstraction Level | — *(chưa xác định; dự án chưa có khung abstraction level)* |
| Owner | Platform Architect (Hoan) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan) |
| Writing Convention | Tiếng Việt kỹ thuật, câu ngắn; thuật ngữ 3GPP và tên công cụ giữ nguyên tiếng Anh |
| Naming Convention | Long Document Structuring Method v0.1; quy tắc tên file ở `0_00_Khung_quan_tri.md` |
| Revision Method | patch-don't-rewrite |
| Part | 9 of 13 |
| Sections In This Part | §9.1 đến §9.8 |
| Depends On | 1_05 |
| Creation Order | 8 of 13 |
| Parent Document | SAD-PSIM-001 |
| Parent Version | 1.30 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-30 | Author Agent (Claude) | Bản nháp đầu của part này | — | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Bỏ câu sai về `trace_id`; phiếu bàn giao theo Bảng Z4-9; trace lớn để đo; TLS của E7 ở R1 | P-04, P-06 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản khi phê duyệt; nội dung part này không đổi | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-25 | Author Agent (Claude) | `test/golden`; nhánh cập nhật golden | QD-4, QD-7 | Platform Architect (Hoan) |
| 1.2 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-009 | Platform Architect (Hoan) |
| 1.3 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | R0-18; Owner approval 2026-12-29 | Platform Architect (Hoan) |
| 1.4 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Cổng G0 | Platform Architect (Hoan) |
| 1.5 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-016, ADR-PSIM-020 | Platform Architect (Hoan) |
| 1.6 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-033 | Platform Architect (Hoan) |
| 1.7 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | TST-PSIM-004 bản 1.1 | Platform Architect (Hoan) |
| 1.8 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-054, Mục 6 | Platform Architect (Hoan) |
| 1.9 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-063, điểm PC-4 | Platform Architect (Hoan) |
| 1.10 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.11 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-070 | Platform Architect (Hoan) |
| 1.12 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Lời văn đề xuất, chưa có ADR; theo ADR-PSIM-079, Mục 4 | Platform Architect (Hoan) |
| 1.13 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095 | Platform Architect (Hoan) |

---

## 9. Thu thập bộ trace cho 11 scenario

Mục này nêu cần những trace nào, lấy từ đâu, bắt ra sao, và đưa vào repo thế nào. Đây là mục duy nhất của plan mà việc chính không phải là viết mã. SAD đã ghi rằng ba rủi ro lớn nhất của dự án đều nằm ở đầu vào; trace là đầu vào đó.

Mục này dựa trên SAD Phụ lục Z.4. Mọi công thức của Z.4 mang ghi chú "gợi ý chưa thử", và plan giữ nguyên ghi chú đó.

### 9.1 Bộ dữ liệu cần có

Story có 11 case, tức 11 scenario. Chúng mở thành 53 biến thể: 24 của 4G và 29 của 5GS. Biến thể 7a của cả hai thế hệ không có báo hiệu với mạng lõi, nên không cần trace. Còn lại 51 biến thể cần ít nhất một trace mỗi biến thể, theo Bảng G3-3 của SAD.

Bảng 22 chia nhu cầu theo release. Cách đọc: cột "Số trace tối thiểu" đếm một trace cho mỗi biến thể; thực tế nên có nhiều hơn.

**Bảng 22 – Nhu cầu trace theo release**

| Release | Biến thể cần trace | Số trace tối thiểu | Nguồn chính |
|---|---|---|---|
| R0 | 3a của 4G và 3a của 5GS | 2 | Lab |
| R1 | 23 biến thể P1, trừ 7a của hai thế hệ | 21 | Lab cho phần lab làm được; trace thật cho phần còn lại |
| R2 | 30 biến thể P2 và P3; thêm các kết cục lỗi theo X-9 | 30, cộng trace có reject và timeout | Trace thật là chính, với nhóm di động và RRC_INACTIVE |

Theo Bảng 22, tổng là 51 trace ở mức tối thiểu. Ngoài các trace theo biến thể, bộ dữ liệu cần thêm hai loại, vì Anh đã chốt ở Q6 rằng hệ thống nhận cả hai kiểu đầu vào:

- **Trace dài.** Ít nhất một trace mỗi thế hệ chứa một chuỗi procedure nối tiếp, để thử stage Detect.
- **Trace nhiều thuê bao.** Ít nhất một trace có vài UE chạy xen kẽ, để thử stage Correlate.

### 9.2 Mười một scenario và khả năng của lab

Bảng 23 đặt 11 scenario cạnh các biến thể và cạnh điều mà lab mã nguồn mở làm được. Cách đọc: hai cột cuối dùng ba mức của SAD: "có tài liệu", "dự kiến được" và "chưa rõ". Tên scenario tôi ghi theo chuỗi bài của Netmanias, và cần được đối chiếu với SOU-PSIM-001; cột "Giao diện" là suy luận của tôi từ signature ở Phụ lục Z.3.

**Bảng 23 – Mười một scenario, biến thể và khả năng của lab**

| Case | Scenario | Biến thể 4G | Biến thể 5GS | Giao diện cần bắt | Lab 4G | Lab 5GS |
|---|---|---|---|---|---|---|
| 1 | Initial Attach | 1a, 1c, 1d | 1a, 1b, 1c, 1d | 4G: S1-MME, S6a, S11, S5, Gx. 5GS: N2, SBI, N4 | 1a dự kiến được; 1c, 1d chưa rõ | 1a, 1b có tài liệu; 1c, 1d chưa rõ |
| 2 | Detach | 2a, 2b, 2c, 2d | 2a, 2b, 2c, 2d | Như case 1 | 2a dự kiến được; còn lại chưa rõ | 2a, 2b có tài liệu; 2c, 2d chưa rõ |
| 3 | S1 Release | 3a, 3b | 3a, 3b, 3c | 4G: S1-MME, S11. 5GS: N2, SBI, N4 | 3a dự kiến được | 3a, 3b có tài liệu; 3c chưa rõ |
| 4 | Service Request | 4a, 4b | 4a, 4b, 4c, 4d | Như case 3 | 4a, 4b dự kiến được | 4a, 4b có tài liệu; 4c, 4d chưa rõ |
| 5 | Periodic TAU | 5a, 5b | 5a, 5b | Như case 3 | 5a dự kiến được | 5a có tài liệu; 5b chưa rõ |
| 6 | Handover without TAU | 6a, 6b | 6a, 6b | 4G: thêm X2. 5GS: thêm Xn | 6a có tài liệu; 6b chưa rõ | Chưa rõ |
| 7 | Cell Reselection without TAU | 7a | 7a, 7b | 7a không có báo hiệu với lõi | Không cần trace | 7a không cần trace; 7b chưa rõ |
| 8 | Handover with TAU | 8a, 8b | 8a, 8b | Như case 6 | 8a dự kiến được | Chưa rõ |
| 9 | Cell Reselection with TAU | 9a | 9a | Như case 3 | 9a dự kiến được | Chưa rõ |
| 10 | Move to Another City | 10a, 10b, 10c | 10a, 10b, 10c | Như case 2 | Chưa rõ | 10b, 10c chưa rõ; 10a chưa có công thức |
| 11 | Initial Attach in Another City | 11a, 11b | 11a, 11b | 4G: thêm S10. 5GS: SBI giữa hai AMF | Chưa rõ: cần hai MME | Chưa rõ: cần hai AMF |

Theo Bảng 23, lab phủ chắc các biến thể P1 của case 1 đến 6 ở 4G, và của case 1 đến 5 ở 5GS. Có bốn chỗ trống: handover của 5GS; nhóm RRC_INACTIVE gồm 3c, 4c, 4d và 7b; các biến thể cần hai MME hoặc hai AMF; và các biến thể detach do mạng khởi tạo. Anh đã chốt ở Q9 rằng trace 5G SA thật có sẵn; bốn chỗ trống này là nơi trace thật cần nhất.

### 9.3 Chọn nguồn cho một biến thể

Hình 12 vẽ cách chọn nguồn trace cho một biến thể. Cách đọc: đi từ trên xuống; mỗi hình thoi là một câu hỏi có hoặc không.

**Hình 12 – Chọn nguồn trace cho một biến thể**

```mermaid
flowchart TD
  S["Một biến thể cần trace"]
  Q0{"Biến thể có báo hiệu với mạng lõi?"}
  N0["Không cần trace<br/>mọi bước mang trạng thái NO_PACKET"]
  Q1{"Có trace thật phù hợp, và OW-01 đã xong?"}
  R1["Dùng trace thật<br/>chỉ trong Trace Vault on-prem"]
  Q2{"Lab mã nguồn mở tạo được?"}
  L1["Bắt trong lab theo công thức của Z.4"]
  Q3{"Có công cụ ứng viên để thử?"}
  T1["Thử công cụ ứng viên"]
  W["Đánh dấu: xong, chờ trace"]
  G["Thêm trace lab vào golden<br/>để CI có phép thử"]
  S --> Q0
  Q0 -->|"Không"| N0
  Q0 -->|"Có"| Q1
  Q1 -->|"Có"| R1
  Q1 -->|"Không"| Q2
  R1 --> Q2
  Q2 -->|"Có"| L1
  Q2 -->|"Không"| Q3
  L1 --> G
  Q3 -->|"Có"| T1
  Q3 -->|"Không"| W
  T1 -->|"thành công"| G
  T1 -->|"không thành công"| W
```

Theo Hình 12, có trace thật không miễn việc tìm một trace lab. Trace thật không được vào kho mã, nên CI không dùng được nó. Một biến thể chỉ có trace thật thì chỉ được kiểm trên hệ thống on-prem. Trạng thái "xong, chờ trace" là của SAD mục G.3.6: biến thể có nội dung đã duyệt và có signature vẫn dùng được, với mọi mũi tên vẽ trung tính.

Bảng 24 nêu năm nguồn. Cách đọc: cột "Giới hạn" là lý do nguồn đó không đủ một mình.

**Bảng 24 – Năm nguồn trace**

| Nguồn | Công cụ | Phủ được | Giới hạn |
|---|---|---|---|
| Lab 4G | Open5GS phần EPC; srsRAN 4G với srsENB và srsUE nối qua ZeroMQ; GNU Radio Companion để đổi cường độ cell | P1 của case 1 đến 6; 8a và 9a dự kiến được | Giao diện vô tuyến không bắt được; X2 và hai MME chưa rõ |
| Lab 5GS | Open5GS phần 5GC, hoặc free5GC; UERANSIM | P1 của case 1 đến 5; thêm 2b, 3b, 4b | Danh sách tính năng của UERANSIM không có handover |
| Ứng viên cho handover 5GS | PacketRusher | README của dự án liệt kê Xn handover và N2 handover giữa các gNB giả lập | Chưa thử với dự án này |
| Trace thật 5G SA | Mạng của Anh, theo Q9 | Mọi biến thể của 5GS | SBI phải được bắt từ đầu kết nối và cần key log; NAS cần NEA0 hoặc key; có dữ liệu cá nhân |
| Trace tổng hợp | Script ở `test/golden/synthetic` | Trường hợp biên: frame nhiều PDU, frame hỏng, tái dùng TEID | Không thay được hành vi của thiết bị thật |

Theo Bảng 24, dòng thứ ba là điểm mới so với SAD, và mang nhãn **Đã tra cứu** cho phần "README liệt kê". SAD ghi handover của 5GS là "chưa rõ" vì UERANSIM không hỗ trợ. PacketRusher là một ứng viên đáng thử cho 6a, 6b và 8a. Có một điều tôi suy luận và chưa kiểm: công cụ giả lập cả hai gNB, nên message XnAP giữa chúng có thể không xuất hiện trên dây; khi đó các bước XnAP mang trạng thái NO_PACKET.

### 9.4 Điểm bắt và lệnh bắt

Bảng 25 nêu các giao diện cần bắt cùng cổng của chúng. Đây là Bảng Z4-5 của SAD, chép lại để người làm lab không phải mở tài liệu khác. Cách đọc: cổng của SBI do cấu hình quyết định; 7777 là cổng thấy ở Open5GS.

**Bảng 25 – Giao diện, giao thức và cổng cần bắt**

| Giao diện | Giao thức | Truyền tải và cổng |
|---|---|---|
| S1-MME | S1AP | SCTP 36412 |
| X2 | X2AP | SCTP 36422 |
| N2 | NGAP | SCTP 38412 |
| Xn | XnAP | SCTP 38422 |
| S11, S5, S10 | GTPv2-C | UDP 2123 |
| N4 | PFCP | UDP 8805 |
| S6a, Gx | Diameter | TCP hoặc SCTP 3868 |
| S1-U, N3 | GTP-U | UDP 2152 |
| SBI | HTTP/2 | TCP, cổng theo cấu hình |

Theo Bảng 25, một bộ lọc theo các cổng này lấy đủ báo hiệu và bỏ phần lớn lưu lượng khác. Lệnh bắt có dạng sau:

```bash
# Bắt đầu bắt TRƯỚC khi khởi động các network function.
# Chọn interface mà mỗi gói chỉ đi qua một lần.
dumpcap -i br-core \
  -f "sctp or udp port 2123 or udp port 8805 or port 3868 or tcp port 7777 or udp port 2152" \
  -w lab-5g-3a.pcapng
```

Sáu luật khi bắt. Bốn luật đầu là của SAD mục Z.4.3; hai luật cuối là đề xuất:

- **Bắt trước khi network function khởi động.** Trace phải có phần đầu của mỗi kết nối HTTP/2; nếu không, header nén bằng HPACK không đọc được. Cùng lý do áp cho TLS.
- **Bắt theo từng interface.** Bắt trên mọi interface cùng lúc cho ra nhiều bản của mỗi gói, và pipeline sẽ coi đó là gửi lại.
- **Một biến thể, một file.** File chỉ có một UE và một procedure thì Studio mở thẳng instance.
- **Giữ user plane nhỏ.** Một lệnh ping là đủ để gây Service Request.
- **Không cắt gói, và ghi ở định dạng PCAPNG.** Một gói bị cắt làm hỏng cây IE của popup.
- **Tính SHA-256 ngay sau khi bắt.** Mã băm đó đi vào phiếu bàn giao, ở trường `source_sha256`. Nó dùng để biết file có bị hỏng hay bị thay trên đường đi hay không.

Mã băm của file không phải là `trace_id`; bản 0.1 viết sai ở điểm này. Theo SAD mục B.5.6, `trace_id` là mã băm của dãy gói tin sau khi gộp, do stage S1 tính. Hai file chứa cùng dãy gói có thể khác nhau về byte, vì công cụ bắt ghi tên máy và phiên bản của nó vào đầu file. Người bắt trace vì vậy không tính `trace_id` và không ghi nó vào phiếu.

### 9.5 Bảo mật khi bắt

Một trace chỉ có ích khi đọc được. Bảng 26 nêu hai chế độ cho mỗi lớp bảo vệ, theo Bảng Z4-8 của SAD. Cách đọc: chế độ đơn giản dành cho trace minh hoạ; chế độ thử giải mã dành cho việc kiểm chính pipeline giải mã.

**Bảng 26 – Hai chế độ bảo mật khi tạo trace lab**

| Lớp | Chế độ đơn giản | Chế độ thử giải mã |
|---|---|---|
| NAS | Đặt thuật toán null, là EEA0 hoặc NEA0, đứng đầu danh sách ưu tiên của MME hoặc AMF | Đặt một thuật toán có mã hoá đứng đầu; giao kèm K và OPc của SIM thử |
| SBI | Tắt TLS ở mọi network function; ở Open5GS là tham số `no_tls` | Bật TLS và lấy key log theo định dạng SSLKEYLOGFILE |

Theo Bảng 26, R0 và phần lớn R1 dùng chế độ đơn giản. Hai hạng mục cần chế độ thử giải mã: phần TLS của E7, ở R1, và E14, là NAS có key, ở R2. Cách lấy key log từ network function của Open5GS là điểm mở OP-05 của SAD; nó cần được khảo sát ở đầu R1, kể cả với free5GC. Nếu lab không cho key log, E7 vẫn có phép thử: một trace tổng hợp, bắt giữa một client và một server TLS trên cùng máy. **Đã kiểm** ngày 2026-12-25 rằng cách đó chạy được với tshark 4.6.11, cho cả TLS 1.2 và TLS 1.3.

Với trace thật, phần lớn điều kiện phải được thoả lúc bắt và không sửa được sau đó. Tôi đề xuất gửi nhà khai thác bảy yêu cầu sau, ngay từ đầu R0:

1. **Điểm bắt.** Với 5GS: N2, N4 và SBI của AMF, SMF, AUSF, UDM, PCF, NRF. Với 4G: S1-MME, S11, S6a, S5 và S10.
2. **SBI.** Bắt từ trước khi kết nối HTTP/2 được lập, hoặc cho kết nối lập lại trong lúc bắt. Kèm key log nếu SBI dùng TLS.
3. **NAS.** Mạng dùng NEA0; hoặc giao key ở một trong ba mức Anh đã chốt ở X-3: K cộng OPc, KASME hoặc KAMF, hoặc KNASenc.
4. **Bản đồ node.** Danh sách địa chỉ của từng node, để lập Topology Map; và độ lệch đồng hồ giữa các điểm bắt nếu biết.
5. **Định dạng.** PCAPNG, không cắt gói. Lọc user plane được, nhưng giữ End Marker của GTP-U.
6. **Nội dung.** Nếu được, một UE thử đi đúng chuỗi 11 case; nếu không, các khoảng thời gian có procedure cần.
7. **Đường giao.** Trace đi thẳng vào thư mục chờ của Trace Vault on-prem. Nó không đi qua thư điện tử và không đi qua máy phát triển.

### 9.6 Công thức gây ra từng scenario trong lab

Bảng 27 nêu việc cần làm trong lab cho các biến thể P1 của từng scenario. Đây là Bảng Z4-6 và Bảng Z4-7 của SAD, xếp lại theo case. Cách đọc: mỗi ô ghi trạng thái đầu, rồi hành động gây ra procedure.

**Bảng 27 – Công thức gợi ý cho các biến thể P1, theo scenario**

| Case | 4G | 5GS | Cấu hình cần |
|---|---|---|---|
| 1 | UE tắt, MME không có context: khởi động UE | 1a: UE tắt, khởi động UE mà không tự lập phiên. 1b: UE đã đăng ký, ra lệnh lập phiên | 4G: UE gửi IMSI ở lần attach đầu. 5GS: UE không khai phiên mặc định |
| 2 | UE connected: tắt UE theo cách bình thường | UE connected: ra lệnh huỷ đăng ký từ UE | — |
| 3 | UE connected, không có lưu lượng: chờ | Chờ, hoặc ra lệnh giải phóng từ gNB | 4G: timer theo dõi hoạt động của eNB đặt ngắn |
| 4 | UE idle sau 3a: ping từ UE ra ngoài | UE idle sau 3a: ping từ UE qua interface của phiên | — |
| 5 | UE idle: chờ | UE idle: chờ | T3412 đặt ngắn ở MME; T3512 đặt ngắn ở AMF |
| 6 | UE connected ở eNB 1: giảm cường độ cell 1, tăng cell 2 | Chưa có công thức | Hai eNB cùng mã vùng; không có X2 |
| 7 | Không cần trace | Không cần trace | — |
| 8 | Như case 6 | Chưa có công thức | eNB 2 có mã vùng nằm ngoài TAI list |
| 9 | UE idle ở eNB 1: làm như case 6 khi UE đang idle | Chưa có công thức | Như case 8 |
| 10 | UE connected: ra lệnh detach từ MME | Chưa có công thức | Cần tìm cách ra lệnh |
| 11 | UE đã attach ở MME 1 rồi tắt: khởi động UE ở eNB nối với MME 2 | Chưa có công thức | Hai MME có S10 với nhau; UE giữ GUTI cũ |

Theo Bảng 27, nhiều biến thể nối tiếp nhau tự nhiên. Chuỗi 1a, 3a, 4a, 5a, 2a làm được trong một phiên lab cho mỗi thế hệ. Bắt cả chuỗi vào một file cho ra trace dài mà Mục 9.1 cần; dừng và bắt lại giữa các bước cho ra các file theo biến thể. Nên làm cả hai.

### 9.7 Cấu trúc bộ dữ liệu và phiếu bàn giao

Trace lab và trace tổng hợp nằm trong repo, cạnh mã, theo Bảng G3-3 của SAD. Tôi đề xuất giữ chúng thẳng trong Git khi file nhỏ hơn 5 MB; đây là điểm I-12 ở Bảng 31. Sơ đồ dưới đây là bố cục tôi đề xuất:

```text
test/golden/
├── lab/
│   ├── 4g/3a/
│   │   ├── lab-4g-3a.pcapng
│   │   ├── handover.yaml      # phiếu bàn giao
│   │   ├── topology.yaml      # Topology Map: từ địa chỉ sang node
│   │   ├── keys/              # chỉ dữ liệu của SIM thử và key log của lab
│   │   ├── labels.yaml        # nhãn do người xác nhận
│   │   └── expected/          # kết quả mong đợi của từng stage
│   └── 5g/3a/
├── long/                      # trace dài và trace nhiều thuê bao
├── synthetic/                 # script sinh trace, và trace sinh ra
└── COVERAGE.md                # 53 biến thể: nguồn, trạng thái, người duyệt
```

Mỗi trace đi kèm một phiếu bàn giao. Phiếu dưới đây đã được đối chiếu với chín mục của Bảng Z4-9 trong SAD; chú thích bên phải nêu mục tương ứng. Các trường không có trong Bảng Z4-9, như `source_sha256` và `captured_on`, là đề xuất thêm:

```yaml
schema_version: 1
variant: 4g/3a                          # Biến thể
source: lab                             # lab | real | synthetic
captured_on: "2027-01-08"
captured_by: <người bắt>
files:                                  # File: mỗi điểm bắt một mục
  - name: lab-4g-3a.pcapng
    source_sha256: <kết quả của sha256sum, ngay sau khi bắt>
    point: core-host
    interface: br-core
    filter: "sctp or udp port 2123 or port 3868 or udp port 2152"
    started_before_nf: true
software:                               # Phần mềm
  core: open5gs <phiên bản>
  ran: srsRAN 4G <phiên bản>
  ue: srsUE <phiên bản>
topology: topology.yaml                 # Topology: địa chỉ và tên của từng node
ports: {sbi: null, nonstandard: []}     # Cổng của SBI, và cổng không chuẩn
nas_algorithms: {ciphering: EEA0, integrity: EIA2}    # Thuật toán NAS đã cấu hình
keys: {nas: none, tls: none}            # Key: tên file trong keys/, hoặc none
timers: {enb_inactivity_s: 10}          # Timer đã đổi so với mặc định
actions:                                # Thao tác, theo thứ tự, kèm thời điểm
  - {at: "10:02:05", do: Bật srsUE; UE attach bằng IMSI}
  - {at: "10:02:20", do: Dừng mọi lưu lượng của UE}
  - {at: "10:02:31", do: Không thao tác; eNB khởi đầu S1 Release}
```

Ba điểm về phiếu này:

- **Thời điểm của thao tác là phần có giá trị nhất.** Nó cho người dán nhãn biết mỗi procedure bắt đầu ở đâu, và biến thành chú thích của pack. Ghi nó trong lúc làm, không ghi lại từ trí nhớ.
- **Key không nằm trong phiếu.** Trường `keys` chỉ ghi tên file. K, OPc của SIM thử và key log nằm trong thư mục `keys/` của trace đó. Với trace thật, key đi theo kênh riêng và không bao giờ vào repo.
- **Lược đồ của phiếu chưa có trong SAD.** Phụ lục Z.2 không có lược đồ cho file này. R0-04 viết nó thành JSON Schema, và skill `golden-trace` kiểm phiếu theo lược đồ đó.

Hình 13 vẽ vòng đời của một trace lab, từ lúc bắt tới lúc thành golden. Cách đọc: mỗi trạng thái là một chặng; nhãn trên mũi tên là điều kiện để đi tiếp.

**Hình 13 – Vòng đời của một trace lab**

```mermaid
stateDiagram-v2
  state "Đã bắt" as CAP
  state "Đã bàn giao" as HND
  state "Đã chạy pipeline" as RUN
  state "Đã dán nhãn" as LAB
  state "Golden" as GLD
  state "Bị loại" as REJ
  [*] --> CAP
  CAP --> HND : kèm phiếu bàn giao và mã băm của file
  HND --> RUN : chạy từ psim ingest tới psim bind
  RUN --> LAB : một người xác nhận instance và binding
  RUN --> REJ : thiếu message bắt buộc, hoặc có gói trùng
  LAB --> GLD : pull request có expected, được Anh duyệt
  REJ --> CAP : bắt lại
  GLD --> [*]
```

Theo Hình 13, thư mục `expected/` không được viết tay. Pipeline sinh ra nó, một người xác nhận, rồi nó vào repo qua một pull request trên nhánh `test/PSIM-<n>-update-golden-<tên>`. Từ đó nó được đối xử như mã nguồn: có phiên bản, có review, và có người chịu trách nhiệm. Skill `golden-trace` đi đúng vòng đời này.

Trace thật không đi theo sơ đồ trên. Nó nằm trong Trace Vault, thuộc lớp `real`, và có hạn giữ đề xuất là sáu tháng, theo Bảng G2-4 của SAD.

### 9.8 Thứ tự thu thập

Bảng 28 xếp việc thu thập theo thời gian. Cách đọc: cột "Ai" phân biệt việc Anh làm ở lab, có Claude Code giúp viết cấu hình và script trong `lab/`, với việc của Trace Custodian trên on-prem.

**Bảng 28 – Thứ tự thu thập trace**

| Thời điểm | Việc | Ai |
|---|---|---|
| Ngày đầu của R0 | Dựng lab 4G và lab 5GS, theo OW-08; bắt 3a của hai thế hệ; gửi bảy yêu cầu về trace thật, theo OW-04; giao đối chiếu pháp lý OW-01 | Anh |
| Trong R0 | Bắt chuỗi 1a, 3a, 4a, 5a, 2a của hai thế hệ; thử 6a của 4G | Anh |
| Trước R0-15 | Có file lớn khoảng 1 GB cho các số đo của Bảng 33: ghép từ các trace lab ở trên, tức R0-17, hoặc trace thật nếu đã có | Claude Code cho file ghép; Trace Custodian cho trace thật |
| Đầu R1 | Bắt 8a và 9a của 4G; thử PacketRusher cho handover của 5GS; khảo sát các dòng "chưa rõ" và cách lấy key log | Anh |
| Trong R1 | Bắt trace lab có SBI qua TLS kèm key log, cho E7. Nhận trace thật đầu tiên sau OW-01 và sau một lần phục hồi thử đạt; chạy phần riêng của golden trên on-prem | Anh; Trace Custodian |
| R2 | Biến thể P2 và P3; trace NAS có mã hoá kèm K và OPc; trace thật có SBI qua TLS kèm key log, theo OW-05; trace có reject và timeout | Anh và Trace Custodian |

Theo Bảng 28, việc về trace bắt đầu cùng ngày với việc về mã, không sau nó. Trace của 3a là điều kiện của R0-07 và của R0-17, và yêu cầu về trace thật mất thời gian chờ mà không ai rút ngắn được.

Tóm lại, bộ dữ liệu có 51 trace theo biến thể, cộng trace dài và trace nhiều thuê bao. Lab cho phần cơ bản và cho CI; trace thật cho phần lab không làm được. Mục 10 nêu các trace đó được dùng để kiểm ra sao.

---

*Hết part 9 of 13. Part kế theo thứ tự đọc: `1_10_Kiem_rui_ro_buoc_tiep_theo.md`.*
