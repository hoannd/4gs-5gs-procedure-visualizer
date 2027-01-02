# Giải pháp kiến trúc chi tiết — Non-3GPP access

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Non-3GPP access |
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
| Part | 39 of 50 |
| Sections In This Part | §F.4.1 đến §F.4.5 |
| Depends On | F01, C03b |
| Creation Order | 45 of 50 |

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
## F.4 Non-3GPP access

Chương này mô tả Extension Pack `non3gpp`, thuộc R4: UE nối vào mạng lõi qua Wi-Fi thay cho sóng di động. Trong bảy miền của Q10, đây là miền nặng nhất về giải mã. Ở các miền khác, bảo mật là một lớp: NAS, hoặc TLS. Ở đây có tới ba lớp lồng nhau, và NAS nằm ở trong cùng.

Miền này cũng có một nét riêng đáng giá cho người học. Trong story lõi, mọi message giữa UE và trạm gốc là RRC, và không có trong trace của mạng lõi; các bước đó luôn ở trạng thái không quan sát được. Với non-3GPP access, đường từ UE tới mạng là IP. Một điểm bắt đặt trước gateway thấy chính các gói mà UE gửi. Đây là chỗ duy nhất trong sản phẩm mà mũi tên xuất phát từ UE có bằng chứng.

Mục C.3.8 đã nêu cơ chế chung của IKEv2 và ESP, và hẹn chương này thiết kế bước trung gian để đọc NAS nằm trong tunnel. Mục F.4.3 trả khoản đó.

Mọi story và danh sách biến thể trong chương là **Đề xuất — chờ duyệt**, theo X-4. Tên field và tên giá trị mang nhãn **Đã kiểm** được đối chiếu với tshark 4.2.2. Mô tả procedure dựa trên hiểu biết của tôi về TS 23.502 và TS 24.502, và cần đối chiếu clause khi biên soạn.

### F.4.1 Untrusted non-3GPP access với N3IWF

Mục này mô tả kiểu truy cập chính của pack: UE dùng một mạng Wi-Fi bất kỳ, mà nhà khai thác không kiểm soát, để tới 5GC.

Vì mạng Wi-Fi không được tin, UE dựng một tunnel IPsec tới một gateway của nhà khai thác, là N3IWF. Nhìn từ mạng lõi, N3IWF đóng vai của một gNB: nó nói NGAP với AMF trên N2, và GTP-U với UPF trên N3. Nhìn từ UE, nó là đầu kia của tunnel. Giao diện giữa UE và N3IWF có tên NWu.

Điểm lạ nhất của procedure là thứ tự. UE phải đăng ký với AMF trước khi tunnel hoàn tất, vì chính việc xác thực 5G cấp khoá để xác thực tunnel. Vì vậy các message NAS đầu tiên không đi trong tunnel. Chúng đi bên trong chính cuộc trao đổi IKEv2 dựng tunnel, bọc trong một phương thức EAP riêng của 3GPP, là EAP-5G. Sau khi tunnel có, NAS chuyển vào trong tunnel.

Hình F4-1 vẽ khung của Registration qua N3IWF. Cách đọc: ba phase ứng với ba cách NAS được chở; cột bên phải là phần đã có ở story lõi.

**Hình F4-1 – Khung của Registration qua N3IWF (Đề xuất — chờ duyệt)**

```mermaid
sequenceDiagram
  participant U as UE
  participant N as N3IWF
  participant A as AMF
  participant C as AUSF và UDM
  Note over U,N: Phase 1, dựng IKE SA, không mã hoá
  U->>N: IKE_SA_INIT
  N-->>U: IKE_SA_INIT
  Note over U,A: Phase 2, NAS đi trong EAP-5G, trong IKE_AUTH đã mã hoá
  U->>N: IKE_AUTH, không có chứng thực, xin dùng EAP
  N-->>U: IKE_AUTH, EAP-5G bắt đầu
  U->>N: IKE_AUTH, EAP-5G mang Registration Request
  N->>A: Initial UE Message, mang Registration Request
  A->>C: Xác thực, như story lõi
  C-->>A: Vector xác thực
  A->>N: Downlink NAS Transport, mang Authentication Request
  N-->>U: IKE_AUTH, EAP-5G mang Authentication Request
  U->>N: IKE_AUTH, EAP-5G mang Authentication Response
  N->>A: Uplink NAS Transport
  A->>N: Downlink NAS Transport, mang Security Mode Command
  N-->>U: IKE_AUTH, EAP-5G mang Security Mode Command
  U->>N: IKE_AUTH, EAP-5G mang Security Mode Complete
  N->>A: Uplink NAS Transport
  A->>N: Initial Context Setup Request, mang khoá cho N3IWF
  N-->>U: IKE_AUTH, EAP Success
  U->>N: IKE_AUTH, có chứng thực
  N-->>U: IKE_AUTH, có chứng thực, tunnel báo hiệu sẵn sàng
  N->>A: Initial Context Setup Response
  Note over U,A: Phase 3, NAS đi trong tunnel IPsec
  A->>N: Downlink NAS Transport, mang Registration Accept
  N->>U: ESP, bên trong là Registration Accept
  U->>N: ESP, bên trong là Registration Complete
  N->>A: Uplink NAS Transport
```

Theo Hình F4-1, phía N2 của procedure gần như là `5g/1a` của story lõi. Phần mới nằm ở bên trái: cùng một message NAS được chở theo hai cách khác nhau ở phase 2 và phase 3. **Đã tra cứu**: TS 24.502 dành mục 7.3 cho việc dựng IKE SA với untrusted non-3GPP access, và mục 7.3.2 cho việc dựng IKE SA cùng tunnel báo hiệu; TS 23.502 mô tả procedure đăng ký này ở mục 4.12.2.2.

Bảng F4-1 nêu các biến thể đề xuất của pack. Cách đọc: tiền tố của pack là `n3`, theo mục F.1.1; hai biến thể đầu thuộc mục này, hai biến thể sau thuộc mục F.4.2.

**Bảng F4-1 – Biến thể đề xuất của pack non-3GPP access (Đề xuất — chờ duyệt)**

| Biến thể | Procedure | Điểm riêng |
|---|---|---|
| `5g/n3.1a` | Registration qua N3IWF | NAS trong EAP-5G, rồi NAS trong tunnel; khoá cho N3IWF đến từ AMF |
| `5g/n3.2a` | PDU Session Establishment qua N3IWF | NAS trong tunnel; N3IWF dựng thêm tunnel con cho dữ liệu bằng CREATE_CHILD_SA |
| `4g/n3.3a` | Nối vào EPC qua ePDG | Không có NAS; EAP-AKA trong IKEv2; phiên được lập trên S2b |
| `5g/n3.4a` | Registration qua trusted non-3GPP access, với TNGF | EAP-5G đi ở tầng của mạng Wi-Fi, không đi trong IKEv2 |

Theo Bảng F4-1, pack có bốn biến thể cho bốn case của story ở Bảng F1-5. Ở biến thể 2a, điểm đáng dạy là tunnel thứ hai. Tunnel dựng lúc đăng ký chỉ chở báo hiệu. Khi một PDU session được lập, AMF yêu cầu N3IWF cấp tài nguyên, như nó yêu cầu một gNB; N3IWF đáp lại bằng cách dựng một tunnel con với UE cho dữ liệu của phiên đó. **Đã kiểm** trong bảng giá trị của tshark 4.2.2: bốn loại trao đổi của IKEv2 mang các mã 34 đến 37, là IKE_SA_INIT, IKE_AUTH, CREATE_CHILD_SA và INFORMATIONAL.

### F.4.2 Trusted non-3GPP access, và ePDG cho 4G

Mục này mô tả hai biến thể còn lại: họ hàng 4G của N3IWF, và kiểu truy cập mà mạng Wi-Fi được tin.

**ePDG.** Ở 4G, gateway cho Wi-Fi không tin cậy là ePDG. Ý tưởng về tunnel giống N3IWF, nhưng phần còn lại khác hẳn, và sự khác đó là nội dung đáng dạy:

- **Không có NAS.** UE không đăng ký với MME. Nó chỉ xác thực, bằng EAP-AKA chạy trong IKEv2. **Đã kiểm**: `eap.type` có giá trị 23 là EAP-AKA và 50 là EAP-AKA'.
- **Xác thực qua máy chủ AAA.** ePDG chuyển EAP tới máy chủ AAA của 3GPP bằng Diameter, trên giao diện SWm. Máy chủ AAA lấy vector xác thực ở HSS trên SWx.
- **Phiên được lập trên S2b.** ePDG gửi Create Session Request tới P-GW, như một S-GW. P-GW báo cho máy chủ AAA trên S6b.

Biến thể `4g/n3.3a` vì vậy có bốn giao diện mới. Cả bốn dùng adapter đã có: ba giao diện là Diameter, một là GTPv2-C. **Đã kiểm** trong từ điển Diameter của tshark 4.2.2: application 16777264 là SWm, 16777265 là SWx, và 16777272 là S6b; command 268 là Diameter-EAP. Trong bảng giá trị của GTPv2, loại truy cập vô tuyến số 3 là WLAN; đó là discriminator cho thấy một Create Session đến từ ePDG.

Về tương quan, biến thể này dễ hơn N3IWF. Định danh của UE trong EAP là một tên có dạng địa chỉ, dựng từ IMSI; tshark tách được phần mã quốc gia và mã mạng của nó. Cùng IMSI đó xuất hiện trong các message Diameter và trong Create Session Request. Luật "cùng giá trị qua hai giao diện" là đủ.

**Trusted non-3GPP access.** Khi mạng Wi-Fi do nhà khai thác hoặc đối tác kiểm soát, 5GS dùng một gateway khác, là TNGF. Khác biệt chính với N3IWF nằm ở chỗ EAP-5G được chở. Với N3IWF, nó đi trong IKEv2. Với TNGF, nó đi trong chính thủ tục xác thực của mạng Wi-Fi, giữa UE và điểm truy cập, rồi được điểm truy cập chuyển tới TNGF. Tunnel IPsec giữa UE và TNGF được dựng sau đó, khi UE đã được xác thực. **Đã tra cứu**: TS 24.502 có một mục riêng, 7.3A, cho việc dựng IKE SA với trusted non-3GPP access.

Hệ quả cho pack: biến thể `5g/n3.4a` cần một điểm bắt mà ba biến thể kia không cần, ở giữa điểm truy cập Wi-Fi và TNGF, và cần đọc EAP được chở trong giao thức xác thực của mạng Wi-Fi. tshark có dissector cho RADIUS, là giao thức thường dùng ở chặng đó. Tôi đề xuất xếp biến thể này sau ba biến thể kia trong pack: nó thêm một giao thức chở, cho một kiểu triển khai ít gặp hơn.

Hai kiểu truy cập không thuộc đề xuất: trusted WLAN của 4G, với giao diện S2a; và truy cập qua đường dây cố định. Anh có thể thêm chúng khi duyệt story của pack.

### F.4.3 IKEv2, EAP-5G và IPsec: cách giải mã

Đây là mục kỹ thuật chính của chương. Nó nêu các lớp phải mở để đọc một message NAS của UE, key nào mở lớp nào, và chỗ nào Wireshark dừng lại.

Hình F4-2 vẽ các lớp. Cách đọc: đi từ ngoài vào trong; mỗi lớp cần một loại key của Bảng C3-12, và có một trạng thái khi thiếu key.

**Hình F4-2 – Các lớp bảo mật của NAS qua non-3GPP access**

```mermaid
flowchart TB
  subgraph P2["Phase 2: NAS trong EAP-5G"]
    A1["IKE_AUTH: mã hoá bằng key của IKE SA"]
    A2["EAP-5G: khung bao của 3GPP, không mã hoá riêng"]
    A3["NAS: không mã hoá, hoặc đã có bảo vệ NAS"]
    A1 -->|"key loại ikev2"| A2
    A2 -->|"bước tách của pack"| A3
  end
  subgraph P3["Phase 3: NAS trong tunnel"]
    B1["ESP: mã hoá bằng key của tunnel báo hiệu"]
    B2["IP và TCP bên trong"]
    B3["Khung bao của NAS trên TCP"]
    B4["NAS: thường đã mã hoá ở lớp NAS, tham số bearer bằng 2"]
    B1 -->|"key loại esp"| B2
    B2 --> B3
    B3 -->|"bước tách của pack"| B4
  end
  K["NAS đọc được"]
  A3 --> K
  B4 -->|"key NAS, qua nas-decipher"| K
```

Theo Hình F4-2, một message ở phase 3 nằm sau ba lớp: ESP, khung bao, và bảo vệ NAS. Hai lớp cần key. Lớp ở giữa không cần key, nhưng cần một thứ biết mở nó.

**Key của IPsec đến từ đâu.** Có một điều cần nói rõ, vì nó trái với trực giác của người đã quen với giải mã NAS. Với NAS, K và OPc của SIM đủ để dẫn xuất mọi key, theo mục C.3.3. Với IPsec thì không. Key mã hoá của IKE SA và của tunnel sinh ra từ một trao đổi Diffie-Hellman giữa UE và gateway. Khoá mà AMF cấp cho N3IWF chỉ dùng để chứng thực hai đầu, không dùng để dẫn xuất key mã hoá. Vì vậy không có đường nào từ key của SIM tới key của IPsec. Key của IPsec phải được lấy từ một trong hai đầu của tunnel, như Bảng C3-11 đã nêu: từ log của gateway, hoặc của UE lab.

**Wireshark làm được gì.** Bảng F4-2 nêu từng lớp. Cách đọc: cột "tshark 4.2.2" là điều tôi đã kiểm trong môi trường soạn thảo, bằng danh sách field và danh sách giao thức; tôi không có trace thật của miền này để chạy thử.

**Bảng F4-2 – Khả năng của Wireshark theo từng lớp**

| Lớp | tshark 4.2.2 | Hệ quả |
|---|---|---|
| IKE_SA_INIT | Đọc được; không cần key | Luôn có bằng chứng cho hai bước đầu |
| IKE_AUTH và các trao đổi sau | Giải mã được khi có bảng `ikev2_decryption_table`; **Đã kiểm** bảng này tồn tại | Cần key loại `ikev2` |
| EAP trong IKEv2 | Có field `isakmp.eap.data`; EAP được giải mã tới loại | — |
| EAP-5G | Chỉ có `eap.ext.vendor_id` và `eap.ext.vendor_type`; **Đã kiểm** không có field nào cho nội dung của EAP-5G | NAS bên trong không thành cây NAS-5GS |
| ESP | Giải mã được khi có bảng `esp_sa`, và preference `esp.enable_encryption_decode` được bật; **Đã kiểm** cả hai tồn tại, preference mặc định tắt | Cần key loại `esp` |
| IP và TCP bên trong ESP | Đọc được sau khi ESP được giải mã | — |
| Khung bao của NAS trên TCP | **Đã kiểm** không có giao thức nào trong danh sách của tshark 4.2.2 cho khung bao này | NAS bên trong hiện ra như dữ liệu thô của TCP |
| GRE bên trong tunnel con | Có dissector cho GRE | Là dữ liệu người dùng; bị bỏ theo Bảng C9-1 |

Theo Bảng F4-2, có hai chỗ trống, và cả hai cùng một dạng: Wireshark mở được lớp ngoài, thấy được byte của NAS, nhưng không biết rằng đó là NAS. Việc đầu tiên khi pack được xếp lịch là kiểm lại hai dòng này trên bản Wireshark được pin lúc đó. Nếu bản đó đã tự mở được, bước trung gian dưới đây không cần cho phần tương ứng.

**Bước trung gian.** Mục C.4.7 đặt một nguyên tắc: hệ thống không tự viết bộ giải mã thay Wireshark. Bước trung gian giữ nguyên tắc đó. Nó không giải mã một IE nào. Nó chỉ tách PDU của NAS ra khỏi khung bao, và đưa PDU đó cho chính dissector NAS-5GS của Wireshark. Đây là bước dẫn xuất mà Bảng F1-4 đã dự trù: một chương trình riêng của pack, theo hợp đồng của `nas-decipher`.

Hình F4-3 vẽ bước đó trong stage S3. Cách đọc: đi từ trên xuống; hai file ở cuối là đầu ra.

**Hình F4-3 – Bước tách NAS của pack non-3GPP access**

```mermaid
flowchart TD
  T["Trace đã gộp"]
  K["Key loại ikev2 và esp, từ Key Store"]
  S1["tshark với hai bảng key: giải mã IKE_AUTH và ESP"]
  S2["Xuất theo frame: byte của EAP, và byte của TCP bên trong ESP"]
  S3["Tách EAP-5G: lấy PDU của NAS"]
  S4["Ghép dòng TCP bên trong, cắt theo khung bao: lấy PDU của NAS"]
  S5["Ghi mỗi PDU thành một frame của trace phụ, kèm số frame mang nó"]
  S6["nas-decipher trên trace phụ, tham số bearer bằng 2"]
  O1["Trace phụ: mỗi frame là một PDU của NAS"]
  O2["Báo cáo: số PDU tách được, số frame không mở được, lý do"]
  T --> S1
  K --> S1
  S1 --> S2
  S2 --> S3
  S2 --> S4
  S3 --> S5
  S4 --> S5
  S5 --> S6
  S6 --> O1
  S5 --> O2
```

Theo Hình F4-3, bước này dùng tshark để làm phần khó, là giải mã IKEv2 và ESP, và chỉ tự làm phần đơn giản: đọc hai trường độ dài và cắt. **Đã kiểm**: các field `isakmp.eap.data`, `tcp.payload` và `tcp.seq_raw` tồn tại. Bốn điểm thiết kế:

- **Trace phụ, không sửa trace chính.** PDU tách được ghi vào một file riêng, cạnh trace dẫn xuất. Trace chính giữ nguyên số frame, nên message key của mọi message khác không đổi.
- **Wireshark đọc trace phụ như NAS.** Mỗi frame của trace phụ là một PDU trần, với một loại liên kết mà profile `psim` ánh xạ tới dissector NAS-5GS. **Đã kiểm** với tshark 4.2.2: các phép thử về NAS-5GS đứng sau mục C.3.4 đã ghi PDU trần theo đúng kiểu này, và dissector giải mã chúng đúng.
- **Message key trỏ về frame mang.** Message Record của một NAS tách được có `frame` là frame mang nó trong trace chính, và `sub` là chỉ số kế tiếp trong frame đó. `parent_sub` trỏ tới bản ghi của IKE_AUTH hoặc của ESP. Như vậy NAS trong tunnel được đối xử như NAS trong NGAP: một message con của một message bao ngoài.
- **Popup ghép hai nguồn.** Cây của message bao ngoài đến từ trace chính; cây của NAS đến từ trace phụ. Tab Hex hiện byte sau khi mở IPsec như một data source loại `decrypted`, và byte sau khi mở lớp NAS như loại `deciphered`, theo lược đồ ở Phụ lục Z.2.5. Không cần loại nguồn mới.

**Bảo vệ NAS.** Sau bước tách, NAS của phase 3 thường vẫn được mã hoá ở lớp NAS. `nas-decipher` xử lý nó như mọi NAS khác, với một khác biệt đã nêu ở mục C.3.4: tham số bearer bằng 2. Ngữ cảnh bảo mật NAS của UE được dùng chung giữa hai kiểu truy cập khi cùng một AMF phục vụ, nhưng mỗi kiểu truy cập có cặp bộ đếm riêng. Mô hình ngữ cảnh bảo mật của lõi cần thêm chiều "kiểu truy cập" cho bộ đếm.

**Khi thiếu key.** Bảng F4-3 nêu những gì người xem thấy. Cách đọc: mỗi dòng là một tổ hợp key; cột cuối là mã lý do mới mà pack đề xuất thêm vào Bảng E4-6.

**Bảng F4-3 – Trạng thái của các bước theo key có sẵn**

| Key có | Phase 1 | Phase 2 | Phase 3 | Lý do của CIPHERED |
|---|---|---|---|---|
| Không có key nào | BOUND | CIPHERED | CIPHERED | `ipsec_no_key` |
| Chỉ key `ikev2` | BOUND | BOUND | CIPHERED | `ipsec_no_key` |
| Key `ikev2` và `esp`; NAS dùng NEA0 | BOUND | BOUND | BOUND | — |
| Key `ikev2` và `esp`; NAS có mã hoá; không có key NAS | BOUND | BOUND | CIPHERED | `nas_no_key` |
| Tunnel dùng mã hoá null; không có key `ikev2` | BOUND | CIPHERED | BOUND, nếu NAS đọc được | `ipsec_no_key` ở phase 2 |

Theo Bảng F4-3, kể cả khi không có key nào, trace vẫn cho bằng chứng: hai bước đầu, và toàn bộ phía N2, nơi cùng các message NAS đi trong NGAP giữa N3IWF và AMF. Người xem thấy một procedure mà nửa bên trái bị mã hoá và nửa bên phải đọc được, và hiểu vì sao. Dòng cuối là cấu hình lab dễ nhất: một tunnel với mã hoá null đọc được mà không cần key, bằng preference `esp.enable_null_encryption_decode_heuristic` đã nêu ở mục C.3.8.

Một lưu ý về ghép bước ở phía CIPHERED. Một IKE_AUTH bị mã hoá vẫn cho thấy loại trao đổi và số thứ tự của nó. Stage Bind vì vậy gán được theo vị trí khá chắc: IKE_AUTH thứ ba từ UE là bước mang Registration Request. Đây là binding theo vị trí của mục C.8.2, với căn cứ tốt hơn trường hợp NAS bị mã hoá trong NGAP.

### F.4.4 Lifeline và màn hình

Mục này nêu pack thêm gì vào từ vựng của diagram, và các màn hình trông ra sao.

Bảng F4-4 nêu lifeline và giao diện mới. Cách đọc: cột "Giao thức" cho biết adapter nào đọc giao diện đó.

**Bảng F4-4 – Lifeline và giao diện của pack non-3GPP access**

| Thêm | Là gì | Giao thức |
|---|---|---|
| Lifeline `wlan` | Mạng Wi-Fi; không phải node báo hiệu, được vẽ như một dải truy cập | — |
| Lifeline `n3iwf` | Gateway cho untrusted access của 5GS | — |
| Lifeline `tngf` | Gateway cho trusted access của 5GS | — |
| Lifeline `epdg` | Gateway cho untrusted access của 4G | — |
| Lifeline `aaa` | Máy chủ AAA của 3GPP | — |
| Giao diện NWu | UE với N3IWF | IKEv2, ESP: adapter mới |
| Giao diện SWu | UE với ePDG | IKEv2, ESP: cùng adapter |
| N2 và N3 từ N3IWF | N3IWF với AMF và UPF | NGAP và GTP-U: adapter của lõi |
| Giao diện SWm, SWx, S6b | ePDG, AAA, HSS, P-GW | Diameter: adapter của lõi, thêm ba application |
| Giao diện S2b | ePDG với P-GW | GTPv2-C: adapter của lõi |

Theo Bảng F4-4, pack thêm ba adapter: IKEv2, ESP và EAP. Phụ lục Z.1.4 đã liệt kê field khởi đầu của chúng ở Bảng Z1-16. Adapter IKEv2 đặt `msg_type` theo loại trao đổi và chiều, ví dụ `ikev2.IKE_AUTH.request`. Định danh của nó là cặp SPI của IKE SA. Adapter ESP không sinh một Message Record cho mỗi gói: gói ESP chỉ là vỏ. Nó cung cấp SPI làm định danh, để nối tunnel với UE.

**Tương quan.** Bảng F4-5 nêu các luật nối một UE qua các lớp. Cách đọc: cột "Kiểu" theo mục C.6.2.

**Bảng F4-5 – Luật tương quan của pack non-3GPP access**

| Luật | Nối gì | Kiểu |
|---|---|---|
| IKE SA | Mọi message IKEv2 có cùng cặp SPI | Cùng giá trị |
| IKE SA với UE | Cặp SPI với định danh trong EAP, hoặc với NAS tách được từ EAP-5G | Cùng message |
| Tunnel với IKE SA | SPI của ESP với IKE SA đã thoả thuận nó; chỉ thấy được khi IKE_AUTH và CREATE_CHILD_SA được giải mã | Cùng message |
| NWu với N2 | Địa chỉ IP và cổng của UE trên NWu với thông tin vị trí mà N3IWF báo cho AMF | Cùng giá trị qua hai giao diện |
| NWu với N2, khi không có key | Thời gian: một IKE_AUTH từ UE đi ngay trước một message NGAP mang NAS từ cùng N3IWF | Kề nhau về thời gian, yếu |

Theo Bảng F4-5, luật thứ tư là luật mạnh nhất không cần giải mã IPsec. Khi N3IWF chuyển message đầu tiên của UE tới AMF, nó kèm vị trí của UE dưới dạng địa chỉ IP và cổng mà UE dùng. **Đã kiểm**: NGAP của tshark 4.2.2 có phần tử thông tin vị trí riêng cho N3IWF. Địa chỉ và cổng đó chính là địa chỉ nguồn của các gói IKEv2 trong trace. Luật cuối chỉ dùng khi không còn gì khác, và theo quy tắc của lõi, nó không bao giờ gộp hai UE Context.

**Màn hình.** Biến thể `5g/n3.1a` có ba màn hình, theo ba phase của Hình F4-1: `ike`, `registration`, và `tunnel`. Các bước ở phía N2 và phía SBI được chép từ `5g/1a` với nhãn `same_as`. Một bước mang NAS trên NWu được viết như một bước `message` thường: `msg_type` là loại NAS, và điều kiện `where` nói nó được chở trong gì. Popup của bước đó hiện message bao ngoài và NAS bên trong, theo cách đã có cho NAS trong NGAP.

Hai chi tiết về trạng thái. Thứ nhất, 5GS giữ trạng thái đăng ký và trạng thái kết nối riêng cho từng kiểu truy cập; một UE có thể đang kết nối qua Wi-Fi và đang nghỉ trên sóng di động. Bước `state` của pack mang thêm thuộc tính kiểu truy cập. Thứ hai, không có trạng thái RRC; chỗ của nó trên badge là trạng thái của tunnel.

### F.4.5 Nhu cầu trace

Mục cuối nêu điểm bắt, key, và khả năng tạo trace trong lab.

Bảng F4-6 nêu nhu cầu. Cách đọc: cột "Điểm bắt" bắt đầu bằng điểm riêng của miền này, là phía ngoài của gateway.

**Bảng F4-6 – Nhu cầu trace của pack non-3GPP access**

| Biến thể | Điểm bắt | Key |
|---|---|---|
| `5g/n3.1a` | Phía ngoài của N3IWF: IKEv2 và ESP. N2. SBI tới AUSF và UDM | `ikev2`; `esp` của tunnel báo hiệu; key NAS nếu NAS có mã hoá; key log nếu SBI có TLS |
| `5g/n3.2a` | Như trên, thêm N4 và SBI tới SMF | Như trên; `esp` của tunnel con không cần, vì dữ liệu người dùng bị bỏ |
| `4g/n3.3a` | Phía ngoài của ePDG. SWm, SWx, S2b, S6b | `ikev2`, để thấy EAP-AKA |
| `5g/n3.4a` | Giữa điểm truy cập Wi-Fi và TNGF. Phía ngoài của TNGF. N2 | Như `5g/n3.1a` |

Theo Bảng F4-6, key là phần khó của miền này. Một trace không có key của IPsec vẫn dùng được cho phía mạng lõi, theo Bảng F4-3, nhưng mất điều làm miền này đáng xem: các message của chính UE.

Về riêng tư, miền này thêm hai loại định danh vào danh mục của mục C.9.2. Địa chỉ IP công cộng của UE trên Wi-Fi là địa chỉ đường truyền của một nhà riêng hoặc một văn phòng; nó được thay như địa chỉ IP của UE. Định danh dạng địa chỉ trong EAP của ePDG chứa IMSI; nó được thay theo quy tắc của IMSI.

Về khả năng tạo trace trong lab:

- **N3IWF.** Theo [danh sách tính năng của free5GC](https://beta.pkg.go.dev/github.com/fimal/free5gc), N3IWF của nó hỗ trợ đăng ký qua untrusted non-3GPP access, và lập PDU session do UE yêu cầu qua kiểu truy cập đó. Một [hướng dẫn cài đặt](https://hackmd.io/@saffanazyan/rJNdF8-Oa) mô tả việc chạy free5GC cùng N3IWF với một UE thử có tên N3IWUE. Hai biến thể `5g/n3.1a` và `5g/n3.2a` vì vậy có đường tạo trace trong lab. Việc lấy key của IKE SA và của tunnel từ hai phần mềm đó, hoặc cấu hình tunnel với mã hoá null, tôi chưa kiểm.
- **ePDG.** [Trang mô tả dự án docker_open5gs](https://awesome.ecosyste.ms/projects/github.com%2Fherlesupreeth%2Fdocker_open5gs) liệt kê, trong các thành phần của nó, một ePDG dựng trên strongSwan của Osmocom và một client IKEv2 cho SWu. Biến thể `4g/n3.3a` vì vậy có thể có đường tạo trace trong lab; tôi chưa kiểm mức hoàn chỉnh của hai thành phần đó.
- **TNGF.** Tôi chưa tra được công cụ lab cho biến thể `5g/n3.4a`, và không nêu điều đó như một sự thật. Nó dựa vào trace thật.

Các điểm chưa kiểm của mục này và của mục F.4.3 được ghi vào danh sách điểm mở ở mục G.5.2.

Tóm lại, non-3GPP access là miền duy nhất mà các message của UE có trong trace, và là miền có nhiều lớp bảo mật nhất. Key của IPsec không dẫn xuất được từ key của SIM; nó phải đến từ một đầu của tunnel. Wireshark mở được IKEv2 và ESP khi có key, nhưng ở bản đã kiểm, nó không nhận ra NAS trong EAP-5G và NAS trong tunnel. Pack lấp hai chỗ trống đó bằng một bước tách, ghi PDU của NAS vào một trace phụ để chính Wireshark giải mã, và không tự giải mã IE nào. Khi thiếu key, phía mạng lõi của procedure vẫn có bằng chứng đầy đủ. Chương F.5 tiếp theo mô tả miền dùng IPsec theo một cách khác: IMS.
