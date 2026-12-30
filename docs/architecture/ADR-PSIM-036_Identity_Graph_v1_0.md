# ADR-PSIM-036 Identity graph cho nhiều UE

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-036 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-30 |
| Work package | R1-10a (`PSIM-111`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả sáu điểm ngày 2026-12-30 |
| Bản vá của SAD | Chưa làm; văn bản ở Mục 6 |
| Nguồn | SAD-PSIM-001 bản 1.19, mục C.6.1 đến C.6.6 và Z.2.7; IMP-PSIM-001 bản 1.4, Bảng 44; ADR-PSIM-014, điểm U-1 và U-2 |

## 1. Bối cảnh

Stage S5 cho biết message nào thuộc về UE nào. Ở R0, S5 chỉ nhận trace có một thuê bao. R1-10a bỏ giới hạn này: S5 dựng identity graph theo Hình C6-2 của SAD, và một trace có thể có nhiều UE.

Cách làm: tôi viết thuật toán theo mục C.6.3, viết luật liên kết cho 4G, rồi chạy S1 đến S5 trên 18 trace lab bằng Wireshark 4.6.11. SAD không trả lời sáu câu hỏi mà mã phải trả lời. Tài liệu này ghi sáu điểm đó. Owner đã duyệt cả sáu ngày 2026-12-30.

Hình 1 vẽ việc xử lý một message. Cách đọc: đi từ trên xuống; liên kết mạnh nhất được thử trước, và mã G ở mỗi ô là điểm của Bảng 1.

**Hình 1 - Thứ tự thử các liên kết của một message**

```mermaid
flowchart TD
    M["Message ngoài cùng, và các message nằm trong nó"] --> P["Định danh lâu dài: IMSI, SUPI (G-1)"]
    P --> R["Request của response này (G-4)"]
    R --> L["Luật addressed, rồi shared_value (G-2, G-3)"]
    L --> Q{"Hai context có hai thuê bao khác nhau?"}
    Q -->|"Không"| J["Gộp, và ghi message làm căn cứ"]
    Q -->|"Có"| C["Không gộp, và ghi mâu thuẫn (G-5)"]
```

Theo Hình 1, message đã vào đúng thuê bao trước khi một liên kết yếu hơn được thử. Vì vậy một số TEID bị dùng lại không kéo message sang UE khác khi message có IMSI.

## 2. Sáu điểm đã duyệt

Bảng 1 nêu sáu điểm. Cách đọc: cột "SAD nói" là điều có ở SAD 1.19; cột "Mã đang làm" là điều đã duyệt; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Sáu điểm đã duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| G-1 | Hai context có hai IMSI không bao giờ gộp. Lược đồ của luật không có chỗ khai định danh nào là lâu dài. R0 hiểu `match: [value]` là lâu dài | Luật có trường mới `permanent: true`. Các luật lâu dài có chung một đầu thành một nhóm, nên IMSI của NAS và của S6a nối được khi trace không có S11 | Dễ |
| G-2 | Luật `shared_value` nối hai giao thức. SAD không nói khi trace chỉ có một đầu | Luật chỉ nối khi trace có cả hai đầu. Trước đó, message chờ ở context riêng | Dễ |
| G-3 | Luật `addressed` có `adapters` và `ids`. Scope của M-TMSI là MME, theo Bảng C6-1 | Luật `addressed` có trường mới `roles`, để TEID của control plane không lẫn với TEID của user plane. Adapter ghi scope MME cho `m_tmsi`, và bỏ F-TEID có giá trị 0. Định danh thiếu scope thì không nối | Dễ, nhưng `manifest_id` đổi |
| G-4 | Response thuộc cùng UE với request có cùng `txn` | Chỉ message ngoài cùng được ghép theo `txn`. Message nằm trong thì theo message bao ngoài | Dễ |
| G-5 | Khi mâu thuẫn: không gộp, ghi xung đột, gán theo liên kết mạnh nhất | Như SAD, và thêm: định danh gây mâu thuẫn từ đó thuộc về UE mới nhất. Mỗi cặp UE và mỗi luật chỉ đếm một mâu thuẫn | Dễ; R1-10b thay phần thêm bằng luật kết thúc |
| G-6 | Message không có định danh thì không thuộc UE nào | Định danh mà không luật nào đọc, như `ebi`, cũng không mở UE Context. Message đó được đếm ở `orphan_messages` | Dễ |

Theo Bảng 1, G-1, G-3 và G-5 giữ cùng một nguyên tắc: thà tách một UE thành hai còn hơn gộp nhầm hai UE. Mục G.3.3 của SAD coi gộp sai là lỗi nặng nhất.

Lý do của ba điểm khó thấy:

- **G-2.** Một số chỉ có ở một đầu thì chưa chắc là riêng của một UE. Ví dụ, request thiết lập phiên PFCP có một TEID ở địa chỉ của chính SMF hoặc PGW-C, và không giao thức nào khác nhắc tới nó. Trong lab, mỗi UE có một số riêng ở đó, nên lab chưa cho thấy lỗi. Đây là một biện pháp phòng ngừa.
- **G-3.** Trong Create Session Request trên S11, MME ghi địa chỉ của P-GW với TEID bằng 0. Khi tôi giữ lại giá trị 0 trên trace 4G `three-ues`, S5 ghi hai mâu thuẫn sai. IMSI chặn việc gộp. Khi tôi bỏ cả IMSI khỏi các bản ghi, phiên của ba UE thành một context 174 message; bỏ giá trị 0 thì chúng lại là ba context riêng.
- **G-4.** Số giao dịch của NAS chỉ duy nhất trong một UE. Hai UE dưới cùng một eNB có thể cùng dùng số 1, và trên đường truyền chúng có cùng hai địa chỉ.

## 3. Kết quả trên trace lab

Bảng 2 nêu kết quả của S5. Cách đọc: "UE Context" là số context mà S5 tạo; "UE thật" lấy từ phiếu bàn giao của trace.

**Bảng 2 - Số UE Context trên 18 trace lab**

| Trace | UE thật | UE Context | Mâu thuẫn | Message không có thuê bao |
|---|---|---|---|---|
| 4G: 1a, 2a, 3a, 4a, 5a, 6a, 8a, 9a, `one-ue` | 1 mỗi trace | 1 mỗi trace | 0 | 0 |
| 4G: `three-ues` | 3 | 3 | 0 | 0 |
| 5GS: 1b, 2a, 3a, 4a | 1 mỗi trace | 1 mỗi trace | 0 | 0 |
| 5GS: `three-ues` | 3 | 3 | 0 | 0 |
| 5GS: 1a | 1 | 2 | 0 | 13 |
| 5GS: 5a, `one-ue` | 1 mỗi trace | 2 mỗi trace | 0 | 10 mỗi trace |

Theo Bảng 2, 4G đủ cho phép kiểm của R1-10a, và không trace nào bị gộp sai. Ba trace 5GS còn bị tách làm hai, và đó là việc của R1-10c. Ở `5g/1a` chưa có phiên PDU, nên chưa có gì nối N2 với SBI. Ở hai trace còn lại, UE quay lại sau idle với 5G-S-TMSI, mà chưa có luật nào đọc nó.

Với hai trace 3a, danh sách message của UE ở `expected/` không đổi so với R0. Trong bộ golden, chỉ có hai loại thay đổi khác: định danh theo G-3, và các mã băm đi theo `adapter_rev`.

Tốc độ: 98.600 message của 600 UE, nhân từ trace `three-ues`, mất 5,1 giây trên máy cloud. Số này chỉ đo phần tính, không gồm đọc và ghi file.

## 4. Các phương án khác

Bảng 3 nêu các phương án không chọn. Cách đọc: mỗi dòng là một phương án cho một điểm của Bảng 1.

**Bảng 3 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| G-1 | Giữ quy ước của R0: `match: [value]` là lâu dài | Diameter Session-Id cũng duy nhất toàn cục, nhưng một UE có nhiều Session-Id. Quy ước này coi chúng là nhiều thuê bao |
| G-3 | Viết một luật `shared_value` cho mỗi vai của TEID | Cần sáu luật thay cho một, và Studio hiện sai loại liên kết |
| G-5 | Giữ định danh ở UE cũ | Trong trace dài, số được cấp lại là trường hợp thường gặp; message sau đó thuộc về UE mới |

Theo Bảng 3, các phương án bị loại không làm mã ngắn hơn nhiều, nhưng dễ cho kết quả sai.

## 5. Hệ quả và giới hạn

- `adapter_rev` và `link_rules_rev` đổi, nên `manifest_id`, `correlation_rev` và mã instance của mọi trace đổi. Kết quả cũ không bị ghi đè.
- Mức 3 của golden có thêm năm trace 4G. Trace 5GS ngoài 3a vào mức 3 ở R1-10c.
- S5 từ chối luật `expire`, `replace`, `adjacent` và luật yếu, và báo rõ tên luật. R1-10b và R1-10d thêm chúng.
- Khi chưa có luật kết thúc, một định danh được dùng lại cho UE khác tạo một mâu thuẫn, không tạo một lần gộp sai, nếu cả hai UE có IMSI. Nếu một UE chưa có IMSI thì S5 vẫn có thể gộp sai. R1-10b đóng lỗ này.
- `merged_from` và `conflicts` chỉ có message key, tên luật và mã UE. Chúng không có giá trị của định danh.

## 6. Văn bản cần đổi trong SAD

Bảng 4 nêu các câu cần đổi, để người viết bản vá SAD chép vào. Cách đọc: "Thêm" nghĩa là giữ câu cũ và viết câu mới ngay sau nó.

**Bảng 4 - Câu cần đổi trong SAD**

| Điểm | Vị trí | Đổi thành |
|---|---|---|
| G-1 | Mục C.6.2, sau đoạn "Theo Bảng C6-3, ..." | Thêm: "Luật có `permanent: true` nói rằng giá trị là tên của một thuê bao. Hai giá trị khác nhau là hai thuê bao. Các luật như vậy có chung một đầu thành một nhóm." |
| G-2 | Mục C.6.2, ngay sau câu trên | Thêm: "Luật `shared_value` chỉ nối khi trace có cả hai đầu của luật." |
| G-3 | Mục C.6.2, ngay sau câu trên | Thêm: "Luật `addressed` có thể nêu `roles`, để chỉ đọc định danh có vai đó hoặc không có vai. Định danh thiếu phạm vi không được dùng để nối, trừ khi luật chỉ so giá trị." |
| G-4 | Bảng C6-3, dòng "Request và response", cột "Phát biểu" | Thêm: "Chỉ áp dụng cho message ngoài cùng" |
| G-5 | Mục C.6.3, gạch đầu dòng "Không gộp khi mâu thuẫn" | Thêm: "Sau mâu thuẫn, định danh thuộc về UE có message mới nhất. Mỗi cặp UE và mỗi luật được đếm một lần." |
| G-6 | Mục C.6.3, đoạn "Message không có định danh nào của UE" | Thêm: "Message chỉ có định danh mà không luật nào đọc cũng không thuộc UE Context nào, và được đếm là mồ côi." |
| — | Mục C.6.3, đoạn "Phạm vi của R0" | Bỏ cả đoạn |
| G-1, G-3 | Mục Z.2.7, lược đồ Link rules, sau `strength` | Thêm hai dòng ở khối bên dưới |

Theo Bảng 4, chỉ Z.2.7 đổi hợp đồng. Hai dòng của lược đồ là:

```yaml
    roles: {type: array, minItems: 1, items: {type: string}}
    permanent: {type: boolean}
```

Pull request của bản vá phải bỏ tập `NEW_LINK_RULE_FIELDS` trong `packages/psim_core/test/test_json_schemas.py`. Nếu không, `make check` báo lỗi.
