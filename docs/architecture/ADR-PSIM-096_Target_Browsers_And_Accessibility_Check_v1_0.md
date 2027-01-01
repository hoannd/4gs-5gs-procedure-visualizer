# ADR-PSIM-096 Trình duyệt đích và phép kiểm tiếp cận của Viewer

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-096 |
| Version | 1.0 |
| Status | Approved |
| Date | 2027-01-02 |
| Work package | R1-22b (`PSIM-166`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan): TB-1 duyệt ngày 2027-01-01; TB-2 đến TB-7 duyệt trên thẻ quyết định ngày 2027-01-02 |
| Bản vá của SAD | Chưa làm; văn bản ở Mục 5 |
| Nguồn | SAD-PSIM-001, mục E.1.5, E.3.1, G.3.5 và PD-13 |

## 1. Bối cảnh

Viewer là phần mà người học mở hằng ngày. R1-22b kiểm Viewer trên trình duyệt đích, với đủ 23 biến thể của R1, và có kiểm tiếp cận. Tài liệu này ghi trình duyệt nào là đích, phép kiểm đòi điều gì, và ba chỗ của giao diện phải đổi để đạt.

Trước R1-22b, bộ thử chỉ chạy trên Chromium và chỉ có pack của bốn biến thể. Công cụ axe mới được chạy tay một lần, ở R1-18e (ADR-PSIM-084).

Hình 1 vẽ bộ thử mới. Cách đọc: đi từ trái sang phải; mỗi trình duyệt chạy cả ba nhóm phép thử.

**Hình 1 - Bộ thử của Viewer**

```mermaid
flowchart LR
    T["22 trace lab"] --> P["22 pack của 20 biến thể"]
    C["Nội dung của 23 biến thể"] --> S["Site tĩnh"]
    P --> S
    S --> B1["Chromium"]
    S --> B2["Firefox"]
    B1 --> G["Hành trình, từng bước của mọi biến thể, tiếp cận"]
    B2 --> G
```

Theo Hình 1, ba biến thể không có pack: `4g/7a` và `5g/7a` không có message ở mạng lõi, và `4g/11a` còn chờ trace. Với ba biến thể này, bộ thử kiểm diagram, danh sách và tab Spec.

## 2. Quyết định

Bảng 1 nêu bảy điểm. Cách đọc: cột "Trạng thái" cho biết ngày Owner duyệt từng điểm; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Bảy điểm**

| Mã | Nội dung | Trạng thái | Đổi về sau |
|---|---|---|---|
| TB-1 | PD-13: trình duyệt đích là hai bản mới nhất của trình duyệt nền Chromium và của Firefox | Owner chốt ngày 2027-01-01 | Dễ |
| TB-2 | CI chạy một bản của mỗi trình duyệt, là bản đi kèm Playwright đang pin. Bản liền trước không được chạy tự động | Owner duyệt ngày 2027-01-02 | Dễ |
| TB-3 | Công cụ kiểm tiếp cận là axe-core 4.14.1. Phép thử trượt với mọi lỗi của WCAG 2.1 mức A và AA, và mọi khuyến nghị của axe, không chỉ lỗi nặng. Nó chạy ở cả theme sáng và theme tối | Owner duyệt ngày 2027-01-02 | Dễ |
| TB-4 | Tên của một bước trong diagram bắt đầu bằng đúng chữ trên hình, theo thứ tự đó, rồi mới tới hai đầu và trạng thái | Owner duyệt ngày 2027-01-02 | Dễ |
| TB-5 | Tên của trạng thái UE nới cột khi cần, để không từ nào bị cắt giữa chừng | Owner duyệt ngày 2027-01-02 | Dễ |
| TB-6 | `make lab-evidence` xuất bản pack của mọi trace lab, thay cho sáu pack | Owner duyệt ngày 2027-01-02 | Dễ |
| TB-7 | Khi không IE nào của message ghép được với entry, và entry có hơn 1.000 dòng, bảng ở tab Spec bắt đầu ở dạng thu gọn. Người xem mở từng phần bằng nút có sẵn | Owner duyệt ngày 2027-01-02 | Dễ |

Theo Bảng 1, chỉ TB-4, TB-5 và TB-7 đổi điều mà người xem thấy hoặc nghe. Các điểm còn lại là về bộ thử.

**TB-1.** Owner viết: "Đồng ý đề xuất cho PD-13, áp dụng cho Chromium và Firefox."

**TB-2.** Playwright 1.66.1 đi kèm Chromium 161 và Firefox 162. Playwright chỉ hỗ trợ bản đi kèm, nên chạy bản liền trước đòi một bản Playwright thứ hai. Bản pin được nâng đều thì mỗi bản trình duyệt lần lượt được chạy.

**TB-4.** Người điều khiển bằng giọng nói đọc chữ mà họ thấy. WCAG 2.1, tiêu chí 2.5.3, đòi tên chứa đúng chữ đó. Trước đây tên đặt hai đầu vào giữa số bước và tên message, và axe xếp lỗi này ở mức nặng. ADR-PSIM-084 đã giữ nguyên tên cũ ở R1-18e và để việc đưa axe vào bộ thử cho R1-22b. Điểm này thay lựa chọn đó.

Bảng 2 cho ba ví dụ. Cách đọc: cột giữa là chữ trên hình; cột cuối là tên mà trình đọc màn hình đọc.

**Bảng 2 - Tên của bước**

| Tên cũ | Chữ trên hình | Tên mới |
|---|---|---|
| 2, eNB → MME, UE Context Release Request, S1-MME, Có gói | 2 UE Context Release Request S1-MME | 2, UE Context Release Request, S1-MME, eNB → MME, Có gói |
| 9, UE, UE về trạng thái idle | 9 ECM-IDLE, RRC-IDLE | 9, ECM-IDLE, RRC-IDLE, UE về trạng thái idle, UE |
| 5, eNB ↔ S-GW, S1 bearer được giải phóng | 5 S1 bearer được giải phóng, đã giải phóng | 5, S1 bearer được giải phóng, đã giải phóng, eNB ↔ S-GW |

Theo Bảng 2, tên mới không bỏ thông tin nào. Nó còn thêm hai điều mà trước đây chỉ người nhìn hình biết: giá trị của trạng thái, và trạng thái của bearer. Bước có nhiều gói còn có số gói.

**TB-5.** Ở `5g/2a` và `5g/10a`, hộp của bước 13 hiện "DEREGISTERE" ở một dòng và "D" ở dòng sau. Bảng E3-1 của SAD đã đòi chữ không bị cắt. Cột nay rộng thêm vừa đủ cho từ dài nhất. Từ vẫn được ngắt sau dấu gạch nối.

**TB-7.** Message `Nudm_SDM_Get Response` thứ ba của `5g/1a` có body là một JSON rỗng. Tab Spec khi đó mở hết 3.228 dòng của entry, và Firefox đứng tới 4 giây. Lỗi này lộ ra dưới dạng một phép thử lúc đạt lúc trượt. Trong các entry của R1 chỉ có hai entry dài hơn 1.000 dòng: `Nudm_SDM_Get Response` và `Nudr_DM_Query Response`. Message có giá trị không đổi gì, vì ở đó phần vắng mặt vốn đã thu gọn.

## 3. Kết quả

Bảng 3 cho kết quả của `make e2e-viewer` ngày 2027-01-01, trên máy cloud bốn nhân, với 22 pack của `make lab-evidence`. Cách đọc: mỗi ô là số phép thử đạt trên số phép thử đã chạy; không phép thử nào được chạy lại khi trượt.

**Bảng 3 - Kết quả trên hai trình duyệt**

| Nhóm phép thử | Chromium 159 | Firefox 162 |
|---|---|---|
| Hành trình của người xem | 67/67 | 67/67 |
| Mọi bước của 23 biến thể, và phép đếm 23 biến thể | 24/24 | 24/24 |
| Tiếp cận, ở hai theme | 26/26, không lỗi | 26/26, không lỗi |
| Tổng | 117/117 | 117/117 |

Theo Bảng 3, cả 234 phép thử đạt, trong 11 phút 12 giây với hai tiến trình. Máy cloud có sẵn Chromium 159, còn CI dùng Chromium 161 đi kèm Playwright. Trên GitHub, job `test-e2e` đạt trong 21 phút 23 giây; trước đó nó mất khoảng bảy phút rưỡi. Phép thử từng chập chờn ở TB-7 đạt 40 trên 40 lần chạy lặp sau khi sửa.

## 4. Phương án khác

Bảng 4 nêu các phương án không chọn. Cách đọc: cột cuối là lý do.

**Bảng 4 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| TB-2 | Thêm một bản Playwright cũ hơn vào CI | Gấp đôi thời gian và số gói phải theo dõi, để tìm lỗi hiếm gặp |
| TB-3 | Chỉ trượt khi có lỗi nặng, đúng chữ của IMP | Hiện không có lỗi nhẹ nào, nên mức chặt hơn không tốn gì |
| TB-4 | Tắt luật `label-content-name-mismatch` của axe | Luật này tìm ra một thiếu sót thật, ở bước trạng thái và bước bearer |
| TB-7 | Chỉ vẽ các dòng đang ở trong khung nhìn | Bảng có độ rộng cột theo nội dung nên cột sẽ nhảy khi cuộn, và trình đọc màn hình không đếm đúng số dòng |
| TB-5 | Giảm cỡ chữ trong hộp trạng thái | Chữ khó đọc hơn, và máy khác vẫn có thể cắt |

Theo Bảng 4, không phương án nào rẻ hơn mà vẫn giữ được mức kiểm.

## 5. Hệ quả

Axe chỉ tìm được lỗi mà máy thấy. SAD G.3.5 còn đòi một danh sách kiểm thủ công với bàn phím và trình đọc màn hình trước mỗi release; việc đó chưa làm và thuộc R1-25a. Màn hình Studio thuộc R1-22c.

Bảng 5 cho văn bản cần đổi trong SAD. Cách đọc: tìm chỗ ở cột thứ hai trong bản 1.29, rồi làm theo cột cuối.

**Bảng 5 - Văn bản cần đổi trong SAD**

| Mã | Chỗ | Văn bản mới |
|---|---|---|
| TB-1 | G05, Bảng G5-3, dòng PD-13 | "**Anh đã chốt** ngày 2027-01-01: hai bản mới nhất của trình duyệt nền Chromium và của Firefox"; cột thời điểm là "Đã đóng". Sửa số quyết định đã đóng và còn lại, và Hình G5-2 |
| TB-1, TB-2 | G03, mục G.3.5, đoạn "Trình duyệt đích tôi đề xuất" | "Trình duyệt đích là hai phiên bản mới nhất của trình duyệt nền Chromium và của Firefox (PD-13). CI chạy bản đi kèm Playwright của mỗi trình duyệt." |
| TB-3 | G03, mục G.3.5, ghi chú "Tiếp cận" | Thêm: "Công cụ là axe-core. Mọi lỗi của WCAG 2.1 mức AA, ở hai theme, làm phép thử trượt." |
| TB-3 | B06, mục B.6.3, Bảng B6-4 | Thêm dòng: "axe-core 4.14.1, qua `@axe-core/playwright`; kiểm tiếp cận trong bộ thử; MPL-2.0, không nằm trong sản phẩm" |
| TB-4 | E01, Bảng E1-5, dòng "Đọc diagram bằng trình đọc màn hình" | Thêm: "Trong hình, tên của bước bắt đầu bằng chữ đang hiện, theo đúng thứ tự." |
| TB-5 | E03, mục E.3.1, câu "Tên timer cũng nới cột" | "Tên timer và tên trạng thái của UE cũng nới cột, để không từ nào bị cắt." |
| TB-7 | E04, mục E.4.5, đoạn về bảng của entry | Thêm: "Khi không IE nào của message ghép được, entry có hơn 1.000 dòng bắt đầu ở dạng thu gọn." |

Theo Bảng 5, không thay đổi nào chạm lược đồ dữ liệu.
