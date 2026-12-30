# ADR-PSIM-047 Tương quan UE khi di động, và đo tương quan

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-047 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-30 |
| Work package | R1-10d (`PSIM-114`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả tám điểm ngày 2026-12-30 |
| Bản vá của SAD | Chưa làm; văn bản ở Mục 6 |
| Nguồn | SAD-PSIM-001 bản 1.20, mục C.6.3, C.6.4, C.6.5, G.3.3 và Z.2.7; ADR-PSIM-036, 040, 042 và 044; TS 23.401 bản 19.6.0, clause 5.3.3.1; TS 29.274 bản 19.6.0, clause 7.3.5; TS 23.502 bản 19.10.0, clause 4.2.2.2.2 và 5.2.2.2; file OpenAPI `TS29518_Namf_Communication` |

## 1. Bối cảnh

Stage S5 cho biết message nào thuộc về UE nào. Sau R1-10c, S5 đúng trên mọi trace lab, nhưng còn thiếu bốn phần của mục C.6.3 và C.6.4: UE đổi MME hoặc AMF, message nêu nhiều UE, timeline của node, và luật yếu ở lượt hai. Tài liệu này nêu cách mã làm bốn phần đó, và cách đo S5 khi trace có nhiều UE.

Khi làm, có tám điểm mà SAD để ngỏ. Tài liệu này nêu câu trả lời mà mã đang dùng. Owner đã duyệt cả tám điểm ngày 2026-12-30.

Cách kiểm: tôi chạy S1 đến S5 trên 18 trace của lab bằng Wireshark 4.6.11. Tôi làm lại phép thử với một bản sao của trace, có thuê bao khác nhưng dùng lại mọi số. Sau đó tôi đo S5 trên một file ghép 20 MB có 158 UE biết trước. Lab không có hai MME hay hai AMF, nên phần đổi node chỉ được thử bằng message giả.

Hình 1 vẽ trường hợp khó nhất, là một UE đổi MME khi đang idle. Cách đọc: mỗi ô là một nhóm message; nhãn trên cạnh là định danh chung của hai nhóm.

**Hình 1 - Các đường nối của một UE đổi MME**

```mermaid
flowchart LR
    OLD["Kết nối S1 ở MME cũ"] ---|"GUTI đầy đủ"| NEW["TAU Request ở MME mới"]
    NEW ---|"GUTI đầy đủ, trong TAU Request"| REQ["Context Request trên S10"]
    REQ ---|"Cùng giao dịch"| RSP["Context Response trên S10"]
    RSP ---|"IMSI"| HSS["S6a và S11 của MME mới"]
```

Theo Hình 1, GUTI đầy đủ là đường nối duy nhất giữa kết nối S1 mới và S10. IMSI trên S10 chỉ nối phần sau của hình. Vì vậy câu của SAD, "Context Response trên S10 mang IMSI", đúng nhưng chưa đủ.

## 2. Tám điểm đã duyệt

Bảng 1 nêu tám điểm. Cách đọc: cột "SAD nói" là điều có ở SAD 1.20; cột "Mã đang làm" là điều đã duyệt; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Tám điểm đã duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| H-1 | Khi đổi MME, IMSI trên S10 là đường nối | Thêm định danh `guti`, là GUTI đầy đủ có cả PLMN, group và code của MME. S5 so nó theo giá trị, ở mọi message NAS | Dễ |
| H-2 | Khi đổi AMF, message chuyển UE context mang SUPI | Thêm định danh `fiveg_guti`, làm như H-1. Tên của UE context giữa hai AMF cũng là một đường nối, và có thể là một SUPI | Dễ |
| H-3 | Message nhiều UE không dùng luật "cùng message" | Message này không thuộc UE nào và không nối gì. Nhưng nó vẫn kết thúc các số mà nó liệt kê, nếu có luật `expire` cho nó | Dễ |
| H-4 | Lượt hai dùng luật kề nhau về thời gian, và không gộp hai UE Context | Luật yếu chỉ chạy khi trace có đúng một UE. Luật phải nêu tên message ở trường `on` | Dễ |
| H-5 | Không nêu luật yếu nào | Có một luật yếu: `Nnrf_NFDiscovery`, khi node vừa gửi hoặc nhận một message của UE trong 1 giây trước đó. Response đi theo request | Dễ |
| H-6 | Không nêu BSF | Số của PCF binding nối request xoá với request đăng ký, và hết hiệu lực 1 giây sau khi xoá | Dễ |
| H-7 | Message của node có timeline riêng | S5 không ghi thêm file nào, vì `timeline.parquet` đã có các message này với `ue` rỗng. `psim correlate --nodes` liệt kê chúng theo node. `correlation.json` có thêm hai số đếm: `node_messages` và `weak_links` | Dễ |
| H-8 | Đo tương quan trên trace có nhãn | `make accuracy LARGE_MB=20` tạo file ghép, lấy nhãn từ nhãn đã xác nhận của hai trace 3a, rồi đo | Dễ |

Theo Bảng 1, không điểm nào đổi lược đồ. H-1 và H-2 là hai điểm chính. H-4 là điểm cẩn thận nhất: nó chấp nhận thiếu liên kết, để không bao giờ nối nhầm UE.

Lý do của năm điểm khó thấy:

- **H-1.** Theo TS 23.401, clause 5.3.3.1, UE gửi GUTI cũ trong TAU Request, và MME mới gửi nguyên message đó tới MME cũ. TS 29.274, clause 7.3.5, đặt nó trong Context Request. Số ngắn `m_tmsi` thì không dùng được, vì hai MME có thể cấp cùng một số.
- **H-2.** Theo TS 23.502, clause 4.2.2.2.2, AMF mới gửi cả Registration Request tới AMF cũ. Trên SBI, tên của UE context là 5G-GUTI hoặc SUPI. Dạng chữ của 5G-GUTI ở đó khác dạng trong NAS, nên NAS bên trong là thứ nối hai phía.
- **H-3.** Một message Reset trả lại nhiều số cùng lúc. Nếu S5 bỏ qua nó, UE kế tiếp nhận lại số cũ sẽ bị gộp nhầm.
- **H-4.** Khi trace có hai UE, thời gian không cho biết UE nào là nguyên nhân. Mục C.6.5 của SAD cũng nói vậy về message tới NRF.
- **H-6.** Lệnh xoá binding không có SUPI. Trước đây nó là message của node, dù nó thuộc về phiên của UE.

## 3. Kết quả

Mục này nêu ba phép đo. Phép đầu dùng trace lab, phép thứ hai dùng file ghép, và phép thứ ba bỏ từng nhóm luật để biết nhóm nào giữ kết quả.

Bảng 2 nêu kết quả trên trace lab. Cách đọc: "Trộn" là số context có message của cả trace gốc và bản sao.

**Bảng 2 - Kết quả trên 18 trace lab**

| Phép thử | Số UE đúng | Trộn | Mâu thuẫn |
|---|---|---|---|
| Từng trace, gồm handover X2 và S1 (4g/6a, 8a, 9a) | 18 trên 18 trace | 0 | 0 |
| Từng trace, kèm bản sao dùng lại mọi số | 18 trên 18 trace | 0 | 0 |

Theo Bảng 2, luật mới không làm hỏng trace nào. So với golden hiện có, ba trace có thêm message của UE và không trace nào mất message. `5g/2a` thêm bốn message: hai của lệnh xoá binding, và hai của lần tìm AUSF, là liên kết yếu. `long/5g/one-ue` và `long/5g/three-ues` thêm các message của lệnh xoá binding.

Bảng 3 nêu kết quả trên file ghép: 20,1 MB, 100.883 frame, 42.897 message. Cách đọc: cột "Mức" là mức của bảng G3-5 trong SAD.

**Bảng 3 - Độ đúng của S5 trên file ghép 20 MB**

| Phép đo | Kết quả | Mức | Đạt |
|---|---|---|---|
| UE Context gộp sai | 0 trên 158 | 0 % | Có |
| UE bị tách | 0 trên 158 | Dưới 5 % | Có |
| Message của UE bị bỏ sót | 0 trên 11.771 | Chỉ báo cáo | Không áp dụng |
| Message của node bị gán cho UE | 0 trên 31.126 | Chỉ báo cáo | Không áp dụng |

Theo Bảng 3, S5 đạt cả hai mức. Trên hai trace golden có nhãn, kết quả cũng là 0 trên 2 cho mỗi mức. File ghép chỉ gồm các bản sao của 3a, nên nó thử việc dùng lại số khi có nhiều UE, chứ không thử handover.

Bảng 4 nêu kết quả khi bỏ từng nhóm luật, trên cùng file ghép.

**Bảng 4 - Kết quả khi bỏ một nhóm luật**

| Nhóm bị bỏ | UE Context gộp sai | UE bị tách | Mâu thuẫn |
|---|---|---|---|
| Không bỏ gì | 0 | 0 | 0 |
| `assign` | 20 | 59 | 1.003 |
| `expire` và `replace` | 0 | 0 | 0 |
| Cả ba loại | 79 | 118 | 1.180 |
| Luật của GUTI và 5G-GUTI (H-1, H-2) | 0 | 0 | 0 |

Theo Bảng 4, phép đo phân biệt được luật tốt và luật thiếu: bỏ `assign` thì sai ngay. Dòng cuối cho thấy file ghép không chứng minh được H-1 và H-2. Hai điểm đó chỉ dựa vào message giả.

## 4. Các phương án khác

Bảng 5 nêu các phương án không chọn. Cách đọc: mỗi dòng là một phương án cho một điểm của Bảng 1.

**Bảng 5 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| H-1 | Chỉ dùng IMSI trên S10 | Kết nối S1 mới không có IMSI, nên UE bị tách |
| H-3 | Gán message cho mọi UE mà nó nêu | Timeline chỉ có một UE cho mỗi message; lược đồ phải đổi |
| H-4 | Nối với UE gần nhất về thời gian | Hai UE hoạt động cùng lúc thì kết quả là đoán |
| H-7 | Ghi thêm một file cho mỗi node | Cùng dữ liệu ở hai chỗ |

Theo Bảng 5, H-4 có thể nới về sau, khi có nhãn để đo số liên kết yếu sai.

## 5. Hệ quả và giới hạn

Phần này nêu điều người dùng của S5 cần biết trước khi tin kết quả.

- `ENGINE_REV` của S5 lên 4, nên mọi trace có `correlation_rev` mới. Owner cho cập nhật `expected/` ngày 2026-12-30, cùng pull request với mã.
- Lab chưa có trace đổi MME, đổi AMF, và handover của 5GS. Khi có trace thật của lab, phải chạy lại phép thử.
- S4 chưa gắn cờ `multi_ue` và chưa đọc message Reset. Đó là việc của R1-08e. Cho tới lúc đó, H-3 chỉ chạy trong test, và R1-08e phải thêm luật `expire` cho Reset.
- NAS bị mã hoá thì không thấy GUTI được cấp. Khi đó H-1 và H-2 chỉ còn GUTI mà UE tự gửi.
- UE có thể gửi một GUTI cũ mà mạng đã cấp cho UE khác. Một đến ba message đầu có thể vào nhầm context, cho tới khi mạng hỏi IMSI.
- Trace chỉ có S1-MME thì handover S1 có thể tách UE làm hai, vì luật nối TEID cần thấy cả S1AP và GTPv2-C.
- `guti`, `fiveg_guti` và `ue_context_id` nói tới một thuê bao. R1-13a phải che chúng.

Vì các giới hạn trên, kết quả của phần đổi MME và AMF nên được xem là "đã thử bằng message giả", không phải "đã chứng minh trên trace".

## 6. Văn bản cần đổi trong SAD

Bảng 6 nêu các câu cần đổi, để người viết bản vá SAD chép vào. Cách đọc: "Thêm" nghĩa là giữ câu cũ và viết câu mới ngay sau nó.

**Bảng 6 - Câu cần đổi trong SAD**

| Điểm | Vị trí | Đổi thành |
|---|---|---|
| H-1 | Bảng C6-4, dòng "Đổi MME", cột "Đường nối" | Thêm: "GUTI đầy đủ trong TAU Request nối kết nối S1 mới với S10" |
| H-2 | Bảng C6-4, dòng "Đổi AMF", cột "Đường nối" | Thêm: "5G-GUTI trong Registration Request nối kết nối N2 mới với message đó" |
| H-3 | Bảng C6-4, dòng "Message chứa nhiều UE", cột "Đường nối" | Thêm: "Message không thuộc UE nào, nhưng vẫn kết thúc các số mà nó liệt kê" |
| H-4, H-5 | Mục C.6.3, sau đoạn về lượt hai | Thêm: "Lượt hai chỉ chạy khi trace có một UE. Luật `adjacent` phải nêu tên message ở `on`." |
| H-7 | Mục C.6.3, sau câu "hiện ở một timeline riêng của node" | Thêm: "Timeline này được dựng khi đọc, từ các dòng có `ue` rỗng." |
| H-7 | Mục Z.2.8, `correlation.json`, phần `quality` | Thêm hai số đếm tuỳ chọn `node_messages` và `weak_links` |
| H-8 | Mục G.3.3 | Thêm: "Phép đo thứ hai dùng một trace ghép có UE biết trước, bằng `make accuracy LARGE_MB=20`." |
| H-1, H-2 | Bảng Z1 của NAS-EPS và NAS-5GS | Thêm `e212.gummei.mcc`, `e212.gummei.mnc`, `e212.guami.mcc`, `e212.guami.mnc` |

Theo Bảng 6, bản vá chỉ thêm câu. Pull request của bản vá phải bỏ bốn field của ADR này ở `_NEW_FIELDS` của `packages/psim_adapters/test/test_protocol_adapters.py`, nếu không `make check` báo lỗi.
