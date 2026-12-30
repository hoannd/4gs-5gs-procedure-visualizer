# ADR-PSIM-045 Ngôn ngữ signature đầy đủ và signature ghép

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-045 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-30 |
| Work package | R1-11a (`PSIM-115`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả tám điểm ngày 2026-12-30 |
| Bản vá của SAD | Chưa làm; văn bản ở Mục 6 |
| Nguồn | SAD-PSIM-001 bản 1.20, mục C.7.1 đến C.7.4, C.7.8, Z.2.9, Z.3.1 và Z.3.2; ADR-PSIM-014, điểm U-3; ADR-PSIM-043 |

## 1. Bối cảnh

Stage S6 tìm procedure trong trace bằng các file signature. Ở R0, S6 dừng khi gặp sáu từ khoá ngữ cảnh hoặc một signature ghép. R1-11a thêm các phần đó. Nhờ vậy nội dung viết được mười biến thể có hai procedure nối nhau, ví dụ 5a là Tracking Area Update rồi S1 Release.

Bảng Z2-6 của SAD cho nghĩa của từng từ khoá, nhưng để ngỏ tám điểm. Tài liệu này nêu câu trả lời mà mã đang dùng. Các điểm có mã từ S-1 đến S-8. Owner đã duyệt cả tám điểm ngày 2026-12-30.

Cách kiểm: mỗi phần có một test khớp và một test không khớp. Sau đó tôi viết signature nháp cho các họ còn thiếu, và chạy S1 đến S6 trên bảy trace lab bằng Wireshark 4.6.11. Các signature nháp không nằm trong repo; R1-16b đến R1-16d viết bản thật.

## 2. Quyết định

Bảng 1 nêu tám điểm. Cách đọc: cột "SAD để ngỏ" là câu hỏi; cột "Mã đang làm" là câu trả lời đã duyệt; cột cuối là lý do ngắn nhất.

**Bảng 1 - Tám điểm đã duyệt**

| Mã | SAD để ngỏ | Mã đang làm | Lý do |
|---|---|---|---|
| S-1 | Trạng thái của UE được suy ra từ instance đã đóng, nhưng không nói họ nào cho trạng thái nào | Trường mới `ue_state_after` trong file của họ đơn, ví dụ `[idle]`. Nó có hiệu lực từ message cuối của một instance `success` | Tên họ và tên message chỉ nằm trong `content/` |
| S-2 | Trạng thái chưa biết, hoặc trace hết sớm | Trạng thái chưa biết không loại message nào. `without_next` chỉ đúng khi trace còn kéo dài hết `within` | Z.3.1 nêu ý đầu; C.7.9 nêu ý sau cho timeout |
| S-3 | `fallback` chỉ nêu "khi hết `window`" | `fallback` cũng dùng khi trace hết, hoặc khi có một `start` mới. Instance dừng ở message của `fallback`; message sau đó bị bỏ | Trace lab 5a hết trước khi `window` hết |
| S-4 | `last` và `fallback` đặt ở đâu | Chỉ trong `end`. Khi họ có `last`, một message `start` lặp lại thì nhập vào instance đang mở | Một lần giải phóng có thể gồm nhiều phiên |
| S-5 | `after` khi message kia có `count` | `after` cần message đầu tiên. Điều kiện chỉ được coi là đủ khi có đủ `count` | Response thứ nhất đến trước request thứ hai |
| S-6 | Cách chọn các phần của signature ghép | Xem Mục 3 | Một message không được thuộc hai instance 5a |
| S-7 | Điểm tin cậy của instance cha | Lấy giá trị thấp nhất của các con cho độ đủ và liên kết. Outcome là outcome nặng nhất của các con | C.7.8 nêu ý về outcome |
| S-8 | `within` là 5 giây cho cả 5GS | 10 giây cho 5a và 9a của 5GS. 4G giữ 5 giây | Hai trace lab có khoảng cách 6,5 và 6,6 giây |

Theo Bảng 1, S-1 và S-8 làm đổi điều người soạn nội dung viết. S-3 ảnh hưởng nhiều nhất tới kết quả: khi trace hết ngay sau Accept, S6 ghi `success`, dù message Complete có thể đã bị cắt mất. Tôi chọn cách này vì phần lớn TAU không có Complete.

**S-1.** Hình 1 vẽ hai cặp trạng thái mà S6 theo dõi. Cách đọc: mỗi mũi tên là một họ kết thúc với `success`; hai cặp độc lập với nhau, và cả hai bắt đầu ở "chưa biết".

**Hình 1 - Trạng thái của UE theo `ue_state_after`**

```mermaid
stateDiagram-v2
  state "Kết nối" as C {
    state "chưa biết" as U1
    state "connected" as CO
    state "idle" as ID
    [*] --> U1
    U1 --> CO : attach hoặc service-request
    U1 --> ID : s1-release
    ID --> CO : service-request
    CO --> ID : s1-release
  }
  state "Đăng ký" as R {
    state "chưa biết" as U2
    state "registered" as RE
    state "deregistered" as DE
    [*] --> U2
    U2 --> RE : attach
    RE --> DE : detach
    DE --> RE : attach
  }
```

Theo Hình 1, S6 không tự suy ra gì: nếu file của họ `detach` không khai `idle`, trạng thái kết nối giữ nguyên. Họ nào hỏi trạng thái thì được tìm sau các họ khác, nên nó thấy đủ kết quả của chúng.

## 3. S-6: chọn các phần của signature ghép

Mục này nêu cách S6 nối các instance thành một instance cha. Mục tiêu là một lần chạy thật cho đúng một instance cha.

Hình 2 vẽ các bước. Cách đọc: đi từ trên xuống; mỗi nhánh "Không" nghĩa là không có instance cha.

**Hình 2 - Cách tìm một chuỗi**

```mermaid
flowchart TD
  A["Lấy một instance của họ cuối"] --> B["Tìm instance gần nhất của họ trước, bắt đầu sớm hơn"]
  B --> C{"Đúng where, ue_state, start_ref?"}
  C -->|"Không"| X["Không có instance cha"]
  C -->|"Có"| D{"Khoảng cách trong within?"}
  D -->|"Không"| X
  D -->|"Có"| E{"Instance con đã có cha?"}
  E -->|"Có"| X
  E -->|"Không"| F["Tạo instance cha"]
```

Theo Hình 2, S6 chỉ xét instance gần nhất, không tìm lùi xa hơn. Ví dụ với 10c, khoảng cách là 3 giờ. Nếu UE đã quay lại và có một S1 Release khác ở giữa, lần giải phóng cũ không còn là nguyên nhân. Bốn luật đi cùng hình:

- `where` và `ue_state` của một phần xét trên message mở đầu của phần đó.
- `within` đo từ message cuối của phần trước tới message đầu của phần sau. Mọi phần trừ phần đầu phải có `within`.
- Một instance có nhiều nhất một cha. Khi hai chuỗi muốn cùng một instance, chuỗi bắt đầu sớm hơn được chọn, rồi tới chuỗi dài hơn.
- Signature ghép không có `window`, `expected`, `exclude`, và `variants` không có `when`. S6 từ chối các phần này, để không phần nào bị bỏ qua mà không ai biết.

## 4. Kết quả trên trace lab

Bảng 2 nêu kết quả với signature nháp. Cách đọc: cột "Instance cha" là số instance ghép tìm được; cột "Con" là các biến thể của instance con.

**Bảng 2 - Signature ghép trên bảy trace lab**

| Trace | Instance cha | Outcome | Con |
|---|---|---|---|
| lab/4g/5a | 1, là 5a | `success` | TAU, 3b |
| lab/4g/9a | 1, là 9a | `success` | TAU, 3b |
| lab/4g/8a | 1, là 8a | `incomplete::trace-end` | 6a, TAU |
| long/4g/one-ue | 1, là 5a | `success` | TAU, 3b |
| lab/5g/5a | 1, là 5a, với `within` 10 giây; không có với 5 giây | `success` | registration, 3a |
| long/5g/one-ue | 1, là 5a, với `within` 10 giây; không có với 5 giây | `success` | registration, 3a |
| lab/5g/4a | 0, đúng như mong đợi | — | — |

Theo Bảng 2, mỗi lần chạy cho đúng một instance cha. Trace 8a thiếu TAU Accept, vì message đó còn ở dạng `nas.ciphered` sau handover; đây là giới hạn đã biết của S3. Ở 9a, S6 đã biết UE đang idle nhờ lần S1 Release trước đó, nên phép thử `ue_state` có căn cứ thật.

## 5. Hệ quả, việc để lại và phương án khác

- Kết quả của ba stage S6, S7, S9 trên trace golden không đổi: `make test-golden` đạt mà không sửa `expected/`. Vì vậy `ENGINE_REV` của S6 giữ nguyên.
- Lược đồ `signature-family-1.json` có thêm `ue_state_after`. File cũ vẫn hợp lệ.
- Pull request nội dung đầu tiên dùng `ue_state` phải thêm `ue_state_after` vào `s1-release`, `an-release`, `attach` và `service-request`. Việc đó đổi mã instance, nên cần cập nhật golden.

Bảng 3 nêu bốn điều thấy khi chạy thử, để lại cho R1-11b. Cách đọc: cột cuối là hướng xử lý, chưa chốt.

**Bảng 3 - Việc để lại cho R1-11b**

| Điều thấy | Hậu quả | Hướng xử lý |
|---|---|---|
| TAU con của 5a và 9a mang nhãn 5b, vì họ `tau` chỉ có biến thể đơn này | `make accuracy` đếm thừa một 5b | Cho phép instance không có biến thể, hoặc bỏ qua instance con khi đo |
| Request của 5GS có hai bản: bản rõ và bản trong NAS message container | Thừa một instance `superseded` | Coi bản bên trong là cùng một message |
| Lần UpdateSMContext thứ hai của 5g/4a đến sau message kết thúc | `count: 2` của Bảng Z3-4 không bao giờ đủ | Xét message mong đợi trong một khoảng ngắn sau `end` |
| Điều kiện `before`, "trong 10 giây trước", còn bị từ chối | Chưa tách được 4a và 4b | Đã giao cho R1-11b ở ADR-PSIM-043 |

Theo Bảng 3, ba điều đầu làm giảm độ đúng hoặc điểm tin cậy, nhưng không làm sai việc tìm instance cha.

Bảng 4 so các phương án khác của những điểm có lựa chọn thật.

**Bảng 4 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| S-1 | Một file riêng ánh xạ họ sang trạng thái | Người soạn phải sửa hai file cho một họ |
| S-3 | Khi trace hết sớm, ghi `incomplete::trace-end` | Mọi trace "một PCAP mỗi case" của 5a hết sớm đều thành không hoàn chỉnh |
| S-6 | Tìm lùi tới khi có instance khớp | 10c nối nhầm với một lần giải phóng cũ |
| S-8 | Giữ 5 giây | Không tìm được 5a trên cả hai trace lab của 5GS |

Theo Bảng 4, S-3 là điểm mà phương án khác cũng có lý: nó thận trọng hơn, nhưng làm mất phần lớn kết quả đúng.

## 6. Văn bản cần đổi trong SAD

Bảng 5 nêu các câu cần đổi, để người viết bản vá SAD chép vào.

**Bảng 5 - Câu cần đổi trong SAD**

| Điểm | Vị trí | Đổi thành |
|---|---|---|
| S-1 | Bảng C7-1 | Thêm dòng `ue_state_after`: "Trạng thái của UE sau khi instance kết thúc với `success`" |
| S-1 | Mục Z.2.9, lược đồ của signature | Thêm `ue_state_after`, theo `schemas/signature-family-1.json`; signature ghép không có trường này |
| S-2, S-3, S-4, S-5 | Bảng Z2-6, các dòng `ue_state`, `without_next`, `fallback`, `last`, `count`, `after` | Thêm câu ở cột "Mã đang làm" của Bảng 1 |
| S-4 | Mục C.7.2, quy tắc 2 | Thêm: "Khi họ có `last`, message `start` lặp lại nhập vào ứng viên đang mở." |
| S-3, S-6 | Mục C.7.2, luật "Không bỏ qua phần lạ" | Bỏ danh sách của R0. Thay bằng: "Tới R1-11b, bộ máy chưa hỗ trợ `before`." |
| S-6 | Mục C.7.4, sau đoạn "Bộ máy chạy hai lượt" | Thêm bốn luật ở Mục 3 |
| S-7 | Mục C.7.5, sau Bảng C7-5 | Thêm: "Với instance ghép, độ đủ và liên kết là giá trị thấp nhất của các con." |
| S-8 | Mục Z.3.2, câu "Khoảng cách tối đa giữ nguyên" | "Khoảng cách tối đa giữ nguyên, trừ 5a và 9a là 10 giây." |

Theo Bảng 5, chỉ dòng về lược đồ ở Z.2.9 đổi hợp đồng. Pull request của bản vá phải bỏ phần của ADR này trong `packages/psim_core/test/test_json_schemas.py`; nếu không, `make check` báo lỗi.
