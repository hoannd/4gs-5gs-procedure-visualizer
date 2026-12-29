# Trạng thái các work package

File này cho biết mỗi work package đang ở đâu, để Owner không phải mở từng pull request. Nội dung và điều kiện xong của mỗi dòng nằm ở IMP-PSIM-001, Bảng 14. Pull request của một work package sửa dòng của chính nó.

Bảng 1 có mười chín dòng của R0. Cột "Trạng thái" nhận một trong bốn giá trị: Chưa bắt đầu, Đang làm, Bị chặn, Xong. "Xong" có hiệu lực khi pull request được merge. Ba cột cuối là số thật, dùng để ước lượng R1 ở R0-18; dấu "—" nghĩa là chưa có số.

**Bảng 1 - Trạng thái work package của R0**

| Mã | Trạng thái | Nhánh | Số phiên | Thời gian thật | Số lần làm lại |
|---|---|---|---|---|---|
| R0-01 Khởi tạo repo (`PSIM-9`) | Xong | `build/PSIM-9-add-repo-skeleton` | 1 | — | 0 |
| R0-02 Bản pin và image (`PSIM-10`) | Xong | `build/PSIM-10-add-wireshark-image` | 1 | — | 0 |
| R0-03 Kiểm lại field trên bản pin (`PSIM-11`) | Xong | `feat/PSIM-11-add-field-check` | 1 | — | 0 |
| R0-04 Trace lab 3a (`PSIM-12`) | Xong | `test/PSIM-12-add-trace-3a` | 1 | — | 0 |
| R0-05 Model và khung hexagonal (`PSIM-13`) | Xong | `feat/PSIM-13-add-domain-model` | 1 | — | 0 |
| R0-06 Khung pipeline (`PSIM-14`) | Xong | `feat/PSIM-14-add-pipeline-frame` | 1 | — | 0 |
| R0-07 S1 Ingest và S2 Probe (`PSIM-15`) | Xong | `feat/PSIM-15-add-ingest-and-probe` | 1 | — | 0 |
| R0-08 Dissection engine (`PSIM-16`) | Xong | `feat/PSIM-16-add-dissection-engine` | 1 | — | 0 |
| R0-09 Adapter của 3a (`PSIM-17`) | Xong | `feat/PSIM-17-add-3a-adapters`, `test/PSIM-17-update-golden-3a` | 1 | — | 0 |
| R0-10a Công cụ của DSL (`PSIM-18`) | Xong | `feat/PSIM-18-add-dsl-tools` | 1 | — | 0 |
| R0-10b Nội dung của 3a (`PSIM-19`) | Xong | `feat/PSIM-19-add-3a-content` | 1 | — | 0 |
| R0-11 S5, S6, bind và xuất bản (`PSIM-20`) | Xong | `feat/PSIM-20-add-evidence-pack`, `test/PSIM-20-update-golden-3a` | 1 | — | 0 |
| R0-12 Khung frontend (`PSIM-21`) | Xong | `feat/PSIM-21-add-web-frame` | 1 | — | 0 |
| R0-13 Renderer cơ bản (`PSIM-22`) | Xong | `feat/PSIM-22-add-svg-renderer` | 1 | — | 0 |
| R0-14 Popup ba tab (`PSIM-23`) | Xong | `feat/PSIM-23-add-message-popup` | 1 | — | 0 |
| R0-15 Số đo và nghiệm thu (`PSIM-24`) | Xong | `test/PSIM-24-add-r0-measurements` | 1 | — | 0 |
| R0-16 Khung ứng dụng và staging (`PSIM-25`) | Xong; staging thật để tới R1 | `feat/PSIM-25-add-app-frame` | 1 | — | 0 |
| R0-17 Trace lớn để đo (`PSIM-26`) | Xong | `test/PSIM-26-add-large-trace` | 1 | — | 0 |
| R0-18 Work package của R1 (`PSIM-27`) | Xong | `docs/PSIM-27-approve-r1-work-packages` | 1 | — | 0 |

Theo Bảng 1, R0-01 mở đường cho R0-02 và R0-05. Hai step đó chạy song song được, theo Hình 7 của IMP-PSIM-001.

**Cổng G0.** Owner đóng cổng G0 ngày 2026-12-29, và R0 đạt. Các câu trả lời nằm ở decision log của SAD, G0-1 đến G0-5. R1 chưa bắt đầu; Owner sẽ cho phép riêng.
