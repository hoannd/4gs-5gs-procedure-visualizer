# Giải pháp kiến trúc chi tiết — Phát hiện procedure và biến thể

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Phát hiện procedure và biến thể |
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
| Part | 17 of 50 |
| Sections In This Part | §C.7.1 đến §C.7.9 |
| Depends On | C06, A05 |
| Creation Order | 17 of 50 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của part | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Đầu ra theo `detection_rev`; một cú pháp cho `start`, `end` và `sequence`; đổi ví dụ dùng message ngoài sổ tên | D-2: K-01, K-02, K-05 | — |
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
| 1.15 | 2026-12-28 | Author Agent (Claude) | Mục C.7.2: `exclude` nhìn lùi một `window`; signature có phần chưa hỗ trợ thì dừng | ADR-PSIM-014 | Platform Architect (Hoan) |
| 1.16 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-015 | Platform Architect (Hoan) |
| 1.17 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.18 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Cổng G0 | Platform Architect (Hoan) |
| 1.19 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | K-07, K-09, K-10 | Platform Architect (Hoan) |
| 1.20 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-016, 017, 019, 020, 024, 025 | Platform Architect (Hoan) |
| 1.21 | 2026-12-30 | Author Agent (Claude) | `ue_state_after`, luật mở ứng viên, bốn luật cho signature ghép | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | Message tới sau `end`; cách tính điểm tin cậy; `hidden_messages`; hai kiểu đầu vào và xếp hạng instance | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Mục C.7.3: instance thủ công | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | Đề xuất khi 10a và 2b hoà điểm; độ đủ của instance con; tên họ `Registration update` ở Bảng C7-3 | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Bỏ ví dụ 11a của 5GS ở Bảng C7-4 | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Bảng C7-3: điều kiện mới của 1d | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## C.7 Phát hiện procedure và biến thể

Chương này mô tả stage S6, Detect. Stage này đọc UE Timeline và trả lời hai câu hỏi: ở đâu trong timeline có một lần chạy của một procedure, và lần chạy đó là biến thể nào trong 53 biến thể. Mỗi câu trả lời là một Procedure Instance.

Chương thực thi quyết định AD-08: việc nhận diện dựa trên signature khai báo, và con người duyệt kết quả. Hệ thống đề xuất; nó không tự xuất bản. Chương cũng thực thi đề xuất đã duyệt từ RTA-PSIM-001: mỗi instance mang một outcome có dạng `category::reason`. Anh đã duyệt X-9: các kết cục lỗi trong phạm vi là reject và timeout của các procedure trong 11 case.

Chương có chín mục. Bốn mục đầu nêu ngôn ngữ signature và bộ máy so khớp. Ba mục giữa nêu điểm tin cậy, hai kiểu đầu vào và đầu ra. Hai mục cuối nêu outcome và failure signature.

Về phương pháp: chương này là thiết kế. Các signature và discriminator dựa trên hiểu biết của tôi về TS 23.401 và TS 23.502, và trên các giá trị field đã **Đã kiểm** bằng `tshark -G values` trên bản 4.2.2. Chưa signature nào được chạy trên trace. Phụ lục Z.3 liệt kê signature của cả 53 biến thể; mục G.3.3 nêu cách đo độ chính xác.

### C.7.1 Ngôn ngữ signature

Một signature mô tả hình dạng của một procedure trong trace: nó bắt đầu bằng message nào, phải có những message nào, và kết thúc ra sao. Signature là file YAML ở `content/signatures/`, do Content Author viết. Lược đồ của file nằm ở mục Z.2.9.

Signature khác với scenario ở mục đích. Scenario mô tả mọi bước, để người xem hiểu. Signature chỉ chứa các message đủ để nhận ra procedure, càng ít càng tốt. Một signature ngắn thì bền hơn trước khác biệt giữa các mạng.

Signature được tổ chức theo họ procedure. Một họ gom các biến thể có cùng điểm bắt đầu, ví dụ họ `s1-release` gồm 3a và 3b. Bộ máy so khớp tìm instance của họ trước, rồi mới phân loại biến thể. Ví dụ dưới đây là họ `s1-release` của 4G.

```yaml
family: 4g/s1-release
start:
  any:
    - {ref: rel_req, msg_type: s1ap.UEContextReleaseRequest}
    - {ref: rab_req, msg_type: gtpv2.ReleaseAccessBearersRequest}
    - {ref: rel_cmd, msg_type: s1ap.UEContextReleaseCommand}
required:
  - {ref: rel_cmd, msg_type: s1ap.UEContextReleaseCommand}
expected:
  - {ref: rab_req, msg_type: gtpv2.ReleaseAccessBearersRequest,  interface: S11}
  - {ref: rab_rsp, msg_type: gtpv2.ReleaseAccessBearersResponse, interface: S11, after: rab_req}
end:
  any:
    - {ref: rel_cpl, msg_type: s1ap.UEContextReleaseComplete, after: rel_cmd}
exclude:
  - {msg_type: nas-eps.DetachRequest}        # khi có, đây là họ detach
  - {msg_type: s1ap.HandoverNotify}          # khi có, đây là giải phóng phía nguồn của handover
window: 10s
variants:
  - variant: 4g/3a
    signature: 4g/3a
    when:
      - {present: rel_req, weight: 3}
      - {on: rel_req, where: {cause: "radioNetwork:user-inactivity"}, weight: 2}
  - variant: 4g/3b
    signature: 4g/3b
    when:
      - {absent: rel_req, weight: 3}
failures: [4g/s1-release/timeout]
```

Bảng C7-1 nêu các phần của một signature. Cách đọc: cột "Vai trò khi so khớp" cho biết bộ máy dùng phần đó thế nào.

**Bảng C7-1 – Các phần của một signature**

| Phần | Ý nghĩa | Vai trò khi so khớp |
|---|---|---|
| `family` | Tên họ procedure | Các instance của cùng họ không chồng nhau trên cùng một UE |
| `start` | Message mở đầu; một danh sách lựa chọn dưới khoá `any`, kể cả khi chỉ có một | Mở một ứng viên |
| `required` | Message phải có | Thiếu thì instance không hoàn chỉnh |
| `expected` | Message nên có, trên một giao diện được nêu | Chỉ tính khi trace của UE có giao diện đó |
| `end` | Message kết thúc; một danh sách lựa chọn dưới khoá `any`, như `start` | Đóng ứng viên |
| `exclude` | Message cho thấy đây là họ khác | Huỷ ứng viên hoặc chuyển cho họ khác |
| `window` | Khoảng thời gian tối đa từ đầu tới cuối | Đóng ứng viên khi quá hạn |
| `variants` | Danh sách biến thể và các discriminator | Phân loại sau khi đóng |
| `failures` | Các failure signature áp dụng | Xác định outcome, ở mục C.7.9 |
| `ue_state_after` | Trạng thái của UE sau khi instance kết thúc với `success` | Cho bộ theo dõi trạng thái ở mục C.7.3; signature ghép không có trường này |

Theo Bảng C7-1, có hai kiểu danh sách. `start` và `end` là danh sách lựa chọn: một mục khớp là đủ, nên chúng luôn viết dưới khoá `any`. `required`, `expected` và `exclude` là danh sách thường: mỗi mục được xét riêng. Bản 0.1 viết `start` theo hai cách; bản 0.2 chỉ giữ cách này, và lược đồ từ chối cách kia.

Cũng theo Bảng C7-1, có sự phân biệt giữa `required` và `expected`. Message `required` nằm trên giao diện mà procedure không thể thiếu. Message `expected` nằm trên giao diện có thể không được bắt. Sự phân biệt này cho phép cùng một signature dùng được với trace chỉ có S1-MME và với trace có đủ mọi giao diện.

Mỗi điều kiện về message dùng cùng cú pháp với trường `match` của scenario, ở Bảng D1-4: `msg_type` và `where`. Signature thêm ba từ khoá về thứ tự và sự có mặt: `after`, `present` và `absent`. Một nhóm từ khoá ít dùng hơn diễn đạt ngữ cảnh, ví dụ trạng thái của UE hoặc "trong 10 giây trước"; Bảng Z2-6 liệt kê chúng. Signature không bao giờ dùng tên field của Wireshark; nó chỉ dùng các trường của Message Record.

### C.7.2 Bộ máy so khớp

Mục này nêu cách bộ máy áp signature lên timeline. Bộ máy đơn giản có chủ ý: nó là một tập máy trạng thái nhỏ, chạy một lượt qua timeline của từng UE.

Hình C7-1 vẽ vòng đời của một ứng viên. Cách đọc: mỗi trạng thái cuối, ở bên phải, cho một category của outcome ở mục C.7.8.

**Hình C7-1 – Vòng đời của một ứng viên trong bộ máy so khớp**

```mermaid
stateDiagram-v2
  state "Mở" as O
  state "Đang khớp" as M
  state "Đóng: tới end" as C
  state "Đóng: failure signature khớp" as F
  state "Đóng: quá window" as T
  state "Đóng: hết trace" as I
  state "Huỷ: exclude khớp" as X
  state "Bị thay: start mới của cùng họ" as S
  [*] --> O : message khớp start
  O --> M : message khớp required hoặc expected
  M --> M : message khớp tiếp
  O --> C : message khớp end
  M --> C : message khớp end
  O --> F : message khớp failure
  M --> F : message khớp failure
  O --> T : quá window
  M --> T : quá window
  M --> I : hết timeline
  O --> X : message khớp exclude
  M --> X : message khớp exclude
  M --> S : start mới
  C --> [*]
  F --> [*]
  T --> [*]
  I --> [*]
  X --> [*]
  S --> [*]
```

Theo Hình C7-1, một ứng viên luôn kết thúc, và lý do kết thúc được giữ lại. Ứng viên bị huỷ vì `exclude` không thành Procedure Instance. Mọi ứng viên khác thành một instance, kể cả khi không hoàn chỉnh.

Bộ máy xử lý timeline của một UE theo năm quy tắc:

1. **Duyệt theo thời gian.** Message được xét theo thứ tự `ts`, `frame`, `sub`. Bản ghi có `dup_of` bị bỏ qua.
2. **Mở theo `start`.** Signature được đánh chỉ mục theo loại message của `start`. Một message khớp `start` của một họ mở một ứng viên của họ đó, trừ khi họ đó đang có ứng viên mở mà message này khớp được. Khi họ có `last`, message `start` lặp lại nhập vào ứng viên đang mở.
3. **Tiêu thụ không độc quyền.** Một message có thể thuộc nhiều ứng viên của các họ khác nhau. Ví dụ, UE Context Release Command thuộc họ `s1-release`, và cũng là bước cuối của họ `detach`. Việc chọn giữa các họ diễn ra khi đóng, ở mục C.7.4.
4. **Bỏ qua message lạ.** Message không khớp điều kiện nào thì không ảnh hưởng tới ứng viên. Nó không làm hỏng việc so khớp. Deviation engine, ở chương C.11, mới là nơi xét các message nằm ngoài scenario.
5. **Thứ tự lỏng.** Chỉ các ràng buộc `after` được kiểm. Hai message không có ràng buộc với nhau được phép đến theo thứ tự bất kỳ. Lý do: thứ tự giữa hai giao diện phụ thuộc đồng hồ của hai điểm bắt, theo giả định AS-08.

Trong 1 giây sau `end`, message `expected` còn thiếu vẫn được nhận. `t_end` là thời điểm của `end`.

Hai luật thêm theo ADR-PSIM-014, điểm U-3:

- **`exclude` nhìn lùi.** Message của họ khác có thể tới trước message `start`. Vì vậy `exclude` được xét từ một `window` trước `start` cho tới message cuối của ứng viên.
- **Không bỏ qua phần lạ.** Khi signature có một phần mà bộ máy chưa hỗ trợ, stage dừng và nêu tên phần đó.

Hai luật này giữ cho một biến thể không bị chọn sai mà không ai biết.

Bộ máy xác định: cùng UE Timeline và cùng bộ signature cho cùng tập instance, với cùng mã. Số thứ tự được cấp theo `t_start`, rồi message key đầu tiên, rồi tên họ. Chi phí là tuyến tính theo số message, nhân với số ứng viên mở cùng lúc, là một số nhỏ.

**Khi message mở đầu bị mã hoá.** Phần lớn message mở đầu của NAS đọc được dù không có key, như mục C.3.1 đã nêu: Attach Request, Service Request, TAU Request, và phần rõ của Registration Request. Trường hợp còn lại là message do mạng khởi đầu sau khi có ngữ cảnh bảo mật, ví dụ Detach Request từ MME. Khi đó signature dùng một lựa chọn `start` khác, trên giao diện không bị mã hoá, ví dụ Delete Session Request trên S11. Nếu trace không có giao diện đó, procedure không được phát hiện tự động, và Trace Custodian tạo instance bằng tay trong Studio.

### C.7.3 Discriminator giữa các biến thể

Sau khi một ứng viên của một họ được đóng, bộ máy phải nói nó là biến thể nào. Mục này nêu cách phân loại, và các dấu hiệu chính cho 53 biến thể.

Mỗi biến thể trong `variants` có một danh sách điều kiện `when`, mỗi điều kiện có một trọng số. Bộ máy tính điểm của từng biến thể: tổng trọng số của điều kiện đúng, chia cho tổng trọng số của điều kiện xét được. Một điều kiện không xét được khi nó nói về giao diện mà trace không có, hoặc về message bị mã hoá. Biến thể có điểm cao nhất được chọn. Các biến thể còn lại, kèm điểm, được giữ trong trường `alternatives` của instance.

Bảng C7-2 nêu discriminator của 4G. Cách đọc: cột "Dấu hiệu" dùng tên trường của Message Record; phần trong ngoặc là field của Wireshark làm nguồn, đã có ở Phụ lục Z.1.

**Bảng C7-2 – Discriminator chính của các biến thể 4G**

| Họ | Biến thể | Dấu hiệu |
|---|---|---|
| Attach | 1a | Loại định danh trong Attach Request là IMSI (`nas-eps.emm.type_of_id` bằng 1) |
| Attach | 1c | Định danh là GUTI; có Identity Request; không có message nào trên S10 |
| Attach | 1d | Định danh là GUTI; không có Authentication Request; không có Update Location Request trên S6a |
| Attach | 11a | Định danh là GUTI; có Identification Request và Response thành công trên S10 |
| Attach | 11b | Có Identification Request trên S10 với kết quả lỗi, rồi Identity Request và Authentication Request |
| Detach | 2a | Detach Request theo chiều uplink |
| Detach | 2b, 10a | Detach Request theo chiều downlink; hai biến thể khác nhau ở trạng thái trước đó của UE và ở cause |
| Detach | 2c, 10b | Không có Detach Request; Delete Session Request khi UE đang ở ECM-IDLE |
| Detach | 2d | Cancel Location Request trên S6a đi trước, với Cancellation-Type là rút đăng ký |
| Detach | 10c | Một instance của họ `s1-release` với cause mất kết nối vô tuyến, rồi một implicit detach |
| S1 Release | 3a | Có UE Context Release Request từ eNB |
| S1 Release | 3b | Không có UE Context Release Request |
| Service Request | 4a | Không có Downlink Data Notification và Paging đi trước |
| Service Request | 4b | Có Downlink Data Notification trên S11 và Paging trên S1AP đi trước |
| TAU | 5a | Update type là periodic (`nas-eps.emm.update_type_value` bằng 3); Active Flag bằng 0; theo sau là S1 Release |
| TAU | 5b | Update type là periodic; Active Flag bằng 1 (`nas-eps.emm.active_flg`) |
| TAU | 9a | Update type là TA updating; UE ở ECM-IDLE trước đó; theo sau là S1 Release |
| TAU | 8a, 8b | Update type là TA updating; đi ngay sau một handover |
| Handover | 6a, 8a | Có Handover Required trên S1AP |
| Handover | 6b, 8b | Có Path Switch Request trên S1AP; có Handover Request trên X2 khi X2 được bắt |

Theo Bảng C7-2, có ba loại dấu hiệu. Loại thứ nhất là giá trị của một thuộc tính trong message mở đầu. Loại thứ hai là sự có mặt hoặc vắng mặt của một message. Loại thứ ba là ngữ cảnh: trạng thái của UE trước đó, hoặc procedure đi liền trước hay sau.

Loại thứ ba cần trạng thái của UE. Bộ máy theo dõi một trạng thái đơn giản cho mỗi UE trong lúc duyệt: đang có kết nối signalling hay không, và đã đăng ký hay chưa. Trạng thái này được suy ra từ chính các instance đã đóng. Khi trace bắt đầu giữa chừng, trạng thái đầu là chưa biết, và các điều kiện dựa trên nó là không xét được.

Một số cặp biến thể không phân biệt được bằng trace. 2b và 10a có cùng luồng; chúng khác nhau ở tình huống của story. Tương tự với 2c và 10b. Khi điểm của hai biến thể bằng nhau, instance được ghi với cả hai, và Trace Custodian chọn. Biến thể đứng trước trong file signature là đề xuất; 10a đứng trước 2b. Đây là hành vi đúng, không phải thiếu sót: bằng chứng thật sự dùng được cho cả hai biến thể.

Bảng C7-3 nêu discriminator của 5GS. Cách đọc: giống Bảng C7-2.

**Bảng C7-3 – Discriminator chính của các biến thể 5GS**

| Họ | Biến thể | Dấu hiệu |
|---|---|---|
| Registration | 1a | Loại đăng ký là initial (`nas-5gs.mm.5gs_reg_type` bằng 1); định danh là SUCI (`nas-5gs.mm.type_id` bằng 1) |
| Registration | 1c | Initial; định danh là 5G-GUTI; có Identity Request |
| Registration | 1d | Initial; định danh là 5G-GUTI; không có Authentication Request; không có UEContextTransfer |
| Registration | 11a | Initial; 5G-GUTI; có chuyển UE context giữa hai AMF thành công trên SBI |
| Registration | 11b | Chuyển UE context thất bại; rồi Identity Request và Authentication Request |
| Registration update | 5a | Loại đăng ký là periodic (bằng 3); không có Uplink data status; theo sau là AN Release |
| Registration update | 5b | Periodic; có Uplink data status |
| Registration update | 9a | Loại đăng ký là mobility (bằng 2); UE ở CM-IDLE trước đó; theo sau là AN Release |
| Registration update | 8a, 8b | Mobility; đi ngay sau một handover |
| PDU Session | 1b | PDU Session Establishment Request trong UL NAS Transport; request type là initial request |
| Deregistration | 2a | Deregistration Request do UE gửi (loại message 69) |
| Deregistration | 2b, 10a | Deregistration Request do mạng gửi (loại message 71) |
| Deregistration | 2c, 10b | Không có message NAS; AMF giải phóng SM context khi UE ở CM-IDLE |
| Deregistration | 2d | Thông báo huỷ đăng ký từ UDM tới AMF đi trước |
| AN Release | 3a | Có UE Context Release Request từ gNB |
| AN Release | 3b | Không có UE Context Release Request |
| Inactive | 3c | RRC Inactive Transition Report với `ngap.RRCState` là inactive; không có UE Context Release |
| Service Request | 4a | Không có N1N2 Message Transfer và Paging đi trước |
| Service Request | 4b | Có N1N2 Message Transfer và Paging trên NGAP đi trước |
| Resume | 4c | RRC Inactive Transition Report với trạng thái connected; hoặc Retrieve UE Context trên Xn rồi Path Switch Request; không có RAN Paging đi trước |
| Resume | 4d | Như 4c, có RAN Paging trên Xn đi trước |
| RNA Update | 7b | Retrieve UE Context trên Xn với cause là RNA update; UE trở lại inactive |
| Handover | 6a, 8a | Có Handover Required trên NGAP |
| Handover | 6b, 8b | Có Path Switch Request trên NGAP |

Theo Bảng C7-3, nhóm RRC_INACTIVE là nhóm khó nhất. Trạng thái này do RAN quản lý, và mạng lõi chỉ thấy nó qua vài message tuỳ chọn. Khi UE resume ở cùng gNB và mạng không bật báo cáo chuyển trạng thái, trace mạng lõi không có message nào. Bốn biến thể 3c, 4c, 4d và 7b vì vậy thường cần trace có Xn, hoặc được bind bằng tay. Mục A.5.6 đã ghi nhận giới hạn này trong ma trận nhu cầu trace.

Hai biến thể không có signature: 7a của 4G và 7a của 5GS. Cell reselection bên trong vùng đã đăng ký không tạo message nào tới mạng lõi. Màn hình của chúng chỉ có nội dung soạn sẵn; mọi bước có `observable: false`.

Người dùng thêm được một instance mà signature không tìm ra, theo mục E.5.3. Instance thủ công có họ `manual` và điểm 0, và không được dùng để nhận kiểu trace.

### C.7.4 Procedure lồng nhau và nối tiếp

Procedure trong thực tế không đứng riêng. Một Attach chứa xác thực và thiết lập bearer. Một số biến thể là hai procedure nối nhau. Mục này nêu ba quan hệ giữa các instance, và cách bộ máy xử lý.

Bảng C7-4 nêu ba quan hệ. Cách đọc: cột "Cách khai" là cú pháp trong file signature.

**Bảng C7-4 – Quan hệ giữa các Procedure Instance**

| Quan hệ | Ví dụ | Cách khai | Kết quả |
|---|---|---|---|
| Khối con | Xác thực và security mode bên trong Attach | Signature của họ lớn liệt kê message của khối con trong `expected` | Một instance; khối con không thành instance riêng |
| Nối tiếp thành biến thể ghép | 5a là TAU rồi S1 Release; 8a là handover rồi TAU | Một signature ghép, với `sequence` liệt kê các họ thành phần và khoảng cách tối đa giữa chúng | Một instance cha; mỗi thành phần là một instance con |
| Chồng lấn giữa các họ | UE Context Release Command vừa thuộc `s1-release`, vừa là bước cuối của `detach` | Phần `exclude` của họ nhỏ nêu message của họ lớn | Họ lớn giữ message; ứng viên của họ nhỏ bị huỷ |

Theo Bảng C7-4, quan hệ thứ hai tạo ra cây instance. Ví dụ dưới đây là signature ghép của 5a.

```yaml
family: 4g/periodic-tau-then-release
sequence:
  - {ref: tau, family: 4g/tau, where: {attrs.update_type: periodic, attrs.active_flag: "0"}}
  - {ref: rel, family: 4g/s1-release, within: 5s}
variants:
  - {variant: 4g/5a, signature: 4g/5a}
```

Bộ máy chạy hai lượt. Lượt đầu tìm instance của các họ đơn. Lượt thứ hai tìm các chuỗi instance khớp một signature ghép. Một instance con vẫn được giữ nguyên, với trường `parent` trỏ tới instance cha.

Ở lượt thứ hai, bộ máy chỉ xét instance gần nhất của họ đứng trước, không tìm lùi xa hơn. Bốn luật áp cho lượt này, theo ADR-PSIM-045:

- `where` và `ue_state` của một phần xét trên message mở đầu của phần đó.
- `within` đo từ message cuối của phần trước tới message đầu của phần sau. Mọi phần trừ phần đầu phải có `within`.
- Một instance có nhiều nhất một cha. Khi hai chuỗi muốn cùng một instance, chuỗi bắt đầu sớm hơn được chọn, rồi tới chuỗi dài hơn.
- Signature ghép không có `window`, `expected`, `exclude`, và `variants` không có `when`. S6 từ chối các phần này, để không phần nào bị bỏ qua mà không ai biết.

Cách này dẫn tới một câu hỏi: một S1 Release nằm sau một periodic TAU có phải là bằng chứng cho biến thể 3a không? Về mặt giao thức thì có. Hệ thống liệt kê instance đó ở cả hai nơi, và ghi rõ nó là con của một instance 5a. Trace Custodian quyết định dùng nó cho biến thể nào. Một instance có thể được đóng gói thành nhiều Evidence Pack, cho nhiều biến thể.

Hình C7-2 minh hoạ một đoạn timeline và các instance tìm được. Cách đọc: trục ngang là thời gian; mỗi thanh là một instance.

**Hình C7-2 – Instance lồng nhau và nối tiếp trên một đoạn timeline**

```mermaid
gantt
  dateFormat X
  axisFormat %s
  title Timeline của một UE, tính bằng giây
  section Instance ghép
  5a gồm TAU rồi S1 Release :a1, 100, 104
  8a gồm handover rồi TAU :a2, 300, 309
  section Instance đơn
  TAU periodic :b1, 100, 102
  S1 Release :b2, 102, 104
  S1 handover :b3, 300, 306
  TAU sau handover :b4, 306, 309
  Service Request :b5, 200, 201
```

Theo Hình C7-2, mỗi instance ghép phủ đúng các instance con của nó. Service Request ở giây 200 đứng riêng. Các instance của cùng một họ không bao giờ chồng nhau trên một UE; các instance của họ khác nhau có thể chồng, và khi đó quy tắc `exclude` quyết định.

### C.7.5 Điểm tin cậy và instance không hoàn chỉnh

Không phải instance nào cũng chắc như nhau. Mục này nêu cách tính điểm tin cậy, và cách hệ thống xử lý instance thiếu message.

Điểm tin cậy là một số từ 0 đến 1. Nó gồm bốn thành phần. Bảng C7-5 nêu chúng. Cách đọc: cột "Trọng số" là giá trị khởi đầu, sẽ được chỉnh theo kết quả đo ở R1.

**Bảng C7-5 – Thành phần của điểm tin cậy**

| Thành phần | Cách tính | Trọng số |
|---|---|---|
| Độ đủ | Số message `required` và `expected` đã khớp, chia cho số message đáng lẽ thấy được với các giao diện mà trace của UE có. Không tính message chỉ biến thể khác đòi, hoặc message mà biến thể được chọn không được có | 0,4 |
| Kết thúc | 1 khi tới `end` hoặc khi failure signature khớp; 0 trong các trường hợp khác | 0,2 |
| Phân loại | Điểm của biến thể được chọn, nhân với `min(1; 0,5 + khoảng cách tới biến thể thứ hai)` | 0,3 |
| Liên kết | Tỉ lệ message của instance có `strength` là `strong` trong UE Timeline | 0,1 |

Theo Bảng C7-5, độ đủ được tính so với cái có thể thấy, không so với cái lý tưởng. Một instance trong trace chỉ có S1-MME vẫn có thể đạt điểm cao, nếu mọi message S1AP và NAS của nó có mặt. Số message mà trace không thể có được ghi riêng, ở trường `coverage` của instance, để Trace Custodian biết instance đó sẽ cho bao nhiêu bước NO_PACKET. Với instance ghép, độ đủ và liên kết là giá trị thấp nhất của các con. Khi đó, instance con không tính message mà chỉ một biến thể riêng của họ cần. Ví dụ: 5a không bị trừ điểm vì thiếu message mà chỉ 5b có.

Message bị mã hoá ảnh hưởng tới điểm theo một cách có kiểm soát. Một message `required` hoặc `expected` có `inside`, không đọc được, nhưng có bản ghi mã hoá trong đúng message đó, được tính nửa điểm. Điều này phản ánh đúng mức chắc chắn: có một message ở đó, nhưng không biết chắc nó là message nào.

Studio dùng điểm để sắp xếp và tô màu. Bảng C7-6 nêu ba mức. Cách đọc: các ngưỡng là đề xuất.

**Bảng C7-6 – Ba mức tin cậy và cách hiển thị**

| Mức | Điểm | Hiển thị trong Studio |
|---|---|---|
| Chắc | Từ 0,8 trở lên | Đề xuất sẵn cho việc bind |
| Cần xem | Từ 0,5 tới dưới 0,8 | Liệt kê, kèm lý do bị trừ điểm |
| Ứng viên | Dưới 0,5 | Ẩn theo mặc định; hiện khi bật bộ lọc |

Theo Bảng C7-6, không mức nào dẫn tới xuất bản tự động. Ngay cả instance ở mức "Chắc" cũng phải qua bind và review, theo AD-08.

**Instance không hoàn chỉnh.** Một instance không tới `end` vẫn có giá trị. Nó có thể là một kết cục lỗi cần minh hoạ, theo X-9. Nó cũng có thể chỉ là hệ quả của việc trace bị cắt. Hệ thống không đoán; nó ghi lý do kết thúc mà Hình C7-1 đã nêu, và outcome ở mục C.7.8 phân biệt các trường hợp này.

### C.7.6 Hai kiểu đầu vào: một PCAP mỗi case và trace dài

Anh đã chốt ở Q6 rằng hệ thống tự nhận diện hai kiểu đầu vào. Luật nhận diện nằm ở Hình C2-2. Mục này nêu stage Detect cho ra gì ở mỗi kiểu.

Bộ máy so khớp chạy giống nhau cho cả hai kiểu. Khác biệt nằm ở cách kết quả được trình bày. Bảng C7-7 so sánh. Cách đọc: mỗi dòng là một khía cạnh của trải nghiệm trong Studio.

**Bảng C7-7 – Stage Detect ở hai kiểu đầu vào**

| Khía cạnh | Một PCAP mỗi case | Trace dài |
|---|---|---|
| Số UE Context | Một | Nhiều |
| Số instance | Một hoặc vài instance, gồm cả các case ở trước case chính | Hàng trăm tới hàng nghìn |
| Bước kế tiếp trong Studio | Mở thẳng binding editor với instance tốt nhất của biến thể cuối trong trace | Hiện bảng instance, có lọc và sắp xếp |
| Khi không tìm thấy instance nào | Báo rõ, và nêu message mở đầu nào đã được tìm mà không thấy | Hiện thống kê theo họ; các họ không có instance được liệt kê |
| Chọn biến thể | Hệ thống đề xuất; Trace Custodian xác nhận | Trace Custodian lọc theo biến thể rồi chọn instance |

Theo Bảng C7-7, với trace dài, việc khó là chọn một instance tốt trong nhiều instance cùng biến thể. Hệ thống xếp hạng các instance của một biến thể theo bốn tiêu chí, theo thứ tự ưu tiên:

1. Outcome: instance thành công đứng trước, trừ khi Trace Custodian đang tìm một kết cục lỗi.
2. Số bước quan sát được trên các giao diện mà UE có, trừ `ciphered_count`.
3. Điểm tin cậy.
4. Chất lượng giải mã: ít message có `decode_quality` là `partial` hơn thì đứng trước.

Kiểu đầu vào và thứ hạng được tính khi đọc. Chúng không nằm trong kết quả của S6.

Tiêu chí thứ hai là tiêu chí thực dụng nhất: nó trả lời câu hỏi "instance nào sẽ cho màn hình có nhiều popup mở được nhất". Stage Bind chưa chạy ở thời điểm này, nên con số là ước lượng.

Một trường hợp biên: một PCAP mỗi case mà case đó là biến thể không có signature, như 7a. Khi đó không có instance nào. Studio cho phép gắn trace vào biến thể bằng tay; mọi bước sẽ ở trạng thái NO_PACKET, và trace chỉ có giá trị tham khảo. Trace này vẫn là "một PCAP mỗi case", nhưng không có instance đề xuất.

### C.7.7 Đầu ra: Procedure Instance

Mục này định nghĩa bản ghi mà stage Detect ghi ra. Nó mở rộng dòng Procedure Instance của Bảng B5-2.

Bảng C7-8 liệt kê các trường. Cách đọc: các trường in ở cột đầu là tên trong PostgreSQL, ở bảng `procedure_instance` của mục B.5.5.

**Bảng C7-8 – Các trường của Procedure Instance**

| Trường | Ý nghĩa |
|---|---|
| `instance_id` | Mã của instance, dạng `pi-<dt12>-<n>`, duy nhất trong cả hệ thống; instance tạo bằng tay có dạng `pi-<dt12>-m<n>` |
| `ue_id` | UE Context chứa instance |
| `family`, `signature_id`, `variant_key` | Họ, signature và biến thể được chọn |
| `alternatives` | Các biến thể khác của họ, kèm điểm |
| `outcome` | Chuỗi `category::reason`, theo mục C.7.8 |
| `confidence` | Điểm tin cậy, kèm bốn thành phần của Bảng C7-5 |
| `t_start`, `t_end` | Thời điểm của message đầu và message cuối |
| `message_keys` | Danh sách message key đã khớp, mỗi key kèm `ref` của điều kiện mà nó khớp |
| `coverage` | Các giao diện mà signature nhắc tới, chia thành có và không có trong trace của UE; và `hidden_messages`, là số message của signature trên các giao diện không có |
| `ciphered_count` | Số message của instance có `cipher_state` là `ciphered` |
| `parent`, `children` | Quan hệ ghép, theo mục C.7.4 |
| `closed_by` | Lý do kết thúc, theo Hình C7-1 |
| `origin` | `detected` hoặc `manual`, khi Trace Custodian tự tạo |
| `detection_rev` | Lần phát hiện đã sinh ra instance; qua nó tra được `signature_rev`, `correlation_rev` và `manifest_id` |

Theo Bảng C7-8, instance không chứa bản sao của message. Nó chỉ giữ message key. Mọi thông tin khác được đọc lại từ Message Index khi cần.

Trường `message_keys` chỉ gồm các message mà signature đã khớp. Đó là một tập nhỏ. Tập đầy đủ các message của procedure, gồm cả các bước mà signature không nhắc tới, do stage Bind xác định: nó lấy mọi message của UE trong khoảng từ `t_start` tới `t_end`, cộng một lề thời gian, và khớp chúng với các bước của scenario. Chương C.8 mô tả.

Instance là dữ liệu dẫn xuất. Khi bộ signature thay đổi, stage Detect chạy lại và sinh một tập instance mới dưới một `detection_rev` mới, theo khoá cache ở Bảng C1-2. Tập cũ nằm nguyên trong thư mục và trong các dòng cơ sở dữ liệu của nó. Vì mã của instance mang `detection_rev`, instance thứ 42 của lần mới và instance thứ 42 của lần cũ có hai mã khác nhau. Một Binding đã duyệt vì vậy vẫn trỏ đúng vào instance mà nó được duyệt trên đó; mục C.8.7 nêu cách nó được đối chiếu sang instance mới.

Instance tạo bằng tay không do bộ máy sinh ra, nên không tự có mặt ở lần phát hiện mới. Studio liệt kê chúng và cho Trace Custodian chép từng cái sang lần hiện hành.

### C.7.8 Outcome của Procedure Instance: năm category và reason

Mỗi instance mang một outcome: một nhãn ngắn nói procedure đã kết thúc ra sao. Đề xuất này đến từ RTA-PSIM-001 Bảng 4, nơi tôi ghi nhận cách VisualEther gắn nhãn kết cục cho từng flow. Outcome là đầu vào của deviation engine, và là bộ lọc chính khi tìm kết cục lỗi theo X-9.

Outcome có dạng `category::reason`. Có năm category. Bảng C7-9 định nghĩa chúng. Cách đọc: các dòng được xét từ trên xuống; dòng đầu tiên đúng thì dùng.

**Bảng C7-9 – Năm category của outcome**

| Thứ tự xét | Category | Điều kiện | Ví dụ của reason |
|---|---|---|---|
| 1 | `failure` | Một failure signature loại reject hoặc cause lỗi đã khớp | `nas-eps.AttachReject:15` |
| 2 | `timeout` | Một failure signature loại timeout đã khớp: một request không có trả lời trong thời hạn, và trace còn tiếp tục sau thời hạn đó | `no-response:gtpv2.CreateSessionResponse` |
| 3 | `incomplete` | Instance không tới `end`, và không dòng nào ở trên đúng | `trace-end`, `superseded`, `interface-missing:S11` |
| 4 | `late` | Instance tới `end`, nhưng có ít nhất một message được gửi lại, hoặc một trả lời đến sau ngưỡng trễ | `retransmission:nas-eps.AttachAccept`, `slow:gtpv2.CreateSessionResponse` |
| 5 | `success` | Instance tới `end`, và không dòng nào ở trên đúng | `normal` |

Theo Bảng C7-9, thứ tự xét đặt kết cục nặng hơn lên trước. Một procedure bị reject sau khi đã có message gửi lại là `failure`, không phải `late`.

Sự khác nhau giữa `timeout` và `incomplete` cần được giữ cẩn thận. Cả hai đều thiếu message cuối. `timeout` là một khẳng định: trace cho thấy đã chờ đủ lâu mà không có trả lời. `incomplete` là một lời thú nhận: hệ thống không biết điều gì đã xảy ra, vì trace hết, vì giao diện không được bắt, hoặc vì một procedure mới đã chen vào. Gộp hai category này sẽ làm người phân tích tin vào một lỗi không có thật.

Phần `reason` là một chuỗi có cấu trúc, không phải văn xuôi. Nó gồm tên của dấu hiệu và, khi có, loại message và giá trị cause, ở dạng mã. Lời giải thích cho người đọc, ví dụ tên của cause số 15, được tra từ Message Spec Catalog khi hiển thị. Cách này giữ cho outcome lọc và đếm được.

Mỗi instance có đúng một outcome. Với instance ghép, outcome của cha là outcome nặng nhất trong các con, theo thứ tự của Bảng C7-9.

### C.7.9 Failure signature: reject, cause lỗi, timeout

Mục này nêu cách khai các kết cục lỗi. Phạm vi là quyết định X-9 của Anh: reject và timeout của các procedure trong 11 case. Các lỗi khác, ví dụ lỗi ở tầng truyền tải, nằm ngoài phạm vi.

Một failure signature gắn với một họ. Nó nêu message hoặc tình huống cho thấy procedure thất bại. Có ba loại, theo tên của mục. Ví dụ dưới đây là các failure signature của họ Attach.

```yaml
family: 4g/attach
failures:
  - id: 4g/attach/reject
    kind: reject
    when:
      any:
        - {msg_type: nas-eps.AttachReject}
        - {msg_type: nas-eps.AuthenticationReject}
        - {msg_type: nas-eps.SecurityModeReject}
        - {msg_type: s1ap.InitialContextSetupFailure}
    reason: "{msg_type}:{cause}"

  - id: 4g/attach/cause
    kind: cause
    when:
      any:
        - {msg_type: gtpv2.CreateSessionResponse, where: {cause_class: reject}}
        - {msg_type: diameter.s6a.UpdateLocationAnswer, where: {cause_class: reject}}
        - {msg_type: diameter.s6a.AuthenticationInformationAnswer, where: {cause_class: reject}}
    reason: "{msg_type}:{cause}"

  - id: 4g/attach/timeout
    kind: timeout
    when:
      any:
        - {request: nas-eps.AuthenticationRequest, response: nas-eps.AuthenticationResponse, timer: T3460, limit: 6s, attempts: 5}
        - {request: nas-eps.AttachAccept,          response: nas-eps.AttachComplete,          timer: T3450, limit: 6s, attempts: 5}
        - {request: gtpv2.CreateSessionRequest,    response: gtpv2.CreateSessionResponse,     limit: 3s, attempts: 3}
    reason: "no-response:{response}"
```

Bảng C7-10 nêu ba loại. Cách đọc: cột "Căn cứ trong trace" là điều mà bộ máy phải thấy.

**Bảng C7-10 – Ba loại failure signature**

| Loại | Căn cứ trong trace | Category |
|---|---|---|
| `reject` | Một message mà bản thân loại của nó đã là từ chối: message reject của NAS, hoặc unsuccessful outcome của S1AP và NGAP | `failure` |
| `cause` | Một response bình thường mang cause lỗi: GTPv2-C, Diameter, PFCP, hoặc mã trạng thái 4xx và 5xx của SBI | `failure` |
| `timeout` | Một request có mặt; response không có mặt trong `limit` nhân với `attempts`; và trace còn kéo dài sau thời điểm đó | `timeout` |

Theo Bảng C7-10, loại `cause` dựa vào trường `cause_class` của Message Record. Adapter phân loại mỗi giá trị cause thành chấp nhận hoặc từ chối, theo bảng cause của từng giao thức. Nhờ vậy failure signature không phải liệt kê từng giá trị.

Ba điểm cần lưu ý về loại `timeout`:

- **Thời hạn là giá trị cấu hình.** Timer của NAS có giá trị mặc định trong TS 24.301 và TS 24.501; giá trị 6 giây trong ví dụ là theo hiểu biết của tôi và cần được đối chiếu. Timer của GTPv2-C và PFCP do nhà khai thác đặt. Vì vậy `limit` và `attempts` nằm trong file, và Trace Custodian ghi đè được theo từng trace. Giá trị ghi đè là một đầu vào của stage Detect, nên nó đi vào `detection_rev`.
- **Điều kiện "trace còn kéo dài" là bắt buộc.** Nếu trace kết thúc trước khi thời hạn hết, outcome là `incomplete::trace-end`, không phải `timeout`.
- **Bản gửi lại là bằng chứng phụ.** Khi request có các bản ghi `retrans_of`, theo Bảng C5-2, số lần gửi lại được ghi vào instance. Một request được gửi lại đủ số lần rồi im lặng là dấu hiệu timeout mạnh hơn một request đơn lẻ.

Có những message lỗi không kết thúc procedure. Authentication Failure với cause về đồng bộ dẫn tới một lần xác thực lại, và Attach vẫn có thể thành công. Failure signature vì vậy có thể đánh dấu một điều kiện là `final: false`. Điều kiện như vậy không đóng ứng viên; nó được ghi vào instance như một sự kiện, và deviation engine báo nó.

**Kết cục lỗi và scenario.** Một instance có outcome `failure` hoặc `timeout` vẫn được bind vào scenario của biến thể mà nó đang đi theo. Các bước trước điểm lỗi ở trạng thái BOUND. Message reject không có bước tương ứng trong luồng thành công; nó được hiện như một message ngoài scenario, theo chương C.11. Câu hỏi có cần màn hình riêng cho từng kết cục lỗi hay không là một quyết định về nội dung. Đề xuất của tôi là chưa cần ở R2: màn hình của luồng thành công, cộng với phần sai lệch, đủ để minh hoạ. Tôi ghi điểm này vào danh sách chờ duyệt ở mục G.5.3.

Tóm lại, stage Detect dùng signature khai báo, tổ chức theo họ, để tìm Procedure Instance; dùng discriminator có trọng số để chọn biến thể; và gắn cho mỗi instance một điểm tin cậy cùng một outcome. Mọi kết quả là đề xuất cho con người duyệt. Chương C.8 tiếp theo nối instance với từng bước của scenario.
