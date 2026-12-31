# ADR-PSIM-088 Bố cục của bản đồ Home

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-088 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-31 |
| Work package | Quyết định PD-03, đầu vào của R1-16i (`PSIM-144`) và R1-20a (`PSIM-159`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), chọn bố cục và duyệt ba điểm bổ sung ngày 2026-12-31 |
| Bản vá của SAD | Văn bản ở Bảng 5; gom vào bản SAD kế tiếp, không sửa SAD ở pull request này |
| Nguồn | SAD-PSIM-001 bản 1.25, mục D.2.1 đến D.2.4, E.2.1, E.2.2, G.5.3 và Z.2.10; nội dung P1 trên `main` và ở pull request 281 |

## 1. Bối cảnh

Màn hình Home kể mười một case trên một bản đồ hai thành phố. SAD đã đề xuất node, vùng và hành trình ở chương D.2, nhưng để ngỏ bố cục: Bảng G5-3 ghi nó là PD-03, chờ Owner. Chưa có bố cục thì R1-16i chưa viết được file topology, và R1-20a chưa vẽ được bản đồ. Tài liệu này ghi quyết định đó.

Cách tìm ra: tôi vẽ ba bố cục, mỗi bố cục cho cả 4G và 5GS. Rồi tôi so chúng với ba thứ: hành trình trong `story.yaml`, các lifeline mà 23 biến thể P1 dùng, và node của các trace lab. Owner xem sáu hình trên một thẻ chọn và chọn bố cục thứ hai.

## 2. Quyết định

Bảng 1 nêu bốn điểm. Cách đọc: cột "SAD nói" là ý của bản 1.25; cột "Quyết định" là điều Owner đã duyệt.

**Bảng 1 - Bốn điểm đã duyệt**

| Mã | SAD nói | Quyết định |
|---|---|---|
| MP-1 | HSS và PCRF nằm trong City 1 | Chúng nằm trong một khung "Dùng chung" ở giữa hai thành phố. Ở 5GS, khung này có PCF, UDM và AUSF. Năm trạm, bốn vùng và hành trình của Bảng D2-2 giữ nguyên |
| MP-2 | Hình D2-1 không có đường dữ liệu từ eNB | Bản đồ 4G có thêm đường S1-U từ eNB tới S-GW, như 5GS đã có N3 |
| MP-3 | Đường X2 và Xn được vẽ trên bản đồ | Chúng ẩn, và chỉ hiện khi người xem mở biến thể handover trực tiếp, là 6b hoặc 8b |
| MP-4 | Mỗi case có một hotspot tại nơi nó xảy ra | Case 1 đến 5 cùng ở trạm 1, nên hotspot của chúng xếp thành danh sách ngay dưới trạm đó |

Theo Bảng 1, MP-1 là lựa chọn chính. Ba điểm còn lại đúng với mọi bố cục đã xét.

Hình 1 vẽ bố cục đã chọn cho 4G. Cách đọc: khung trên cùng là phần dùng chung; mũi tên đậm là đường UE đi; nét đứt là đường chỉ dùng ở case 11. Để hình gọn, ở City 1 chỉ vẽ đường S1 của TA1; hai trạm còn lại cũng nối tới MME-1 và S-GW-1.

```mermaid
flowchart TB
  subgraph C2["City 2"]
    P2["P-GW-2"]
    S2["S-GW-2"]
    M2["MME-2"]
    R4["TA4: eNB-5<br/>case 11"]
  end
  subgraph C1["City 1"]
    P1["P-GW-1"]
    S1["S-GW-1"]
    M1["MME-1"]
    R1["TA1: eNB-1, eNB-2<br/>case 1 đến 6"]
    R2["TA2: eNB-3"]
    R3["TA3: eNB-4"]
  end
  subgraph SH["Dùng chung"]
    H["HSS"]
    PC["PCRF"]
  end
  H ---|"S6a"| M1
  H ---|"S6a"| M2
  PC ---|"Gx"| P1
  PC ---|"Gx"| P2
  P1 ---|"S5"| S1
  P2 ---|"S5"| S2
  S1 ---|"S11"| M1
  S2 ---|"S11"| M2
  S1 ---|"S1-U"| R1
  M1 ---|"S1-MME"| R1
  R1 ==>|"case 7"| R2
  R2 ==>|"case 8"| R3
  R3 ==>|"case 9"| R2
  S2 ---|"S1-U"| R4
  M2 ---|"S1-MME"| R4
  M1 -.-|"S10"| M2
```

**Hình 1 - Bố cục đã chọn, ở 4G**

Theo Hình 1, hai MME cùng nối tới một HSS, và hai P-GW cùng nối tới một PCRF. Đó là điều khung dùng chung cho người xem thấy ngay, nhất là ở case 11. Case 10 không có trong hình: từ eNB-3, UE đi ra mép của City 1.

Mermaid tự xếp vị trí của node, nên Hình 1 chỉ đúng về nhóm và đường nối; trên bản đồ thật, khung dùng chung nằm giữa hai thành phố. Bảng 2 ghi vị trí theo hình mà Owner đã chọn. Cách đọc: "trái", "giữa" và "phải" là vị trí trong khung của dòng đó; hàng 1 ở trên cùng.

**Bảng 2 - Vị trí của node trong bố cục đã chọn**

| Khung | Hàng | 4G | 5GS |
|---|---|---|---|
| City 1 | 2, node lõi | Trái P-GW-1, giữa S-GW-1, phải MME-1 | Trái UPF-1, giữa SMF-1, phải AMF-1 |
| Dùng chung | 1 | PCRF | PCF |
| Dùng chung | 2, node lõi | HSS | UDM, rồi AUSF ngay dưới |
| City 2 | 2, node lõi | Trái MME-2, giữa S-GW-2, phải P-GW-2 | Trái AMF-2, giữa SMF-2, phải UPF-2 |
| City 1 | 3, trạm | eNB-1 và eNB-2 ở TA1, eNB-3 ở TA2 | gNB-1 và gNB-2 ở TA1, gNB-3 ở TA2 |
| City 1 | 4, trạm | eNB-4 ở TA3, ngay dưới TA2 | gNB-4 ở TA3, ngay dưới TA2 |
| City 2 | 3, trạm | eNB-5 ở TA4 | gNB-5 ở TA4 |

Theo Bảng 2, đổi công tắc 4G và 5GS thì node giữ chỗ và đổi tên: MME thành AMF, S-GW thành SMF, P-GW thành UPF. TA3 nằm dưới TA2, không nằm giữa TA2 và mép thành phố. Nhờ vậy, ở case 10 UE đi thẳng từ trạm 3 ra ngoài mà không băng qua TA3. Ở 5GS, SBI là một đường ngang chạy qua cả ba khung, và mỗi network function nối xuống hoặc lên đường đó.

## 3. Đối chiếu

Mục này cho biết bố cục có kể đủ story không. Bảng 3 nêu kết quả. Cách đọc: mỗi dòng là một nguồn đã so.

**Bảng 3 - Bố cục so với nội dung và trace lab**

| Nguồn | Kết quả |
|---|---|
| Lifeline của các biến thể P1, tính cả case 11 ở pull request 281 | Mọi lifeline có node trên bản đồ, và mọi loại node trên bản đồ có biến thể dùng |
| `journey` ở pull request 281 | Khớp Bảng D2-7: 6, 7, 8, 9, 10, 11, với các chặng nối ở giữa |
| `journey` trên `main` lúc này | Case 8 đứng trước case 7, nên UE sẽ nhảy chỗ trên bản đồ. Pull request 281 sửa thứ tự đó |
| Nội dung 6a và 8a | Handover đi qua MME hoặc AMF, vì hai trạm không nói trực tiếp được. Vẽ sẵn X2 hoặc Xn sẽ trái với lời đó; đây là lý do của MP-3 |
| Trace lab | Lab 5GS còn có NRF, NSSF, BSF và UDR. Không biến thể P1 nào dùng chúng làm lifeline, nên chúng không có trên bản đồ. NRF vẫn theo Bảng D2-3: chỉ hiện khi người xem bật |
| Trace `lab/5g/11a` | Lab có hai AMF nhưng chỉ có một SMF và một UPF, còn bản đồ có hai bộ. Bản đồ kể story, không vẽ lại lab |

Theo Bảng 3, không biến thể nào phải sửa vì bố cục này. File nội dung không chứa tên trạm hay tên vùng của bản đồ.

## 4. Phương án khác

Bảng 4 nêu hai bố cục không được chọn. Cách đọc: cột cuối là điểm yếu quyết định.

**Bảng 4 - Hai bố cục khác đã xét**

| Bố cục | Được gì | Vì sao không chọn |
|---|---|---|
| Như SAD: HSS và PCRF ở City 1 | Node lõi cùng thứ tự với sequence diagram | Ở 4G, đường S6a và S10 sang City 2 cắt ngang đường Gx |
| HSS ở giữa, và UE đi một chiều qua sáu trạm | Case 6 đến 10 đọc từ trái sang phải | Thêm một trạm và một vùng, các trạm chật hơn, và phải sửa bảng hành trình. Story cũng mất một ví dụ: UE về vùng cũ vẫn phải báo, vì danh sách vùng đã thay |

Theo Bảng 4, bố cục đã chọn là thay đổi nhỏ nhất bỏ được chỗ đường cắt nhau. Nó có một giá: node lõi của City 1 xếp ngược thứ tự so với sequence diagram. Owner đã thấy điểm này trên thẻ chọn.

## 5. Hệ quả

Mục này nêu việc để lại và văn bản vá. Quyết định mở đường cho R1-16i, rồi R1-20a. Có ba việc mà lược đồ `topology_yaml` ở mục Z.2.10 chưa diễn đạt được; R1-16i phải đề xuất cách làm, và chưa điều nào được chốt ở đây:

1. Đường nối có góc, ví dụ S10 và Gx. Lược đồ chỉ có hai đầu `from` và `to`.
2. Đường nối ẩn theo mặc định, cho MP-3.
3. Đường SBI chạy ngang, vì nó không nối hai node.

Toạ độ ô lưới cụ thể, và chỗ của NRF khi nó được bật, cũng thuộc R1-16i. Ví dụ lưới 12 nhân 6 trong SAD quá thưa cho Bảng 2, nên lưới sẽ mịn hơn. Chữ trên bản đồ ở màn hình hẹp chưa được thử; việc đó thuộc R1-20a.

Bảng 5 cho văn bản cần đổi trong SAD. Cách đọc: tìm chỗ ở cột thứ hai, rồi làm theo cột cuối.

**Bảng 5 - Văn bản cần đổi trong SAD**

| Mã | Chỗ | Việc sửa |
|---|---|---|
| MP-1 | D02, đầu chương D.2 | Đổi câu "chờ Anh duyệt" thành "Anh đã duyệt ngày 2026-12-31, ADR-PSIM-088" |
| MP-1 | D02, Hình D2-1 và đoạn sau hình | Đưa HSS và PCRF vào khung "Dùng chung"; đổi "đặt ở City 1" thành "đặt giữa hai thành phố" |
| MP-1 | D02, Hình D2-2 và đoạn sau hình | Đưa UDM, AUSF và PCF vào khung "Dùng chung"; SBI là một đường chạy qua ba khung |
| MP-1 | D02, sau Bảng D2-3 | Thêm Bảng 2 của ADR này, kèm câu: S-GW đứng ở chỗ của SMF, P-GW đứng ở chỗ của UPF |
| MP-2 | D02, Hình D2-1 | Thêm đường S1-U từ mỗi eNB tới S-GW của thành phố đó |
| MP-3 | D02, Bảng D2-1 và Hình D2-2 | Thêm: "Đường X2 và Xn ẩn, chỉ hiện khi mở 6b hoặc 8b" |
| MP-4 | D02, mục D.2.4 | Thêm: "Nhiều case ở cùng một trạm thì xếp thành danh sách dưới trạm đó" |
| PD-03 | G05, Bảng G5-3, đoạn sau bảng và Hình G5-2 | Ghi "Anh đã chốt ngày 2026-12-31: HSS và PCRF ở giữa, còn lại như chương D.2"; chuyển PD-03 sang nhóm đã đóng |

Theo Bảng 5, bản vá chỉ chạm D02 và G05. Bốn quyết định ở Bảng 1 đã đóng PD-03; ba việc về lược đồ là phần còn mở duy nhất trước khi viết `topology-4g.yaml` và `topology-5g.yaml`.
