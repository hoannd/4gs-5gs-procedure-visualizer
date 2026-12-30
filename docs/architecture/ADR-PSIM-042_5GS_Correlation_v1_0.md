# ADR-PSIM-042 Tương quan UE của 5GS qua SBI và PFCP

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-042 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-30 |
| Work package | R1-10c (`PSIM-113`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả bảy điểm ngày 2026-12-30 |
| Bản vá của SAD | Chưa làm; văn bản ở Mục 6 |
| Nguồn | SAD-PSIM-001 bản 1.20, mục C.6.1, C.6.4, C.6.5 và Z.2.7; ADR-PSIM-036; ADR-PSIM-040; ADR-PSIM-041; TS 24.501 bản 19.9.0, clause 5.4.4.4 và 5.5.1.2.4; TS 29.500 bản 19.7.1, clause 5.2.3.3.4; kiểu `SupiOrSuci` trong file OpenAPI của TS 29.571 bản 19.8.0 |

## 1. Bối cảnh

Stage S5 cho biết message nào thuộc về UE nào. Sau R1-10b, 4G cho đúng số UE, nhưng 5GS còn hai lỗi. Một UE bị tách làm hai ở ba trace. Và khi mạng dùng lại các số, message của hai UE bị trộn. R1-10c sửa cả hai, theo mục C.6.5 của SAD.

Khi làm, có bảy điểm mà SAD để ngỏ. Tài liệu này nêu câu trả lời mà mã đang dùng. Owner đã duyệt cả bảy điểm ngày 2026-12-30.

Cách kiểm: tôi chạy S1 đến S5 trên tám trace 5GS của lab không mã hoá, bằng Wireshark 4.6.11. Sau đó tôi làm hai phép thử. Phép thứ nhất nối trace với một bản sao có thuê bao khác, nhưng dùng lại mọi số. Phép thứ hai bỏ từng giao diện khỏi trace, để xem đường nối nào còn lại.

Hình 1 vẽ các đường nối của một UE. Cách đọc: mỗi ô là một nhóm message; nhãn trên cạnh là định danh chung; mã L là điểm ở Bảng 1.

**Hình 1 - Các đường nối của một UE 5GS**

```mermaid
flowchart LR
    N2["NGAP và NAS trên N2"] ---|"SUCI, SUPI (L-1, L-2)"| SBI["SBI"]
    SBI ---|"Địa chỉ IP của UE (L-4)"| PFCP["PFCP"]
    N2 ---|"TEID của N3 (L-5)"| PFCP
    N2 ---|"5G-S-TMSI (L-3)"| BACK["N2 sau idle, và Paging"]
    SBI ---|"Địa chỉ callback (L-6)"| NOTE["Notification"]
```

Theo Hình 1, N2, SBI và PFCP nối thành một vòng. Mất một cạnh của vòng thì UE vẫn là một context.

## 2. Bảy điểm đã duyệt

Bảng 1 nêu bảy điểm. Cách đọc: cột "SAD nói" là điều có ở SAD 1.20; cột "Mã đang làm" là điều đã duyệt; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Bảy điểm đã duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| L-1 | Adapter của NAS dựng cùng chuỗi SUCI như SBI. Lược đồ không có cách ghép nhiều field | Nguồn của định danh có trường mới `template`, ghép giá trị với các field khác của cùng message. Một định danh có thể có nhiều nguồn, dạng danh sách | Dễ, nhưng lược đồ đổi |
| L-2 | SUPI thấy ở NAS khi SUCI dùng null scheme | NAS cho thêm định danh `supi`, và nó là định danh lâu dài. Hai SUPI khác nhau không bao giờ gộp, kể cả khi trace chỉ có N2 | Dễ |
| L-3 | S-TMSI trong Initial UE Message nối với GUTI đã biết | Phạm vi là AMF. Số chỉ được đọc từ Registration Accept và Configuration Update Command. Số cũ hết hiệu lực ở Registration Complete hoặc Configuration Update Complete | Dễ |
| L-4 | Địa chỉ IP của UE nối PFCP với NAS; phạm vi là DNN | So theo giá trị. SBI và PFCP được coi là bên cấp, nên một địa chỉ cấp lần nữa thuộc về UE khác | Dễ |
| L-5 | TEID của N3 nối NGAP với PFCP | Như SAD, thêm luật cấp số: gNB cấp ở response trên N2; UPF cấp ở PFCP, hoặc ở PDU Session Resource Setup Request khi trace không có PFCP | Dễ |
| L-6 | Địa chỉ callback nối notification với đăng ký | So theo nguyên cả địa chỉ. Đăng ký mới với cùng địa chỉ lấy địa chỉ đó cho UE mới | Dễ |
| L-7 | Header `3gpp-Sbi-Correlation-Info` mang định danh của UE | Chỉ đọc phần `imsi-`, thành `supi`. Các loại khác, như MSISDN, chưa đọc | Dễ |

Theo Bảng 1, L-1 và L-2 là hai điểm chính: chúng nối N2 với SBI ngay từ message đầu tiên. Chỉ L-1 đổi lược đồ.

Lý do của bốn điểm khó thấy:

- **L-1, SUCI có che.** Khi scheme khác null, phần cuối của chuỗi là kết quả của scheme thay cho MSIN, và S5 vẫn so được hai chuỗi. Tôi đổi byte của SUCI trong một bản sao tạm của trace 1a, và tshark cho đúng các field cần để ghép. Lab chưa có trace SUCI có che, nên phần nối được thử bằng message giả.
- **L-3.** TS 24.501, clause 5.4.4.4 và 5.5.1.2.4, nói AMF coi 5G-GUTI mới là hợp lệ khi nhận message xác nhận. Cách làm này giống E-3 của ADR-PSIM-040 cho 4G.
- **L-4.** Hai mạng dữ liệu có thể dùng cùng một địa chỉ. Luật cấp số giữ hai UE riêng, nếu request tới PCF và request của PFCP của mỗi UE đi liền nhau.
- **L-6.** Với Open5GS, phần lớn địa chỉ có SUPI ở bên trong. Địa chỉ của SMF thì chỉ có số phiên, nên nó được dùng lại và cần luật cấp số.

Các số trên SBI, là SM context, hai loại policy và authentication context, cũng có luật cấp số. SM context và hai loại policy có thêm luật kết thúc sau 1 giây, theo E-1 và E-4 của ADR-PSIM-040.

## 3. Kết quả trên trace lab

Bảng 2 so S5 trước và sau thay đổi. Cách đọc: mỗi ô có ba số, là số UE Context, số context trộn message của hai UE, và số mâu thuẫn. Hai cột cuối là trace kèm bản sao.

**Bảng 2 - Số UE Context của 5GS trước và sau**

| Trace | UE thật | Trước | Sau | Kèm bản sao, trước | Kèm bản sao, sau |
|---|---|---|---|---|---|
| 1a | 1 | 2 / 0 / 0 | 1 / 0 / 0 | 3 / 1 / 2 | 2 / 0 / 0 |
| 1b, 2a, 3a, 4a | 1 mỗi trace | 1 / 0 / 0 | 1 / 0 / 0 | 2 / 1 / 6 | 2 / 0 / 0 |
| 5a, `one-ue` | 1 mỗi trace | 2 / 0 / 0 | 1 / 0 / 0 | 3 / 2 / 6 | 2 / 0 / 0 |
| `three-ues` | 3 | 3 / 0 / 0 | 3 / 0 / 0 | 6 / 3 / 18 | 6 / 0 / 0 |

Theo Bảng 2, mọi trace cho đúng số UE, và không còn message nào ở sai UE khi các số được dùng lại.

Bảng 3 nêu kết quả khi bỏ một phần của trace. Cách đọc: "Một UE" là số context của mỗi UE thật; "Trộn" là số context trộn khi thêm bản sao, tính trên cả tám trace.

**Bảng 3 - Kết quả khi trace thiếu một phần**

| Phần bị bỏ | Một UE | Trộn |
|---|---|---|
| Mọi SBI | 1 | 0 |
| N2 và NAS trên N2 | 1 | 0 |
| PFCP | 1 | 0 |
| TEID của N3 | 1 | 0 |
| MSIN trong SUCI, như khi SUCI có che | 1 | 0 |
| Mọi message giải phóng và xoá | 1 | 0 |
| Mọi NAS, như khi NAS bị mã hoá | 2 ở `1a` và `5a`; 1 ở các trace khác | 4 |

Theo Bảng 3, chỉ việc thiếu NAS còn gây lỗi. Đây là giới hạn đã nêu ở ADR-PSIM-040: S5 không thấy lần cấp GUTI. Trong phép thử bỏ TEID, luật L-4 là đường nối thay thế: trước đây `three-ues` cho 10 context.

Tốc độ: 55.600 message của 600 UE mất 4,2 giây, so với 3,6 giây trước đó, trên cùng máy cloud.

Khi làm, tôi thấy một lỗi có sẵn của S5. S5 dừng khi một message bao ngoài không có định danh nào, mà message bên trong có một định danh không luật nào đọc. Lỗi này đã sửa, và có test.

## 4. Các phương án khác

Bảng 4 nêu các phương án không chọn. Cách đọc: mỗi dòng là một phương án cho một điểm của Bảng 1.

**Bảng 4 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| L-1 | So phần MSIN của NAS với phần cuối của SUCI trên SBI | Hai PLMN có thể có cùng MSIN, và cách này không dùng được khi SUCI có che |
| L-2 | Nối bằng IMEISV và PEI | Chúng là tên của máy, không phải của thuê bao. Đổi SIM sẽ gộp hai thuê bao |
| L-4 | Thêm DNN vào phạm vi của địa chỉ | Mỗi giao thức ghi DNN ở một chỗ khác, và PFCP có thể không ghi |

Theo Bảng 4, phương án của L-4 có thể thêm về sau, khi có một trace cần nó.

## 5. Hệ quả và giới hạn

- `adapter_rev` và `link_rules_rev` đổi, nên `manifest_id`, `correlation_rev` và mã instance của mọi trace đổi. Kết quả cũ không bị ghi đè.
- Trong `expected/`, `ids` của NAS có thêm `suci` và `supi`, và `fiveg_tmsi` có phạm vi AMF. Không field nào khác của message đổi. Hai trace 3a chỉ đổi mã băm. Owner cho cập nhật `expected/` ngày 2026-12-30, cùng pull request với mã.
- Golden mức 3 chạy cho mọi trace 5GS không mã hoá, gồm cả `three-ues`, và phép thử dùng lại số cũng vậy.
- **NAS bị mã hoá.** S5 vẫn có thể nối nhầm khi AMF cấp lại một 5G-GUTI, như Bảng 3 cho thấy.
- **Hai UE có cùng địa chỉ IP, và các request của chúng xen kẽ.** Khi đó phiên PFCP của UE trước có thể vào UE sau.
- **Địa chỉ callback cố định.** Nếu một node dùng một địa chỉ cho mọi UE và notification không có SUPI, notification đi vào UE đăng ký sau cùng.
- **Trace thiếu PFCP hoặc N2.** Khi TEID của N3 được dùng lại, S5 ghi một mâu thuẫn thừa cho mỗi UE. Không message nào vào sai UE.
- **Notification của UE** chưa có trong trace lab, nên L-6 được thử bằng message giả. L-7 cũng vậy, vì Open5GS không gửi header này.
- `supi` trong NAS là định danh thật. Nó chỉ nằm trong Evidence Store, như `suci_msin` trước đây. R1-13a phải thêm `suci` và `supi` vào danh mục cần che.

## 6. Văn bản cần đổi trong SAD

Bảng 5 nêu các câu cần đổi, để người viết bản vá SAD chép vào. Cách đọc: "Thêm" nghĩa là giữ câu cũ và viết câu mới ngay sau nó.

**Bảng 5 - Câu cần đổi trong SAD**

| Điểm | Vị trí | Đổi thành |
|---|---|---|
| L-1 | Bảng C6-5, dòng SUCI, cột "Ghi chú" | Thêm: "Trường `template` của adapter khai cách ghép" |
| L-2 | Bảng C6-5, dòng SUPI, cột "Lấy từ" | Thêm: "NAS, khi SUCI dùng null scheme" |
| L-3 | Mục C.6.5, sau đoạn "Theo Bảng C6-5" | Thêm: "Sau idle, 5G-S-TMSI trong NGAP nối với 5G-GUTI mà AMF đã cấp trong NAS." |
| L-4 | Bảng C6-5, dòng "Địa chỉ IP của UE" | Cột "Lấy từ" thêm: "thuộc tính `ipv4Address` trên SBI". Cột "Ghi chú" thành: "Nối PFCP với NAS và SBI. Lần cấp mới lấy địa chỉ cho UE mới" |
| L-6 | Bảng C6-5, dòng "Địa chỉ callback", cột "Ghi chú" | Thêm: "Đăng ký mới với cùng địa chỉ lấy nó cho UE mới" |
| L-7 | Bảng C6-5, dòng "Thông tin tương quan", cột "Ghi chú" | Thêm: "Chỉ phần `imsi-` được đọc" |
| L-1 | Bảng Z1-4 và Z1-10 | Thêm `e212.mcc`, `e212.mnc`, `nas-5gs.mm.suci.routing_indicator`, `nas-5gs.mm.suci.pki`, `nas-5gs.mm.suci.scheme_output` |
| L-1 | Mục Z.2.7, lược đồ Protocol Adapter, `$defs/id_source` | Thêm `template`, và thêm dạng danh sách, theo `schemas/protocol-adapter-1.json` |

Theo Bảng 5, chỉ Z.2.7 đổi hợp đồng. Pull request của bản vá phải bỏ phần của ADR này trong `packages/psim_core/test/test_json_schemas.py`, và năm field ở `_NEW_FIELDS` của `packages/psim_adapters/test/test_protocol_adapters.py`. Nếu không, `make check` báo lỗi.
