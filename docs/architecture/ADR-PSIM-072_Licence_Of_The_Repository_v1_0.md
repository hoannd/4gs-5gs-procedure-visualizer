# ADR-PSIM-072 Licence của repo

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-072 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-31 |
| Work package | Ngoài bảng của R1 (`PSIM-262`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), chọn Apache-2.0 trên thẻ quyết định ngày 2026-12-31; lời văn được duyệt khi merge (PF-6) |
| Bản vá của SAD | Chưa làm; văn bản ở Mục 4 |
| Bản vá của quy ước | NC-PSIM-001 bản 1.5 |
| Nguồn | QD-2 của PLAN-PSIM-001; SAD-PSIM-001, mục B.6.4 và D.5.8; ADR-PSIM-003 |

## 1. Bối cảnh

Repo ở chế độ public theo chủ ý của Owner, nhưng chưa có licence. Người khác đọc được mã, nhưng không có quyền dùng lại. QD-2 để Owner chọn licence cho phần ngoài `tools/nas-decipher`. Tôi không phải luật sư; đây là phân tích kỹ thuật, không phải ý kiến pháp lý.

## 2. Quyết định

Mã và tài liệu của repo theo Apache License 2.0. Chủ bản quyền ghi trong `NOTICE` là Lưu Văn Hoan. Bảng 1 so ba phương án. Cách đọc: cột cuối là kết quả.

**Bảng 1 - Ba phương án licence**

| Phương án | Điểm mạnh | Điểm yếu | Kết quả |
|---|---|---|---|
| Apache-2.0 | Dễ dùng lại; có điều khoản cấp quyền bằng sáng chế | Người khác làm được bản đóng; không gộp được với mã GPL-2.0-only | Đã chọn |
| AGPL-3.0 | Bản sửa đổi phải mở mã, kể cả khi chỉ chạy qua mạng | Nhiều công ty cấm dùng | Không chọn |
| Chưa cấp licence | Giữ mọi quyền | Không ai dùng lại được | Không chọn |

Theo Bảng 1, điểm yếu thứ hai của Apache-2.0 không cản PSIM: `nas-decipher` là chương trình riêng, và luật import cấm hai bên import lẫn nhau. Các thư viện chạy cùng sản phẩm theo MIT, BSD, ISC, PSF, Apache hoặc LGPL, đọc từ metadata của gói đã cài ngày 2026-12-31. `psycopg` (LGPL-3.0-only) được dùng như thư viện, không sửa mã.

Bảng 2 nêu các phần không theo Apache-2.0. Cách đọc: mỗi dòng cũng có trong `NOTICE`.

**Bảng 2 - Bốn phần ngoại lệ**

| Phần | Licence | Lý do |
|---|---|---|
| `tools/nas-decipher/` | GPL-2.0-only | Dùng CryptoMobile, theo ADR-PSIM-003 |
| Bản vá Open5GS và srsRAN 4G ở `lab/images/` | AGPL-3.0-or-later | Bản vá sửa mã của dự án gốc, nên theo licence của dự án đó |
| `procrastinate_3_12_0.sql` | MIT | Bản chép lược đồ của Procrastinate |
| `content/spec-catalog/` | Không cấp quyền | Sinh từ spec của 3GPP; [3GPP đòi xin phép](https://3gpp.org/about-us/3gpp-faqs) khi chép mã trong spec |

Theo Bảng 2, dòng cuối là điểm quan trọng nhất: Owner không thể cấp quyền mà mình có thể không có. Owner giữ catalog trong repo public (quyết định ngày 2026-12-31), còn PD-02 vẫn mở.

## 3. Hệ quả

- **Không rút lại được.** Người đã nhận một bản theo Apache-2.0 giữ quyền đó, kể cả khi repo đổi licence sau này.
- **Chủ bản quyền cần đúng.** Nếu PSIM được làm cho một công ty, công ty đó có thể là chủ bản quyền. Khi đó sửa dòng Copyright trong `NOTICE` trước khi merge.
- **Mã GPL không được chép vào phần Apache-2.0.** Luật này đã có ở SAD mục B.6.4 và trong CI.
- **ADR-PSIM-003 ghi repo là private.** Câu đó đúng ở ngày của nó. Việc L-3, hỏi tác giả CryptoMobile, cần làm trước khi đẩy mã của `nas-decipher` lên repo.

## 4. Văn bản cần đổi ở tài liệu khác

Bảng 3 liệt kê chỗ cần sửa. Cách đọc: cột cuối nói khi nào sửa.

**Bảng 3 - Chỗ cần sửa**

| Vị trí | Văn bản mới | Khi nào |
|---|---|---|
| NC-PSIM-001, QD-2 và đoạn "Licence" ở §2 | Repo theo Apache-2.0, trừ bốn phần trong `NOTICE` | Đã làm cùng ADR này, ở NC-PSIM-001 bản 1.5 |
| EXC-001 | Ngoại lệ đóng, vì repo đã có licence; ghi quyết định giữ catalog spec | Đã làm cùng ADR này |
| SAD B.6.4 | Thêm: "Mã của dự án theo Apache-2.0, theo ADR-PSIM-072" | Bản SAD kế tiếp |
| Gói phát hành, thư mục `licenses/` | Thêm `LICENSE` và `NOTICE` của PSIM | Trước bản phát hành 0.2.0 |

Theo Bảng 3, không chỗ nào chặn việc merge ADR này.
