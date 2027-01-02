# Giải pháp kiến trúc chi tiết — Màn hình Scenario và renderer

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Màn hình Scenario và renderer |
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
| Part | 32 of 50 |
| Sections In This Part | §E.3.1 đến §E.3.8 |
| Depends On | E01, D01, C08 |
| Creation Order | 24 of 50 |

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
| 1.12 | 2026-12-28 | Author Agent (Claude) | Mục E.3.1 đến E.3.4 và E.3.6: cách xuống dòng của nhãn, quy tắc ẩn cho năm loại step, hình của `modified` và `buffering`, dòng tóm tắt đếm theo màn hình, dạng mở đầu; bốn phần chuyển sang R1 | ADR-PSIM-008 | Platform Architect (Hoan) |
| 1.13 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013, T-1 | Platform Architect (Hoan) |
| 1.14 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013 | Platform Architect (Hoan) |
| 1.15 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-014 | Platform Architect (Hoan) |
| 1.16 | 2026-12-29 | Author Agent (Claude) | Mục E.3.6: phím Enter và Escape của Bảng E3-5, tab được giữ khi đổi bước | ADR-PSIM-015 | Platform Architect (Hoan) |
| 1.17 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.18 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Cổng G0 | Platform Architect (Hoan) |
| 1.19 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | K-07, K-09, K-10 | Platform Architect (Hoan) |
| 1.20 | 2026-12-30 | Author Agent (Claude) | Mục E.3.6: cách zoom và kéo, nơi phím có tác dụng, phím Enter | ADR-PSIM-016, 017, 019, 020, 024, 025 | Platform Architect (Hoan) |
| 1.21 | 2026-12-30 | Author Agent (Claude) | Chấm của message NAS tại cột của trạm: trường mới của `interfaces.yaml` để tới R1-18b | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Chấm của message NAS, nhóm và phase đã gập, dải trạng thái, tìm, lọc và rê chuột | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | Bộ chọn pack, màn hình so sánh, phím ngoặc vuông, xuất và in | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Mục E.3.1: tên trạng thái của UE cũng nới cột | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## E.3 Màn hình Scenario và sequence diagram renderer

Chương này mô tả màn hình trung tâm của sản phẩm: sequence diagram của một biến thể. Đây là nơi người xem dành phần lớn thời gian. Màn hình vẽ một màn hình của Scenario Pack, theo chương D.1, và phủ lên đó trạng thái binding của một Evidence Pack, theo chương C.8.

Chương thực thi quyết định AD-11: diagram được vẽ bằng một renderer SVG do dự án tự viết. Mục B.1.3 đã nêu vì sao không dùng Mermaid hay PlantUML: sản phẩm cần kiểm soát từng phần tử, vì mỗi mũi tên là một điểm bấm có trạng thái, có tiêu điểm bàn phím và có deep link. Các hình Mermaid trong bộ tài liệu này chỉ để minh hoạ cho tài liệu.

Chương có tám mục. Mục đầu nêu mô hình render và thuật toán layout. Bốn mục tiếp nêu từng thứ được vẽ: lifeline, step, trạng thái binding, phase và dải trạng thái. Ba mục cuối nêu tương tác, chế độ so sánh, và việc xuất hình.

Chương này là thiết kế. Renderer cơ bản đã được viết ở R0, và được thử với biến thể 3a cùng một màn hình handover dài. ADR-PSIM-008 ghi các điểm được chốt khi viết. Bốn phần của mục E.3.2 và E.3.4 làm ở R1, cùng renderer đầy đủ: gập nhóm, bộ chọn pack, dải thông báo outcome, và lớp sai lệch.

### E.3.1 Mô hình render và thuật toán layout

Mục này nêu cách dữ liệu của một màn hình thành hình vẽ. Việc đó chia làm bốn bước, và chỉ bước cuối chạm vào trình duyệt.

Hình E3-1 vẽ bốn bước. Cách đọc: đi từ trái sang phải; ba ô đầu thuộc module `render` ở Bảng E1-1, là mã thuần.

**Hình E3-1 – Bốn bước của việc render một màn hình**

```mermaid
flowchart LR
  D["Dữ liệu: màn hình của biến thể<br/>và binding của pack"]
  V["1. Chọn phần tử hiện<br/>lifeline ẩn, phase gập, bộ lọc"]
  L["2. Layout<br/>cột, hàng, kích thước"]
  G["3. Hình học<br/>đường, mũi tên, hộp, nhãn"]
  S["4. Vẽ SVG và gắn tương tác"]
  D --> V
  V --> L
  L --> G
  G --> S
  U["Tuỳ chỉnh của người xem"] --> V
  M["Hàm đo chữ"] --> L
```

Theo Hình E3-1, tuỳ chỉnh của người xem chỉ đi vào bước 1. Ẩn một lifeline làm cả ba bước sau chạy lại. Zoom và kéo thì không chạy lại bước nào; chúng chỉ đổi phép biến đổi của cả hình, theo mục E.3.6.

**Lưới.** Layout đặt mọi thứ trên một lưới. Mỗi lifeline đang hiện là một cột. Mỗi step là một hàng. Bảng E3-1 nêu cách tính hai chiều. Cách đọc: cột "Ràng buộc" là điều kiện mà kết quả phải thoả.

**Bảng E3-1 – Cách tính lưới của layout**

| Chiều | Đại lượng | Cách tính | Ràng buộc |
|---|---|---|---|
| Ngang | Khoảng cách giữa hai cột kề nhau | Bắt đầu từ một giá trị tối thiểu; nới ra cho vừa nhãn dài nhất của các mũi tên nối đúng hai cột đó | Nhãn của mũi tên không tràn qua lifeline |
| Ngang | Mũi tên vượt nhiều cột | Tổng các khoảng cách mà nó vượt phải đủ cho nhãn; nếu thiếu, chia phần thiếu đều cho các khoảng đó | Như trên |
| Ngang | Hộp ghi chú và hộp action | Xuống dòng theo bề rộng của các cột mà hộp phủ; không nới cột | Chữ không bị cắt |
| Dọc | Chiều cao của một hàng | Theo loại step: mũi tên có một hoặc hai dòng nhãn; hộp theo số dòng chữ sau khi xuống dòng | Hai hàng không chồng nhau |
| Dọc | Tiêu đề phase, dải before và after | Thêm hàng riêng | Phase bao trọn các hàng của nó |

Theo Bảng E3-1, bề ngang do mũi tên quyết định, còn hộp chữ thì theo bề ngang đã có. Thứ tự đó tránh một vòng lặp: nếu cả hai cùng nới cột, một ghi chú dài sẽ kéo giãn cả diagram.

Tên timer và tên trạng thái của UE cũng nới cột, để không từ nào bị cắt. Từ quá dài trong hộp được cắt sau dấu gạch nối, gạch dưới hoặc gạch chéo.

Thuật toán của chiều ngang chạy hai lượt. Lượt đầu xét các mũi tên nối hai cột kề nhau và đặt khoảng cách cho từng cặp. Lượt thứ hai xét các mũi tên vượt nhiều cột, theo thứ tự từ ngắn tới dài, và nới thêm khi cần. Chiều dọc chỉ cần một lượt: cộng dồn chiều cao của các hàng. Chi phí là tuyến tính theo số step.

Nhãn của mũi tên xuống dòng ở bề rộng 200 điểm ảnh. Khi nhãn cần hơn hai dòng, bề rộng đó được nới từng bước cho tới khi nhãn còn hai dòng, rồi cột nới theo. Sau khi cột đã có bề ngang cuối cùng, nhãn được xếp lại theo chỗ thật có, nên một mũi tên dài thường chỉ có một dòng nhãn.

**Đo chữ.** Layout cần biết bề rộng của nhãn. Module `render` không tự đo; nó nhận một hàm đo từ bên ngoài. Trong trình duyệt, hàm đó dùng phông thật. Trong kiểm thử, hàm đó dùng một bảng bề rộng cố định. Nhờ vậy layout cho cùng kết quả trên mọi máy chạy kiểm thử, và so được với kết quả mẫu.

**Đầu lifeline dính.** Một diagram dài hơn màn hình. Khi người xem cuộn xuống, hàng đầu chứa tên các lifeline được giữ ở mép trên. Không có nó, người xem ở bước 40 không biết cột nào là node nào.

**Tính xác định.** Cùng dữ liệu, cùng tuỳ chỉnh và cùng hàm đo cho cùng hình, tới từng toạ độ. Đây là điều kiện để kiểm thử renderer bằng ảnh chụp, ở mục G.3.5, và để hình xuất ra giống hình trên màn hình.

### E.3.2 Lifeline, nhóm, ẩn hiện network function

Một màn hình của 5GS có thể có mười lifeline. Không phải lúc nào người xem cũng cần cả mười. Mục này nêu cách lifeline được vẽ, gom nhóm và ẩn.

Mỗi lifeline có một ô đầu và một đường dọc. Ô đầu hiện nhãn, theo `lifelines.yaml` ở mục D.1.3. Ô đầu chưa có biểu tượng, vì `lifelines.yaml` chưa có trường cho nó. Khi một Evidence Pack đang được xem, ô đầu hiện thêm tên node thật mà pack gán cho lifeline đó, lấy từ bảng `roles` của `bindings.json`. Người xem thấy cả hai: vai trong procedure, ví dụ "Source eNB", và node của trace, ví dụ "eNB-A".

Nhóm, theo Bảng D1-2, được vẽ thành một khung mờ phía sau các lifeline của nó, với tên nhóm ở trên. Các lifeline của một nhóm phải đứng cạnh nhau trong danh sách của màn hình; kiểm tra của Scenario Pack bảo đảm điều này.

Người xem ẩn được một lifeline, hoặc gập cả một nhóm. Câu hỏi là điều gì xảy ra với các step chạm vào thứ bị ẩn. Bảng E3-2 nêu quy tắc. Cách đọc: mỗi dòng là một tình huống của một step loại `message`.

**Bảng E3-2 – Quy tắc vẽ khi lifeline bị ẩn hoặc nhóm bị gập**

| Tình huống | Cách vẽ |
|---|---|
| Cả hai đầu còn hiện | Bình thường |
| Một đầu bị ẩn | Mũi tên ngắn từ đầu còn hiện ra phía lề, kèm tên của node bị ẩn |
| Cả hai đầu bị ẩn | Không vẽ; một dấu nhỏ ở lề cho biết có bước bị ẩn, kèm số đếm |
| Hai đầu thuộc cùng một nhóm đã gập | Không vẽ; dấu đếm nằm trên cột của nhóm |
| Một đầu thuộc nhóm đã gập, đầu kia ở ngoài | Mũi tên tới cột của nhóm |
| Lifeline trung gian trong `via` bị ẩn | Mũi tên đi thẳng giữa hai đầu; không có điểm dừng |

Theo Bảng E3-2, ẩn một lifeline không bao giờ làm một bước biến mất không dấu vết. Người xem luôn thấy rằng có thứ bị ẩn, và bao nhiêu. Số thứ tự của các bước cũng không đổi khi ẩn; bước 7 vẫn là bước 7. Các bước bị ẩn đứng liền nhau dùng chung một dấu đếm. Nhóm đã gập là một cột, và ô đầu liệt kê các lifeline của nó. Chỉ gập được nhóm có từ hai lifeline đang hiện.

Năm loại step còn lại theo cùng tinh thần. Một step `tunnel` theo đúng các dòng của Bảng E3-2. Một step `action`, `timer` hoặc `state` trên một lifeline bị ẩn thì không được vẽ, và được tính vào dấu đếm. Một step `note` co lại theo các lifeline còn hiện của nó; khi không còn lifeline nào, nó cũng vào dấu đếm.

Một lifeline có `collapsed` trong Scenario Pack được ẩn sẵn khi mở màn hình, theo mục D.1.3. Đây là cách Content Author đề xuất một cách nhìn gọn; người xem bật lại bất cứ lúc nào. Thanh công cụ có một danh sách lifeline với ô đánh dấu, và một nút "hiện tất cả".

Hai trường hợp vẽ riêng:

- **Message NAS.** Mũi tên đi từ UE tới MME hoặc AMF, vượt qua cột của trạm. Tại cột của trạm có một chấm nhỏ, cho biết message đi xuyên qua đó. Người xem phân biệt được nó với một message S1AP kết thúc tại trạm. Renderer không tự biết giao diện nào đi xuyên qua trạm, vì tên giao thức chỉ nằm trong nội dung. Vì vậy `lifelines.yaml` có trường `passes`, nêu loại node mà message của một giao diện đi xuyên qua. Chấm là vòng tròn rỗng. Khi màn hình có hai node cùng loại, bước nêu một node bằng `through`.
- **Node trung gian.** Một message có `via` được vẽ thành một mũi tên có điểm dừng tại cột của node trung gian, khi cột đó hiện. Hai chặng của nó là hai message của trace, và bước có trạng thái BOUND_MULTI, theo mục C.5.5.

### E.3.3 Vẽ các loại step

Scenario Pack có sáu loại step, theo Bảng D1-3. Mục này nêu hình dạng của từng loại.

Bảng E3-3 nêu cách vẽ. Cách đọc: cột "Bấm được" cho biết phần tử có mở popup hay không.

**Bảng E3-3 – Cách vẽ sáu loại step**

| Loại | Hình dạng | Nhãn | Bấm được |
|---|---|---|---|
| `message` | Mũi tên ngang giữa hai lifeline, có đầu mũi tên ở phía nhận | Số bước và tên message, nằm trên mũi tên; tên giao diện ở dạng nhãn nhỏ | Có: mở popup |
| `action` | Hộp bo góc, nằm trên một lifeline | `label`; `text` hiện khi rê chuột hoặc khi chọn | Có: mở phần chú giải, không có tab gói |
| `timer` | Biểu tượng đồng hồ cạnh lifeline; ba kiểu cho bắt đầu, dừng và hết hạn | Tên timer | Có: chú giải |
| `state` | Nhãn hình viên thuốc trên lifeline, tô theo màu của trạng thái | Giá trị mới của trạng thái | Có: chú giải |
| `note` | Khung chữ phủ một hoặc nhiều lifeline | `text` | Không |
| `tunnel` | Dải ngang dày giữa hai lifeline; nét theo sự kiện | Tên tunnel và sự kiện | Có: chú giải |

Theo Bảng E3-3, mọi step trừ `note` đều chọn được, và mỗi step chọn được có deep link. Step không phải `message` mở một khung chú giải nhỏ: lời giải thích của Content Author và tham chiếu spec. Chúng không có tab Decoded, Hex hay Spec.

Ba chi tiết về mũi tên của `message`:

- **Số bước.** Nhãn bắt đầu bằng số của bước, lấy từ step id: `s2` hiện là "2", `s22a` hiện là "22a". Đây là số mà người xem dùng khi nói với nhau, và nó trùng với số trong deep link. Mọi step chọn được đều hiện số, không riêng `message`, để dãy số trên hình không có chỗ trống.
- **Chiều.** Mũi tên luôn đi từ `from` tới `to`. Một cặp request và response là hai step, hai mũi tên ngược chiều.
- **Step có `optional`.** Nhãn có thêm chữ "tuỳ chọn" ở dạng nhỏ. Nét vẽ không đổi theo `optional`; nét vẽ dành cho trạng thái binding, ở mục E.3.4.

Step loại `tunnel` cần cách vẽ dễ nhận. Dải của một tunnel vừa được thiết lập là dải liền. Dải của một tunnel vừa bị giải phóng là dải có nét đứt và mờ. Sự kiện `modified` là dải liền có một đường ở giữa. Sự kiện `buffering` được vẽ thành một dải có đầu bị chặn ở phía node đang giữ dữ liệu; đó là node thứ hai trong `between`, theo mục D.1.4. Tên của sự kiện hiện bằng chữ nhỏ dưới dải, để không phải nhớ các kiểu nét. Ví dụ 4g/3a ở mục D.1.8 dùng sự kiện `released` ở bước s5.

Mỗi phần tử SVG của một step mang step id trong thuộc tính của nó. Kiểm thử đầu cuối và công cụ hỗ trợ tiếp cận tìm phần tử theo id đó, không theo vị trí.

### E.3.4 Hiển thị trạng thái binding

Mục C.8.3 đã định nghĩa hợp đồng: bốn trạng thái, và điều người xem phải hiểu từ mỗi trạng thái. Mục này nêu cách vẽ cụ thể.

Bảng E3-4 nêu cách vẽ. Cách đọc: mỗi trạng thái có hai dấu hiệu, là nét vẽ và biểu tượng, để không dựa riêng vào màu.

**Bảng E3-4 – Cách vẽ trạng thái binding trên mũi tên**

| Trạng thái | Nét | Biểu tượng cạnh nhãn | Màu theo vai trò |
|---|---|---|---|
| BOUND | Liền, đậm | Chấm tròn đặc | "có gói" |
| BOUND_MULTI | Liền, đậm | Chấm tròn đặc kèm số message | "có gói" |
| CIPHERED | Liền, đậm | Ổ khoá | "có gói, không đọc được" |
| NO_PACKET | Đứt, nhạt | Vòng tròn rỗng | "không có gói" |
| NO_PACKET do `observable` là `false` | Đứt, nhạt | Biểu tượng sóng vô tuyến | "không có gói" |
| Chưa có pack nào | Liền, trung tính | Không có | "trung tính" |

Theo Bảng E3-4, dòng cuối là một quyết định thiết kế. Khi biến thể chưa có bằng chứng, mọi mũi tên được vẽ trung tính, không vẽ đứt. Một màn hình toàn nét đứt trông như hỏng; trong khi thực tế là nội dung đầy đủ và chỉ chưa có trace. Một dòng ở đầu màn hình nói rõ điều đó.

Ba phần tử khác cho biết tình trạng bằng chứng:

- **Dòng tóm tắt.** Đầu màn hình có một dòng đếm số bước theo trạng thái, ví dụ "Có gói: 5, Không có gói: 1". Nó đếm các bước của màn hình đang mở, từ `bindings.json`, theo mục C.8.3. Trường `counts` của `pack.json` là số của cả biến thể, nên không dùng ở đây. Mỗi số đi kèm biểu tượng của trạng thái, nên dòng này cũng là chú giải.
- **Bộ chọn pack.** Khi biến thể có nhiều pack, thanh công cụ có một danh sách: pack mặc định, và các pack khác kèm nhãn và outcome. Chọn pack khác chỉ đổi lớp trạng thái; diagram không đổi. Một pack có outcome `failure` hoặc `timeout` làm hiện một dải thông báo ở đầu, nêu outcome ở dạng dễ đọc. Pack mặc định đứng đầu. Pack `superseded` chỉ có trong danh sách khi link đang mở nó. Danh sách ẩn khi chỉ có một pack để chọn. Chọn pack thì link đổi: `pack` có mã của pack, hoặc bị bỏ khi đó là pack mặc định. Bước và tab được giữ; `ie` bị bỏ. Diagram và popup cũ ở lại cho tới khi đọc xong pack mới. Dải nêu dấu hiệu ở dạng mã. Tên của cause có ở R2, cùng failure signature. Outcome `late` và `incomplete` không có dải.
- **Dấu chất lượng.** Một bước BOUND có `decode_quality` là `partial` có thêm một dấu cảnh báo nhỏ. Rê chuột vào dấu thì thấy lý do.

Lớp sai lệch là tuỳ chọn. Khi người xem bật "hiện sai lệch", các phát hiện của deviation engine, ở chương C.11, được vẽ lên diagram: message ngoài scenario thành một mũi tên mảnh chen giữa hai bước; message gửi lại thành một số đếm trên mũi tên; một bước thiếu được đánh dấu. Mặc định lớp này tắt cho pack có outcome `success`, và bật cho pack có outcome khác.

Giao diện giữ ràng buộc về sự trung thực ở mục C.8.3. Renderer vẽ đúng trạng thái trong `bindings.json`. Nó không có luật nào tự đổi trạng thái.

### E.3.5 Phase, dải before và after

Mục D.1.5 đã định nghĩa ba phương tiện cấu trúc. Mục này nêu cách chúng hiện trên màn hình.

**Phase.** Mỗi phase là một khung nền nhạt bao các hàng của nó, có tiêu đề ở mép trái. Bấm vào tiêu đề thì gập phase lại thành một hàng. Hàng đó hiện tiêu đề, số bước, và tóm tắt trạng thái binding của các bước bên trong. Gập phase là cách đọc một diagram dài theo từng lớp: xem dàn ý trước, rồi mở phần cần đọc.

Khi một bước nằm trong phase đang gập được chọn qua deep link, phase tự mở. Thanh công cụ có nút gập hết và mở hết. Phase mở bằng deep link hoặc ô tìm thì ở lại trạng thái mở. Mũi tên lên và xuống bỏ qua phase đang gập.

**Dải before và after.** Dải là một hàng ngang ở đầu hoặc cuối diagram. Nó có hai phần: trạng thái của UE, bằng các biểu tượng của Bảng D2-4; và tình trạng của từng tunnel, bằng các dải nhỏ giữa các lifeline liên quan. Hai đầu của tunnel lấy từ các bước `tunnel`. Khi không bước nào nêu hai đầu, dải ghi tình trạng bằng chữ. Hình E3-2 vẽ vị trí của các dải trong một biến thể có ba màn hình. Cách đọc: đi từ trái sang phải theo thứ tự màn hình.

**Hình E3-2 – Dải trạng thái trong một biến thể nhiều màn hình**

```mermaid
flowchart LR
  subgraph S1["Màn hình preparation"]
    A1["Dải before của biến thể"]
    A2["Các bước"]
    A3["Dải trạng thái khi rời màn hình"]
    A1 --> A2
    A2 --> A3
  end
  subgraph S2["Màn hình execution"]
    B1["Dải trạng thái khi vào màn hình"]
    B2["Các bước"]
    B3["Dải trạng thái khi rời màn hình"]
    B1 --> B2
    B2 --> B3
  end
  subgraph S3["Màn hình completion"]
    C1["Dải trạng thái khi vào màn hình"]
    C2["Các bước"]
    C3["Dải after của biến thể"]
    C1 --> C2
    C2 --> C3
  end
  A3 --> B1
  B3 --> C1
```

Theo Hình E3-2, mỗi màn hình có dải ở cả hai đầu. Dải đầu của màn hình thứ nhất và dải cuối của màn hình cuối là `before` và `after` mà Content Author khai. Các dải ở giữa được tính: áp các step loại `state` và `tunnel` của các màn hình trước lên `before`. Đây là cùng phép tính với phép kiểm ở Hình D1-2, nên dải ở giữa luôn nhất quán với hai đầu.

Người xem chuyển giữa các màn hình của một biến thể bằng một thanh bước ở đầu trang, ví dụ "1 Preparation, 2 Execution, 3 Completion". Thanh này cho biết biến thể có bao nhiêu màn hình và đang ở đâu. Phím mũi tên trái và phải cũng chuyển màn hình.

Badge của step loại `state` và dải trạng thái dùng cùng màu và cùng hình dạng. Khi một badge đổi trạng thái của UE ở giữa diagram, người xem nhận ra ngay nó liên hệ với dải ở cuối.

### E.3.6 Tương tác: zoom, pan, bàn phím, chọn step

Mục này nêu các thao tác trên diagram. Mục tiêu là người xem đi được qua một procedure dài mà không mất chỗ.

**Chọn bước.** Bấm một mũi tên thì chọn bước đó và mở popup. Bước được chọn có nền tô sáng, và URL nhận tham số `step`. Popup mở ở một bên của màn hình, không che bước đang chọn; trên màn hình hẹp nó phủ cả màn hình. Diagram tự cuộn để bước đang chọn nằm trong vùng còn thấy.

Khi popup đang mở, người xem chuyển sang bước kế tiếp mà không cần đóng nó. Popup đổi nội dung theo bước, và giữ tab đang mở. Đây là cách đọc một procedure theo từng message: giữ popup mở và bấm mũi tên xuống.

**Zoom và kéo.** Diagram phóng to và thu nhỏ quanh vị trí con trỏ, bằng Ctrl và con lăn, hoặc bằng cách chụm hai ngón trên touchpad. Chỉ con lăn thì cuộn. Có ba nút: vừa bề ngang, kích thước thật, và vừa cả màn hình. Diagram mở ở kích thước thật. Hai mức vừa tự theo khung khi khung đổi cỡ. Mức phóng từ 10 đến 400 phần trăm. Kéo bằng chuột. Touchpad và màn hình cảm ứng dùng phép cuộn của trình duyệt. Cả hai thao tác chỉ đổi phép biến đổi của hình. Chữ vẫn sắc ở mọi mức phóng, vì hình là vector.

**Bàn phím.** Bảng E3-5 liệt kê các phím. Cách đọc: các phím có tác dụng khi tiêu điểm nằm trên diagram. Các phím chọn bước, đổi màn hình, Enter, Escape và L cũng có tác dụng trong dạng danh sách. Mũi tên lên và xuống còn có tác dụng ở tiêu đề của popup, để người xem đi tiếp khi popup phủ trang.

**Bảng E3-5 – Phím tắt của màn hình Scenario**

| Phím | Tác dụng |
|---|---|
| Mũi tên xuống, mũi tên lên | Chọn bước kế tiếp, bước trước |
| Enter | Chọn bước đang có tiêu điểm; nếu bước là một message thì popup mở. Nếu popup của bước đó đã mở thì tiêu điểm vào popup |
| Escape | Đóng popup và bỏ chọn bước, trong một lần bấm |
| Mũi tên phải, mũi tên trái | Màn hình kế tiếp, màn hình trước của biến thể |
| Home, End | Bước đầu, bước cuối của màn hình |
| Dấu cộng, dấu trừ, số 0 | Phóng to, thu nhỏ, vừa bề ngang |
| L | Chuyển giữa hình vẽ và dạng danh sách |
| P | Gập hoặc mở phase chứa bước đang chọn |
| Dấu gạch chéo | Mở ô tìm trong màn hình |
| Hai phím ngoặc vuông | Message trước, message sau của bước đang mở; dừng ở hai đầu |

Theo Bảng E3-5, mọi việc làm được bằng chuột đều làm được bằng bàn phím. Phím Escape chỉ cần một lần bấm, vì một message được chọn luôn có popup mở, theo ADR-PSIM-015, điểm Y-1. Phím L chuyển sang dạng danh sách ở Bảng E1-5.

**Tìm và lọc.** Ô tìm khớp với tên message, tên IE trong `key_ies` và số bước. Các bước khớp được tô, và phím Enter đi lần lượt qua chúng. Thanh công cụ có ba bộ lọc: theo giao diện, theo lifeline, và "chỉ bước có gói". Bộ lọc làm mờ các bước không khớp; nó không xoá chúng, để thứ tự và ngữ cảnh còn nguyên. Ô tìm không phân biệt dấu và chữ hoa. Tiêu điểm ở lại ô tìm sau Enter; Shift và Enter đi ngược. Bước phải khớp với mọi bộ lọc đang bật. Bộ lọc gói chỉ hiện khi có pack.

**Rê chuột.** Rê lên một mũi tên thì hai lifeline ở hai đầu được tô, và hiện một khung nhỏ: tên đầy đủ của message, giao diện, và trạng thái binding bằng chữ. Chỉ message có khung này, và chỉ khi dùng chuột hoặc touchpad. Rê cũng kích hoạt việc tải trước ở mục E.1.4.

Màn hình Scenario mở bằng hình vẽ; một nút chuyển sang dạng danh sách ở Bảng E1-5. Tuỳ chỉnh của một phiên xem, gồm dạng xem, mức phóng, lifeline đang ẩn và phase đang gập, được giữ khi người xem chuyển giữa các màn hình của cùng một biến thể, và mất khi rời biến thể. Chúng không vào URL, vì chúng là cách nhìn của từng người, không phải thứ được xem.

### E.3.7 So sánh 4G và 5GS

Anh đã chốt ở Q2 rằng 5GS kể lại cùng 11 case. Chế độ so sánh cho người xem thấy điều đó ở mức từng bước: cùng một tình huống, hai thế hệ làm khác nhau chỗ nào.

Chế độ này dùng hai dữ liệu của Scenario Pack: trường `counterpart` ở mức biến thể và ở mức bước, theo mục D.1.2; và bảng tương ứng lifeline, là Bảng D2-3. Nó có route riêng, theo Bảng E1-2. Mọi màn hình của biến thể được nối từ trên xuống thành một diagram.

Màn hình đặt hai diagram cạnh nhau: 4G ở bên trái, 5GS ở bên phải. Hai diagram được căn theo hàng. Hình E3-3 vẽ cách căn. Cách đọc: đi từ trên xuống.

**Hình E3-3 – Căn hàng hai diagram trong chế độ so sánh**

```mermaid
flowchart TD
  A["Danh sách bước của 4G và của 5GS"]
  B["Lấy các cặp bước mà ít nhất một bên có counterpart trỏ tới bên kia"]
  C["Giữ tập cặp lớn nhất không bắt chéo nhau"]
  D["Mỗi cặp được giữ là một hàng chung"]
  E["Các bước giữa hai hàng chung được xếp vào khoảng giữa, mỗi bên theo thứ tự của mình"]
  F["Bên có ít bước hơn trong một khoảng để trống phần còn lại"]
  G["Cặp bị loại vì bắt chéo được nối bằng một đường mảnh"]
  A --> B
  B --> C
  C --> D
  D --> E
  E --> F
  C --> G
```

Theo Hình E3-3, các cặp tương ứng làm mốc, và phần còn lại lấp vào giữa các mốc. Khoảng trống tự nó là thông tin. Một khoảng mà 5GS có sáu bước còn 4G có hai cho thấy chỗ 5GS chia một việc thành nhiều lời gọi dịch vụ. Một khoảng mà 4G có bước còn 5GS trống cho thấy thứ đã được bỏ.

Cặp cùng hàng có vạch ngang, và cặp bắt chéo có vạch chéo đứt nét. Bước trong phase đã gập không tính vào việc căn hàng.

Ba hành vi của chế độ này:

- **Chọn đồng bộ.** Chọn một bước ở một bên thì bước tương ứng ở bên kia cũng được tô. Popup mở cho bước được bấm; có một nút chuyển popup sang bước tương ứng. Mũi tên trái và phải sang bước tương ứng ở bên kia.
- **Cuộn đồng bộ.** Hai diagram cuộn cùng nhau theo chiều dọc, vì chúng dùng chung hàng.
- **Lifeline tương ứng.** Cột của hai bên được xếp theo cùng thứ tự vai trò, theo Bảng D2-3, để MME và AMF ở cùng vị trí tương đối.

Mỗi bên dùng pack mặc định. Trang chỉ có mức phóng và gập phase; các công cụ khác ở màn hình Scenario của từng bên.

Chế độ so sánh chỉ có cho biến thể có `counterpart`. Năm biến thể chỉ có ở 5GS, là 1b, 3c, 4c, 4d và 7b, không có nó; nút so sánh bị ẩn ở các biến thể này.

Trên màn hình hẹp, hai diagram không vừa cạnh nhau. Khi đó màn hình hiện một diagram, với một nút chuyển bên, và giữ nguyên bước đang chọn khi chuyển.

Chất lượng của chế độ này phụ thuộc hoàn toàn vào việc Content Author điền `counterpart`. Kiểm tra của Scenario Pack bảo đảm tham chiếu tồn tại và đối xứng, trừ ngoại lệ ở Bảng D6-3. Nó không bảo đảm tham chiếu hợp lý về kỹ thuật; đó là việc của review nội dung, ở chương D.6.

### E.3.8 Xuất SVG và in

Người xem cần mang diagram ra ngoài sản phẩm: vào tài liệu đào tạo, vào báo cáo sự cố. Mục này nêu hai cách: xuất file và in.

**Xuất SVG.** Vì diagram vốn là SVG, việc xuất là ghi ra đúng hình đang vẽ, sau ba chỉnh sửa. Bảng E3-6 nêu các tuỳ chọn. Cách đọc: cột "Mặc định" là giá trị khi người xem không chọn gì.

**Bảng E3-6 – Tuỳ chọn khi xuất diagram**

| Tuỳ chọn | Giá trị | Mặc định |
|---|---|---|
| Phạm vi | Màn hình hiện tại; hoặc mọi màn hình của biến thể, mỗi màn hình một file | Màn hình hiện tại |
| Lớp trạng thái binding | Có hoặc không | Có, khi đang xem một pack |
| Phase | Như đang hiện; hoặc mở hết | Mở hết |
| Lifeline | Như đang hiện; hoặc hiện hết | Như đang hiện |
| Chân hình | Tên biến thể, `content_rev`, mã pack, ngày xuất | Có |
| Định dạng | SVG; hoặc PNG ở 1, 2 hoặc 3 lần kích thước thật | SVG |

Theo Bảng E3-6, file xuất ra luôn mang nguồn gốc ở chân hình. Một hình trong một tài liệu khác vẫn truy lại được biến thể và phiên bản nội dung đã sinh ra nó. Giữ màu dùng theme sáng. Bước đang chọn, kết quả tìm và bộ lọc không có trong hình xuất.

Ba chỉnh sửa khi xuất: màu, nét và cỡ chữ được ghi vào từng phần tử, để file không phụ thuộc trang web; màu chuyển sang bộ token của bản in, đen trên trắng, trừ khi người xem chọn giữ màu; và các phần tử tương tác bị bỏ.

**In.** Lệnh in của trình duyệt dùng một bộ kiểu dáng riêng. Nó ẩn thanh công cụ, mở mọi phase, và thêm dạng danh sách của màn hình sau hình vẽ. Một diagram dài hơn một trang được ngắt ở ranh giới của phase, không ngắt giữa một phase khi tránh được. Hàng đầu chứa tên lifeline được lặp lại ở đầu mỗi trang. Phase dài hơn một trang được ngắt giữa hai bước. Lifeline và nhóm giữ như đang hiện.

**Dữ liệu trong hình xuất.** Hình xuất chứa nội dung của Scenario Pack và, khi có lớp trạng thái, bốn loại dấu của Bảng E3-4. Nó không chứa giá trị nào từ trace: không có định danh, không có giá trị IE. Tên node thật ở đầu lifeline, lấy từ Topology Map, là ngoại lệ duy nhất; nó bị bỏ khi xuất từ một pack `raw`, và khi xuất không có lớp trạng thái. Vì vậy một hình xuất ra an toàn để chia sẻ ở cùng mức với Scenario Pack. Việc sao chép nội dung của một message thuộc popup, ở mục E.4.8, và có quy tắc riêng.

Màn hình so sánh không có xuất và in.

Tóm lại, màn hình Scenario vẽ diagram bằng một renderer SVG riêng: layout trên lưới, tính xác định, tách khỏi trình duyệt. Trạng thái binding là một lớp phủ trung thực với Evidence Pack. Người xem cấu trúc được diagram bằng phase và ẩn hiện lifeline, đi qua nó bằng bàn phím, so sánh hai thế hệ theo hàng, và mang hình ra ngoài kèm nguồn gốc. Chương E.4 tiếp theo mô tả thứ mở ra khi bấm một mũi tên: popup message.
