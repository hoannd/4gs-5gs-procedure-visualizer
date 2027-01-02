# Giải pháp kiến trúc chi tiết — IMS, VoNR và charging

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — IMS, VoNR và charging |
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
| Part | 40 of 50 |
| Sections In This Part | §F.5.1 đến §F.6.4 |
| Depends On | F01, C03b |
| Creation Order | 46 of 50 |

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
| 1.26 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## F.5 IMS, VoLTE và VoNR

Chương này mô tả Extension Pack `ims`, thuộc R5: thoại trên mạng dữ liệu. Story lõi kết thúc ở chỗ UE có một phiên dữ liệu. Pack này kể điều xảy ra bên trong phiên đó khi người dùng đăng ký dịch vụ thoại và gọi một cuộc.

IMS khác các miền trước ở một điểm căn bản: nó là một tầng báo hiệu thứ hai, chạy bên trên tầng của mạng lõi. SIP giữa UE và IMS đi như dữ liệu người dùng qua phiên của mạng lõi. Rồi IMS quay lại yêu cầu mạng lõi cấp tài nguyên cho cuộc gọi. Một cuộc gọi VoLTE vì vậy là hai procedure lồng vào nhau: một phiên SIP, và một lần lập bearer dành riêng. Cho người học thấy hai tầng đó khớp vào nhau thế nào là giá trị chính của pack.

Mọi story và danh sách biến thể trong chương là **Đề xuất — chờ duyệt**, theo X-4. Tên field và tên giá trị mang nhãn **Đã kiểm** được đối chiếu với tshark 4.2.2. Mô tả procedure dựa trên hiểu biết của tôi về TS 23.228, TS 24.229 và TS 33.203, và cần đối chiếu clause khi biên soạn.

### F.5.1 Procedure trong phạm vi: IMS registration, cuộc gọi đi và đến, bearer hoặc QoS flow dành riêng

Mục này đề xuất các procedure của pack, cho cả hai thế hệ.

Điều kiện đầu vào của mọi procedure là một phiên dữ liệu tới IMS: ở 4G là một kết nối PDN với APN của IMS; ở 5GS là một PDU session với DNN của IMS. Việc lập phiên đó là nội dung của story lõi. Pack bắt đầu từ lúc phiên đã có.

Bảng F5-1 nêu các biến thể đề xuất. Cách đọc: mỗi case có một biến thể cho mỗi thế hệ; cột "Tầng mạng lõi" là phần procedure diễn ra bên dưới SIP.

**Bảng F5-1 – Biến thể đề xuất của pack IMS (Đề xuất — chờ duyệt)**

| Biến thể | Procedure | Tầng mạng lõi |
|---|---|---|
| `4g/ims.1a`, `5g/ims.1a` | Đăng ký IMS: REGISTER, thách thức 401, REGISTER lần hai, 200 OK | Không có gì mới; HSS trả lời các node IMS trên Cx |
| `4g/ims.2a` | Cuộc gọi đi của VoLTE | Bearer dành riêng với QCI 1, do mạng khởi tạo qua Rx và Gx |
| `5g/ims.2a` | Cuộc gọi đi của VoNR | QoS flow với 5QI 1, qua PCF, bằng PDU Session Modification |
| `4g/ims.3a`, `5g/ims.3a` | Cuộc gọi đến, khi máy đang nghỉ | Paging và Service Request trước, như biến thể 4b của story lõi; rồi bearer hoặc QoS flow dành riêng |
| `4g/ims.4a`, `5g/ims.4a` | Kết thúc cuộc gọi: BYE | Giải phóng bearer hoặc QoS flow dành riêng |

Theo Bảng F5-1, pack có tám biến thể cho bốn case. Phần SIP của hai thế hệ gần như giống nhau, nên các bước SIP của biến thể 5GS được chép từ biến thể 4G với nhãn `same_as`. Khác biệt nằm ở tầng mạng lõi, và hai biến thể của một case là `counterpart` của nhau, để chế độ so sánh của mục E.3.7 đặt chúng cạnh nhau.

Case cuộc gọi đến nối trực tiếp với story lõi. INVITE tới một UE đang nghỉ là một gói dữ liệu xuống. Mạng lõi phản ứng như với mọi gói xuống: báo có dữ liệu, paging, rồi Service Request. Đó chính là biến thể 4b. Màn hình đầu của `4g/ims.3a` là các bước của `4g/4b`, chép với `same_as`; người học thấy vì sao procedure đó tồn tại.

Ba thứ tôi đề xuất để ngoài bản đầu của pack: EPS fallback, là trường hợp một cuộc gọi bắt đầu trên 5GS và được chuyển sang EPS, cần cả pack `n26`; chuyển cuộc gọi sang mạng chuyển mạch kênh; và tin nhắn trên IMS. EPS fallback là ứng viên đầu tiên để thêm sau, vì nó là cách thoại chạy ở nhiều mạng 5G hiện nay.

Hình F5-1 vẽ khung của biến thể `4g/ims.2a`, tức điều chương này gọi là hai procedure lồng nhau. Cách đọc: các mũi tên của SIP đi giữa UE và IMS; khối ở giữa là phần mạng lõi được kích hoạt bởi câu trả lời 183.

**Hình F5-1 – Khung của cuộc gọi đi VoLTE với bearer dành riêng (Đề xuất — chờ duyệt)**

```mermaid
sequenceDiagram
  participant U as UE
  participant E as eNB và MME
  participant G as S-GW và P-GW
  participant R as PCRF
  participant P as P-CSCF
  participant S as S-CSCF và phía bị gọi
  Note over U,S: Phase 1, mời
  U->>P: INVITE, mang SDP offer
  P->>S: INVITE
  S-->>P: 183 Session Progress, mang SDP answer
  Note over E,P: Phase 2, cấp tài nguyên cho media
  P->>R: AA-Request trên Rx, mô tả luồng media
  R->>G: Re-Auth-Request trên Gx, cài luật cho luồng media
  G->>E: Create Bearer Request, QCI 1
  E->>U: Activate Dedicated EPS Bearer Context Request
  U-->>E: Activate Dedicated EPS Bearer Context Accept
  E-->>G: Create Bearer Response
  G-->>R: Re-Auth-Answer
  R-->>P: AA-Answer
  P-->>U: 183 Session Progress
  Note over U,S: Phase 3, đổ chuông và trả lời
  U->>P: PRACK
  S-->>U: 180 Ringing
  S-->>U: 200 OK cho INVITE
  U->>P: ACK
  Note over U,S: Media chạy trên bearer dành riêng
```

Theo Hình F5-1, điểm nối của hai tầng là SDP. Câu trả lời 183 mang địa chỉ và cổng của luồng thoại. P-CSCF chép chúng vào yêu cầu trên Rx. PCRF đổi chúng thành luật. P-GW đổi luật thành bộ lọc gói của bearer mới. Cùng một cặp cổng đi qua bốn giao thức, và người xem lần theo được nó qua bốn popup.

### F.5.2 SIP, SDP, RTP và Diameter Rx hoặc N5

Mục này nêu các giao thức mà pack thêm, và cách một cuộc gọi được nối với UE của nó.

Bảng F5-2 nêu các giao thức. Cách đọc: cột "Adapter" cho biết phần nào mới, phần nào dùng lại của lõi.

**Bảng F5-2 – Giao thức của pack IMS**

| Giao thức | Ở đâu | Adapter |
|---|---|---|
| SIP | Gm, giữa UE và P-CSCF; Mw, giữa các CSCF; ISC, tới máy chủ ứng dụng thoại | Mới |
| SDP | Trong body của SIP | Phần của adapter SIP: đưa loại media, cổng và chiều vào `attrs` |
| RTP | Luồng thoại | Không có adapter; xem bên dưới |
| Diameter Cx | Giữa I-CSCF, S-CSCF và HSS | Adapter Diameter của lõi; thêm một application |
| Diameter Rx | Giữa P-CSCF và PCRF, hoặc PCF | Adapter Diameter của lõi; thêm một application |
| N5 | Giữa P-CSCF và PCF, trên SBI | Adapter SBI của lõi; thêm service operation |
| Gx, GTPv2-C, S1AP, NAS; và các giao thức tương ứng của 5GS | Tầng mạng lõi | Của lõi |

Theo Bảng F5-2, adapter thật sự mới chỉ có một: SIP. Phụ lục Z.1.4 đã liệt kê field khởi đầu của nó ở Bảng Z1-15. **Đã kiểm** thêm trong từ điển Diameter của tshark 4.2.2: application 16777216 là Cx và 16777236 là Rx; các command 300 đến 305 của Cx, và 265, 258, 274, 275 của Rx, đều có tên.

**Adapter SIP.** SIP là giao thức văn bản, nên adapter của nó khác các adapter nhị phân ở ba điểm:

- **Tên message.** Request mang tên của phương thức, ví dụ `sip.INVITE`. Response mang phương thức của giao dịch và mã trạng thái, ví dụ `sip.INVITE.183`. Cách đặt này giữ cho `200 OK` của INVITE và `200 OK` của BYE là hai loại message khác nhau, điều mà scenario cần.
- **Giao dịch và hội thoại.** `txn` dựng từ tham số nhánh của header Via và từ CSeq. Một cuộc gọi là một hội thoại, nhận ra bằng Call-ID.
- **Cause.** Mã trạng thái từ 400 trở lên là một sự từ chối. Header Reason, khi có, đi vào `cause`.

**Rx hay N5.** Ở 5GS, P-CSCF nói với PCF theo một trong hai cách: bằng Diameter Rx, như ở 4G; hoặc bằng một service của PCF trên SBI, qua điểm tham chiếu N5. Biến thể `5g/ims.2a` khai cả hai trong `any` của bước tương ứng, theo Bảng D1-4, nên một trace dùng cách nào cũng bind được. Một ghi chú từ lab: theo [một thảo luận của dự án docker_open5gs](https://www.github.com/herlesupreeth/docker_open5gs/discussions/208), trong bộ lab VoNR đó P-CSCF nối thẳng với PCF qua Rx, như nó nối với PCRF ở 4G.

**RTP.** Tên của mục có RTP, và cần nói rõ pack làm gì với nó. Luồng thoại là nội dung của người dùng, thuộc lớp D của Bảng C9-1, lớp luôn bị bỏ ở mọi chế độ. Pack vì vậy không giữ gói RTP. Trên diagram, luồng thoại là một dải kiểu `tunnel`, vẽ trên bearer dành riêng, không có bằng chứng theo gói. Bằng chứng rằng media đã được cấp đường nằm ở báo hiệu: bộ lọc gói của bearer khớp với cổng trong SDP. Tôi đề xuất một tuỳ chọn, tắt theo mặc định: khi trace có RTP, stage S1 đếm số gói và ghi thời điểm đầu, cuối của mỗi luồng, rồi bỏ gói. Con số đó cho dải media một dòng "đã thấy luồng", mà không giữ một byte thoại nào.

**Tương quan.** Lõi nối message với UE. Pack thêm một loại ngữ cảnh con, theo Bảng F1-4: hội thoại SIP. Bảng F5-3 nêu các luật nối nó với UE và với bearer. Cách đọc: cột "Độ mạnh" theo thang của mục C.6.2.

**Bảng F5-3 – Luật tương quan của pack IMS**

| Luật | Nối gì | Độ mạnh |
|---|---|---|
| Địa chỉ của UE | Địa chỉ nguồn của SIP trên Gm với địa chỉ IP mà P-GW hoặc SMF đã cấp cho phiên IMS của UE | Mạnh |
| Định danh riêng | Tên người dùng trong xác thực của REGISTER, vốn dựng từ IMSI, với IMSI của UE | Mạnh |
| Định danh công khai | Số thuê bao trong các header của SIP với MSISDN của UE | Mạnh, khi UE Context có MSISDN |
| Hội thoại | Mọi message SIP có cùng Call-ID | Mạnh |
| Phiên Rx | Địa chỉ IP của UE trong yêu cầu trên Rx với phiên IMS của UE | Mạnh |
| Bearer với cuộc gọi | Cổng trong SDP với bộ lọc gói của bearer dành riêng; và tên luật trên Gx với phiên Rx | Mạnh, khi cổng khớp |
| Cx | Định danh công khai và riêng trong message Cx với đăng ký của UE | Mạnh |

Theo Bảng F5-3, luật đầu là luật gánh phần lớn công việc, và nó là kiểu "địa chỉ hoá" đã có trong lõi. Nó cũng là luật cần thận trọng nhất: địa chỉ IP được cấp lại cho UE khác sau khi phiên kết thúc. Luật vì vậy mang khoảng hiệu lực theo thời gian, như luật về TEID ở mục C.6.4. **Đã kiểm**: các field mà bảng dựa vào tồn tại, gồm `diameter.Framed-IP-Address`, `diameter.Flow-Description`, `diameter.Charging-Rule-Name`, `diameter.Public-Identity`, `sdp.media.port`, và hai field QCI của GTPv2 và của NAS.

### F.5.3 IPsec trên Gm

Mục này mô tả lớp bảo mật giữa UE và P-CSCF. Nó cũng dùng ESP, như non-3GPP access, nhưng khác ở một điểm làm nó dễ hơn nhiều: key của nó dẫn xuất được từ key của SIM.

Trong đăng ký IMS, REGISTER đầu tiên đi không bảo vệ. Mạng trả lời 401, mang một thách thức xác thực. UE và P-CSCF mỗi bên tính ra hai key từ thách thức đó và từ key của thuê bao, rồi dựng các tunnel ESP giữa hai bên. Từ REGISTER thứ hai trở đi, mọi message SIP đi trong các tunnel đó. Hai bên thoả thuận thuật toán và mã SPI ngay trong hai message đầu, bằng các header về bảo mật.

Hình F5-2 vẽ cách pack lấy key cho ESP. Cách đọc: đi từ trên xuống; mọi đầu vào ở hàng trên có trong trace, trừ key của SIM.

**Hình F5-2 – Dẫn xuất key cho ESP trên Gm (Đề xuất — chờ duyệt)**

```mermaid
flowchart TD
  K["Key loại sim trong Key Store: K và OPc"]
  N["Thách thức trong câu trả lời 401: field sip.auth.nonce"]
  H["Header bảo mật của REGISTER và của 401: thuật toán, SPI, cổng"]
  A{"Thuật toán mã hoá là null?"}
  D["Tính hai key của phiên từ K, OPc và thách thức"]
  T["Dựng các dòng của bảng esp_sa: địa chỉ, SPI, thuật toán, key"]
  P["Bật preference giải mã ESP với mã hoá null"]
  W["tshark đọc SIP bên trong ESP"]
  X["Trạng thái CIPHERED, lý do ipsec_no_key"]
  Q{"Có key loại sim cho thuê bao này?"}
  N --> A
  H --> A
  A -->|"Có"| P
  A -->|"Không"| Q
  Q -->|"Có"| D
  Q -->|"Không"| X
  K --> D
  D --> T
  H --> T
  T --> W
  P --> W
```

Theo Hình F5-2, có hai đường tới SIP đọc được, và cả hai nhẹ hơn trường hợp của chương F.4. Bảng F5-4 tóm tắt. Cách đọc: cột "Cần gì" là thứ Trace Custodian phải cung cấp.

**Bảng F5-4 – Ba trường hợp của ESP trên Gm**

| Trường hợp | Cần gì | Kết quả |
|---|---|---|
| Mạng chỉ bảo vệ toàn vẹn, mã hoá null | Không cần key; khai rằng mạng dùng mã hoá null | Đọc được, qua preference `esp.enable_null_encryption_decode_heuristic` đã nêu ở mục C.3.8 |
| Mạng có mã hoá; có key loại `sim` | K và OPc của thuê bao, như cho giải mã NAS ở mức 1 | Đọc được; pack tự dựng bảng key |
| Mạng có mã hoá; không có key loại `sim` | — | Hai message đầu đọc được; phần còn lại ở trạng thái CIPHERED |

Theo Bảng F5-4, một trace lab với SIM thử đọc được trọn vẹn mà không cần lấy gì từ log của P-CSCF. Đó là khác biệt với non-3GPP access, nơi key của IPsec không dẫn xuất được từ SIM. **Đã kiểm**: các field mà Hình F5-2 dùng tồn tại trong tshark 4.2.2, gồm `sip.auth.nonce`, `sip.Security-Client`, `sip.Security-Server`, và hai field SPI của cơ chế bảo mật.

Bước dẫn xuất này là một bước của stage S3, theo hợp đồng ở Bảng F1-4. Nó là mã của pack, và là phần chưa được kiểm của chương: quy tắc mở rộng hai key của phiên thành key của từng thuật toán ESP nằm trong TS 33.203, và tôi chưa chạy nó trên một trace thật. Nó được ghi vào danh sách điểm mở ở mục G.5.2.

Ngay cả ở trường hợp xấu nhất, đăng ký IMS vẫn có bằng chứng ở phía sau P-CSCF. Các message giữa P-CSCF, I-CSCF và S-CSCF, và các message Cx tới HSS, không đi trong ESP của Gm. Một điểm bắt ở phía trong của IMS thấy chúng ở dạng đọc được.

### F.5.4 Lifeline IMS và màn hình

Mục này nêu các node mới, và cách một màn hình giữ được hai tầng báo hiệu mà không rối.

Bảng F5-5 nêu lifeline mới. Cách đọc: cột "Vai" nói node làm gì trong story.

**Bảng F5-5 – Lifeline của pack IMS**

| Lifeline | Vai |
|---|---|
| `pcscf` | Điểm đầu của IMS với UE; đầu kia của ESP trên Gm; nói với PCRF hoặc PCF về tài nguyên |
| `icscf` | Hỏi HSS xem S-CSCF nào phục vụ thuê bao |
| `scscf` | Giữ đăng ký của thuê bao; định tuyến cuộc gọi |
| `tas` | Máy chủ ứng dụng thoại; thực hiện các dịch vụ của cuộc gọi |
| `remote` | Phía bên kia của cuộc gọi: một node đại diện cho mạng hoặc UE bị gọi |

Theo Bảng F5-5, pack vẽ phía bên kia của cuộc gọi như một lifeline duy nhất. Story kể về một người dùng; máy của người kia, và mạng của họ, nằm ngoài câu chuyện. HSS, PCRF và PCF dùng lại loại lifeline của lõi. Nhiều mạng đặt I-CSCF và S-CSCF trên cùng một máy; Topology Map cho một node mang hai vai, và các message giữa hai vai đó sẽ không có trong trace, như mục C.5.5 đã nêu.

Một màn hình cuộc gọi có tới mười lifeline: UE, hai node của RAN và quản lý di động, hai gateway, node chính sách, và bốn node IMS. Pack dùng ba cách để giữ màn hình đọc được:

- **Chia màn hình theo phase của Hình F5-1.** Biến thể `4g/ims.2a` có ba màn hình: `invite`, `bearer`, và `answer`. Màn hình `bearer` là màn hình duy nhất cần mọi lifeline của mạng lõi.
- **Nhóm lifeline theo tầng.** Lifeline được xếp thành hai nhóm, mạng lõi và IMS, theo cơ chế nhóm của mục E.3.2. Người xem thu gọn một nhóm thành một cột khi muốn theo dõi nhóm kia.
- **Màu theo tầng.** Mũi tên của SIP và mũi tên của mạng lõi mang hai màu nền nhãn khác nhau, kèm một biểu tượng, để không dựa riêng vào màu.

**Trạng thái.** Pack thêm hai trạng thái vào badge của UE, cạnh các trạng thái của mạng lõi: trạng thái đăng ký IMS, và trạng thái cuộc gọi. Chúng dùng bước `state` của mục D.1.4 với một nhóm trạng thái mới do pack khai.

**Spec Entry.** SIP không có bảng IE như NAS hay GTPv2-C. Tab Spec của một message SIP vì vậy dựa trên Spec Entry viết tay, với `kind` là `manual`: danh sách header mà hồ sơ IMS của 3GPP đòi cho message đó. Khối lượng là vài chục entry, và là phần biên soạn riêng của pack.

**Riêng tư.** IMS mang nhiều định danh hơn mọi miền khác, và có một loại mới: định danh của người thứ ba. Số của người bị gọi là dữ liệu cá nhân của một người không liên quan tới trace. Danh mục riêng tư của pack thay: mọi địa chỉ SIP, ở mọi header; tên hiển thị; định danh riêng dùng trong xác thực; địa chỉ IP trong SDP; và thông tin về cell trong header mô tả mạng truy cập. Bảng C9-2 đã dự trù dòng "URI có định danh" cho việc này: phần định danh bị thay, cấu trúc của địa chỉ được giữ.

### F.5.5 Nhu cầu trace

Mục này nêu điểm bắt cần có, một cạm bẫy về vị trí bắt SIP, và khả năng tạo trace trong lab.

Bảng F5-6 nêu nhu cầu. Cách đọc: cột "Điểm bắt" tách phần IMS khỏi phần mạng lõi.

**Bảng F5-6 – Nhu cầu trace của pack IMS**

| Biến thể | Điểm bắt của IMS | Điểm bắt của mạng lõi | Key |
|---|---|---|---|
| Đăng ký, 1a | Gm ở phía P-CSCF; Mw; Cx | Không bắt buộc | Key `sim` nếu Gm có mã hoá |
| Cuộc gọi đi, 2a | Gm; Mw; Rx hoặc N5 | Gx và S5, S11, S1-MME; hoặc N7, N4, N11, N2 | Như trên; NAS nếu có mã hoá; key log nếu SBI có TLS |
| Cuộc gọi đến, 3a | Như 2a | Như 2a, thêm phần paging | Như trên |
| Kết thúc, 4a | Gm; Rx hoặc N5 | Như 2a | Như trên |

Theo Bảng F5-6, một cuộc gọi cần điểm bắt ở cả hai tầng, đồng bộ về thời gian. Stage S1 gộp chúng, với phép chỉnh lệch đồng hồ của mục C.2.2.

**Bắt SIP ở đâu.** Có một cạm bẫy. Giữa UE và P-GW, SIP nằm trong GTP-U, như mọi dữ liệu người dùng. Stage S1 bỏ các gói đó, theo mục C.2.2. Một trace chỉ có S1-U hoặc N3 vì vậy sẽ không còn SIP sau khi nhận. SIP phải được bắt ở phía sau gateway: trên đường giữa P-GW hoặc UPF và P-CSCF, hoặc ngay tại P-CSCF. Ở đó nó là IP thường. Bản đầu của pack chỉ hỗ trợ cách bắt này. Việc giữ lại và bóc vỏ riêng các gói GTP-U mang SIP là một mở rộng của stage S1; tôi để nó ngoài đề xuất, và ghi nó ở mục G.5.2.

**Lab.** Miền này có đường tạo trace trong lab rõ hơn các miền khác của band F. Tài liệu của Open5GS có một [hướng dẫn dựng VoLTE bằng Docker](https://git.sysmocom.de/sysmocom/open5gs/src/commit/152b4400f849eccffb878503cdde7b429e852c8f/docs/_docs/tutorial/03-VoLTE-dockerized.md), tự mô tả là một bộ cài rồi chạy của Open5GS cùng IMS của Kamailio, dành cho việc học VoLTE. [Một bộ cấu hình VoLTE cho docker_open5gs](https://github.com/s5uishida/docker_open5gs_volte_sms_config) cho biết S-CSCF và I-CSCF của Kamailio nói với HSS của Open5GS qua Cx. [Trang mô tả dự án docker_open5gs](https://awesome.ecosyste.ms/projects/github.com%2Fherlesupreeth%2Fdocker_open5gs) liệt kê IMS cho cả VoLTE và VoNR. Các biến thể của Bảng F5-1 vì vậy có đường tạo trace. Hai điều tôi chưa kiểm: các hướng dẫn đó dùng điện thoại thật với SIM lập trình được, không phải UE giả lập; và cấu hình mã hoá trên Gm của bộ lab.

Tóm lại, pack IMS thêm một tầng báo hiệu bên trên mạng lõi, với một adapter mới là SIP và năm lifeline. Nội dung đáng dạy nhất là chỗ hai tầng gặp nhau: SDP thành yêu cầu trên Rx, thành luật trên Gx, thành bearer dành riêng. Bảo mật trên Gm dùng ESP, nhưng key của nó dẫn xuất được từ key của SIM, hoặc không cần khi mạng dùng mã hoá null. Luồng thoại không bao giờ được giữ. Chương F.6 tiếp theo mô tả miền cuối: ai đếm, và ai trả tiền.

## F.6 Charging

Chương này mô tả Extension Pack `charging`, thuộc R5, và là pack cuối của band F. Trong mọi procedure của story lõi, có một bên vắng mặt: hệ thống tính cước. Mỗi lần một phiên được lập, được dùng, và được đóng, mạng lõi báo cho hệ thống đó, và với thuê bao trả trước, xin phép nó. Pack này đưa bên vắng mặt đó vào diagram.

Charging khác các miền khác ở chỗ nó hiếm khi là một procedure đứng riêng. Nó là các sự kiện gắn vào procedure khác: một request khi Attach, một request khi hạn mức hết, một request khi Detach. Câu hỏi thiết kế chính của chương vì vậy nằm ở mục F.6.3: gắn các sự kiện đó vào scenario thế nào mà không chép lại cả story lõi.

Mọi story và danh sách biến thể trong chương là **Đề xuất — chờ duyệt**, theo X-4.

### F.6.1 Charging của 4G: Gy, Ro, Rf

Mục này mô tả ba giao diện charging của 4G mà tên mục nêu, và pack dùng gì để đọc chúng.

Có hai kiểu charging. Online: mạng xin hạn mức trước khi cho dùng, và dừng dịch vụ khi hạn mức hết; kiểu này dành cho trả trước. Offline: mạng ghi lại việc đã dùng, để tính sau. Bảng F6-1 nêu ba giao diện. Cách đọc: cột "Giao thức" dùng tên trong từ điển Diameter của tshark, **Đã kiểm** với bản 4.2.2.

**Bảng F6-1 – Giao diện charging của 4G**

| Giao diện | Giữa | Kiểu | Giao thức |
|---|---|---|---|
| Gy | P-GW và hệ thống charging online | Online, cho phiên dữ liệu | Application 4, Diameter Credit Control; command 272, Credit-Control |
| Ro | Node của IMS, thường là máy chủ ứng dụng thoại, và hệ thống charging online | Online, cho cuộc gọi | Như Gy |
| Rf | Node của IMS và chức năng thu dữ liệu cước | Offline | Application 3, Diameter Base Accounting; command 271, Accounting |

Theo Bảng F6-1, cả ba là Diameter, và adapter Diameter của lõi đọc được chúng. Pack không thêm adapter. Nó thêm hai application vào bảng của adapter, và các AVP về hạn mức vào danh sách field; Bảng Z1-17 đã liệt kê chúng.

Một phiên charging online có ba loại request, phân biệt bằng một AVP. **Đã kiểm** trong bảng giá trị: `diameter.CC-Request-Type` có các giá trị 1 là INITIAL_REQUEST, 2 là UPDATE_REQUEST, 3 là TERMINATION_REQUEST, và 4 là EVENT_REQUEST. Với charging offline, `diameter.Accounting-Record-Type` có các giá trị Start, Interim, Stop và Event. Hai AVP này là discriminator của mọi signature trong pack.

Hình F6-1 vẽ vòng đời của một phiên Gy, đặt cạnh các procedure của story lõi. Cách đọc: cột bên trái là điều xảy ra với UE; ba cặp mũi tên là ba loại request.

**Hình F6-1 – Vòng đời của một phiên charging online trên Gy (Đề xuất — chờ duyệt)**

```mermaid
sequenceDiagram
  participant U as UE và mạng lõi
  participant G as P-GW
  participant O as Hệ thống charging online
  Note over U,G: Attach, biến thể 4g/1a
  G->>O: Credit-Control Request, loại INITIAL, xin hạn mức
  O-->>G: Credit-Control Answer, cấp hạn mức
  Note over U,G: UE dùng dữ liệu
  G->>O: Credit-Control Request, loại UPDATE, báo đã dùng, xin thêm
  O-->>G: Credit-Control Answer, cấp thêm, hoặc báo đây là phần cuối
  Note over U,G: Detach, biến thể 4g/2a
  G->>O: Credit-Control Request, loại TERMINATION, báo phần đã dùng cuối cùng
  O-->>G: Credit-Control Answer
```

Theo Hình F6-1, request đầu và request cuối gắn với hai procedure của story lõi. Request ở giữa không gắn với procedure nào của mạng lõi: nó xảy ra khi một bộ đếm trong P-GW chạm ngưỡng. Trên trace, nó xuất hiện một mình, giữa lúc không có báo hiệu nào khác của UE.

Giao diện offline của các gateway của 4G thường là một giao thức khác, dùng để chuyển bản ghi cước. tshark có dissector cho nó, nhưng tên mục không nêu nó, và tôi để nó ngoài đề xuất.

### F.6.2 Charging của 5GS: Nchf

Mục này mô tả charging của 5GS. Ở đây hai kiểu online và offline được gộp vào một dịch vụ, và giao thức là SBI.

Network function làm việc này là CHF. **Đã tra cứu** trong mục lục của TS 32.291: CHF cung cấp dịch vụ `Nchf_ConvergedCharging`, với bốn service operation là Create, Update, Release và Notify; và một dịch vụ riêng cho trường hợp chỉ có offline. Ba operation đầu ứng với ba loại request của Gy, theo cùng thứ tự. Theo TS 32.290, PCF cũng dùng giao diện của CHF, cho việc kiểm soát hạn mức chi tiêu.

Với phiên dữ liệu, bên gọi CHF là SMF. Pack không cần adapter mới: nó thêm các operation của CHF vào bảng của mục C.5.4, và Spec Entry sinh từ OpenAPI theo mục D.5.4. Tên thuộc tính trong body, ví dụ thuộc tính mang nhóm cước hay phần đã dùng, cần được lấy từ file OpenAPI khi biên soạn; tôi không nêu chúng từ trí nhớ.

Hai điểm khác với 4G, đáng có trên diagram:

- **Một request, hai mục đích.** Cùng một request tới CHF vừa xin hạn mức, vừa báo phần đã dùng để ghi lại. Lời giải thích của bước nói rõ điều đó, và `counterpart` nối nó với cặp bước của 4G.
- **Thông báo từ CHF.** CHF có thể chủ động báo cho SMF, ví dụ yêu cầu báo lại số liệu. Đó là operation Notify, và nó đi theo chiều ngược: CHF mở kết nối tới địa chỉ mà SMF đã đăng ký. Mục C.5.4 đã mô tả cách adapter SBI học địa chỉ callback; pack dùng đúng cơ chế đó.

Charging của cuộc gọi IMS trên 5GS, trong các mạng hiện nay, phần lớn vẫn dùng Ro và Rf từ các node IMS. Biến thể tính cước cuộc gọi của pack vì vậy chỉ có ở dạng Diameter.

### F.6.3 Gắn sự kiện charging vào scenario

Đây là câu hỏi thiết kế chính của pack. Một request charging khi Attach chỉ là hai mũi tên thêm vào màn hình `session` của biến thể `4g/1a`. Viết lại cả Attach để thêm hai mũi tên là lãng phí; nhưng DSL của mục D.1.1 không có cơ chế chèn, và có lý do tốt để không có.

Bảng F6-2 nêu các biến thể đề xuất. Cách đọc: cột "Dựa trên" là biến thể lõi mà biến thể charging mở rộng.

**Bảng F6-2 – Biến thể đề xuất của pack charging (Đề xuất — chờ duyệt)**

| Biến thể | Sự kiện | Dựa trên |
|---|---|---|
| `4g/chg.1a` | Bắt đầu phiên: request loại INITIAL | `4g/1a`, màn hình `session` |
| `5g/chg.1a` | Bắt đầu phiên: Create | `5g/1b` |
| `4g/chg.2a`, `5g/chg.2a` | Cấp thêm hạn mức giữa phiên | Không dựa trên biến thể nào; đứng riêng |
| `4g/chg.2b`, `5g/chg.2b` | Hết hạn mức: câu trả lời báo phần cuối, rồi mạng đóng phiên | Đứng riêng |
| `4g/chg.3a` | Kết thúc phiên: request loại TERMINATION | `4g/2a` |
| `5g/chg.3a` | Kết thúc phiên: Release | `5g/2a` |
| `4g/chg.4a` | Cuộc gọi được tính cước: Ro từ máy chủ ứng dụng, Rf từ các CSCF | `4g/ims.2a` và `4g/ims.4a`; cần pack `ims` |

Theo Bảng F6-2, pack có mười biến thể cho bốn case. Sáu trong số đó dựa trên một biến thể đã có.

Cách gắn tôi đề xuất giữ nguyên quy tắc của DSL, và thêm một quan hệ. Hình F6-2 vẽ nó. Cách đọc: bên trái là file của biến thể lõi, không bị sửa; bên phải là file của biến thể charging.

**Hình F6-2 – Biến thể charging là một lớp mở rộng của biến thể lõi (Đề xuất — chờ duyệt)**

```mermaid
flowchart LR
  subgraph CORE["Pack lõi: 4g/1a, màn hình session"]
    C1["s1 đến s9: các bước của Attach"]
    C2["s10: Create Session Response"]
    C3["s11 trở đi"]
    C1 --> C2
    C2 --> C3
  end
  subgraph CHG["Pack charging: 4g/chg.1a, màn hình session"]
    X1["s1 đến s9: chép, same_as trỏ về lõi"]
    X2["s9a: Credit-Control Request, loại INITIAL"]
    X3["s9b: Credit-Control Answer"]
    X4["s10: chép, same_as trỏ về lõi"]
    X5["s11 trở đi: chép"]
    X1 --> X2
    X2 --> X3
    X3 --> X4
    X4 --> X5
  end
  REL["Quan hệ extends: 4g/chg.1a mở rộng 4g/1a"]
  CHG -.-> REL
  REL -.-> CORE
```

Theo Hình F6-2, cách gắn có ba phần:

- **File riêng, bước chép.** Biến thể charging là một file đầy đủ, theo quy tắc "một file cho một biến thể". Các bước của lõi được chép với nhãn `same_as`; phép kiểm của Bảng D6-3 báo khi bản chép lệch khỏi bản gốc. Các bước mới được chèn bằng hậu tố chữ, theo Bảng A5-1, nên số của các bước chép không đổi.
- **Một quan hệ mới ở cấp biến thể.** Biến thể khai rằng nó mở rộng một biến thể khác. Đây là thứ duy nhất pack cần ngoài DSL hiện có: một trường `extends`, cạnh `counterpart`.
- **Một công tắc trên màn hình.** Khi pack được cài, màn hình của `4g/1a` có một công tắc "hiện charging". Bật nó chuyển sang biến thể mở rộng, ở đúng bước đang xem, nhờ ánh xạ `same_as`. Người xem thấy hai mũi tên và một lifeline hiện ra; về dữ liệu, họ vừa chuyển giữa hai biến thể.

Cách này không thêm khái niệm vẽ nào mới. Nó dùng lại đúng cơ chế mà chế độ so sánh dùng để đi giữa hai biến thể tương ứng. Trường `extends` là một bổ sung nhỏ vào lược đồ của Phụ lục Z.2.1, và các pack khác dùng được nó: biến thể `4g/nsa.1a` ở Bảng F2-4 chính là một trường hợp như vậy.

Còn ba điểm về cách các sự kiện charging sống trong pipeline.

**Tương quan.** Phiên charging là một ngữ cảnh con của UE, theo Bảng F1-4. Bảng F6-3 nêu các luật nối. Cách đọc: mọi field trong bảng **Đã kiểm** là tồn tại trong tshark 4.2.2.

**Bảng F6-3 – Luật tương quan của pack charging**

| Luật | Nối gì | Field |
|---|---|---|
| Phiên charging | Mọi request và answer của cùng một phiên | `diameter.Session-Id` |
| Thuê bao | Phiên charging với UE | `diameter.Subscription-Id-Data` |
| Địa chỉ | Phiên charging với phiên dữ liệu của UE | `diameter.Framed-IP-Address` |
| Mã charging | Phiên charging với đúng kết nối PDN hoặc bearer | `gtpv2.charging_id` và `diameter.3GPP-Charging-Id` |

Theo Bảng F6-3, luật cuối là luật chính xác nhất: P-GW cấp một mã charging khi lập phiên, gửi nó cho S-GW trong báo hiệu của mạng lõi, và dùng lại nó trong request charging. Cùng một con số xuất hiện ở hai giao thức. Ở 5GS, body của request tới CHF mang SUPI và mã của PDU session; luật tương ứng dùng các giá trị đó.

**Message nền.** Mục C.11.3 định nghĩa "message nền": message xuất hiện trong khoảng của một procedure mà không thuộc nó. Một request loại UPDATE rơi vào giữa một handover là ví dụ điển hình. Khi pack chưa được cài, adapter Diameter của lõi vẫn ghi các message đó vào Message Index, nhưng không signature nào nhận chúng. Chúng nằm trên một giao diện mà scenario lõi không dùng, nên theo Bảng C11-2 deviation engine không báo chúng là message thừa. Khi pack được cài, signature của pack nhận chúng thành một instance riêng của họ charging; với các biến thể có lifeline của hệ thống charging, deviation engine báo chúng là `concurrent_procedure`, ở mức thông tin.

**Con số trong popup.** Key IE của các bước charging là các con số về hạn mức: xin bao nhiêu, được cấp bao nhiêu, đã dùng bao nhiêu, và dấu hiệu "phần cuối". Chúng là lý do người học mở popup. Về riêng tư, chúng không phải định danh, và privacy filter giữ chúng. Nhưng chúng là dữ liệu về việc sử dụng của một thuê bao, gắn với một bí danh. Việc một pack `pseudonymized` có được mang số liệu sử dụng hay không là một câu hỏi cho phần đối chiếu pháp lý ở mục G.5.4; cho tới khi có câu trả lời, pack khai một tuỳ chọn thay các con số đó bằng giá trị làm tròn.

### F.6.4 Nhu cầu trace

Mục cuối của band F nêu trace mà pack charging cần.

Bảng F6-4 nêu nhu cầu. Cách đọc: cột "Cùng với" là điểm bắt của mạng lõi cần có để sự kiện charging được đặt vào đúng procedure.

**Bảng F6-4 – Nhu cầu trace của pack charging**

| Biến thể | Điểm bắt của charging | Cùng với | Key |
|---|---|---|---|
| `4g/chg.1a`, `4g/chg.3a` | Gy, giữa P-GW và hệ thống charging online | S5 hoặc S11, để có mã charging; S1-MME | Không |
| `4g/chg.2a`, `4g/chg.2b` | Gy | Không bắt buộc; S5 để thấy việc đóng phiên ở 2b | Không |
| `5g/chg.1a`, `5g/chg.3a` | SBI giữa SMF và CHF | N4, N11, N2 | Key log nếu SBI có TLS |
| `5g/chg.2a`, `5g/chg.2b` | SBI giữa SMF và CHF, cả hai chiều | Không bắt buộc | Như trên |
| `4g/chg.4a` | Ro từ máy chủ ứng dụng thoại; Rf từ các CSCF | Các điểm bắt của pack `ims` | Như pack `ims` |

Theo Bảng F6-4, charging là miền dễ về giải mã: Diameter thường không có bảo mật ở tầng ứng dụng, và SBI dùng key log như mọi nơi khác. Cái khó là ở chỗ khác. Hệ thống charging thường thuộc một bộ phận khác với mạng lõi, và điểm bắt trên Gy hoặc trước CHF ít khi có sẵn trong một trace của nhóm mạng lõi.

Hai biến thể 2a và 2b có một nét riêng khi tạo trace: chúng cần thời gian và lưu lượng thật. Request cấp thêm hạn mức chỉ xảy ra khi UE đã dùng hết phần được cấp. Trong lab, cách làm là cấu hình hạn mức rất nhỏ, rồi cho UE truyền dữ liệu.

Về lab, tôi chưa tra được nguồn xác nhận một hệ thống charging online hoặc một CHF mã nguồn mở dùng được với các mạng lõi của Phụ lục Z.4, và không nêu điều đó như một sự thật. Pack này dựa vào trace thật, và điểm đó được ghi ở mục G.5.2.

Tóm lại, pack charging không thêm giao thức và không thêm lớp giải mã. Nó thêm một lifeline, hai application của Diameter, và các operation của CHF. Đóng góp thiết kế của nó là quan hệ `extends`: một biến thể charging là một lớp mở rộng của một biến thể đã có, nối bằng `same_as`, và người xem bật nó như một công tắc. Mã charging nối phiên tính cước với đúng phiên dữ liệu. Với chương này, band F khép lại: bảy pack, 27 case đề xuất, mỗi pack với story riêng chờ Anh duyệt. Band G tiếp theo, theo thứ tự tạo, đặt tất cả vào một lộ trình.
