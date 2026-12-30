# ADR-PSIM-040 Thời gian hiệu lực của định danh

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-040 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-30 |
| Work package | R1-10b (`PSIM-112`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả sáu điểm ngày 2026-12-30 |
| Bản vá của SAD | Chưa làm; văn bản ở Mục 6 |
| Nguồn | SAD-PSIM-001 bản 1.20, mục C.6.2, C.6.3, C.6.4 và Z.2.7; ADR-PSIM-036; TS 24.301 bản 19.8.0, clause 5.4.1.4; TS 29.274 bản 19.6.0, clause 4.1 |

## 1. Bối cảnh

Mạng dùng lại các số. Một TEID, một GUTI hay một số kết nối S1 hôm nay của UE A có thể là của UE B sau đó. Mục C.6.4 của SAD đòi luật kết thúc và luật thay thế, để S5 không nối nhầm hai UE. ADR-PSIM-036 để phần này lại cho R1-10b.

Khi viết các luật đó, tôi thấy SAD chưa trả lời sáu câu hỏi. Tài liệu này nêu câu trả lời mà mã đang dùng. Owner đã duyệt cả sáu điểm ngày 2026-12-30.

Cách kiểm: tôi chạy S1 đến S4 trên các trace lab bằng Wireshark 4.6.11. Sau đó tôi nối mỗi trace với một bản sao của chính nó. Bản sao có thuê bao khác, nhưng dùng lại mọi TEID, GUTI và số kết nối. Kết quả đúng là số UE gấp đôi, và không UE Context nào có message của cả hai bản.

Hình 1 vẽ đời của một số. Cách đọc: đi từ trái sang phải; mã E ở mỗi cạnh là điểm của Bảng 1.

**Hình 1 - Đời của một định danh**

```mermaid
flowchart LR
    F["Số chưa thuộc UE nào"] -->|"Message đầu tiên có số này"| A["Số thuộc UE A"]
    A -->|"Message kết thúc, rồi hết thời gian trễ (E-2, E-4)"| F
    A -->|"UE A xác nhận một GUTI mới (E-3)"| F
    A -->|"Node cấp lại số này cho UE B (E-1)"| B["Số thuộc UE B"]
```

Theo Hình 1, một số rời khỏi UE A theo ba đường. Hai đường đầu cần trace có message kết thúc. Đường thứ ba chỉ cần message cấp số cho UE B, nên nó vẫn đúng khi trace thiếu message kết thúc.

## 2. Sáu điểm đã duyệt

Bảng 1 nêu sáu điểm. Cách đọc: cột "SAD nói" là điều có ở SAD 1.20; cột "Mã đang làm" là điều đã duyệt; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Sáu điểm đã duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| E-1 | "Một lần cấp mới luôn mở khoảng hiệu lực mới". Lược đồ không có loại luật nào để khai điều này | Loại luật mới `assign`: nêu message nào cấp số nào. Nếu UE khác đang giữ số đó, UE đó mất số | Dễ, nhưng lược đồ đổi |
| E-2 | Luật `expire` có danh sách loại định danh. SAD không nói giá trị nào hết hiệu lực. Ví dụ của SAD có cả `s1u_teid` | Chỉ các giá trị có trong message kết thúc và trong request của nó. Luật S1 Release không nêu `s1u_teid` | Dễ |
| E-3 | Ví dụ thay GUTI ngay ở Attach Accept. Bảng C6-4 nói GUTI cũ hết hiệu lực khi GUTI mới được xác nhận | Theo Bảng C6-4: thay ở Attach Complete và Tracking Area Update Complete. Tên định danh là `m_tmsi`, như adapter ghi | Dễ |
| E-4 | Khoảng trễ "cấu hình được", chưa có chỗ khai và chưa có giá trị | Trường mới `after` ở từng luật. Giá trị là 1 giây cho ba luật `expire`, và 0 cho luật `replace` | Dễ |
| E-5 | "Luật kết thúc khi phiên bị xoá" | Áp cho TEID của S5/S8 và cho SEID. TEID của S11 không kết thúc theo phiên; luật `assign` xử lý khi nó được cấp lại | Dễ |
| E-6 | Bảng `contexts` có thời điểm bắt đầu và kết thúc của mỗi định danh | Một UE nhận cùng một số hai lần thì có hai dòng định danh, mỗi dòng một khoảng thời gian | Dễ |

Theo Bảng 1, E-1 là điểm chính. Năm điểm còn lại làm rõ các luật mà SAD đã nêu.

Lý do của bốn điểm khó thấy:

- **E-1.** Chỉ có luật kết thúc thì chưa đủ. Trace có thể bắt đầu muộn hoặc mất message kết thúc. Khi tôi bỏ các message kết thúc khỏi trace, luật `assign` vẫn giữ các UE riêng nhau. Trước khi áp luật, S5 dùng mọi liên kết khác của message để biết message thuộc UE nào. Vì vậy một số được nhắc lại cho cùng một UE không bị đổi.
- **E-1, hai giao thức.** PFCP và GTPv2-C cùng nêu một TEID của user plane, và giao thức nào cũng có thể đến trước. Trong một khoảng hiệu lực, mỗi giao thức được cấp số một lần. Lần đầu của giao thức thứ hai là lời nhắc lại, nên S5 nối. Lần thứ hai của cùng một giao thức là một lần cấp mới, nên S5 tách.
- **E-2.** TEID uplink của S-GW sống theo bearer, không theo kết nối S1. Nếu S1 Release kết thúc nó, S5 mất đường nối qua TEID khi UE quay lại từ idle, mà Bảng C6-4 cần đường này. TEID của eNB thì được cấp lại ở Initial Context Setup Response, và luật `assign` xử lý nó.
- **E-5.** TS 29.274, clause 4.1, cho mỗi UE một cặp TEID trên S11, dùng chung cho mọi kết nối PDN. Xoá một phiên không có nghĩa là cặp đó hết hiệu lực. S5/S8 có một cặp cho mỗi phiên.

Với E-3, TS 24.301, clause 5.4.1.4, cũng nói mạng coi GUTI cũ là hết hiệu lực khi nhận message xác nhận.

## 3. Kết quả trên trace lab

Bảng 2 so S5 trước và sau thay đổi. Cách đọc: "Trộn" là số UE Context có message của cả trace gốc lẫn bản sao, nên số đúng là 0; "Mâu thuẫn" là số lần S5 thấy một số ở hai thuê bao.

**Bảng 2 - Kết quả của 4G khi mọi số được dùng lại**

| Trace | Số UE đúng | Trước: UE / trộn / mâu thuẫn | Sau: UE / trộn / mâu thuẫn |
|---|---|---|---|
| `three-ues`, không có bản sao | 3 | 3 / 0 / 0 | 3 / 0 / 0 |
| Tám trace 4G theo biến thể, và `one-ue`, mỗi trace kèm bản sao | 2 | 2 / 1 / 7 | 2 / 0 / 0 |
| `three-ues`, kèm bản sao | 6 | 6 / 3 / 21 | 6 / 0 / 0 |
| `three-ues`, 200 bản | 600 | 600 / 3 / 4179 | 600 / 0 / 0 |

Theo Bảng 2, số UE trước đây đã đúng, nhờ IMSI chặn việc gộp. Nhưng một phần message của UE này nằm ở UE khác. Bây giờ không còn message nào như vậy.

Tôi cũng bỏ mọi định danh thuê bao khỏi `three-ues` rồi thêm bản sao. Trace gốc cho 12 context, vì khi đó không có gì nối S6a và Gx với phần còn lại. Bản có bản sao phải cho 24. Trước đây S5 cho 21, với ba context trộn. Bây giờ S5 cho 24, và không trộn.

Tốc độ: 98.600 message của 600 UE mất khoảng 4 giây, so với 3,4 giây trước đó, trên cùng máy cloud.

## 4. Các phương án khác

Bảng 3 nêu các phương án không chọn. Cách đọc: mỗi dòng là một phương án cho một điểm của Bảng 1.

**Bảng 3 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| E-1 | Chỉ dùng luật kết thúc | Sai khi trace thiếu message kết thúc |
| E-1 | Coi bên gửi có địa chỉ bằng địa chỉ của TEID là bên cấp số | Sai khi control plane và user plane có địa chỉ khác nhau, như trong lab |
| E-2 | Kết thúc mọi giá trị cùng loại của UE | Khi handover S1, UE có hai kết nối; giải phóng kết nối cũ sẽ kết thúc cả kết nối mới |
| E-3 | Thay ngay ở Attach Accept | GUTI cũ vẫn còn hiệu lực nếu UE không nhận được Accept |

Theo Bảng 3, mỗi phương án bị loại đều có một trường hợp thật cho kết quả sai.

## 5. Hệ quả và giới hạn

- `link_rules_rev` và số của engine S5 đổi, nên `correlation_rev` và mã instance của mọi trace đổi. Kết quả cũ không bị ghi đè.
- Golden mức 3 có thêm trace `three-ues` của 4G. Với hai trace 3a, chỉ `instance_id` đổi.
- S5 từ chối luật nêu một định danh mà không luật liên kết nào đọc, để một lỗi gõ không bị bỏ qua.
- **NAS bị mã hoá.** Khi không đọc được NAS, S5 không thấy lần cấp GUTI. Nếu mạng cấp lại một GUTI cho UE khác, S5 có thể nối nhầm lần quay lại từ idle. Tôi thấy điều này khi bỏ hết NAS khỏi trace: một context bị trộn. Nếu hai UE đều có IMSI thì S5 không gộp chúng và ghi mâu thuẫn.
- **Thiếu cả IMSI lẫn PFCP.** Khi đó S5 tách phiên S5/S8 khỏi phiên S11, tức một UE thành hai context. Create Session Request thường có IMSI, nên trường hợp này hiếm.
- **GUTI Reallocation Complete** chưa có trong adapter NAS-EPS, nên GUTI cũ chưa hết hiệu lực sau thủ tục đó. Luật `assign` vẫn chặn việc nối nhầm.
- Các số của N2 và SBI chưa có luật kết thúc. Đó là việc của R1-10c.

## 6. Văn bản cần đổi trong SAD

Bảng 4 nêu các câu cần đổi, để người viết bản vá SAD chép vào. Cách đọc: "Thêm" nghĩa là giữ câu cũ và viết câu mới ngay sau nó.

**Bảng 4 - Câu cần đổi trong SAD**

| Điểm | Vị trí | Đổi thành |
|---|---|---|
| E-2, E-4 | Mục C.6.2, ví dụ `s1ap-context-released` | `expire: [mme_ue_s1ap_id, enb_ue_s1ap_id]`, và thêm dòng `after: 1s` |
| E-3 | Mục C.6.2, ví dụ `guti-reallocated` | `on: [nas-eps.AttachComplete, nas-eps.TrackingAreaUpdateComplete]`, và `id: m_tmsi` |
| E-1 | Mục C.6.2, đoạn "Ví dụ cho thấy ba động từ" | Đổi "ba động từ của ngôn ngữ luật: nối, kết thúc và thay thế" thành "ba trong bốn động từ của ngôn ngữ luật: nối, kết thúc và thay thế. Động từ thứ tư là cấp (`assign`): message cấp một số cho một UE, và UE khác đang giữ số đó mất nó." |
| E-2 | Mục C.6.2, ngay sau câu trên | Thêm: "Luật kết thúc chỉ áp dụng cho các giá trị có trong message kết thúc và trong request của nó." |
| E-4 | Mục C.6.3, câu cuối | Thêm: "Khoảng này là trường `after` của luật; giá trị hiện dùng là 1 giây." |
| E-1, E-5 | Bảng C6-4, dòng "TEID được tái dùng", cột "Đường nối" | Thêm: "TEID của S11 chỉ đổi chủ khi được cấp lại, vì mọi kết nối PDN của UE dùng chung nó" |
| E-6 | Bảng C6-6, dòng `identifiers` | Thêm: "Một số được cấp hai lần cho cùng UE có hai dòng" |
| E-1, E-4 | Mục Z.2.7, lược đồ Link rules | Thêm `assign` vào `kind`, và thêm hai phần ở khối bên dưới |

Theo Bảng 4, chỉ Z.2.7 đổi hợp đồng. Phần thêm vào `properties` và vào `allOf` là:

```yaml
    after: {type: string, pattern: "^[0-9]+(ms|s|m|h)$"}
```

```yaml
    - if: {properties: {kind: {const: assign}}}
      then: {required: ["on", id]}
```

Pull request của bản vá phải bỏ phần của ADR này trong `packages/psim_core/test/test_json_schemas.py`. Nếu không, `make check` báo lỗi.
