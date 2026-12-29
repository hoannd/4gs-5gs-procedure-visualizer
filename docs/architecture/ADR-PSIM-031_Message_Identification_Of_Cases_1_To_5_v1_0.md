# ADR-PSIM-031 Nhận diện message của case 1 đến 5

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-031 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-30 |
| Work package | R1-08a (`PSIM-100`); R1-08b (`PSIM-101`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả ba điểm ngày 2026-12-30 |
| Bản vá của SAD | Chưa làm; văn bản ở Mục 5 |
| Nguồn | SAD-PSIM-001 bản 1.19, mục C.3.2, C.5.2, C.5.3, C.6.1 và G.3.2; IMP-PSIM-001 bản 1.4, Bảng 44 |

## 1. Bối cảnh

Stage S4 đọc trace và ghi mỗi message thành một bản ghi, theo các file ở `content/adapters/`. R0 chỉ thử các file đó trên hai trace 3a. R1-08a và R1-08b thử chúng trên các trace còn lại của case 1 đến 5.

Cách làm: tôi chạy S1 đến S4 trên năm trace 4G và sáu trace 5GS của R1-02a, bằng Wireshark 4.6.11. Sau đó tôi so các bản ghi với bảng kiểm của từng trace, và với các bảng định danh ở mục C.6.1. Kết quả cho thấy tên của mọi message 4G đã đủ. Chỉ có ba điểm mà SAD để ngỏ hoặc nêu thiếu. Tài liệu này ghi ba điểm đó. Owner đã duyệt cả ba ngày 2026-12-30.

## 2. Quyết định đã duyệt

Bảng 1 nêu ba điểm. Cách đọc: cột "Mã đang làm" là điều đã duyệt; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Ba điểm đã duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| N-1 | Bảng C6-1 và Bảng C6-2: địa chỉ IP của UE có ở NAS, S11, Gx và PFCP. Adapter chỉ lấy nó từ PFCP. Bảng C5-3 nêu `diameter.Framed-IP-Address`, là field kiểu byte | Bốn adapter cùng ghi định danh `ue_ip`, ở dạng địa chỉ như `10.45.0.2`. Với Diameter, dùng field con `diameter.Framed-IP-Address.IPv4`. Địa chỉ `0.0.0.0` trong request của GTPv2-C bị bỏ | Dễ |
| N-2 | Mục G.3.2: so sáu mức với mỗi golden trace | Trace của biến thể chưa có nội dung chỉ được so mức 1 và 2. Khi biến thể có nội dung, chuyển nó sang danh sách chạy đủ sáu mức | Dễ |
| N-3 | Mục C.3.2: ngữ cảnh bảo mật kéo dài tới Security Mode Command kế tiếp của cùng UE. Probe chỉ nối message trên cùng một kết nối | Giữ nguyên S3. NAS có header "đã mã hoá" trên kết nối mới sau idle ở lại `nas.ciphered`, và phép thử ghi rõ từng message này | Cần một work package riêng |

Theo Bảng 1, N-3 là điểm duy nhất ảnh hưởng tới việc sau. Mục 3 giải thích nó.

Lý do của N-1: S5 so định danh bằng chuỗi ký tự. Field kiểu byte cho `0a2d0002`, còn PFCP cho `10.45.0.2`, nên hai giá trị không bao giờ bằng nhau. Field con của Wireshark cho cùng cách viết. R1 chưa xét địa chỉ IPv6, vì lab không có phiên IPv6.

## 3. NAS sau khi UE về idle

Mục này cho biết message nào chưa đọc được, vì sao, và cách sửa đã duyệt.

Hình 1 vẽ trường hợp của `4g/5a`. Cách đọc: đi từ trên xuống; kết nối thứ hai không có Security Mode Command.

**Hình 1 - NAS trên kết nối thứ hai của cùng một UE**

```mermaid
sequenceDiagram
    participant UE
    participant MME
    Note over UE,MME: Kết nối 1, cặp ID 1 và 1
    MME->>UE: Security Mode Command, EEA0
    MME->>UE: Attach Accept, S3 mở được
    Note over UE,MME: UE về idle
    Note over UE,MME: Kết nối 2, cặp ID 2 và 2
    UE->>MME: Tracking Area Update Request, đọc được
    MME->>UE: Tracking Area Update Accept, còn ciphered
```

Theo Hình 1, S3 tìm ngữ cảnh theo cặp ID của kết nối, nên kết nối thứ hai không có ngữ cảnh nào. Bảng 2 nêu các message bị ảnh hưởng trong trace lab. Cách đọc: mỗi dòng là một trace, và cột cuối đếm message ở lại `nas.ciphered`.

**Bảng 2 - NAS chưa đọc được trong trace của R1-02a**

| Trace | Message theo bảng kiểm | Số message |
|---|---|---|
| `lab/4g/5a` | Tracking Area Update Accept | 1 |
| `long/4g/one-ue` | Tracking Area Update Accept | 1 |
| `lab/5g/4a` | Service Accept | 1 |
| `lab/5g/5a` | Registration Accept, Registration Complete, và một message sau đó | 3 |
| `long/5g/one-ue` | Service Accept hai lần, ba message như ở `lab/5g/5a`, và Deregistration Request | 6 |

Theo Bảng 2, case 5 của cả hai hệ thống và case 4 của 5GS thiếu message Accept. Signature của `4g/tau` cần message đó. Vì vậy cách sửa phải xong trước khi làm Detect cho các case này.

Owner đã duyệt một work package nhỏ, làm sau khi PR 189 được merge, vì PR đó sửa cùng một lớp mã. S3 nối kết nối mới với ngữ cảnh cũ bằng định danh tạm: S-TMSI ở 4G, 5G-S-TMSI ở 5GS. Mạng cấp định danh này trong Attach Accept hoặc Registration Accept. UE gửi lại nó, ở dạng rõ, trong message đầu của kết nối mới. Cách này không đoán nội dung: không có định danh khớp thì message ở lại `ciphered`.

## 4. Hệ quả

- `adapter_rev` đổi, nên `manifest_id` của mọi trace đổi. File `expected/` của hai trace 3a đổi theo, và có thêm `ue_ip` ở các message có địa chỉ.
- Golden có thêm trace của R1-02a. Bảng kiểm của các trace đó còn là `draft`; Owner xác nhận chúng theo TST-PSIM-005.
- Message của SBI chưa có tên thuộc R1-08c.

## 5. Văn bản cần đổi trong SAD

Bảng 3 nêu các câu cần đổi, để người viết bản vá SAD chép vào. Cách đọc: "Thêm" nghĩa là giữ câu cũ và viết câu mới ngay sau nó.

**Bảng 3 - Câu cần đổi trong SAD**

| Điểm | Vị trí | Hiện có | Đổi thành |
|---|---|---|---|
| N-1 | Bảng C5-3, dòng NAS-EPS, cột "Định danh chính" | "`nas-eps.bearer_id`" | "`nas-eps.bearer_id`, `nas-eps.esm.pdn_ipv4`" |
| N-1 | Bảng C5-3, dòng GTPv2-C, cột "Định danh chính" | "`gtpv2.ebi`" | "`gtpv2.ebi`, `gtpv2.pdn_addr_and_prefix.ipv4`" |
| N-1 | Bảng C5-3, dòng Diameter | "`diameter.Framed-IP-Address`" | "`diameter.Framed-IP-Address.IPv4`" |
| N-1 | Bảng C5-4, dòng NAS-5GS, cột "Định danh chính" | "`nas-5gs.pdu_session_id`" | "`nas-5gs.pdu_session_id`, `nas-5gs.sm.pdu_addr_inf_ipv4`" |
| N-2 | Mục G.3.2, sau câu "Theo Bảng G3-4, chỉ có một loại khác biệt mềm..." | Không có | Thêm: "Trace của biến thể chưa có scenario và signature chỉ được so ở mức 1 và 2." |
| N-3 | Mục C.3.2, sau câu "Stage Correlate chưa chạy ở thời điểm này, ..." | Không có | Thêm: "Khi UE nối lại sau idle, S3 nối kết nối mới với ngữ cảnh cũ bằng định danh tạm: S-TMSI ở 4G, 5G-S-TMSI ở 5GS. Không có định danh khớp thì message ở lại `ciphered`." Câu này vào SAD cùng work package của N-3 |

Theo Bảng 3, N-1 chỉ thêm tên field. Các dòng sau vào mục Z.1; kiểu và nhãn lấy từ `tshark -G fields` của bản 4.6.11:

```text
| `nas-eps.esm.pdn_ipv4` | IPv4 | PDN IPv4 | Định danh |
| `gtpv2.pdn_addr_and_prefix.ipv4` | IPv4 | PDN Address and Prefix(IPv4) | Định danh |
| `diameter.Framed-IP-Address.IPv4` | IPv4 | Framed-IP-Address Address | Định danh |
| `nas-5gs.sm.pdu_addr_inf_ipv4` | IPv4 | PDU address information | Định danh |
```

Pull request của bản vá phải bỏ tập `_NEW_FIELDS` trong `packages/psim_adapters/test/test_protocol_adapters.py`. Nếu không, `make check` báo lỗi.
