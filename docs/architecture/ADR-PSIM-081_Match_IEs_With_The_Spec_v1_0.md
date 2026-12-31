# ADR-PSIM-081 Ghép IE của spec với node của cây

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-081 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-31 |
| Work package | R1-15g (`PSIM-135`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả bảy điểm ngày 2026-12-31 |
| Bản vá của SAD | Văn bản ở Bảng 4; gom vào bản SAD kế tiếp, không sửa SAD ở pull request này |
| Nguồn | SAD-PSIM-001 bản 1.25, mục C.4, D.5.6, D.5.7 và Z.2.5; ADR-PSIM-015; ADR-PSIM-038; TS 29.244 V19.6.0, bảng 7.5.2.2-1 |

## 1. Bối cảnh

Tab Spec và ngôi sao của key IE cần biết node nào của cây là IE nào của spec. Mục D.5.7 của SAD giao việc này cho S8, và kết quả là trường `spec_ie` của node. Trước R1-15g, trường này luôn là `null`. Khi viết mã, có bảy điểm mà SAD để ngỏ hoặc nói khác với điều đã đo. Tài liệu này ghi bảy điểm đó, cách mã đang làm, và lý do. Owner đã duyệt cả bảy điểm ngày 2026-12-31.

Cách tìm ra: tôi viết phép ghép theo Bảng D5-6, chạy nó trên 756 message golden, rồi xem từng chỗ một IE bắt buộc không có node. Mọi con số dưới đây đến từ phép chạy đó ngày 2026-12-31.

Hình 1 vẽ đường đi của một message trong S8. Cách đọc: đi từ trên xuống; mã GH là điểm ở Bảng 1.

```mermaid
flowchart TD
    A["Message Detail, mới giải mã hoặc đã có trong kho: GH-6"] --> B{"Message còn bị mã hoá?"}
    B -->|"Có"| N["Không node nào có spec_ie"]
    B -->|"Không"| C{"Có entry đúng tên?"}
    C -->|"Có"| E["Đọc luật của giao thức trong match-rules.yaml: GH-1"]
    C -->|"Không"| D{"Có entry đúng chiều của message?"}
    D -->|"Có: GH-5"| E
    D -->|"Không"| N
    E --> F["Ghép theo mã, theo thứ tự octet, hoặc theo đường đi JSON: GH-2"]
    F --> G["Phần không có mã: ghép theo tên: GH-4"]
    G --> H["Ghi ID của IE vào node: GH-3"]
```

**Hình 1 - Đường đi của một message trong S8**

Hình 1 cho thấy phép ghép đứng sau phép giải mã và không đụng tới nó. Vì vậy một thay đổi của catalog spec không làm S4 hay `sharkd` chạy lại.

## 2. Quyết định

Bảng 1 nêu bảy điểm. Cách đọc: cột "Mã đang làm" là điều đã duyệt; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Bảy điểm đã duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| GH-1 | Bảng D5-6 nêu khoá ghép, không nói khoá đó ở đâu | Tên giao thức và tên field ở một file dữ liệu, `content/spec-catalog/match-rules.yaml`. File không ở `content/adapters/`, nên `adapter_rev` và `manifest_id` không đổi. `make field-check` so mọi tên với tshark | Dễ |
| GH-2 | IE tuỳ chọn của NAS ghép theo field element ID; IE bắt buộc ghép theo thứ tự | Mã được đọc từ byte của message, không từ chữ của Wireshark. Với NAS, IE bắt buộc được đếm theo octet từ đầu message, và IE tuỳ chọn được nhận ra bằng octet đầu tiên của nó, tức là IEI | Dễ |
| GH-3 | `spec_ie` là mã IE. Ví dụ Z.2.5 đặt "Cause" ở node `s1ap.radioNetwork` | `spec_ie` là `id` của IE ở đúng cấp của nó. Đường đi đầy đủ là các `spec_ie` của những node bao ngoài. "Cause" nằm ở node `s1ap.Cause`, và `radioNetwork` là một phần bên trong nó | Khó: pack đã xuất bản mang giá trị này |
| GH-4 | Phần lồng sâu của ASN.1 ghép theo `field_hints` | Phần không có mã ghép theo `field_hints`, theo `id`, hoặc theo tên kiểu khi chỉ một phần có kiểu đó. Không phải viết gợi ý cho từng phần | Dễ |
| GH-5 | Không nói gì về một loại message có hai entry | Detach Request và Detach Accept của 4G có một entry cho mỗi chiều. S8 chọn theo node gửi: UE hoặc mạng | Dễ |
| GH-6 | Việc ghép chạy khi Message Detail được tạo | Đúng như vậy. Ngoài ra, khi S8 chạy lại, nó ghép lại các detail đã có, và chỉ ghi file khi `spec_ie` đổi. S8 đọc catalog trong thư mục nội dung, cùng nơi với adapter, nên image `psim-worker` nay mang theo catalog (4,5 MB) | Dễ |
| GH-7 | Ngoại lệ của ADR-PSIM-038 chỉ đổi presence, có lý do | Thêm một ngoại lệ: IE "MBS Session N4mb Control Information" của PFCP Session Establishment Request thành `C`. Bảng 7.5.2.2-1 ghi nó là bắt buộc, nhưng chỉ cho giao diện N4mb | Dễ |

Theo Bảng 1, chỉ GH-3 khó đổi về sau. Ba điểm đáng đọc kỹ là GH-2, GH-3 và GH-6.

**GH-2.** Chữ của Wireshark đổi theo phiên bản, còn byte thì không. Hai IE của NAS có thể nằm chung một octet, nên mã nhìn cả nửa octet: phần nào của octet mà field dùng. Chỗ này là chỗ duy nhất còn dựa vào nhãn, ở phần vẽ bit như `.... .001`. SAD định dùng field element ID, nhưng nhiều IE một octet không có field đó.

**GH-3.** Trình duyệt đã so `spec_ie` với `id` của IE để vẽ ngôi sao, nên không phải sửa web. Đường đi ngắn cũng đúng khi một IE lặp lại: mỗi E-RAB trong một danh sách có cùng các `spec_ie`, và khác nhau ở node bao ngoài.

**GH-6.** Catalog không nằm trong Decode Manifest, nên một entry được sửa không đổi `manifest_id`. Nếu S8 bỏ qua mọi detail đã có, sửa entry sẽ không có tác dụng với trace cũ. Ghép lại 756 message mất dưới một giây, sau khi các entry đã được đọc.

## 3. Kết quả đã đo

Bảng 2 nêu kết quả trên mọi message golden. Cách đọc: "Node được ghép" đếm cả các cấp bên trong; "Không có IE" là message mà entry có, nhưng thân message rỗng.

**Bảng 2 - Kết quả ghép trên 756 message golden**

| Giao thức | Message | Loại message | Node được ghép | Không có entry | Không có IE |
|---|---|---|---|---|---|
| S1AP | 140 | 16 | 1073 | 0 | 0 |
| NGAP | 144 | 15 | 1501 | 12 | 0 |
| NAS của EPS | 82 | 16 | 521 | 0 | 0 |
| NAS của 5GS | 100 | 15 | 855 | 0 | 0 |
| NAS còn mã hoá | 13 | 1 | 0 | 13 | 0 |
| GTPv2-C | 58 | 12 | 300 | 0 | 2 |
| PFCP | 36 | 6 | 390 | 0 | 3 |
| Diameter | 24 | 6 | 384 | 0 | 0 |
| SBI | 156 | 30 | 1075 | 0 | 45 |
| GTP-U | 3 | 1 | 0 | 0 | 3 |

Theo Bảng 2, 731 trong 756 message có entry, và 6099 node có `spec_ie`. Hai mươi lăm message không có entry thuộc hai loại đã biết: NAS còn mã hoá, và phần NGAP trong SBI mà trace không cho biết tên. Các message không có IE là message rỗng, ví dụ câu trả lời 204 hoặc yêu cầu GET.

Bảng 3 nêu phép kiểm mà IMP-PSIM-001 đòi. Cách đọc: một IE bắt buộc chỉ được đòi khi IE bao ngoài nó có mặt.

**Bảng 3 - IE bắt buộc không có node**

| Lần đo | IE bắt buộc không có node | Lý do |
|---|---|---|
| Trước GH-7 | 1 IE, ở 3 message PFCP Session Establishment Request | IE chỉ dành cho giao diện N4mb, còn trace lab có N4 |
| Sau GH-7 | 0 | — |

Theo Bảng 3, mọi IE bắt buộc của message golden đều được ghép, nên không cần dòng giải thích nào trong bảng kiểm. `make test-golden` có một phép thử giữ điều này.

## 4. Văn bản cần vá trong SAD

Pull request này không sửa SAD. Bảng 4 ghi văn bản để người làm bản vá chép vào. Cách đọc: cột "Chỗ" chỉ mục có trong bản 1.25.

**Bảng 4 - Văn bản cần vá trong SAD**

| Mã | Chỗ | Cách đổi | Văn bản mới |
|---|---|---|---|
| GH-1 | D.5.7, sau Bảng D5-6 | Thêm một đoạn | Tên giao thức và tên field của phép ghép nằm ở `content/spec-catalog/match-rules.yaml`. File này không thuộc `adapter_rev`: đổi nó thì S4 không chạy lại. |
| GH-2 | Bảng D5-6, dòng "NAS, IE tuỳ chọn" | Thay cột giữa | Octet đầu tiên của node: IEI, hoặc bốn bit cao của nó khi IE dài một octet |
| GH-2 | Bảng D5-6, dòng "NAS, IE bắt buộc" | Thay cột giữa | Vị trí octet, đếm từ đầu message theo độ dài của từng IE; hai IE có thể chung một octet |
| GH-2 | D.5.7, sau Bảng D5-6 | Thêm vào cuối | Mã được đọc từ byte, không từ nhãn. Khi hai IE của một cấp có cùng mã, IE đứng trước trong entry được chọn. |
| GH-3 | D.5.7, đoạn đầu | Thêm vào cuối | `spec_ie` là `id` của IE ở cấp của nó. Đường đi đầy đủ là các `spec_ie` của những node bao ngoài. |
| GH-3 | Z.2.5, ví dụ của Message Detail | Thay node thứ ba của `tree` | Node `s1ap.Cause` có `spec_ie` là "Cause", và bên trong nó node `s1ap.radioNetwork` có `spec_ie` là "radioNetwork" |
| GH-4 | Bảng D5-6, dòng cuối | Thay cột phải | `field_hints`, `id`, hoặc `type` khi chỉ một phần của cấp đó có kiểu này |
| GH-5 | D.5.7, đoạn cuối | Thêm vào cuối | Khi một loại message có một entry cho mỗi chiều, S8 chọn entry theo `direction` và node gửi. |
| GH-6 | D.5.7, đoạn cuối | Thêm vào cuối | Khi S8 chạy lại, nó ghép lại các Message Detail đã có theo catalog hiện tại, và chỉ ghi file khi kết quả đổi. |
| GH-1 | Bảng Z2-1 | Thêm một dòng | Luật ghép IE; `content/spec-catalog/match-rules.yaml`; Content Author; S8 |

Theo Bảng 4, bản vá chạm hai part D05 và Z02.

## 5. Phương án khác

Bảng 5 nêu phương án khác của các điểm có lựa chọn thật.

**Bảng 5 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| GH-1 | Đặt luật trong `content/adapters/` | Mỗi lần sửa luật sẽ đổi `manifest_id`, và mọi trace phải chạy lại từ S2 |
| GH-3 | `spec_ie` là cả đường đi, như `List/Item/e-RAB-ID` | Phải sửa web và SAD, trong khi các node bao ngoài đã cho biết đường đi |
| GH-6 | Ghép ở trình duyệt | SAD và ADR-PSIM-015 đã bác bỏ |
| GH-6 | Xoá detail cũ khi catalog đổi | Phải chạy `sharkd` lại cho mọi trace, dù cây không đổi |
| GH-7 | Ghi một dòng giải thích trong bảng kiểm của trace | Tab Spec sẽ cảnh báo thiếu IE ở mọi trace 5GS |

Theo Bảng 5, phương án thay thế của GH-7 giải quyết được phép kiểm, nhưng để lại một cảnh báo sai cho người xem.

## 6. Phần chưa làm

Năm phần sau nằm ngoài phép kiểm của R1-15g:

- **Hiện giá trị ở tab Spec.** Năm tình trạng của Bảng D5-7 và nút nhảy giữa hai tab thuộc R1-19e.
- **RRC, X2AP và XnAP.** Chưa có adapter cho ba giao thức này, nên chưa có cây để ghép.
- **GTP-U.** End Marker không có IE. Error Indication có IE, nhưng chưa trace nào có nó, nên chưa có luật.
- **AVP của Diameter chưa có mã.** Ba AVP trong trace có mã 18, 22 và 23 của 3GPP, và entry chưa ghi mã của chúng. Tab Spec sẽ đặt chúng ở nhóm "không có trong entry".
- **Gói mang đi không có spec.** `psim pack export --without-spec` bỏ mọi IE khỏi Spec Entry, nhưng `spec_ie` trong cây vẫn mang tên của IE.
