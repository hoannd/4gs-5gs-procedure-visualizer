# TST-PSIM-007 Báo cáo đo phần nhận diện procedure

| Trường | Giá trị |
|---|---|
| Document ID | TST-PSIM-007 |
| Version | 0.1 |
| Status | Draft |
| Date | 2026-12-31 |
| Work package | R1-11d (`PSIM-118`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan) |

## 1. Tóm tắt

Báo cáo này trả lời hai câu hỏi: stage S6 nhận đúng procedure tới đâu, và có cần chỉnh trọng số không. Người đọc dùng nó để quyết định R1-12b được bắt đầu, và để biết con số này đáng tin tới mức nào.

- **Ba mức của R1-11d đều đạt.** Trên 20 trace lab có nhãn, độ phủ, độ đúng và đúng biến thể đều là 55/55.
- **Không trọng số nào được đổi.** Ở cả 55 lần, mọi điều kiện xét được của biến thể đúng đều đạt, nên đổi trọng số không đổi kết quả.
- **Một điều kiện còn thiếu đã được thêm.** 5g/11a không có xác thực từng bị gọi là 5g/1d. ADR-PSIM-091 ghi cách sửa.
- **Bằng chứng còn hẹp.** Mọi trace đến từ lab, và chỉ có biến thể P1. Con số 100 phần trăm không phải là lời hứa về trace thật.

## 2. Cách đo

Mục này nêu dữ liệu và phép đo, để người khác làm lại được. Công thức theo SAD-PSIM-001 mục G.3.3 và ADR-PSIM-019. Hình 1 vẽ ba phép đo. Cách đọc: đi từ trái sang phải.

**Hình 1 - Ba phép đo**

```mermaid
flowchart LR
    A["20 trace lab có nhãn"] --> B["make accuracy: S1 tới S7"]
    A --> C["Ghép thành trace 20 MB, 158 UE"]
    C --> D["make accuracy LARGE_MB=20"]
    B --> E["Bỏ từng loại message, chạy lại S6"]
    B --> F["Số đo của Mục 3"]
    D --> F
    E --> G["Điều kiện yếu, Mục 4"]
```

Theo Hình 1, hai phép đo đầu cho biết kết quả đúng tới đâu. Phép thứ ba cho biết kết quả dễ hỏng ở đâu. Hai phép đầu chạy lại được bằng `make accuracy`. Phép thứ ba là một script dùng một lần, không nằm trong repo.

Mọi số ở báo cáo này được đo ngày 2026-12-31, với Wireshark 4.6.11, sau khi có điều kiện mới của ADR-PSIM-091. Chỗ nào là số trước khi sửa thì có ghi rõ.

## 3. Kết quả

Mục này nêu số đo, rồi ma trận nhầm lẫn. Bảng 1 nêu số đo của nhóm phát hiện. Cách đọc: mỗi ô có số đếm rồi tỉ lệ; cột "Mức" lấy từ Bảng G3-5 của SAD.

**Bảng 1 - Số đo của nhóm phát hiện**

| Số đo | Mức | 20 trace lab | Trace ghép 158 UE | Kết quả |
|---|---|---|---|---|
| Độ phủ, biến thể P1 | Từ 95 phần trăm | 55/55, 100 | 395/395, 100 | Đạt |
| Độ đúng | Từ 95 phần trăm | 55/55, 100 | 395/395, 100 | Đạt |
| Đúng biến thể | Từ 90 phần trăm | 55/55, 100 | 395/395, 100 | Đạt |
| Mức "Chắc" mà đúng biến thể | Từ 95 phần trăm | 54/54, 100 | 395/395, 100 | Đạt |
| Đúng outcome | Từ 95 phần trăm | 50/55, 90,9 | 316/395, 80,0 | Chưa đạt, thuộc R2-04 |

Theo Bảng 1, ba mức mà R1-11d đòi đều đạt. Đúng outcome chưa đạt vì một lý do duy nhất: nhãn ghi `late` khi Attach Accept phải gửi hai lần, và S6 chưa có outcome `late`. Việc đó thuộc R2-04. Vì vậy `make accuracy ARGS="--require detection"` vẫn trượt cho tới R2-04.

Bảng 2 là ma trận nhầm lẫn của 20 trace lab. Cách đọc: mỗi dòng là một biến thể thật; "Nhận thành biến thể khác" đếm các ô ngoài đường chéo; hai cột cuối nêu biến thể khác có điểm cao nhất, từ 0 đến 1.

**Bảng 2 - Ma trận nhầm lẫn và khoảng cách tới biến thể gần nhất**

| Biến thể thật | Số lần | Nhận đúng | Nhận thành biến thể khác | Điểm tin cậy thấp nhất | Biến thể gần nhất | Điểm của nó |
|---|---|---|---|---|---|---|
| 4g/1a | 9 | 9 | 0 | 1,00 | 4g/1c | 0,00 |
| 4g/2a | 1 | 1 | 0 | 1,00 | 4g/10a | 0,25 |
| 4g/3a | 4 | 4 | 0 | 1,00 | 4g/3b | 0,00 |
| 4g/4a | 1 | 1 | 0 | 1,00 | 4g/4b | 0,00 |
| 4g/5a | 1 | 1 | 0 | 1,00 | Không có | — |
| 4g/6a | 1 | 1 | 0 | 1,00 | Không có | — |
| 4g/8a | 1 | 1 | 0 | 1,00 | Không có | — |
| 4g/9a | 1 | 1 | 0 | 1,00 | Không có | — |
| 4g/10a | 1 | 1 | 0 | 0,69 | 4g/2b | 1,00 |
| 5g/1a | 11 | 11 | 0 | 0,96 | 5g/1d | 0,50 |
| 5g/1b | 11 | 11 | 0 | 1,00 | Không có | — |
| 5g/2a | 1 | 1 | 0 | 1,00 | 5g/2c | 0,33 |
| 5g/3a | 5 | 5 | 0 | 1,00 | 5g/3b | 0,00 |
| 5g/4a | 1 | 1 | 0 | 1,00 | 5g/4b | 0,00 |
| 5g/5a | 1 | 1 | 0 | 1,00 | Không có | — |
| 5g/6a | 1 | 1 | 0 | 1,00 | Không có | — |
| 5g/8a | 1 | 1 | 0 | 1,00 | Không có | — |
| 5g/9a | 1 | 1 | 0 | 1,00 | Không có | — |
| 5g/10a | 1 | 1 | 0 | 0,85 | 5g/2b | 1,00 |
| 5g/11a | 1 | 1 | 0 | 0,95 | 5g/1d | 0,67 |

Theo Bảng 2, mọi số đếm nằm trên đường chéo. Hai dòng đáng chú ý là 4g/10a và 5g/10a: 10a và 2b có cùng điều kiện, nên luôn hoà điểm (ADR-PSIM-080). Vì hoà, điểm phân loại của chúng chỉ còn một nửa. Riêng 4g/10a có điểm 0,69, tức mức "Cần xem", vì MME của lab còn gửi Delete Session Request trước Detach Request. Đó là lần duy nhất trong 55 lần không ở mức "Chắc".

## 4. Có cần chỉnh trọng số không

Ma trận không có nhầm lẫn nào thì không chỉ ra được điều kiện yếu. Vì vậy mục này xét thêm hai điều: trọng số có ảnh hưởng tới 55 kết quả hay không, và kết quả hỏng khi nào.

**Trọng số không ảnh hưởng tới 55 kết quả này.** Điểm của một biến thể là tổng trọng số của điều kiện đúng, chia cho tổng trọng số của điều kiện xét được. Ở cả 55 lần, biến thể đúng có điểm 1, tức mọi điều kiện xét được đều đúng. Điểm đó là 1 với mọi bộ trọng số dương. Không biến thể nào khác đạt 1, trừ cặp 10a và 2b. Vì vậy bộ nhãn hiện có không cho căn cứ nào để chọn một bộ trọng số khác.

**Kết quả hỏng khi nào.** Tôi bỏ lần lượt từng loại message, rồi từng giao diện, khỏi 20 trace và chạy lại S6. Bảng 3 nêu kết quả. Cách đọc: mỗi ca là một procedure mất một loại message hoặc một giao diện mà nó có dùng; "Sai mà Chắc" là loại nguy hiểm nhất.

**Bảng 3 - Kết quả khi bỏ bớt message**

| Bỏ đi | Số ca | Vẫn đúng biến thể | Không còn tìm thấy | Sai, điểm dưới 0,8 | Sai mà Chắc |
|---|---|---|---|---|---|
| Một loại message | 557 | 501 | 27 | 15 | 14 |
| Một giao diện | 189 | 116 | 57 | 7 | 9 |

Theo Bảng 3, phần lớn ca vẫn đúng hoặc không còn tìm thấy. Trước khi sửa, cột "Sai mà Chắc" của dòng đầu là 15; ca được sửa là 5g/11a không có Authentication Request.

Bảng 4 chia các ca "Sai mà Chắc" theo nguyên nhân. Cách đọc: cột cuối nói vì sao sửa hoặc không sửa.

**Bảng 4 - Các ca sai mà điểm từ 0,8**

| Bỏ đi | Kết quả sai | Có thể xảy ra ở mạng đúng spec không | Việc làm |
|---|---|---|---|
| Authentication Request của 5g/11a | 5g/1d | Có: TS 23.502, clause 4.2.2.2.2, bước 8 | Đã sửa ở ADR-PSIM-091 |
| UEContextTransfer hoặc response của nó, ở 5g/11a | 5g/1d | Không: 11a cần cả hai | Không sửa: trace thiếu gói |
| UE Context Release Request của 4g/3a | 4g/3b | Không: đó là định nghĩa của 3b | Không sửa: trace thiếu gói |
| TAU Request hoặc Registration Request của 5a, 8a, 9a | 3a, 3b hoặc 6a | Không | Không sửa: chỉ còn phần sau của chuỗi |
| UE Context Release Complete của 9a | 3a hoặc 3b | Không | Không sửa: trace thiếu gói |
| Toàn bộ NAS hoặc N1 của 2a, 5a, 8a, 9a, 10a | 2c, 3a, 3b hoặc 6a | Chỉ khi trace không có NAS | Không sửa: giới hạn của trace |

Theo Bảng 4, chỉ một ca là lỗi của signature. Các ca khác cho một bài học về ngưỡng 0,8: mức "Chắc" nghĩa là message đang có khớp tốt, không nghĩa là trace đủ gói. Bước duyệt của con người vẫn cần.

## 5. Kiểu trace và gợi ý của Studio

ADR-PSIM-086, điểm N-7, giao cho R1-11d xem lại cách hệ thống hiểu một trace có 11a rồi 1b. Mục này nêu kết quả.

Trên 20 trace lab, Studio gợi ý đúng biến thể chính ở 19 trace. Trace còn lại là `lab/5g/11a`: 1b xuất hiện hai lần, nên hệ thống gọi nó là trace dài và không gợi ý. Tôi cũng thử trace này từ lúc 11a bắt đầu. Hệ thống khi đó gọi nó là trace một case, và gợi ý 1b thay vì 11a.

Tôi không đổi luật này. Nó chỉ ảnh hưởng tới gợi ý lúc mở trace; danh sách instance vẫn có đúng 11a. Bằng chứng mới có một trace. Nên xem lại khi có trace thật ở R1-24a.

## 6. Giới hạn và bước tiếp theo

Mục này nêu điều mà con số 100 phần trăm chưa chứng minh. Bảng 5 nêu các giới hạn. Cách đọc: cột cuối là việc làm giới hạn đó nhỏ đi.

**Bảng 5 - Giới hạn của phép đo**

| Giới hạn | Ảnh hưởng | Việc làm tiếp |
|---|---|---|
| Signature được viết khi đã thấy chính các trace này | Số đo có thể cao hơn thực tế | Trace thật ở R1-24a |
| 18 trong 20 file nhãn còn là nháp; phần lớn do Claude dán, không mù | Nhãn và signature có thể sai cùng một kiểu | Owner xác nhận nhãn |
| Không có trace P2 và P3, như 1c, 1d, 3b, 4b | Chưa đo được nhầm lẫn giữa hai biến thể đều có thật | Trace của R2 |
| 4g/11a chưa có trace | Chưa có số cho biến thể này | R1-24a |
| Trace ghép chỉ lặp lại 4g/3a và 5g/3a | 395 lần không phải là 395 bằng chứng độc lập | Không cần |

Theo Bảng 5, trace thật là việc có ích nhất. Khi có nó, chạy lại `make accuracy`: báo cáo của lệnh nay có thêm phần "closest other variant", là hai cột cuối của Bảng 2, để thấy ngay điều kiện nào yếu.

Tóm lại, S6 đạt mức của R1-11d trên bộ nhãn hiện có, trọng số giữ nguyên, và một điều kiện thiếu đã được thêm. R1-12b có thể bắt đầu.
