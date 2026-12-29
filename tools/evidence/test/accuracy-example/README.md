# Bộ nhỏ để kiểm `make accuracy`

Bộ này cho biết lệnh `make accuracy` có tính đúng không. Nó có một trace giả với bốn UE và năm procedure. Kết quả của máy được viết tay và có lỗi cài sẵn, nên mọi con số dưới đây tính được trên giấy, không cần chạy pipeline. Chạy: `make accuracy RESULTS=tools/evidence/test/accuracy-example`.

Bảng 1 nêu các lỗi cài sẵn. Cách đọc: `ue` là UE thật, `c` là UE Context của máy, `p` là procedure thật, `i` là instance của máy.

**Bảng 1 - Lỗi cài sẵn**

| Lỗi | Ở đâu |
|---|---|
| Một lỗi gộp | `c1` chứa message của `ue1` và `ue2` |
| Một lỗi tách | `ue3` nằm ở `c2` và `c3` |
| Một lỗi biến thể | `p2` là 4g/1a, máy nhận là 4g/1c |
| Một procedure bị sót, một instance thừa | `p5` không có instance; `i5` không ứng với procedure nào |
| Một outcome sai | `p4` kết thúc tốt, máy ghi `timeout` |
| Một binding sai, một bước không có binding | `s4` trỏ tới message 11 thay cho 12; `s8` trống |
| Một message bị sót, một message thừa | 53 của `ue4` không có UE Context; 5 là message của node |

Theo Bảng 1, ba lỗi đầu là ba lỗi mà phép kiểm của R1-17a yêu cầu. Các lỗi khác có mặt để mỗi dòng của báo cáo khác 0 và khác 100 phần trăm, trừ dòng `anchor`.

Bảng 2 là phép tính bằng tay. Cách đọc: cột "Số đếm" là tử số trên mẫu số.

**Bảng 2 - Số tính bằng tay**

| Số đo | Số đếm | Cách đếm |
|---|---|---|
| UE Context bị gộp | 1/4 | `c1`, trong bốn context |
| UE bị tách | 1/4 | `ue3`, trong bốn UE |
| Message có liên kết yếu | 2/21 | 50 và 51, trong 21 message có context |
| Message của UE bị sót | 1/21 | 53, trong 5 + 4 + 4 + 8 message; frame 13 có hai message |
| Message của node bị gán UE | 1/2 | 5, trong hai message 5 và 6 |
| Độ phủ | 4/5 | Thiếu `p5` |
| Độ đúng | 4/5 | Thừa `i5` |
| Đúng biến thể | 3/4 | `i2` sai, trong bốn instance đã ghép |
| Đúng outcome | 3/4 | `i4` sai |
| Mức "Chắc" mà đúng biến thể | 2/3 | `i1`, `i2`, `i4` có điểm từ 0,8; `i2` sai |
| Binding `anchor` đúng | 2/2 | `s2`, `s6` |
| Binding `typed` đúng | 1/2 | `s3` đúng, `s4` sai |
| Bước có binding | 4/5 | Thiếu `s8` |

Theo Bảng 2, instance thừa `i5` có một trong hai message nằm trong `p5`. Một nửa là chưa đủ để ghép, nên `p5` vẫn bị tính là sót. Phép thử `test_measure_accuracy.py` so báo cáo với đúng bảng này.
