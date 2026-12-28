# apps/web

- TypeScript ở chế độ strict. Quy tắc TS-1 đến TS-12 ở NC-PSIM-001, Appendix A.
- Renderer SVG tự viết. Không thêm thư viện vẽ diagram.
- `src/render` chỉ tính toạ độ: không React, không DOM. `src/scenario` vẽ.
- Ảnh mẫu của renderer ở `test/expected/`. Đổi có chủ ý thì chạy `npm test -- --update`, xem ảnh cũ và mới trước khi commit.
- Kiểu dữ liệu sinh từ `schemas/`, không viết tay lại.
- Ngân sách hiệu năng là một phép thử, không phải lời khuyên.
- Nội dung của trace là dữ liệu từ ngoài: không `dangerouslySetInnerHTML`, `innerHTML` hay `eval`.
