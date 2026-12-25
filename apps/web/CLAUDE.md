# apps/web

- TypeScript ở chế độ strict. Quy tắc TS-1 đến TS-12 ở NC-PSIM-001, Appendix A.
- Renderer SVG tự viết. Không thêm thư viện vẽ diagram.
- Kiểu dữ liệu sinh từ `schemas/`, không viết tay lại.
- Ngân sách hiệu năng là một phép thử, không phải lời khuyên.
- Nội dung của trace là dữ liệu từ ngoài: không `dangerouslySetInnerHTML`, `innerHTML` hay `eval`.
