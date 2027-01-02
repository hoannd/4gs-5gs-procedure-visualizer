# Kế hoạch implement PSIM — Work package của R1, từ nhận diện tới nghiệm thu

## Document Control

| Field | Value |
|---|---|
| Document ID | IMP-PSIM-001 |
| Document Class | Plan |
| Title | Kế hoạch implement cho 4G EPS and 5GS Procedures Visualizer — Work package của R1, từ nhận diện tới nghiệm thu |
| Short Name | Kế hoạch implement PSIM |
| Version | 1.13 |
| Status | Approved |
| Date | 2027-01-02 |
| Classification | Public |
| Phase | — *(chưa xác định; dự án chưa có mô hình phase)* |
| Abstraction Level | — *(chưa xác định; dự án chưa có khung abstraction level)* |
| Owner | Platform Architect (Hoan) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan) |
| Writing Convention | Tiếng Việt kỹ thuật, câu ngắn; thuật ngữ 3GPP và tên công cụ giữ nguyên tiếng Anh |
| Naming Convention | Long Document Structuring Method v0.1; quy tắc tên file ở `0_00_Khung_quan_tri.md` |
| Revision Method | patch-don't-rewrite |
| Part | 13 of 13 |
| Sections In This Part | §13.9 đến §13.12 |
| Depends On | 1_11, 1_12 |
| Creation Order | 13 of 13 |
| Parent Document | SAD-PSIM-001 |
| Parent Version | 1.30 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 1.3 | 2026-12-29 | Author Agent (Claude) | Bản đầu của part này: work package của R1 | R0-18 của PLAN-PSIM-001; Owner approval 2026-12-29 | Platform Architect (Hoan) |
| 1.4 | 2026-12-29 | Author Agent (Claude) | Câu trạng thái đầu part theo cổng G0 | Cổng G0 | Platform Architect (Hoan) |
| 1.5 | 2026-12-30 | Author Agent (Claude) | Bảng 47: R1-18b có thêm ô tìm, bộ lọc và khung khi rê chuột | ADR-PSIM-016, ADR-PSIM-020 | Platform Architect (Hoan) |
| 1.6 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-033 | Platform Architect (Hoan) |
| 1.7 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | TST-PSIM-004 bản 1.1 | Platform Architect (Hoan) |
| 1.8 | 2026-12-30 | Author Agent (Claude) | Bảng 45: thêm R1-13e; Bảng 48: R1-24a chờ R1-13e | ADR-PSIM-054, Mục 6 | Platform Architect (Hoan) |
| 1.9 | 2026-12-31 | Author Agent (Claude) | Dòng R1-12d: tuỳ chọn của gói mang đi bỏ mọi IE khỏi các Spec Entry | ADR-PSIM-063, điểm PC-4 | Platform Architect (Hoan) |
| 1.10 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.11 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-070 | Platform Architect (Hoan) |
| 1.12 | 2026-12-31 | Author Agent (Claude) | Phép kiểm của R1-19c: cả hai bước, request và response, của một lời gọi SBI | Lời văn đề xuất, chưa có ADR; theo ADR-PSIM-079, Mục 4 | Platform Architect (Hoan) |
| 1.13 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095 | Platform Architect (Hoan) |

---

## 13. Work package của R1: từ nhận diện tới nghiệm thu

> **Trạng thái: đã duyệt.** Owner duyệt phần này ngày 2026-12-29, gồm W-1 đến W-11 ở Bảng 39. Cổng G0 đã đóng cùng ngày. R1 chỉ bắt đầu khi Owner cho phép riêng.

File này có bốn bảng sau của Mục 13. Nó dùng Message Index của file trước để làm ra Evidence Pack, nội dung, giao diện và bản phát hành. Cách đọc các cột giống `1_12_Work_package_cua_R1_trace_toi_tuong_quan.md`.

### 13.9 Nhận diện, bind, riêng tư và duyệt

Nhóm này làm ra Evidence Pack mà người học tin được. Bảng 45 đi theo thứ tự S6, S7, lớp riêng tư, rồi việc duyệt.

**Bảng 45 – Work package của nhận diện, bind, riêng tư và duyệt**

| Mã | Người | Nội dung | Mục SAD | Phép kiểm chạy được | Chờ |
|---|---|---|---|---|---|
| R1-11a | C | Ngôn ngữ signature đầy đủ: `count`, `ue_state`, `without_prior`, `without_next`, `fallback`, `last`; signature ghép; quan hệ lồng nhau và nối tiếp | C.7.1, C.7.2, C.7.4 | `make test-unit`: mỗi phần có một ví dụ khớp và một ví dụ không khớp; signature ghép của 5a cho một instance, không phải hai | R1-10a |
| R1-11b | C | Discriminator, điểm tin cậy bốn thành phần, `alternatives`, `coverage`, instance không hoàn chỉnh | C.7.3, C.7.5, C.7.7 | `make test-golden` mức 4 đạt trên ba biến thể của R1-16a; một trace bị cắt giữa chừng cho instance kèm lý do kết thúc | R1-11a, R1-16a |
| R1-11c | C | Tự nhận hai kiểu đầu vào của Q6, và xếp hạng instance | C.2.4, C.7.6 | `make test-golden`: mọi trace theo biến thể là "một PCAP mỗi case"; trace dài và trace nhiều thuê bao là "trace dài" | R1-11b, R1-10b |
| R1-11d | C | Đo Detect trên bộ có nhãn, và chỉnh trọng số | G.3.3, Z.3 | `make accuracy`: độ phủ và độ đúng từ 95 phần trăm, đúng biến thể từ 90 phần trăm, có ghi số đếm cạnh tỉ lệ và ma trận nhầm lẫn | R1-11c, R1-10d, R1-17b, R1-17c |
| R1-12a | C | Bind đầy đủ: pha 4 và pha 5, mâu thuẫn về vai, biến thể nhiều màn hình | C.8.1, C.8.2 | `make test-golden` mức 5 đạt trên `4g/1a`, có ba màn hình; bước NAS không đọc được mang CIPHERED và `positional`; số bước lệch số gói thì không gán bước nào | R1-11b, R1-06b |
| R1-12b | C | Phép bind thử thành cổng của nội dung; đo Bind | G.3.3, G.3.4 | `make accuracy`: `anchor` và `typed` đúng từ 99 phần trăm; mỗi biến thể có golden đạt mọi bước neo, và từ 90 phần trăm bước quan sát được là BOUND | R1-12a, R1-11d |
| R1-12c | C | Xuất bản nhiều pack: chỉ mục, pack mặc định, gỡ pack, lệnh kích hoạt nội dung | C.8.6, B.7.4 | `make test-component`: ngắt giữa lúc ghi thì người xem vẫn thấy bản cũ đủ file; gỡ một pack thì chỉ mục không còn nó | R1-12a |
| R1-12d | C | Gói mang đi, chỉ có pack `pseudonymized`, có tuỳ chọn bỏ mọi IE khỏi các Spec Entry | B.7.4 | `make portable` (mới): Playwright mở gói trong container không có mạng, xem một popup; đưa pack `raw` vào thì lệnh từ chối | R1-13d |
| R1-13a | C | Danh mục định danh; ánh xạ xác định; bí mật theo từng trace. ADR về nơi giữ bí mật được duyệt trước khi viết mã | C.9.2, C.9.4 | `make test-unit`: cùng IMSI cho cùng bí danh trong một trace, và bí danh khác ở trace khác. `make field-check`: mọi field của danh mục có trên bản pin | R1-10b, R1-08c |
| R1-13b | C | Lớp một: thay giá trị ở nhãn và ở byte của Message Detail | C.9.4 | `make test-component`: cây IE và tab Hex cho cùng một giá trị giả, với IMSI dạng BCD, dạng văn bản và SUPI trong JSON | R1-13a |
| R1-13c | C | Lớp hai: quét mọi cách mã hoá, dừng khi thấy giá trị thật; dịch thời gian | C.9.4 | `make test-component`: bỏ một field khỏi danh mục thì pack không được tạo; khoảng cách giữa các message giữ nguyên tới nano giây | R1-13b |
| R1-13d | C | Bật bộ lọc ở S9 và ở log; hết ngoại lệ `raw` của trace lab (ADR-PSIM-014, U-7) | C.9.3, C.9.5 | `make lab-evidence`: mọi pack là `pseudonymized`. `make test-golden`: quét mọi file và log không thấy định danh nào của SIM thử, kể cả ở byte | R1-13c, R1-12c |
| R1-13e | C | Lệnh xoá trace: xoá file gốc, file gộp, file dẫn xuất, Message Index, key, bí mật của bí danh và pack `raw`; giữ pack `pseudonymized` đã xuất bản; ghi audit. Việc tự xoá theo hạn giữ không thuộc việc này | C.1.5, C.9.4, G.1.3, G.2.2 | `make test-database`: sau khi xoá, trace chỉ còn dòng `purged`, audit event và pack `pseudonymized`; ngắt giữa chừng rồi chạy lại thì xoá tiếp; chạy thêm một lần không gây lỗi | R1-13a, R1-12c, R1-03b |
| R1-14a | C | Trạng thái duyệt: gửi, trả lại, duyệt, xuất bản; danh sách kiểm; audit event kèm `self_approved` | C.8.5, G.1.4 | `make test-database`: pack chưa duyệt không xuất bản được; duyệt pack của chính mình ghi `self_approved: true` | R1-12c, R1-03b |
| R1-14b | C | Đúng một tài khoản Reviewer, công tắc `PSIM_FOUR_EYES`, quyền `raw`, và lệnh gỡ pack có audit | G.1.2 | `make test-database`: tài khoản Reviewer thứ hai bị từ chối; bật công tắc thì người chuẩn bị không duyệt được pack của mình | R1-14a, R1-13d |

Theo Bảng 45, ngoại lệ cho pack `raw` của trace lab kết thúc ở R1-13d. R1-13e phải xong trước khi nhận trace thật, vì trace thật chỉ được giữ 6 tháng. Pack chưa duyệt bị chặn từ R1-14a. Hai việc R1-13a và R1-03b cần một ADR trước khi viết mã; hướng đã duyệt ở W-6 và W-7 của Bảng 39.

### 13.10 Spec, nội dung và nhãn

Nhóm này cần Owner nhiều nhất, vì nội dung chỉ được dùng sau khi có người duyệt (D-5). Bảng 46 chia 21 biến thể còn lại thành tám đợt nhỏ, và đo công thật ở đợt đầu. Hai biến thể 3a đã xong ở R0.

**Bảng 46 – Work package của spec, nội dung và nhãn**

| Mã | Người | Nội dung | Mục SAD | Phép kiểm chạy được | Chờ |
|---|---|---|---|---|---|
| R1-15a | C | Bổ sung kho spec: năm TS của Diameter, X2AP và XnAP, module ASN.1, và kho `5G_APIs`; ghi vào `sources.yaml` | D.5.6 | `make spec-check` đạt với mọi nguồn mà Bảng 32 ghi cho C2 | R1-01a |
| R1-15b | C | Bộ sinh cho ASN.1: S1AP, NGAP, X2AP, XnAP, RRC | D.5.3 | `make content-build`: entry sinh ra khớp các entry S1AP, NGAP và RRC viết tay ở R0 về mã IE, presence và kiểu; báo cáo so với pycrate không còn chỗ lệch chưa giải thích | R1-15a |
| R1-15c | C | Bộ sinh cho OpenAPI, dùng chung cho bảng operation của R1-08c | D.5.4 | Như trên, với hai entry `Nsmf_PDUSession_UpdateSMContext`; entry không chứa lời mô tả của file nguồn | R1-15a |
| R1-15d | C | Bộ đọc bảng NAS từ TS 24.301 và TS 24.501 | D.5.2 | `make content-build`: mọi message NAS của P1 có entry; mỗi chỗ lệch với pycrate có một dòng giải thích | R1-15a |
| R1-15e | C | Bộ đọc bảng cho GTPv2-C, PFCP và Diameter | D.5.5 | Như R1-15b, với các entry GTPv2-C và PFCP viết tay ở R0 | R1-15a |
| R1-15f | C | File ghi đè, cờ `reviewed`, báo cáo thay đổi; chuyển mười bốn entry viết tay sang bộ sinh | D.5.6 | `make content-build`: file ghi đè đổi presence bị từ chối; hai lần sinh cho cùng file từng byte; mọi message của Bảng Z3-3, Z3-5 và Z3-6 dùng ở P1 có entry | R1-15b, R1-15c, R1-15d, R1-15e |
| R1-15g | C | S8 ghép IE của spec với node của cây, ghi `spec_ie` | D.5.7 | `make test-golden` mức 2: mọi IE bắt buộc của message golden được ghép, hoặc có dòng giải thích trong bảng kiểm | R1-15f, R1-08c |
| R1-16a | C, O duyệt | Ba biến thể đầu, để đo công thật: `4g/4a` ngắn, `4g/1a` dài, `5g/4a` của 5GS | D.3, D.4, D.6.5 | `make content-build` không lỗi; `verification.yaml` có clause và phiên bản cho mọi bước; giờ công của soạn và của duyệt được ghi vào `STATUS.md` | R1-15f, R1-08c |
| R1-16b | C, O duyệt | `5g/1a`, `5g/1b` | D.4.2 | Hai lệnh kiểm của R1-16a; hai dòng "Đã duyệt" ở `COVERAGE.md` | R1-16a |
| R1-16c | C, O duyệt | `4g/2a`, `5g/2a` | D.3.3, D.4.3 | Như R1-16b | R1-16a |
| R1-16d | C, O duyệt | `4g/5a`, `5g/5a`, `4g/9a`, `5g/9a`, là bốn biến thể có signature ghép với bước giải phóng | D.3, D.4, Z.3 | Như R1-16b, với bốn dòng | R1-16a, R1-11a |
| R1-16e | C, O duyệt | `4g/6a`, `5g/6a` | D.3.7, D.4 | Như R1-16b | R1-16a, R1-08d |
| R1-16f | C, O duyệt | `4g/8a`, `5g/8a`, dùng lại luồng của 6a | D.3, D.4 | Như R1-16b; các bước dùng lại trỏ về 6a bằng `same_as` | R1-16e, R1-16d |
| R1-16g | C, O duyệt | `4g/7a`, `5g/7a`, `4g/10a`, `5g/10a` | D.3, D.4 | Như R1-16b, với bốn dòng; 7a không có signature và không có bước bind được với lõi | R1-16c |
| R1-16h | C, O duyệt | `4g/11a`, `5g/11a` | D.3, D.4 | Như R1-16b | R1-16b, R1-08d |
| R1-16i | C, O duyệt | Story, trạng thái và lời kể nối giữa các case cho hai thế hệ | D.2 | `make content-build`: trạng thái cuối của một case khớp trạng thái đầu của case kế, theo luật từ R1-01c | R1-01c, PD-03 |
| R1-17a | C | Lược đồ `labels.yaml`, `COVERAGE.md`, và lệnh `make accuracy` với công thức của Bảng G3-5; nhãn cho 3a | G.3.2, G.3.3 | `make accuracy` cho đúng số đã tính tay trên một bộ nhỏ có một lỗi gộp, một lỗi tách và một lỗi biến thể cài sẵn | R1-01a |
| R1-17b | C, O dán nhãn | Nhãn của case 1 đến 5; ít nhất ba trace được Owner dán nhãn mù, trước khi thấy kết quả của máy | G.3.3 | `make accuracy` nhận mọi file nhãn; file ghi ai dán, và có mù hay không | R1-17a, R1-16b, R1-16c, R1-16d |
| R1-17c | C, O dán nhãn | Nhãn của case 6 đến 11, cho các trace đang có | G.3.3 | Như R1-17b; mỗi biến thể P1 có nhãn hoặc có dòng "chờ trace" | R1-17a, R1-02e, R1-16f, R1-16g, R1-16h |
| R1-17d | C, O duyệt | Kết quả mong đợi mức 3 đến 6 của mọi golden, trên nhánh golden riêng | G.3.2 | `make test-golden` đạt sáu mức cho mọi trace của P1; pull request chỉ chạm `expected/` | R1-12b, R1-13d |

Theo Bảng 46, ba biến thể của R1-16a là phép thử công. Sau đợt đó, Owner có số thật về giờ duyệt cho một biến thể ngắn và một biến thể dài, rồi mới nhận bảy đợt kia. Phần nhãn mù của R1-17b phải do Owner dán trước khi thấy kết quả của máy, nếu không thì tỉ lệ đúng không có ý nghĩa.

### 13.11 Viewer và Studio

Nhóm này đưa bằng chứng tới người dùng. Bảng 47 có mười hai việc cho Viewer và bốn việc cho Studio. R1-18a và R1-19a không chờ trace, nên bắt đầu sớm được.

**Bảng 47 – Work package của Viewer và Studio**

| Mã | Người | Nội dung | Mục SAD | Phép kiểm chạy được | Chờ |
|---|---|---|---|---|---|
| R1-18a | C | Phím tắt, zoom, kéo, chọn bước; tải trước khi rê chuột hoặc chọn bằng phím | E.3.6, E.1.4 | `make e2e-viewer`: đi hết 3a và mở popup chỉ bằng bàn phím | R1-01a |
| R1-18b | C | Gập phase, gập nhóm lifeline, dải trước và sau của biến thể nhiều màn hình; ô tìm và phím dấu gạch chéo, ba bộ lọc, khung khi rê chuột | E.3.2, E.3.5, E.3.6 | `make web-check`: ảnh cấu trúc SVG của màn hình handover khi gập và khi mở đều khớp, không nhãn nào chồng nhau | R1-18a |
| R1-18c | C | Bộ chọn pack và dải outcome. Lớp sai lệch chuyển sang R2, cùng E17 | E.3.4 | `make e2e-viewer`: đổi pack thì mũi tên và popup đổi theo; deep link giữ pack đã chọn | R1-18b, R1-12c |
| R1-18d | C | So sánh 4G và 5GS | E.3.7 | `make web-check`: các bước có `counterpart` của 4a nằm cùng hàng; bước không có thì để trống | R1-18b, R1-16a |
| R1-18e | C | Xuất SVG và in; tiếp cận; ngân sách hiệu năng | E.1.4, E.1.5, E.3.8 | `make web-check` trượt khi JavaScript sau nén vượt 250 KB. `make e2e-viewer`: màn hình 60 bước dưới 500 ms; giá trị chứa mã HTML hiện như văn bản trong SVG xuất ra | R1-18c, R1-18d |
| R1-19a | C | Sửa lần mở popup đầu tiên: nạp thành phần popup ngay sau khi diagram hiện ra, để không đi qua dòng "đang tải" | E.1.4 | `make measure-popup`: phân vị 95 của lần đầu dưới 300 ms trên `4g/3a` và `5g/3a`, hiện là 344 và 341 ms; các lần sau không chậm hơn 50 ms | R1-01a |
| R1-19b | C | Câu lý do của No packet và Ciphered; chọn tab mở sẵn | E.4.6 | `make e2e-viewer`: mỗi mã lý do của Bảng E4-6 mở đúng câu và đúng tab | R1-19a, R1-12a |
| R1-19c | C | Bước có nhiều message; message bao ngoài | E.4.7 | `make e2e-viewer`: đi qua mọi message của cả hai bước, request và response, của một lời gọi SBI; từ NAS mở được S1AP hoặc NGAP bọc nó | R1-19a |
| R1-19d | C | Nhiều data source, so với byte gốc, dạng văn bản của body JSON | E.4.2, E.4.4 | `make e2e-viewer`: chọn một node thì đúng data source mở ra, và vùng byte sáng đúng chỗ, trên message ghép từ nhiều frame và message TLS | R1-19c, R1-07a |
| R1-19e | C | Giá trị và năm tình trạng ở tab Spec, ngôi sao, thông tin frame, chú thích, sao chép | E.4.5, E.4.8 | `make e2e-viewer`: bấm một IE ở tab Spec thì nhảy tới node ở tab Decoded; năm tình trạng của Bảng D5-7 đều có một ca | R1-19c, R1-15g |
| R1-20a | C | Bản đồ của hai thế hệ, vẽ từ topology và trạng thái; công tắc 4G và 5GS | E.2.1, E.2.2 | `make web-check`: ảnh cấu trúc của hai bản đồ khớp. `make e2e-viewer`: đổi thế hệ giữ nguyên case | R1-16i |
| R1-20b | C | Hoạt cảnh của story, bảng case và biến thể | E.2.3, E.2.4 | `make e2e-viewer`: từ Home mở được đủ 23 biến thể P1; story đi hết mười một case; tắt chuyển động thì vẫn đọc được | R1-20a, R1-16f, R1-16g, R1-16h |
| R1-21a | C | Worker chạy job S3 đến S6; endpoint giải mã, UE và instance | B.7.3, C.1.2 | `make e2e`: tải trace lab qua REST, tạo manifest, nhận danh sách instance giống lệnh `psim` | R1-03c, R1-11c |
| R1-21b | C | Worker chạy job S7 đến S9; endpoint binding, review và pack | B.7.3, C.8.5 | `make e2e`: từ một instance tới pack đã xuất bản qua REST; pack giống pack của CLI từng byte khi cùng người và thời điểm duyệt | R1-21a, R1-14b |
| R1-21c | C | Studio: tải trace, báo cáo Probe, sửa Topology Map | E.5.1 | `make e2e-studio` (mới): ngắt mạng giữa lúc tải rồi tải tiếp được; sửa tên một node tạo manifest mới | R1-21a, R1-03d, R1-05c |
| R1-21d | C | Studio: chọn UE và instance, xem binding, duyệt, xuất bản | E.5.3, E.5.6 | `make e2e-studio`: một trace lab đi từ tải lên tới xuất bản chỉ bằng giao diện, và audit có đủ sự kiện của Bảng E5-6 cho các bước đó | R1-21c, R1-21b |

Theo Bảng 47, R1-19a là đề xuất của báo cáo R0: popup mở lần đầu ở mức 344 ms (4G) và 341 ms (5GS), so với mức 300 ms. Nguyên nhân mới ở mức "có khả năng", nên phép kiểm là số đo, không phải cách sửa. Plan không gán cho step nào việc nối worker và REST cho S3 đến S9, nên R1-21a và R1-21b nhận việc này.

### 13.12 Kiểm và phát hành

Nhóm cuối đưa R1 ra production. Bảng 48 gồm các phép kiểm toàn hệ thống, gói phát hành, máy thật, trace thật và báo cáo.

**Bảng 48 – Work package của phần kiểm và phát hành**

| Mã | Người | Nội dung | Mục SAD | Phép kiểm chạy được | Chờ |
|---|---|---|---|---|---|
| R1-22a | C | Phép thử bất biến của Bảng G3-2 cho phạm vi R1; pipeline `nightly` | G.3.1, G.3.2 | `make test-golden` có một phép thử mang tên từng dòng của Bảng G3-2, trừ hai dòng của MCP; pipeline `nightly` xanh hai đêm liền | R1-17d, R1-14b, R1-09e, R1-03e, R1-05b, R1-08e |
| R1-22b | C | Đầu cuối cho Viewer trên trình duyệt đích, có kiểm tiếp cận | G.3.5 | `make e2e-viewer` đạt trên Chromium và Firefox với đủ 23 biến thể; công cụ kiểm tiếp cận không báo lỗi nặng nào | R1-20b, R1-18e, R1-19b, R1-19d, R1-19e, R1-17d, PD-13 |
| R1-22c | C | Đầu cuối cho Studio trong CI; đo lại QR-02 với đủ adapter | G.3.5, C.4.6 | `make e2e-studio` đạt trong CI; `make measure ARGS="index <trace 1 GB>"` vẫn dưới 600 giây | R1-21d, R1-22a |
| R1-23a | C | Gói phát hành theo bố cục của Mục 7.2; SBOM của gói hệ thống; licence; tuỳ chọn Keycloak | G.2.6, B.6.4 | `make bundle RELEASE=<bản thử>`: mọi file trong `manifest.json` khớp mã băm; SBOM có gói hệ thống của từng image; `make test-staging` đạt với gói này | R1-01a |
| R1-23b | O, C giúp | Máy staging thật: cài gói, và chốt cách cập nhật máy này vì GitHub Actions không tới được nó | G.2.1 | `make e2e` và `make measure-popup` với `PSIM_E2E_URL` trỏ tới máy staging đều đạt | R1-23a, R1-03d, R1-04b, OW-07 |
| R1-23c | O, C giúp | Cài `prod` lần đầu, theo mười hai bước của Hình 11 | G.2.2, G.2.4 | Phép thử khói đạt; `psim backup` có biên bản đầu tiên; `psim restore` lên một máy trống đạt | R1-23b, R1-14b, OW-02 |
| R1-24a | T | Nhận trace thật đầu tiên. Cho phép `trace_class` là `real` trên `prod` | C.9, G.1.2 | Lệnh quét của R1-13c trên pack từ trace thật không thấy định danh; `psim backup` đã đạt trong 24 giờ trước đó | R1-23c, R1-13d, R1-13e, R1-05b, OW-01, OW-04 |
| R1-24b | T | Số đo 4 của Bảng 33, và đo lại Bảng 5 của TST-PSIM-004 trên trace thật | C.4.6 | `make measure` trên `prod` cho tỉ lệ frame nhiều PDU; chỉ các con số rời máy | R1-24a |
| R1-25a | C | Báo cáo nghiệm thu R1: tiêu chí của Bảng G3-8, số đo của Bảng G3-5, danh sách "chờ trace" | G.3.3, G.3.6 | `make measure-popup` trên mạng của Owner cho phân vị 95 dưới 300 ms; mỗi tiêu chí trong báo cáo có lệnh và đầu ra | R1-22b, R1-22c, R1-23c, R1-12d |
| R1-25b | C | Work package của R2; bản `0.2.0-rc.1` | G.4.2 | Phép thử của R1-01a đạt với bảng của R2; `make test-staging` đạt với gói build từ tag | R1-25a |

Theo Bảng 48, R1-23b và R1-23c cần máy của Owner, và R1-24 cần đường pháp lý cho trace thật. Báo cáo R1-25a không chờ R1-24, để một vấn đề pháp lý không chặn việc nghiệm thu trên trace lab. Số đo 4 của Bảng 33 vẫn mở cho tới R1-24b.

#### Bốn lệnh mới

Một số phép kiểm dùng lệnh chưa có. Bảng 49 nêu lệnh nào, ai tạo và ai dùng. Cách đọc: phép kiểm của một dòng chỉ chạy được sau khi work package ở cột "Tạo ở" xong.

**Bảng 49 – Lệnh mới mà các phép kiểm cần**

| Lệnh | Tạo ở | Dùng ở | Việc của lệnh |
|---|---|---|---|
| `make accuracy` | R1-17a | R1-10d, R1-11d, R1-12b, R1-17b, R1-17c | So kết quả với nhãn, theo công thức của Bảng G3-5 |
| `make test-restore` | R1-04b | R1-04b, R1-23c | Phục hồi lên một máy giả lập trống |
| `make portable` | R1-12d | R1-12d | Tạo gói mang đi và mở nó khi không có mạng |
| `make e2e-studio` | R1-21c | R1-21c, R1-21d, R1-22c | Playwright cho Studio |

Theo Bảng 49, không phép kiểm nào dùng một lệnh trước khi lệnh đó được tạo. Mọi lệnh khác trong tám bảng đã có trong `Makefile`.

Tóm lại, bốn nhóm này đưa bằng chứng tới người dùng và tới production. Các quyết định về chúng nằm ở Bảng 40.

---

*Hết phần này. Owner đã duyệt nội dung ngày 2026-12-29.*

---

*Hết part 13 of 13.*
