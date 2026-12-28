# ADR-PSIM-014 Từ Message Index tới Evidence Pack cho một UE

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-014 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-28 |
| Work package | R0-11 (`PSIM-20`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả tám điểm ngày 2026-12-28 |
| Bản vá của SAD | SAD-PSIM-001 bản 1.15 |

## 1. Bối cảnh

R0-11 nối bốn stage cuối của pipeline: S5 Correlate, S6 Detect, S7 Bind và S9 Publish. IMP-PSIM-001 nói S5 và S6 của R0 là bản đơn giản, cho một UE và một instance. SAD mô tả bản đầy đủ, và để ngỏ một số chỗ. Tài liệu này ghi tám điểm mà mã đang làm. Owner đã duyệt cả tám điểm ngày 2026-12-28.

Cách tìm ra: tôi viết mã theo mục C.6, C.7, C.8 và Phụ lục Z.2.4 của SAD, rồi chạy cả chín stage trên hai trace lab 3a. Kết quả được so với bảng kiểm mà Owner đã xác nhận. Mỗi chỗ SAD không trả lời được thành một điểm ở đây.

Hình 1 cho thấy bốn stage và cái mà mỗi stage đọc. Cách đọc: đi từ trái sang phải; mã U ở mỗi ô là điểm quyết định của mục 2.

```mermaid
flowchart LR
    I["Message Index của S4"] --> C["S5 Correlate: U-1, U-2"]
    C --> D["S6 Detect: U-3"]
    D --> B["S7 Bind: U-4"]
    B --> T["S8 Detail: U-5"]
    T --> P["S9 Publish: U-6, U-7"]
    P --> W["/static/evidence/ và web"]
```

**Hình 1 - Bốn stage của R0-11 và các điểm quyết định**

Hình 1 cho thấy S8 nằm giữa S7 và S9. S8 đã có từ R0-09; R0-11 chỉ thêm một luật cho nó.

## 2. Quyết định

Bảng 1 nêu tám điểm. Cách đọc: cột "SAD nói" là điều có ở SAD 1.14 hoặc còn trống; cột "Mã đang làm" là điều đã duyệt; cột cuối cho biết khi nào điểm đó được thay.

**Bảng 1 - Tám điểm đã duyệt**

| Mã | SAD nói | Mã đang làm | Thay khi nào |
|---|---|---|---|
| U-1 | Mục C.6.3 dựng đồ thị định danh cho nhiều UE | S5 của R0 nhận trace có một thuê bao. Nếu thấy hai thuê bao thì dừng và báo lỗi, không ghép đại. Luật ở `content/adapters/correlation/identity.yaml` chỉ nói định danh nào là của thuê bao | R1 |
| U-2 | Bảng C6-3 có luật `same_message` và `request_response`, và không nói chúng nằm ở `content/` hay ở mã | Hai luật này nằm trong mã, vì chúng chỉ dùng cấu trúc chung: message lồng nhau, và mã giao dịch với hai đầu đảo chiều | Giữ |
| U-3 | Mục C.7.1 có các phần như `count`, `ue_state`, `without_prior` và chuỗi họ | S6 dừng và báo lỗi khi signature có phần mà nó chưa hiểu. Luật `exclude` nhìn lùi thêm một `window` trước message đầu | R1 thêm các phần còn thiếu |
| U-4 | Mục C.8.2 có bảy pha, từ pha 0 đến pha 6 | S7 có pha 0, 1, 2, 3 và 6. Lề là 1 giây ở mỗi phía. Mỗi lifeline được coi là một vai. Hai giao diện khác nhau được phép lệch đồng hồ 10 ms. Lý do của bước không có gói luôn dùng mã của Bảng E4-6 | Pha 4 và 5 (gán theo vị trí và theo khoảng thời gian) ở R1 |
| U-5 | Mục C.8.6: pack có message detail của các message đã bind và của message bao ngoài | S8 làm đúng điều này: giải mã thêm message bao ngoài, và pack mang theo nó. Trước R0-11, S8 chưa làm phần đó. Popup cần message đó để vẽ một message lồng | Giữ |
| U-6 | Mục C.8.5 mô tả luồng duyệt trên Studio, chưa có ở R0 | `psim publish` nhận tên người chuẩn bị và người duyệt. Binding yếu phải được nêu tên bằng `--confirm`. Bản build `-dirty` bị từ chối. Mục 3 nêu thứ tự ghi | Studio tối thiểu ở R1 |
| U-7 | Mục C.9 cần bộ lọc riêng tư trước khi xuất bản. Bộ lọc tới R1-13 mới có | Pack của trace lab được ra `/static/evidence/` với `privacy_profile: raw`. Trace `real` bị từ chối. Web chỉ mở pack `raw` khi nó là pack mặc định và biến thể không có pack đã lọc. **Owner đã chọn ngày 2026-12-28** | R1-13 |
| U-8 | Bảng B4-2 có mười bảy port. Bảng B5-7 không có cột cho các message ứng viên khác của một binding | Thêm hai port `ForStoringTimelines` (chung) và `ForStoringInstances` (`detection`), nên có mười chín port. Thêm cột `alternatives` ở bảng `bindings`, vì `bindings.json` cần nó | Giữ |

Theo Bảng 1, U-1, U-3 và U-4 cùng theo một nguyên tắc: gặp điều chưa hỗ trợ thì dừng và nói rõ, vì một kết quả sai mà trông đúng là tệ hơn. U-7 là điểm duy nhất nới một luật an toàn, và có hạn chót.

## 3. U-6: thứ tự ghi khi xuất bản

Mục này nêu vì sao một lần xuất bản dừng giữa chừng không để lại link hỏng.

Hình 2 vẽ các bước ghi. Cách đọc: đi từ trên xuống; web chỉ thấy pack mới từ bước "Ghi index".

```mermaid
sequenceDiagram
    participant P as psim publish
    participant S as Evidence Store
    participant K as Catalog
    participant R as Publish root
    P->>S: Ghi thư mục của pack
    P->>K: Ghi binding đã duyệt, ghi pack
    P->>R: Chép pack, so lại mã băm
    P->>R: Ghi index.json của evidence
    P->>R: Ghi current.json
    P->>K: Đổi trạng thái thành published
```

**Hình 2 - Thứ tự ghi của S9**

Theo Hình 2, hai con trỏ được ghi sau khi mọi file của pack đã ở đúng chỗ. Chạy lại cùng lệnh thì đi tiếp từ chỗ dừng. Ba luật đi kèm:

- `pack.json` không bao giờ đổi, nên nó giữ `status: approved` là trạng thái lúc đóng. Trạng thái hôm nay nằm ở catalog và ở `index.json`.
- Pack mới của cùng biến thể và cùng lần chạy thay pack cũ, và pack cũ thành `superseded`. Một lần chạy lỗi không thay pack mặc định của một lần chạy thành công.
- Nếu catalog bị mất nhưng pack đã xuất bản còn đó, lệnh dừng và báo lỗi, không ghi đè.

Kết luận: thứ tự này thực hiện Hình B7-2 của SAD, và thêm phần cho lần chạy bị dừng.

## 4. Kết quả trên hai trace lab

Bảng 2 nêu kết quả của `make lab-evidence` trên trace 3a của 4G và 5GS. Cách đọc: hai cột cuối đếm các bước loại `message` của biến thể.

**Bảng 2 - Hai Evidence Pack của 3a**

| Biến thể | Outcome | Điểm tin cậy | Bước có gói | Bước không có gói |
|---|---|---|---|---|
| 4g/3a | `success::normal` | 1,0 | 5, đều `anchor` | 1: RRC trên Uu |
| 5g/3a | `success::normal` | 1,0 | 7, đều `anchor` | 1: RRC trên Uu |

Theo Bảng 2, mọi bước loại `message` có một trạng thái binding. `make test-golden` so message của từng bước với bảng kiểm mà Owner đã xác nhận, và chúng khớp. Các bước loại khác, như đổi trạng thái hay tunnel, không có binding.

Điểm 1,0 chỉ nói rằng hai trace này sạch và khớp signature. Nó chưa nói gì về độ chính xác trên trace khác, vì bộ golden mới có hai trace.

## 5. Các phương án khác

Bảng 3 so phương án của các điểm có lựa chọn thật.

**Bảng 3 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| U-1 | Nhận trace có nhiều UE và chọn một | Gộp nhầm hai thuê bao là lỗi nặng nhất theo mục G.3.3, nên không đoán |
| U-3 | Bỏ qua phần của signature chưa hỗ trợ | Biến thể có thể sai mà không ai biết |
| U-7 | Chờ R1-13 rồi mới xuất bản | R0-14 và R0-15 cần pack thật để làm popup và để đo. Trace lab chỉ có SIM thử |
| U-7 | Ghi `pseudonymized` dù chưa lọc | Ghi sai sự thật vào bằng chứng |
| U-8 | Tính lại `alternatives` lúc đóng pack | Pack có thể khác điều người duyệt đã thấy |

Theo Bảng 3, các phương án bị loại đều nhanh hơn, nhưng làm giảm độ tin của bằng chứng.

## 6. Giới hạn của R0

Các phần sau chưa có, và không ảnh hưởng tới 3a:

- Audit event của lần duyệt, `deviation.json` và chú thích của pack.
- Worker chưa tự chạy S5, S6, S7 và S9. Người dùng chạy lệnh `psim`.
- Đánh dấu instance có mâu thuẫn về vai, theo mục C.8.2.
- Bước có gói mã hoá: S7 ghi `not_found`, chưa ghi `CIPHERED`.

## 7. Hệ quả

SAD 1.15 đã nhận tám điểm này. Các part đổi nội dung là B04 (port), B05 (cột `alternatives`), C06, C07, C08, C09, và hai chỗ dẫn tới ngoại lệ của U-7 ở B07 và G01. U-5 không cần vá, vì mục C.8.6 đã nêu nó.

Luật "cấm `reason` rỗng" của Z.2.4 được quyết riêng, theo ADR-PSIM-001 mục 4. S7 luôn ghi một lý do, nên cả hai câu trả lời đều hợp với mã này.
