# ADR-PSIM-051 Bản trùng, bản gửi lại và ba cờ của Message Record

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-051 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-30 |
| Work package | R1-08e (`PSIM-104`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả bảy điểm ngày 2026-12-30 |
| Bản vá của SAD | Chưa làm; văn bản ở Mục 6 |
| Nguồn | SAD-PSIM-001 bản 1.21, mục C.4.7, C.5.1, C.6.4, Z.1, Z.2.3 và Z.2.7; ADR-PSIM-012, 037 và 047; TS 36.413 bản 19.2.0, clause 8.7.1; TS 38.413 bản 19.4.0, clause 8.7.4 |

## 1. Bối cảnh

Message Record có ba trường mà S4 chưa điền: `dup_of`, `retrans_of` và `len`. Nó cũng có ba cờ chưa bao giờ được đặt: `unreassembled`, `multi_ue` và `unknown_ie`. Tài liệu này nêu cách S4 điền chúng, và bảy điểm mà SAD để ngỏ.

Hai trường đầu quan trọng nhất. Bảng C5-2 của SAD phân biệt hai việc. Bản trùng là một gói được bắt ở hai điểm. Bản gửi lại là một gói mới, với cùng giao dịch. Nếu S5 đến S7 đọc cả bản trùng, mỗi message sẽ hiện hai lần trong procedure.

Cách kiểm: tôi tạo gói thử và đọc bằng Wireshark 4.6.11 của bản pin. Tôi cũng chạy S4 trên cả 21 trace của lab, có 10.108 bản ghi. Lab không có trace bắt ở hai điểm, nên phần `dup_of` chỉ được thử bằng gói tự tạo.

Phép thử cho thấy một chỗ mà SAD chưa biết: tshark không đọc bản thứ hai của một gói SCTP hoặc TCP. Nó coi gói đó là gửi lại ở tầng truyền tải. Vì vậy không có PDU nào để so theo Bảng C5-2. Với UDP, tshark đọc cả hai bản.

Hình 1 vẽ cách S4 xử lý hai trường hợp đó. Cách đọc: đi từ trên xuống; hai nhánh gặp nhau ở Message Index.

**Hình 1 - Cách S4 tìm bản trùng**

```mermaid
flowchart TD
    FILE["Trace dẫn xuất"] --> SCAN["Quét header của mọi frame"]
    FILE --> TSHARK["tshark đọc các PDU"]
    SCAN --> PAIRS["Các cặp frame là một gói, SCTP và TCP"]
    TSHARK --> RECORDS["Bản ghi của các bản đọc được"]
    RECORDS --> KIND{"Message đi trên UDP?"}
    KIND -->|"Có"| COMPARE["So hai bản ghi với nhau"]
    KIND -->|"Không"| COPY["Thêm một bản ghi cho mỗi frame trùng"]
    PAIRS --> COPY
    COMPARE --> INDEX["Message Index có dup_of"]
    COPY --> INDEX
```

Theo Hình 1, S4 không cần thêm lượt đọc nào. Bước quét header đã có từ ADR-PSIM-037, để chia trace thành nhiều phần.

## 2. Quyết định

Bảng 1 nêu bảy điểm. Cách đọc: cột "SAD nói" là điều có ở SAD 1.21; cột "Mã đang làm" là quyết định mà Owner đã duyệt ngày 2026-12-30.

**Bảng 1 - Bảy quyết định**

| Mã | SAD nói | Mã đang làm |
|---|---|---|
| D-1 | Bản trùng trên SCTP và TCP được nhận ra theo TSN hoặc số thứ tự | S4 so header của frame, vì tshark bỏ bản thứ hai. Bản ghi của bản trùng chép nội dung của bản đầu, và có frame, thời gian, điểm bắt của chính nó |
| D-2 | Bản trùng trên UDP có "lệch thời gian nhỏ" | Lệch tối đa 1 giây. Hai bản ghi phải có cùng loại, giao dịch, định danh, cause và thuộc tính |
| D-3 | Bản gửi lại có cùng loại, giao dịch, hai đầu và điểm bắt | Thêm hai điều kiện: cùng nội dung như D-2, và cách lần gửi trước không quá 30 giây. `retrans_of` trỏ tới bản đầu tiên. Message không có giao dịch thì không được đánh dấu |
| D-4 | `len` là độ dài PDU | Tính cả PDU bên trong. Với message nằm ở nhiều frame HTTP/2, `len` là tổng của các phần |
| D-5 | Có cờ `unreassembled`, không nêu nghĩa | Đặt khi trace kết thúc trước phần cuối của message |
| D-6 | Adapter đánh dấu message nhiều UE | Trường tuỳ chọn `multi_ue` ở tên message trong adapter. Bốn message có nó: Reset và Reset Acknowledge của S1AP và NGAP. Reset cũng kết thúc các số mà nó liệt kê, sau 1 giây |
| D-7 | `unknown_ie` khi dissector không đọc được tên IE | Luật nằm ở `content/adapters/dissection.yaml`: tên của expert info, hoặc số ID cuối mà bản pin biết. `decode_quality` khi đó là `partial` |

Theo Bảng 1, D-1 là điểm chính, vì nó đổi cách tìm bản trùng. D-6 là điểm duy nhất thêm một trường vào lược đồ của adapter. Các điểm còn lại chỉ nói rõ điều SAD đã nêu.

Lý do của ba điểm khó thấy:

- **D-3.** Một node khởi động lại có thể dùng lại số giao dịch cho một message khác. So nội dung thì không nhầm hai message đó. Trên lab, mọi bản gửi lại cách bản đầu khoảng 2,5 giây.
- **D-6.** Theo TS 36.413, clause 8.7.1, và TS 38.413, clause 8.7.4, bên nhận Reset giải phóng các kết nối UE được liệt kê. Vì vậy luật `expire` nằm ở Reset, như ADR-PSIM-047 yêu cầu. Acknowledge có thể thiếu danh sách.
- **D-7.** Với S1AP và NGAP, tshark không ghi nhận xét nào khi gặp IE lạ; nó chỉ hiện số. Bản pin có tên cho mọi số từ 0 tới 354 của S1AP, và từ 0 tới 443 của NGAP. Một phép thử so hai số này với tshark, nên khi nâng bản pin mà quên sửa thì phép thử trượt.

## 3. Kết quả

Mục này nêu kết quả trên trace lab và trên gói tự tạo. Bảng 2 nêu trace lab. Cách đọc: mỗi dòng là số bản ghi có trường hoặc cờ đó, trên 10.108 bản ghi.

**Bảng 2 - Kết quả trên 21 trace lab**

| Trường hoặc cờ | Số bản ghi | Nhận xét |
|---|---|---|
| `len` | 10.108 | Bản ghi nào cũng có |
| `retrans_of` | 21 | Đều là PFCP Association Setup Request: node gửi trước khi bên kia sẵn sàng |
| `dup_of` | 0 | Đúng, vì mỗi trace có một điểm bắt |
| `unreassembled`, `multi_ue`, `unknown_ie` | 0 | Lab không có Reset và không có IE lạ |

Theo Bảng 2, `retrans_of` đã có bằng chứng trên trace lab, và không message nào khác bị đánh dấu.

Bảng 3 nêu gói tự tạo. Cách đọc: mỗi dòng là một phép thử của `make test-component`.

**Bảng 3 - Kết quả trên gói tự tạo**

| Phép thử | Kết quả |
|---|---|
| Một gói bắt ở hai điểm, trên SCTP, TCP và UDP | Một bản ghi gốc và một bản ghi có `dup_of` |
| Message bị chia hai chunk SCTP, bắt ở hai điểm | Như trên |
| Cùng trace đó, đọc theo nhiều phần | Kết quả bằng cách đọc nguyên |
| Một request gửi lại sau 2 giây | Bản sau có `retrans_of` |
| Reset có danh sách và không có danh sách | Có `multi_ue`; định danh của mọi UE trong danh sách |
| IE lạ trong S1AP, NGAP, NAS-5GS, GTPv2-C, PFCP và Diameter | Có `unknown_ie`, và `partial` |

Theo Bảng 3, phép kiểm của R1-08e đạt: gói bắt ở hai điểm và gói gửi lại đều được đánh dấu đúng.

S4 không chậm đi. Trên một trace 100 MB với 4 tiến trình, hai lần đo cho 30,6 và 30,0 giây; mã cũ cho 27,8 và 32,3 giây. Trace này chỉ có một điểm bắt, nên phép đo chưa cho biết chi phí của trace có hai điểm.

## 4. Các phương án khác

Bảng 4 nêu các phương án không chọn. Cách đọc: mỗi dòng là một phương án cho một điểm của Bảng 1.

**Bảng 4 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| D-1 | Tắt phân tích TSN của tshark, để nó đọc cả hai bản | Chỉ có tác dụng với SCTP; TCP vẫn bỏ bản thứ hai |
| D-1 | Đọc riêng từng điểm bắt | Mỗi điểm một lượt tshark; message có phần nằm ở điểm kia sẽ mất |
| D-1 | Không tạo bản ghi cho bản trùng | Trái với Bảng C5-2, và không biết điểm nào đã thấy gói |
| D-3 | Không giới hạn thời gian | Số giao dịch quay vòng sẽ bị coi là gửi lại |
| D-7 | Coi mọi số không có trong catalog spec là lạ | Catalog theo spec, còn cờ này nói về dissector |

Theo Bảng 4, cách đã chọn cho D-1 tốn ít nhất, vì S4 đã đọc header của mọi frame.

## 5. Hệ quả và giới hạn

Phần này nêu điều người dùng của Message Index cần biết.

- S5 và S6 bỏ qua bản ghi có `dup_of`, như SAD yêu cầu; S7 đã làm vậy từ trước. Bản trùng cũng không có dòng nào trong timeline.
- S8 từ chối `message_key` của một bản trùng, và nói message gốc ở `dup_of`.
- `DECODING_ENGINE_REV` lên 7, nên mọi trace có `manifest_id` mới.
- Bản trùng không được nhận ra khi hai điểm bắt chia gói TCP khác nhau, khi gói bị chia mảnh IP, hoặc khi gói nằm trong tunnel. Khi đó bản thứ hai không có bản ghi, như trước đây.
- Hai điểm bắt lệch đồng hồ quá 1 giây thì bản trùng trên UDP không được nhận ra. S1 đã chỉnh lệch đồng hồ trước đó.
- Reset của cả giao diện không liệt kê UE nào, nên không kết thúc số nào. Luật `assign` vẫn giữ cho UE sau không bị gộp nhầm.
- Với GTPv2-C và PFCP, tshark dùng cùng một nhận xét cho IE lạ và cho IE có tên mà nó chưa đọc nội dung. Cả hai đều có cờ `unknown_ie`.
- Phép thử trên NAS-EPS dùng cùng luật với NAS-5GS, nhưng chưa có gói thử riêng.

Vì các giới hạn trên, thiếu `dup_of` không chứng minh rằng trace không có bản trùng.

## 6. Văn bản cần đổi trong SAD

Bảng 5 nêu các câu cần đổi, để người viết bản vá SAD chép vào. Cách đọc: "Thêm" nghĩa là giữ câu cũ và viết câu mới ngay sau nó.

**Bảng 5 - Câu cần đổi trong SAD**

| Điểm | Vị trí | Đổi thành |
|---|---|---|
| D-1 | Mục C.5.1, sau Bảng C5-2 | Thêm: "tshark không đọc bản thứ hai của một gói SCTP hoặc TCP, nên S4 tìm nó trong header của frame. Bản ghi của bản trùng chép nội dung của bản đầu." |
| D-2, D-3 | Bảng C5-2, dòng UDP và dòng "Gửi lại ở tầng ứng dụng" | Thêm: "lệch tối đa 1 giây"; "cùng nội dung, cách lần gửi trước không quá 30 giây" |
| D-4 | Bảng C5-1, dòng "Kích thước" | Thêm: "gồm PDU bên trong; với message nhiều phần là tổng các phần" |
| D-5 | Mục Z.2.3, đoạn về `flags` | Thêm: "Giá trị `unreassembled` đánh dấu message mà phần cuối không có trong trace." |
| D-6 | Mục Z.2.7, lược đồ của protocol adapter, `$defs/typed` | Thêm thuộc tính tuỳ chọn `multi_ue: {type: boolean}` |
| D-6 | Bảng Z3-3 và Bảng Z3-5 | Thêm `s1ap.Reset`, `s1ap.ResetAcknowledge`, `ngap.NGReset`, `ngap.NGResetAcknowledge` |
| D-7 | Bảng Z1 của từng giao thức | Thêm `s1ap.id`, `ngap.id`, `gtpv2.ie_data_not_dissected`, `pfcp.ie_not_decoded`, `pfcp.ie_not_decoded_null`, `diameter.avp.code.unknown`, `nas-eps.extraneous_data`, `nas-5gs.extraneous_data` |

Theo Bảng 5, bản vá chỉ thêm câu và field. Pull request của bản vá phải bỏ `_NEW_MESSAGES` ở `packages/psim_adapters/test/test_protocol_adapters.py`, và bỏ phần của ADR này ở `packages/psim_core/test/test_json_schemas.py`.
