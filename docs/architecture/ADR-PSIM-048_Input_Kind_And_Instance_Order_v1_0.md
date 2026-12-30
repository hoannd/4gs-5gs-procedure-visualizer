# ADR-PSIM-048 Nhận kiểu đầu vào và xếp hạng instance

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-048 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-30 |
| Work package | R1-11c (`PSIM-117`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả sáu điểm ngày 2026-12-30 |
| Bản vá của SAD | Chưa làm; văn bản ở Mục 6 |
| Nguồn | SAD-PSIM-001 bản 1.21, mục C.2.4, C.7.6, E.5.3; IMP-PSIM-001 Mục 13, Bảng 45, dòng R1-11c |

## 1. Bối cảnh

Hệ thống tự nhận hai kiểu trace: "một PCAP mỗi case" và "trace dài" (quyết định Q6). Kiểu này quyết định Studio mở thẳng một instance, hay hiện một danh sách để chọn. Tài liệu này nêu sáu điểm mà SAD và IMP chưa khớp nhau hoặc còn để ngỏ. Owner đã duyệt cả sáu điểm ngày 2026-12-30.

Chỗ không khớp: Hình C2-2 của SAD đòi mọi instance thuộc cùng một case. IMP đòi mọi trace theo biến thể trong bộ golden là "một PCAP mỗi case". Nhưng một trace 4a luôn có Attach (1a) và S1 Release (3a) ở trước, vì UE phải vào idle rồi mới gửi Service Request. Nếu theo đúng Hình C2-2, trace 4a là "trace dài".

Cách kiểm: tôi chạy S1 đến S6 trên cả 21 trace lab, bằng Wireshark 4.6.11 và signature hiện có trên main.

## 2. Quyết định

Bảng 1 nêu sáu điểm. Cách đọc: cột "SAD nói" là câu hiện tại; cột "Mã đang làm" là câu trả lời đã duyệt; cột cuối là lý do ngắn nhất.

**Bảng 1 - Sáu điểm đã duyệt**

| Mã | SAD nói | Mã đang làm | Lý do |
|---|---|---|---|
| V-1 | Mọi instance phải cùng một case | Trước case chính, trace được có case khác. Case chính là case cuối. Một case quay lại sau case khác thì trace là "trace dài" | UE phải attach, và thường phải vào idle, trước khi case bắt đầu |
| V-2 | Số instance không vượt số procedure của case | Bỏ phép thử này | Trace 5g/5a hiện có hai instance 3a, vì chưa có signature 5a |
| V-3 | Studio mở instance có điểm cao nhất | Studio mở instance tốt nhất của biến thể cuối | Ở trace 4a, cả 1a, 3a và 4a đều có điểm 1,0 |
| V-4 | Không nói kết quả nằm ở đâu | Tính khi đọc, không ghi vào kết quả của S6 | Thứ hạng cần scenario, còn S6 không phụ thuộc scenario |
| V-5 | Số bước dự kiến tính từ `coverage` và `cipher_state` | Đếm bước trên các giao diện mà UE có, rồi trừ `ciphered_count` | `coverage` chỉ có giao diện của signature, không đủ giao diện của scenario |
| V-6 | Không có instance thì gắn trace bằng tay | Một UE và không có instance vẫn là "một PCAP mỗi case", nhưng không có đề xuất | Đúng với trường hợp 7a ở mục C.7.6 |

Theo Bảng 1, V-1, V-2 và V-3 đổi điều SAD đã nêu. V-4, V-5 và V-6 làm rõ điều SAD để ngỏ. Kết quả vẫn là một gợi ý: Trace Custodian đổi được kiểu mà không phải chạy lại stage nào.

**Luật nhận kiểu.** Hình 1 vẽ luật mới, thay cho Hình C2-2. Cách đọc: đi từ trên xuống; mỗi hình thoi là một phép thử.

**Hình 1 - Luật nhận kiểu đầu vào**

```mermaid
flowchart TD
  A["Kết quả của S5 và S6, bỏ instance con"]
  B{"Có đúng một UE?"}
  C{"Có case nào quay lại sau một case khác?"}
  L["Trace dài: hiện danh sách instance"]
  P["Một PCAP mỗi case: mở biến thể cuối"]
  A --> B
  B -->|"Không"| L
  B -->|"Có"| C
  C -->|"Có"| L
  C -->|"Không"| P
```

Theo Hình 1, chuỗi 1a, 3a, 4a là một case. Chuỗi 1a, 3a, 4a, 3a là trace dài, vì case 3 quay lại sau case 4.

**Thứ tự xếp hạng.** Bốn tiêu chí giữ đúng như mục C.7.6: outcome, số bước dự kiến có gói, điểm tin cậy, rồi số message đọc được một phần. Khi hai instance bằng nhau ở cả bốn, instance đến trước đứng trước.

## 3. Kết quả trên trace lab

Bảng 2 nêu kết quả của 21 trace. Cách đọc: cột "Instance" là những gì S6 tìm được với signature hiện có, theo thứ tự thời gian; "—" nghĩa là không có.

**Bảng 2 - Kiểu đầu vào của 21 trace lab**

| Trace | Số UE | Instance | Kiểu | Biến thể đề xuất |
|---|---|---|---|---|
| lab/4g/1a | 1 | 1a | Một case | 1a |
| lab/4g/3a | 1 | 1a, 3a | Một case | 3a |
| lab/4g/4a | 1 | 1a, 3a, 4a | Một case | 4a |
| lab/5g/3a | 1 | 3a | Một case | 3a |
| lab/5g/4a | 1 | 3a, 4a | Một case | 4a |
| lab/4g/2a, 6a, 8a | 1 | 1a | Một case | 1a, chưa đúng |
| lab/4g/5a, 9a | 1 | 1a, 3a, 3b | Một case | 3b, chưa đúng |
| lab/5g/5a | 1 | 3a, 3a | Một case | 3a, chưa đúng |
| lab/5g/1a, 1b, 2a | 1 | — | Một case | — |
| long/4g/one-ue | 1 | 1a, 3a, 4a, 3a, 3b, 4a | Trace dài | — |
| long/5g/one-ue | 1 | 3a, 4a, 3a, 3a, 4a | Trace dài | — |
| long/4g/three-ues | 3 | 1a, 1a, 1a, 3a, 4a | Trace dài | — |
| long/5g/three-ues | 3 | 3a, 4a | Trace dài | — |
| long/5g/nas-ciphered | 1 | 3a, 4a, 3b | Trace dài | — |
| long/4g/nas-ciphered | 1 | 1a, 3a, 4a | Một case | 4a, sai kiểu |
| long/5g/sbi-tls | 1 | 3a, 4a | Một case | 4a, sai kiểu |

Theo Bảng 2, cả 14 trace theo biến thể là "một PCAP mỗi case". Hai trace dài một UE và hai trace nhiều thuê bao là "trace dài". Đó là phép kiểm của IMP, và `make test-golden` nay kiểm nó trên 18 trace này.

## 4. Giới hạn đã biết

Có hai giới hạn. Cả hai chỉ làm sai gợi ý, không làm sai bằng chứng.

- **Đề xuất chưa đúng khi biến thể chưa có signature.** Sáu trace ở Bảng 2 thuộc nhóm này. S6 không thấy case chính, nên đề xuất case ở trước nó. Đề xuất sẽ đúng khi R1-16c đến R1-16f thêm signature.
- **Hai trace dài bị nhận là một case.** `long/4g/nas-ciphered` và `long/5g/sbi-tls` kể bốn hoặc năm procedure, nhưng không có case nào lặp lại. Với signature hiện có, kết quả của chúng giống hệt trace 4a. Hai trace này không nằm trong phép kiểm của `make test-golden`.

Giới hạn thứ hai có thể sửa sau R1-16c. Khi đó chuỗi là 1a, 3a, 4a, 2a: UE trở lại trạng thái connected mà nó đã có sau 1a. Một luật "trước case chính, UE không trở lại trạng thái cũ" sẽ nhận ra điều này, nhờ `before` và `after` của scenario.

## 5. Hệ quả và phương án khác

- Kết quả của S6 không đổi, nên `ENGINE_REV` giữ là 2 và không file `expected/` nào đổi.
- `psim detect` in kiểu đầu vào, instance đề xuất và thứ hạng. Tuỳ chọn `--content-rev` thêm số bước dự kiến; `--outcome` đưa một outcome khác lên đầu. `--variant` nay chọn theo thứ hạng, không chỉ theo điểm.
- R1-21a dùng `RankInstancesUseCase` cho endpoint của danh sách instance. Nơi lưu lựa chọn kiểu của Trace Custodian cũng thuộc phần Studio.
- Lời báo khi không có instance (Bảng C7-7) chưa làm; nó thuộc màn hình của Studio.

Bảng 3 nêu phương án khác của các điểm có lựa chọn thật.

**Bảng 3 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| V-1 | Giữ Hình C2-2 | Mọi trace 3a, 4a, 5a và 9a của 4G thành "trace dài"; phép kiểm của IMP trượt |
| V-1 | Dùng `before` và `after` của scenario ngay bây giờ | Chưa sửa được trace nào khi 2a chưa có signature |
| V-2 | Giữ phép thử, chờ signature 5a | Trace 5g/5a trượt phép kiểm cho tới R1-16d |
| V-4 | Ghi kiểu và thứ hạng vào `detection.json` | Mỗi lần sửa scenario phải chạy lại S6; golden đổi |

Theo Bảng 3, cái giá của V-2 là: một trace có hàng chục instance của cùng một case vẫn là "một PCAP mỗi case". Studio khi đó mở instance tốt nhất, và danh sách vẫn có ở một lần bấm.

## 6. Văn bản cần đổi trong SAD

Bảng 4 nêu các câu cần đổi, để người viết bản vá SAD chép vào.

**Bảng 4 - Câu cần đổi trong SAD**

| Điểm | Vị trí | Đổi thành |
|---|---|---|
| V-1, V-2 | Hình C2-2 | Hình 1 của ADR này |
| V-1, V-2 | Mục C.2.4, đoạn sau hình | "Một trace là 'một PCAP mỗi case' khi nó có một UE, và không case nào quay lại sau một case khác. Các case ở trước case cuối là phần đưa UE tới trạng thái đầu." |
| V-3 | Bảng C7-7, dòng "Bước kế tiếp trong Studio" | "Mở thẳng binding editor với instance tốt nhất của biến thể cuối trong trace" |
| V-3 | Bảng C7-7, dòng "Số instance" | "Một hoặc vài instance, gồm cả các case ở trước case chính" |
| V-4 | Mục C.7.6, sau bốn tiêu chí | Thêm: "Kiểu đầu vào và thứ hạng được tính khi đọc. Chúng không nằm trong kết quả của S6." |
| V-5 | Mục C.7.6, tiêu chí 2 | "Số bước quan sát được trên các giao diện mà UE có, trừ `ciphered_count`" |
| V-6 | Mục C.7.6, trường hợp biên | Thêm: "Trace này vẫn là 'một PCAP mỗi case', nhưng không có instance đề xuất." |

Theo Bảng 4, không có thay đổi nào chạm tới lược đồ JSON hay cơ sở dữ liệu.
