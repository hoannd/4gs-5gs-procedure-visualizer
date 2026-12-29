# TST-PSIM-005 Báo cáo đọc trace lab của R1

| Trường | Giá trị |
|---|---|
| Document ID | TST-PSIM-005 |
| Version | 0.1 |
| Status | Draft |
| Date | 2026-12-29 |
| Work package | R1-02a (`PSIM-81`), R1-02b (`PSIM-82`), R1-02c (`PSIM-83`), R1-02d (`PSIM-84`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan) |

## 1. Tóm tắt

R1 cần trace cho mọi biến thể cơ bản, không chỉ 3a. Báo cáo này nêu mười một trace mới của R1-02a: chín trace, mỗi trace một biến thể, và hai trace dài, mỗi trace một UE đi qua nhiều biến thể. Người đọc sẽ biết trace được tạo ra thế nào, chỗ nào lab làm khác SAD, và cần xác nhận điều gì. Từ Mục 6, báo cáo thêm trace của các work package sau trong R1-02.

Bảng 1 liệt kê mười một trace. Cách đọc: cột "Message" đếm các dòng trong bảng kiểm, và cột "Frame" là khoảng frame có các message đó.

**Bảng 1 - Mười một trace của R1-02a**

| Thư mục trong `test/golden/` | Độ lớn | Số frame | Biến thể | Message | Frame |
|---|---|---|---|---|---|
| `lab/4g/1a/` | 35 KB | 235 | 1a | 25 | 157 đến 212 |
| `lab/4g/2a/` | 44 KB | 304 | 2a | 9 | 249 đến 261 |
| `lab/4g/4a/` | 77 KB | 556 | 4a | 6 | 445 đến 467 |
| `lab/4g/5a/` | 97 KB | 724 | 5a | 5 | 691 đến 699 |
| `long/4g/one-ue/` | 117 KB | 866 | 1a, 3a, 4a, 3a, 5a, 4a, 2a | 61 | 130 đến 829 |
| `lab/5g/1a/` | 175 KB | 750 | 1a | 28 | 562 đến 715 |
| `lab/5g/1b/` | 202 KB | 888 | 1b | 22 | 756 đến 851 |
| `lab/5g/2a/` | 210 KB | 936 | 2a | 16 | 866 đến 918 |
| `lab/5g/4a/` | 214 KB | 941 | 4a | 11 | 890 đến 901 |
| `lab/5g/5a/` | 225 KB | 1030 | 5a | 6 | 980 đến 999 |
| `long/5g/one-ue/` | 253 KB | 1183 | 1a, 1b, 3a, 4a, 3a, 5a, 4a, 2a | 107 | 534 đến 1149 |

Theo Bảng 1, file lớn nhất chỉ 253 KB, nên mọi trace nằm thẳng trong Git. **Mười một bảng kiểm đang ở trạng thái `draft`.** Owner cần đọc trace và xác nhận chúng, theo Mục 5.

## 2. Cách bắt

Mục này nêu trace được tạo ra thế nào, để người đọc biết nó đáng tin tới đâu.

Lab chạy trên máy cloud, trong User-Mode Linux, như ở TST-PSIM-002. Biến `LAB_SCENARIO` chọn việc UE làm. Một ví dụ là `LAB_SCENARIO=5a lab/cloud/run_uml.sh 4g <thư mục>`. Hình 1 vẽ chuỗi việc của hai trace dài. Cách đọc: đi từ trái sang phải; mỗi ô là một biến thể.

```mermaid
flowchart LR
    A["1a, và 1b ở 5GS: vào mạng"] --> B["3a: về idle"]
    B --> C["4a: UE có dữ liệu"]
    C --> D["3a: về idle lần hai"]
    D --> E["5a: cập nhật định kỳ"]
    E --> F["4a: UE có dữ liệu lần hai"]
    F --> G["2a: rời mạng"]
```

**Hình 1 - Chuỗi biến thể của trace dài**

Theo Hình 1, trace dài có 3a và 4a hai lần. Vì vậy nó kiểm được việc stage Detect tách hai lần của cùng một biến thể. Trace một biến thể thì dừng ngay sau biến thể đó, và vẫn có phần đứng trước, vì việc bắt gói bắt đầu trước khi mạng lõi khởi động.

Bảng 2 nêu những chỗ lab được sửa hoặc đặt khác mặc định để có các biến thể này. Cách đọc: cột "Lý do" nêu điều không làm được nếu giữ mặc định.

**Bảng 2 - Chỗ lab khác mặc định**

| Chỗ sửa | Lý do | Ảnh hưởng tới trace |
|---|---|---|
| srsUE có thêm Tracking Area Update, ở `lab/images/srsran-4g/tracking-area-update.patch` | Bản gốc không có procedure này, nên không làm được `4g/5a` | Request do mã của PSIM tạo ra; phần trả lời là của Open5GS |
| srsUE đọc đúng số TAI trong TAI list | Bản gốc đọc thiếu một TAI, nên UE tưởng mình ở ngoài vùng | Không có message thừa |
| srsENB giữ message NAS đến ngay trước lệnh giải phóng | Bản gốc xoá nó, nên UE không nhận được Tracking Area Update Accept và không nối lại được | Không có ở giao diện S1 |
| T3412 là 2 giây theo giờ của sóng giả lập; T3512 là 30 giây | Mặc định của lab là 9 phút | Timer trong Accept có giá trị ngắn |
| UE của 5GS không khai phiên mặc định ở 1a và 1b | Để 1a tách khỏi 1b, theo Bảng Z4-7 của SAD | Trace `5g/1a` không có PDU session |
| gNB xin giải phóng ở cuối `5g/5a` | UERANSIM luôn đặt cờ xin giữ kết nối, nên AMF không tự giải phóng | Có thêm UE Context Release Request trước bước s9 |

Theo Bảng 2, chỗ cần nhớ nhất là dòng đầu: message Tracking Area Update Request của 4G không đến từ một sản phẩm có sẵn. Tôi đã so nội dung của nó bằng hai bộ giải mã, và MME chấp nhận nó. Nó đủ để kiểm việc nhận diện, và không đủ để làm mẫu về hành vi của máy thật.

Thay đổi ở srsENB có sau khi bốn trace `lab/4g/` đã bắt xong; chỉ trace dài của 4G dùng nó. Nó không đổi message ở giao diện S1, nên bốn trace kia vẫn dùng được.

Tóm lại, thứ tự và nội dung message đáng tin. Thời gian giữa các message của trace 4G thì không, vì sóng giả lập chậm hơn thời gian thật khoảng 50 lần.

## 3. Chỗ lab đi khác thứ tự của SAD

Mục này nêu các bước mà lab làm theo thứ tự khác với bảng bước ở chương D.3 và D.4 của SAD. Người viết nội dung của R1-16 cần biết chúng, vì popup sẽ gắn message theo trace.

Bảng 3 liệt kê từng chỗ. Cách đọc: cột "Trong trace" nêu thứ tự theo số frame.

**Bảng 3 - Khác biệt về thứ tự và số bước**

| Biến thể | Theo SAD | Trong trace | Nhận xét |
|---|---|---|---|
| `4g/1a` | ESM Information xong ở màn hình `security`, rồi mới tới Update Location | MME gửi Update Location Request trước khi có ESM Information Response | Hai việc chạy song song trong Open5GS |
| `4g/2a` | s9 là Detach Accept | Không có s9 | UE báo tắt máy, nên MME không trả lời |
| `4g/5a` | s7 là Tracking Area Update Complete, khi có GUTI mới | Không có s7 | Open5GS không cấp GUTI mới trong lần cập nhật này |
| `5g/1b` | s4 gồm đăng ký SMF ở UDM và lấy dữ liệu thuê bao | Phần lấy dữ liệu đúng chỗ; phần đăng ký ở UDM đến sau s16 | SMF của Open5GS đăng ký sau khi phiên đã xong |
| `5g/2a` | s4 trả lời AMF, rồi s5 và s6 dọn ở PCF và UDM | s5 và s6 đi trước s4 | SMF dọn xong mới trả lời |
| `5g/5a` | AMF ra lệnh giải phóng ở s9 | gNB xin giải phóng trước s9 | Xem dòng cuối của Bảng 2 |
| `4g/2a` trong trace dài | s9 là Detach Accept | Không có s9 | Giống trace `4g/2a` |
| `5g/2a` trong trace dài | s8 là Deregistration Accept | Không có s8 | UE báo tắt máy, nên mạng không trả lời. Trace `5g/2a` riêng thì có s8 |

Theo Bảng 3, không khác biệt nào làm mất message bắt buộc của họ procedure ở Bảng Z3-1 và Bảng Z3-6. Tôi không đổi SAD trong work package này. Thứ tự nào đúng với spec, và thứ tự nào chỉ là cách làm của Open5GS, thuộc việc soạn nội dung ở R1-16.

## 4. Kết quả đọc

Mục này nêu bằng chứng rằng bảng kiểm đúng.

Mọi bảng kiểm được đọc hai lần, bằng hai bộ giải mã độc lập. Lần một là tshark 4.6.11 trong image `worker-dev`, là bản pin. Lần hai là một script không dùng Wireshark. Script đó tự tách pcapng, IP, SCTP, UDP và TCP, rồi dùng pycrate cho S1AP, NGAP và NAS, và `hpack` cho HTTP/2. Bảng 4 so hai lần đếm. Cách đọc: mỗi ô ghi số frame, rồi số PDU; hai bộ giải mã cho cùng một giá trị ở mọi ô.

**Bảng 4 - Số frame và số PDU, giống nhau ở hai bộ giải mã**

| Trace | S1AP hoặc NGAP | GTPv2 | Diameter | PFCP | HTTP/2 |
|---|---|---|---|---|---|
| `lab/4g/1a` | 14; 14 | 6; 6 | 18; 18 | 70; 70 | - |
| `lab/4g/2a` | 18; 18 | 10; 10 | 22; 22 | 88; 88 | - |
| `lab/4g/4a` | 22; 22 | 12; 12 | 36; 36 | 156; 156 | - |
| `lab/4g/5a` | 22; 22 | 10; 10 | 49; 49 | 217; 217 | - |
| `long/4g/one-ue` | 35; 35 | 22; 22 | 56; 56 | 245; 245 | - |
| `lab/5g/1a` | 11; 11 | - | - | 14; 14 | 412; 502 |
| `lab/5g/1b` | 14; 14 | - | - | 27; 27 | 499; 621 |
| `lab/5g/2a` | 17; 18 | - | - | 21; 21 | 476; 575 |
| `lab/5g/4a` | 19; 20 | - | - | 31; 31 | 514; 643 |
| `lab/5g/5a` | 24; 25 | - | - | 39; 39 | 532; 665 |
| `long/5g/one-ue` | 36; 37 | - | - | 59; 59 | 619; 793 |

Theo Bảng 4, không có trace nào lệch. Script thứ hai cũng so loại message, ID và hướng của từng dòng trong bảng kiểm, và mọi dòng đều khớp. Lệnh `make trace-check` so lại phiếu, mã băm và bảng kiểm với tshark; CI cũng chạy lệnh này.

Một điểm cần biết khi đọc trace 4G: MME gửi lại Attach Accept khi sóng giả lập chậm hơn timer của nó. Bản gửi lại có trong vài trace, và bảng kiểm chỉ ghi lần gửi đầu.

## 5. Việc của Owner

Mục này nêu cách xác nhận mười một bảng kiểm. Claude không tự đổi `status`, theo `test/golden/CLAUDE.md`.

1. Mở từng trace bằng Wireshark. Với trace 5GS, chọn Decode As: TCP port 7777 là HTTP2. Để đọc NAS sau Security Mode, bật tuỳ chọn `nas-eps.null_decipher` cho 4G và `nas-5gs.null_decipher` cho 5GS.
2. So các frame với `checklist.yaml` cạnh trace. Mỗi dòng có số frame, hai đầu, tên message và giá trị field.
3. Nếu đúng, báo trong pull request hoặc trong thread. Khi đó `status` đổi thành `confirmed`, kèm tên và ngày.

Tóm lại, R1-06 tới R1-08 đã có trace để viết adapter cho case 1 đến 5. Bảng kiểm còn chờ Owner xác nhận.

## 6. Trace di động của R1-02b

Mục này nêu ba trace mà UE đổi sang một eNB khác. Chúng cần hai eNB, nên lab có thêm một cấu hình riêng.

Hình 2 vẽ lab với hai eNB. Cách đọc: hai cell cùng một tần số; `mix_cells` cộng sóng của chúng cho UE, và đưa sóng của UE cho cả hai eNB.

```mermaid
flowchart LR
    UE["UE"] ---|"một tần số"| MIX["mix_cells"]
    MIX ---|"cell 1, TAC 7"| E1["eNB 1"]
    MIX ---|"cell 2, TAC 7 hoặc 8"| E2["eNB 2"]
    E1 ---|"S1-MME"| MME["MME"]
    E2 ---|"S1-MME"| MME
    MME ---|"S11"| SGW["SGW-C"]
```

**Hình 2 - Lab 4G với hai eNB**

Theo Hình 2, hai eNB không có liên kết X2, nên mọi handover đi qua MME. Script làm yếu một cell và làm mạnh cell kia bằng lệnh `cell_gain` của eNB. Ở `4g/6a` hai cell cùng tracking area. Ở `4g/8a` và `4g/9a`, cell 2 ở tracking area 8, nên UE gửi Tracking Area Update. Chương trình `mix_cells` là mã của PSIM, vì sóng ZeroMQ của srsRAN chỉ nối một máy phát với một máy thu. Nó chỉ chạm phần sóng, không chạm message ở S1-MME.

Bảng 5 nêu ba trace. Cách đọc giống Bảng 1.

**Bảng 5 - Ba trace của R1-02b**

| Thư mục trong `test/golden/` | Độ lớn | Số frame | Biến thể | Message | Frame |
|---|---|---|---|---|---|
| `lab/4g/6a/` | 229 KB | 1485 | 6a | 16 | 1259 đến 1303 |
| `lab/4g/8a/` | 345 KB | 2217 | 8a | 18 | 1925 đến 2065 |
| `lab/4g/9a/` | 122 KB | 905 | 9a | 5 | 861 đến 869 |

Theo Bảng 5, mỗi trace có đúng một biến thể để kiểm, và file lớn nhất chỉ 345 KB. Bảng 6 so mỗi trace với message bắt đầu và message kết thúc của họ procedure trong Bảng Z3-1 của SAD. Cách đọc: số trong ngoặc là số frame.

**Bảng 6 - Message bắt đầu và kết thúc**

| Trace | Họ | Bắt đầu | Kết thúc |
|---|---|---|---|
| `4g/6a` | `handover-s1` | Handover Required (1259) | Handover Notify (1289) |
| `4g/8a` | `handover-s1` | Handover Required (1925) | Handover Notify (1968) |
| `4g/8a` | `tau` | Tracking Area Update Request (2063) | Tracking Area Update Accept (2065) |
| `4g/9a` | `tau` | Tracking Area Update Request (861) | Tracking Area Update Accept (863) |

Theo Bảng 6, cả ba trace có đủ hai đầu mà kế hoạch yêu cầu. Họ `tau` kết thúc ở Accept, vì Open5GS không cấp GUTI mới và do đó không có Tracking Area Update Complete. Ở `4g/9a` cũng không có Modify Bearer, vì UE không xin giữ kết nối. Ở `4g/6a` và `4g/8a`, End Marker đến trước Modify Bearer Response. Bộ giải mã thứ hai cho cùng số PDU và cùng message ở cả ba trace. Ba bảng kiểm đang là `draft`, và Owner xác nhận chúng theo Mục 5.

## 7. Trace nhiều UE của R1-02c

Mục này nêu hai trace có ba UE xen kẽ. Chúng kiểm việc stage Correlate không trộn message của hai UE.

Bảng 7 nêu UE nào có số thử nào và làm gì. Cách đọc: số thử là IMSI ở 4G, và là phần số của SUPI ở 5GS; cả ba dùng key mẫu công khai của lab.

**Bảng 7 - Ba UE trong mỗi trace**

| UE | Số thử | Việc trong trace | RAN ở 4G | RAN ở 5GS |
|---|---|---|---|---|
| UE 1 | `001010000000001` | Vào mạng, có dữ liệu suốt trace | eNB 1 | gNB chung |
| UE 2 | `001010000000002` | Vào mạng, về idle, rồi quay lại | eNB 2 | gNB chung |
| UE 3 | `001010000000003` | Vào mạng, có dữ liệu, rồi rời mạng | eNB 3 | gNB chung |

Theo Bảng 7, UE 2 là UE về idle và quay lại mà kế hoạch yêu cầu. Phiếu bàn giao có cùng bảng này ở trường `subscribers`, và mỗi procedure trong bảng kiểm ghi UE của nó ở trường `ue`. Ở 4G mỗi UE có eNB riêng, vì sóng giả lập của srsRAN chỉ nối một eNB với một UE. Hệ quả là trace 4G không có hai UE trên cùng một liên kết S1; trace 5GS thì có ba UE trên cùng một liên kết N2.

Bảng 8 nêu độ lớn của hai trace. Cách đọc giống Bảng 1.

**Bảng 8 - Hai trace nhiều UE**

| Thư mục trong `test/golden/` | Độ lớn | Số frame | Biến thể | Message | Frame |
|---|---|---|---|---|---|
| `long/4g/three-ues/` | 282 KB | 1882 | 1a, 1a, 1a, 3a, 4a, 2a | 49 | 388 đến 1741 |
| `long/5g/three-ues/` | 321 KB | 1525 | 1a, 1a, 1a, 1b, 1b, 1b, 3a, 4a, 2a | 54 | 575 đến 1468 |

Theo Bảng 8, mỗi trace có ba lần vào mạng chồng lên nhau trong vài chục đến vài trăm frame. Mọi procedure của ba UE nằm trong bảng kiểm. Bộ giải mã thứ hai cho cùng số PDU và cùng message. Hai bảng kiểm đang là `draft`, và Owner xác nhận chúng theo Mục 5.

Bảng kiểm của hai trace này chỉ ghi message ở S1-MME hoặc N2, vì đó là nơi cần tách ba UE. Message ở các giao diện khác có trong trace và trong bảng đếm, nhưng chưa có dòng riêng cho từng UE.

## 8. Trace để thử giải mã của R1-02d

Mục này nêu ba trace có phần được mã hoá, và key đi kèm. R1-13 dùng chúng để thử mức 1 của giải mã NAS và việc mở TLS.

Bảng 9 nêu mỗi trace có gì bị mã hoá và key nào mở được. Cách đọc: "Key" là file trong thư mục `keys/` cạnh trace.

**Bảng 9 - Ba trace có mã hoá**

| Thư mục trong `test/golden/` | Phần bị mã hoá | Key | Số frame | Message |
|---|---|---|---|---|
| `long/4g/nas-ciphered/` | NAS, bằng EEA2 | `keys/sim.yaml` | 501 | 45 |
| `long/5g/nas-ciphered/` | NAS, bằng NEA2 | `keys/sim.yaml` | 1010 | 83 |
| `long/5g/sbi-tls/` | SBI, bằng TLS 1.2 và TLS 1.3 | `keys/sslkeylog.txt` | 1271 | 83 |

Theo Bảng 9, mỗi trace chỉ có một phần bị mã hoá, nên lỗi giải mã dễ khoanh vùng. Key NAS là K và OPc mẫu công khai của lab, không phải key của mạng thật. Key log TLS chứa secret của một lần chạy, với chứng chỉ sinh ra cho lần đó.

Bốn điều đã được kiểm:

1. Một script viết riêng tính key từ K và OPc và RAND trong trace, rồi mở mọi message NAS bị mã hoá của hai trace NAS. Tên message trong bảng kiểm lấy từ kết quả đó. tshark của bản pin không mở được chúng, vì nó chỉ đọc EEA0 và NEA0.
2. tshark trong image mở HTTP/2 của trace TLS khi có key log. Không có key log thì nó không thấy frame HTTP/2 nào.
3. Trace TLS có cả hai bản TLS: SMF nhận kết nối bằng TLS 1.2, và các network function khác bằng TLS 1.3.
4. `make trace-check` đọc trace TLS với key log đó. Bộ giải mã thứ hai không mở TLS, nên các dòng SBI của trace này chỉ được kiểm bằng tshark. Các dòng N2 và N4 thì được kiểm bằng cả hai.

Kết quả này trả lời điểm mở OP-05 của SAD: Open5GS 2.8.0 ghi được key log của TLS, bằng tuỳ chọn `sslkeylogfile`. Bản vá SAD kế tiếp nên ghi câu trả lời này. Ba bảng kiểm đang là `draft`, và Owner xác nhận chúng theo Mục 5.
