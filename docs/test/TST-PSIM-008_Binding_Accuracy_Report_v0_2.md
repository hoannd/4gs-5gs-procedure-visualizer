# TST-PSIM-008 Báo cáo đo phần gán message vào bước

| Trường | Giá trị |
|---|---|
| Document ID | TST-PSIM-008 |
| Version | 0.2 |
| Status | Draft |
| Date | 2027-01-01 |
| Work package | R1-12b (`PSIM-120`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan) |
| Thay đổi so với bản 0.1 | Số đo sau khi sửa bước `s10a` (`PSIM-299`, PR #300): Mục 1, Bảng 1, Mục 4 và Mục 6 |

## 1. Tóm tắt

Báo cáo này trả lời hai câu hỏi: stage S7 gán message vào bước đúng tới đâu, và nội dung của mỗi biến thể có khớp trace lab không. Người đọc dùng nó để quyết định R1-17d được bắt đầu.

- **Các mức của R1-12b đều đạt.** Mọi binding `anchor` và `typed` đúng: 497/497 và 325/325. Mọi biến thể có trace qua phép bind thử.
- **Mọi bước có nhãn đều có binding: 822/822.** Lần đo đầu, ngày 2026-12-31, cho 821/822: S7 bỏ sót `main/s10a` của `5g/1b`, trên trace `lab/5g/4a`. PR #300 đã sửa lỗi này theo ADR-PSIM-094. Mục 4 nêu nguyên nhân.
- **Phép bind thử nay chặn merge.** Nó nằm trong job `test-golden`, và đã bắt được lỗi cài sẵn ở nội dung.
- **Bằng chứng còn hẹp.** Mọi trace đến từ lab, và phần lớn nhãn còn là nháp do Claude dán.

## 2. Cách đo

Mục này nêu dữ liệu và cách dán nhãn, để người khác làm lại được. Công thức theo SAD-PSIM-001 mục G.3.3, ADR-PSIM-019 và ADR-PSIM-093.

Trước báo cáo này, mỗi trace chỉ có nhãn bước cho một lần chạy, tổng cộng 264 bước. Tôi dán thêm nhãn cho 29 lần chạy khác của `4g/1a`, `4g/3a`, `5g/1a`, `5g/1b` và `5g/3a`, thành 822 bước. Hình 1 vẽ cách dán. Cách đọc: đi từ trái sang phải; nhãn và kết quả của S7 chỉ gặp nhau ở bước so.

**Hình 1 - Nhãn bước đi đường riêng với S7**

```mermaid
flowchart LR
    A["Lần chạy đã có nhãn bước"] --> B["Loại, nơi gửi, nơi nhận và thứ tự của từng message"]
    C["Danh sách message của lần chạy khác"] --> D["Tìm message cùng loại, cùng hai đầu, cùng thứ tự"]
    B --> D
    D --> E["labels.yaml"]
    C --> F["Stage S5, S6, S7"]
    E --> G["So từng bước"]
    F --> G
```

Theo Hình 1, cách dán không dùng signature, `where` của nội dung, hay kết quả của S7. Nó dùng chung danh sách message của S4, nên lỗi của S4 không lộ ra ở phép đo này. Khi số message không khớp, tôi đọc trace: chỉ có Attach Accept gửi lại, và nhãn lấy lần gửi đầu, nằm trong Initial Context Setup Request.

Sáu lần chạy không có nhãn bước. Ba lần là phần Owner dán mù, nên tôi không sửa. Ba lần nằm ở hai file nhãn mà Owner đã xác nhận, và thêm nhãn sẽ đưa file về nháp.

## 3. Kết quả

Bảng 1 nêu số đo của nhóm binding, từ `make accuracy` với Wireshark 4.6.11. Cách đọc: cột "Nhãn cũ" chỉ có 264 bước của 20 lần chạy; hai cột sau có đủ 49 lần. Cột "Trước khi sửa" là lần đo ngày 2026-12-31; cột "Sau khi sửa" là số của PR #300, ngày 2027-01-01.

**Bảng 1 - Số đo của nhóm binding**

| Số đo | Mức | Nhãn cũ | Nhãn mới, trước khi sửa | Nhãn mới, sau khi sửa | Kết quả |
|---|---|---|---|---|---|
| Đúng message, `anchor` | Từ 99 phần trăm | 178/178 | 497/497 | 497/497, 100 phần trăm | Đạt |
| Đúng message, `typed` | Từ 99 phần trăm | 86/86 | 324/324 | 325/325, 100 phần trăm | Đạt |
| Bước có binding | Từ 95 phần trăm | 264/264 | 821/822 | 822/822, 100 phần trăm | Đạt |
| Lần chạy qua phép bind thử | Tất cả | 20/20 | 49/49 | 49/49 | Đạt |

Theo Bảng 1, S7 không gán sai message nào, và nay không bỏ sót bước nào. Chỗ sót của lần đo đầu chỉ thấy được nhờ nhãn mới. Ô 49/49 sau khi sửa được suy ra, không đo lại: so từng bước, chỉ `s10a` đổi, từ thiếu thành có, nên không lần chạy nào đang đạt có thể trượt. Trên các trace này không có binding `typed_first`, `typed_weak`, `positional` hay `window`, nên báo cáo không nói gì về bốn loại đó.

Bảng 2 nêu phép bind thử trên trace của chính mỗi biến thể. Cách đọc: "Bước neo" và "Bước được tính" là số có gói trên tổng số; cột cuối là bước tuỳ chọn mà không trace lab nào có.

**Bảng 2 - Phép bind thử của 20 biến thể**

| Biến thể | Bước neo | Bước được tính | Bước tuỳ chọn chưa được thử |
|---|---|---|---|
| 4g/1a | 13/13 | 25/25 | 0 |
| 4g/2a | 8/8 | 9/9 | 1 |
| 4g/3a | 5/5 | 5/5 | 0 |
| 4g/4a | 5/5 | 6/6 | 2 |
| 4g/5a | 4/4 | 5/5 | 1 |
| 4g/6a | 8/8 | 16/16 | 0 |
| 4g/8a | 10/10 | 18/18 | 1 |
| 4g/9a | 4/4 | 5/5 | 3 |
| 4g/10a | 6/6 | 10/10 | 0 |
| 5g/1a | 14/14 | 24/24 | 0 |
| 5g/1b | 11/11 | 22/22 | 0 |
| 5g/2a | 10/10 | 16/16 | 0 |
| 5g/3a | 7/7 | 7/7 | 0 |
| 5g/4a | 10/10 | 11/11 | 0 |
| 5g/5a | 5/5 | 6/6 | 0 |
| 5g/6a | 14/14 | 16/16 | 6 |
| 5g/8a | 17/17 | 19/19 | 8 |
| 5g/9a | 5/5 | 6/6 | 4 |
| 5g/10a | 10/10 | 16/16 | 0 |
| 5g/11a | 12/12 | 22/22 | 6 |

Theo Bảng 2, mọi biến thể có trace đều đạt đủ. Nhưng 32 bước tuỳ chọn chưa từng gặp message thật, nên lỗi ở đó chưa ai thấy được. Báo cáo của `make accuracy` nêu tên từng bước.

## 4. Bước bị sót ở lần đo đầu, và cách sửa

Mục này giải thích chỗ sót của lần đo ngày 2026-12-31, vì mạng thật có thể gặp nó thường hơn lab. Bảng 3 nêu thời điểm của ba message quanh nó. Cách đọc: thời gian tính từ `N1N2MessageTransfer`, bước `s10`.

**Bảng 3 - Ba message quanh bước `s10a`**

| Bước | Message | `lab/5g/9a`, gắn được | `lab/5g/4a`, bị sót ở lần đo đầu |
|---|---|---|---|
| s11 | PDU Session Resource Setup Request, AMF tới gNB | 2,4 ms | 35,5 ms |
| s10a | Response của N1N2MessageTransfer, AMF tới SMF | 2,6 ms | 53,5 ms |

Theo Bảng 3, ở cả hai trace AMF gửi response sau khi đã gửi message tới gNB. Diagram vẽ response trước. S7 khi đó chỉ cho phép hai giao diện lệch thứ tự tới 10 ms; lần này độ lệch là 18 ms, nên S7 bỏ message đúng và ghi `not_found`. Hệ quả cho người xem là mũi tên của một bước có thật hiện là không có gói.

Mục C.8.2 của SAD đã ghi 10 ms là giá trị khởi đầu, chờ số đo. Có hai cách sửa: tăng giá trị đó, hoặc gắn response theo chính request của nó. Owner đã duyệt cách thứ hai ngày 2027-01-01, ở ADR-PSIM-094, vì một AMF bận có thể chậm hơn bất kỳ giá trị cố định nào. PR #300 làm việc này. Kết quả là `s10a` của `lab/5g/4a` có gói, không bước nào khác đổi, và không file `expected/` nào đổi.

## 5. Phép bind thử có bắt được lỗi không

Tôi cố ý làm hỏng nội dung, chạy phép kiểm, rồi trả nội dung về như cũ. Bảng 4 nêu kết quả. Cách đọc: mỗi dòng là một lỗi cài sẵn.

**Bảng 4 - Lỗi cài sẵn ở nội dung**

| Lỗi | Kết quả |
|---|---|
| `where` của `4g/2a/main/s1` sai chiều | `make accuracy` báo `4g/2a` trượt: bước neo 7/8. `make test-golden` cũng trượt, ở bước duyệt pack |
| Hai bước tuỳ chọn của `4g/4a` thành bắt buộc | Cả hai lệnh báo `4g/4a` trượt: 6/8 bước, 75 phần trăm |

Theo Bảng 4, phép kiểm bắt cả hai loại lỗi mà mục G.3.4 nêu: `where` không khớp, và bước mà mạng thật không làm.

## 6. Giới hạn và bước tiếp theo

Bảng 5 nêu điều mà các con số chưa chứng minh. Cách đọc: cột cuối là việc làm giới hạn đó nhỏ đi.

**Bảng 5 - Giới hạn của phép đo**

| Giới hạn | Ảnh hưởng | Việc làm tiếp |
|---|---|---|
| Nội dung được viết khi đã thấy chính các trace này | Số đo có thể cao hơn thực tế | Trace thật ở R1-24a |
| 18 trong 20 file nhãn là nháp; mọi nhãn bước do Claude dán | Nhãn và nội dung có thể sai cùng một kiểu | Owner xác nhận nhãn |
| 29 lần chạy mới lặp lại năm biến thể, trên cùng phần mềm lab | 822 bước không phải là 822 bằng chứng độc lập | R1-24a |
| 32 bước tuỳ chọn chưa có trace | Chưa biết các bước đó có viết đúng không | Trace thật, hoặc lab cấu hình khác |
| 4g/11a chưa có trace | Chưa có phép bind thử cho biến thể này | R1-24a |

Theo Bảng 5, trace thật là việc có ích nhất. Tóm lại, S7 và nội dung đạt mức của R1-12b trên bộ nhãn hiện có, phép bind thử nay chặn merge, và lỗi về thứ tự message đã được sửa.
