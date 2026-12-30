# TST-PSIM-006 Báo cáo khảo sát bảy biến thể khó bắt

| Trường | Giá trị |
|---|---|
| Document ID | TST-PSIM-006 |
| Version | 0.1 |
| Status | Draft |
| Date | 2026-12-30 |
| Work package | R1-02e (`PSIM-85`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan) |

## 1. Tóm tắt

SAD Z.4 và IMP-PSIM-001 nêu bảy biến thể P1 mà lab chưa chắc tạo được: `4g/10a`, `4g/11a`, `5g/6a`, `5g/8a`, `5g/9a`, `5g/10a` và `5g/11a`. Báo cáo này cho biết lab đã tạo được biến thể nào, bằng cách nào, và phần nào của trace không đến từ một sản phẩm có sẵn. Người đọc dùng nó để xác nhận bảng kiểm, và để quyết định về biến thể còn thiếu.

Bảng 1 nêu kết quả. Cách đọc: cột "Message" đếm các dòng trong bảng kiểm, và cột "Frame" là khoảng frame có các message đó.

**Bảng 1 - Kết quả của bảy biến thể**

| Biến thể | Kết quả | Độ lớn | Số frame | Message | Frame |
|---|---|---|---|---|---|
| `4g/10a` | Có trace | 39 KB | 264 | 10 | 223 đến 242 |
| `4g/11a` | Chờ trace, xem Mục 4 | - | - | - | - |
| `5g/6a` | Có trace | 233 KB | 1085 | 16 | 966 đến 995 |
| `5g/8a` | Có trace | 242 KB | 1121 | 19 | 981 đến 1031 |
| `5g/9a` | Có trace | 228 KB | 1022 | 6 | 912 đến 966 |
| `5g/10a` | Có trace | 201 KB | 876 | 16 | 796 đến 845 |
| `5g/11a` | Có trace | 300 KB | 1333 | 26 | 1043 đến 1170 |

Theo Bảng 1, sáu biến thể có trace, và chỉ `4g/11a` phải chờ trace. IMP cho phép tối đa bảy biến thể chờ trace (W-10), nên R1 còn cách xa giới hạn đó. **Sáu bảng kiểm đang ở trạng thái `draft`.** Owner cần đọc trace và xác nhận chúng, theo Mục 5 của TST-PSIM-005.

## 2. Cách tạo từng biến thể

Mục này nêu công cụ và thao tác cho từng biến thể, để người đọc bắt lại được và biết trace đáng tin tới đâu. Mọi lần bắt chạy trên máy cloud, trong User-Mode Linux, như ở TST-PSIM-005. Lệnh có dạng `LAB_SCENARIO=<biến thể> lab/cloud/run_uml.sh <4g|5g> <thư mục>`.

Hình 1 vẽ cách chọn công cụ cho năm biến thể 5GS. Cách đọc: đi từ trên xuống; mỗi ô cuối là một bộ công cụ.

```mermaid
flowchart TD
    A["Biến thể 5GS cần thử"] --> B{"Cần handover?"}
    B -->|"Có: 6a, 8a"| C["PacketRusher: hai gNB và UE"]
    B -->|"Không"| D{"Cần AMF thứ hai?"}
    D -->|"Có: 11a"| E["UERANSIM hai gNB, Open5GS hai AMF"]
    D -->|"Không"| F{"Cần gNB thứ hai?"}
    F -->|"Có: 9a"| G["UERANSIM hai gNB, một AMF"]
    F -->|"Không: 10a"| H["UERANSIM một gNB, AMF có lệnh xoá UE"]
```

**Hình 1 - Công cụ cho các biến thể 5GS**

Theo Hình 1, chỉ hai biến thể có handover cần PacketRusher, vì UERANSIM không có procedure đó. Ba biến thể còn lại giữ UERANSIM, nên chúng gần với các trace đã có.

Bảng 2 nêu thao tác và phần mà PSIM phải sửa. Cách đọc: cột "Phần do PSIM viết" nêu điều không đến từ mã gốc của công cụ.

**Bảng 2 - Thao tác và phần do PSIM viết**

| Biến thể | Thao tác | Phần do PSIM viết | Ảnh hưởng tới trace |
|---|---|---|---|
| `5g/6a` | Lệnh `ng-handover` ở PacketRusher | Không có | Mọi message đến từ mã gốc |
| `5g/8a` | Như `5g/6a`, rồi lệnh `mobility-update`; gNB 2 ở vùng khác | Bản vá `lab/images/packetrusher/mobility-update.patch`: loại đăng ký mobility và vùng của gNB 2 | Registration Request do mã của PSIM tạo ra; phần trả lời là của Open5GS |
| `5g/9a` | gNB 1 ra khỏi tầm, gNB 2 vào tầm, khi UE idle | Không có | Mọi message đến từ mã gốc |
| `5g/10a` | Tạo một file ở AMF để ra lệnh | Bản vá `lab/images/open5gs/operator-detach.patch`: lệnh bắt đầu procedure | Message do Open5GS tạo ra; PSIM chọn lúc bắt đầu và gọi các bước theo cách của Open5GS khi UDM rút thuê bao |
| `5g/11a` | UE tắt ngoài vùng phủ, rồi thấy gNB 2 của AMF 2 | Không có | Mọi message đến từ mã gốc |
| `4g/10a` | Tạo một file ở MME để ra lệnh | Cùng bản vá, cho MME; gồm cả việc xoá phiên khi MME khởi đầu | Như `5g/10a` |
| `4g/11a` | UE rời mạng, rồi vào lại ở eNB 2 của MME 2, bằng chế độ máy bay của srsUE | Không có | Không có message ở S10 |

Theo Bảng 2, chỗ cần nhớ nhất là `5g/8a`: message Registration Request ở đó không đến từ một sản phẩm có sẵn. Nó đủ để kiểm việc nhận diện, và không đủ để làm mẫu về hành vi của máy thật. `5g/9a` có cùng loại message từ mã gốc của UERANSIM, nên nó là mẫu tốt hơn. Hai lệnh xoá UE chỉ thay cho người vận hành; TS 23.502 mục 4.2.2.3.3 và TS 23.401 mục 5.3.8.3 đều nêu trường hợp này.

## 3. Chỗ trace khác bảng bước của SAD

Mục này nêu các bước mà lab bỏ hoặc làm theo thứ tự khác. Người viết nội dung ở R1-16 cần biết chúng.

Bảng 3 liệt kê từng chỗ. Cách đọc: cột "Trong trace" nêu điều thấy được theo số frame.

**Bảng 3 - Khác biệt với SAD D.3 và D.4**

| Biến thể | Theo SAD | Trong trace | Nhận xét |
|---|---|---|---|
| `5g/6a`, `5g/8a` | `execution/s3` và `s4` là RAN Status Transfer | Không có | PacketRusher không gửi message này |
| `5g/6a`, `5g/8a` | `preparation/s9` và `execution/s15` dựng và gỡ tunnel chuyển tiếp, tuỳ chọn | Không có | SMF của Open5GS không dựng tunnel này |
| `5g/6a`, `5g/8a` | End Marker đến sau PFCP Session Modification | End Marker nằm giữa request và response | UPF gửi ngay khi đổi đường |
| `5g/8a`, `5g/9a` | AMF báo PCF về vị trí mới, tuỳ chọn | Không có | PCF của lab không đăng ký nhận thay đổi này |
| `5g/9a` | AMF ra lệnh giải phóng ở s9 | gNB 2 xin giải phóng trước s9 | Như `5g/5a`: UERANSIM luôn xin giữ kết nối |
| `5g/10a` | s8, Deregistration Accept, đến sau khi xoá phiên | s8 đến trước s2 | UE trả lời trong lúc AMF còn dọn ở UDM |
| `5g/11a` | s5 mang nguyên message Registration Request | s5 chỉ có lý do đăng ký | AMF 2 của Open5GS không gửi message của UE, nên AMF 1 không kiểm được toàn vẹn |
| `5g/11a` | s8 và s9, xác thực và Security Mode, là tuỳ chọn | Có cả hai | AMF 2 xác thực lại dù đã có SUPI từ AMF 1 |
| `5g/11a` | `s2a` đến `s2c`: UDM báo AMF cũ, AMF cũ dọn | Không có | UDM của Open5GS không gửi thông báo này |
| `4g/10a` | s1, Detach Request, đến trước s2 | s2 đến trước s1 một frame | MME gửi hai message gần như cùng lúc |

Theo Bảng 3, mỗi trace vẫn có đủ message đầu và message cuối của procedure. Dòng quan trọng nhất là `s2a` của `5g/11a`: SAD không ghi nó là tuỳ chọn ở 11a, nên R1-16h phải quyết định cách kể khi trace không có nó. Tôi không đổi SAD trong work package này.

## 4. Vì sao `4g/11a` chưa có trace

Mục này nêu bằng chứng đã thử. Dấu hiệu của `4g/11a` là cặp Identification trên S10, theo Bảng D3-24 của SAD. Lab phải có hai MME nói chuyện với nhau trên S10.

Lab có thêm một MME thứ hai với eNB riêng, dùng chung HSS. Lệnh đã thử là `LAB_SCENARIO=11a lab/cloud/run_uml.sh 4g <thư mục>`. Lần chạy ngày 2026-12-30 cho kết quả sau:

1. UE vào mạng ở MME 1 và nhận GUTI có MME Code 1. Sau đó UE rời mạng.
2. Cell 1 mất, và UE gửi Attach Request ở eNB 2, tới MME 2 (frame 1423). Message này mang GUTI cũ của MME 1, đúng như s2 của Bảng D3-24.
3. MME 2 gửi Identity Request cho UE ngay ở frame 1424. Nó không hỏi MME 1.
4. HSS báo cho MME 1 bằng Cancel Location (frame 1458 và 1459), đúng như `s1a` và `s1b` của Bảng D3-25.
5. Script đếm Identification Request trên S10 và báo: `Identification Request on S10: 0`, mã thoát 1.

Vì vậy, lab làm được mọi phần của `4g/11a` trừ hai message trên S10, và hai message đó chính là dấu hiệu của biến thể. Trace này không vào `test/golden/`, vì nhãn `4g/11a` của nó sẽ sai.

Bảng 4 nêu các mạng lõi khác đã xem. Cách đọc: cột "Kết quả" nêu điều tìm thấy trong mã nguồn, hoặc lý do không xem được.

**Bảng 4 - Mã nguồn mở đã tìm S10**

| Phần mềm | Kết quả |
|---|---|
| Open5GS 2.8.0 | Không có S10. MME chỉ có giao diện Gn với SGSN; thư viện GTPv2-C không có message Identification |
| Magma, commit `76d9dc0` | Chỉ có định nghĩa kiểu của S10; không thấy phần chạy |
| OMEC `openmme` (`181ee0a`) và `Nucleus` (`8c04550`) | Không có message Identification |
| MME của OpenAirInterface | Kho mã không truy cập được từ máy cloud, và image công khai bị từ chối. Cấu hình mẫu của nó có địa chỉ S10, nên đây là ứng viên duy nhất còn lại |

Theo Bảng 4, tôi không tìm được bản mã nguồn mở nào chạy được S10 trên máy cloud. Có ba đường đi tiếp:

1. Lấy một trace thật của mạng có hai MME, ở R1-24a. Đây là cách tôi đề xuất, vì message đến từ sản phẩm thật.
2. Dùng thiết bị đo kiểm thương mại, nếu Owner có.
3. PSIM tự viết S10 cho Open5GS. Tôi không đề xuất cách này: cả hai đầu của message đều do PSIM viết, nên trace chỉ chứng minh rằng PSIM hiểu mã của chính mình.

Cho tới lúc đó, `4g/11a` mang trạng thái "Chờ trace" ở `test/golden/COVERAGE.md`.

## 5. Kết quả đọc

Mục này nêu bằng chứng rằng bảng kiểm đúng, và trace dùng được cho pipeline.

Mọi bảng kiểm được đọc hai lần, bằng hai bộ giải mã độc lập, như ở Mục 4 của TST-PSIM-005: tshark 4.6.11 của bản pin, và một script dùng pycrate và `hpack`, không dùng Wireshark. Bảng 5 so hai lần đếm. Cách đọc: mỗi ô ghi số frame, rồi số PDU; hai bộ giải mã cho cùng một giá trị ở mọi ô.

**Bảng 5 - Số frame và số PDU, giống nhau ở hai bộ giải mã**

| Trace | S1AP hoặc NGAP | GTPv2 | Diameter | PFCP | HTTP/2 |
|---|---|---|---|---|---|
| `lab/4g/10a` | 18; 18 | 10; 10 | 22; 22 | 74; 74 | - |
| `lab/5g/6a` | 23; 24 | - | - | 38; 38 | 525; 662 |
| `lab/5g/8a` | 28; 29 | - | - | 37; 37 | 534; 682 |
| `lab/5g/9a` | 26; 27 | - | - | 39; 39 | 538; 674 |
| `lab/5g/10a` | 17; 18 | - | - | 24; 24 | 476; 580 |
| `lab/5g/11a` | 29; 31 | - | - | 41; 41 | 725; 921 |

Theo Bảng 5, không có trace nào lệch. Mọi dòng trong bảng kiểm cũng khớp về loại message và ID. `make trace-check` so lại phiếu, mã băm và bảng kiểm trong CI.

Tôi cũng chạy S1 đến S5 của pipeline trên các trace mới. Trước đây việc đổi AMF và handover 5GS mới chỉ được thử bằng message giả, theo PR 230. Bảng 6 nêu kết quả. Cách đọc: cột "Message ngoài UE" đếm các dòng của bảng kiểm mà S5 không gắn vào UE.

**Bảng 6 - S5 trên các trace mới**

| Trace | Số UE tìm thấy | Số UE thật | Message của UE | Message ngoài UE |
|---|---|---|---|---|
| `lab/4g/10a` | 1 | 1 | 61 | 0 |
| `lab/5g/6a` | 1 | 1 | 109 | 0 |
| `lab/5g/8a` | 1 | 1 | 119 | 0 |
| `lab/5g/9a` | 1 | 1 | 111 | 0 |
| `lab/5g/10a` | 1 | 1 | 121 | 0 |
| `lab/5g/11a` | 1 | 1 | 187 | 0 |

Theo Bảng 6, S5 giữ đúng một UE qua việc đổi AMF và qua handover, và không bỏ sót dòng nào của bảng kiểm. Đây là lần thử đầu tiên trên message do phần mềm mạng tạo ra. S6 chưa nhận ra các biến thể này, vì `content/` chưa có signature của chúng; việc đó thuộc R1-16. Các trace chưa có `expected/`: một pull request riêng sẽ thêm nó, theo luật của `test/golden/CLAUDE.md`.

Tóm lại, R1-16d đến R1-16h có trace lab cho mọi biến thể P1 của case 6 đến 11, trừ `4g/11a`. Hai việc còn chờ Owner: xác nhận sáu bảng kiểm, và chọn cách có trace cho `4g/11a`.
