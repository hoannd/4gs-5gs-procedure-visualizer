# TST-PSIM-001 Báo cáo kiểm field trên bản Wireshark được pin

| Trường | Giá trị |
|---|---|
| Document ID | TST-PSIM-001 |
| Version | 0.1 |
| Status | Draft |
| Date | 2026-12-25 |
| Work package | R0-03 (`PSIM-11`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan) |

## 1. Tóm tắt

SAD-PSIM-001 dựa trên nhiều phát biểu về tshark, được kiểm trên bản 4.2.2. Báo cáo này chạy lại chúng trên bản pin 4.6.11, và trên 5.0.1 để cổng G0 có căn cứ. Nó cũng trả lời ba điểm mở OP-02, OP-03 và OP-04 của SAD, Bảng G5-2.

Bảng 1 nêu câu trả lời. Cách đọc: cột cuối dẫn tới mục có chi tiết.

**Bảng 1 - Kết quả theo điểm mở**

| Điểm mở | Câu trả lời | Mục |
|---|---|---|
| OP-02: các câu "Đã kiểm" có còn đúng không | Còn đúng, trừ cách đọc NAS message container của 5GS. Điểm này cần quyết định: ADR-PSIM-002 | 2, 3 |
| OP-03: dissector theo bản spec nào | 4.6.11 theo Release 18 ở mọi giao thức 3GPP chính. 5.0.1 theo Release 19, trừ GTPv2-C và PFCP | 4 |
| OP-04: CryptoMobile build được không, licence có hợp không | Build được và giải mã đúng. Licence của `nas-decipher` nên đổi: ADR-PSIM-003 | 5 |

Theo Bảng 1, bản pin 4.6.11 dùng được cho R0. Hai ADR đang ở trạng thái Proposed và chờ Owner.

## 2. Field, mã message và preference

Mục này so ba danh sách trong SAD với ba danh sách mà tshark tự in ra. Công cụ là `make field-check`. Nó đọc thẳng các bảng của Phụ lục Z.1 và Bảng C4-2, nên không có danh sách thứ hai để bị lệch.

Hình 1 vẽ cách công cụ làm việc.

```mermaid
flowchart LR
    Z["SAD Z.1 và Bảng C4-2"] --> CF["check_fields.py"]
    T["tshark -G fields, values, defaultprefs"] --> CF
    P["Trace tổng hợp, tạo trong mã"] --> CB["check_behavior.py"]
    W["tshark, sharkd, editcap trong image"] --> CB
    CF --> R{"Có điểm sai?"}
    CB --> R
    R -->|"Có"| E["Mã thoát 1, CI đỏ"]
    R -->|"Không"| O["Mã thoát 0"]
```

**Hình 1 - Hai phần của make field-check**

Theo Hình 1, cả hai phần chạy trong image, không cần mạng và không cần file trace. Bảng 2 nêu kết quả. Cách đọc: "Đổi nhãn" nghĩa là chỉ tên hiển thị đổi, còn tên field và kiểu giữ nguyên.

**Bảng 2 - Field, mã và preference trên hai bản**

| Danh sách | Số dòng | 4.6.11 | 5.0.1 |
|---|---|---|---|
| Field của Z.1 | 325 | Có đủ, đúng kiểu; 2 đổi nhãn | 319 có đủ; 6 đổi tên; 2 đổi nhãn như 4.6.11 |
| Mã message của Z.1 | 174 | Khớp hết | Khớp hết |
| Preference mặc định của Bảng C4-2 | 17 | Khớp hết | Khớp hết |

Theo Bảng 2, 4.6.11 không thiếu field nào. Hai field đổi nhãn là `frame.len` và `frame.cap_len`. Ngoài Z.1, các chương khác của SAD cũng nhắc tên field; tôi đã quét cả bộ, và mọi tên đó có trên 4.6.11.

Bảng 3 nêu sáu field đổi tên ở 5.0.1. Chúng cùng một nguyên nhân: Wireshark đổi tên dissector `isakmp` thành `ike`.

**Bảng 3 - Field đổi tên ở 5.0.1**

| Tên trên 4.6.11 | Tên trên 5.0.1 |
|---|---|
| `isakmp.ispi` | `ike.ispi` |
| `isakmp.rspi` | `ike.rspi` |
| `isakmp.exchangetype` | `ike.exchangetype` |
| `isakmp.messageid` | `ike.messageid` |
| `isakmp.flags` | `ike.flags` |
| `isakmp.notify.msgtype` | `ike.notify.msgtype` |

Theo Bảng 3, việc đổi tên chỉ chạm IKEv2, thuộc miền non-3GPP access. Các biến thể 4G và 5GS của R0 và R1 không dùng nó.

## 3. Hành vi của tshark và sharkd

Mục này kiểm cách các công cụ xử lý message, theo các câu "Đã kiểm" ở chương C.3 và C.4. Dữ liệu là các frame S1AP và NGAP tự tạo, dùng PLMN thử 001 01.

Bảng 4 nêu kết quả theo nhóm. Cách đọc: hai bản cho cùng kết quả ở mọi dòng.

**Bảng 4 - Hành vi trên 4.6.11 và 5.0.1**

| Mục SAD | Điều được kiểm | Kết quả |
|---|---|---|
| C.3.2 | `nas-eps.null_decipher` bật thì payload giống NAS bị đọc sai; byte ngẫu nhiên thì không | Như SAD |
| C.3.2, C.3.5 | Đổi nhãn header 2 thành 1 thì Wireshark đọc được NAS plain | Như SAD |
| Bảng C3-6 | NAS message container của 5GS | **Khác SAD**, xem ADR-PSIM-002 |
| C.3.6, C.3.8 | `--discard-all-secrets`; bảng `ikev2_decryption_table` và `esp_sa` | Như SAD |
| C.4.1 | tshark và sharkd đọc profile `psim` qua `-C` và `WIRESHARK_CONFIG_DIR` | Như SAD |
| C.4.3 | `frame.protocols` với hai chunk; ký tự nối U+001F; `-2` điền được field trỏ tới frame sau | Như SAD |
| C.4.5 | Mất căn hàng khi một PDU thiếu field; PDML tách được từng PDU | Như SAD |
| Bảng C4-3 | Các khoá trong câu trả lời của sharkd, gồm `ds` khi ghép mảnh | Như SAD |
| C.4.6 | `--disable-protocol` | Như SAD |
| C.10 | tshark từ chối `-2` trên pipe; `-M` đếm lại số frame từ 1; `dumpcap` in tên file vừa đóng | Như SAD; hai điểm sau được kiểm bằng tay |

Theo Bảng 4, chỉ một dòng khác. Hai chi tiết khi gọi công cụ cũng nên biết: sharkd không có tham số nào thì cần thêm `-` để đọc stdin; và trong bảng khoá của IKEv2, byte hex viết không có dấu nháy.

Tôi cũng chạy hai trace lab ngày 2026-12-25, của 4G và 5GS. Có ba kết quả:

- **NAS trong multipart của SBI đọc được.** SAD để ngỏ điểm này ở mục C.3.7. PDU Session Establishment Request và Accept hiện ra trong body `multipart/related`.
- **Hai bản Wireshark cho gần như cùng kết quả.** Tôi so 313 field của Z.1 trên mọi frame. Chỉ `_ws.expert.severity` và `_ws.expert.group` khác, ở năm frame: 5.0.1 thêm một cảnh báo.
- **Container đúng như trace tổng hợp.** Registration Request trong Security Mode Complete chỉ hiện khi preference bật.

Bảng 5 so các tỉ lệ thời gian mà chương C.4 dùng để chọn cách làm. Phép đo dùng 150 000 frame GTPv2 giống nhau, 237 byte mỗi frame, trên máy cloud bốn nhân; mỗi số là lần nhanh nhất trong ba lần.

**Bảng 5 - Thời gian đọc trace trên 4.6.11**

| Cách chạy | Thời gian | So với một lượt | SAD, trên 4.2.2 |
|---|---|---|---|
| Một lượt | 3,6 s | — | 2,9 s |
| Hai lượt, `-2` | 4,9 s | Chậm hơn 37 % | Chậm hơn khoảng 8 % |
| Tắt dissector của UDP | 1,1 s | Nhanh hơn 70 % | 2,0 s |
| Filter lấy 5 000 frame đầu | 3,2 s | Nhanh hơn 12 % | 2,5 s |
| `editcap -r` lấy 5 000 frame | dưới 0,1 s | — | Chưa đo |

Theo Bảng 5, mọi kết luận của chương C.4 vẫn đứng: filter không giảm được công giải mã, còn cắt file thì có. Trên 5 000 frame, đầu ra PDML là 231 MB và đầu ra field là 0,19 MB, nên lý do của AD-04 cũng đứng. Không nên dùng các số này để dự đoán thời gian thật; đó là việc của R0-15.

Ba thứ chưa được chạy lại ở đây: giải mã TLS bằng key log và `trace_id`, vì SAD bản 0.2 đã kiểm chúng trên 4.6.11; và giải mã NAS trên trace có mã hoá thật, vì trace lab dùng thuật toán null.

## 4. Dissector theo bản spec nào

Bảng 6 trả lời OP-03. Nguồn là lời ghi ở đầu file mã nguồn của từng dissector, trong gói mã nguồn chính thức. Cách đọc: lời ghi cho biết bản spec mà tác giả nhắm tới, không bảo đảm đã làm đủ mọi IE của bản đó.

**Bảng 6 - Bản spec của từng dissector**

| Giao thức | Spec | 4.6.11 | 5.0.1 |
|---|---|---|---|
| S1AP | TS 36.413 | 18.3.0 | 19.1.0 |
| X2AP | TS 36.423 | 18.2.0 | 19.1.0 |
| NAS-EPS | TS 24.301 | 18.7.0 | 19.6.0 |
| GTPv2-C | TS 29.274 | 18.7.0 | 18.7.0 |
| NGAP | TS 38.413 | 18.6.0 | 19.3.0 |
| XnAP | TS 38.423 | 18.6.0 | 19.4.0 |
| NAS-5GS | TS 24.501 | 18.11.0 | 19.8.0 |
| PFCP | TS 29.244 | 18.9.0 | 20.1.0 |
| RRC của LTE | TS 36.331 | 18.6.0 | 19.3.0 |
| RRC của NR | TS 38.331 | 18.6.0 | 19.4.0 |
| Diameter | Nhiều spec | Không có một phiên bản chung; từng phần của từ điển ghi riêng, từ Release 6 tới Release 15 | Như 4.6.11 |
| GTP-U, SBI, SIP, IKEv2 | TS 29.060, TS 29.500 và RFC | Không ghi một phiên bản chung | Như 4.6.11 |

Theo Bảng 6, 5.0.1 gần với Release 19 hơn hẳn. PSIM dùng Release 19 làm mốc, nên đây là lý do mạnh nhất để cổng G0 xét dòng 5.0. Cái giá đã biết là sáu field ở Bảng 3. Khi còn dùng 4.6.11, IE mới của Release 19 có thể hiện là "không nhận ra"; mục C.4.7 của SAD đã nêu cách xử lý.

## 5. CryptoMobile

Mục này trả lời OP-04. Tôi build CryptoMobile ở commit `0857cbbf140c05c54688bdb2076c25eb8f3ddb89` thành một wheel, trong một stage dựng từ image `worker-dev` có thêm trình biên dịch, rồi cài wheel vào `worker-dev`.

Bảng 7 nêu các phép thử, trên Python 3.14.6 của image, không có mạng.

**Bảng 7 - Phép thử với CryptoMobile và pycrate 0.8.1**

| Phép thử | Kết quả |
|---|---|
| Build năm phần mã C | Đạt, khi đặt `CC=gcc` và `LDSHARED="gcc -shared"`. Python của image mặc định tìm `clang` |
| Bộ test của CryptoMobile, gồm các vector thử của spec | Đạt cả 4 test |
| NAS-EPS: pycrate kiểm MAC và giải mã với thuật toán 1, 2 và 3 | Đúng bản rõ ở cả ba |
| NAS-5GS: như trên, với tham số bearer bằng 1 | Đúng bản rõ ở cả ba |
| MAC sai | Bị từ chối |

Theo Bảng 7, đường giải mã NAS của mục C.3.3 và C.3.4 chạy được. Message thử do chính CryptoMobile mã hoá, nên phép thử này kiểm cách ghép pycrate với CryptoMobile. Độ đúng của thuật toán dựa vào bộ test có vector của spec.

Về licence, phần đầu của các file CryptoMobile ghi GPL phiên bản 2, không có "trở lên". `tools/nas-decipher` đang ghi GPL-3.0, và hai bản này không gộp được. ADR-PSIM-003 đề xuất cách sửa.

## 6. Cách chạy lại

Bảng 8 nêu các lệnh để kiểm lại báo cáo này.

**Bảng 8 - Lệnh kiểm**

| Lệnh | Việc |
|---|---|
| `make image-worker-dev`, rồi `make field-check` | Kiểm bản pin; CI cũng chạy lệnh này |
| `make field-check ARGS="s1ap ngap.NAS_PDU"` | In riêng một giao thức hoặc một field, kèm tên gần giống khi thiếu |
| `make image-wireshark-next`, rồi `make field-check WS=5.0` | Kiểm 5.0.1. Lệnh này báo lỗi ở sáu field của Bảng 3; đó là kết quả đúng |

Tóm lại, R0 đi tiếp được trên 4.6.11. Hai việc chờ Owner là ADR-PSIM-002, nên có trước R0-08, và ADR-PSIM-003, nên có trước khi viết `nas-decipher`.
