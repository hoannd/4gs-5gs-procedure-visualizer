# Giải pháp kiến trúc chi tiết — Live capture

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Live capture |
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
| Part | 20 of 50 |
| Sections In This Part | §C.10.1 đến §C.10.5 |
| Depends On | C01, C08 |
| Creation Order | 39 of 50 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của part | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Tham chiếu định danh mới | D-2: K-01, K-02 | — |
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
## C.10 Live capture

Chương này mô tả chế độ live: bắt gói trực tiếp và hiện procedure lên màn hình trong vài giây. Anh đã đưa live capture vào phạm vi ở Q10; nó là yêu cầu FR-17, và thuộc release R3. Quyết định AD-16 đã chuẩn bị cho nó từ đầu: mọi stage của pipeline phải chạy được tăng dần trên một cửa sổ frame.

Chế độ live phục vụ một tình huống cụ thể. Một kỹ sư bấm "bắt", làm một thao tác trên UE trong lab, và xem procedure hiện ra từng bước cạnh scenario mong đợi. Nó không phải là một hệ thống giám sát mạng chạy liên tục. Phân biệt này định hình mọi lựa chọn của chương: một phiên live có giới hạn về thời gian và kích thước, và kết quả của nó là tạm thời.

Ý tưởng trung tâm là tách hai việc. Phiên live cho một cái nhìn nhanh, chấp nhận thiếu sót. Khi phiên dừng, các gói đã bắt trở thành một trace bình thường và đi qua pipeline theo lô của chương C.1 đến C.8; kết quả đó mới là kết quả chính thức. Nhờ vậy chế độ live không phải đạt độ chính xác của chế độ lô, và không có đường tắt nào từ live tới một Evidence Pack được xuất bản.

Chương có năm mục: Capture Agent; pipeline tăng dần; giải mã trong khi bắt; ngân sách độ trễ; giới hạn và an toàn.

Chương này là thiết kế, mang nhãn **Đề xuất — chờ duyệt**. Các câu có nhãn **Đã kiểm** được kiểm bằng tshark và dumpcap 4.2.2 trong môi trường soạn thảo, trên một file đọc qua pipe; tôi không bắt gói thật. Các con số về độ trễ là mục tiêu thiết kế, chưa được đo.

### C.10.1 Capture Agent

Capture Agent là thành phần duy nhất của PSIM chạm vào một cổng mạng đang mang lưu lượng. Mục này nêu nó làm gì, và cố ý không làm gì.

Agent là một container nhỏ chạy `dumpcap`, công cụ bắt gói của Wireshark. Nó không giải mã. Nó bắt gói theo một bộ lọc, cắt thành các file ngắn gọi là segment, và chuyển segment về PSIM. Lý do giữ nó mỏng: đây là tiến trình cần quyền bắt gói, nên nó nên có ít mã nhất có thể. Mọi việc đọc nội dung gói diễn ra ở `worker`, sau ranh giới đã vẽ ở Hình G1-1.

Agent chạy ở một trong hai vị trí:

- **Trên máy chủ PSIM**, khi máy chủ có một cổng mạng nối tới điểm bắt gói. Agent ghi segment vào thư mục chờ của Trace Vault qua một volume chung, theo Bảng B4-4.
- **Trên một máy gần điểm bắt gói**, khi máy chủ PSIM không ở đó. Agent đẩy segment qua HTTPS, theo Hình G1-4. Agent luôn là bên mở kết nối; nó không mở cổng nào để nhận lệnh.

Bảng C10-1 nêu cấu hình của một phiên. Cách đọc: cột "Ai đặt" cho biết giá trị đến từ cấu hình của Admin hay từ lựa chọn của Trace Custodian khi mở phiên.

**Bảng C10-1 – Cấu hình của một phiên live**

| Tham số | Giá trị đề xuất | Ai đặt |
|---|---|---|
| Cổng mạng để bắt | Một hoặc nhiều cổng của agent | Admin |
| Bộ lọc bắt gói | Sinh từ danh sách cổng báo hiệu được phép và Topology Map | Admin đặt danh sách; hệ thống sinh bộ lọc |
| Độ dài của segment | 1 giây | Admin |
| Định dạng | PCAPNG | Cố định |
| Thời lượng tối đa của phiên | 60 phút | Admin đặt trần; Trace Custodian chọn trong trần |
| Kích thước tối đa của phiên | 2 GB | Admin |
| Tên điểm bắt | Giá trị `capture_point` của các Message Record | Admin |
| Topology Map | Bản dùng để gán node | Trace Custodian |
| Key dùng trong phiên | Các `key_id` đã có trong Key Store | Trace Custodian |

Theo Bảng C10-1, Trace Custodian không tự viết bộ lọc. Bộ lọc được sinh từ một danh sách cho phép, và được hiện cho người mở phiên trước khi bắt đầu. Danh sách mặc định gồm các cổng báo hiệu chuẩn: SCTP 36412 và 38412 cho S1AP và NGAP; SCTP 36422 và 38422 cho X2AP và XnAP; UDP 2123 cho GTPv2-C; UDP 8805 cho PFCP; cổng 3868 cho Diameter; và các cổng TCP của SBI theo Topology Map. Lưu lượng người dùng trên GTP-U bị loại ngay ở bộ lọc, trừ End Marker, giống điều stage S1 làm với file ở mục C.2.1.

**Đã kiểm:** `dumpcap` có tuỳ chọn đổi file theo thời lượng, theo kích thước, theo số gói, và tuỳ chọn in tên file vừa đóng. Agent dùng tuỳ chọn cuối để biết segment nào đã sẵn sàng. Độ dài nhỏ nhất của segment theo thời lượng là một giây; con số này đặt sàn cho độ trễ, như mục C.10.4 sẽ nêu.

Mỗi segment mang một số thứ tự trong phiên và một mã băm. Việc nhận segment là idempotent: gửi lại một segment đã nhận không gây gì. Agent giữ segment trên đĩa của nó cho tới khi PSIM xác nhận.

**Nhiều điểm bắt.** Một phiên có thể có nhiều agent, mỗi agent là một điểm bắt. Khi đó đồng hồ của các agent phải được đồng bộ, và độ lệch còn lại được khai như với file, theo mục C.2.2. Agent báo trạng thái đều đặn: số gói đã bắt và số gói bị rơi, lấy từ thống kê của `dumpcap`. Các con số đó thành sự kiện `capture.status` của Bảng B7-8.

### C.10.2 Pipeline tăng dần

Pipeline theo lô đọc cả trace rồi mới trả kết quả. Pipeline live phải trả kết quả cho từng segment, và giữ trạng thái giữa các segment. Mục này nêu từng stage đổi thế nào.

Hình C10-1 vẽ đường đi của một segment. Cách đọc: đi từ trái sang phải; khung "Live worker" là một tiến trình sống suốt phiên.

**Hình C10-1 – Pipeline tăng dần của một phiên live**

```mermaid
flowchart LR
  TAP["Điểm bắt gói"]
  subgraph AG["Capture Agent"]
    DC["dumpcap với bộ lọc cố định"]
    SEG["Segment 1 giây"]
    DC --> SEG
  end
  subgraph LW["Live worker: một tiến trình cho mỗi phiên"]
    REG["Ghi nhận segment, đánh số frame của phiên"]
    NAS["nas-decipher theo dòng, nếu có key"]
    IDX["tshark một lượt, đọc từ pipe"]
    ADP["Protocol adapter: Message Record"]
    WM["Xếp theo thời gian tới mốc an toàn"]
    COR["Correlate tăng dần"]
    DET["Detect: bộ máy trạng thái"]
    BND["Bind cho instance đang được xem"]
    REG --> NAS
    NAS --> IDX
    IDX --> ADP
    ADP --> WM
    WM --> COR
    COR --> DET
    DET --> BND
  end
  EV["Bảng sự kiện và kênh SSE"]
  UI["Màn hình Live"]
  VAULT["Thư mục segment của phiên"]
  TAP --> DC
  SEG --> REG
  REG --> VAULT
  ADP --> EV
  DET --> EV
  BND --> EV
  EV --> UI
```

Theo Hình C10-1, live worker là một tiến trình chạy dài, không phải một chuỗi job ngắn. Lý do: Correlate và Detect giữ trạng thái trong bộ nhớ, và tshark giữ trạng thái của các kết nối. Tiến trình được một job của Procrastinate khởi chạy khi phiên mở, và chạy trong container `worker`.

Bảng C10-2 so từng stage ở hai chế độ. Cách đọc: cột "Trạng thái giữ giữa các segment" là thứ làm cho stage đó tăng dần được.

**Bảng C10-2 – Các stage ở chế độ lô và chế độ live**

| Stage | Chế độ lô | Chế độ live | Trạng thái giữ giữa các segment |
|---|---|---|---|
| S1 Ingest | Kiểm và gộp cả file | Ghi nhận từng segment | Bộ đếm frame của phiên |
| S2 Probe | Một lần, trên cả trace | Một lần sau vài giây đầu, rồi cập nhật danh sách giao diện | Danh sách giao diện đã thấy |
| S3 Decipher | Trên cả trace | Theo dòng, xem mục C.10.3 | Ngữ cảnh bảo mật NAS và bộ đếm của nó |
| S4 Index | Hai lượt, theo dải frame | Một lượt, tshark đọc từ pipe | Trạng thái kết nối bên trong tshark |
| S5 Correlate | Identity graph trên cả trace | Thêm cạnh vào graph khi message đến | Identity graph của phiên |
| S6 Detect | Chạy matcher trên UE Timeline | Cùng matcher, nhận message theo thứ tự thời gian | Các instance đang mở |
| S7 Bind | Cho instance được chọn | Cho instance mà một người đang xem | Tập Binding tạm của instance đó |
| S8 Detail | Khi đóng pack | Khi người xem bấm vào một message | Không |
| S9 Publish | Sau review | Không có trong chế độ live | — |

Theo Bảng C10-2, ba stage gần như không đổi. Correlate dùng một cấu trúc hợp nhất theo thời gian, theo mục C.6.3, vốn nhận cạnh mới bất cứ lúc nào. Detect là một bộ máy trạng thái cho mỗi UE và mỗi họ, theo mục C.7.2; nó không quan tâm message đến từ file hay từ dòng. Bind cho một instance là phép tính nhỏ. Phần đổi nhiều là Index, và có ba điểm cần nói rõ.

**Một lượt thay cho hai lượt.** Index pass theo lô dùng chế độ hai lượt của tshark, theo mục C.4.3. **Đã kiểm:** tshark từ chối chế độ hai lượt khi đầu vào là một pipe. **Đã kiểm:** ở chế độ một lượt trên pipe, tshark in từng dòng ngay khi đọc được gói; trong phép thử, dòng đầu ra sau khoảng 0,13 giây dù đầu vào còn đang dừng. Chế độ live vì vậy dùng một lượt. Hệ quả: các field mà tshark chỉ điền được ở lượt hai, ví dụ con trỏ từ một request tới response đến sau nó, không có. Điều này không gây hại, vì adapter đã ghép request với response bằng trường `txn` của Message Record, không bằng con trỏ của tshark.

**Số frame.** Trạng thái của tshark lớn dần theo số gói. tshark có một tuỳ chọn tự đặt lại phiên sau một số gói. **Đã kiểm:** sau mỗi lần đặt lại, số frame của tshark đếm lại từ 1. Live worker vì vậy tự đếm frame của phiên, và không dùng số frame của tshark. Message key của phiên live là `<frame của phiên>.<sub>`. Nó chỉ có nghĩa trong phiên đó; nó không phải là message key của trace sau này.

**Hai làn.** Như ở chế độ lô, có một làn cho SCTP và UDP, và một làn cho TCP. Làn SCTP và UDP đặt lại phiên của tshark đều đặn, vì message trên hai giao thức đó hiếm khi trải qua nhiều gói. Làn TCP không đặt lại theo số gói: đặt lại làm mất trạng thái của TLS và bảng nén header của HTTP/2 trên các kết nối đang mở. Bộ nhớ của làn TCP được giới hạn bằng thời lượng tối đa của phiên.

**Thứ tự và mốc an toàn.** Với một agent, message đến theo đúng thứ tự thời gian. Với nhiều agent, segment của các điểm bắt đến lệch nhau. Correlate và Detect cần thứ tự thời gian, nên live worker giữ message trong một hàng chờ, và chỉ thả ra các message cũ hơn một mốc an toàn. Mốc đó là thời điểm cuối của segment mới nhất mà mọi agent đều đã gửi, trừ đi sai số đồng hồ đã khai. Với Detect, thời gian trôi theo mốc này, không theo đồng hồ của máy chủ: một timeout của failure signature được xét bằng thời gian của trace.

**Phục hồi.** Segment được giữ trên đĩa suốt phiên. Nếu live worker chết, nó được khởi chạy lại và đọc lại các segment từ đầu phiên. Việc đọc lại nhanh hơn nhiều so với thời gian thực, nên màn hình bắt kịp sau một quãng ngắn. Cách này đơn giản hơn việc lưu trạng thái của graph và của matcher ra đĩa.

**Message detail.** Khi người xem bấm vào một message, stage S8 nạp đúng segment chứa frame đó vào sharkd. Một segment chỉ có một giây lưu lượng, nên việc nạp là nhanh. Với message trên TCP đã được giải mã TLS, cách này có giới hạn, nêu ở mục sau.

### C.10.3 Giải mã trong khi đang bắt

Mục này xét ba loại bảo mật của chương C.3 khi gói đến theo dòng. Câu hỏi chung là: key có mặt trước gói hay sau gói.

Bảng C10-3 nêu từng tình huống. Cách đọc: cột "Trong phiên live" là điều người xem thấy ngay; cột "Sau khi chạy lô" là điều họ thấy khi trace của phiên đã qua pipeline đầy đủ.

**Bảng C10-3 – Giải mã trong phiên live theo tình huống**

| Tình huống | Trong phiên live | Sau khi chạy lô |
|---|---|---|
| NAS với EEA0 hoặc NEA0 | Đọc được ngay | Như live |
| NAS có mã hoá; key loại `sim` đã gán cho phiên | Đọc được từ lần xác thực đầu tiên thấy trong phiên | Như live |
| NAS có mã hoá; KASME lấy từ S6a thấy trong phiên | Đọc được, nếu Trace Custodian đã cho phép cách này khi mở phiên | Như live, kèm bước xác nhận của mục C.3.3 |
| NAS có mã hoá; key loại `knas` nhập giữa phiên | Message trước lúc nhập ở trạng thái CIPHERED; message sau đó đọc được | Mọi message của ngữ cảnh đó đọc được |
| NAS có mã hoá; phiên bắt đầu sau lần xác thực | CIPHERED, trừ khi có key loại `knas` hoặc key trung gian | Như live |
| SBI có TLS; key log đến cùng lúc với gói | Đọc được, với các kết nối mở sau khi phiên bắt đầu | Như live |
| SBI có TLS; key log đến chậm | Kết nối đó ở trạng thái CIPHERED trong phiên | Đọc được |
| SBI có TLS; kết nối mở trước khi phiên bắt đầu | CIPHERED: không có handshake | CIPHERED |
| SBI không TLS; kết nối mở trước khi phiên bắt đầu | Đọc được một phần: thiếu header đã nén | Như live |

Theo Bảng C10-3, chế độ live làm lộ rõ một giới hạn mà chế độ lô cũng có: một kết nối TLS hoặc HTTP/2 chỉ đọc được đầy đủ khi bắt được từ đầu. Trong lab điều này xử lý được: bắt đầu phiên, rồi khởi động lại network function, hoặc đợi kết nối mới. Trên một mạng đang chạy, các kết nối SBI sống rất lâu, và phần lớn sẽ ở trạng thái chỉ đọc được một phần.

**NAS.** `nas-decipher` chạy theo dòng: nó nhận từng segment, sửa các message NAS mà nó có key, rồi chuyển segment cho tshark. Nó giữ ngữ cảnh bảo mật và bộ đếm giữa các segment, đúng như nó làm giữa các frame của một file. Với key loại `sim`, nó dẫn xuất key của phiên ngay khi thấy một lần xác thực. Thứ tự của hai tiến trình là cố định: giải mã NAS trước, tshark sau.

**TLS.** tshark cần key log trước khi nó xử lý các record của một kết nối, vì ở chế độ một lượt nó không quay lại gói cũ. Có ba biện pháp:

- **Chuyển key log theo dòng.** Khi network function của lab ghi key log ra một file, agent theo dõi file đó và gửi các dòng mới cùng với segment. Live worker ghi chúng vào thư mục tạm trong bộ nhớ, theo quy tắc 5 của mục C.3.9.
- **Giữ làn TCP chậm lại.** Làn TCP xử lý segment chậm hơn làn kia một quãng ngắn, đề xuất là 2 giây, để key log kịp đến.
- **Chấp nhận trễ.** Kết nối nào vẫn không có key thì mang lý do `tls_no_secret` trong phiên. Chế độ lô sau đó có đủ key log và giải mã lại.

Một điểm chưa được kiểm: thiết kế giả định tshark đọc thêm các dòng mới của file key log trong khi đang chạy. Tôi chưa xác nhận hành vi này với tshark đọc từ pipe. Nếu nó không đúng, làn TCP phải khởi động lại tshark khi có key log mới và đọc lại các segment của làn đó; cách ấy vẫn chạy được nhưng tăng độ trễ của SBI. Điểm này được ghi vào danh sách điểm mở ở mục G.5.2.

**Message detail trên TCP.** Nạp một segment riêng lẻ vào sharkd không đủ cho một message của SBI trên một kết nối TLS: handshake nằm ở segment khác. Với các message đó, S8 nạp chuỗi segment từ lúc kết nối mở. Nếu chuỗi quá dài, popup của phiên live chỉ hiện tóm tắt của Message Record, và báo rằng chi tiết sẽ có sau khi chạy lô.

**Nhãn tạm thời.** Mọi kết quả của phiên live mang nhãn tạm thời. Trạng thái CIPHERED trong phiên có thể thành BOUND sau khi chạy lô. Biến thể mà Detect đang nghiêng về có thể đổi khi message phân biệt đến. Màn hình Live nói rõ điều đó, theo mục E.6.3.

### C.10.4 Ngân sách độ trễ

Bảng B3-3 hứa rằng ở chế độ live, dữ liệu xuất hiện "vài giây sau khi gói được bắt". Mục này chia con số đó cho từng chặng, và xét hai chỗ có thể nghẽn.

Mục tiêu tôi đề xuất: 95 phần trăm message hiện trên màn hình trong vòng 5 giây kể từ lúc gói được bắt, với một điểm bắt. Bảng C10-4 chia ngân sách. Cách đọc: các con số là mục tiêu thiết kế cho từng chặng, chưa được đo; cột "Do đâu" nêu thứ quyết định con số đó.

**Bảng C10-4 – Ngân sách độ trễ của phiên live**

| Chặng | Mục tiêu | Do đâu |
|---|---|---|
| Chờ segment đóng | Tới 1,0 giây | Độ dài của segment |
| Chuyển segment | 0,2 giây | Mạng giữa agent và máy chủ |
| Giải mã NAS | 0,1 giây | Số message NAS có mã hoá |
| tshark và adapter | 0,3 giây | Số gói của segment |
| Chờ mốc an toàn | 0 với một agent; tới 2 giây với nhiều agent | Sai số đồng hồ và độ lệch giữa các agent |
| Correlate, Detect, Bind | 0,1 giây | Số UE đang hoạt động |
| Gom sự kiện | 0,25 giây | Chu kỳ gom của kênh sự kiện |
| Chuyển tới trình duyệt và vẽ | 0,2 giây | Mạng và trình duyệt |
| Riêng làn TCP: chờ key log | Thêm 2,0 giây | Biện pháp ở mục C.10.3 |

Theo Bảng C10-4, tổng với một agent là khoảng 2 giây cho báo hiệu trên SCTP và UDP, và khoảng 4 giây cho SBI. Chặng lớn nhất là chờ segment đóng. Muốn nhanh hơn một giây thì phải bỏ segment và nối thẳng `dumpcap` với tshark bằng một pipe qua mạng. Tôi không đề xuất điều đó: segment cho việc gửi lại, việc phục hồi, và việc tạo trace sau phiên, với giá là một giây.

**Thông lượng giải mã.** Số đo ở mục C.4.6 cho thấy tshark xuất field cho khoảng 150 000 frame nhỏ trong chừng 3 giây, trên hai nhân của môi trường soạn thảo. Lưu lượng báo hiệu của một lab thấp hơn mức đó nhiều bậc. Giải mã vì vậy không phải là chỗ nghẽn của một phiên live. Con số này là của chế độ lô trên một loại frame; nó cần được đo lại ở R3, trên bản pin, với lưu lượng thật.

**Kênh sự kiện.** Mục B.7.7 đã chọn cơ chế thông báo của PostgreSQL để đưa sự kiện từ `worker` tới `api`, và để ngỏ câu hỏi về giới hạn. Giới hạn chính là kích thước: nội dung của một thông báo của PostgreSQL bị giới hạn dưới 8 000 byte theo cấu hình mặc định. Một lô sự kiện `message` dễ vượt mức đó. Thiết kế vì vậy không gửi dữ liệu qua thông báo. Hình C10-2 vẽ cách làm. Cách đọc: đi từ trên xuống; thông báo chỉ mang một con trỏ.

**Hình C10-2 – Sự kiện live đi từ worker tới trình duyệt**

```mermaid
sequenceDiagram
  autonumber
  participant W as Live worker
  participant D as PostgreSQL
  participant A as Tiến trình api
  participant B as Trình duyệt
  W->>D: Ghi một lô sự kiện vào bảng sự kiện của phiên
  W->>D: Gửi thông báo: mã phiên và số thứ tự cuối
  D-->>A: Chuyển thông báo tới tiến trình đang lắng nghe
  A->>D: Đọc các sự kiện có số thứ tự lớn hơn số đã gửi
  A-->>B: Ghi các sự kiện ra kết nối SSE của từng người xem
  Note over W,D: Tối đa bốn lô mỗi giây cho mỗi phiên
  Note over A,B: Nối lại: trình duyệt gửi số cuối đã nhận, api đọc bảng từ số đó
```

Theo Hình C10-2, tải trên cơ chế thông báo là vài thông báo nhỏ mỗi giây cho mỗi phiên, bất kể lưu lượng. Dữ liệu nằm trong một bảng. Chính bảng đó là "cửa sổ sự kiện gần đây" mà quy tắc 1 của mục B.7.7 cần cho việc nối lại; nó được cắt bớt theo thời gian. Cách này giữ đúng AD-14: không thêm message broker.

**Khi không theo kịp.** Một phiên có thể nhận nhiều lưu lượng hơn dự tính. Hệ thống không cố hiện mọi thứ; nó lùi dần. Hình C10-3 vẽ các trạng thái của một phiên. Cách đọc: nhãn trên mũi tên là điều kiện chuyển; các ngưỡng là giá trị đề xuất.

**Hình C10-3 – Trạng thái của một phiên live**

```mermaid
stateDiagram-v2
  state "starting: chờ agent" as S0
  state "live: hiện từng message" as S1
  state "summarised: gom message thành số đếm" as S2
  state "capture_only: chỉ bắt, không giải mã" as S3
  state "stopped: đã dừng bắt" as S4
  state "ingested: đã thành trace" as S5
  [*] --> S0
  S0 --> S1 : segment đầu tiên đến
  S1 --> S2 : trễ quá 10 giây, hoặc quá nhiều message mỗi giây
  S2 --> S1 : trễ dưới 5 giây
  S2 --> S3 : trễ quá 60 giây
  S1 --> S4 : người dùng dừng, hoặc hết thời lượng, hoặc hết dung lượng
  S2 --> S4 : như trên
  S3 --> S4 : như trên
  S4 --> S5 : gộp segment và chạy pipeline theo lô
  S5 --> [*]
```

Theo Hình C10-3, phiên có ba mức phục vụ. Ở mức `summarised`, sự kiện `message` được thay bằng số đếm theo giao diện, còn sự kiện của instance vẫn được gửi; người xem vẫn thấy procedure mở và đóng. Ở mức `capture_only`, live worker dừng giải mã, nhưng agent vẫn bắt; không gói nào mất, và mọi thứ sẽ có sau khi chạy lô. Mỗi lần đổi mức là một sự kiện `capture.status`, và màn hình nói rõ mức hiện tại.

### C.10.5 Giới hạn và an toàn

Một thành phần bắt gói trên mạng là thành phần cần được giới hạn chặt nhất. Mục này nêu các biện pháp an toàn, rồi nêu những gì chế độ live không làm.

Bảng C10-5 nêu rủi ro và biện pháp. Cách đọc: mỗi dòng trả lời mối đe doạ T12 của Bảng G1-2 ở một khía cạnh.

**Bảng C10-5 – Rủi ro của live capture và biện pháp**

| Rủi ro | Biện pháp |
|---|---|
| Bắt lưu lượng ngoài phạm vi báo hiệu | Bộ lọc sinh từ danh sách cho phép; người mở phiên không sửa được; bộ lọc được ghi vào audit event mở phiên |
| Bắt nội dung của người dùng | G-PDU bị loại ở bộ lọc; lớp dữ liệu D của Bảng C9-1 không được giữ ở mọi chế độ |
| Phiên chạy mãi | Trần thời lượng và trần kích thước; phiên tự dừng |
| Người không có trách nhiệm mở phiên | Chỉ Trace Custodian mở được; Reviewer chỉ xem, theo Bảng G1-4 |
| Agent tác động vào mạng | Agent chỉ đọc từ một cổng sao chép lưu lượng; cổng bắt không có địa chỉ IP; agent không có công cụ gửi gói |
| Agent bị chiếm | Agent không có key, không có trace cũ, không có đường vào cơ sở dữ liệu; nó chỉ có quyền đẩy segment của phiên đang mở |
| Đầy đĩa | Agent dừng bắt khi vùng đệm của nó đầy và báo trạng thái; máy chủ từ chối segment khi vượt trần của phiên |
| Gói bị rơi mà không ai biết | Số gói rơi được báo liên tục; được ghi vào bản ghi `trace` sau phiên; báo cáo Probe cảnh báo |
| Định danh thuê bao trên kênh sự kiện | Sự kiện chỉ mang mã UE Context, theo quy tắc 4 của mục B.7.7 |

Theo Bảng C10-5, phần lớn biện pháp là giới hạn cứng, không phải lời nhắc. Dòng về gói rơi cần một ghi chú. Một trace có gói rơi vẫn dùng được, nhưng một bước thiếu trong trace đó có thể chỉ là một gói rơi. Reviewer thấy cảnh báo này khi duyệt pack, cạnh mục 4 của Bảng C8-5.

**Dữ liệu của phiên.** Trong phiên, màn hình Live thuộc Studio, và chỉ Trace Custodian cùng Reviewer vào được; đó là vùng trước privacy filter của Hình C9-1. Khi phiên dừng, các segment được nối theo thứ tự thành một file, file đó nhận một `trace_id`, và đi vào Trace Vault như mọi trace tải lên. Từ đó mọi quy tắc của trace áp dụng: hạn giữ, danh sách người được thấy, và privacy profile khi xuất bản. Một phiên live luôn tạo ra một trace có `trace_class` do người mở phiên khai; với một điểm bắt trên mạng thật, giá trị đó là `real`.

Những gì chế độ live không làm:

- **Không xuất bản.** Không có Evidence Pack nào được tạo từ kết quả của phiên. Pack chỉ đến từ pipeline theo lô, sau review.
- **Không thay cho chế độ lô.** Kết quả một lượt thiếu những gì lượt hai và việc nhìn cả trace mang lại: bản trùng giữa các điểm bắt, một số trường hợp gửi lại, và liên kết định danh đến muộn.
- **Không có Deviation Report được lưu.** Màn hình Live hiện trạng thái của từng bước, không hiện phân tích sai lệch đầy đủ. Deviation engine chạy trên trace sau phiên.
- **Không nối với MCP.** `psim mcp` chỉ đọc trace đã qua pipeline theo lô. Một model không theo dõi một phiên đang chạy.
- **Không phải là probe.** Phiên có điểm đầu, điểm cuối, và một người chịu trách nhiệm. Bắt liên tục để giám sát nằm ngoài phạm vi của sản phẩm.

Bốn điều cần đo hoặc kiểm ở R3, trước khi các con số của chương này được coi là cam kết: độ trễ thật của từng chặng ở Bảng C10-4; hành vi của tshark với key log đến dần; bộ lọc bắt gói trên lưu lượng có VLAN và IPv6; và mức bộ nhớ của làn TCP theo thời lượng phiên.

Tóm lại, live capture là một cái nhìn tạm thời, được dựng từ chính các stage của pipeline, chạy tăng dần trên các segment một giây. Agent mỏng và bị giới hạn; mọi việc giải mã ở lại trong `worker`. Độ trễ mục tiêu là vài giây, với ba mức lùi khi không theo kịp. Và khi phiên dừng, các gói đã bắt thành một trace bình thường, nơi kết quả chính thức được tính. Chương E.6 tiếp theo mô tả màn hình hiện cái nhìn tạm thời đó.
