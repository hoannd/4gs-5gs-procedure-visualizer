# ADR-PSIM-057 Lớp hai của bộ lọc riêng tư: quét giá trị còn sót và dịch thời gian

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-057 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-30 |
| Work package | R1-13c (`PSIM-125`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả bảy điểm ngày 2026-12-30 |
| Bản vá của SAD | Chưa làm; văn bản ở Mục 6 |
| Nguồn | SAD-PSIM-001 bản 1.22, mục C.9.4 và Hình C9-3; IMP-PSIM-001 bản 1.8, Bảng 45; ADR-PSIM-054, ADR-PSIM-055 |

## 1. Bối cảnh

Lớp một thay các giá trị ở những field mà danh mục `content/adapters/privacy.yaml` nêu. Nó không biết một field mới. Lớp hai tìm chính các giá trị thật của UE ở mọi nhãn và mọi byte. Khi còn một giá trị, pack không được tạo. R1-13c cũng dịch mọi thời điểm của pack.

Tài liệu này nêu bảy điểm mà SAD để ngỏ hoặc nói chung. Cách kiểm: tôi chạy cả hai lớp trên 729 message của 20 trace golden, rồi bỏ từng field khỏi danh mục và chạy lại trên chín trace.

Hình 1 vẽ hai lớp. Cách đọc: đi từ trên xuống; mã S là điểm ở Bảng 1.

**Hình 1 - Hai lớp và điều kiện dừng**

```mermaid
flowchart TD
    A["Các message thật của một pack"] --> B["Lớp một: thay giá trị, dịch thời gian. S-6, S-7"]
    A --> C["Gom giá trị thật. S-1, S-2"]
    B --> C
    C --> D["Viết mỗi giá trị theo nhiều cách mã hoá. S-3"]
    B --> E["Quét mọi nhãn và mọi byte"]
    D --> E
    E --> F{"Còn giá trị thật?"}
    F -->|"Không"| G["Trả về các message đã lọc"]
    F -->|"Có"| H["Dừng, và báo field cần thêm. S-5"]
```

Theo Hình 1, lớp hai không sửa gì. Nó chỉ cho qua hoặc dừng.

## 2. Quyết định

Bảng 1 nêu bảy điểm. Cách đọc: cột "SAD nói" là điều có ở SAD 1.22; cột "Quyết định" là điều mã đang làm; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Bảy điểm đã duyệt**

| Mã | SAD nói | Quyết định | Đổi về sau |
|---|---|---|---|
| S-1 | Tìm các định danh của UE Context | Tìm thêm các giá trị mà lớp một đã thay, và địa chỉ hai đầu của mỗi message. Nhờ vậy lớp hai cũng tìm mã cell, địa chỉ và tên máy của node | Dễ |
| S-2 | Chỉ nói về UE này | Tìm cả IMSI, MSISDN và IMEI của mọi UE khác trong trace. TMSI và địa chỉ của UE khác thì không, vì chúng ngắn và dễ trùng | Dễ |
| S-3 | Ba dạng: chuỗi chữ số, nửa byte, nhị phân | Các dạng ở Bảng 2. Một giá trị có quá ít thông tin chỉ được tìm ở dạng rõ nghĩa trong văn bản | Dễ |
| S-4 | Không nêu lớp hai làm gì ở pack `raw` | Pack `raw` chỉ được quét để tìm key, vì nó giữ các định danh | Dễ |
| S-5 | Dừng, báo node và field | Báo field, loại giá trị, message và vị trí, tối đa mười chỗ. Thông báo không bao giờ chứa giá trị | Dễ |
| S-6 | Dịch cùng một khoảng, tính từ bí mật của trace | Lùi về quá khứ từ một tới mười năm, tròn giây | Khó: pack đã xuất bản giữ giờ cũ |
| S-7 | Mọi thời điểm tuyệt đối | Dịch cả giờ trong field, trong header `date`, trong Session-Id, và trong UUID có chứa giờ. Rồi quét các ngày tháng còn gần ngày của trace | Dễ, trừ pack đã xuất bản |

Theo Bảng 1, S-1 và S-2 làm lớp hai chặt hơn SAD. S-3 là điểm duy nhất chấp nhận bỏ sót, và phần sau nêu lý do.

Bảng 2 nêu các dạng của từng loại. Cách đọc: "Byte" là dạng trong tab Hex; "Văn bản" là dạng trong nhãn, và cũng được tìm trong byte.

**Bảng 2 - Các dạng mà lớp hai tìm**

| Loại | Văn bản | Byte |
|---|---|---|
| IMSI, SUPI | Đủ chữ số; riêng phần MSIN | Nửa byte, đúng thứ tự và đảo; số nguyên nhị phân |
| MSISDN | Đủ chữ số; chín số cuối | Nửa byte, đúng thứ tự và đảo |
| IMEI, IMEISV | 14 số đầu; dạng đã che bốn số | Nửa byte, đúng thứ tự và đảo; dạng đã che |
| M-TMSI, 5G-TMSI | Thập phân, thập lục phân | Dãy 32 bit, ở mọi vị trí bit |
| Mã cell | Thập phân, thập lục phân, hình vẽ các bit | Dãy bit, ở mọi vị trí bit |
| Địa chỉ IP | Dạng thường; với IPv6 có cả dạng đủ và phần đầu 64 bit | 4 byte, 16 byte, hoặc 8 byte đầu |
| Tên máy của node | Không phân biệt chữ hoa | Dạng của DNS |
| Key, SUCI có che | Thập lục phân | Các byte |

Theo Bảng 2, mỗi giá trị có hai tới sáu dạng. Bộ quét cũng mở các đoạn Base64 và các đoạn thập lục phân trong văn bản, rồi tìm các dạng byte ở trong.

**Vì sao có giá trị không được tìm trong byte (S-3).** Open5GS cấp TMSI theo thứ tự, từ `0xc0000000`. TMSI `0xc000000e` có đúng bốn byte mà một AVP của Diameter dùng để ghi cờ và độ dài 14. Trên trace golden, việc tìm các TMSI kiểu này trong byte dừng nhầm hai trace. Một pack bị dừng nhầm thì không ai sửa được bằng danh mục. Vì vậy bộ quét bỏ dãy dài nhất gồm các chữ số giống nhau, rồi đếm phần còn lại. Còn ít hơn 6 chữ số, hoặc ít hơn 20 bit, thì giá trị chỉ được tìm ở dạng rõ nghĩa, như `0xc000000e` đứng riêng trong nhãn. Hơn 99% TMSI ngẫu nhiên vẫn được tìm đầy đủ.

**Vì sao dịch tròn giây (S-6).** Nhiều field chỉ có giây, như `Recovery Time Stamp` của PFCP. Khi khoảng dịch tròn giây, các field này và giờ của frame dịch đúng bằng nhau. Khoảng cách giữa hai message giữ nguyên tới nano giây.

**Vì sao UUID có giờ (S-7).** Open5GS đặt giờ tạo vào UUID, và ghi phiên bản của UUID ngẫu nhiên. Ví dụ, `745bf60a-036a-41f2-…` là 09:30:15 UTC ngày 2026-12-29, đúng ngày bắt trace. Bộ lọc chỉ đổi phần giờ, nên hai UUID khác nhau vẫn khác nhau.

## 3. Kết quả

Bảng 3 nêu số đo. Cách đọc: mỗi dòng là một phép kiểm.

**Bảng 3 - Kết quả trên trace golden**

| Phép kiểm | Kết quả |
|---|---|
| Chạy cả hai lớp trên 20 trace, 729 message, danh mục đủ | Không trace nào bị dừng |
| Bỏ từng tên khỏi danh mục, trên 9 trace; 60 tên có tác dụng | 41 tên: dừng. 10 tên: field khác đã che giá trị đó, nên không lộ gì. 9 tên: không phát hiện được, xem Mục 4 |
| Tìm 2.100 giá trị ngẫu nhiên không có trong bốn trace, 98 message | Không lần nào báo nhầm |
| Thời gian của lớp hai với 128 message | Khoảng 0,4 giây; thêm 20.000 thuê bao khác không làm chậm đáng kể |

Theo Bảng 3, lớp hai tìm được mọi định danh thuê bao bị bỏ khỏi danh mục, khi không field nào khác đã che nó. Phép kiểm mà IMP đòi có trong `make test-component`.

## 4. Giới hạn

Lớp hai chỉ tìm được giá trị mà PSIM đã biết từ nơi khác. Chín tên ở Bảng 3 thuộc trường hợp ngược lại:

- **Key: sáu tên.** `diameter.KASME`, `s1ap.SecurityKey`, `s1ap.nextHopParameter`, `ngap.SecurityKey`, `kausf`, `kseaf`. Không stage nào ghi key ra ngoài, nên khi danh mục thiếu một field key, không có gì để so. **Danh mục là lớp duy nhất giữ key.** Mỗi lần nâng bản Wireshark hay thêm message, người làm phải soát các field key bằng tay.
- **Mã trạm và cell nhỏ: hai tên.** `s1ap.macroENB_ID` có 20 bit, quá ngắn để tìm. `ngap.NRCellIdentity` không được tìm ở trace `5g/4a`, vì không message nào khác của trace đó nêu mã cell.
- **Địa chỉ của DNS: một tên.** `8.8.8.8` không là đầu của message nào.

Ba giới hạn khác:

- Giờ ở dạng nhị phân mà danh mục không biết thì không được quét. Dạng văn bản thì có: ngày tháng trong vòng 180 ngày quanh trace, hoặc dãy số và UUID trong vòng một ngày.
- `approved_at` trong `pack.json` là giờ duyệt thật, không dịch. Nó cho biết trace có trước lúc đó.
- Bộ lọc chưa chạy ở S9. R1-13d nối nó, và dùng cùng bộ quét cho chú thích, lý do của binding và log.

Kết luận: các giới hạn này không chặn R1-13c. Giới hạn về key cần được nhớ trước khi nhận trace thật ở R1-24a.

## 5. Các phương án khác

Bảng 4 nêu các phương án không chọn. Cách đọc: mỗi dòng là một phương án cho một điểm của Bảng 1.

**Bảng 4 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| S-1 | Chỉ dùng UE Context, đúng chữ của SAD | Bỏ sót mã cell và địa chỉ của node |
| S-3 | Tìm mọi giá trị ở mọi dạng, không có ngưỡng | Dừng nhầm hai trong 20 trace golden |
| S-5 | Tự xoá giá trị tìm thấy, rồi vẫn tạo pack | Không ai biết danh mục có lỗ hổng |
| S-6 | Dịch tới nano giây | Field chỉ có giây sẽ lệch với giờ của frame |
| S-7 | Xoá mọi giờ nằm trong field | Người xem mất khoảng cách giữa giờ trong message và giờ của frame |

Theo Bảng 4, các phương án bị loại hoặc để lọt giá trị, hoặc làm pack khó dùng mà không an toàn hơn.

## 6. Văn bản cần đổi trong SAD

Bảng 5 nêu các câu cần đổi. Cách đọc: "Thêm" nghĩa là giữ câu cũ và viết câu mới ngay sau nó.

**Bảng 5 - Câu cần đổi trong SAD**

| Điểm | Vị trí | Đổi thành |
|---|---|---|
| S-1, S-2 | Mục C.9.4, đoạn sau Hình C9-3 | Thêm: "Filter cũng tìm các giá trị mà lớp một đã thay, địa chỉ hai đầu của message, và số dài của các UE khác trong trace." |
| S-3 | Hình C9-3, ô "Sinh các dạng mã hoá"; sau hình | Thêm Bảng 2 của ADR này, và câu: "Một giá trị có quá ít thông tin chỉ được tìm ở dạng rõ nghĩa trong văn bản." |
| S-4 | Bảng C9-3, dòng "Loại D và F" | Thêm: "Pack `raw` cũng được quét để tìm key" |
| S-5 | Mục C.9.4, đoạn sau Hình C9-3 | Thêm: "Thông báo nêu field, loại, message và vị trí, không nêu giá trị." |
| S-6 | Mục C.9.4, đoạn "Thời gian" | Thêm: "Khoảng dịch tròn giây, từ một tới mười năm về quá khứ." |
| S-7 | Mục C.9.4, đoạn "Thời gian" | Thêm: "Giờ trong field, header, Session-Id và UUID được dịch cùng khoảng đó." |
| Giới hạn | Mục C.9.4, cuối đoạn "Hai lớp bảo vệ" | Thêm: "Lớp hai không tìm được một key mà danh mục không biết." |

Theo Bảng 5, mọi thay đổi nằm ở chương C.9. Bản vá SAD là một pull request riêng.
