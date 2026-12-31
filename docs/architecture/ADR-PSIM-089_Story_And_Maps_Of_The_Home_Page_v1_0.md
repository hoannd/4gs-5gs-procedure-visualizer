# ADR-PSIM-089 Story và hai bản đồ của màn hình Home

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-089 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-31 |
| Work package | R1-16i (`PSIM-144`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt lời kể và cả tám điểm ngày 2026-12-31 |
| Bản vá của SAD | Văn bản ở Bảng 6; gom vào bản SAD kế tiếp, không sửa SAD ở pull request này |
| Nguồn | SAD-PSIM-001 bản 1.25, mục D.2, D.6.3, E.2.3 và Z.2.10; ADR-PSIM-080; ADR-PSIM-086; ADR-PSIM-088 |

## 1. Bối cảnh

R1-16i nối mười một case thành một câu chuyện, cho 4G và 5GS. Việc gồm lời kể, các lời nối, và hai file bản đồ mà R1-20a sẽ vẽ. ADR-PSIM-088 đã chốt bố cục của bản đồ, nhưng để lại ba điều mà lược đồ chưa ghi được, cùng toạ độ và chỗ của NRF. Tài liệu này ghi cách làm cho các điều đó, và cho những điểm khác gặp khi viết. Owner đã duyệt cả tám điểm ngày 2026-12-31.

Cách tìm ra: tôi viết hai bản đồ, rồi cho lệnh build đi theo UE qua mọi chặng của story trên từng bản đồ. Phép thử này thấy ngay một lỗi thật trên `main`: case 8 đứng trước case 7. ADR-PSIM-088 đã dự kiến pull request 281 sửa thứ tự này, nhưng bản đã merge chưa có phần sửa. Trạng thái của UE vẫn khớp ở thứ tự cũ, nên luật có sẵn không báo; chỉ vị trí của UE là sai.

## 2. Quyết định

Bảng 1 nêu tám điểm. Cách đọc: cột "SAD nói" lấy từ bản 1.25 và ADR-PSIM-088; cột "Đang làm" là cách trong pull request này; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Tám điểm Owner đã duyệt**

| Mã | SAD nói | Đang làm | Đổi về sau |
|---|---|---|---|
| S-1 | Bảng D2-2: thứ tự 6, 7, 8, 9 | Sửa `journey` về thứ tự này; bảy chặng nối đúng Bảng D2-7 | Dễ |
| S-2 | Lời kể của case không nêu chỗ của UE | Từ case 6, lời kể nêu trạm và vùng, vì đó là lý do UE phải báo hay không. Case 1 cũng nêu hai vùng đầu tiên | Dễ |
| S-3 | Chỉ chặng nối có `note` | Case 11 cũng có `note`: UE không có sóng và được tắt máy trên đường đi. Không có câu này thì case 10 và 11 hở nhau | Dễ |
| S-4 | Sau case 2, story diễn lại case 1 | Giữ như SAD, và lời nối nói rõ đây là cách kể gọn. UE thật thường gửi số tạm nó còn giữ, là biến thể 1d, chưa có nội dung | Dễ |
| S-5 | Lược đồ bản đồ không có đường gấp khúc, đường ẩn và đường SBI | Thêm các trường ở Bảng 2 | Vừa: R1-20a đọc chúng |
| S-6 | File chỉ có danh sách vùng lúc đầu | Case 8, 9 và 11 nêu danh sách vùng mới ở hotspot: TA3; TA1 và TA2; TA4 | Vừa |
| S-7 | Toạ độ và chỗ của NRF để ngỏ | Lưới 52 nhân 32 ô, node ở giữa ô. NRF nằm giữa đường SBI và UDM, ẩn theo mặc định | Dễ |
| S-8 | Phép kiểm cạnh của đồ thị trạng thái chưa có trong mã | Thêm luật đó, và ba luật mới ở Bảng 3. 5g/1b là ngoại lệ duy nhất | Dễ |

Theo Bảng 1, S-1 đến S-4 chạm điều người xem đọc. S-5 đến S-8 chạm dữ liệu và phép kiểm. Không điểm nào sửa một biến thể đã duyệt.

**S-4.** TS 24.301 V19.8.0 và TS 24.501 V19.9.0, cùng clause 5.5.1.2.2: UE gửi số tạm còn hiệu lực nếu có, và chỉ dùng số của thuê bao khi không có. Case 11 dựa vào đúng điều này. Nếu lời nối sau case 2 im lặng, người xem sẽ thấy hai chỗ của cùng câu chuyện làm khác nhau.

Hình 1 vẽ hành trình trên bản đồ. Cách đọc: mỗi ô là chỗ UE đứng, kèm các vùng UE được đi lại mà không phải báo; số trên mũi tên là case.

```mermaid
flowchart TD
    S1["Trạm 1, TA1<br/>case 1 đến 5<br/>Danh sách: TA1, TA2"]
    S2["Trạm 2, TA1<br/>Danh sách: TA1, TA2"]
    S3["Trạm 3, TA2<br/>Danh sách: TA1, TA2"]
    S4["Trạm 4, TA3<br/>Danh sách: TA3"]
    S5["Trạm 3, TA2<br/>Danh sách: TA1, TA2"]
    S6["Ngoài vùng phủ, UE tắt máy"]
    S7["Trạm 5, TA4<br/>Danh sách: TA4"]
    S1 -->|"6: handover, không báo"| S2
    S2 -->|"7: đổi cell, không báo"| S3
    S3 -->|"8: handover, có báo"| S4
    S4 -->|"9: đổi cell, có báo"| S5
    S5 -->|"10: mạng cho rời"| S6
    S6 -->|"11: vào lại ở City 2"| S7
```

**Hình 1 - Chỗ của UE và danh sách vùng qua mười một case**

Theo Hình 1, case 9 là điểm dễ hiểu sai nhất: UE về một vùng cũ mà vẫn phải báo. Lý do là danh sách đã bị thay ở case 8. Vì vậy S-2 và S-6 đi cùng nhau: lời kể nói lý do, và bản đồ vẽ lại vùng.

## 3. Trường mới của file bản đồ

Mục này chi tiết hoá S-5 và S-6. Bảng 2 nêu các trường; tất cả đều tuỳ chọn, nên file theo lược đồ cũ vẫn hợp lệ. Cách đọc: cột "Dùng cho" là thứ trên bản đồ cần trường đó.

**Bảng 2 - Trường mới trong `topology-4g.yaml` và `topology-5g.yaml`**

| Chỗ | Trường | Nghĩa | Dùng cho |
|---|---|---|---|
| `areas` | `shared` | Khung quanh các node phục vụ cả hai thành phố | Khung "Dùng chung" |
| `nodes` | `hidden` | Chỉ hiện khi người xem bật | NRF |
| `links` | `via` | Các ô mà đường nối rẽ qua, theo thứ tự từ `from` tới `to` | Gx, S10 |
| `links` | `only_for` | Các biến thể dùng đường này; bản đồ vẽ nét đứt | S10: 11a, 11b |
| `links` | `hidden` | Chỉ hiện khi người xem mở một biến thể của `only_for` | X2 và Xn: 6b, 8b |
| `buses` | `interface`, `row`, `cols`, `nodes` | Một đường ngang; mỗi node nối tới nó bằng một đường dọc | SBI |
| `hotspots` | `tai_list` | Danh sách vùng mới của UE, khi case thay danh sách cũ | Case 8, 9, 11 |

Theo Bảng 2, `only_for` và `hidden` tách nhau vì S10 luôn được vẽ, còn X2 và Xn thì không. Đường S5 mang nhãn `S5/S8`, đúng tên mà các diagram đang dùng.

## 4. Luật của lệnh build

Mục này chi tiết hoá S-8. Bảng 3 nêu bốn luật mới; cả bốn cho lỗi, nên build dừng. Cách đọc: cột cuối là một lỗi mà luật bắt được.

**Bảng 3 - Luật mới**

| Luật | Kiểm gì | Ví dụ lỗi |
|---|---|---|
| Cạnh của đồ thị | `before` và `after` của mỗi biến thể là một cạnh của Hình D2-3 hoặc D2-5, đúng số case; ngoại lệ có lý do trong `story.yaml` | Một biến thể của case 3 kết thúc ở connected |
| Chỗ của UE | Mỗi case bắt đầu tại trạm mà case trước kết thúc. Khi UE ở ngoài vùng phủ, nó có thể hiện ra ở bất kỳ trạm nào | Case 8 đứng trước case 7 |
| Vùng của UE | Sau mỗi case, vùng của trạm nằm trong danh sách vùng của UE | Case 8 không nêu danh sách mới |
| Bản đồ | Mỗi case có đúng một hotspot; mỗi đường nối đúng với hai loại node ở hai đầu; đường gấp khúc và đường SBI nằm trong lưới | Đường S1-U nối tới MME |

Theo Bảng 3, luật về chỗ và luật về vùng là phần mà phép kiểm trạng thái không thấy được. Khi thử lại thứ tự cũ của `main`, hai luật này báo tám lỗi, bốn cho mỗi thế hệ.

5g/1b cần khai ngoại lệ vì case 1 của 5GS có hai phần: 1a đưa UE sang connected, rồi 1b tạo phiên dữ liệu trong khi UE vẫn connected.

## 5. Phương án khác

Bảng 4 so các phương án của những điểm có lựa chọn thật.

**Bảng 4 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| S-2 | Để lời kể chung chung, không nêu trạm | Case 7 và 9 khi đó đọc gần như nhau, dù một case phải báo và một case không |
| S-4 | Bỏ câu giải thích ở lời nối | Người học so case 1 diễn lại với case 11 sẽ thấy mâu thuẫn mà không có lời giải |
| S-5 | Vẽ SBI bằng nhiều đường nối từng đôi | Tám node cho 28 đường; trái với Hình D2-2 |
| S-6 | Để mã của màn hình tự suy ra vùng mới | Mã phải biết case nào đổi vùng; quy tắc của project là nội dung nằm trong `content/` |
| S-8 | Ghi đồ thị trạng thái vào `states.yaml` | Thêm một phần lược đồ cho một bảng không đổi theo nội dung |

Theo Bảng 4, S-8 là lựa chọn sát nhất. Nếu Extension Pack về sau cần thêm case, bảng cạnh nên chuyển sang file dữ liệu.

## 6. Hệ quả

Mục này nêu việc còn lại và văn bản vá. Bảng 5 nêu ảnh hưởng tới các work package khác.

**Bảng 5 - Ảnh hưởng tới work package khác**

| Work package | Ảnh hưởng |
|---|---|
| R1-20a, bản đồ Home | Vẽ từ hai file này. Hai mũi tên ngược chiều giữa trạm 3 và 4 phải được tách ra khi vẽ |
| R1-20b, hoạt cảnh của story | Chặng nối và case 11 có `note`; `tai_list` cho biết lúc nào vẽ lại vùng |
| 6b và 8b | Khi có nội dung, đường X2 và Xn tự có chỗ để hiện |
| 7b, RRC_INACTIVE | Vùng RNA của Bảng D2-6 chưa có trong file; thêm khi viết 7b |
| 1d | Khi có nội dung, xem lại chặng nối sau case 2 (S-4) |

Theo Bảng 5, không việc nào đang chạy bị chặn, và R1-20a có đủ dữ liệu để bắt đầu.

Bảng 6 nêu văn bản vá. Cách đọc: mỗi dòng là một chỗ của SAD 1.25.

**Bảng 6 - Văn bản vá của SAD**

| Mã | Chỗ | Việc sửa |
|---|---|---|
| S-2 | D02, mục D.2.4 | Thêm: lời kể của case có di chuyển nêu trạm và vùng |
| S-3 | D02, mục D.2.4, đoạn về chặng nối | Thêm: case 11 cũng có `note`, cho đoạn đường giữa hai thành phố |
| S-4 | D02, Bảng D2-7, dòng "Case 2 và 3" | Thêm: đây là cách kể gọn; UE thật thường vào lại bằng số tạm, như 1d |
| S-5, S-6 | Z02, mục Z.2.10, `topology_yaml` | Thêm các trường của Bảng 2 |
| S-7 | D02, mục D.2.1 | Đổi lưới của ví dụ thành 52 nhân 32; thêm câu "node nằm ở giữa ô"; nêu chỗ của NRF |
| S-8 | D02, mục D.2.3 | Bỏ câu "Phép kiểm cạnh này chưa có trong mã ở bản 1.19" |
| S-8 | D02, mục D.2.4, và D06, Bảng D6-3 | Thêm ba luật còn lại của Bảng 3; thêm ngoại lệ 5g/1b |

Theo Bảng 6, bản vá chạm D02, D06 và Z02. Lược đồ chỉ thêm trường tuỳ chọn, và API không đổi.
