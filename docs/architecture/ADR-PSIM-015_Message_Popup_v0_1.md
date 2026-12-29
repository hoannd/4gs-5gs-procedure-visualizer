# ADR-PSIM-015 Popup ba tab của một message

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-015 |
| Version | 0.1 |
| Status | Proposed |
| Date | 2026-12-28 |
| Work package | R0-14 (`PSIM-23`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), chưa duyệt |
| Bản vá của SAD | Bản kế tiếp sau SAD-PSIM-001 bản 1.15, chỉ sau khi Owner duyệt |

## 1. Bối cảnh

R0-14 làm popup cơ bản theo mục E.4.1 đến E.4.3 của SAD-PSIM-001 bản 1.14: tab Decoded có cây IE, tab Hex có byte, tab Spec có cấu trúc theo spec. Khi viết mã, có tám điểm mà SAD để ngỏ, hoặc hai chỗ của SAD nói khác nhau. Tài liệu này ghi tám điểm đó để Owner duyệt hoặc đổi. Chưa điểm nào được coi là đã chốt.

Cách tìm ra: tôi viết mã theo chữ của SAD, rồi mở popup cho cả mười hai message có gói của hai Evidence Pack 3a, năm của 4G và bảy của 5GS. Mỗi chỗ phải chọn thành một điểm ở đây.

Hình 1 vẽ dữ liệu đi vào popup. Cách đọc: đi từ trái sang phải; mã Y trên mũi tên là điểm ở Bảng 1.

```mermaid
flowchart LR
    U["URL: step, tab, ie"] -->|"Y-1, Y-2"| P["Popup"]
    D["Message Detail của pack"] -->|"Y-4, Y-7"| T1["Tab Decoded"]
    D -->|"Y-5"| T2["Tab Hex"]
    E["Spec Entry"] -->|"Y-3"| T3["Tab Spec"]
    F["Message đầu của pack"] -->|"Y-6"| H["Phần đầu của popup"]
    P --> H
    P --> T1
    P --> T2
    P --> T3
```

**Hình 1 - Dữ liệu của popup và các điểm quyết định**

Hình 1 cho thấy Message Detail và Spec Entry đi hai đường riêng. Vì vậy khi một file bị thiếu, tab kia vẫn dùng được.

## 2. Quyết định

Bảng 1 nêu tám điểm. Cách đọc: cột "SAD nói" là chữ của bản 1.14; cột "Mã đang làm" là điều cần duyệt; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Tám điểm cần duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| Y-1 | Mục E.1.2: popup mở khi URL có `step` kèm `tab`. Hình E4-4 và Bảng B7-5 lại nói phải làm gì khi không có `tab`. Bảng E3-5: Escape lần hai mới bỏ chọn bước | Chỉ cần `step` của một message là popup mở. Không có `tab` thì Hình E4-4 chọn tab. Một lần Escape đóng popup và bỏ chọn bước. Đổi sang bước khác thì tab được giữ | Dễ |
| Y-2 | Bảng E1-5: popup giữ tiêu điểm bên trong. Mục E.3.6: khi popup mở, người xem vẫn chọn bước khác trên hình | Cửa sổ rộng: popup ở bên phải, cao bằng cửa sổ, và không khoá tiêu điểm. Cửa sổ hẹp hơn 60 rem: popup phủ trang và khoá tiêu điểm. Cả hai trả tiêu điểm về bước khi đóng | Dễ |
| Y-3 | Bảng E4-2: ngôi sao đến từ `spec_ie`. Mục D.5.7: S8 điền `spec_ie`. Phép ghép này thuộc R1-15, nên hôm nay mọi `spec_ie` đều trống | Tab Spec chỉ hiện cấu trúc, và nói rõ giá trị nằm ở tab Decoded. Ngôi sao có ở tab Spec. Ngôi sao trong cây và viền của key IE trong hex đã có mã, và sẽ hiện khi pack có `spec_ie` | Tự có ở R1-15 |
| Y-4 | Mục E.4.2: cây mở hai tầng đầu | Mở hai tầng đầu, rồi mở thêm từng tầng khi cây còn không quá 40 dòng | Dễ |
| Y-5 | Mục E.4.3: từ gốc đi xuống, ở mỗi tầng chọn node con chứa byte | Chọn node có vùng byte ngắn nhất chứa byte đó; nếu bằng nhau thì lấy node sâu hơn. Bỏ qua node do Wireshark sinh ra | Dễ |
| Y-6 | Bảng E4-1: thời gian so với bước đầu của instance, lấy từ Message Detail. File đó chỉ có thời điểm của chính nó | Mốc là message có số frame nhỏ nhất trong `bindings.json`. Popup đọc thêm file của message đó, một lần cho mỗi pack | Dễ. Cách khác: thêm thời điểm bắt đầu vào `pack.json` |
| Y-7 | Mục E.4.2: body JSON có thêm dạng văn bản | Chưa làm. Web không được chứa tên giao thức, và Message Detail chưa cho biết khối byte nào là JSON. Đề xuất thêm dấu này vào lược đồ khi làm R1-19 | Phải đổi lược đồ |
| Y-8 | Bảng B7-5: `ie` là đường đi trong cây. Không nói cách ghi | Ghi chỉ số của từng tầng, ví dụ `0.3.1`. Nhóm "Tầng dưới" là `c`. Đường này bền, vì pack không bao giờ đổi. Đổi bước thì `ie` bị bỏ | Khó hơn khi link đã được gửi đi |

Theo Bảng 1, hai điểm đáng đọc kỹ là Y-1 và Y-3. Y-1 chọn một trong hai câu trái nhau của SAD. Y-3 nói phần nào của popup chưa có dữ liệu. Y-8 nên được chốt sớm, vì link đã gửi đi thì khó đổi.

## 3. Y-4 và Y-5 trên trace thật

Mục này nêu số đo của hai trace lab, là lý do của Y-4 và Y-5. Bảng 2 so cây của bốn message. Cách đọc: cột "Tầng của IE đầu tiên" cho biết phải mở bao nhiêu tầng mới thấy tên một IE.

**Bảng 2 - Cây IE của bốn message trong pack 3a**

| Message | Số node | Tầng của IE đầu tiên | Hai tầng mở sẵn cho thấy gì |
|---|---|---|---|
| S1AP UE Context Release Request | 27 | 7 | Chỉ có `initiatingMessage`, chưa có IE nào |
| NGAP UE Context Release Request | 36 | 7 | Như trên |
| PFCP Session Modification Request | 43 | 2 | Mọi IE của tầng ngoài |
| SBI UpdateSMContext Request | 209 | 4 | Phần đầu của HTTP/2 và các header; các thuộc tính của body JSON còn gập |

Theo Bảng 2, hai tầng là đủ cho PFCP nhưng không cho ASN.1, vì ASN.1 có nhiều tầng vỏ. Với giới hạn 40 dòng, hai message ASN.1 được mở hết, còn message SBI dài thì không làm đầy màn hình. Với message SBI, người xem phải mở body JSON bằng tay cho tới khi R1-15 điền `spec_ie`; khi đó đường tới key IE tự mở.

Với Y-5, nhóm "Tầng dưới" có một node phủ cả frame. Nếu chỉ chọn theo độ sâu, một byte của message có thể trỏ tới node của frame. Chọn vùng ngắn nhất thì không có lỗi đó.

## 4. Các phương án khác

Bảng 3 so phương án của các điểm có lựa chọn thật.

**Bảng 3 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| Y-1 | Theo đúng chữ của E.1.2: chỉ có `step` thì chọn bước, chưa mở popup | Người nhận link ngắn phải bấm thêm một lần mới thấy message. Cần thêm một nơi để hiện lời giải thích của bước |
| Y-2 | Luôn khoá tiêu điểm trong popup | Người xem không bấm được bước khác trên hình khi popup đang mở |
| Y-3 | Ghép IE trong trình duyệt, theo tên | Mục D.5.7 đặt phép ghép ở S8. Ghép theo tên dễ sai, và sai ở đây là cảnh báo sai về một IE bắt buộc |
| Y-7 | Tìm chữ `json` trong tên field | Đưa tên giao thức vào mã web, trái luật kiến trúc |

Theo Bảng 3, Y-1 là điểm có phương án khác ngang sức nhất. Đổi sang phương án đó chỉ chạm vào một chỗ của mã.

## 5. Phần chưa làm

WBS chia popup thành hai hạng mục: P4 là R0-14, P5 là R1-19. Các phần sau thuộc step khác:

- **R1-19:** câu lý do của "No packet" và Ciphered, bước có nhiều message, message bao ngoài, so với byte gốc, giá trị trong tab Spec, chú thích, thông tin frame đầy đủ và các nút sao chép. Bước có nhiều message hiện chỉ mở message đầu.
- **R1-18:** mũi tên để đi qua các bước, và tải trước khi rê chuột.
- **Deviation engine:** dấu khớp và dấu lệch của Bảng E4-2.

Hiện nay, người xem chép byte bằng cách bôi chọn chữ. Vì chỉ các dòng đang thấy được vẽ, phần bôi chọn không dài quá vùng thấy.

## 6. Hệ quả

Khi Owner duyệt, SAD được vá ở năm part: B07 (tham số `ie` và `tab`), E01 (khi nào popup mở, tiêu điểm), E03 (phím Escape), E04 (Y-3 đến Y-7) và G04 (phạm vi của P5, vì Y-7). Trước lúc đó, SAD giữ nguyên.

Popup thêm một thư viện: TanStack Virtual, đã có tên trong Hình B6-1 của SAD. Mã JavaScript của Viewer là 144 KB sau nén, trên ngân sách 250 KB.
