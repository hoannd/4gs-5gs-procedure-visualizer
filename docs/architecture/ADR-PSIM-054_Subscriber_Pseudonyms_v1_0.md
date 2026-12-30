# ADR-PSIM-054 Giá trị giả của định danh thuê bao, và bí mật của từng trace

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-054 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-30 |
| Work package | R1-13a (`PSIM-123`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả tám điểm ngày 2026-12-30 |
| Bản vá của SAD | Chưa làm; văn bản ở Mục 7 |
| Nguồn | SAD-PSIM-001 bản 1.21, mục C.9.1 đến C.9.4, C.3.9, G.1.3 và G.2.4; IMP-PSIM-001 bản 1.7, W-6 ở Bảng 39 và Bảng 45; ADR-PSIM-035, 041, 042 và 047; TS 36.413 bản 19.2.0, clause 9.2.3.10; TS 38.413 bản 19.4.0, clause 9.3.1.54 và 9.3.3.23 |

## 1. Bối cảnh

Evidence Pack mặc định không được chứa danh tính của thuê bao. PSIM thay mỗi định danh thật bằng một giá trị giả. Cùng một IMSI phải cho cùng một giá trị giả trong một trace, và một giá trị khác ở trace khác. Muốn vậy, mỗi trace cần một bí mật riêng.

SAD đã nêu cách làm chung ở mục C.9. IMP giao cho R1-13a ba việc: danh mục định danh, ánh xạ, và nơi giữ bí mật. IMP đòi Owner duyệt nơi giữ bí mật trước khi viết mã. Hướng ở W-6 đã được đồng ý: một file quyền 0600 ở `/data/keys`, xoá cùng trace. Tài liệu này nêu chi tiết, và những điểm mà SAD để ngỏ. Owner đã duyệt cả tám điểm trước khi mã được viết.

Cách kiểm: tôi đọc 21 trace lab bằng tshark 4.6.11 của bản pin. Tôi tìm các giá trị thật của SIM thử ở mọi field, dưới dạng văn bản và dạng byte. Tôi cũng chạy thử công thức của ánh xạ bằng một script ngắn.

Hình 1 vẽ đường đi của một giá trị. Cách đọc: đi từ trên xuống; mã P là điểm ở Bảng 1.

**Hình 1 - Từ định danh thật tới giá trị giả**

```mermaid
flowchart TD
    V["Định danh thật trong một field"] --> C["Danh mục cho biết loại định danh. P-6"]
    C --> N["Đưa về một dạng chung cho mọi giao thức. P-3"]
    S["Bí mật của trace, chỉ worker đọc. P-1"] --> H["HMAC-SHA256"]
    N --> H
    H --> F["Giá trị giả, cùng độ dài. P-3, P-4, P-5"]
    F --> O["Ghi lại theo dạng của field"]
```

Theo Hình 1, bí mật chỉ đi vào một bước, và không đi ra. Không có bảng tra nào từ giá trị thật sang giá trị giả.

## 2. Quyết định

Bảng 1 nêu tám điểm. Cách đọc: cột "SAD nói" là điều có ở SAD 1.21; cột "Quyết định" là điều Owner đã duyệt; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Tám điểm đã duyệt**

| Mã | SAD nói | Quyết định | Đổi về sau |
|---|---|---|---|
| P-1 | C.9.4: bí mật nằm trong Key Store. Key Store tới R2 mới có | 32 byte ngẫu nhiên, ở `/data/keys/pseudonyms/<mã băm của trace>.secret`. File có quyền 0600, thư mục có quyền 0700, **chưa mã hoá**, cho cả trace `real`. Bí mật có port riêng, nên không lệnh `psim key` nào thấy nó. Ở R2, nó chuyển vào Key Store | Dễ |
| P-2 | Bí mật được xoá cùng trace. Không nêu lúc tạo và lúc mất | S9 tạo bí mật khi trace cần giá trị giả lần đầu. `psim backup` không chép nó. Nếu bí mật mất mà trace đã có pack `pseudonymized`, S9 dừng. Người dùng phải yêu cầu bí mật mới, và việc đó vào audit log | Dễ |
| P-3 | Hàm băm có khoá, rồi định dạng lại | HMAC-SHA256 trên loại định danh và dạng chung của nó. IMSI, SUPI, MSIN và SUCI không che của một người dùng chung một dạng, nên cho cùng các chữ số giả. Mục 3 nêu từng loại | Khó: pack đã xuất bản giữ giá trị cũ |
| P-4 | Thay mã cell. Không nói gì về mã của trạm | Thay cả mã của eNB và gNB, vì nó là phần đầu của mã cell và cũng chỉ ra vị trí. Hai cell của một trạm vẫn có chung mã trạm giả | Khó, như P-3 |
| P-5 | Địa chỉ của UE nằm trong một dải do Admin cấu hình. Không nêu dải mặc định | Mặc định `248.0.0.0/5` cho UE và `240.0.0.0/5` cho node; IPv6 là `2001:db8::/32` và `3fff::/20`. Mạng thật không dùng các dải này | Dễ |
| P-6 | Danh mục nằm ở `content/adapters/` | Một file `privacy.yaml`. Mỗi định danh mà adapter khai phải có trong file: che, hoặc giữ. Thiếu một định danh thì `make check` trượt | Dễ |
| P-7 | Bảng C9-2 | Thêm các field ở Bảng 3 | Dễ |
| P-8 | Bảng C9-1, loại F: xoá "key và vector xác thực" | Xoá mọi key, gồm K và OPc. Giữ RAND, AUTN, RES và XRES, vì chúng là nội dung của bước xác thực và không cho biết key | Dễ, trừ pack đã xuất bản |

Theo Bảng 1, P-1, P-2 và P-8 cần đọc kỹ nhất. P-1 và P-2 quyết định ai có thể nối giá trị giả với người thật. P-8 làm nhẹ một luật của SAD.

**Vì sao chưa mã hoá mà vẫn nhận trace `real` (P-1).** ADR-PSIM-035 từ chối key log của trace `real`, vì key log mở được nội dung mà trace đang che. Bí mật này thì khác: ai đọc được `/data/keys` cũng đọc được `/data/vault`, nơi trace thật có sẵn IMSI. Khi trace còn, bí mật không cho thêm điều gì. Nó chỉ nguy hiểm khi trace đã bị xoá mà nó còn.

**Vì sao không sao lưu (P-2).** Một PLMN có tối đa 10 tỉ IMSI. Tôi đã đo: một nhân CPU tính khoảng 0,68 triệu HMAC mỗi giây với mã Python, tức khoảng 4 giờ cho 10 tỉ. Ai có bí mật và một pack thì tìm lại được IMSI thật. Nếu bí mật nằm trong bản sao lưu, việc xoá trace không còn cắt được đường này cho tới khi bản sao lưu xoay vòng. Cái giá: sau khi phục hồi máy chủ, pack mới của một trace cũ có giá trị giả khác pack cũ.

## 3. Cách thay từng loại

Mục này nêu kết quả của P-3, P-4 và P-5 cho từng loại định danh. Bảng 2 là quy tắc. Cách đọc: "Dạng chung" là đầu vào của HMAC; hai field có cùng dạng chung sẽ có cùng giá trị giả.

**Bảng 2 - Quy tắc cho từng loại định danh**

| Loại | Dạng chung | Phần giữ | Phần thay |
|---|---|---|---|
| IMSI, SUPI, MSIN, SUCI không che | Toàn bộ chữ số của IMSI | MCC và MNC | Mọi chữ số của MSIN |
| SUCI có che | Byte đầu ra của scheme | Scheme, PLMN, routing indicator | Đầu ra của scheme |
| MSISDN, GPSI | Số E.164 đầy đủ | Mã quốc gia | Phần còn lại |
| IMEI, IMEISV, PEI | 14 chữ số đầu | Không giữ gì | Mọi chữ số; số kiểm tra của IMEI được tính lại |
| M-TMSI, 5G-TMSI | Số 32 bit | MME hoặc AMF trong GUTI | 32 bit |
| Mã cell, mã trạm | Dãy bit của mã | Độ dài | Mọi bit, theo cách giữ phần đầu chung |
| Địa chỉ IP của UE | Địa chỉ | Không giữ gì | Cả địa chỉ, trong dải của P-5 |
| Địa chỉ IP của node | Địa chỉ | Không giữ gì | Cả địa chỉ, trong dải của P-5 |

Theo Bảng 2, một IMEI 15 số và một IMEISV 16 số của cùng một máy cho cùng 14 số giả đầu. Người xem vẫn thấy đó là một thiết bị.

Ba quy tắc cần giải thích thêm:

- **MNC dài hai hay ba chữ số.** PSIM lấy độ dài này từ PLMN mà tshark đọc được trong trace, và dùng một độ dài cho mỗi PLMN. Khi không biết, nó coi MNC có hai chữ số. Khi đó chữ số thứ ba bị thay, và không chữ số nào của thuê bao bị lộ.
- **Giữ phần đầu chung của mã cell.** Mỗi bit giả phụ thuộc vào các bit thật đứng trước nó. Vì vậy PSIM không cần biết mã gNB dài bao nhiêu bit. Phép thử cho thấy ánh xạ là một đối một trên cả 65.536 giá trị 16 bit.
- **Hai giá trị thật cho cùng một giá trị giả.** Với IMSI, một trace có 10.000 thuê bao có xác suất khoảng 0,5% có một cặp trùng. Với TMSI là khoảng 1%. Một pack chỉ có vài định danh, nên xác suất trong một pack gần bằng không. Khi hai giá trị thật trong một pack vẫn trùng nhau, S9 phải dừng.

## 4. Danh mục: những chỗ SAD chưa nêu

Mục này là kết quả của việc tìm trên 21 trace lab. Bảng C9-2 của SAD phủ phần lớn định danh, nhưng thiếu các chỗ ở Bảng 3. Cách đọc: cột "Thấy ở lab" cho biết giá trị đã có trong trace, hay chỉ có tên field trên bản pin.

**Bảng 3 - Field cần thêm vào danh mục**

| Nội dung | Field hoặc đường dẫn | Thấy ở lab | Cách xử lý |
|---|---|---|---|
| Bản chép của IMSI và TMSI do Wireshark tự thêm | `e212.assoc.imsi`, `3gpp.tmsi` | Có | Như IMSI, TMSI |
| IMSI và IMEI của PFCP | `e212.imsi`, `pfcp.user_id.imei` | Có | Như IMSI, IMEI |
| IMEI trên S6a, có 14 chữ số | `diameter.IMEI` | Có | Như IMEI |
| IMEISV đã che một phần | `s1ap.Masked_IMEISV`, `ngap.MaskedIMEISV` | Có | Thay theo IMEISV giả; giữ bốn số đã che |
| Địa chỉ callback và path của SBI có SUPI | `callbackReference`, `deregCallbackUri`, `notificationUri`, `monitoredResourceUris`; `http2.headers.path`, `http2.headers.location` | Có | Thay SUPI bên trong |
| Mã cell trong S1AP, RRC và JSON | `s1ap.CellIdentity`, `lte-rrc.cellIdentity`, `nrCellId` | Có | Như mã cell |
| Mã trạm | `s1ap.macroENB_ID`, `ngap.gNB_ID` | Có | Theo P-4 |
| Số rút ra từ định danh, để tính lúc paging | `s1ap.UEIdentityIndexValue`, `ngap.uEIdentityIndexValue` | Không | Ghi đè bằng một mẫu cố định |
| K và OPc của SIM, trong câu trả lời của UDR | `encPermanentKey`, `encOpcKey` | Có | Xoá, ở mọi chế độ |
| Key của phiên | `diameter.KASME`; `kausf`, `kseaf` trong JSON; `s1ap.SecurityKey`, `ngap.SecurityKey` | Có | Xoá, ở mọi chế độ |
| Key trong handover 4G | `s1ap.nextHopParameter` | Có | Xoá, ở mọi chế độ |
| Key khi đổi MME, và trong handover 5GS | `gtpv2.mm_context_kasme`, `gtpv2.mm_context_nh`, `ngap.nextHopNH` | Không | Xoá, ở mọi chế độ |

Theo Bảng 3, dòng về K và OPc quan trọng nhất. Trong lab, UDR gửi hai giá trị này ở dạng đọc được. Nếu message đó vào một pack, cả chế độ `raw` cũng làm lộ khoá gốc của SIM. SAD mới nêu key của phiên.

Danh mục cũng gán loại cho các định danh mà S5 dùng để nối message: `guti`, `fiveg_guti`, `ue_context_id`, `supi_or_suci` và `callback_uri`. Lớp quét thứ hai của R1-13c cần chúng.

Việc tìm này còn cho thấy một điều cho R1-13c. Nhiều field mang thời gian tuyệt đối, như `pfcp.recovery_time_stamp`, `ngap.timeStamp`, `gsm_a.dtap.time_zone_time`, header `date` và `ueLocationTimestamp`. Mã UUID mà Open5GS tạo và `diameter.Session-Id` cũng chứa thời điểm tạo. Nếu chỉ dịch thời gian của frame, người đọc vẫn suy ra được giờ thật. Danh mục sẽ có một loại riêng cho các field này; cách dịch thuộc R1-13c.

## 5. Các phương án khác

Bảng 4 nêu các phương án không chọn. Cách đọc: mỗi dòng là một phương án cho một điểm của Bảng 1.

**Bảng 4 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| P-1 | Cột trong PostgreSQL | Bản sao lưu của database chép cả bí mật. Container `api` cũng đọc được nó |
| P-1 | Một bí mật chung cho cả hệ thống, bí mật của trace được tính từ đó | Không xoá được bí mật của riêng một trace |
| P-1 | Chờ Key Store ở R2 | Trace thật vào ở R1-24a, và mọi pack của R1 phải qua bộ lọc |
| P-2 | Sao lưu bí mật cùng `/data/keys` | Bản sao lưu giữ đường nối về người thật sau khi trace đã bị xoá |
| P-3 | Mã hoá giữ nguyên định dạng, không bao giờ trùng | Ai có bí mật thì giải ngược được ngay. SAD đã chọn hàm băm |
| P-4 | Chỉ thay mã cell | Mã trạm vẫn cho biết vị trí, và cell không còn khớp với trạm của nó |
| P-5 | Dải `10.0.0.0/8` hoặc `100.64.0.0/10` | Mạng thật dùng các dải này, nên người xem dễ tưởng là địa chỉ thật |
| P-8 | Xoá cả RAND, AUTN, RES và XRES | Đúng chữ của SAD, nhưng popup của bước xác thực gần như trống |

Theo Bảng 4, phương án thay thế đáng cân nhắc nhất là ở P-8. Nó an toàn hơn, và làm mất giá trị học tập của các biến thể 1a và 1b.

## 6. Hệ quả, giới hạn và một việc còn thiếu

Phần này nêu điều xảy ra sau quyết định.

- **Chưa có lệnh xoá trace.** SAD có trạng thái `purged`, nhưng không work package nào của R1 làm lệnh xoá. R1-13a chỉ có thể viết hàm xoá bí mật; chưa có gì gọi nó. Owner đã đồng ý ngày 2026-12-30 thêm một work package nhỏ cho lệnh xoá trace vào R1, xong trước R1-24a, vì trace thật có hạn giữ 6 tháng.
- Chưa có lệnh nào yêu cầu bí mật mới. R1-13a viết use case của việc đó; lệnh `psim` tới cùng R1-13d, khi S9 bắt đầu dùng bí mật.
- Chưa có lệnh `psim backup`. Work package làm lệnh đó phải bỏ qua `/data/keys/pseudonyms/`.
- R1-13a không đổi pack nào. Pack của trace lab vẫn là `raw` cho tới R1-13d.
- Phép thử golden cần kết quả lặp lại được. Nó sẽ đặt sẵn một bí mật thử vào thư mục dữ liệu tạm. Chương trình không có option nào để chọn bí mật.
- Lab chưa có MSISDN, SUCI có che, IPv6 và message Paging mang số ở Bảng 3. Các loại này chỉ được thử bằng giá trị tự tạo.
- Dữ liệu đã thay vẫn có thể là dữ liệu cá nhân theo luật, như SAD đã nêu ở đầu chương C.9.

Các giới hạn này không chặn R1-13a, nhưng lệnh xoá trace phải có trước khi nhận trace thật.

## 7. Văn bản cần đổi trong SAD

Bảng 5 nêu các câu cần đổi. Cách đọc: "Thêm" nghĩa là giữ câu cũ và viết câu mới ngay sau nó.

**Bảng 5 - Câu cần đổi trong SAD**

| Điểm | Vị trí | Đổi thành |
|---|---|---|
| P-1 | Mục C.9.4, đoạn "Bí mật của trace được xoá cùng trace" | Thêm: "Ở R1, bí mật là một file quyền 0600 ở `/data/keys/pseudonyms/`, chưa mã hoá. Từ R2, nó nằm trong Key Store." |
| P-2 | Mục G.2.4, Bảng G2-6, dòng `/data/keys` | Thêm: "trừ `/data/keys/pseudonyms/`, không được sao lưu". Cột "Mất thì sao": "pack mới của trace có giá trị giả khác pack cũ" |
| P-3 | Mục C.9.4, sau Hình C9-2 | Thêm quy tắc của Bảng 2 |
| P-4 | Bảng C9-2, dòng "Mã cell" | "Mã cell, mã eNB và mã gNB"; "Thay bằng mã giả; cùng độ dài; hai cell của một trạm giữ chung mã trạm giả" |
| P-5 | Bảng C9-2, dòng "Địa chỉ IP của UE" và "Địa chỉ IP của node" | Thêm dải mặc định của P-5 |
| P-6 | Mục C.9.4, câu "Danh mục field là dữ liệu" | Thêm: "File là `content/adapters/privacy.yaml`. CI cũng kiểm rằng mọi định danh của adapter có trong danh mục." |
| P-7 | Bảng C9-2, và các bảng của Phụ lục Z.1 | Thêm các field ở Bảng 3 |
| P-8 | Bảng C9-1, loại F | Tên: "Key". Ví dụ: thêm K và OPc trong câu trả lời của UDR. Thêm câu: "RAND, AUTN, RES và XRES được giữ." |

Theo Bảng 5, phần lớn thay đổi nằm ở chương C.9. Bản vá SAD sẽ là một pull request riêng, gom cùng các ADR khác.
