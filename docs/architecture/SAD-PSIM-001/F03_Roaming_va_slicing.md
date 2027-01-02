# Giải pháp kiến trúc chi tiết — Roaming và slicing

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Roaming và slicing |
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
| Part | 38 of 50 |
| Sections In This Part | §F.3.1 đến §F.3.5 |
| Depends On | F01 |
| Creation Order | 44 of 50 |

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
## F.3 Roaming và slicing

Chương này mô tả hai Extension Pack của R4: `roaming` và `slicing`. Story lõi kể về một UE trong một mạng. Hai pack này trả lời hai câu hỏi mà story lõi không đặt ra. Roaming: khi UE ở trong mạng của một nhà khai thác khác, phần nào của procedure diễn ra ở mạng khách, phần nào ở mạng nhà, và chúng nối nhau bằng gì. Slicing: khi một mạng vật lý được chia thành nhiều mạng logic, ai chọn slice cho UE, ai cho phép, và ai đếm.

Hai miền được đặt chung một chương vì chúng giống nhau ở cách đòi hỏi lõi. Cả hai không thêm giao thức: roaming dùng Diameter, GTPv2-C và SBI; slicing dùng SBI và NAS-5GS. Cả hai thêm node và thêm đường đi. Và cả hai làm lộ một điều mà story lõi che đi: trace gần như không bao giờ thấy được cả procedure.

Mọi story và danh sách biến thể trong chương là **Đề xuất — chờ duyệt**, theo X-4. Tên field mang nhãn **Đã kiểm** được đối chiếu với tshark 4.2.2. Mô tả procedure và tên service operation dựa trên hiểu biết của tôi về spec; chúng cần được đối chiếu với clause và với file OpenAPI khi biên soạn, theo mục D.6.4.

### F.3.1 Roaming của 4G: S8, S6a qua DRA

Mục này mô tả phần 4G của pack `roaming`: một UE bật máy ở mạng khách, với dữ liệu đi về mạng nhà.

Kiểu roaming được vẽ là home routed, là kiểu chính của roaming dữ liệu hiện nay. Trong kiểu này, eNB, MME và S-GW thuộc mạng khách. HSS và P-GW thuộc mạng nhà. Hai giao diện đi qua ranh giới giữa hai mạng: S6a, từ MME tới HSS, qua các Diameter agent; và S8, từ S-GW tới P-GW. S8 là S5 khi hai đầu thuộc hai mạng khác nhau: cùng giao thức, cùng message.

Bảng F3-1 nêu các biến thể đề xuất của phần 4G. Cách đọc: cột "Quan hệ với lõi" cho biết biến thể dựa trên biến thể lõi nào.

**Bảng F3-1 – Biến thể đề xuất của roaming 4G (Đề xuất — chờ duyệt)**

| Biến thể | Procedure | Quan hệ với lõi |
|---|---|---|
| `4g/roam.1a` | Attach ở mạng khách, home routed | Là `4g/1a`, với S6a đi qua hai Diameter agent, và Create Session đi tiếp từ S-GW tới P-GW của mạng nhà trên S8 |
| `4g/roam.4a` | Về nước: Attach ở mạng nhà; HSS huỷ đăng ký ở MME của mạng khách | Phía mạng nhà là `4g/1a`; phía mạng khách là `4g/2d`, Detach do HSS khởi tạo |

Theo Bảng F3-1, phần 4G chỉ cần hai biến thể cho bốn case của story. Lý do: ở 4G, Attach đã gồm việc lập phiên dữ liệu mặc định, nên case "dùng dữ liệu" nằm trong Attach. Một kết cục lỗi đáng có pack riêng là roaming không được phép: HSS trả lời Update Location với một mã lỗi thử nghiệm, và MME từ chối Attach. Theo cách tổ chức ở mục C.8.6, đó là một pack bằng chứng khác của cùng biến thể `4g/roam.1a`, với outcome là `failure`.

**Diameter agent.** Giữa MME và HSS có ít nhất hai agent, một ở rìa của mỗi mạng. Mục C.5.5 đã định nghĩa cách lõi xử lý một node trung gian: mỗi chặng là một Message Record; stage Bind gán các chặng cho cùng một bước; bước đó có trạng thái BOUND_MULTI; và trường `via` của `match` khai các lifeline trung gian được phép. Roaming dùng đúng cơ chế đó, với chuỗi dài hơn. Bảng F3-2 nêu các field dùng để nhận ra các chặng của cùng một message. Cách đọc: mọi field trong bảng **Đã kiểm** là tồn tại trong tshark 4.2.2.

**Bảng F3-2 – Field của Diameter dùng cho roaming**

| Field | Hành vi qua agent | Dùng để |
|---|---|---|
| `diameter.endtoendid` | Giữ nguyên | Nối các chặng của cùng một message |
| `diameter.hopbyhopid` | Đổi ở mỗi chặng | Ghép request với answer trên từng chặng |
| `diameter.Session-Id`, `diameter.Origin-Host` | Giữ nguyên | Xác nhận phép nối |
| `diameter.Route-Record` | Mỗi agent thêm một dòng | Biết message đã qua agent nào |
| `diameter.Destination-Realm` | Giữ nguyên | Biết mạng nhà của thuê bao |
| `diameter.Visited-PLMN-Id` | Giữ nguyên | Biết mạng khách; discriminator của biến thể roaming |
| `diameter.Experimental-Result-Code` | Giữ nguyên | Cause của kết cục lỗi |

Theo Bảng F3-2, luật nối chặng là: cùng `endtoendid`, cùng `Origin-Host`, cùng loại message, trong một khoảng thời gian ngắn. Luật này thuộc adapter Diameter, và là phần mở rộng của luật về node trung gian. Nó khác luật về bản trùng ở Bảng C5-2: hai chặng có địa chỉ hai đầu khác nhau, nên không phải là cùng một gói bắt ở hai nơi.

Trên màn hình, mỗi message S6a là một mũi tên từ MME tới HSS, đi xuyên qua hai lifeline của agent. Người xem mở popup và thấy bộ chọn frame của BOUND_MULTI, theo mục E.4.7: một frame cho mỗi chặng. Họ so được `Route-Record` giữa các chặng, và thấy `hopbyhopid` đổi. Lifeline của agent ẩn được, theo mục E.3.2, khi người xem chỉ muốn thấy procedure.

**S8.** Giao diện này không cần gì mới ở adapter. Điều pack thêm là một luật giao diện: một kết nối GTPv2-C giữa S-GW và P-GW được gọi là S8 khi hai node thuộc hai PLMN khác nhau trong Topology Map, và là S5 khi cùng PLMN. Lõi hiện gọi chung là "S5/S8".

### F.3.2 Roaming của 5GS: N32 và SEPP, N9, home routed và local breakout

Mục này mô tả phần 5GS của pack. Ý tưởng giống 4G, nhưng cấu trúc khác: báo hiệu giữa hai mạng đi qua một cặp proxy bảo mật, và có hai kiểu đường dữ liệu.

Ở 5GS, mọi báo hiệu SBI giữa hai mạng đi qua SEPP: một SEPP ở rìa của mỗi mạng. Giao diện giữa hai SEPP là N32. Nó gồm hai phần: N32-c, dùng để hai SEPP thoả thuận cách bảo vệ; và N32-f, dùng để chuyển các message của network function. Đường dữ liệu có hai kiểu. Home routed: phiên được neo ở mạng nhà; mạng khách có V-SMF và V-UPF; mạng nhà có H-SMF và H-UPF; hai UPF nối nhau bằng N9. Local breakout: SMF và UPF đều ở mạng khách; mạng nhà chỉ cấp dữ liệu thuê bao và xác thực.

Bảng F3-3 nêu các biến thể đề xuất. Cách đọc: cột "Đi qua N32" liệt kê các trao đổi SBI vượt ranh giới hai mạng.

**Bảng F3-3 – Biến thể đề xuất của roaming 5GS (Đề xuất — chờ duyệt)**

| Biến thể | Procedure | Đi qua N32 |
|---|---|---|
| `5g/roam.1a` | Registration ở mạng khách | Xác thực với AUSF; đăng ký và lấy dữ liệu thuê bao ở UDM; tìm network function qua NRF của mạng nhà |
| `5g/roam.2a` | PDU Session Establishment, home routed | V-SMF gọi H-SMF để tạo phiên; H-SMF lấy dữ liệu ở UDM và chính sách ở PCF của mạng nhà |
| `5g/roam.3a` | PDU Session Establishment, local breakout | Chỉ có việc SMF của mạng khách lấy dữ liệu thuê bao ở UDM |
| `5g/roam.4a` | Về nước: Registration ở mạng nhà; UDM báo AMF của mạng khách huỷ đăng ký | Thông báo huỷ đăng ký từ UDM tới AMF cũ |

Theo Bảng F3-3, hai biến thể 2a và 3a là cặp đáng dạy nhất. Chúng bắt đầu giống nhau ở UE và ở AMF, rồi rẽ ở chỗ SMF nào được chọn. Chế độ so sánh của mục E.3.7 vốn được làm cho cặp 4G và 5GS; nó dùng được cho cặp này với cùng cơ chế `counterpart`.

Một điểm dạy được ở biến thể 1a: mạng khách không biết SUPI lúc đầu. UE gửi SUCI, là định danh đã che bằng khoá công khai của mạng nhà. Chỉ mạng nhà mở được. AMF của mạng khách nhận SUPI trong câu trả lời xác thực thành công. Bước đó có một key IE, và lời giải thích của nó nói đúng điều này.

Hình F3-1 vẽ đường đi của một request SBI qua hai SEPP, ở biến thể 2a. Cách đọc: thời gian đi từ trên xuống; bốn chặng mang cùng một request logic.

**Hình F3-1 – Một request SBI đi qua hai SEPP (Đề xuất — chờ duyệt)**

```mermaid
sequenceDiagram
  participant VS as V-SMF
  participant CS as SEPP của mạng khách
  participant PS as SEPP của mạng nhà
  participant HS as H-SMF
  Note over CS,PS: Trước đó, một lần: thoả thuận trên N32-c
  CS->>PS: Trao đổi khả năng bảo mật
  PS-->>CS: Chọn TLS hoặc PRINS
  Note over VS,HS: Mỗi request của network function
  VS->>CS: Request tạo phiên, hướng tới H-SMF
  CS->>PS: Chuyển tiếp trên N32-f
  PS->>HS: Request tạo phiên
  HS-->>PS: Response
  PS-->>CS: Chuyển tiếp trên N32-f
  CS-->>VS: Response
```

Theo Hình F3-1, SEPP là node trung gian như SCP, và lõi xử lý nó bằng cùng cơ chế `via`. Nhưng có hai khác biệt làm việc nối chặng khó hơn với Diameter.

**Nối chặng trên SBI.** Diameter mang một mã đi suốt từ đầu tới cuối. HTTP/2 thì không: mỗi chặng là một kết nối TCP riêng, với số stream riêng. Luật nối chặng của SBI vì vậy dựa trên nội dung: cùng service operation, cùng định danh trong path hoặc trong body, cùng chiều, trong một khoảng thời gian ngắn. Một số mạng thêm header theo dõi vào request; khi có, luật dùng nó. Đây là luật có độ tin cậy thấp hơn luật của Diameter, và binding từ nó mang `method` là `typed_weak` khi không có header theo dõi.

**Hai kiểu bảo vệ trên N32-f.** Hai SEPP chọn một trong hai kiểu, và kiểu được chọn quyết định trace đọc được tới đâu. Bảng F3-4 nêu hệ quả. Cách đọc: cột "Trong trace" là thứ một điểm bắt giữa hai SEPP thấy.

**Bảng F3-4 – Hai kiểu bảo vệ của N32-f và khả năng đọc**

| Kiểu | Trong trace | Đọc được khi |
|---|---|---|
| TLS giữa hai SEPP | HTTP/2 trên TLS; bên trong là request gốc của network function | Có key log của một trong hai SEPP, theo mục C.3.6 |
| PRINS | HTTP/2 mang một message JSON; phần nhạy cảm của request gốc được mã hoá ở tầng ứng dụng | Không đọc được bằng các cơ chế của chương C.3 |

Theo Bảng F3-4, với PRINS, key log của TLS không đủ. Phần được bảo vệ nằm trong một cấu trúc mã hoá của tầng ứng dụng, với khoá do hai SEPP thoả thuận. Wireshark không mở cấu trúc đó, và thiết kế này không đề xuất tự mở nó. Hệ quả cho pack: các chặng N32-f dùng PRINS ở trạng thái CIPHERED. Tôi đề xuất thêm một mã lý do, `n32_prins`, cạnh các mã của Bảng E4-6. Bằng chứng đọc được vẫn có, ở hai chặng bên trong: từ network function tới SEPP của nó. Công thức bắt gói của pack vì vậy khuyên bắt ở phía trong của SEPP, không phải giữa hai SEPP.

**N9.** Giữa hai UPF là GTP-U. Stage S1 loại gói dữ liệu người dùng và giữ End Marker. Phần của N9 trên màn hình là một bước `tunnel`, có bằng chứng ở hai đầu qua PFCP: phiên N4 ở V-UPF và ở H-UPF mang địa chỉ và TEID của tunnel N9.

Pack không thêm adapter. Nó thêm các service operation vào bảng của mục C.5.4, lấy từ file OpenAPI theo mục D.5.4; hai loại lifeline, `sepp` và `nrf`; và các tên giao diện N32-c, N32-f, N16 và N9.

### F.3.3 Bản đồ hai PLMN

Story lõi có hai thành phố trong một mạng. Roaming cần một hình khác: hai mạng. Mục này mô tả bản đồ đó, và điều Topology Map phải biết thêm.

Hình F3-2 vẽ bản đồ đề xuất cho 5GS. Cách đọc: hai khung lớn là hai PLMN; đường nối giữa hai khung là các giao diện vượt ranh giới.

**Hình F3-2 – Bản đồ hai PLMN của pack roaming (Đề xuất — chờ duyệt)**

```mermaid
flowchart LR
  subgraph V["Mạng khách"]
    UE["UE"]
    GNB["gNB"]
    VAMF["AMF"]
    VSMF["V-SMF"]
    VUPF["V-UPF"]
    VNRF["NRF"]
    VSEPP["SEPP"]
    UE --- GNB
    GNB --- VAMF
    VAMF --- VSMF
    VSMF --- VUPF
    VAMF --- VSEPP
    VSMF --- VSEPP
  end
  IPX["Mạng trung chuyển giữa các nhà khai thác"]
  subgraph H["Mạng nhà"]
    HSEPP["SEPP"]
    AUSF["AUSF"]
    UDM["UDM"]
    HSMF["H-SMF"]
    HUPF["H-UPF"]
    HPCF["PCF"]
    DN["Data network"]
    HSEPP --- AUSF
    HSEPP --- UDM
    HSEPP --- HSMF
    HSMF --- HUPF
    HSMF --- HPCF
    HUPF --- DN
  end
  VSEPP ---|"N32"| IPX
  IPX --- HSEPP
  VUPF ---|"N9"| HUPF
```

Theo Hình F3-2, bản đồ cho thấy ngay điều story muốn kể: UE ở bên trái, dữ liệu thuê bao của nó ở bên phải, và mọi thứ đi qua hai cửa. Bản đồ của phần 4G có cùng hình, với MME và S-GW ở mạng khách, HSS và P-GW ở mạng nhà, và hai Diameter agent ở chỗ của hai SEPP. Trên bản đồ, người xem chuyển giữa home routed và local breakout bằng một công tắc; đường dữ liệu được vẽ lại, từ chỗ đi về mạng nhà thành chỗ ra thẳng data network ở mạng khách.

Về dữ liệu, bản đồ là một file topology theo định dạng của chương D.2, với hai nhóm thay cho hai thành phố. Pack cần một thuộc tính mới trên mỗi node của Topology Map: PLMN mà node thuộc về. Ba thứ dùng thuộc tính đó:

- **Luật giao diện.** S5 hay S8; N11 hay N16; có qua N32 hay không. Tất cả được suy từ việc hai đầu cùng hay khác PLMN.
- **Discriminator.** Một Attach là biến thể roaming khi PLMN của thuê bao, đọc từ IMSI, khác PLMN của MME.
- **Lý do của NO_PACKET.** Một bước nằm hoàn toàn bên trong mạng kia có lý do riêng, nêu ở mục F.3.5.

Một ghi chú về từ ngữ trên giao diện: "Home" là tên màn hình đầu của ứng dụng, và "home network" là mạng nhà của thuê bao. Để tránh nhầm, giao diện tiếng Việt của pack dùng "mạng nhà" và "mạng khách", và không dùng chữ "home" cho mạng.

Về riêng tư, chương C.9 giữ nguyên PLMN, vì nó mô tả mạng, không mô tả người. Với roaming, PLMN của thuê bao cho biết họ là khách của nhà khai thác nào. Tôi đề xuất giữ quy tắc đó: một mã mạng không chỉ ra một người. Tên máy của các agent và của SEPP trong `Route-Record` và trong header được thay bằng tên node của Topology Map, theo Bảng C9-2; danh mục riêng tư của pack thêm các field đó.

### F.3.4 Slicing: NSSF, NSSAA, NSAC

Mục này mô tả pack `slicing`. Story lõi đã cho thấy S-NSSAI ở hai chỗ: trong Registration, và khi lập PDU session. Anh đã đưa "chi tiết slicing" vào phạm vi ở Q10. Tôi hiểu "chi tiết" là ba cơ chế đứng sau hai chỗ đó: chọn slice, xác thực riêng cho slice, và kiểm soát số lượng.

Ba network function mới, mỗi cái cho một cơ chế:

- **NSSF** trả lời AMF: với các slice mà UE xin và các slice mà thuê bao được phép, UE được dùng slice nào, và AMF nào phục vụ được.
- **NSSAAF** là cầu nối khi một slice đòi xác thực riêng. AMF chạy một phiên EAP với UE, bọc trong NAS, và NSSAAF chuyển nó tới máy chủ xác thực của chủ slice.
- **NSACF** đếm. Nó giữ số UE đang đăng ký và số PDU session đang mở của từng slice, và từ chối khi vượt hạn mức.

Bảng F3-5 nêu các biến thể đề xuất. Cách đọc: cột "Điều người học thấy" là lý do biến thể đáng có.

**Bảng F3-5 – Biến thể đề xuất của pack slicing (Đề xuất — chờ duyệt)**

| Biến thể | Procedure | Điều người học thấy |
|---|---|---|
| `5g/slice.1a` | Registration có chọn slice qua NSSF | Slice được xin, slice được phép, và slice bị từ chối là ba danh sách khác nhau |
| `5g/slice.2a` | Xác thực riêng cho slice, thành công | Slice ở trạng thái chờ sau Registration; EAP đi trong NAS; danh sách được phép được cập nhật sau đó |
| `5g/slice.2b` | Xác thực riêng cho slice, thất bại | Slice chuyển sang danh sách bị từ chối, kèm cause |
| `5g/slice.3a` | PDU Session Establishment trên một slice, có kiểm hạn mức | SMF hỏi NSACF trước khi lập phiên |
| `5g/slice.3b` | Như 3a, bị từ chối vì hết hạn mức phiên | PDU Session Establishment Reject với cause về tài nguyên của slice |
| `5g/slice.4a` | Registration bị giới hạn vì hết hạn mức UE | Slice bị từ chối kèm thời gian chờ |

Theo Bảng F3-5, pack có sáu biến thể cho bốn case. Ba trong số đó là kết cục từ chối. Ở story lõi, X-9 đặt kết cục lỗi vào pack bằng chứng của cùng biến thể. Ở đây tôi đề xuất chúng là biến thể riêng, vì luồng của chúng khác luồng thành công ngay từ giữa, và chính sự từ chối là nội dung cần dạy của miền này.

Hình F3-3 vẽ khung của biến thể `5g/slice.2a`. Cách đọc: vòng lặp ở giữa chạy số lần tuỳ phương thức EAP.

**Hình F3-3 – Khung của xác thực riêng cho slice (Đề xuất — chờ duyệt)**

```mermaid
sequenceDiagram
  participant U as UE
  participant A as AMF
  participant N as NSSAAF
  participant X as Máy chủ xác thực của chủ slice
  Note over U,A: Registration đã xong, slice ở danh sách chờ
  A->>U: Network Slice-Specific Authentication Command, mang EAP Request
  U-->>A: Network Slice-Specific Authentication Complete, mang EAP Response
  A->>N: Request xác thực, mang EAP và S-NSSAI
  N->>X: Chuyển tiếp EAP
  loop Tới khi phương thức EAP kết thúc
    X-->>N: EAP Request
    N-->>A: Response, mang EAP
    A->>U: Authentication Command
    U-->>A: Authentication Complete
    A->>N: Request tiếp
    N->>X: EAP Response
  end
  X-->>N: EAP Success
  N-->>A: Kết quả thành công
  A->>U: Network Slice-Specific Authentication Result
  A->>U: Configuration Update Command, danh sách slice được phép mới
```

Theo Hình F3-3, ba message NAS của procedure này có tên riêng. **Đã kiểm** trong bảng giá trị của tshark 4.2.2: các loại message 80, 81 và 82 của NAS-5GS là Network slice-specific authentication command, complete và result. Chặng từ NSSAAF tới máy chủ xác thực nằm ngoài mạng lõi 5G; bước đó được khai `observable: false`, trừ khi trace có điểm bắt ở đó.

Về kỹ thuật, pack này nhẹ nhất trong bảy pack:

- **Không có adapter mới.** Ba network function nói SBI. Pack thêm service operation của chúng vào bảng của mục C.5.4, và Spec Entry sinh từ OpenAPI.
- **S-NSSAI là thuộc tính, không phải định danh.** Nó không chỉ ra một UE, nên không vào identity graph. Adapter đưa nó vào `attrs` của Message Record. **Đã kiểm**: các field `nas-5gs.mm.sst`, `nas-5gs.mm.mm_sd`, `ngap.sST` và `ngap.sD` tồn tại; field cause của slice bị từ chối và field thời gian chờ của danh sách từ chối mở rộng cũng tồn tại.
- **Slice trên diagram.** Mỗi S-NSSAI của màn hình có một nhãn màu. Bước `tunnel` và bước `state` của một PDU session mang nhãn của slice của nó. Người xem thấy hai phiên của cùng một UE thuộc hai slice.
- **Riêng tư.** Phần SD của một S-NSSAI có thể chỉ ra một khách hàng doanh nghiệp. Nó được xử lý như DNN ở mục C.9.2: giữ theo mặc định, và Admin khai được danh sách giá trị cần thay.

Một phiên bản nặng hơn của case đầu, trong đó NSSF trả lời rằng AMF hiện tại không phục vụ được slice và Registration phải chuyển sang AMF khác, là ứng viên cho một biến thể `5g/slice.1b`. Tôi để nó ngoài đề xuất đầu tiên, vì nó cần hai AMF trong trace.

### F.3.5 Nhu cầu trace và giải mã

Mục cuối nêu trace nào cần cho hai pack, và một thực tế của roaming: hiếm khi có trace của cả hai mạng.

Bảng F3-6 nêu nhu cầu. Cách đọc: cột "Điểm bắt" liệt kê theo mạng; cột "Key" là thứ cần ngoài key của story lõi.

**Bảng F3-6 – Nhu cầu trace của pack roaming và pack slicing**

| Biến thể | Điểm bắt | Key |
|---|---|---|
| `4g/roam.1a`, `4g/roam.4a` | Mạng khách: S1-MME, S11, S6a tới agent, S8 tới P-GW. Mạng nhà: S6a từ agent tới HSS, Gx | Không; Diameter và GTPv2-C thường không mã hoá ở tầng ứng dụng |
| `5g/roam.1a` | Mạng khách: N2, SBI từ AMF tới SEPP. Mạng nhà: SBI từ SEPP tới AUSF và UDM | Key log của SBI ở từng mạng; NAS nếu có mã hoá |
| `5g/roam.2a` | Thêm N4 ở cả hai mạng; SBI từ V-SMF tới SEPP và từ SEPP tới H-SMF | Như trên |
| `5g/roam.3a` | Chỉ mạng khách, cộng SBI tới UDM của mạng nhà | Như trên |
| Chặng N32-f | Giữa hai SEPP | Key log của một SEPP khi dùng TLS; không đọc được khi dùng PRINS |
| `5g/slice.1a`, `5g/slice.4a` | N2; SBI từ AMF tới NSSF và tới NSACF | Key log của SBI |
| `5g/slice.2a`, `5g/slice.2b` | N2; SBI từ AMF tới NSSAAF | Key log của SBI; NAS nếu có mã hoá |
| `5g/slice.3a`, `5g/slice.3b` | N2; SBI từ SMF tới NSACF; N4 | Key log của SBI |

Theo Bảng F3-6, một trace roaming đầy đủ cần điểm bắt ở hai mạng của hai nhà khai thác. Trong thực tế, một nhà khai thác chỉ có trace của phía mình. Thiết kế chấp nhận điều đó theo ba cách:

- **Màn hình chia theo mạng.** Mỗi màn hình của biến thể roaming có phase theo phía: phần ở mạng khách, phần đi qua ranh giới, phần ở mạng nhà. Một trace một phía cho bằng chứng trọn vẹn ở phase của phía đó.
- **Lý do riêng cho phía kia.** Một bước nằm hoàn toàn trong mạng kia có trạng thái NO_PACKET với lý do `interface_missing`, theo Bảng E4-6. Deviation engine đưa nó vào phần `limits`, không báo là bước thiếu, theo Hình C11-3.
- **Gộp hai trace khi có.** Trong lab, hai phía được bắt riêng rồi gộp ở stage S1, với phép chỉnh lệch đồng hồ của mục C.2.2. Một Evidence Pack vẫn đến từ một trace đã gộp.

Về khả năng tạo trace trong lab, tôi chưa tra được nguồn xác nhận mức hỗ trợ roaming, NSSAAF và NSACF của các mạng lõi mã nguồn mở, và không nêu điều đó như một sự thật. Một lab roaming cần hai mạng lõi, hai SEPP, và với 4G là hai Diameter agent; đó là một lab lớn hơn lab của Phụ lục Z.4. Hai pack này vì vậy dựa vào trace thật nhiều hơn các pack khác, và điểm này được ghi ở mục G.5.2. Kiến trúc roaming của 5GS, với hai kiểu home routed và local breakout và với N32 giữa hai SEPP, được mô tả trong hướng dẫn roaming 5GS của GSMA, tài liệu NG.113; đó là nguồn nên đối chiếu khi biên soạn, cùng với spec của 3GPP.

Về giải mã, hai pack không cần cơ chế mới. Chúng dùng TLS với key log, như lõi. Giới hạn duy nhất là PRINS ở Bảng F3-4, và nó được hiện rõ bằng một mã lý do.

Tóm lại, roaming và slicing thêm node và đường đi, không thêm giao thức. Roaming kéo dài cơ chế node trung gian của lõi thành chuỗi: hai Diameter agent ở 4G, hai SEPP ở 5GS, với luật nối chặng chắc ở Diameter và yếu hơn ở SBI. Nó cần một bản đồ hai PLMN và một thuộc tính PLMN trên mỗi node. Slicing thêm ba network function và sáu biến thể, trong đó sự từ chối là nội dung chính. Cả hai sống với trace một phía, và nói rõ phần nào không thấy được. Chương F.4 tiếp theo mô tả miền nặng nhất về giải mã: non-3GPP access.
