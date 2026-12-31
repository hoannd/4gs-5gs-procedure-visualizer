# ADR-PSIM-090 Cách vẽ bản đồ Home

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-090 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-31 |
| Work package | R1-20a (`PSIM-159`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả bảy điểm ngày 2026-12-31 |
| Bản vá của SAD | Văn bản ở Bảng 3; gom vào bản SAD kế tiếp, không sửa SAD ở pull request này |
| Nguồn | SAD-PSIM-001 bản 1.27, mục D.2.3, D.2.4, E.1.5, E.2.1 đến E.2.3; ADR-PSIM-088; ADR-PSIM-089 |

## 1. Bối cảnh

R1-20a vẽ bản đồ của 4G và 5GS trên màn hình Home, và làm công tắc giữa hai thế hệ. ADR-PSIM-088 đã chốt bố cục, và ADR-PSIM-089 đã chốt dữ liệu. SAD nêu phần lớn hành vi, nhưng để ngỏ bảy điểm. Tài liệu này ghi bảy điểm đó, cách mã đang làm, và lý do. Owner đã duyệt cả bảy điểm ngày 2026-12-31.

Cách tìm ra: tôi vẽ hai bản đồ từ nội dung thật. Rồi tôi xem chúng ở cửa sổ rộng 1366 pixel và cửa sổ rộng 390 pixel, ở nhiều case khác nhau.

Hình 1 vẽ cách một địa chỉ thành bản đồ. Cách đọc: đi từ trên xuống; mã HM là điểm ở Bảng 1.

```mermaid
flowchart TD
    A["Địa chỉ, ví dụ /h/4g?case=8"] --> B{"Có case, và case có trong thế hệ này?"}
    B -->|"Có"| C["Đi theo journey tới ngay trước case đó: HM-1"]
    B -->|"Không"| D["Lấy điểm bắt đầu của câu chuyện: HM-1"]
    C --> E["Chỗ của UE, trạng thái, vùng đã đăng ký"]
    D --> E
    E --> F["Vẽ biểu tượng, vùng và đường đang dùng: HM-2, HM-3"]
    F --> G["Công tắc chỉ đổi 4g thành 5g trong địa chỉ: HM-4"]
```

**Hình 1 - Từ địa chỉ tới bản đồ**

Theo Hình 1, bản đồ chỉ phụ thuộc vào địa chỉ và nội dung. Vì vậy chép link, tải lại trang và nút quay lại đều cho đúng bản đồ cũ.

## 2. Quyết định

Bảng 1 nêu bảy điểm. Cách đọc: cột "SAD nói" là ý của bản 1.27; cột "Mã đang làm" là điều đã duyệt. Cả bảy điểm chỉ nằm ở web, nên đổi về sau không chạm dữ liệu.

**Bảng 1 - Bảy điểm đã duyệt**

| Mã | SAD nói | Mã đang làm |
|---|---|---|
| HM-1 | Mục E.2.3: khi nhảy tới một case, UE ở vị trí và trạng thái trước case đó. Không nói lúc chưa chọn case | Lúc chưa chọn case, UE ở điểm bắt đầu: trạm 1, trạng thái Off. Một dòng chữ dưới bản đồ nói cùng điều đó. Số case không có trong thế hệ thì được coi như chưa chọn |
| HM-2 | Mục E.2.3: đường nối đang hoạt động đổi theo trạm | Khi UE có kết nối với mạng lõi, các đường từ trạm của nó tới mạng lõi được tô đậm và có tên. Đường của các trạm khác thì nhạt và không có tên trên hình; tên hiện khi rê chuột |
| HM-3 | Mục E.2.3: vùng đã đăng ký là một phần tử được vẽ | Một viền nét đứt chung cho các vùng cạnh nhau, với chữ "Vùng đã đăng ký" cho cả hai thế hệ. UE đang Off thì không có viền |
| HM-4 | Bảng E2-2: đổi công tắc thì giữ các tham số khác | Công tắc là hai link "4G EPS" và "5GS" đã có ở thanh trên. Từ một trang Home, chúng giữ mọi tham số. Từ trang Scenario, chúng mở Home không có tham số, vì tham số của trang đó không có nghĩa ở Home |
| HM-5 | Mục E.2.1: bản đồ co theo chiều rộng | Bản đồ co tới 832 pixel. Hẹp hơn thì khung của bản đồ cuộn ngang, và tự cuộn tới chỗ của UE |
| HM-6 | Bảng D2-3: NRF chỉ hiện khi người xem bật | Một ô đánh dấu "Hiện NRF" ở chú giải. Lựa chọn này không được nhớ sau khi rời trang |
| HM-7 | Mục E.1.5: mọi màu đến từ bộ token | Thêm một token `journey`, màu cam đậm, cho hotspot và đường đi của UE. SBI và S10 dùng màu trung tính, không dùng màu tím như hình mẫu, vì tím là màu của trạng thái Inactive |

Theo Bảng 1, hai điểm đáng đọc kỹ là HM-5 và HM-7. HM-5 khác chữ của SAD, và HM-7 khác hình mà Owner đã chọn ở ADR-PSIM-088, dù chỉ khác về màu.

## 3. Phương án khác

Bảng 2 so các điểm có lựa chọn thật. Cách đọc: cột cuối nêu lý do không chọn phương án đó.

**Bảng 2 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| HM-1 | Lúc đầu cho UE ở trạng thái Connected, như hình mẫu | Bản đồ sẽ nói khác câu chuyện, vì case 1 bắt đầu khi UE chưa bật máy |
| HM-2 | Ghi tên cho mọi đường nối | Mười đường từ các trạm ở City 1 và City 2 nằm sát nhau, nên các tên đè lên nhau |
| HM-3 | Dùng "TAI list" ở 4G và "Registration Area" ở 5GS | Đúng thuật ngữ hơn, nhưng mã của web phải mang tên giao thức theo thế hệ |
| HM-5 | Co bản đồ tới bề ngang của điện thoại | Ở 390 pixel, chữ chỉ còn khoảng 5 pixel, không đọc được |
| HM-7 | Dùng lại màu xanh của link | Hotspot, vùng đã đăng ký và link sẽ cùng một màu |

Theo Bảng 2, HM-3 là lựa chọn sát nhất. Nếu Owner muốn dùng thuật ngữ của 3GPP, nên thêm tên đó vào file topology, để tên vẫn nằm trong nội dung.

## 4. Hệ quả

Mục này nêu việc để lại và văn bản vá. R1-20b làm hoạt cảnh của story và bảng của case. Cho tới lúc đó, danh sách mười một case vẫn nằm dưới bản đồ, và case đang chọn có viền đậm.

Hai việc khác chưa có dữ liệu để làm:

- Đường X2 và Xn luôn ẩn. Khi 6b và 8b có nội dung, R1-20b hoặc work package của chúng phải hiện đường này.
- Mục E.2.2 nói về nhánh RRC_INACTIVE khi đổi sang 4G. Nội dung chưa có biến thể nào của nhánh này, nên chưa có gì để chuyển.

Bảng 3 nêu văn bản vá. Cách đọc: mỗi dòng là một chỗ của SAD 1.27.

**Bảng 3 - Văn bản vá của SAD**

| Mã | Chỗ | Việc sửa |
|---|---|---|
| HM-1 | E01, mục E.2.3 | Thêm: khi chưa chọn case, UE ở điểm bắt đầu của câu chuyện |
| HM-2, HM-3 | E01, mục E.2.1, sau Bảng E2-1 | Thêm luật tô đậm đường nối, và viền chung của vùng đã đăng ký |
| HM-4 | E01, Bảng E2-2, dòng "URL" | Thêm: chỉ giữ tham số khi đang ở Home |
| HM-5 | E01, mục E.2.1, đoạn cuối | Đổi "co theo chiều rộng" thành "co tới 832 pixel, rồi cuộn ngang" |
| HM-6 | E01, Bảng E2-1, dòng "Chú giải" | Thêm ô "Hiện NRF" ở 5GS |
| HM-7 | E01, mục E.1.5, đoạn về theme | Thêm token `journey` |
| — | E01, mục E.2.2, đoạn về hoạt cảnh | Bỏ câu hai node hội lại; theo ADR-PSIM-088, S-GW thành SMF và P-GW thành UPF tại chỗ |

Theo Bảng 3, bản vá chỉ chạm E01. Không lược đồ, API hay nội dung nào đổi.
