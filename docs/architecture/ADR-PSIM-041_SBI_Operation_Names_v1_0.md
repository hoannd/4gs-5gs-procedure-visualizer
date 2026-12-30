# ADR-PSIM-041 Tên service operation và notification của SBI

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-041 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-30 |
| Work package | R1-08c (`PSIM-102`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả bảy điểm ngày 2026-12-30 |
| Bản vá của SAD | Văn bản ở Bảng 6; gom vào một bản vá chung, không sửa SAD ở pull request này |
| Nguồn | SAD-PSIM-001 bản 1.20, mục C.5.3, C.5.4, C.6 và Z.3; ADR-PSIM-028; ADR-PSIM-035; các clause ở Bảng 5 |

## 1. Bối cảnh

Trace 5GS chỉ có method và path của một request SBI. Scenario thì gọi message bằng tên service operation. Mục C.5.4 của SAD nêu cách nối hai thứ đó: một bảng tra, và hai cách nhận ra notification. R1-08c làm bảng này và hai cách này. Khi làm, có bảy điểm mà SAD để ngỏ hoặc nói khác. Tài liệu này ghi bảy điểm đó. Owner đã duyệt cả bảy điểm ngày 2026-12-30.

Cách tìm ra: tôi chạy S1 tới S4 trên mười trace 5GS của `test/golden/`, liệt kê mọi request chưa có tên, rồi so bảng với file OpenAPI của kho spec. Mọi con số dưới đây đến từ `make spec-generate`, `make test-golden` và `make measure` ngày 2026-12-30.

Hình 1 vẽ đường đi của một request SBI. Cách đọc: đi từ trên xuống; mã S là điểm ở Bảng 1.

```mermaid
flowchart TB
    REQ["Request SBI trong S4"] --> HDR{"Header nêu tên notification? - S-3"}
    HDR -->|"Có"| NAMED["Message có tên"]
    HDR -->|"Không"| TAB{"Method và path khớp bảng? - S-1"}
    TAB -->|"Có"| NAMED
    TAB -->|"Không"| WAIT["Chờ tới cuối trace"]
    WAIT --> ADDR{"Đúng một loại notification có địa chỉ này? - S-4"}
    ADDR -->|"Có"| NAMED
    ADDR -->|"Không"| UNK["sbi.unknown, giữ method, path và địa chỉ"]
    NAMED --> RSP["Response nhận tên của request"]
```

**Hình 1 - Cách một request SBI nhận tên**

Theo Hình 1, một tên luôn đến từ một căn cứ có trong trace. Khi không có căn cứ, hoặc có hai căn cứ khác nhau, message giữ tên `sbi.unknown`.

## 2. Quyết định

Bảng 1 nêu bảy điểm. Cách đọc: cột "Mã đang làm" là điều đã duyệt; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Bảy điểm đã duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| S-1 | Kiểm tra báo lỗi khi một path trong OpenAPI chưa có tên | Mỗi path có tên, hoặc nằm trong danh sách "không đặt tên" kèm lý do. Không có cả hai thì `make spec-generate` dừng | Dễ |
| S-2 | Tên theo cách gọi của TS 23.502; Content Author gán | Mỗi tên phải có trong lời của TS 23.502. Riêng service quản lý của NRF được lấy thêm tiêu đề clause của TS 29.510 | Dễ |
| S-3 | Header `3gpp-Sbi-Callback` cho tên, khi có | Header được đọc trước bảng. Nó khớp tên operation hoặc tên callback trong OpenAPI, không phân biệt chữ hoa và chữ thường | Dễ |
| S-4 | Request trước đó cho địa chỉ | Địa chỉ có hiệu lực trên cả trace, kể cả ở kết nối khác. Một địa chỉ thuộc hai loại notification thì không cho tên nào | Trung bình |
| S-5 | C.6: địa chỉ callback nối notification với đăng ký | Địa chỉ là định danh loại `callback_uri`, có `role` là tên notification. Địa chỉ của NRF không là định danh, vì nó thuộc về một node chứ không thuộc về UE | Trung bình |
| S-6 | Không nói khi lõi mạng dùng path khác spec | Thêm một dòng cho path đó, và ghi lý do ở `differences/openapi.yaml` | Dễ |
| S-7 | C.5.3: phần NGAP trong thân SBI có tên chung | `msg_type` không đổi. `msg_name` lấy từ phần JSON, ví dụ `PDU_RES_SETUP_REQ` cho PDU Session Resource Setup Request Transfer. Có hai mã trong một thân thì giữ tên chung | Dễ |

Theo Bảng 1, ba điểm đáng đọc kỹ là S-1, S-4 và S-5.

**S-1.** Mười hai file OpenAPI của catalog có 397 operation. Bảng tra đặt tên cho 59, là những operation mà mười một case và trace lab cần. 338 operation còn lại không có tên, và mỗi nhóm có một lý do. UDR chiếm 226 trong số đó, nên file của UDR chỉ có một lý do chung cho phần còn lại. Đặt tên cho tất cả sẽ thêm hàng trăm Spec Entry mà không scenario nào dùng.

**S-4.** Notification và request cho địa chỉ có thể ở hai kết nối, và R1-09c đọc các kết nối ở nhiều tiến trình. Vì vậy bước này chạy sau khi S4 có mọi message. Nó cũng dùng địa chỉ mà trace cho sau notification, vì thứ tự đọc không phải là thứ tự thời gian. Rủi ro là một địa chỉ đổi chủ trong một trace; khi đó message giữ `sbi.unknown`.

**S-5.** Định danh này để R1-10c nối notification với UE. Với Open5GS, địa chỉ có SUPI ở bên trong. Bảng ở mục C.9.2 của SAD đã xếp địa chỉ callback vào loại "URI có định danh", nên việc che dữ liệu phải thay phần SUPI đó. Địa chỉ của NRF không được lưu, nên notification của NRF chỉ có tên khi có header. Trace lab luôn có header này.

## 3. Kết quả đã đo

Bảng 2 so tên message trước và sau thay đổi trên trace golden. Cách đọc: "Trước" là nhánh main ở commit `5594528`.

**Bảng 2 - Tên message SBI trước và sau**

| Số đo | Trước | Sau |
|---|---|---|
| Dạng request không có tên trong mười trace 5GS | 6 | 0 |
| Dòng trong bảng tra | 43 | 60 |
| Loại notification có luật | 0 | 7 |
| Spec Entry sinh ra | 312 | 332 |
| Trace golden mà phép thử bỏ qua tên SBI | 6 | 0 |

Theo Bảng 2, mọi request SBI của trace 5GS đã có tên operation. Sáu dạng request đó là các bước khi UE rời mạng: xoá binding ở BSF, xoá và cập nhật đăng ký ở UDR, và xoá kết quả xác thực ở AUSF, UDM và UDR.

Bảng 3 nêu các phép kiểm. Cách đọc: cột cuối là nơi chạy lại được.

**Bảng 3 - Phép kiểm của R1-08c**

| Phép kiểm | Kết quả | Chạy lại |
|---|---|---|
| Mọi request SBI của trace golden 5GS có tên | Đạt | `make test-golden`, phép thử "type and ends are known" |
| Mọi message SBI của checklist khớp tên | Đạt | `make test-golden`, phép thử checklist |
| Mỗi dòng của `sbi.yaml` có trong OpenAPI, mỗi path có tên hoặc lý do | Đạt | `make spec-generate` báo `332 entries, 0 changes` |
| Bỏ header thì địa chỉ cho cùng tên, trên trace lab thật | Đạt | `it_http2_gaps.py` |
| Thời gian S4 với trace 20 MB, hai lần đo xen kẽ | 9,31 giây; main 9,14 giây | `make measure ARGS="index <trace>"` |

Theo Bảng 3, các phép kiểm đạt, và S4 chậm thêm khoảng 2%. `make test-golden` còn mười hai chỗ khác với `expected/`. Bảng 4 nêu nguyên nhân của chúng.

**Bảng 4 - Khác biệt với `expected/` của trace golden**

| Khác biệt | Mức | Lý do |
|---|---|---|
| `sbi.unknown` thành tên operation; `method` và `path` ra khỏi `attrs` | 1 | S-1; đây là việc của R1-08c |
| Thêm định danh ở các request vừa có tên | 1 | Path nay cho SUPI, PDU session và mã xác thực |
| Thêm định danh `callback_uri` ở request đăng ký | 1 | S-5 |
| `api_version` không còn ở notification của NRF | 1 | S-3; path của notification là do bên nhận chọn, nên nó không có phiên bản của API |
| Tên của phần NGAP trong thân SBI | 2 | S-7 |
| `manifest_id` và `instance_id` của hai pack 3a | 4 đến 6 | Nội dung của `content/adapters/` đổi |

Theo Bảng 4, không có message nào mất, thêm, hoặc đổi từ một tên đúng sang tên khác. Owner cho cập nhật `expected/` ngày 2026-12-30, ở một pull request riêng.

## 4. Căn cứ

Tôi đã mở từng clause ở Bảng 5 trong kho spec hoặc từ `www.3gpp.org`. Cách đọc: cột cuối là điểm dùng clause đó.

**Bảng 5 - Clause đã đọc**

| Spec | Clause | Dùng cho |
|---|---|---|
| TS 23.502 V19.10.0 | 5.2.7.2.7, 5.2.12.2, 5.2.13.2 | S-2: tên của NRF, UDR và BSF |
| TS 29.500 V19.7.1 | 5.2.3.2.3 và phụ lục B | S-3: giá trị của header |
| TS 29.502 V19.8.0 | 6.1.6.3.12 | S-7: mã của phần N2 |
| TS 29.503 V19.7.0 | 5.4.2.3.3, 5.3.2.6.5 | S-6: xoá kết quả xác thực; cập nhật đăng ký |
| TS 29.507 và TS 29.512 | 4.2.3 và 4.2.4 | S-3: UpdateNotify gồm cả cập nhật và kết thúc |
| TS 29.509 V19.6.0 | 5.2.2.2.5, 5.2.2.2.6 | S-1: xoá kết quả thuộc về Authenticate |
| TS 29.510 V19.8.0 | 5.2.2.5.6, 5.2.2.8, 5.2.2.9 | S-2: hai operation mà TS 23.502 không nêu |
| TS 29.518 V19.8.0 | 5.2.2.3.2, 6.1.6.3.17 | S-3, S-7 |

Theo Bảng 5, TS 29.500 và TS 29.510 là hai spec mới của kho. Bước so tên chỉ xét chữ: nó biết một tên có trong spec, chứ không biết tên đó đúng với path. Vì vậy một người vẫn cần đọc bảng.

## 5. Văn bản cần vá trong SAD

Pull request này không sửa SAD. Bảng 6 ghi văn bản để người làm bản vá chép vào. Cách đọc: cột "Chỗ" chỉ mục có trong bản 1.20.

**Bảng 6 - Văn bản cần vá trong SAD**

| Mã | Chỗ | Cách đổi | Văn bản mới |
|---|---|---|---|
| S-1 | C.5.4, đoạn dưới Bảng C5-5 | Thay hai câu cuối | `make spec-generate` so mỗi dòng với file OpenAPI của Release 19. |
| S-1 | C.5.4, đoạn "Sinh bảng", câu cuối | Thay | Mỗi path trong OpenAPI có tên, hoặc có lý do vì sao không đặt tên, ở `content/spec-catalog/generators/openapi.yaml`. Không có cả hai thì lệnh dừng. |
| S-2 | C.5.4, đoạn "Sinh bảng" | Thêm vào cuối | Mỗi tên phải có trong TS 23.502, hoặc là tiêu đề một clause của spec giai đoạn 3 mà file đó nêu. |
| S-3, S-4 | C.5.4, điểm "Callback và notification" | Thêm vào cuối | Header được đọc trước bảng tra. Địa chỉ có hiệu lực trên cả trace. Địa chỉ thuộc hai loại notification thì message giữ `sbi.unknown`. |
| S-5 | C.6, dòng "Địa chỉ callback" | Thêm vào cột "Lấy từ" | Loại định danh là `callback_uri`; `role` là tên notification. Địa chỉ của một node thì không lưu. |
| S-6 | C.5.4, "Ba trường hợp khó" | Thêm một điểm | **Path khác spec.** Một lõi mạng có thể bỏ một phần của path. Bảng có thêm một dòng cho path đó, và `differences/openapi.yaml` ghi lý do. |
| S-7 | C.5.3, đoạn "NGAP trong thân SBI" | Thêm vào cuối | `msg_name` lấy từ mã của phần JSON quanh nó, qua `nested.elements` của adapter SBI. |
| S-3, S-7 | Z.2, lược đồ Protocol Adapter | Thêm | `message.notifications` và `nested[].elements`, theo `schemas/protocol-adapter-1.json` |

Theo Bảng 6, bản vá chạm ba part C05, C06 và Z02. Khi Z02 có văn bản này, phần bù trong `test_json_schemas.py` phải được bỏ.

## 6. Phương án khác

Bảng 7 nêu phương án khác của các điểm có lựa chọn thật.

**Bảng 7 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| S-1 | Đặt tên cho cả 397 operation | Phần lớn thuộc UDR và không scenario nào dùng; catalog lớn thêm nhiều |
| S-4 | Chỉ dùng địa chỉ trong cùng một kết nối | Notification thường đi ở kết nối khác, theo chiều ngược |
| S-5 | Lưu cả địa chỉ của NRF | Mọi UE sẽ nối với nhau qua địa chỉ của một node |
| S-7 | Đọc tên của phần NGAP từ field của tshark | Cần thêm 37 field cho mỗi lần đọc; phần JSON đã có mã |

Theo Bảng 7, phương án của S-1 có thể dùng từng phần về sau: thêm một dòng vào bảng là đủ.

## 7. Phần chưa làm

Ba phần sau không nằm trong phép kiểm của R1-08c:

- **Dùng `callback_uri` để nối UE.** Việc này thuộc R1-10c.
- **Notification của UE trong trace lab.** Trace lab chỉ có notification của NRF. Sáu loại còn lại được thử bằng message giả, và cần một trace lab khi có, ví dụ 5g/2d.
- **Path có tiền tố.** Bảng tra đã xử lý tiền tố; địa chỉ callback thì so nguyên văn, nên một proxy đổi địa chỉ sẽ làm message giữ `sbi.unknown`.
