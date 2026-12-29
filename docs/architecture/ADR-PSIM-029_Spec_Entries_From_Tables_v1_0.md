# ADR-PSIM-029 Sinh Spec Entry từ bảng của spec

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-029 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-29 |
| Work package | R1-15d (`PSIM-132`): các điểm N. R1-15e (`PSIM-133`): các điểm T, thêm ở bản 0.2 |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả mười bốn điểm ngày 2026-12-29 |
| Bản vá của SAD | Văn bản ở Bảng 5 và Bảng 10; gom vào một bản vá chung, không sửa SAD ở pull request này |
| Nguồn | SAD-PSIM-001 bản 1.18, mục D.5.2, D.5.5, D.5.6 và D.5.7; ADR-PSIM-028; TS 24.301 V19.8.0; TS 24.501 V19.9.0; TS 29.274 V19.6.0; TS 29.244 V19.6.0; TS 29.272 V19.6.0; TS 29.212 V19.1.0; TS 29.214 V19.3.0 |

## 1. Bối cảnh

Spec của NAS không có dạng máy đọc. Mỗi message có một bảng trong file Word, và mỗi dòng của bảng là một IE. R1-15d viết bộ đọc các bảng đó và ghép nó vào khung của ADR-PSIM-028. Mục 2 đến Mục 5 nêu sáu điểm mà SAD để ngỏ. Mục 6 làm việc tương tự cho GTPv2-C, PFCP và Diameter, ba họ của R1-15e, với tám điểm. Owner đã duyệt cả mười bốn điểm ngày 2026-12-29.

Cách tìm ra: tôi chạy bộ đọc trên hai file Word trong kho spec, rồi so từng message với pycrate 0.8.1. Để biết một IE có từ release nào, tôi đọc thêm bản cuối của mỗi release từ 15 tới 18. Mọi con số dưới đây là kết quả của các lần chạy ngày 2026-12-29.

Hình 1 vẽ cách một bảng thành một entry. Cách đọc: đi từ trên xuống; mã N là điểm ở Bảng 1.

```mermaid
flowchart TB
    WORD["File Word của TS 24.301 và TS 24.501"] --> FIND["Tìm bảng theo clause và mức của heading - N-2"]
    LIST["generators/layer3.yaml"] --> FIND
    FIND --> ROW["Mỗi dòng của bảng thành một IE - N-3"]
    ROW --> CMP{"Khớp pycrate về IEI, format và thứ tự? - N-4"}
    CMP -->|"Có"| ENTRY["Entry trong thư mục generated"]
    CMP -->|"Không"| WHY{"Có lý do trong differences/layer3.yaml?"}
    WHY -->|"Có"| ENTRY
    WHY -->|"Không"| STOP["Dừng, in chỗ lệch"]
    ENTRY --> BUILD{"Mỗi message của adapter có entry? - N-5"}
    BUILD -->|"Không"| ERR["content-build báo lỗi"]
    BUILD -->|"Có"| OUT["publish/spec"]
```

**Hình 1 - Từ bảng của NAS tới Spec Entry**

Hình 1 có hai chỗ dừng. Chỗ thứ nhất bắt lỗi đọc bảng. Chỗ thứ hai bắt message bị quên.

## 2. Quyết định

Bảng 1 nêu sáu điểm. Cách đọc: cột "Mã đang làm" là điều đã duyệt; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Sáu điểm đã duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| N-1 | Bảng Z3-3: `nas-eps.DetachRequest` và `nas-eps.DetachAccept`, mỗi tên một message | TS 24.301 có hai bảng khác nhau cho mỗi message này, theo bên bắt đầu detach. Có bốn entry, khoá thêm đuôi `.UEOriginating` hoặc `.UETerminated`. Tên message trong adapter và signature không đổi | Vừa |
| N-2 | Đọc bảng từ file của spec | Bảng thuộc về message theo mức của heading, không theo số. TS 24.501 có một heading ghi sai số trong clause 8.2.27 | Dễ |
| N-3 | `condition` giữ điều kiện ở dạng tham chiếu | Với presence `C`, `condition` là clause nêu điều kiện, ví dụ `clause 8.2.1.2`. IEI giữ dạng của spec, ví dụ `F-` hoặc `50` | Dễ |
| N-4 | So danh sách IE với pycrate | So ba thứ: IEI, format cùng độ dài cố định, và thứ tự các IE bắt buộc. Không so tuỳ chọn với có điều kiện, vì pycrate không phân biệt | Dễ |
| N-5 | Không nói khi thiếu entry thì sao | Build báo lỗi `meaning-spec` khi một họ message đã có entry sinh ra mà một message của adapter lại không có. Họ chưa có bộ sinh thì chưa bị kiểm | Dễ |
| N-6 | Không nói về IE chứa bảng riêng | Khi clause của một IE có bảng nội dung riêng, các dòng của bảng đó là `children` của IE. Hiện chỉ có một IE như vậy, trong Registration accept | Dễ |

Theo Bảng 1, điểm đáng đọc kỹ nhất là N-1. Message Index chỉ biết `nas-eps.DetachRequest`, nên khi mở tab Spec, S8 ở R1-15g phải chọn một trong hai entry. Thông tin để chọn đã có: chiều gửi của message với Detach Request, và message đi trước với Detach Accept. Với 5GS không có việc này, vì spec đã cho bốn mã message khác nhau.

## 3. Kết quả đã đo

Bảng 2 đếm các entry đã sinh. Cách đọc: mỗi dòng là một tài liệu; M, O và C là ba giá trị của presence.

**Bảng 2 - Entry sinh từ bảng của NAS**

| Nguồn | Message | IE | M | O | C | IE có clause |
|---|---|---|---|---|---|---|
| TS 24.301 V19.8.0 | 37 | 432 | 178 | 252 | 2 | 432 |
| TS 24.501 V19.9.0 | 33 | 511 | 171 | 338 | 2 | 511 |
| Tổng | 70 | 943 | 349 | 590 | 4 | 943 |

Theo Bảng 2, mọi IE đều có clause. SAD ước lượng khoảng 60 entry cho NAS; số thật là 70. EMM information nằm trong 70 entry này, dù chưa có trong Bảng Z3-3, vì pull request 184 thêm nó vào adapter.

Bảng 3 nêu kết quả của phép so với pycrate. Cách đọc: mỗi dòng là một nhóm lý do trong `differences/layer3.yaml`.

**Bảng 3 - Chỗ lệch với pycrate**

| Lý do | Số chỗ |
|---|---|
| IE mới ở Release 19 | 38 |
| IE mới ở Release 18 | 46 |
| IE mới ở Release 17 | 27 |
| IE mới ở Release 16 | 14 |
| IE có từ Release 15 hoặc trước đó, pycrate thiếu | 2 |
| IE mà pycrate ghi sai IEI | 6 |
| Cùng octet, pycrate chia field khác: Service request của EPS | 1 |
| Tổng | 134 |

Theo Bảng 3, 125 trong 134 chỗ lệch là IE của release mới hơn pycrate. IE nào có cùng IEI ở hai bên thì cùng format và cùng độ dài cố định, nên bộ đọc đọc bảng đúng. Sáu IEI sai của pycrate là điều cần nhớ khi dùng pycrate để giải mã NAS; sản phẩm dùng tshark, nên không bị ảnh hưởng.

## 4. Phương án khác

Bảng 4 nêu phương án khác của các điểm có lựa chọn thật.

**Bảng 4 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| N-1 | Một entry cho mỗi tên, gộp hai bảng | Presence của IE sẽ sai cho một trong hai chiều |
| N-1 | Đổi tên message trong adapter thành bốn tên | Phải sửa Bảng Z3-3, signature và golden; mã message của spec chỉ có một |
| N-4 | Chỉ so danh sách tên IE | pycrate dùng tên viết tắt riêng, nên phải lập bảng tên bằng tay |
| N-5 | Kiểm bằng một test riêng cho NAS | Người thêm message vào adapter chỉ biết khi chạy CI, và mỗi họ cần một test |

Theo Bảng 4, phương án gộp ở N-1 đơn giản nhất cho mã, nhưng làm sai nội dung mà người học đọc. Vì vậy tôi không chọn nó.

## 5. Văn bản cần vá trong SAD

Pull request này không sửa SAD. Bảng 5 ghi đủ văn bản để người làm bản vá chép vào. Cách đọc: cột "Chỗ" chỉ mục hiện có trong bản 1.18.

**Bảng 5 - Văn bản cần vá trong SAD**

| Mã | Chỗ | Cách đổi | Văn bản mới |
|---|---|---|---|
| N-1 | D.5.2, sau đoạn "Message session management" | Thêm một đoạn | Detach request và Detach accept của EPS có một bảng cho mỗi bên bắt đầu detach. Mỗi bảng là một entry, với đuôi `.UEOriginating` hoặc `.UETerminated` sau tên message. |
| N-3 | Đoạn ngay sau Bảng Z2-3 | Thêm vào cuối | Với NAS, tham chiếu đó là clause nêu điều kiện, ví dụ `clause 8.2.1.2`. |
| N-4 | D.5.2, đoạn "Theo Bảng D5-2, hai nguồn đầu" | Thay câu thứ hai | Bộ sinh đọc bảng của spec, rồi so IEI, format, độ dài cố định và thứ tự các IE bắt buộc với pycrate. |
| N-5 | D.5.6, sau ba quy tắc của pipeline | Thêm một quy tắc | **Không message nào bị quên.** Khi một họ message đã có entry sinh ra, mỗi message của họ đó trong adapter phải có entry; thiếu thì build báo lỗi. |
| N-6 | D.5.2, điểm "Mức IE được sinh tự động" | Thêm vào cuối | Khi clause của một IE có bảng nội dung riêng, các dòng của bảng đó là con của IE. |

Theo Bảng 5, bản vá chạm hai part: D05 và Z02. Điểm N-2 là chi tiết của mã, nên SAD không cần nói.

## 6. GTPv2-C, PFCP và Diameter

R1-15e đọc hai dạng bảng nữa. GTPv2-C và PFCP có một bảng IE cho mỗi message, một bảng cho mỗi IE nhóm, và một bảng chung ghi mã của mọi loại IE. Diameter ghi mỗi command là một danh sách AVP theo cú pháp riêng, và có một bảng ghi mã AVP. Mục này nêu tám điểm phải chọn khi đọc chúng, theo cùng cách làm của Mục 1.

### 6.1 Quyết định

Bảng 6 nêu tám điểm. Cách đọc: như Bảng 1.

**Bảng 6 - Tám điểm của R1-15e đã duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| T-1 | Bảng Z2-3: với Diameter, mã AVP nằm trong `type` | Mã nằm ở `attrs.avp_code`, vendor ở `attrs.vendor_id`. `type` giữ kiểu giá trị, ví dụ `Unsigned32`. Cách này giống `ie_type` của GTPv2-C, và Bảng D5-6 cần cả mã lẫn vendor để ghép | Vừa |
| T-2 | Không nói lấy mã AVP ở đâu | Lấy từ bảng AVP của TS 29.272, TS 29.212 và TS 29.214. AVP mà các bảng chỉ dẫn sang tài liệu khác thì lấy từ từ điển của pycrate. Không có ở cả hai nơi thì để trống | Dễ |
| T-3 | Bảng D5-4 chỉ nêu ba TS cho Diameter | Command của base protocol nằm trong RFC 6733, chưa có trong kho spec, nên sáu message `diameter.base.*` chưa có entry | Dễ |
| T-4 | M thành M; C và CO thành C; O thành O | Một IE có nhiều dòng điều kiện với presence khác nhau thì thành `C`. `condition` là số của bảng, ví dụ `Table 7.2.1-1` | Dễ |
| T-5 | Không nói khi tên trong bảng message khác tên trong bảng mã | Danh sách `aliases` trong `generators/tlv.yaml` ghi từng cặp tên. Tên không khớp và không có trong danh sách thì lệnh dừng | Dễ |
| T-6 | Không nói về loại IE có nhiều mã | MM Context có sáu mã, 103 đến 108, theo loại khoá bảo mật. Entry ghi 107, là loại của EPS có quadruplet và quintuplet | Dễ |
| T-7 | Bảng D5-4: PFCP có cột giao diện áp dụng | Chưa lưu cột này, vì chưa có màn hình nào dùng nó | Dễ |
| T-8 | Không nói về độ sâu và AVP lặp | GTPv2-C và PFCP mở hết các nhóm. Diameter mở ba tầng dưới mỗi AVP, như ASN.1. `attrs.repeat` giữ dấu lặp của spec, ví dụ `*`. Chỗ `*[ AVP ]` cho AVP bất kỳ được bỏ | Dễ |

Theo Bảng 6, điểm đáng đọc kỹ nhất là T-1, vì nó đổi một điều SAD đã ghi. Lý do đổi: một con số trong `type` không nói gì với người đọc, và thiếu vendor thì hai AVP cùng mã không phân biệt được.

T-6 có một hệ quả cho R1-15g: phép ghép theo mã phải nhận cả sáu mã cho MM Context. Hệ quả thứ hai nằm ngay trong spec: Create Bearer Response và Delete Bearer Response có hai IE cùng loại 74 và cùng instance 0, nên mã không đủ để phân biệt chúng.

### 6.2 Kết quả đã đo

Bảng 7 đếm các entry đã sinh. Cách đọc: "Mọi mức" đếm cả IE và AVP nằm trong nhóm.

**Bảng 7 - Entry sinh từ bảng của GTPv2-C, PFCP và Diameter**

| Nguồn | Message | IE ở mức đầu | Mọi mức |
|---|---|---|---|
| TS 29.274, GTPv2-C | 30 | 527 | 923 |
| TS 29.244, PFCP | 18 | 241 | 1.407 |
| TS 29.272, S6a | 10 | 182 | 473 |
| TS 29.212, Gx | 4 | 195 | 820 |
| Tổng | 62 | 1.145 | 3.623 |

Theo Bảng 7, số entry là 62, gần với ước lượng 50 của SAD. Các entry GTPv2-C và PFCP viết tay ở R0 khớp với entry sinh ra về mã, presence và kiểu; không entry viết tay nào phải sửa.

Bảng 8 nêu kết quả so GTPv2-C và PFCP với pycrate. Cách đọc: phép so xét mã, instance, bắt buộc hay không, và có phải nhóm hay không. Mỗi dòng gom các lý do trong `differences/tlv.yaml`.

**Bảng 8 - Chỗ lệch của GTPv2-C và PFCP với pycrate**

| Lý do | Số chỗ |
|---|---|
| IE mới ở Release 19 | 51 |
| IE mới ở Release 18 | 76 |
| IE mới ở Release 17 | 125 |
| IE mới ở Release 16 | 14 |
| MM Context: pycrate chỉ có mã 103 | 6 |
| pycrate ghi sai mã hoặc sai nội dung nhóm | 18 |
| Tổng | 290 |

Theo Bảng 8, 266 trong 290 chỗ lệch là IE mới. Không IE nào có ở cả hai bên mà khác nhau về bắt buộc hay về nhóm.

Bảng 9 nêu kết quả so Diameter với từ điển AVP của pycrate. Cách đọc: phép so xét mã và kiểu giá trị. pycrate không có danh sách AVP của command, nên presence của Diameter không có nguồn thứ hai.

**Bảng 9 - Chỗ lệch của Diameter với pycrate**

| Lý do | Số chỗ |
|---|---|
| AVP mới của TS 29.272 ở Release 16 và Release 19 | 39 |
| AVP của TS 29.212 hoặc TS 29.214 mà pycrate chưa có | 11 |
| Cùng mã, pycrate viết tên khác một dấu gạch nối | 16 |
| Cùng mã, khác kiểu giá trị | 13 |
| Hai AVP cùng tên `Service-Type` | 1 |
| Tổng | 80 |

Theo Bảng 9, chỉ một chỗ khác mã, và nó do trùng tên. Còn hai mươi tên AVP chưa có mã, vì chúng thuộc tài liệu chưa có trong kho, ví dụ `3GPP-User-Location-Info` và `3GPP-SGSN-MCC-MNC`. Tab Spec vẫn hiện chúng, nhưng R1-15g chưa ghép được chúng với giá trị trong trace. Cách bù là thêm tài liệu định nghĩa chúng vào kho.

### 6.3 Văn bản cần vá trong SAD

Bảng 10 ghi văn bản cho người làm bản vá, tiếp theo Bảng 5. Cách đọc: như Bảng 5.

**Bảng 10 - Văn bản cần vá trong SAD cho R1-15e**

| Mã | Chỗ | Cách đổi | Văn bản mới |
|---|---|---|---|
| T-1 | Bảng Z2-3, dòng Diameter | Thay cột cuối | `avp_code`, `vendor_id`, `repeat`. `type` giữ kiểu giá trị |
| T-1 | Bảng D5-6, dòng Diameter | Thay cột cuối | `attrs.avp_code` và `attrs.vendor_id` |
| T-2, T-3 | D.5.5, cuối mục | Thêm một đoạn | Mã AVP lấy từ bảng AVP của ba tài liệu trên. AVP định nghĩa ở tài liệu khác lấy mã từ từ điển của pycrate. Command của base protocol nằm trong RFC 6733 và chưa có entry. |
| T-4 | D.5.5, sau Bảng D5-4 | Thêm một đoạn | Một IE có nhiều dòng với presence khác nhau được ghi là `C`. `condition` là số của bảng có điều kiện. |
| T-5 | D.5.5, sau đoạn trên | Thêm một đoạn | Tên của một loại IE có thể khác nhau giữa bảng message và bảng mã. File danh sách message ghi từng cặp tên, và bộ sinh dừng khi gặp một tên chưa biết. |
| T-6 | Bảng D5-6, dòng GTPv2-C | Thêm vào cột cuối | Với MM Context, mã 103 đến 108 đều ghép với cùng một IE |
| T-7 | Bảng D5-4, dòng PFCP | Thay "giao diện áp dụng" | giao diện áp dụng (chưa lưu) |

Theo Bảng 10, bản vá vẫn chỉ chạm hai part D05 và Z02, như Bảng 5. T-8 theo cách SAD đã chọn cho ASN.1, nên chỉ `repeat` cần ghi, và nó đã nằm ở dòng đầu.
