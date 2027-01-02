# Giải pháp kiến trúc chi tiết — Binding và Evidence Pack

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Binding và Evidence Pack |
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
| Part | 18 of 50 |
| Sections In This Part | §C.8.1 đến §C.8.7 |
| Depends On | C07, D01 |
| Creation Order | 18 of 50 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của part | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Tham chiếu instance mới; quy tắc một admin duyệt và `self_approved` | D-2: K-01; D-5 | — |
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
| 1.11 | 2026-12-28 | Author Agent (Claude) | Mục C.8.6: message bao ngoài được tìm theo `parent_frame` và `parent_sub` | ADR-PSIM-012 | Platform Architect (Hoan) |
| 1.12 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-008 | Platform Architect (Hoan) |
| 1.13 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013, T-1 | Platform Architect (Hoan) |
| 1.14 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013 | Platform Architect (Hoan) |
| 1.15 | 2026-12-28 | Author Agent (Claude) | Mục C.8.2: lề, sai số đồng hồ, vai và các pha của R0; mục C.8.6: cách `psim publish` ghi và đi tiếp | ADR-PSIM-014 | Platform Architect (Hoan) |
| 1.16 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-015 | Platform Architect (Hoan) |
| 1.17 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.18 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Cổng G0 | Platform Architect (Hoan) |
| 1.19 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | K-07, K-09, K-10 | Platform Architect (Hoan) |
| 1.20 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-016, 017, 019, 020, 024, 025 | Platform Architect (Hoan) |
| 1.21 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | Mục C.8.2: nhiều màn hình, mâu thuẫn về vai, pha 4 và pha 5; Mục C.8.5 và C.8.6: `psim review`, trả lại, pack mặc định, gỡ pack | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | Pha 1: một vai nhận hai phần của một chức năng; pha 3: bước bắt buộc trước bước tuỳ chọn | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Mục C.8.2: gán response theo request ở pha 3; điểm biên của pha 4 | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## C.8 Binding bước sang frame và Evidence Pack

Chương này mô tả ba stage cuối của pipeline: S7 Bind, S8 Detail pass ở phần liên quan, và S9 Review và Publish. Đây là nơi hai nửa của mô hình dữ liệu gặp nhau. Nửa nội dung nói bước nào được mong đợi. Nửa bằng chứng nói message nào đã quan sát được. Binding nối từng bước với message của nó.

Chương thực thi ba quyết định. AD-09 định nghĩa bốn trạng thái binding. AD-08 đòi con người duyệt trước khi xuất bản. AD-03 đòi Evidence Pack là bất biến: một khi đã xuất bản, nó không bị sửa.

Chương có bảy mục. Hai mục đầu nêu cách khớp một bước và cách bind cả một instance. Mục thứ ba nêu ý nghĩa của bốn trạng thái. Hai mục tiếp nêu phần việc của con người: ghi đè và duyệt. Hai mục cuối nêu Evidence Pack và việc bind lại khi có thay đổi.

Chương này là thiết kế, chưa được chạy. Thuật toán ở mục C.8.2 sẽ được thử trên biến thể 3a ở R0 và trên các biến thể P1 ở R1.

### C.8.1 Step matcher

Step matcher trả lời một câu hỏi hẹp: message này có thể là bằng chứng cho bước này không? Nó xét một cặp bước và message, không xét cả màn hình. Thuật toán ở mục C.8.2 gọi nó nhiều lần.

Matcher chỉ áp cho step loại `message` có `observable` là `true`. Nó kiểm bốn điều, theo Bảng C8-1. Cách đọc: một cặp chỉ khớp khi cả bốn dòng đều đạt.

**Bảng C8-1 – Bốn phép kiểm của step matcher**

| Phép kiểm | Nguồn ở bước | Nguồn ở message | Ghi chú |
|---|---|---|---|
| Loại message | `match.msg_type`, hoặc một lựa chọn trong `match.any` | `msg_type` | So bằng chính xác |
| Điều kiện | `match.where` | `cause`, `attrs`, `kind` | Vắng thì coi là đạt |
| Giao diện | `interface` | `interface` | Tên giao diện theo Bảng C5-6 |
| Hai đầu | `from`, `to` | `src_node`, `dst_node` | Loại của node phải khớp loại của lifeline; với vai, node phải khớp node đã gán cho vai |

Theo Bảng C8-1, matcher không dùng thời gian và không dùng thứ tự. Hai thứ đó thuộc thuật toán binding. Cách tách này giữ cho matcher đơn giản và kiểm thử được bằng các cặp ví dụ.

Phép kiểm thứ tư có hai trường hợp riêng:

- **Node trung gian.** Khi bước có `via`, một message đi từ `from` tới node trung gian, hoặc từ node trung gian tới `to`, cũng được coi là khớp. Cả hai chặng thuộc cùng một bước.
- **NAS.** Với bước NAS, một đầu là lifeline `ue`. Message Record của NAS có đầu tương ứng là node ảo `ue`, theo mục C.5.5. Hai thứ khớp nhau trực tiếp.

Matcher trả về một trong ba kết quả: khớp, không khớp, hoặc khớp yếu. Kết quả cuối xảy ra khi loại message khớp nhưng điều kiện trong `where` không đạt. Thuật toán binding chỉ dùng khớp yếu khi không có ứng viên nào tốt hơn, và ghi điều đó vào binding.

### C.8.2 Thuật toán binding

Mục này nêu cách một Procedure Instance được bind với các màn hình của biến thể. Đầu vào là một instance, một biến thể đã build, và Message Index. Đầu ra là một Binding cho mỗi bước bind được, ở trạng thái duyệt `draft`.

Ý chính của thuật toán là neo rồi lấp. Signature đã khớp chắc một số message; đó là các điểm neo. Các bước còn lại được lấp vào khoảng giữa các điểm neo. Mọi màn hình của biến thể được gán trong một lần. Vai và message đã dùng là chung. Giữa hai màn hình, chỉ thứ tự trên cùng một giao diện được giữ.

Hình C8-1 vẽ các pha. Cách đọc: đi từ trên xuống; mỗi pha chỉ xử lý các bước mà pha trước chưa gán.

**Hình C8-1 – Các pha của thuật toán binding**

```mermaid
flowchart TD
  IN["Instance, biến thể đã build, Message Index"]
  P0["Pha 0: lấy tập message của UE trong khoảng của instance, cộng lề"]
  P1["Pha 1: gán node thật cho từng vai"]
  P2["Pha 2: neo các bước trùng với message mà signature đã khớp"]
  P3["Pha 3: lấp các bước giữa hai điểm neo bằng step matcher"]
  P4["Pha 4: gán theo vị trí cho bước NAS còn trống"]
  P5["Pha 5: gán theo khoảng thời gian cho bước SBI còn trống"]
  P6["Pha 6: các bước còn lại là NO_PACKET"]
  OUT["Tập Binding ở trạng thái draft"]
  IN --> P0
  P0 --> P1
  P1 --> P2
  P2 --> P3
  P3 --> P4
  P4 --> P5
  P5 --> P6
  P6 --> OUT
```

Theo Hình C8-1, các pha đi từ căn cứ mạnh tới căn cứ yếu. Một bước đã được gán ở pha trước không bị pha sau đổi. Sáu pha được mô tả dưới đây.

**Pha 0, phạm vi.** Tập message là mọi bản ghi của UE có `ts` nằm giữa `t_start` và `t_end` của instance, mở rộng mỗi phía một lề. Lề cần vì signature chỉ khớp phần lõi của procedure; các bước đầu và cuối của scenario có thể nằm ngoài. Bản ghi có `dup_of` bị loại. Lề là 1 giây ở mỗi phía.

**Pha 1, vai.** Một màn hình có thể dùng vai, như `source_enb` và `target_enb`, theo Bảng D1-2. Pha này tìm node thật cho từng vai. Nó xét các bước theo thứ tự, và với mỗi vai, lấy node của message đầu tiên khớp với một bước có vai đó ở `from` hoặc `to`. Ví dụ: node gửi Handover Required là `source_enb`. Sau khi gán, mọi bước dùng vai đó phải khớp đúng node đó. Nếu hai bước cho hai node khác nhau cho cùng một vai, bước sau là NO_PACKET với lý do `role_conflict:<lifeline>`, và Trace Custodian gán tay. Có một ngoại lệ: hai node cùng loại, không có giao diện chung tới node khác, là hai phần của một chức năng, là control plane và user plane. Một vai khi đó nhận cả hai node.

**Pha 2, neo.** Mỗi message trong `message_keys` của instance mang `ref` của điều kiện signature mà nó khớp. Bước nào của scenario có `match` trùng loại message đó, và qua được step matcher, thì nhận message đó. Các điểm neo chia màn hình thành các đoạn.

**Pha 3, lấp.** Trong mỗi đoạn giữa hai điểm neo, thuật toán duyệt các bước theo thứ tự của scenario. Bước bắt buộc được xét trước bước tuỳ chọn. Khi request của một response đã được gán, response đó được gán cho bước response đầu tiên sau bước của request, trên cùng màn hình. Thời gian không được xét. Với mỗi bước còn lại, thuật toán tìm message khớp trong khoảng thời gian của đoạn, theo ba quy tắc:

- Nếu có đúng một message khớp, gán.
- Nếu có nhiều message khớp và bước có `multi`, gán tất cả.
- Nếu có nhiều message khớp và bước không có `multi`, gán message sớm nhất chưa dùng, và ghi các message còn lại là lựa chọn thay thế.

Thứ tự giữa các bước được giữ một cách lỏng. Hai bước trên cùng một giao diện phải theo đúng thứ tự thời gian. Hai bước trên hai giao diện khác nhau được phép lệch nhau một khoảng nhỏ, bằng sai số đồng hồ còn lại giữa hai điểm bắt, theo giả định AS-08. Một response chỉ giới hạn các bước sau nó bằng thời điểm của request. Vì vậy một response đến muộn không làm mất message của bước kế tiếp. Điều này theo ADR-PSIM-094.

**Pha 4, vị trí.** Đây là trường hợp đã nêu dưới Bảng B5-4 và ở mục C.3.10. Một bước NAS còn trống được gán cho một bản ghi `nas.ciphered` khi bản ghi đó đúng chiều, nằm giữa hai bước đã gán ở trước và sau, và chưa được dùng. Khi số bước NAS còn trống trong một đoạn bằng số bản ghi `nas.ciphered` trong đoạn, việc gán là một-một theo thứ tự. Khi hai số khác nhau, không bước nào trong đoạn được gán theo vị trí; chúng ở lại cho con người. Pha này lặp lại tới khi không có kết quả mới, và một bước vừa được gán cũng là điểm biên. Một response đến sau một bước kế tiếp của diagram không là điểm biên. Khi hai đoạn cùng nhận một bản ghi, không đoạn nào được gán. Bước NAS còn trống trong một đoạn có bản ghi `nas.ciphered` nhận mã `ciphered_not_assigned` của Bảng E4-6; các bản ghi đó nằm ở `alternatives`.

**Pha 5, khoảng thời gian.** Một bước SBI còn trống nhận trạng thái CIPHERED khi có lưu lượng TLS không giải mã được giữa đúng hai node của bước, trong khoảng thời gian của instance, theo Hình C3-5. Khoảng này là từ `t_start` tới `t_end`, không có lề.

**Pha 6.** Mọi bước bind được còn lại nhận trạng thái NO_PACKET. Lý do được ghi kèm, lấy từ `coverage` của instance và từ `observable` của bước: giao diện không có trong trace, giao diện vô tuyến, hoặc không tìm thấy message.

**Phạm vi của R0.** Theo ADR-PSIM-014, điểm U-4, R0 có pha 0, 1, 2, 3 và 6. Pha 4 và pha 5 có từ R1. Mỗi lifeline được coi là một vai. Khoảng lệch cho phép giữa hai giao diện khác nhau là 10 ms. Lý do của NO_PACKET dùng mã của Bảng E4-6. Giá trị 1 giây và 10 ms là giá trị khởi đầu, và được xem lại khi có số đo ở R1.

Mỗi Binding ghi cách nó được tạo. Bảng C8-2 nêu các giá trị của `method` và độ tin cậy khởi đầu. Cách đọc: độ tin cậy là đề xuất, dùng để sắp xếp việc review.

**Bảng C8-2 – Giá trị của method và độ tin cậy của binding**

| `method` | Tạo bởi | Độ tin cậy | Reviewer phải xem |
|---|---|---|---|
| `anchor` | Pha 2 | 1,0 | Xem lướt |
| `typed` | Pha 3, đúng một message khớp | 0,9 | Xem lướt |
| `typed_first` | Pha 3, chọn message sớm nhất trong nhiều message | 0,6 | Xem từng binding |
| `typed_weak` | Pha 3, loại message khớp nhưng `where` không đạt | 0,5 | Xem từng binding |
| `positional` | Pha 4 | 0,4 | Xác nhận từng binding |
| `window` | Pha 5 | 0,2 | Xác nhận từng binding |
| `manual` | Trace Custodian, theo mục C.8.4 | Do người đặt | Xác nhận từng binding |

Theo Bảng C8-2, bốn dòng cuối là các binding mà máy không chắc. Studio gom chúng lên đầu danh sách việc của Reviewer.

Thuật toán xác định, như mọi stage khác: cùng đầu vào cho cùng tập Binding. Chi phí nhỏ, vì một instance chỉ có vài chục tới vài trăm message.

### C.8.3 Bốn trạng thái và quy tắc hiển thị

Anh đã chốt bốn trạng thái ở Q5 và X-2. Bảng B5-4 định nghĩa điều kiện của chúng. Mục này nêu ý nghĩa của từng trạng thái đối với người xem, tức hợp đồng mà giao diện phải giữ.

Bảng C8-3 nêu hợp đồng đó. Cách đọc: cột "Popup" là điều xảy ra khi người xem bấm vào bước; chi tiết giao diện nằm ở mục E.3.4 và chương E.4.

**Bảng C8-3 – Ý nghĩa và hiển thị của bốn trạng thái**

| Trạng thái | Ý nghĩa với người xem | Mũi tên | Popup |
|---|---|---|---|
| BOUND | Có đúng một message là bằng chứng, và đọc được | Nét liền, có dấu "có gói" | Ba tab đầy đủ |
| BOUND_MULTI | Có từ hai message đọc được trở lên | Nét liền, có số đếm | Ba tab; thêm bộ chọn message, theo mục E.4.7 |
| CIPHERED | Có gói, nhưng nội dung không đọc được | Nét liền, có biểu tượng khoá | Phần đọc được theo Bảng C3-13; lý do; tab Hex; tab Spec đầy đủ |
| NO_PACKET | Trace không có gói cho bước này | Nét đứt hoặc mờ | Dòng "No packet" kèm lý do; tab Spec đầy đủ |

Theo Bảng C8-3, tab Spec luôn có, ở cả bốn trạng thái. Nó đến từ nội dung, không từ trace. Một màn hình không có trace nào vẫn dạy được cấu trúc của mọi message.

Ba quy tắc bổ sung:

- **Bước không bind được.** Step loại `action`, `timer`, `state`, `note` và `tunnel` không có trạng thái binding. Chúng được vẽ như nhau dù có trace hay không.
- **Chất lượng giải mã.** Cờ `decode_quality` độc lập với trạng thái. Một bước BOUND với `partial` có thêm một dấu cảnh báo; popup nêu phần nào không đọc được.
- **Không có trace.** Một biến thể chưa có Evidence Pack nào được xuất bản vẫn xem được. Mọi bước bind được ở trạng thái NO_PACKET, với lý do "chưa có bằng chứng được xuất bản". Đây là trạng thái của phần lớn biến thể trong thời gian đầu.

Mỗi màn hình hiện một dòng tóm tắt: số bước ở từng trạng thái. Dòng này cho người xem biết ngay bằng chứng của màn hình đầy tới đâu, trước khi bấm vào bước nào.

Có một ràng buộc về sự trung thực mà giao diện phải giữ: trạng thái hiển thị phải đúng là trạng thái trong Evidence Pack. Giao diện không được tô một bước CIPHERED thành BOUND để màn hình trông đầy hơn. Nguyên tắc N2, bằng chứng không bị tô vẽ, áp dụng ở đây.

### C.8.4 Ghi đè thủ công và file chú thích

Thuật toán không đúng trong mọi trường hợp, và có những điều chỉ con người biết. Mục này nêu hai công cụ của Trace Custodian: ghi đè binding, và chú thích.

**Ghi đè.** Binding editor của Studio, ở mục E.5.4, cho phép năm thao tác. Bảng C8-4 liệt kê chúng. Cách đọc: mỗi thao tác tạo hoặc sửa một Binding với `method` là `manual`.

**Bảng C8-4 – Thao tác ghi đè binding**

| Thao tác | Dùng khi | Kết quả |
|---|---|---|
| Gán message cho bước | Thuật toán bỏ sót, hoặc chọn sai trong nhiều ứng viên | Bước nhận message đó |
| Bỏ gán | Message được gán không phải của bước này | Bước về NO_PACKET, hoặc chờ gán khác |
| Thêm message vào bước | Bước thật sự gồm nhiều message | Bước thành BOUND_MULTI |
| Chọn message chính | Bước BOUND_MULTI cần một message hiện mặc định | Thứ tự trong `message_keys` đổi |
| Gán node cho vai | Pha 1 mâu thuẫn hoặc sai | Mọi bước dùng vai đó được khớp lại |

Theo Bảng C8-4, ghi đè không sửa Message Index và không sửa scenario. Nó chỉ sửa Binding. Mỗi thao tác ghi tên người làm và thời điểm, và sinh một audit event.

Sau một thao tác ghi đè, thuật toán chạy lại cho các bước chưa bị ghi đè, với binding thủ công được coi như điểm neo. Một lần sửa đúng chỗ thường làm nhiều bước xung quanh tự vào đúng vị trí.

Trace Custodian không sửa được hai thứ: trạng thái `cipher_state` của một message, và nội dung của message detail. Hai thứ đó là sự kiện của trace.

**Chú thích.** Một Evidence Pack có thể mang chú thích riêng cho trace đó. Ý tưởng này đến từ file chú thích mà VisualEther đặt cạnh trace, đã phân tích ở RTA-PSIM-001. Chú thích của pack khác với lời giải thích trong scenario: scenario giải thích procedure nói chung, còn chú thích nói về lần chạy cụ thể này.

Chú thích nằm trong file `annotations.md` của pack. Mỗi chú thích gắn với một bước, một message, hoặc cả pack. Ví dụ:

```markdown
---
target: step:4g/3a/main/s2
origin: human
author: custodian01
---
Trong trace này, eNB gửi cause `user-inactivity` sau đúng 10 giây không có lưu lượng.
Giá trị 10 giây là cấu hình của eNB trong lab.

---
target: message:1532.0
origin: ai_draft
status: pending
---
TEID trong message này khác với TEID ở bước s3. Cần kiểm tra lại.
```

Trường `origin` phân biệt chú thích do người viết và bản nháp do AI đề xuất qua MCP server, theo mục E.7.5. Một chú thích có `origin` là `ai_draft` luôn bắt đầu với `status` là `pending`. Nó không được xuất bản cho tới khi một người đọc, sửa nếu cần, và chấp nhận. Khi đó `origin` vẫn giữ là `ai_draft`, và tên người chấp nhận được ghi thêm; nguồn gốc của một nhận định không bị xoá.

### C.8.5 Quy trình review và phê duyệt

Không Evidence Pack nào tới được Viewer mà chưa qua một người duyệt. Mục này nêu quy trình. Vòng đời của trạng thái duyệt đã có ở Hình B5-2: `draft`, `approved`, `published`, `superseded`.

Hình C8-2 vẽ quy trình giữa các vai. Cách đọc: thời gian đi từ trên xuống.

**Hình C8-2 – Quy trình review và phê duyệt một Evidence Pack**

```mermaid
sequenceDiagram
  participant TC as Trace Custodian
  participant ST as Studio
  participant RV as Reviewer
  participant PB as Publication
  TC->>ST: chọn instance, chạy bind
  ST-->>TC: binding ở trạng thái draft
  TC->>ST: ghi đè, viết chú thích
  TC->>ST: gửi review
  ST->>RV: danh sách việc, binding yếu ở trên cùng
  RV->>ST: xem từng binding, mở popup
  alt Chưa đạt
    RV->>ST: trả lại, kèm nhận xét
    ST-->>TC: binding về draft
  else Đạt
    RV->>ST: phê duyệt
    ST->>PB: chạy Detail pass, áp privacy profile, đóng pack
    PB-->>ST: pack ở trạng thái approved
    RV->>PB: xuất bản
    PB-->>ST: pack ở trạng thái published
  end
```

Theo Hình C8-2, có hai vai và hai quyết định. Trace Custodian quyết định gửi. Người gửi là người chuẩn bị. Khi bộ binding đang chờ duyệt, S7 không ghi lại nó. Reviewer quyết định duyệt và xuất bản. Hai vai có thể do cùng một người giữ, theo quy tắc 1. Bốn quy tắc giữ cho quy trình có nghĩa:

1. **Một admin duyệt.** **Anh đã chốt** ở quyết định D-5: chỉ một admin duyệt nội dung 3GPP và duyệt pack. Vai Reviewer vì vậy thuộc về đúng một tài khoản, là tài khoản Admin; mục G.1.2 nêu cách giữ luật này. Admin được duyệt cả pack do chính mình chuẩn bị. Khi hai danh tính trùng nhau, audit event ghi `self_approved: true`. Hai danh tính trùng khi mã người trùng, hoặc khi tên đăng nhập trùng. Dấu này có để về sau biết pack nào chỉ có một người xem. Luật "hai người khác nhau" của bản 0.1 còn trong mã dưới dạng công tắc `PSIM_FOUR_EYES`, mặc định tắt.
2. **Duyệt theo từng binding với căn cứ yếu.** Reviewer phải xác nhận riêng từng binding có `method` thuộc bốn dòng cuối của Bảng C8-2. Binding có mâu thuẫn về vai cũng phải được xác nhận riêng. Các binding còn lại được duyệt cả nhóm.
3. **Duyệt là duyệt một bản cụ thể.** Phê duyệt gắn với một `content_rev` của scenario và một `instance_id`. Mã sau dẫn tới đúng một lần phát hiện và một Decode Manifest. Khi một trong hai đổi, phê duyệt không tự chuyển sang bản mới; mục C.8.7 nêu chi tiết.
4. **Mọi quyết định có dấu vết.** Gửi, trả lại, duyệt và xuất bản đều sinh audit event, với tên người, thời điểm và mã pack.

Trả lại đòi một nhận xét. Pack đã duyệt mà chưa xuất bản cũng trả lại được; pack đó thành `withdrawn`.

Bảng C8-5 là danh sách kiểm của Reviewer. Cách đọc: Studio hiện danh sách này, và Reviewer đánh dấu từng dòng trước khi nút phê duyệt bật.

**Bảng C8-5 – Danh sách kiểm của Reviewer**

| # | Câu hỏi | Nơi xem |
|---|---|---|
| 1 | Instance có đúng là biến thể này không? Các biến thể thay thế có điểm gần bằng không? | Trường `alternatives` của instance |
| 2 | Mỗi binding có căn cứ yếu đã được mở và xác nhận chưa? | Danh sách việc |
| 3 | Vai đã được gán đúng node chưa? | Bảng vai của màn hình |
| 4 | Các bước NO_PACKET có lý do hợp lý không? | Dòng tóm tắt và `coverage` |
| 5 | Nguồn của thuật toán NAS có phải là `inferred` không? Nếu có, kết quả giải mã có đáng tin không? | Decode Report |
| 6 | Chú thích có đúng với trace không? Bản nháp của AI đã được người xem chưa? | `annotations.md` |
| 7 | Privacy profile có đúng với loại trace và người xem dự kiến không? | Cấu hình của pack |
| 8 | Outcome và các sai lệch do deviation engine báo có hợp lý không? | Deviation Report |

Theo Bảng C8-5, dòng 7 là điểm kiểm về riêng tư. Anh đã duyệt X-1: mặc định là `pseudonymized`, và `raw` chỉ dành cho vai được phép. Reviewer là người cuối cùng thấy lựa chọn đó trước khi pack rời Evidence Store.

### C.8.6 Cấu trúc Evidence Pack và xuất bản

Evidence Pack là sản phẩm cuối của evidence plane: một thư mục tự đủ, chứa mọi thứ mà giao diện cần để hiện bằng chứng của một instance cho một biến thể. Mục này nêu nội dung của nó và cách nó được đóng.

Bảng C8-6 liệt kê các file, theo cây ở mục B.5.5. Cách đọc: cột "Sinh bởi" cho biết stage hoặc người tạo ra file.

**Bảng C8-6 – Các file của một Evidence Pack**

| File | Nội dung | Sinh bởi |
|---|---|---|
| `pack.json` | Mã pack; biến thể; instance; outcome; `content_rev`; `manifest_id`; `privacy_profile`; người chuẩn bị và người duyệt; số bước theo trạng thái; hash của mọi file khác | S9 |
| `bindings.json` | Một mục cho mỗi bước bind được: trạng thái, `message_keys`, `method`, `decode_quality`, lý do của NO_PACKET hoặc CIPHERED; bảng gán vai | S7 và ghi đè |
| `messages/<frame>.<sub>.json` | Message detail của từng message được bind: thông tin frame, cây IE, byte, các data source | S8 |
| `deviation.json` | Deviation Report của instance | Deviation engine |
| `annotations.md` | Chú thích đã được chấp nhận | Trace Custodian |

Theo Bảng C8-6, pack không chứa trace và không chứa key. Nó chứa các message đã được bind và message bao ngoài của chúng, không hơn. Một người có pack không dựng lại được phần còn lại của trace.

Việc đóng pack gồm năm bước, theo thứ tự cố định:

1. **Chốt binding.** Tập Binding đã duyệt được ghi thành `bindings.json`.
2. **Detail pass.** Stage S8 lấy message detail cho mọi message key trong `bindings.json`, theo mục C.4.4, và cho các message bao ngoài của chúng, theo `parent_frame` và `parent_sub`. Popup cần các message bao ngoài để hiện một message NAS trong message S1AP hoặc NGAP chứa nó.
3. **Áp privacy profile.** Với `pseudonymized`, định danh thuê bao trong cây IE, trong byte và trong chú thích được thay thế, theo chương C.9. Bước này chạy trước khi bất cứ thứ gì rời Evidence Store.
4. **Tính hash.** Mỗi file được tính SHA-256; danh sách hash nằm trong `pack.json`.
5. **Đặt mã.** Pack nhận mã dạng `ep-<trace12>-<n>`, theo Bảng B5-3, và trạng thái `approved`.

Sau bước 5, thư mục của pack không bao giờ được sửa. Một thay đổi bất kỳ tạo ra pack mới với mã mới.

**Xuất bản.** Xuất bản là chép pack vào thư mục publish và cập nhật một file chỉ mục. File chỉ mục nối mỗi biến thể với các pack đã xuất bản của nó. Một biến thể có thể có nhiều pack: từ nhiều trace, hoặc với các outcome khác nhau. Một pack trong số đó được đánh dấu là mặc định; màn hình Scenario hiện pack mặc định, và người xem chọn được pack khác. Pack mới thành mặc định khi biến thể chưa có pack, khi nó thay chính pack mặc định, hoặc khi nó là `success` và pack mặc định thì không. Trường hợp khác cần người duyệt yêu cầu. Bố cục của thư mục publish nằm ở mục B.7.4. Pack bị từ chối khi một pack khác của cùng lần chạy đã được xuất bản sau lúc nó được duyệt. Pack `raw` không được xuất bản, và không thay thế pack nào.

**Xuất bản bằng CLI.** Trước khi có Studio, hai lệnh `psim review` và `psim publish` làm việc này, theo ADR-PSIM-014, điểm U-6, và ADR-PSIM-062. Bốn luật đi kèm:

- `psim review submit`, `return` và `approve` làm quy trình của mục C.8.5. `psim publish` chỉ nhận một pack đã duyệt. Khi duyệt, mỗi binding ở bốn dòng yếu của Bảng C8-2, và binding `typed_first`, phải được nêu tên để xác nhận. Bước có mâu thuẫn về vai cũng phải được nêu tên.
- `submit` và `approve` từ chối bản build có đuôi `-dirty`, vì nội dung của nó còn đổi được.
- `psim publish` ghi file của pack trước, rồi `index.json`, rồi `current.json`. Một lần chạy bị dừng thì chạy lại cùng lệnh để đi tiếp.
- `pack.json` giữ trạng thái `approved` của lúc đóng pack. Trạng thái hiện tại nằm ở catalog và ở `index.json`.

Bốn luật này giữ cho link không bao giờ trỏ tới một pack chưa đủ file.

Cách tổ chức này phục vụ X-9. Kết cục lỗi của một biến thể là một pack khác của cùng biến thể đó, với outcome là `failure` hoặc `timeout`. Người xem chuyển giữa "luồng thành công" và "bị từ chối với cause 15" bằng cách chọn pack.

Gỡ một pack khỏi xuất bản là xoá nó khỏi chỉ mục và khỏi thư mục publish. Hai con trỏ được ghi trước khi file bị xoá. Bản trong Evidence Store được giữ, với trạng thái `withdrawn`, cho tới khi trace bị xoá theo Hình C1-2. Pack cũ mà nó đã thay trở lại `published`. Bộ binding của pack đã gỡ có thể được gửi duyệt lại. Lần duyệt mới tạo một pack có số mới. Lệnh gỡ đòi một lý do, và lý do đi vào audit.

### C.8.7 Binding lại khi scenario hoặc trace thay đổi

Nội dung và bằng chứng đều thay đổi theo thời gian. Content Author sửa một bước. Trace được giải mã lại với key mới. Mục này nêu điều gì xảy ra với các binding và pack đã có.

Nguyên tắc: pack đã xuất bản không bị sửa, và phê duyệt không tự lan sang bản mới. Thay đổi tạo ra một pack mới ở trạng thái `draft`, kế thừa những gì còn đúng. Bảng C8-7 nêu các loại thay đổi. Cách đọc: cột "Kế thừa" cho biết binding nào được mang sang mà không cần xem lại.

**Bảng C8-7 – Loại thay đổi và cách bind lại**

| Thay đổi | Phát hiện bằng | Kế thừa | Cần review |
|---|---|---|---|
| Sửa lời văn của scenario: `label`, `why`, `text` | `content_rev` đổi; phần `match` của mọi bước giữ nguyên | Mọi binding | Duyệt nhanh, một thao tác |
| Thêm một bước | Step id mới | Mọi binding cũ | Bước mới, và các bước kề nó |
| Sửa `match` của một bước | Hash của `match` đổi | Binding của các bước khác | Bước đó |
| Xoá một bước | Step id biến mất | Binding của các bước khác | Không; binding của bước bị xoá bị bỏ |
| Sửa signature | `detection_rev` đổi | Mọi binding, nếu instance mới có cùng họ, cùng message đầu và cùng message cuối | Xác nhận lại biến thể |
| Sửa luật liên kết, hoặc nối và tách UE bằng tay | `correlation_rev` đổi; Detect chạy lại | Như dòng trên | Xác nhận lại biến thể, và các binding có message vừa đổi UE |
| Giải mã lại trace: key mới hoặc bản pin mới | `manifest_id` đổi | Binding mà message vẫn đối chiếu được, xem dưới | Binding của message đổi trạng thái hoặc không đối chiếu được |
| Sửa adapter hoặc Topology Map | `adapter_rev` hoặc `topology_rev` đổi, nên `manifest_id` đổi; Message Index sinh lại | Như dòng trên | Như dòng trên |

Theo Bảng C8-7, mọi thay đổi ở nửa bằng chứng đều hiện ra bằng một mã mới, và mã mới dẫn tới instance mới. Binding cũ không bao giờ tự đổi nghĩa: việc mang nó sang instance mới là một bước tường minh, có đối chiếu.

Quy tắc về step id ở Bảng D1-8 là điều làm cho việc kế thừa an toàn. Vì một id còn tồn tại thì giữ nguyên nghĩa, binding của id đó được mang sang mà không sợ gắn nhầm.

**Đối chiếu message giữa hai Decode Manifest.** Message key gồm số frame và chỉ số con. Số frame không đổi khi giải mã lại, vì trace đã gộp không đổi. Chỉ số con có thể đổi, như mục C.4.5 đã nêu. Vì vậy binding cũ không được mang sang bằng message key một cách máy móc. Hai message được coi là một khi chúng có cùng số frame, cùng giao thức, cùng loại message và cùng vị trí byte trong frame. Khi đối chiếu được, binding trỏ sang message key mới. Khi không, binding bị đánh dấu là cần xem lại.

Giải mã lại với key mới là trường hợp đáng mong đợi nhất. Hình C8-3 vẽ điều xảy ra với một bước đang ở trạng thái CIPHERED. Cách đọc: đi từ trái sang phải.

**Hình C8-3 – Một bước CIPHERED sau khi trace được giải mã lại với key mới**

```mermaid
flowchart LR
  A["Pack cũ: bước ở trạng thái CIPHERED<br/>method positional"]
  B["Giải mã lại: message tại vị trí đó nay đọc được"]
  C{"Loại message khớp với match của bước?"}
  D["Pack mới: bước ở trạng thái BOUND<br/>method typed, cần review"]
  E["Pack mới: bước cần xem lại<br/>việc gán theo vị trí đã sai"]
  A --> B
  B --> C
  C -->|"Có"| D
  C -->|"Không"| E
```

Theo Hình C8-3, giải mã lại cũng là một phép thử cho việc gán theo vị trí. Nếu message hoá ra không phải loại mà bước mong đợi, hệ thống nói rõ điều đó thay vì giữ binding cũ. Số lần việc gán theo vị trí được xác nhận hoặc bị bác là một số đo chất lượng, ở mục G.3.3.

**Pack cũ.** Khi pack mới được xuất bản, pack cũ chuyển sang `superseded`. Deep link trỏ tới pack cũ vẫn mở được, kèm một dòng báo có bản mới, cho tới khi pack cũ bị gỡ. Mục B.7.5 nêu hành vi của deep link.

Stage Bind chạy lại tự động khi một trong các thay đổi ở Bảng C8-7 xảy ra với một pack đã xuất bản. Nó không tự xuất bản kết quả. Nó tạo bản `draft` và báo cho Trace Custodian. Studio có một danh sách "pack cần xem lại", sắp theo số bước bị ảnh hưởng.

Tóm lại, binding nối bước với message qua sáu pha, đi từ căn cứ mạnh tới căn cứ yếu, và ghi lại căn cứ của từng liên kết. Con người ghi đè, chú thích và duyệt. Kết quả được đóng thành Evidence Pack bất biến; thay đổi sinh ra pack mới và kế thừa phần còn đúng. Chương B.7 tiếp theo, theo thứ tự tạo, định nghĩa các hợp đồng API đưa Scenario Pack và Evidence Pack tới giao diện.
