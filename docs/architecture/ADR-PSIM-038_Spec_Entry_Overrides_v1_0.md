# ADR-PSIM-038 File ghi đè của Spec Entry

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-038 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-30 |
| Work package | R1-15f (`PSIM-134`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả bảy điểm ngày 2026-12-30 |
| Bản vá của SAD | Văn bản ở Bảng 4; gom vào một bản vá chung, không sửa SAD ở pull request này |
| Nguồn | SAD-PSIM-001 bản 1.19, mục D.5.3, D.5.5, D.5.6 và D.5.8; ADR-PSIM-028; ADR-PSIM-029; TS 29.281 V19.2.0, clause 7.3.1, 7.3.2 và 8.1 |

## 1. Bối cảnh

R1-15b tới R1-15e đã sinh 312 Spec Entry từ file của 3GPP. Mục D.5.6 của SAD còn ba việc: file ghi đè, cờ `reviewed`, và báo cáo thay đổi. R1-15f làm ba việc này, và bỏ mười bốn entry viết tay của R0. Khi làm, có bảy điểm mà SAD để ngỏ hoặc nói khác. Tài liệu này ghi bảy điểm đó. Owner đã duyệt cả bảy điểm ngày 2026-12-30.

Cách tìm ra: tôi viết mã theo mục D.5.6, chuyển mười bốn entry viết tay, rồi so catalog trước và sau. Mọi con số dưới đây đến từ `make spec-generate`, `make spec-changes` và `make content-build` ngày 2026-12-30.

Hình 1 vẽ đường đi của một entry. Cách đọc: đi từ trên xuống; mã V là điểm ở Bảng 1.

```mermaid
flowchart TB
    GEN["Entry trong thư mục generated"] --> FIT{"File ghi đè khớp với entry? - V-1"}
    OVR["File trong thư mục overrides"] --> FIT
    FIT -->|"Không"| ERR["Build báo lỗi, có file và số dòng"]
    FIT -->|"Có"| ADD["Thêm tên, clause, gợi ý, trường con và ngoại lệ - V-2"]
    ADD --> HASH{"Hash bằng hash lúc đối chiếu? - V-3"}
    HASH -->|"Có"| YES["reviewed là true"]
    HASH -->|"Không, hoặc chưa ai đối chiếu"| NO["reviewed là false"]
    HAND["Entry viết tay, chỉ khi không có bộ sinh - V-4"] --> OUT["publish/spec"]
    YES --> OUT
    NO --> OUT
    ADD --> REP["Báo cáo thay đổi - V-5"]
```

**Hình 1 - Từ entry sinh ra tới catalog**

Hình 1 cho thấy file ghi đè không chạm vào file đã sinh. Vì vậy `make spec-generate` chạy lại lúc nào cũng được, và phần người viết không mất.

## 2. Quyết định

Bảng 1 nêu bảy điểm. Cách đọc: cột "Mã đang làm" là điều đã duyệt; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Bảy điểm đã duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| V-1 | File ghi đè thêm được tên, trường con và gợi ý; không đổi presence, không bỏ IE | Mỗi entry có tối đa một file ở `overrides/<spec_key>.yaml`. Mỗi IE được chỉ bằng đường đi, như ở `differences/`. Lược đồ không có trường cho presence, kiểu và mã, nên build từ chối file có chúng. Đường đi không có trong entry cũng là lỗi | Dễ |
| V-2 | Sửa cấu trúc thì ghi một ngoại lệ có lý do | Ngoại lệ chỉ đổi được presence. Nó có lý do, và có nơi ghi điều kiện khi presence mới là `C`. Chưa có ngoại lệ để thêm hay bỏ IE | Dễ |
| V-3 | `reviewed` thành `true` khi một người đã đối chiếu và ghi tên | File ghi đè ghi tên, ngày và hash của entry lúc đối chiếu. Entry đổi thì hash đổi, `reviewed` về `false`, và build cảnh báo kèm hash mới | Dễ |
| V-4 | Không nói entry viết tay còn dùng khi nào | Chỉ dùng cho message không có bộ sinh. Có cả hai thì build báo lỗi. Điểm này thay G-9 của ADR-PSIM-028 | Dễ |
| V-5 | Bước 6 so với bản trước | `make spec-changes BASE=<commit>` so với nội dung của một commit, mặc định là `origin/main`. Báo cáo là văn bản cho người review, không được xuất bản | Dễ |
| V-6 | D.5.3: IE chứa message khác thì trỏ tới giao thức bên trong. ADR-PSIM-028 định đặt con trỏ ở file ghi đè | Con trỏ nằm ở `containers` trong `generators/asn1.yaml`, một dòng cho mỗi tài liệu. Kết quả là `attrs.contains`, như ở SBI | Dễ |
| V-7 | Bảng D5-4 không có GTP-U | Thêm TS 29.281 V19.2.0 vào kho spec, và viết tay hai entry End Marker và Error Indication | Dễ |

Theo Bảng 1, ba điểm đáng đọc kỹ là V-2, V-3 và V-7.

**V-2.** Hai entry `Nsmf_PDUSession_UpdateSMContext` cần ngoại lệ. File OpenAPI chỉ nói một thuộc tính bắt buộc hay không. Bảng 6.1.6.2.4-1 và 6.1.6.2.5-1 của TS 29.502 ghi điều kiện cho 62 và 21 thuộc tính. Entry viết tay ở R0 đã ghi `C` cho chúng, nên hai ngoại lệ giữ lại thông tin đó. Các operation khác của SBI chưa có thông tin này, và hiện `O`.

**V-3.** SAD không đòi hash. Tôi thêm nó vì một entry có thể đổi sau khi có người đối chiếu, khi đổi phiên bản spec hoặc sửa bộ sinh. Không có hash thì cờ vẫn là `true` cho một entry chưa ai xem. Cách này giống `step_hash` của `verification.yaml`. Theo T-4 của ADR-PSIM-013, Claude không ghi tên mình ở đây, nên hiện chưa entry nào có `reviewed` là `true`.

**V-7.** End Marker là một bước của 4g/6a, 4g/8a và 5g/6a, nhưng chưa có entry. Mỗi message chỉ có một bảng ngắn, nên một bộ sinh riêng không đáng công. Bảng của Error Indication dẫn sai clause cho Recovery Time Stamp: nó ghi 8.7, còn IE này nằm ở 8.8. Entry ghi 8.8.

## 3. Kết quả đã đo

Bảng 2 so catalog trước và sau thay đổi. Cách đọc: "Trước" là nhánh main ở commit `f4eff98`.

**Bảng 2 - Catalog trước và sau**

| Số đo | Trước | Sau |
|---|---|---|
| Entry được xuất bản | 312 | 314 |
| Entry viết tay | 14 | 2 |
| File ghi đè | 0 | 12 |
| IE bị bỏ, hoặc đổi presence | Không áp dụng | 0 |
| Entry có `reviewed` là `true` | 0 | 0 |

Theo Bảng 2, việc chuyển không làm mất IE nào và không đổi presence nào. Mười hai entry có file ghi đè; hai entry RRC không cần, vì entry sinh ra đã đủ. Mười bốn entry này nay có thêm các trường con mà bản viết tay bỏ qua. Vì vậy tab Spec của 3a dài hơn trước.

Bảng 3 nêu kết quả của ba phép kiểm mà IMP-PSIM-001 đòi. Cách đọc: cột cuối là nơi chạy lại được.

**Bảng 3 - Ba phép kiểm của R1-15f**

| Phép kiểm | Kết quả | Chạy lại |
|---|---|---|
| File ghi đè đổi presence bị từ chối | Đạt; tương tự với kiểu, mã và ID | `test_validate_content_use_case.py` |
| Hai lần sinh cho cùng file từng byte | Đạt, 312 file | `make spec-generate` hai lần, lần sau báo `0 changes` |
| Mọi message của Bảng Z3-3, Z3-5 và Z3-6 dùng ở P1 có entry | Đạt | `test_generate_spec_entries.py` |

Theo Bảng 3, cả ba phép kiểm đạt. Phép kiểm thứ ba xét mọi message của ba bảng, không chỉ của P1. Ngoại lệ duy nhất là sáu message `diameter.base.*`: chúng nằm trong RFC 6733, chưa có trong kho, và không bước nào của scenario dùng chúng.

Hai mươi ba tên field trong `field_hints` được mang từ bản viết tay sang. Tôi đã so chúng với tshark của bản pin 4.6.11, và cả hai mươi ba đều có.

## 4. Văn bản cần vá trong SAD

Pull request này không sửa SAD. Bảng 4 ghi văn bản để người làm bản vá chép vào. Cách đọc: cột "Chỗ" chỉ mục có trong bản 1.19.

**Bảng 4 - Văn bản cần vá trong SAD**

| Mã | Chỗ | Cách đổi | Văn bản mới |
|---|---|---|---|
| V-1, V-2 | D.5.6, quy tắc "File ghi đè không sửa cấu trúc" | Thêm vào cuối | Mỗi file ở `content/spec-catalog/overrides/<spec_key>.yaml` thuộc về một entry. Lược đồ của nó không có presence, kiểu và mã. Ngoại lệ chỉ đổi được presence, kèm lý do và nơi ghi điều kiện. |
| V-3 | D.5.6, quy tắc "Cờ `reviewed` trung thực" | Thêm vào cuối | File ghi đè cũng ghi hash của entry lúc đối chiếu. Khi entry đổi, cờ về `false` và build cảnh báo. |
| V-4 | D.5.6, đoạn "Trong R0 chưa có bộ sinh" | Thay cả đoạn | Entry viết tay ở `content/spec-catalog/entries/` chỉ dùng cho message không có bộ sinh. Khi một message có cả hai, build báo lỗi. |
| V-4 | ADR-PSIM-028, Bảng 5, dòng G-9 | Không áp dụng | Dòng này hết hiệu lực. |
| V-5 | Bảng D5-5, dòng bước 6 | Thay cột "Việc" | Liệt kê entry và IE được thêm, bị bỏ, đổi presence, kiểu hoặc mã, so với một commit; và mọi ngoại lệ. Lệnh: `make spec-changes` |
| V-6 | D.5.3, điểm "Transparent container" | Thêm vào cuối | `containers` trong file danh sách message ghi kiểu nào chứa message của giao thức nào; `attrs.contains` của IE mang tên giao thức đó. |
| V-7 | D.5.5, cuối mục | Thêm một đoạn | GTP-U có hai message trong catalog: End Marker và Error Indication. Chúng được viết tay từ TS 29.281. |
| V-1 | Bảng Z2-1 | Thêm một dòng | File ghi đè; `content/spec-catalog/overrides/*.yaml`; Content Author; lệnh build |

Theo Bảng 4, bản vá chạm hai part D05 và Z02, cùng hai part mà ADR-PSIM-028 và ADR-PSIM-029 đã chạm. Vì vậy một người có thể vá cả ba ADR một lần.

## 5. Phương án khác

Bảng 5 nêu phương án khác của các điểm có lựa chọn thật.

**Bảng 5 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| V-2 | Đọc bảng của TS 29.502 bằng máy để lấy điều kiện | Cần file Word của mọi TS có API trong catalog; kho mới có TS 29.502 |
| V-2 | Bỏ `C`, để SBI hiện `O` | Mất thông tin đã đối chiếu ở R0 |
| V-3 | Chỉ ghi tên và phiên bản spec | Không thấy được entry đổi vì sửa bộ sinh |
| V-5 | So với một `content_rev` đã xuất bản | Bản xuất bản không có trên máy mới; commit thì luôn có |
| V-6 | Ghi con trỏ ở từng file ghi đè | Mười bảy entry phải có file ghi đè chỉ để nói cùng một điều |

Theo Bảng 5, chỉ phương án đầu của V-2 cho kết quả tốt hơn. Nó đáng làm khi kho spec có đủ các file Word.

## 6. Phần chưa làm

Ba phần sau không nằm trong phép kiểm của R1-15f:

- **Container của handover.** Nội dung của container từ nguồn tới đích phụ thuộc loại handover, nên một dòng `containers` không đủ. Phần này nên đi cùng R1-08d.
- **Tên và clause còn thiếu.** ADR-PSIM-028 đếm 260 IE ở mức đầu chưa có clause. Người soạn điền chúng khi soạn biến thể dùng tới message đó.
- **Đối chiếu.** Mọi entry vẫn chờ một người đối chiếu. Bảng D6-5 của SAD ước việc này nửa giờ cho mỗi entry.
