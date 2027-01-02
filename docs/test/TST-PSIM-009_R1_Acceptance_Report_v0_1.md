# TST-PSIM-009 Báo cáo nghiệm thu R1

| Trường | Giá trị |
|---|---|
| Document ID | TST-PSIM-009 |
| Version | 0.1 |
| Status | Draft |
| Date | 2027-01-02 |
| Work package | R1-25a (`PSIM-173`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan) |
| Mã được đo | `main` tại `66f1738`, Wireshark 4.6.11 |

## 1. Tóm tắt

Báo cáo này cho Owner biết R1 đã đạt tiêu chí nào, và còn thiếu gì trước khi đóng cổng G1. **Đây là bản nháp, chưa phải bản nghiệm thu.** Mọi kết quả trong bản này đến từ trace lab, trên máy cloud hoặc máy của GitHub. Các kết quả cần máy staging, production hoặc trace thật được ghi là "Chờ", không được thay bằng số khác.

Hình 1 vẽ tình trạng chung của chín tiêu chí R1 ở Bảng G3-8 của SAD. Cách đọc: từ trái sang phải; mỗi khối cuối là một nhóm tiêu chí, với số thứ tự của Bảng 2.

**Hình 1 - Chín tiêu chí của R1**

```mermaid
flowchart LR
    R["Chín tiêu chí của R1"] --> A["Đạt trên trace lab: 4<br/>số 1, 5, 6, 7"]
    R --> B["Đạt một phần: 3<br/>số 2, 3, 8"]
    R --> C["Chờ máy của Owner: 2<br/>số 4, 9"]
```

Theo Hình 1, chưa có tiêu chí nào bị bác bỏ, nhưng năm tiêu chí chưa đủ để kết luận. Bốn điểm quan trọng nhất là:

- **Nội dung và độ chính xác tốt trên trace lab.** 23/23 biến thể P1 có nội dung đã duyệt. Nhận diện đúng 55/55 procedure, và 822/822 bước có nhãn được gán message.
- **Một mức của Bảng G3-5 chưa đạt.** Đúng outcome là 50/55, tức 90,9 phần trăm, so với mức 95. Lý do đã rõ và việc sửa thuộc R2-04.
- **Nhận kiểu trace đúng 24/27, không phải 27/27.** `make test-golden` xanh vì nó bỏ ba trace đã biết là sai ra khỏi phép kiểm này.
- **Chưa người nào duyệt các pack lab.** Chúng được công cụ duyệt tự động để thử. Owner cần duyệt thật trước khi R1 được xuất bản.

Tôi đề xuất chưa kết luận "R1 đạt" ở bản này. Mục 7 nêu từng việc còn thiếu để có bản 1.0.

## 2. Cách đo

Mục này nêu nguồn của các con số, để người đọc biết chúng đáng tin tới đâu và chạy lại được.

Có ba nguồn. Nguồn thứ nhất là pipeline `ci` của chính commit `66f1738`, [lần chạy 53255349150](https://github.com/hoannd/4gs-5gs-procedure-visualizer/actions/runs/53255349150); mọi job chạy đều đạt. Nguồn thứ hai là các lệnh tôi chạy lại ngày 2027-01-02 trên một máy cloud bốn nhân, 15 GB bộ nhớ. Nguồn thứ ba là các báo cáo đo trước của R1. Bảng 1 nêu từng phép đo. Cách đọc: cột "Nguồn" cho biết số nào là mới.

**Bảng 1 - Lệnh và đầu ra**

| Lệnh | Đầu ra | Nguồn |
|---|---|---|
| `make test-unit` | 2503 đạt | CI, `66f1738` |
| `make test-database` | 171 đạt | CI, `66f1738` |
| `make test-component` | 225 đạt | CI, `66f1738` |
| `make test-golden` | 684 đạt, không có cảnh báo về nhãn mới | CI, `66f1738` |
| `make web-check` | 362 đạt; JavaScript của Viewer 196 KB sau nén, mức 250 KB | CI, `66f1738` |
| `make e2e-studio`, `make e2e` | 2 đạt; 11 đạt và 1 bỏ qua, rồi 3 đạt ở chế độ đăng nhập kia. Phép thử bị bỏ qua nằm trong ba phép đó | CI, `66f1738` |
| `make e2e-viewer` | 117 đạt trên Chromium, 117 đạt trên Firefox | CI, `66f1738` |
| `make portable` | 8 đạt | CI, `66f1738` |
| `make test-staging`, `make test-restore`, `make test-setup` | Đạt, trên máy giả lập không có Internet | CI, `66f1738` |
| `make accuracy`, chạy theo ba nhóm trace | Bảng 4 | Chạy lại 2027-01-02 |
| `make accuracy LARGE_MB=20` | Bảng 4 | Chạy lại 2027-01-02 |
| `make lab-evidence` | 22 pack của 20 biến thể | Chạy lại 2027-01-02 |
| `make measure-popup` | Bảng 3 | Chạy lại 2027-01-02 |
| `make measure ARGS="index <trace 1 GB>"` | 360 đến 406 giây với bốn tiến trình | TST-PSIM-004 bản 1.2, đo ngày 2027-01-01 tại `d375d70` |

Theo Bảng 1, chỉ dòng cuối không được đo lại. TST-PSIM-004 bản 1.2 còn là bản nháp, **chờ Owner duyệt**, nên mọi số lấy từ đó trong báo cáo này cũng mang trạng thái đó.

## 3. Tiêu chí nghiệm thu

Mục này là phần chính của báo cáo. Bảng 2 tách dòng R1 của Bảng G3-8 thành chín tiêu chí. Cách đọc: "Đạt" nghĩa là đạt trên trace lab; "Một phần" nghĩa là có phần đã đạt và phần còn thiếu; "Chờ" nghĩa là chưa đo được.

**Bảng 2 - Chín tiêu chí của R1**

| # | Tiêu chí | Kết quả | Bằng chứng | Còn thiếu |
|---|---|---|---|---|
| 1 | 23 biến thể P1 có nội dung "Đã duyệt" | Đạt | `grep -E "P1.*Đã duyệt" test/golden/COVERAGE.md`: 23 dòng | — |
| 2 | Mỗi biến thể P1 có báo hiệu với mạng lõi có ít nhất một pack `pseudonymized` | Một phần: 20/21 | `make lab-evidence`: 22 pack, tất cả `pseudonymized`, từ trace lab | Pack của `4g/11a`; Owner duyệt các pack |
| 3 | Hai kiểu đầu vào được nhận đúng trên bộ golden | Một phần: 24/27 | Mục 3.1 | Ba trace nhận sai kiểu |
| 4 | QR-01 đạt trên mạng của Owner | Chờ | Trên máy cloud: phân vị 95 là 51 ms, mức 300 ms (Bảng 3) | Đo trên máy staging, R1-23b |
| 5 | Mọi phép thử bất biến của Bảng G3-2 đạt | Đạt: 8/8 dòng của R1 | `make test-golden`, Mục 3.2 | Hai dòng của MCP thuộc R2 |
| 6 | Gói mang đi mở được trên máy không có mạng | Đạt | `make portable`: 8 đạt, trong container không có mạng | Chưa thử trên một máy để bàn thật |
| 7 | Báo cáo số đo đầu tiên của Bảng G3-5 | Đạt | Mục 4 | Tiêu chí chỉ đòi có báo cáo, không đòi đạt mọi mức |
| 8 | Mọi pack đã xuất bản có audit event của lần duyệt, kèm `self_approved` | Một phần | `make test-database` kiểm cả hai giá trị của `self_approved`; `make e2e-studio` so audit log của một lần duyệt | Kiểm trên các pack thật ở production, R1-23c |
| 9 | Production có sao lưu hằng ngày, và một lần phục hồi thử đạt trước trace thật đầu tiên | Chờ | Trên máy giả lập: `make test-restore` phục hồi 23/23 file, rồi PSIM chạy lại | Cài production và phục hồi thật, R1-23c |

Theo Bảng 2, phần còn thiếu chia làm hai loại. Loại thứ nhất cần máy của Owner: số 4, 8 và 9. Loại thứ hai làm được ngay, không cần máy: Owner duyệt pack, và quyết định về ba trace ở số 3.

Tiêu chí của R1 gồm cả tiêu chí của R0. Phép thử tái lập vẫn đạt (2 phép thử của dòng "Tái lập"), và hai biến thể 3a vẫn có pack. Số đo 4 của R0, tỉ lệ frame nhiều PDU trong trace thật, vẫn là **chưa đo**, và chờ R1-24b.

Owner cũng đã quyết ở cổng G0 rằng QR-02 phải đạt trong R1, dù Bảng G3-8 không nêu nó. Theo TST-PSIM-004 bản 1.2 (**chờ duyệt**), S4 mất 360 đến 406 giây cho trace 1 GB, dưới mức 600 giây. Số này đo trên máy bốn nhân, còn QR-02 nói về máy tám nhân.

### 3.1 Hai kiểu đầu vào

Phần này giải thích vì sao tiêu chí 3 chưa đạt đủ, dù CI xanh. PSIM phân biệt "một PCAP mỗi case" với "trace dài". `make test-golden` chỉ kiểm điều này trên 24 trace. Tôi tạm thêm ba trace bị bỏ ra và chạy lại phép kiểm trên cả 27 trace: 24 đạt, 3 trượt. Thay đổi tạm này không nằm trong pull request.

Ba trace sai là:

- `lab/5g/11a` là trace một case, nhưng bị gọi là trace dài. UE của lab mở lại PDU session sau 11a, nên case 1 quay lại.
- `long/4g/nas-ciphered` và `long/5g/sbi-tls` là trace dài, nhưng bị gọi là một case. Không case nào lặp lại trong chúng.

Cả ba đã được ghi là giới hạn, ở ADR-PSIM-048 Mục 4 và ADR-PSIM-086. Kiểu chỉ quyết định gợi ý khi mở trace; danh sách instance không đổi. Vì vậy tôi đề xuất Owner chấp nhận giới hạn này cho R1, và xếp việc sửa luật vào R2.

### 3.2 Phép thử bất biến

Phần này cho biết từng dòng của Bảng G3-2 có bao nhiêu phép thử, để con số "8/8" kiểm lại được. Kết quả lấy từ job `test-golden`:

- Tái lập: 2. Định danh: 29. Riêng tư ở pack: 47. Riêng tư ở log: 27.
- Key: 30. Lược đồ: 28. Quyền: 1. Audit: 1.

Tất cả đều đạt. Log của các container thật được quét thêm ở `make e2e`. Hai dòng "Riêng tư ở MCP" và "Stdout của MCP" không có trong R1, vì `psim mcp` thuộc R2.

### 3.3 Thời gian mở popup

Phần này cho số sớm của QR-01, trong lúc chờ mạng của Owner. Bảng 3 nêu kết quả của 20 lượt xem mỗi màn hình, với Chromium và proxy trên cùng một máy cloud. Cách đọc: "Lần đầu" là popup đầu tiên sau khi mở trang; cột R0 lấy từ TST-PSIM-004, Bảng 11.

**Bảng 3 - Thời gian mở popup trên máy cloud**

| Màn hình | Popup | Số lần | Phân vị 50 | Phân vị 95 | Phân vị 95 ở R0 |
|---|---|---|---|---|---|
| `4g/3a` | Lần đầu | 20 | 48 ms | 54 ms | 344 ms |
| `4g/3a` | Tất cả | 100 | 35 ms | 51 ms | 339 ms |
| `5g/3a` | Lần đầu | 20 | 47 ms | 57 ms | 341 ms |
| `5g/3a` | Tất cả | 140 | 33 ms | 50 ms | 337 ms |

Theo Bảng 3, việc sửa ở R1-19a đã bỏ được khoảng chờ của lần mở đầu. Số này không có độ trễ của mạng, nên nó cho thấy còn dư nhiều, và **không** thay cho phép đo nghiệm thu trên mạng của Owner.

**Tổng kết §3.** Không tiêu chí nào cho thấy thiết kế sai. Phần còn lại là việc cài máy, việc duyệt của Owner, và một giới hạn đã biết.

## 4. Số đo độ chính xác

Mục này là báo cáo đầu tiên của Bảng G3-5, với số đếm cạnh mỗi tỉ lệ. Nó trả lời một trong hai câu hỏi của cổng G1. Bảng 4 nêu hai bộ dữ liệu: 20 trace lab có nhãn, và một trace ghép 20 MB có 158 UE biết trước. Cách đọc: "—" nghĩa là bộ đó không có dữ liệu cho số đo.

**Bảng 4 - Số đo của Bảng G3-5**

| Nhóm | Số đo | Mức | 20 trace lab | Trace ghép | Kết quả |
|---|---|---|---|---|---|
| Tương quan | Gộp sai | 0 | 0/20 | 0/158 | Đạt |
| Tương quan | Tách | Dưới 5% | 0/20 | 0/158 | Đạt |
| Tương quan | Phần liên kết yếu | Báo cáo | 4/1789, 0,2% | 0/11771 | — |
| Tương quan | Message bị sót | Báo cáo | 0/1785 | 0/11771 | — |
| Tương quan | Message bị gán thừa | Báo cáo | 4/4698, 0,1% | 0/31126 | — |
| Phát hiện | Độ phủ, P1 | Từ 95% | 55/55, 100% | 395/395, 100% | Đạt |
| Phát hiện | Độ đúng | Từ 95% | 55/55, 100% | 395/395, 100% | Đạt |
| Phát hiện | Đúng biến thể | Từ 90% | 55/55, 100% | 395/395, 100% | Đạt |
| Phát hiện | Đúng outcome | Từ 95% | 50/55, 90,9% | 316/395, 80,0% | **Chưa đạt** |
| Phát hiện | Mức "Chắc" mà đúng biến thể | Từ 95% | 54/54, 100% | 395/395, 100% | Đạt |
| Binding | Đúng message, `anchor` | Từ 99% | 497/497, 100% | — | Đạt |
| Binding | Đúng message, `typed` | Từ 99% | 325/325, 100% | — | Đạt |
| Binding | Độ phủ | Từ 95% | 822/822, 100% | — | Đạt |
| Binding | Bind thử | Mọi lần chạy | 49/49 | — | Đạt |
| Binding | Xác nhận binding theo vị trí | Sau số đo đầu | Chưa đo | Chưa đo | Chờ |
| Binding | Số lần ghi đè trên một pack | Báo cáo | Chưa đo | Chưa đo | Chờ |
| Deviation | Sai lệch giả | 0 | Chưa đo | Chưa đo | Thuộc R2 |

Theo Bảng 4, mười trong mười một số đo có mức và có dữ liệu đều đạt. Số chưa đạt, đúng outcome, có một nguyên nhân duy nhất trên trace lab: ở năm trace 4G, Attach Accept phải gửi hai lần. Nhãn ghi `late`, còn S6 chưa có outcome này. Trace ghép lặp lại một phần 1a như vậy 79 lần, nên tỉ lệ của nó thấp hơn. Việc sửa thuộc R2-04.

Bốn message bị gán thừa nằm ở `lab/5g/2a` (frame 293, 294) và `lab/5g/11a` (frame 1044, 1045). Chúng là message của node, không của UE nào. SAD không đặt ngưỡng cho số đo này.

Hai số đo của binding ghi "Chưa đo" cần audit event từ việc duyệt thật của một Reviewer. Số lần ghi đè có dữ liệu khi Owner duyệt pack trong Studio. Số đo theo vị trí còn cần một trace có NAS mã hoá, vì bộ nhãn hiện không có binding loại này.

**Các con số này hẹp hơn vẻ ngoài của chúng.** Có ba lý do:

1. Signature và nội dung được viết khi đã thấy chính các trace này.
2. 18 trong 20 file nhãn còn là nháp, và phần lớn do Claude dán, không mù. Nhãn và kết quả có thể sai cùng một kiểu.
3. Mọi trace đến từ cùng phần mềm lab. Trace thật của nhiều hãng chưa được thử.

**Tổng kết §4.** R1 đạt mức đề xuất trên bộ hiện có, trừ outcome. Con số 100 phần trăm là kết quả trên trace lab, không phải lời hứa về mạng thật. TST-PSIM-007 và TST-PSIM-008 có chi tiết; cả hai còn là bản nháp.

## 5. Danh sách biến thể

Mục này xếp 23 biến thể P1 theo bốn điều kiện "xong" của mục G.3.6. Bảng 5 gom các biến thể có cùng tình trạng. Cách đọc: cột "Pack" nói về pack lab do công cụ duyệt tự động.

**Bảng 5 - Biến thể theo bốn điều kiện**

| Biến thể | Số | Nội dung đã duyệt | Signature | Bind thử | Pack | Tình trạng |
|---|---|---|---|---|---|---|
| `4g/1a`, `2a`, `3a`, `4a`, `5a`, `6a`, `8a`, `9a`, `10a` | 9 | Có | Có | Đạt | Có, chờ Owner duyệt | Xong sau khi Owner duyệt pack |
| `5g/1a`, `1b`, `2a`, `3a`, `4a`, `5a`, `6a`, `8a`, `9a`, `10a`, `11a` | 11 | Có | Có | Đạt | Có, chờ Owner duyệt | Xong sau khi Owner duyệt pack |
| `4g/11a` | 1 | Có | Có, chưa thử được | Chưa có trace | Chưa có | **Xong, chờ trace**, theo W-10 |
| `4g/7a`, `5g/7a` | 2 | Có | Không cần | Không cần | Không cần | Xong: không có message ở mạng lõi |

Theo Bảng 5, danh sách "chờ trace" chỉ có **một** biến thể, `4g/11a`, trong khi W-10 của IMP-PSIM-001 cho phép tối đa bảy. MME của Open5GS không có giao diện S10; lệnh đã thử và lỗi nằm ở `test/golden/COVERAGE.md`, Bảng 4.

Có một chỗ hai tài liệu nói khác nhau. Mục G.3.6 đòi biến thể "xong, chờ trace" phải qua bind thử, còn W-10 thì không, và `4g/11a` không thể qua khi chưa có trace. Báo cáo này theo W-10, vì W-10 nói riêng về các biến thể không có trace. SAD nên được vá cho khớp.

Ngoài ra, 32 bước tuỳ chọn của các biến thể trên chưa gặp message thật nào. `make accuracy` nêu tên từng bước. Không có khác biệt mềm nào đang mở: lần chạy `make test-golden` không báo nhãn mới.

## 6. Số liệu cho cổng G1

Cổng G1 hỏi hai điều: công biên soạn thật, và độ chính xác. Mục 4 trả lời điều thứ hai. Mục này trả lời điều thứ nhất, và thêm nhịp làm việc của R1 để ước lượng R2. Nguồn là `docs/plans/STATUS.md` và GitHub. Bảng 6 nêu các số. Cách đọc: cột "Để so" là ước lượng hoặc mục tiêu đã có trước.

**Bảng 6 - Công và nhịp của R1**

| Đại lượng | Số thật | Để so |
|---|---|---|
| Work package đã xong | 94/101 | Một việc đang làm, năm việc chưa bắt đầu, một việc lùi sang R2 |
| Từ mở tới merge pull request, trung vị | 89 phút; lâu nhất 18 giờ | R0: 44 phút |
| Pull request đã merge cho mỗi work package xong | 123 cho 94, khoảng 1,3 | Mục tiêu dưới 1,5 |
| Soạn ba biến thể đầu, 60 bước | 0,4 giờ máy | SAD Bảng D6-5: khoảng 24 đến 42 giờ người, chưa tính signature |
| Owner duyệt một biến thể | Khoảng 25 phút | SAD không tách riêng số này |

Theo Bảng 6, việc viết không còn là chỗ chậm; việc duyệt của Owner mới là chỗ chậm. Cột "Để so" của dòng thứ tư là 6 giờ cho mỗi biến thể, cộng 0,1 đến 0,4 giờ cho mỗi bước. Hai dòng cuối chỉ dựa trên ba biến thể đầu. Số 25 phút còn dựa trên cách hiểu "mỗi biến thể", mà Owner chưa xác nhận. Với 30 biến thể P2 và P3 của R2, cách tính này cho khoảng 12 giờ rưỡi duyệt của Owner. Đây là ước tính, và các biến thể lỗi có thể cần lâu hơn.

## 7. Việc còn thiếu để có bản 1.0

Mục này liệt kê mọi điều kiện trước khi báo cáo thành bản nghiệm thu. Bảng 7 xếp chúng theo thứ tự nên làm. Cách đọc: cột "Chặn nghiệm thu" cho biết R1 có đóng được khi thiếu dòng đó không.

**Bảng 7 - Việc còn thiếu**

| # | Việc | Ai | Work package | Chặn nghiệm thu |
|---|---|---|---|---|
| 1 | Duyệt pack của 20 biến thể trong Studio, trên máy staging hoặc production | Owner | Sau R1-23b | Có, tiêu chí 2 và 8 |
| 2 | Cài máy staging; chạy `make e2e` và `make measure-popup` tới máy đó | Owner, Claude giúp | R1-23b | Có, tiêu chí 4 |
| 3 | Cài production; có sao lưu hằng ngày và một lần phục hồi thử | Owner, Claude giúp | R1-23c | Có, tiêu chí 8 và 9 |
| 4 | Quyết định về ba trace nhận sai kiểu | Owner | Báo cáo này | Có, tiêu chí 3 |
| 5 | Ý kiến pháp lý về nội dung 3GPP (PD-02, OW-03) | Owner | — | Có, với việc xuất bản, theo SAD G.5.3 |
| 6 | Kiểm tiếp cận bằng tay, theo Phụ lục A | Owner hoặc người được giao | Báo cáo này | Có, theo SAD G.3.5 |
| 7 | Duyệt TST-PSIM-004 bản 1.2, TST-PSIM-007 và TST-PSIM-008 | Owner | — | Nên có: báo cáo này dùng số của chúng |
| 8 | Xác nhận 18 file nhãn còn là nháp | Owner | — | Không, nhưng làm số ở Bảng 4 đáng tin hơn |
| 9 | Nhận trace thật, và số đo 4 của R0 | Trace Custodian | R1-24a, R1-24b | Không, theo IMP-PSIM-001 Mục 13 |
| 10 | Đo QR-02 trên máy tám nhân | Claude, khi có máy | R1-23b | Không: đã đạt trên máy bốn nhân, chờ duyệt ở dòng 7 |

Theo Bảng 7, sáu dòng đầu chặn nghiệm thu, và cả sáu cần Owner hoặc người được giao. Dòng 9 không chặn, vì plan đã tách nghiệm thu trên trace lab khỏi trace thật.

**Lỗi đã biết.** Hai lệnh `psim bind` chạy cùng lúc trên một bản nội dung mới có thể làm một lệnh báo lỗi (issue #310). Bản sửa ở PR #316 chưa merge khi báo cáo này được viết. Khi PR đó vào `main`, `make lab-evidence` cần chạy lại cho bản 1.0.

Hình 2 vẽ đường từ bản nháp này tới cổng G1. Cách đọc: từ trên xuống; hình thoi là quyết định của Owner.

**Hình 2 - Đường tới cổng G1**

```mermaid
flowchart TD
    D["Bản nháp 0.1, trace lab"] --> S["R1-23b: máy staging<br/>đo popup, duyệt pack"]
    S --> P["R1-23c: production<br/>sao lưu và phục hồi"]
    D --> L["Làm được ngay<br/>ba trace sai kiểu, tiếp cận, PD-02"]
    P --> F["Bản 1.0 với số đo cuối"]
    L --> F
    F --> G{"Cổng G1:<br/>R1 đạt?"}
    G -->|"Có"| N["Bản 0.2.0 và R2"]
    G -->|"Chưa"| X["Sửa, rồi đo lại"]
    X --> F
```

Theo Hình 2, nhánh bên phải không phải chờ máy staging. Cổng G1 còn cần bốn quyết định khác, không thuộc báo cáo này: tiêu chí của R2 (PD-11), cách hiện kết cục lỗi (PD-05), work package của R2 (R1-25b), và EXC-013 về máy cloud, vốn hết hạn ở cổng G1.

## 8. Kết luận

Trên trace lab, R1 làm được điều nó hứa: 20 biến thể có bằng chứng, người học mở được mọi bước trên hai trình duyệt, và định danh không lọt ra ngoài trong mọi phép quét. Ba điều chưa được chứng minh là PSIM chạy trên máy của Owner, một người đã duyệt các pack, và PSIM đọc đúng trace thật. Hai điều đầu cần có trước khi R1 được coi là đạt.

## Phụ lục A. Danh sách kiểm tiếp cận bằng tay

SAD G.3.5 đòi một người thử Viewer trước mỗi release có thay đổi giao diện. ADR-PSIM-096 giao việc này cho R1-25a. Máy đã kiểm phần của nó: axe không tìm ra lỗi nào ở 23 biến thể, hai theme và hai trình duyệt, và có phép thử chỉ dùng bàn phím. Claude không dùng được trình đọc màn hình, nên phần này **chưa làm**.

Bảng 8 là danh sách, lấy từ Bảng E1-5 của SAD. Cách đọc: làm với `4g/3a` và `5g/1a`; điền cột cuối là "Đạt" hoặc mô tả lỗi.

**Bảng 8 - Danh sách kiểm bằng tay**

| # | Việc | Kết quả mong đợi | Kết quả |
|---|---|---|---|
| A-1 | Chỉ dùng bàn phím, đi từ Home tới một biến thể | Luôn thấy tiêu điểm đang ở đâu | Chưa làm |
| A-2 | Dùng phím mũi tên qua các bước, Enter, rồi Escape | Popup mở; khi đóng, tiêu điểm về đúng bước | Chưa làm |
| A-3 | Bật trình đọc màn hình, nghe một bước trên diagram | Nghe được số bước, message, hai đầu và trạng thái | Chưa làm |
| A-4 | Chuyển sang dạng danh sách, nghe ba bước | Cùng nội dung và thứ tự với hình | Chưa làm |
| A-5 | Mở popup bằng trình đọc màn hình, qua ba tab | Nghe được tên tab và cấp của node trong cây | Chưa làm |
| A-6 | Xem diagram ở chế độ thang xám của hệ điều hành | Vẫn phân biệt được có gói và không có gói | Chưa làm |
| A-7 | Bật chế độ giảm chuyển động, chạy story | Biểu tượng nhảy thẳng, không có hoạt cảnh | Chưa làm |
| A-8 | Phóng trang lên 200 phần trăm | Đọc và bấm được mọi phần | Chưa làm |

Theo Bảng 8, việc này không cần máy staging: `make web-preview WEB_CONTENT=content WEB_DATA_DIR=.data/lab` mở cùng giao diện trên một máy phát triển.
