# ADR-PSIM-006 Khung giao diện web

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-006 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-28 |
| Work package | R0-12 (`PSIM-21`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả sáu điểm ngày 2026-12-28 |
| Bản vá của SAD | SAD-PSIM-001 bản 1.6 |
| Bản vá của quy ước | NC-PSIM-001 bản 1.1; EXC-012 |

## 1. Bối cảnh

R0-12 viết khung của `apps/web` theo chương E.1 và mục B.7 của SAD-PSIM-001 bản 1.3. Khi viết mã, có sáu điểm mà SAD hoặc NC-PSIM-001 chưa nêu. Tài liệu này ghi sáu điểm đó, cách mã đang làm, và lý do. Owner đã duyệt cả sáu điểm ngày 2026-12-28.

Cách tìm ra sáu điểm: tôi viết mã theo đúng chữ của SAD, và ghi lại mỗi chỗ phải chọn. Cột "Tài liệu nói" ở Bảng 1 trích các bản trước khi được vá. Quy ước TypeScript không nằm trong số đó: NC-PSIM-001 bản 1.0 đã có Appendix A với quy tắc TS-1 đến TS-12, và Owner đã duyệt.

Hình 1 vẽ đường đi của dữ liệu trong khung này. Cách đọc: đi từ trái sang phải; mã trên mũi tên là điểm ở Bảng 1.

```mermaid
flowchart LR
    B["psim scenario build và psim spec build"] --> T["tools/web ghép trang tĩnh"]
    A["Bản build của apps/web"] --> T
    T -->|"W-1, W-2"| C["current.json và evidence/index.json"]
    T --> F["File của scenario và spec"]
    C --> D["Module data"]
    F --> D
    D --> L["Hàm giải link"]
    L -->|"W-3"| P["Màn hình Scenario dạng danh sách"]
```

**Hình 1 - Từ nội dung đã build tới màn hình**

Hình 1 cho thấy trang chỉ đọc file tĩnh. Không có API nào trong đường đi này.

## 2. Quyết định

Bảng 1 nêu sáu điểm. Cách đọc: cột "Tài liệu nói" là chữ hiện có; cột "Mã đang làm" là quyết định; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Sáu điểm đã duyệt**

| Mã | Tài liệu nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| W-1 | Bảng B7-2 nêu ba nội dung của `current.json`, nhưng cột lược đồ để trống | Thêm lược đồ `current_json` vào `built-content-1.json`, với `schema_version`, `content_rev`, `evidence_version` và `min_app_version` dạng `x.y.z` | Dễ trước R0-11 |
| W-2 | Hình B7-2: việc xuất bản ghi hai file con trỏ. Việc đó thuộc R0-11, nên hiện chưa có gì ghi chúng | `tools/web/build_static_site.py` ghép nội dung đã build với bản build của giao diện, và ghi hai file con trỏ cho nội dung chưa có bằng chứng. R0-11 thay phần ghi con trỏ | Dễ |
| W-3 | Bảng E1-2 có bảy nhóm route. R0-12 chỉ có chế độ static | Có `/`, `/h/` và `/s/`. Home là danh sách case, màn hình Scenario là danh sách bước của Bảng E1-5. Bản đồ, `/c/`, Studio và Live đến cùng work package của chúng | Dễ |
| W-4 | Mục E.1.6: file cấu hình ghi địa chỉ của static root, API và đăng nhập. Không nêu tên file và tên trường | File là `config.json` cạnh trang gốc, có một trường `static_root`. Hai địa chỉ kia được thêm khi có API | Dễ |
| W-5 | Bảng B6-2: TypeScript lấy bản stable khi khởi tạo. Bản đó là 7.1.2 | Ghim TypeScript 6.0.3. `typescript-eslint` 8.77.0 chỉ nhận bản dưới 6.1.0, và TS-2, TS-8, TS-9 cần công cụ này | Dễ; nâng khi `typescript-eslint` nhận bản 7 |
| W-6 | Bảng 8 của NC-PSIM-001 là danh sách đóng của tên job CI, theo EXC-012. Chưa có job cho Vitest | Thêm job `test-unit-web`, cùng dạng với `test-unit-tools`. Job chạy `make web-check` | Dễ |

Theo Bảng 1, không điểm nào khó đổi. W-1 đáng đọc kỹ nhất, vì R0-11 sẽ ghi file theo lược đồ đó. Các bản vá nằm ở bốn chỗ: W-1 sửa Bảng B7-2 và mục Z.2.12 của SAD, W-4 sửa mục E.1.6, W-5 sửa Bảng B6-2, còn W-6 sửa Bảng 8 của NC-PSIM-001 và dòng Place của EXC-012.

## 3. Các phương án khác

Phần này nêu phương án đã xét cho ba điểm có lựa chọn thật. Bảng 2 so các phương án.

**Bảng 2 - Phương án khác cho W-1, W-2 và W-5**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| W-1 | Viết tay kiểu của `current.json` trong giao diện | Trái với TS-6, và R0-11 sẽ không có hợp đồng để theo |
| W-2 | Chờ R0-11 | R0-12 không mở được trang nào, còn R0-13 không có trang để vẽ lên |
| W-5 | TypeScript 7.1.2, bỏ các luật ESLint cần kiểu | Mất phép kiểm của ba quy tắc đã duyệt |

Bảng 2 cho thấy cả ba phương án khác đều bỏ một phép kiểm, hoặc làm chậm một step sau.

## 4. Phần chưa làm

Khung này chưa có renderer (R0-13) và popup (R0-14). Phím tắt của Bảng E3-5, tải trước khi rê chuột, và bộ chọn pack cũng chưa có. Test đầu cuối bằng Playwright chưa nằm trong CI; nó đến cùng R0-14 và R0-16.

Dữ liệu đang hiện là ví dụ 4g/3a ở `test/content/example/`. Số clause của ví dụ chưa được đối chiếu với spec. Nội dung thật là việc của R0-10b.

## 5. Hệ quả

Mã của R0-12 không đổi. SAD-PSIM-001 bản 1.6 vá các mục B.6.2, B.7.2, E.1.6 và Z.2.12. NC-PSIM-001 bản 1.1 vá Bảng 8 và Appendix A. R0-11 ghi `current.json` theo lược đồ của W-1.
