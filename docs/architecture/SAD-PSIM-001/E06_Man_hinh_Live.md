# Giải pháp kiến trúc chi tiết — Màn hình Live

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Màn hình Live |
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
| Part | 35 of 50 |
| Sections In This Part | §E.6.1 đến §E.6.3 |
| Depends On | C10, E03 |
| Creation Order | 40 of 50 |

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
## E.6 Màn hình Live

Chương này mô tả màn hình của chế độ live: nơi người xem thấy message hiện ra trong khi gói đang được bắt, và thấy một procedure sáng dần lên trên scenario mong đợi của nó. Chương C.10 đã mô tả phần máy chủ: Capture Agent, pipeline tăng dần, và các mức phục vụ. Chương này là mặt người dùng của phần đó. Nó thuộc release R3, cùng với live capture.

Màn hình nằm ở route `/live/<session_id>`, theo Bảng E1-2. Nó thuộc vùng Studio: cần đăng nhập, và chỉ Trace Custodian cùng Reviewer vào được, theo Bảng G1-4. Module `live` của frontend chỉ được tải khi người dùng vào route này, nên Viewer không trả giá nào cho nó.

Chương có ba mục. Mục đầu nêu timeline trực tiếp. Mục thứ hai nêu cách một procedure đang chạy được đặt cạnh scenario. Mục cuối nêu những gì màn hình không hiện được, và cách nó nói ra điều đó.

Chương này là thiết kế, mang nhãn **Đề xuất — chờ duyệt**. Các con số về giới hạn là giá trị khởi đầu, chưa được đo.

### E.6.1 Timeline trực tiếp

Mục này nêu bố cục của màn hình, và cách các sự kiện từ máy chủ thành hình trên màn hình.

Hình E6-1 vẽ bố cục. Cách đọc: mỗi khung là một vùng của màn hình; vùng giữa chiếm phần lớn diện tích.

**Hình E6-1 – Bố cục của màn hình Live**

```mermaid
flowchart TB
  subgraph TOP["Thanh trạng thái"]
    T1["Trạng thái của phiên và mức phục vụ"]
    T2["Số gói đã bắt, số gói rơi"]
    T3["Độ trễ hiện tại"]
    T4["Nút dừng phiên"]
  end
  subgraph MID["Vùng chính"]
    direction LR
    subgraph L["Trái: UE"]
      L1["Danh sách UE Context, theo hoạt động gần nhất"]
      L2["Bộ lọc: UE, giao diện, ẩn message nền"]
    end
    subgraph C["Giữa: timeline"]
      C1["Lifeline của các node theo Topology Map"]
      C2["Mũi tên của message, mới nhất ở dưới"]
      C3["Khung bao của instance đang mở"]
    end
    subgraph R["Phải: procedure"]
      R1["Danh sách instance: họ, biến thể, outcome"]
      R2["Khung scenario của instance đang theo dõi"]
    end
  end
  BAN["Dải nhắc: kết quả tạm thời"]
  TOP --> MID
  MID --> BAN
```

Theo Hình E6-1, màn hình có hai diagram, và chúng khác nhau về bản chất. Timeline ở giữa được dựng từ Message Record: mỗi message thành một mũi tên giữa hai node. Khung scenario ở bên phải là nội dung biên soạn, giống màn hình Scenario.

Điểm này cần nói rõ, vì nó chạm vào quyết định AD-01. AD-01 nói: diagram là nội dung soạn sẵn, trace là bằng chứng. Mục B.1.3 đã loại phương án "diagram chạy theo trace" làm mô hình chính của sản phẩm. Timeline trực tiếp không đảo lại quyết định đó. Nó là một bản ghi thô của những gì đang đi qua, tương tự flow graph của Wireshark, và được gọi đúng tên như vậy trên màn hình. Thứ giải thích một procedure vẫn là scenario; timeline chỉ cho thấy procedure đó đang diễn ra.

Timeline dùng lại renderer của mục E.3.1, với cùng cách vẽ lifeline và mũi tên. Nó khác màn hình Scenario ở ba điểm. Các lifeline đến từ Topology Map của phiên, không từ một file scenario. Chiều cao tăng dần theo thời gian. Và chỉ phần đang nhìn thấy được vẽ, bằng cùng kỹ thuật cuộn ảo đã dùng cho cây IE ở mục E.4.2.

**Chế độ theo dõi.** Mặc định, timeline tự cuộn tới message mới nhất. Khi người xem cuộn lên, hoặc chọn một message, việc tự cuộn dừng. Một nút "về hiện tại" hiện ra, kèm số message đã đến trong lúc đó. Cách này tránh tình huống khó chịu nhất của một màn hình trực tiếp: nội dung chạy mất đúng lúc đang đọc.

**Sự kiện thành hình.** Bảng E6-1 nối mỗi loại sự kiện của Bảng B7-8 với một thay đổi trên màn hình. Cách đọc: cột "Tác động" là điều duy nhất mà loại sự kiện đó được phép làm.

**Bảng E6-1 – Từ sự kiện tới màn hình**

| Sự kiện | Tác động trên màn hình |
|---|---|
| `capture.status` | Cập nhật thanh trạng thái: mức phục vụ, số gói, số gói rơi, độ trễ |
| `message` | Thêm mũi tên vào cuối timeline; cập nhật hoạt động gần nhất của UE trong danh sách |
| `instance.opened` | Thêm một dòng vào danh sách instance; mở một khung bao trên timeline |
| `instance.updated` | Cập nhật biến thể đang dẫn đầu và số bước đã thấy; kéo dài khung bao |
| `instance.closed` | Hiện outcome; đóng khung bao |
| `binding.updated` | Cập nhật trạng thái của các bước trong khung scenario |
| `heartbeat` | Giữ đèn báo kết nối ở trạng thái sống |
| Yêu cầu tải lại | Bỏ bộ đệm của trang; tải lại trạng thái của phiên từ API |

Theo Bảng E6-1, trang không tự suy ra điều gì. Nó không ghép message thành procedure, và không đoán biến thể; mọi kết luận đến từ máy chủ, qua sự kiện. Trang chỉ vẽ.

Ba chi tiết về hiện thực:

- **Nối kênh sự kiện.** Trang đọc kênh SSE bằng một yêu cầu `fetch` có đọc dần luồng trả về, không bằng đối tượng `EventSource` có sẵn của trình duyệt. Lý do: `EventSource` không gửi được header mang token, mà quy tắc 3 của mục B.7.7 đòi token ở kết nối này. Việc nối lại, kèm số thứ tự cuối đã nhận, vì vậy do module `live` tự làm.
- **Bộ đệm.** Sự kiện được giữ trong một store riêng của module, là một vòng đệm có kích thước cố định. Chúng không đi vào bộ nhớ đệm của TanStack Query, vì chúng không phải là dữ liệu có thể tải lại theo một địa chỉ.
- **Gom theo khung hình.** Các sự kiện đến trong cùng một khung hình của trình duyệt được vẽ một lần. Một lô năm mươi message thành một lần cập nhật, không thành năm mươi lần.

**Mở một message.** Bấm vào một mũi tên mở cùng popup của chương E.4. Tab Decoded lấy message detail theo yêu cầu, từ stage S8 của phiên. Với một số message trên SBI, chi tiết chưa có trong phiên, theo mục C.10.3; khi đó popup hiện tóm tắt của Message Record và nói rằng chi tiết sẽ có sau khi phiên thành trace. Tab Spec luôn dùng được, vì nó chỉ cần `msg_type`.

### E.6.2 Gắn procedure đang chạy vào scenario

Timeline cho thấy message. Giá trị riêng của PSIM là cho thấy message đó là bước nào của procedure nào. Mục này nêu cách một instance đang mở được đặt cạnh scenario của nó.

Khi stage Detect mở một instance, danh sách bên phải có thêm một dòng. Người xem bấm "theo dõi" trên dòng đó. Khung scenario mở ra với màn hình của biến thể đang dẫn đầu, và các bước sáng dần lên khi message của chúng đến. Hình E6-2 vẽ luồng. Cách đọc: thời gian đi từ trên xuống.

**Hình E6-2 – Theo dõi một instance đang chạy**

```mermaid
sequenceDiagram
  autonumber
  participant U as Người xem
  participant B as Trang Live
  participant A as API
  participant W as Live worker
  W-->>B: instance.opened, họ attach, biến thể dẫn đầu 1a
  U->>B: Bấm theo dõi
  B->>A: Đăng ký theo dõi instance này
  A->>W: Bật Bind cho instance
  B->>A: Tải scenario của biến thể 4g/1a từ static root
  W-->>B: binding.updated, các bước đã thấy
  B->>B: Vẽ khung scenario, đánh dấu các bước
  W-->>B: message, rồi binding.updated cho bước mới
  B->>B: Bước mới sáng lên, bước kế tiếp được đánh dấu đang chờ
  W-->>B: instance.updated, biến thể dẫn đầu đổi sang 1c
  B->>B: Đổi khung sang scenario của 1c, giữ các bước đã thấy
  W-->>B: instance.closed, outcome success
  B->>B: Hiện outcome, các bước còn lại thành không có gói
```

Theo Hình E6-2, Bind chỉ chạy cho instance có người theo dõi, như Bảng C10-2 đã nêu. Scenario được tải từ cùng static root mà màn hình Scenario dùng; không có bản scenario riêng cho chế độ live.

**Trạng thái của một bước.** Trong một pack đã duyệt, một bước có một trong bốn trạng thái binding. Trong một phiên đang chạy, bước còn có thể là "chưa tới". Bảng E6-2 nêu các trạng thái hiển thị. Cách đọc: cột "Cách vẽ" dùng lại các nét của Bảng E3-4 ở chỗ có thể, để người xem không phải học một bộ ký hiệu thứ hai.

**Bảng E6-2 – Trạng thái hiển thị của một bước trong phiên live**

| Trạng thái | Nghĩa | Cách vẽ |
|---|---|---|
| Chưa tới | Procedure chưa đi tới bước này | Nét trung tính, mờ |
| Đang chờ | Bước kế tiếp được mong đợi, theo thứ tự của scenario | Nét trung tính, có một dấu ở đầu mũi tên |
| Đã thấy | Message đã đến và đọc được | Như BOUND |
| Đã thấy, không đọc được | Có message ở vị trí này, nhưng bị mã hoá | Như CIPHERED |
| Bị vượt qua | Một bước sau đã đến, mà bước này chưa | Nét đứt, kèm dấu hỏi |
| Không có gói | Instance đã đóng mà bước này không có message | Như NO_PACKET, kèm lý do |

Theo Bảng E6-2, trạng thái "bị vượt qua" là trạng thái riêng của chế độ live, và là trạng thái tạm. Một bước bị vượt qua có thể chỉ đến muộn, vì message từ hai điểm bắt đến lệch nhau; hoặc nó nằm trên một giao diện mà phiên không bắt. Màn hình không gọi nó là "thiếu" cho tới khi instance đóng. Khi đó nó thành "không có gói", với mã lý do của Bảng E4-6.

Dấu "đang chờ" là một dấu tĩnh khi người dùng đã chọn giảm chuyển động trong hệ điều hành, và nhấp nháy nhẹ khi không. Thông tin không nằm ở chuyển động.

**Khi biến thể đổi.** Detect chọn biến thể bằng discriminator, theo mục C.7.3, và một số discriminator đến muộn. Một Attach bắt đầu giống 1a có thể hoá ra là 1c khi Identity Request xuất hiện. Khi sự kiện `instance.updated` mang một biến thể mới, khung scenario đổi sang màn hình của biến thể đó. Các bước đã thấy được giữ, vì Bind chạy lại với scenario mới. Một dòng ghi chú nói rõ điều vừa xảy ra, ví dụ: "biến thể đổi từ 1a sang 1c, vì thấy Identity Request". Người xem được biết lý do, không chỉ thấy màn hình nhảy.

**Biến thể nhiều màn hình.** Khung scenario tự chuyển sang màn hình chứa bước mới nhất. Một Attach đi qua `security`, rồi `session`, rồi `completion`. Người xem ghim được một màn hình nếu muốn ở lại.

**Tự theo dõi.** Có một lựa chọn "tự theo dõi instance mới của UE đã chọn". Với nó, màn hình phục vụ đúng tình huống của chương C.10: người trình bày chọn một UE, rồi thao tác trên máy. Bật máy, và khung scenario hiện Attach. Để máy nghỉ, và nó chuyển sang S1 Release. Mở một ứng dụng, và nó chuyển sang Service Request. Mỗi lần, một dòng ở đầu khung nối procedure đang chạy với case của story, ví dụ "case 3: S1 Release", kèm đường dẫn tới màn hình Scenario đầy đủ của biến thể đó.

**Message không thuộc procedure nào.** Một message không khớp signature nào chỉ hiện trên timeline. Hai biến thể 7a không có signature, theo chương C.7: một lần chọn lại cell trong vùng đã đăng ký không sinh báo hiệu với mạng lõi, nên không có gì để hiện.

### E.6.3 Giới hạn hiển thị

Một màn hình trực tiếp dễ hứa quá mức. Mục này nêu các giới hạn của nó, và cách chúng được hiện cho người xem thay vì bị giấu.

Bảng E6-3 nêu giới hạn và hành vi. Cách đọc: cột "Màn hình làm gì" là điều người xem thấy khi chạm giới hạn.

**Bảng E6-3 – Giới hạn của màn hình Live**

| Giới hạn | Giá trị đề xuất | Màn hình làm gì |
|---|---|---|
| Số message giữ trong trang | 5 000 | Bỏ message cũ nhất khỏi bộ đệm; ghi chú rằng phần cũ chỉ còn trên máy chủ |
| Tốc độ vẽ từng message | Khoảng 200 message mỗi giây | Trên mức đó, máy chủ chuyển phiên sang mức `summarised` |
| Mức `summarised` | Theo Hình C10-3 | Timeline hiện cột số đếm theo giao diện cho từng giây, thay cho mũi tên; danh sách instance vẫn cập nhật |
| Mức `capture_only` | Theo Hình C10-3 | Dải báo: đang bắt, không giải mã; timeline dừng |
| Số lifeline hiện cùng lúc | 12 | Các node ít hoạt động gom vào một lifeline "khác", mở ra được |
| Số UE trong danh sách | 50, theo hoạt động gần nhất | Có ô tìm theo mã UE Context |
| Số instance được theo dõi cùng lúc | 1 | Theo dõi instance khác thì bỏ instance trước |
| Mất kết nối quá lâu | Ngoài cửa sổ sự kiện của máy chủ | Tải lại trạng thái từ API; báo rằng một quãng không được hiện trực tiếp |

Theo Bảng E6-3, mọi giới hạn có một cách hiện rõ ràng. Không có trường hợp nào màn hình lặng lẽ bỏ dữ liệu.

Bốn điều màn hình Live không có, so với màn hình Scenario của một pack đã duyệt:

- **Không có đường dẫn chia sẻ tới một message.** Message key của phiên chỉ có nghĩa trong phiên, theo mục C.10.2. Nút sao chép liên kết bị tắt cho message; liên kết tới chính phiên thì dùng được.
- **Không có lớp sai lệch.** Deviation engine chạy trên trace sau phiên, theo mục C.10.5. Khung scenario chỉ hiện trạng thái của bước.
- **Không có chú thích.** Chú thích gắn với một pack, mà phiên live không tạo pack.
- **Không có chế độ so sánh 4G và 5GS.** Khung scenario hiện một biến thể.

**Dải nhắc.** Một dải cố định ở cuối màn hình nói: kết quả là tạm thời, và kết quả chính thức có sau khi phiên thành trace. Khi phiên dừng, dải đổi thành một nút dẫn tới trace đó trong Studio, bật lên khi pipeline theo lô chạy xong. Từ đó người dùng đi tiếp theo sáu bước của chương E.5, nếu họ muốn một Evidence Pack từ phiên vừa rồi.

**Tiếp cận.** Một timeline cập nhật liên tục là thử thách với trình đọc màn hình. Màn hình chỉ thông báo các sự kiện ở mức procedure: một instance mở, đổi biến thể, hoặc đóng với outcome. Nó không đọc từng message. Người dùng bàn phím đi qua timeline bằng cùng các phím tắt của mục E.3.6, và việc tự cuộn dừng khi tiêu điểm nằm trong timeline.

**Kiểm thử.** Màn hình được kiểm thử bằng cách phát lại một dòng sự kiện đã ghi, không cần một phiên bắt gói thật. Cùng một dòng sự kiện cho cùng một màn hình, nên phép thử lặp lại được. Mục G.3.5 đặt phép thử này cạnh các phép thử giao diện khác. Hai con số của Bảng E6-3, tốc độ vẽ và kích thước bộ đệm, cần được đo ở R3 trên máy của người dùng thật.

Tóm lại, màn hình Live có hai lớp. Timeline là bản ghi thô, được vẽ từ sự kiện của máy chủ, và được gọi đúng là bản ghi thô. Khung scenario là nội dung biên soạn quen thuộc, với các bước sáng dần lên và một trạng thái tạm cho bước bị vượt qua. Màn hình không tự suy luận, nói rõ khi nó lùi về mức tóm tắt, và luôn nhắc rằng kết quả chính thức đến từ pipeline theo lô. Chương G.2 tiếp theo, theo thứ tự tạo, mô tả cách cả hệ thống được triển khai và vận hành.
