# ADR-PSIM-033 Nối lại ngữ cảnh NAS sau idle

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-033 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-30 |
| Work package | R1-06c (`PSIM-204`), thêm theo điểm N-3 của ADR-PSIM-031 |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả bốn điểm ngày 2026-12-30 |
| Bản vá của SAD | Chưa làm; văn bản ở Mục 6 |
| Nguồn | SAD-PSIM-001 bản 1.19, mục C.3.2 và C.4.2; ADR-PSIM-025; ADR-PSIM-031, Mục 3 |

## 1. Bối cảnh

Khi UE rời idle, nó dùng một kết nối signalling mới. Kết nối này không có Security Mode Command, nên trước đây S3 không biết ngữ cảnh NAS của nó. ADR-PSIM-031 đã duyệt cách sửa: S3 nối kết nối mới với ngữ cảnh cũ bằng S-TMSI ở 4G, hoặc 5G-S-TMSI ở 5GS.

Khi viết mã, có một câu hỏi mà ADR đó chưa nêu. Mạng cấp định danh tạm trong Attach Accept hoặc Registration Accept. Hai message này có header "đã mã hoá", kể cả khi thuật toán là null. Vì vậy, trước khi S3 mở chúng, tshark không cho thấy định danh. Tài liệu này nêu cách S3 đọc định danh đó, và các luật đi kèm.

Hình 1 vẽ các bước. Cách đọc: đi từ trên xuống; mã K là điểm ở Bảng 1.

**Hình 1 - Cách S3 nối hai kết nối của một UE**

```mermaid
flowchart TD
    A["Security Mode Command trên kết nối 1: thuật toán null"] --> B["Accept trên kết nối 1: đọc định danh tạm. K-1, K-2"]
    B --> C["Message đầu của kết nối 2: đọc định danh tạm ở dạng rõ"]
    C --> D{"Định danh đã biết, và bộ key không khác?"}
    D -->|"Không"| X["Message ở lại ciphered. K-3"]
    D -->|"Có"| E["Kết nối 2 dùng ngữ cảnh của kết nối 1. K-4"]
```

Theo Hình 1, căn cứ của việc mở một message vẫn là Security Mode Command. Định danh tạm chỉ cho biết message thuộc UE nào.

## 2. Quyết định đã duyệt

Bảng 1 nêu bốn điểm. Cách đọc: cột "Mã đang làm" là điều đã duyệt; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Bốn điểm đã duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| K-1 | Bảng C4-2: S2 tắt cả hai preference `null_decipher`. Không nêu S3 | S2 giữ nguyên. Khi S3 đọc lại trace đã gộp, nó bật cả hai, bằng nhóm `decipher_preferences` của `probe.yaml` | Dễ |
| K-2 | Mục C.3.2: không dùng `null_decipher` để quyết định message nào là plain | Vẫn đúng. Dưới một header "đã mã hoá", S3 chỉ dùng định danh tạm khi Security Mode Command cho biết thuật toán là null. S3 bỏ qua mọi Security Mode Command nằm dưới header đó | Dễ |
| K-3 | Không nêu | Không nối khi message đầu nêu một bộ key khác, hoặc nêu nhiều định danh khác nhau ở cùng một chỗ | Dễ |
| K-4 | Không nêu | Kết nối mới dùng tiếp ngữ cảnh cũ trong báo cáo: cùng tên, `ue_ref` là của kết nối đầu, `last_frame` và số đếm tăng tiếp | Dễ |

Theo Bảng 1, K-1 và K-2 đi cùng nhau: S3 bật chức năng đọc thử của Wireshark, nhưng không tin nó khi chưa có căn cứ.

## 3. Các phương án khác

Bảng 2 nêu các cách khác để đọc định danh tạm trong Accept. Cách đọc: mỗi dòng là một phương án không được chọn.

**Bảng 2 - Phương án khác cho K-1**

| Phương án | Vì sao không chọn |
|---|---|
| Mở Accept trước, ghi trace dẫn xuất, rồi đọc lại trace đó | Mỗi lần UE về idle có thể nhận định danh mới, nên phải đọc lại nhiều lần. Thời gian của S3 tăng theo số lần đó |
| Tự tìm định danh trong byte của PDU | Phải viết một bộ đọc NAS nhỏ trong mã, trùng việc của Wireshark |

Theo Bảng 2, cách đã chọn là cách duy nhất chỉ cần một lần đọc trace, và S3 đã có lần đọc đó từ trước.

## 4. Kết quả đo

Bảng 3 nêu kết quả trên năm trace mà ADR-PSIM-031 liệt kê, đo bằng Wireshark 4.6.11. Cách đọc: hai cột cuối đếm message NAS còn là `nas.ciphered`.

**Bảng 3 - Message NAS chưa đọc được, trước và sau**

| Trace | Trước | Sau |
|---|---|---|
| `lab/4g/5a` | 1 | 0 |
| `long/4g/one-ue` | 1 | 0 |
| `lab/5g/4a` | 1 | 0 |
| `lab/5g/5a` | 3 | 0 |
| `long/5g/one-ue` | 6 | 0 |

Theo Bảng 3, cả 12 message đều đọc được, và khớp bảng kiểm của từng trace. Mọi trace golden khác giữ nguyên message.

## 5. Hệ quả và giới hạn

- `engine_rev` tăng từ 3 lên 4 và `probe.yaml` đổi, nên `manifest_id` của mọi trace đổi.
- Báo cáo Probe vẫn đếm các message này là không có ngữ cảnh, vì S2 không đọc được định danh trong Accept. Báo cáo của S3 có số đúng.
- Service Request của 4G không có field riêng cho bộ key, nên K-3 không kiểm được bộ key ở message này. Nếu mạng cấp lại cùng một S-TMSI cho UE khác, và trace không cho thấy việc đó, S3 có thể nối nhầm.
- Ngữ cảnh có mã hoá thật chưa được nối, vì định danh trong Accept không đọc được khi không có key. Việc này thuộc R2, cùng `nas-decipher`.
- IMP-PSIM-001 và `docs/plans/STATUS.md` chưa có dòng R1-06c. `make check` đòi hai nơi khớp nhau, nên bản vá kế tiếp của IMP thêm cả hai dòng.

## 6. Văn bản cần đổi trong SAD

Bảng 4 nêu các câu cần đổi. Cách đọc: "Thêm" nghĩa là giữ câu cũ và viết câu mới ngay sau nó. Dòng N-3 trong Bảng 3 của ADR-PSIM-031 vẫn áp dụng, và đi cùng bản vá này.

**Bảng 4 - Câu cần đổi trong SAD**

| Điểm | Vị trí | Đổi thành |
|---|---|---|
| K-1 | Mục C.4.2, sau câu "Vì vậy S2 tắt cả hai preference `null_decipher`, bằng giá trị ghi trong `probe.yaml`." | Thêm: "Khi S3 đọc lại trace đã gộp, nó bật cả hai preference, để đọc định danh tạm trong message của ngữ cảnh null." |
| K-2 | Mục C.3.2, sau câu "Sau bước này Wireshark không cần đoán." | Thêm: "S3 có bật `null_decipher` khi tìm định danh tạm, nhưng chỉ dùng giá trị đọc được khi Security Mode Command cho biết thuật toán là null." |
| K-3 | Mục C.3.2, sau câu của N-3 | Thêm: "Message đầu nêu một bộ key khác thì S3 không nối." |

Theo Bảng 4, SAD không đổi luật nào; các câu mới chỉ nêu rõ việc của S3. Dòng sau vào mục Z.1, sau `nas-5gs.mm.nas_key_set_id`; kiểu và nhãn lấy từ `tshark -G fields` của bản 4.6.11:

```text
| `nas-5gs.mm.nas_key_set_id.h1` | UINT8 | NAS key set identifier | Probe |
```
