# ADR-PSIM-028 Sinh Spec Entry từ file của 3GPP

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-028 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-29 |
| Work package | R1-15b (`PSIM-130`), R1-15c (`PSIM-131`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả mười lăm điểm ngày 2026-12-29 |
| Bản vá của SAD | Văn bản ở Bảng 5 và Bảng 8; gom vào một bản vá chung, không sửa SAD ở pull request này |
| Nguồn | SAD-PSIM-001 bản 1.18, chương D.5; IMP-PSIM-001 bản 1.4, Bảng 46 |

## 1. Bối cảnh

Chương D.5 của SAD mô tả bốn bộ sinh cho Message Spec Catalog. R1-15b viết khung chung và bộ sinh đầu tiên, cho các giao thức ASN.1. Khi viết, có chín điểm mà SAD để ngỏ, hoặc nói khác với luật đang có trong repo. Tài liệu này ghi chín điểm đó.

R1-15c viết bộ sinh thứ hai, cho OpenAPI, và thêm sáu điểm. Chúng nằm ở mục 7, vì chúng chỉ chạm giao thức SBI. Owner đã duyệt cả mười lăm điểm ngày 2026-12-29. Mục 1 đến mục 6 nói về khung chung và ASN.1.

Cách tìm ra: tôi viết mã theo chữ của SAD, chạy nó trên file thật của 3GPP, rồi ghi lại mỗi chỗ phải chọn. Mọi con số dưới đây là kết quả của `make spec-generate` và `make content-build` ngày 2026-12-29.

Hình 1 vẽ đường đi từ file của 3GPP tới catalog. Cách đọc: đi từ trên xuống; nửa trên chạy trên máy có kho spec, nửa dưới chạy ở mọi máy và ở CI; mã G là điểm ở Bảng 1.

```mermaid
flowchart TB
    SPEC["Kho spec, ngoài repo"] --> GEN["make spec-generate - G-3"]
    LIST["Danh sách message trong content - G-2"] --> GEN
    GEN --> CMP{"Mọi chỗ lệch với pycrate có lý do?"}
    CMP -->|"Không"| STOP["Dừng, in chỗ lệch - G-4"]
    CMP -->|"Có"| FILES["Entry trong Git, thư mục generated - G-1"]
    FILES --> BUILD["psim spec build, ở mọi máy và CI"]
    HAND["Entry viết tay, thư mục entries"] --> BUILD
    BUILD --> SAME{"Entry viết tay khớp entry sinh ra?"}
    SAME -->|"Không"| ERR["Báo lỗi, có file và số dòng - G-9"]
    SAME -->|"Có"| OUT["publish/spec"]
```

**Hình 1 - Từ file của 3GPP tới catalog**

Hình 1 cho thấy pipeline có hai lệnh, không phải một. Lý do là CI không có file của 3GPP, nên CI chỉ kiểm và xuất bản kết quả đã có trong Git.

## 2. Quyết định

Bảng 1 nêu chín điểm. Cách đọc: cột "Mã đang làm" là quyết định đã duyệt; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Chín điểm đã duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| G-1 | Bảng D5-5: `psim spec build` chạy cả bảy bước. D.5.8: file của 3GPP không vào Git | `make spec-generate` làm bước 1 đến 3 và ghi vào `content/spec-catalog/generated/`, có trong Git. `psim spec build` làm phần còn lại | Dễ |
| G-2 | Không nói danh sách message nằm ở đâu | Một file cho mỗi bộ sinh, ở `content/spec-catalog/generators/`. Mã không chứa tên giao thức | Dễ |
| G-3 | B.6.4 cho dùng pycrate như thư viện. Bảng B4-3 và luật import thì chỉ cho `tools/nas-decipher` dùng | Chỉ `tools/spec-catalog` và `tools/nas-decipher` dùng pycrate. Nó là gói của nhóm dev, nên không vào image của sản phẩm. Năm gói `psim_*` vẫn bị cấm | Dễ |
| G-4 | Bước 3 ghi một báo cáo chỗ lệch. Không nói khi nào thì dừng | Mỗi chỗ lệch có một dòng ở `content/spec-catalog/differences/`, nằm dưới một lý do. Chỗ lệch thiếu lý do, và lý do không còn chỗ lệch, đều làm lệnh dừng | Dễ |
| G-5 | D.5.1 đòi clause của message và của IE. Module ASN.1 không có clause | Lấy clause, tên dễ đọc và chiều gửi từ heading của file Word cùng phiên bản. Tên phải khớp duy nhất; không khớp thì để trống, không đoán | Dễ |
| G-6 | D.5.3: mở ba tầng dưới mỗi IE. Kiểu lặp lại được ghi một lần rồi tham chiếu | Mở ba tầng. Kiểu lặp lại được mở tại chỗ, vì cả 115 file chỉ nặng 0,7 MB. Tầng sâu hơn chỉ có tên kiểu | Dễ |
| G-7 | Không nói về phần mở rộng, chỗ dự phòng và message nằm trong OCTET STRING | IE trong phần mở rộng là con của `iE-Extensions`. Phần mở rộng rỗng và chỗ `spare` được bỏ. Khi module ghi nội dung của một OCTET STRING, `attrs.contains` mang tên kiểu đó và các con được mở | Dễ |
| G-8 | Presence lấy từ module. Không nói về CHOICE | Mỗi nhánh của CHOICE có presence `C`, kèm `condition` nêu tên của CHOICE, như entry viết tay ở R0 | Dễ |
| G-9 | D.5.6: file ghi đè không sửa cấu trúc. Trong R0, entry viết tay là entry duy nhất | Tới R1-15f, entry viết tay được xuất bản khi hai bên cùng khoá, nhưng build báo lỗi nếu nó khác entry sinh ra về mã, presence hoặc kiểu | Hết hiệu lực ở R1-15f |

Theo Bảng 1, điểm đáng đọc kỹ nhất là G-1 và G-3. G-1 đưa kết quả biến đổi từ file của 3GPP vào Git của một repo private; điều này hợp với phương án A của Bảng D5-8, và entry viết tay ở R0 đã làm như vậy. G-3 thêm một chỗ được dùng pycrate, một thư viện LGPL, nhưng không đổi gì trong sản phẩm được phân phối.

Trường `generated.at` cũng cần một quy ước. Nó là ngày tải của file nguồn trong `sources.yaml`, không phải giờ chạy. Nhờ vậy hai lần sinh cho cùng file từng byte, như R1-15f đòi.

## 3. Kết quả đã đo

Bảng 2 đếm các entry đã sinh. Cách đọc: "IE ở mức đầu" là IE nằm trực tiếp trong message; "Có clause" là số IE ở mức đầu mà heading khớp được; cột cuối đếm cả các tầng con.

**Bảng 2 - Entry sinh từ sáu module ASN.1**

| Nguồn | Message | IE ở mức đầu | Có clause | Mọi mức |
|---|---|---|---|---|
| TS 36.413, S1AP | 35 | 362 | 308 | 1.188 |
| TS 36.423, X2AP | 6 | 62 | 24 | 285 |
| TS 38.413, NGAP | 44 | 459 | 352 | 2.367 |
| TS 38.423, XnAP | 9 | 123 | 88 | 711 |
| TS 36.331, RRC của LTE | 9 | 19 | 7 | 77 |
| TS 38.331, RRC của NR | 12 | 23 | 9 | 363 |
| Tổng | 115 | 1.048 | 788 | 4.991 |

Theo Bảng 2, mọi message đều có clause, và ba phần tư IE ở mức đầu có clause. Phần còn lại, và vài tên chưa dễ đọc, là việc của file ghi đè ở R1-15f. Bốn message của X2AP và XnAP không có chiều gửi, vì spec ghi nhiều chiều cho chúng.

Bảng 3 nêu kết quả của phép so với pycrate 0.8.1. Cách đọc: mỗi dòng là một lý do trong file `differences/asn1.yaml`.

**Bảng 3 - Chỗ lệch với pycrate**

| Lý do | Số chỗ | Cách kiểm |
|---|---|---|
| IE mới hơn bản module của pycrate | 95 | Mã của IE không có trong hằng số của pycrate |
| IE có mã từ trước, và chỉ bản mới đưa nó vào message này | 2 | `GUAMI` và `GUAMIType` của Initial UE Message ở NGAP |
| Field RRC do Release 19 thêm | 28 | Tên có đuôi `-r19` hoặc `-v19xx` |
| Khác về presence, kiểu hoặc mã | 0 | So từng IE có ở cả hai bên |

Theo Bảng 3, mọi chỗ lệch là IE mà pycrate chưa có. Không IE nào có ở cả hai bên mà khác nhau, nên bộ sinh đọc module đúng.

Phép so với tám entry viết tay ở R0 tìm ra một chỗ sai của bản viết tay. `ngap.UEContextReleaseComplete` đặt PDU Session Resource Release Response Transfer ngay dưới PDU Session Resource Item. Trong module của TS 38.413 V19.4.0, IE này nằm trong phần mở rộng của item, với mã 145. Entry viết tay đã được sửa. Bảy entry còn lại khớp.

## 4. Phương án khác

Bảng 4 nêu phương án khác của các điểm có lựa chọn thật.

**Bảng 4 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| G-1 | CI tải file của 3GPP và sinh lại mỗi lần | CI phụ thuộc trang của 3GPP; người review không thấy catalog đổi thế nào |
| G-3 | Tự viết trình biên dịch ASN.1 | Nhiều mã hơn, và chính D.5.3 chọn trình biên dịch của pycrate |
| G-4 | Một lý do chung cho cả nhóm, không liệt kê từng chỗ | Một chỗ lệch mới sẽ lọt qua dưới lý do cũ |
| G-5 | Viết clause bằng tay | 788 clause ở mức đầu phải tra tay |
| G-6 | Ghi kiểu dùng chung ở file riêng | Cần thêm lược đồ và mã ở web, để bớt chưa tới 1 MB |

Theo Bảng 4, G-6 là điểm có thể cần xem lại. Nếu tab Spec phải mở tầng sâu hơn khi người xem bấm, một file kiểu dùng chung sẽ có ích hơn.

## 5. Phần chưa làm

Các phần sau thuộc work package khác, và khung đã chừa chỗ cho chúng:

- **R1-15d và R1-15e:** hai bộ sinh còn lại, dùng cùng lệnh và cùng phép so.
- **R1-15f:** file ghi đè, cờ `reviewed`, báo cáo thay đổi, và chuyển entry viết tay sang file ghi đè. Con trỏ từ một container tới entry của giao thức bên trong cũng nằm ở đó, khi module không ghi kiểu.
- **R1-15g:** `field_hints`. Bộ sinh không ghi tên field của tshark, vì tên đó phải được kiểm trên bản Wireshark đã pin.

## 6. Văn bản cần vá trong SAD

Pull request này không sửa SAD. Bảng 5 ghi đủ văn bản để người làm bản vá chép vào. Cách đọc: cột "Chỗ" chỉ mục hiện có trong bản 1.18.

**Bảng 5 - Văn bản cần vá trong SAD**

| Mã | Chỗ | Cách đổi | Văn bản mới |
|---|---|---|---|
| G-1 | D.5.6, sau đoạn "Theo Bảng D5-5, bước 5 nối catalog" | Thêm một đoạn | Bước 1 đến bước 3 cần file của 3GPP, nên chúng chạy bằng `make spec-generate` trên máy có kho spec. Kết quả nằm trong Git, ở `content/spec-catalog/generated/`. `psim spec build` làm các bước còn lại, nên CI không cần file của 3GPP. |
| G-2 | D.5.6, quy tắc "File khai nguồn là dữ liệu" | Thêm vào cuối | Danh sách message của mỗi bộ sinh cũng là dữ liệu, ở `content/spec-catalog/generators/`. |
| G-3 | Bảng B4-3 | Thêm một dòng | `tools/spec-catalog`: được import `psim_core`, `psim_adapters` và pycrate; không được import CryptoMobile và `tools/nas-decipher`. |
| G-3 | B.6.4, quy tắc "pycrate" | Thêm hai câu | Chỉ `tools/nas-decipher` và `tools/spec-catalog` dùng pycrate. Các gói của sản phẩm không import nó. |
| G-3 | Hình B6-2, khối LG | Thay nhãn | psycopg dùng như thư viện - LGPL |
| G-4 | D.5.6, sau ba quy tắc của pipeline | Thêm một quy tắc | **Chỗ lệch phải có lý do.** Mỗi chỗ lệch với pycrate có một dòng ở `content/spec-catalog/differences/`. Lệnh sinh dừng khi một chỗ lệch thiếu lý do, hoặc khi một lý do không còn chỗ lệch. |
| G-5 | D.5.3, ba điểm cần quyết định | Thêm một điểm | **Clause.** Module không có số clause. Bộ sinh lấy clause, tên dễ đọc và chiều gửi từ heading của file Word cùng phiên bản. Khi không có đúng một heading khớp, trường đó để trống. |
| G-6 | D.5.3, điểm "Độ sâu", câu cuối | Thay | Kiểu lặp lại được mở ở mỗi nơi dùng nó. |
| G-7 | D.5.3, sau điểm "Transparent container" | Thêm một điểm | **Phần mở rộng.** IE trong phần mở rộng là con của `iE-Extensions`. Phần mở rộng rỗng và chỗ dự phòng được bỏ. Khi module ghi nội dung của một OCTET STRING, `attrs.contains` mang tên kiểu của nội dung. |
| G-8 | D.5.3, sau điểm trên | Thêm một điểm | **CHOICE.** Mỗi nhánh có presence `C`, và `condition` nêu tên của CHOICE. |
| G-9 | D.5.6, đoạn "Trong R0 chưa có bộ sinh" | Thêm vào cuối | Khi một message có cả entry viết tay và entry sinh ra, build báo lỗi nếu hai bên khác nhau về mã, presence hoặc kiểu. |

Theo Bảng 5, bản vá chạm ba part: B04, B06 và D05. Lược đồ ở Z.2.6 không đổi, vì `attrs` đã nhận trường thêm. Lược đồ của hai loại file mới nằm ở `schemas/spec-generation-1.json`; Z.2.12 cần thêm một dòng trỏ tới nó.

## 7. Bộ sinh cho OpenAPI

Mục này nói về R1-15c. Nó cần một mục riêng vì nguồn của SBI khác ASN.1 ở hai chỗ: file OpenAPI không có tên service operation, và nó chỉ nói một thuộc tính có bắt buộc hay không.

Hình 2 vẽ cách một tên trong bảng operation thành entry. Cách đọc: đi từ trên xuống; bên trái là phần do Content Author viết, bên phải là file của 3GPP.

```mermaid
flowchart TB
    TABLE["Bảng operation trong content/adapters/sbi.yaml"] --> FIND{"File OpenAPI có method và path này?"}
    API["12 file OpenAPI của service"] --> FIND
    FIND -->|"Có"| MANY{"Tên này có nhiều path?"}
    FIND -->|"Không, là notification"| CALL["Lấy từ callback - G-11"]
    FIND -->|"Không"| STOP["Dừng, in path"]
    CALL --> TREE
    MANY -->|"Một"| TREE["Cây thuộc tính của request và response"]
    MANY -->|"Nhiều"| BRANCH["Mỗi path là một nhánh - G-12"]
    BRANCH --> TREE
    TREE --> ENTRY["Hai entry cho mỗi tên"]
```

**Hình 2 - Từ bảng operation tới entry của SBI**

Hình 2 cho thấy tên chỉ được gán ở một chỗ, là bảng operation. R1-08c dùng cùng bảng và cùng module đọc file, `tools/spec-catalog/openapi_files.py`.

Bảng 6 nêu sáu điểm. Cách đọc như Bảng 1.

**Bảng 6 - Sáu điểm đã duyệt của bộ sinh OpenAPI**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| G-10 | D.5.4: presence lấy từ danh sách `required`. Entry viết tay của R0 thì phân biệt C và O | Có trong `required` là `M`, còn lại là `O`. Một thuộc tính chỉ bắt buộc ở một dạng của object là `C`. Khi entry viết tay ghi `C` và entry sinh ra ghi `O`, build không báo lỗi; mọi cặp khác vẫn là lỗi | Dễ |
| G-11 | D.5.4 không nói về notification | Entry của notification lấy từ `callbacks` của operation đã nhận địa chỉ. Danh sách ở `generators/openapi.yaml`, hiện có hai | Dễ |
| G-12 | Một khoá cho một operation. Không nói khi một tên có nhiều path | Vẫn một khoá, đúng với `msg_type` của trace. Mỗi path là một nhánh có presence `C`. Các nhánh của `oneOf`, `anyOf` cũng ở dạng này. `attrs.branch` cho biết đó là nhánh, không phải một tầng của JSON | Trung bình: tab Spec và S8 dựa vào nó |
| G-13 | Một IE cho mỗi phần của multipart | Thuộc tính của phần JSON nằm ngay ở mức đầu, như entry viết tay. Mỗi phần nhị phân là một IE, `attrs.contains` trỏ tới giao thức bên trong. Tham số của path và query, và header của response, là IE có `attrs.in` | Dễ |
| G-14 | Mở ba tầng | Ba tầng, trừ hai service của NRF chỉ mở một tầng. Hồ sơ của network function rất lớn: mở ba tầng thì riêng NRF nặng 2 MB | Dễ, một số trong `generators/openapi.yaml` |
| G-15 | Response lỗi dùng chung một entry, không nêu khoá | Khoá là `sbi.ProblemDetails` | Dễ |

Theo Bảng 6, hai điểm đáng đọc kỹ là G-10 và G-12. Với G-10, tab Spec của SBI sẽ hiện `O` ở nơi spec ghi `C`, trừ hai entry viết tay. Bảng D5-7 xử lý hai giá trị này như nhau, nên cách ghép không đổi. Với G-12, R1-15g phải bỏ qua các IE có `attrs.branch` khi so đường đi trong cây JSON.

Bảng 7 nêu kết quả đo ngày 2026-12-29. Cách đọc như Bảng 2; cột "Mọi mức" đếm cả các nhánh.

**Bảng 7 - Entry sinh từ các file OpenAPI**

| Nguồn | Entry | IE ở mức đầu | Mọi mức |
|---|---|---|---|
| TS 29.502, Nsmf_PDUSession | 6 | 264 | 1.252 |
| TS 29.503, ba service của UDM | 18 | 135 | 2.745 |
| TS 29.504, UDR | 4 | 18 | 1.990 |
| TS 29.507, Npcf_AMPolicyControl | 6 | 105 | 1.020 |
| TS 29.509, AUSF | 2 | 4 | 52 |
| TS 29.510, hai service của NRF | 16 | 704 | 3.587 |
| TS 29.512, Npcf_SMPolicyControl | 4 | 108 | 913 |
| TS 29.518, Namf_Communication | 6 | 53 | 792 |
| TS 29.521, BSF | 2 | 49 | 79 |
| TS 29.571, kiểu lỗi chung | 1 | 13 | 44 |
| Tổng | 65 | 1.453 | 12.474 |

Theo Bảng 7, mỗi tên trong bảng operation và mỗi notification có hai entry, và có thêm một entry lỗi. Chúng nặng 1,5 MB. Vì vậy `make content-build` chậm hơn, từ khoảng 5 giây lên khoảng 12 giây cho một lần build trên máy cloud. Clause chỉ có cho TS 29.502, vì kho spec chưa có bản Word của các TS còn lại.

Có ba phép so cho kết quả:

- **Với hai entry viết tay của R0:** khớp về tên, kiểu và presence, theo quy tắc G-10.
- **Với bảng của TS 29.502:** tôi so một lần năm bảng 6.1.6.2.2-1 đến 6.1.6.2.6-1, gồm 249 thuộc tính. Hai bên có cùng danh sách thuộc tính, và mọi `M` khớp. Kiểu chỉ khác về cách viết ở sáu chỗ: khoảng trắng, và chữ hoa đầu của hai tên. Phép so này không nằm trong repo.
- **Với bảng operation của `sbi.yaml`:** 11 chỗ lệch, có lý do ở `differences/openapi.yaml`. Chín dòng của UDR ghi phiên bản 1 của API, còn Release 19 là phiên bản 2. Một path là do Open5GS chọn. Một notification chưa có trong bảng.

Entry không có lời mô tả của file nguồn. Bộ sinh không đọc các trường đó, và một phép thử giữ điều này. Tôi cũng so một lần mọi giá trị trong entry với mọi lời mô tả của file nguồn. Chỉ có hai giá trị trùng, và cả hai là tên kiểu.

Phương án khác của G-10 là đọc cột P trong bảng của spec, để phân biệt `C` với `O`. Cách đó cần thêm bản Word của tám TS vào kho spec và một bộ đọc bảng thứ hai cho SBI. Nó có thể làm sau, không đổi dạng của entry. Phương án khác của G-12 là một khoá cho mỗi path; khi đó adapter phải đặt tên message chi tiết hơn tên service operation mà scenario dùng.

Bảng 8 ghi văn bản cần vá, dùng như Bảng 5.

**Bảng 8 - Văn bản cần vá trong SAD cho SBI**

| Mã | Chỗ | Cách đổi | Văn bản mới |
|---|---|---|---|
| G-10 | D.5.4, việc 3 "Dựng cây thuộc tính" | Thêm vào cuối | Có trong `required` là `M`, còn lại là `O`. Thuộc tính chỉ bắt buộc ở một dạng của object là `C`. OpenAPI không phân biệt được tuỳ chọn với có điều kiện. |
| G-11 | D.5.4, sau việc 4 | Thêm một đoạn | Notification lấy từ `callbacks` của operation đã nhận địa chỉ. Tên của nó do Content Author gán, ở `content/spec-catalog/generators/openapi.yaml`. |
| G-12 | D.5.4, sau đoạn "Mỗi operation cho ít nhất hai entry" | Thêm một đoạn | Khi một tên có nhiều path, entry có một nhánh cho mỗi path. Một nhánh là một IE có presence `C` và `attrs.branch`; nó không phải một tầng của JSON. Các nhánh của `oneOf` và `anyOf` cũng vậy. |
| G-12 | Bảng D5-6, dòng SBI | Thay cột cuối | Đường đi trong cây thuộc tính, bỏ qua IE có `attrs.branch` hoặc `attrs.in` |
| G-13 | D.5.4, việc 4 "Xử lý multipart" | Thay câu đầu | Thuộc tính của phần JSON nằm ở mức đầu của entry; mỗi phần nhị phân là một IE. Tham số của path và query, và header của response, là IE có `attrs.in`. |
| G-14 | D.5.4, đoạn cuối | Thêm vào cuối | Hai service của NRF chỉ mở một tầng, vì hồ sơ của network function rất lớn. |
| G-15 | D.5.4, câu "Response lỗi dùng chung một entry" | Thêm vào cuối | Khoá của nó là `sbi.ProblemDetails`. |

Theo Bảng 8, bản vá này chỉ chạm part D05, cùng part với Bảng 5.
