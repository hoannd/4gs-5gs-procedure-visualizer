# ADR-PSIM-013 Nội dung của biến thể 3a

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-013 |
| Version | 0.1 |
| Status | Proposed; điểm T-1 đã được duyệt ngày 2026-12-28 |
| Date | 2026-12-28 |
| Work package | R0-10b (`PSIM-19`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan) |

## 1. Bối cảnh

R0-10b viết nội dung thật đầu tiên của `content/`: 4g/3a và 5g/3a. Khi đối chiếu từng bước với spec, có một chỗ SAD xếp khác spec, và năm chỗ SAD chưa nêu cách viết. Tài liệu này ghi sáu điểm đó, để Owner duyệt hoặc đổi từng điểm. Owner đã duyệt T-1 ngày 2026-12-28. Năm điểm T-2 đến T-6 chưa được chốt.

Cách tìm ra: mỗi bước được so với clause đang mở trong kho spec, rồi được so với message của trace lab 3a. Hai nguồn này độc lập với nhau. Clause và phiên bản của từng bước nằm ở `verification.yaml`, cạnh file biến thể.

## 2. Quyết định đề xuất

Bảng 1 nêu sáu điểm. Cách đọc: cột "SAD nói" là chữ hiện có; cột "Nội dung đang làm" là đề xuất; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Sáu điểm cần duyệt**

| Mã | SAD nói | Nội dung đang làm | Đổi về sau |
|---|---|---|---|
| T-1 (đã duyệt) | Bảng D4-8, SAD 1.12: AMF gửi UE Context Release Command trước, rồi mới gọi SMF | AMF gọi SMF trước, rồi mới gửi Command. Mục 3 nêu lý do | Khó hơn khi 5a, 9a và 10c dùng lại 3a |
| T-2 | Mục D.5: khoá của Spec Entry có đầu là tên giao thức. Không nêu đầu cho RRC | `lte-rrc.` cho 4G và `nr-rrc.` cho 5GS, vì hai spec có message khác nhau | Dễ khi còn ít Spec Entry |
| T-3 | Bảng D5-6: với GTPv2-C và PFCP, `type` là khoá ghép với mã số `gtpv2.ie_type` và `pfcp.ie_type` | Mã số nằm ở `attrs.ie_type`, và là khoá ghép. `type` giữ tên của kiểu, để popup có chữ cho người đọc | Dễ |
| T-4 | Mục D.6.4: `verified_by` là người đã mở clause. Ví dụ ghi `admin` | Ghi `Author Agent (Claude)`, vì tôi là bên đã mở clause. Spec Entry giữ `reviewed: false`. Việc Owner duyệt là lần duyệt pull request, theo D-5 | Dễ |
| T-5 | Bảng D4-1: một dòng "x2" là hai step, request rồi response. Không nói gì về UE có nhiều phiên PDU | Bốn bước gọi SMF và UPF có `multi: true`, vì mỗi phiên PDU có một lượt riêng. Diagram vẫn vẽ một lượt | Dễ |
| T-6 | Mục D.1.8 dùng giao diện `Uu`. `interfaces.yaml` chưa có giao diện này | Thêm `Uu` giữa UE và eNB hoặc gNB. `adapter_rev` đổi theo, nên Decode Manifest cũ phải được tạo lại | Dễ |

Theo Bảng 1, điểm đáng đọc kỹ nhất là T-1, vì nó sửa một bảng của SAD đã được duyệt. T-4 chạm vào cách ghi trách nhiệm. Bốn điểm còn lại là quy ước viết.

## 3. T-1: thứ tự của AN Release

Mục này nêu vì sao thứ tự ở Bảng D4-8 của SAD 1.12 không đúng cho 3a, và thứ tự đó đúng khi nào.

TS 23.502 V19.10.0, clause 4.2.6, bước 5, cho hai thứ tự. Điều quyết định là request của gNB ở bước 1 có mang danh sách phiên PDU đang có user plane hay không. Hình 1 vẽ hai nhánh đó. Cách đọc: đi từ trên xuống; số trong ngoặc là số bước của clause 4.2.6.

```mermaid
flowchart TD
    A["Bắt đầu AN Release"] --> Q{"Request của gNB có danh sách phiên PDU?"}
    Q -->|"Có: 3a"| B["AMF gọi SMF, SMF gọi UPF - bước 5 đến 7"]
    B --> C["Command, RRC Release, Complete - bước 2 đến 4"]
    Q -->|"Không, hoặc không có request: 3b"| D["Command, RRC Release, Complete - bước 2 đến 4"]
    D --> E["AMF gọi SMF, SMF gọi UPF - bước 5 đến 7"]
```

**Hình 1 - Hai thứ tự của AN Release theo TS 23.502, clause 4.2.6**

Hình 1 cho thấy Bảng D4-8 của SAD 1.12 mô tả nhánh bên phải. Nhưng bước s2 của chính bảng đó ghi request mang danh sách phiên, nên 3a thuộc nhánh bên trái.

Trace lab cho cùng kết quả. Bảng 2 liệt kê message của procedure theo thứ tự trong trace `lab/5g/3a`. Cách đọc: cột "Khoá" là khoá trong Message Index; hai cột cuối là số bước ở nội dung mới và ở Bảng D4-8 của SAD 1.12.

**Bảng 2 - Thứ tự message trong trace lab 5g/3a**

| Khoá | Message | Nội dung mới | Bảng D4-8, SAD 1.12 |
|---|---|---|---|
| 812.0 | UE Context Release Request | s2 | s2 |
| 813.0 | Nsmf_PDUSession_UpdateSMContext, request | s3 | s6 |
| 815.0 | PFCP Session Modification Request | s4 | s7 |
| 816.0 | PFCP Session Modification Response | s5 | s7 |
| 817.0 | Nsmf_PDUSession_UpdateSMContext, response | s7 | s8 |
| 821.0 | UE Context Release Command | s8 | s3 |
| 822.0 | UE Context Release Complete | s10 | s5 |

Theo Bảng 2, thứ tự của nội dung mới tăng dần theo trace, còn thứ tự của Bảng D4-8 ở SAD 1.12 thì không. Trace đến từ một mạng lõi, là Open5GS, nên nó chỉ là bằng chứng phụ. Căn cứ chính là clause 4.2.6.

Ý nghĩa của bài học cũng đổi. SAD nói 4G và 5GS giải phóng theo hai thứ tự ngược nhau. Với 3a, hai thế hệ có cùng thứ tự: đóng user plane trước, giải phóng kết nối sau. Khác biệt thật nằm ở số lời gọi, vì 5GS tách AMF, SMF và UPF.

## 4. Các phương án khác

Bảng 3 so các phương án của ba điểm có lựa chọn thật.

**Bảng 3 - Phương án khác cho T-1, T-2 và T-4**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| T-1 | Giữ Bảng D4-8, và coi trace của Open5GS là một sai lệch | Trái với clause 4.2.6, nên người xem học sai thứ tự. Deviation engine không bắt được chỗ sai này, vì theo Bảng C11-2 nó chỉ so thứ tự trên cùng một giao diện |
| T-2 | Một đầu `rrc.` chung | SecurityModeCommand có ở cả TS 36.331 và TS 38.331, với nội dung khác nhau. Một đầu chung làm hai Spec Entry trùng khoá |
| T-4 | Ghi tên Owner ở `verified_by` | Owner chưa mở clause. Ghi như vậy là ghi một việc chưa xảy ra |

Theo Bảng 3, T-1 là điểm duy nhất mà phương án khác cho kết quả sai với người xem.

## 5. Phần đã kiểm và phần còn mở

Tên của ba service operation `Nsmf_PDUSession` là Create, Update và Release SM Context. Tôi đã so chúng với TS 23.502 clause 5.2.8.2, và so đường dẫn với OpenAPI của TS 29.502. Cả ba khớp `content/adapters/sbi.yaml`.

Ba phần còn mở:

- Các service operation khác ở Bảng Z3-6 chưa được so, vì kho spec chưa có OpenAPI của chúng. Việc này cần xong trước khi soạn case 1 ở R1.
- `V-3` của ADR-PSIM-008 chưa cần tới, vì 3a không có bước NAS nào.
- Trong lab 4G, S-GW gồm hai phần nối nhau bằng PFCP trên Sxa. Diagram vẽ S-GW là một cột, nên hai message PFCP đó không thành bước.

## 6. Hệ quả

T-1 đã được đưa vào SAD 1.13. Khi Owner duyệt nốt T-2 đến T-6, ADR này lên bản 1.0, và các mục D.5, D.6.4 và Z.2 của SAD được vá theo. Bảng 4 nêu mọi chỗ đã sửa theo T-1.

**Bảng 4 - Các chỗ đã sửa theo T-1**

| Chỗ | Việc sửa |
|---|---|
| SAD, Bảng D4-8, Hình D4-2 và hai đoạn văn theo sau | Xếp lại theo thứ tự mới, và bỏ câu nói các cặp `counterpart` bắt chéo nhau |
| SAD, Bảng D4-9, dòng 3b | Nêu rõ 3b đi theo nhánh còn lại của Hình 1, nên không còn "như 3a" |
| SAD, Bảng D4-27, dòng "Thứ tự khi giải phóng" | Nêu cùng thứ tự ở 3a, và khác thứ tự ở 3b |
| SAD, mục D.4.4 và đoạn sau Bảng D4-23 | Đổi các số bước trỏ tới Bảng D4-8 |
| `test/golden/lab/5g/3a/checklist.yaml` | Đổi mã bước: s3 thành s8, s5 thành s10, s6 thành s3, s7 thành s4 và s5, s8 thành s7. File trở về `draft`, và Owner xác nhận lại |
| TST-PSIM-002, Bảng 3, Hình 2 và Bảng 5 | Dùng mã bước mới |

Theo Bảng 4, không file `expected/` nào phải đổi. Việc còn lại của T-1 là Owner xác nhận lại bảng kiểm 5g/3a.
