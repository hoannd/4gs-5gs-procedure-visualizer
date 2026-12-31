# ADR-PSIM-069 Nội dung của case 1 của 5GS và của case 2

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-069 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-31 |
| Work package | R1-16b (`PSIM-137`), R1-16c (`PSIM-138`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả chín điểm ngày 2026-12-31 |
| Bản vá của SAD | Văn bản ở Bảng 5; gom vào bản SAD kế tiếp, không sửa SAD ở pull request này |
| Nguồn | SAD-PSIM-001 bản 1.23, mục D.3.3, D.4.2, D.4.3, Z.2.9 và Z.3; ADR-PSIM-043; ADR-PSIM-045; ADR-PSIM-046 |

## 1. Bối cảnh

R1-16b viết nội dung của 5g/1a và 5g/1b. R1-16c viết nội dung của 4g/2a và 5g/2a. Khi viết, có chín điểm mà SAD để ngỏ, hoặc SAD, spec và trace lab nói khác nhau. Tài liệu này ghi chín điểm đó, cách nội dung đang làm, và lý do. Owner đã duyệt cả chín điểm ngày 2026-12-31.

Cách tìm ra: mỗi bước được so với clause đang mở trong kho spec, rồi được so với message của trace lab. Sau đó pipeline chạy trên bốn trace lab. Clause và phiên bản của từng bước nằm ở `verification.yaml`, cạnh file biến thể.

## 2. Quyết định

Bảng 1 nêu chín điểm. Cách đọc: cột "SAD nói" lấy từ bản 1.23; cột "Nội dung đang làm" là cách Owner đã duyệt; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Chín điểm Owner đã duyệt**

| Mã | SAD nói | Nội dung đang làm | Đổi về sau |
|---|---|---|---|
| N-1 | Bảng D4-4, s4: SMF ghi mình ở UDM ngay khi nhận phiên | SMF ghi mình sau khi UPF nhận địa chỉ của gNB: hai step `s16b` và `s16c`. `s4` đến `s4c` chỉ còn lấy dữ liệu và đăng ký nhận thay đổi | Dễ |
| N-2 | Bảng D4-3: Initial Context Setup đi cùng Registration Accept, sau các bước với UDM và PCF | Giữ như SAD. TS 23.502 có thể đặt nó sớm hơn, ở bước 9c | Dễ |
| N-3 | Bảng D3-8: P-GW hỏi PCRF trước, rồi trả lời S-GW | Giữ như SAD. TS 23.401 đánh số ngược lại: trả lời là bước 7, PCRF là bước 8 | Dễ |
| N-4 | Bảng D4-6: SMF trả lời AMF trước khi gọi PCF và UDM | Giữ như SAD và spec. Trace lab trả lời sau | Dễ |
| N-5 | Bảng D3-8 chỉ có S5 bearer bị giải phóng | Thêm step `s12a`: S1 bearer bị giải phóng. Dải tunnel ở đầu và cuối màn hình cần nó | Dễ |
| N-6 | Mục D.4.2: có lifeline `nrf`, ẩn sẵn | Không có lifeline `nrf`, vì không bước nào của bảng dùng nó. Lời của các bước chọn AUSF, UDM và SMF nêu việc hỏi NRF | Dễ |
| N-7 | Bảng D4-2: s5 và s10 là hai lần gọi cùng một operation. C-4 của ADR-PSIM-043: hai step cùng loại message có `where` riêng | Hai step có cùng `match`. Bind phân biệt theo thứ tự. Message Index không có giá trị nào tách được hai request | Khó hơn khi 1c và 11b dùng lại |
| N-8 | Mục Z.3: signature của ba họ `registration`, `detach`, `deregistration` | Có năm chỗ khác, ở Bảng 2 | Dễ |
| N-9 | Bảng D3-8, D4-3, D4-4 và D4-6 không ghi các bước với PCRF và PCF là tuỳ chọn. Spec cho bỏ chúng khi mạng không dùng chính sách động | Giữ như SAD: bắt buộc. Lời của bước nêu khi nào bước vắng | Dễ |

Theo Bảng 1, N-1 là điểm duy nhất mà nội dung khác một bảng bước của SAD về thứ tự. Bốn điểm N-2 đến N-5 giữ thứ tự của SAD.

Hình 1 vẽ N-1. Cách đọc: đi từ trái sang phải; nét liền là spec, trace lab và nội dung; nét đứt là Bảng D4-4.

```mermaid
flowchart LR
    CR["CreateSMContext - s3"] --> SD["Lấy dữ liệu thuê bao - s4"]
    SD --> N4["Lập phiên N4 - s8 và s9"]
    N4 --> GN["gNB trả lời - s14"]
    GN --> MO["Sửa phiên N4 - s16"]
    MO --> RG["SMF ghi mình ở UDM - s16b"]
    SD -.-> RO["SMF ghi mình ở UDM theo SAD"]
    RO -.-> N4
```

**Hình 1 - Chỗ của việc SMF ghi mình ở UDM**

Theo Hình 1, SMF chỉ ghi mình khi phiên đã dựng xong. TS 23.502 V19.10.0, clause 4.3.2.2.1, đặt việc này ở bước 16c. Trace `lab/5g/1b` cũng có thứ tự đó. Nếu giữ thứ tự của SAD, người xem học một thứ tự mà cả spec và trace đều không có.

**N-2.** Bước 9c của TS 23.502, clause 4.2.2.2.2, chỉ xảy ra khi gNB đã xin context của UE. TS 38.413 V19.4.0, clause 8.3.1 và 8.6.1.2, không quy định thời điểm so với các bước với UDM. Vì vậy thứ tự của SAD là một trường hợp đúng, và là trường hợp của trace lab.

**N-9.** Nếu mạng không dùng chính sách động, công cụ có thể báo các bước này là bị thiếu. Trace lab có cả PCRF và PCF, và bước bắt buộc giúp thấy ngay khi chúng im lặng. Các bước cùng loại ở 4g/1a đã được duyệt theo cách này.

**N-3.** Clause không nói P-GW phải chờ gì trước khi trả lời. Trace lab có thứ tự của SAD. Hai cách đều đúng với người xem; giữ SAD thì các biến thể 2b đến 2d, vốn dùng chung phần lõi này, không phải đổi.

Bảng 2 nêu năm chỗ của N-8. Cách đọc: mỗi dòng là một điều kiện của signature.

**Bảng 2 - Chỗ signature khác mục Z.3**

| Họ | SAD nói | Đang làm | Lý do |
|---|---|---|---|
| `5g/registration` | Bắt đầu ở mọi Registration Request | Chỉ khi loại là initial. R1-16d và R1-16f thêm periodic và mobility | Chưa có signature của 5a, 8a và 9a, nên một lần đăng ký định kỳ sẽ bị gọi sai là 1a |
| `5g/pdu-session-establishment` | Phân biệt 1b bằng `request_type` của message NAS | Dùng `request_type` của CreateSMContext | Trong Message Index, giá trị này nằm ở message bao ngoài, không ở PDU Session Establishment Request |
| `4g/detach` | Mọi Cancel Location Request là một chỗ bắt đầu | Chỉ khi lý do là rút thuê bao | HSS cũng gửi message này khi UE đổi MME |
| `5g/deregistration` | Notification huỷ đăng ký của UDM là một chỗ bắt đầu | Chỉ là điều kiện của 2d | UDM cũng gửi notification này khi UE đổi AMF |
| `4g/detach`, `5g/deregistration` | Kết thúc ở Detach Accept hoặc ở UE Context Release Complete, tuỳ message nào tới trước | Chờ UE Context Release Complete. Detach Accept chỉ dùng khi không có message đó | Nếu không, ba bước cuối nằm ngoài instance, và họ `s1-release` hoặc `an-release` có thể nhận chúng |

Theo Bảng 2, năm chỗ đều làm cho máy chặt hơn. Mục Z.3 cũng cần `ue_state`, nên sáu họ khác có thêm `ue_state_after`, theo ADR-PSIM-045. Hai failure signature chưa viết được: PDU Session Resource Setup Response có phiên không dựng được, vì Message Index chưa có giá trị đó; và T3422, vì Detach Request của UE và của mạng có cùng tên.

## 3. Kết quả trên trace lab

Mục này cho biết pipeline có nhận ra và gán đúng bốn biến thể không. Bốn trace lab của chúng được đưa qua S1 đến S7.

Bảng 3 nêu kết quả. Cách đọc: cột "Không quan sát được" là các bước trên Uu; điểm là điểm tin cậy của S6, cao nhất là 1.

**Bảng 3 - Kết quả của S6 và S7 trên trace lab, theo số bước loại message**

| Biến thể | Bước message | Có gói | Không quan sát được | Không tìm thấy | Điểm |
|---|---|---|---|---|---|
| 5g/1a | 26 | 24 | 2 | 0 | 0,9636 |
| 5g/1b | 23 | 22 | 1 | 0 | 1,0 |
| 4g/2a | 11 | 9 | 1 | 1, là `s9` tuỳ chọn | 1,0 |
| 5g/2a | 17 | 16 | 1 | 0 | 1,0 |

Theo Bảng 3, S6 gọi đúng tên cả bốn, và mọi bước bắt buộc và quan sát được đều có gói. UE của lab 4G tắt máy, nên không có Detach Accept. Kết quả đến từ `make test-golden` ngày 2026-12-31.

## 4. Phương án khác

Bảng 4 so các phương án của những điểm có lựa chọn thật.

**Bảng 4 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| N-1 | Giữ ở s4 như SAD | Trái với V19.10.0 và với trace lab |
| N-3 | Đưa s6 lên trước s4 và s5, theo số bước của spec | Số của step không còn theo thứ tự, và trace lab hiện ngược |
| N-5 | Bỏ S1 bearer khỏi dải tunnel | Người xem không thấy đường dữ liệu vô tuyến cũng mất |
| N-6 | Lifeline `nrf` ẩn sẵn, và thêm step hỏi NRF | Bốn đến sáu step nữa cho mỗi biến thể, trong khi spec coi việc này là chọn node |
| N-7 | Thêm vào Message Index một giá trị cho biết method của HTTP | Đổi `adapter_rev`, nên mọi golden và mọi `manifest_id` phải ghi lại |

Theo Bảng 4, N-7 là điểm nên xem lại khi có lý do khác để đổi adapter của SBI.

## 5. Hệ quả

Bốn biến thể đi vào bản phát hành, và Bảng 5 được đưa vào bản SAD kế tiếp. Nếu sau này Owner chọn khác ở một điểm, chỉ nội dung và golden của biến thể đó đổi; mã không đổi.

R1-16b cũng sửa một lỗi của lệnh build: biến thể không có `tunnels` hoặc không có `counterpart` thì build dừng. 5g/1a và 5g/1b là hai biến thể đầu tiên như vậy.

## 6. Bản vá của SAD

Bảng 5 nêu văn bản vá. Cách đọc: mỗi dòng là một chỗ của SAD 1.23.

**Bảng 5 - Văn bản vá**

| Điểm | Chỗ | Việc sửa |
|---|---|---|
| N-1 | Bảng D4-4 | s4 chỉ còn Nudm_SDM_Get và Nudm_SDM_Subscribe. Sau s16 thêm dòng Nudm_UECM_Registration, x2, là `s16b` và `s16c` |
| N-5 | Bảng D3-8 | Sau s12 thêm `s12a`, loại U, `enb` và `sgw`: S1 bearer bị giải phóng |
| N-6 | Mục D.4.2, danh sách lifeline của 1a và 1b | Bỏ `nrf`; thêm câu: lời của step nêu việc hỏi NRF |
| N-7 | Đoạn sau Bảng D4-2 | Thêm: s5 và s10 có cùng `match`; Bind phân biệt theo thứ tự |
| N-8 | Bảng Z3-1, Z3-4, Z3-8, Z3-9 và ví dụ ở Z.2.9 | Theo Bảng 2. Trong ví dụ, `attrs.request_type` thành `attrs.cc_request_type` |

Theo Bảng 5, bản vá chạm các part D03a, D04a, Z02 và Z03. N-2, N-3, N-4 và N-9 không cần vá.
