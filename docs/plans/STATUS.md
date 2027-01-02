# Trạng thái các work package

File này cho biết mỗi work package đang ở đâu, để Owner không phải mở từng pull request. Nội dung và điều kiện xong của mỗi dòng nằm ở IMP-PSIM-001: Bảng 14 cho R0, và Mục 13 cho R1. Pull request của một work package sửa dòng của chính nó.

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

**Cổng G0.** Owner đóng cổng G0 ngày 2026-12-29, và R0 đạt. Các câu trả lời nằm ở decision log của SAD, G0-1 đến G0-5. Owner cho phép bắt đầu R1 cùng ngày.

## Work package của R1

R1 bắt đầu ngày 2026-12-29. Mục này theo dõi 101 work package của IMP-PSIM-001 Mục 13, để ước lượng R2 bằng thời gian thật. R0 không ghi thời gian, nên R1 có thêm ba cột.

Bảng 2 có một dòng cho mỗi work package. Cách đọc:

- Cột "Trạng thái" nhận bốn giá trị như ở Bảng 1, và thêm "Lùi sang R2" cho việc mà Owner đã quyết không làm trong R1.
- "PR" là số của pull request chính. Pull request phụ, ví dụ để cập nhật golden, không có trong bảng.
- "Giờ mở" và "Giờ merge" là giờ Bangkok, dạng `2026-12-29 15:30`.
- Một pull request không biết giờ merge của chính nó. Vì vậy pull request kế tiếp của bất kỳ work package nào điền giờ merge còn thiếu.
- Dấu "—" nghĩa là chưa có số.

**Bảng 2 - Trạng thái work package của R1**

| Mã | Trạng thái | Nhánh | PR | Giờ mở | Giờ merge | Số phiên | Số lần làm lại |
|---|---|---|---|---|---|---|---|
| R1-01a Khởi động R1: issue, milestone, STATUS.md (`PSIM-78`) | Xong | `chore/PSIM-78-start-r1` | #176 | 2026-12-29 16:02 | 2026-12-29 19:17 | 1 | 0 |
| R1-01b Áp bản pin Wireshark 4.6.11 (`PSIM-79`) | Xong | `chore/PSIM-78-start-r1` | #176 | 2026-12-29 16:02 | 2026-12-29 19:17 | 1 | 0 |
| R1-01c Vá SAD cho K-07, K-09, K-10 (`PSIM-80`) | Xong | `docs/PSIM-80-close-review-findings` | #180 | 2026-12-29 16:09 | 2026-12-29 20:48 | 1 | 0 |
| R1-02a Trace lab của 1a, 2a, 4a, 5a và 5g/1b (`PSIM-81`) | Xong | `test/PSIM-81-add-basic-lab-traces` | #188 | 2026-12-29 17:24 | 2026-12-29 20:50 | 1 | 0 |
| R1-02b Lab 4G hai eNB: 6a, 8a, 9a (`PSIM-82`) | Xong | `test/PSIM-82-add-mobility-traces` | #192 | 2026-12-29 19:30 | 2026-12-30 00:24 | 1 | 0 |
| R1-02c Trace nhiều thuê bao, hai thế hệ (`PSIM-83`) | Xong | `test/PSIM-83-add-multi-ue-traces` | #193 | 2026-12-29 19:32 | 2026-12-30 00:41 | 1 | 0 |
| R1-02d Trace thử giải mã: NAS mã hoá, SBI qua TLS (`PSIM-84`) | Xong | `test/PSIM-84-add-decipher-traces` | #194 | 2026-12-29 19:33 | 2026-12-30 00:52 | 1 | 0 |
| R1-02e Khảo sát bảy biến thể lab chưa chắc (`PSIM-85`) | Xong | `test/PSIM-85-survey-uncertain-variants` | #234 | 2026-12-30 16:40 | 2026-12-30 17:19 | 1 | 0 |
| R1-03a Vai và hàm chính sách (`PSIM-86`) | Xong | `feat/PSIM-86-add-role-policy` | #175 | 2026-12-29 15:13 | 2026-12-29 19:17 | 1 | 0 |
| R1-03b Audit log chỉ cho thêm, có chuỗi hash (`PSIM-87`) | Xong | `feat/PSIM-87-add-audit-log` | #191 | 2026-12-29 19:27 | 2026-12-30 00:23 | 1 | 0 |
| R1-03c API kiểm token OIDC, Keycloak cho dev (`PSIM-88`) | Xong | `feat/PSIM-88-validate-oidc-tokens` | #197 | 2026-12-29 19:46 | 2026-12-30 01:41 | 1 | 0 |
| R1-03d Web đăng nhập bằng PKCE (`PSIM-89`) | Xong | `feat/PSIM-89-add-web-login` | #210 | 2026-12-30 02:03 | 2026-12-30 08:19 | 1 | 0 |
| R1-03e Phần API còn lại của ADR-PSIM-009 (`PSIM-90`) | Xong | `feat/PSIM-90-limit-api-rights` | #271 | 2026-12-31 12:04 | 2026-12-31 13:33 | 1 | 0 |
| R1-04a Lệnh psim backup (`PSIM-91`) | Xong | `feat/PSIM-91-add-backup-command` | #256 | 2026-12-31 09:39 | 2026-12-31 10:18 | 1 | 0 |
| R1-04b Lệnh psim restore, cảnh báo và runbook (`PSIM-92`) | Xong | `feat/PSIM-92-add-restore-command` | #265 | 2026-12-31 11:09 | 2026-12-31 11:35 | 1 | 0 |
| R1-05a Gộp nhiều điểm bắt, chỉnh lệch đồng hồ (`PSIM-93`) | Xong | `feat/PSIM-93-align-capture-clocks` | #185 | 2026-12-29 16:23 | 2026-12-29 20:50 | 1 | 0 |
| R1-05b Bỏ mảnh IP của user plane, Probe gán đúng NAS (`PSIM-94`) | Xong | `test/PSIM-94-update-golden-3a` | #189 | 2026-12-29 19:10 | 2026-12-30 00:21 | 1 | 0 |
| R1-05c Bản nháp Topology Map (`PSIM-95`) | Xong | `feat/PSIM-95-draft-topology-map` | #208 | 2026-12-30 00:40 | 2026-12-30 01:20 | 1 | 0 |
| R1-06a S3 đọc NAS dùng EEA0 và NEA0 (`PSIM-96`) | Xong | `test/PSIM-96-update-golden-null-nas` | #184 | 2026-12-29 16:23 | 2026-12-29 20:49 | 1 | 0 |
| R1-06b Trạng thái CIPHERED và Security Context (`PSIM-97`) | Xong | `test/PSIM-97-update-golden-nas-ciphered` | #237 | 2026-12-30 17:30 | 2026-12-30 19:59 | 1 | 0 |
| R1-06c Nối lại NAS sau idle (`PSIM-204`) | Xong | `test/PSIM-204-update-golden-nas-after-idle` | #207 | 2026-12-30 00:35 | 2026-12-30 07:36 | 1 | 0 |
| R1-07a TLS với key log (`PSIM-98`) | Xong | `test/PSIM-98-update-golden-tls-key-log` | #211 | 2026-12-30 02:07 | 2026-12-30 08:19 | 1 | 0 |
| R1-07b HTTP/2: HPACK thiếu và multipart (`PSIM-99`) | Xong | `test/PSIM-99-update-golden-http2-gaps` | #213 | 2026-12-30 05:11 | 2026-12-30 09:20 | 1 | 0 |
| R1-08a Adapter 4G cho case 1 đến 5 (`PSIM-100`) | Xong | `test/PSIM-100-update-golden-4g-basic-cases` | #205 | 2026-12-30 00:25 | 2026-12-30 01:18 | 1 | 0 |
| R1-08b Adapter 5GS cho case 1 đến 5: N2, N1, N4 (`PSIM-101`) | Xong | `test/PSIM-101-update-golden-5gs-basic-cases` | #206 | 2026-12-30 00:26 | 2026-12-30 01:42 | 1 | 0 |
| R1-08c SBI: bảng operation và notification (`PSIM-102`) | Xong | `test/PSIM-102-update-golden-sbi-names` | #219 | 2026-12-30 10:14 | 2026-12-30 11:07 | 1 | 0 |
| R1-08d Message của di động (`PSIM-103`) | Xong | `test/PSIM-103-update-golden-mobility` | #223 | 2026-12-30 12:24 | 2026-12-30 12:51 | 1 | 0 |
| R1-08e Các trường còn thiếu của Message Record (`PSIM-104`) | Xong | `test/PSIM-104-update-golden-message-record` | #233 | 2026-12-30 16:27 | 2026-12-30 16:52 | 1 | 0 |
| R1-08f Adapter của X2AP và XnAP (`PSIM-105`) | Lùi sang R2 | — | — | — | — | — | — |
| R1-09a Sửa M-2: bỏ bộ lọc dài (`PSIM-106`) | Xong | `perf/PSIM-106-drop-long-frame-filter` | #186 | 2026-12-29 16:29 | 2026-12-29 20:50 | 1 | 0 |
| R1-09b Sửa M-1: tách HTTP/2 không đọc PDML (`PSIM-107`) | Xong | `perf/PSIM-107-split-http2-from-fields` | #209 | 2026-12-30 01:04 | 2026-12-30 07:37 | 1 | 0 |
| R1-09c Sửa M-3: hai làn và chia làn TCP (`PSIM-108`) | Xong | `perf/PSIM-108-split-trace-in-parts` | #215 | 2026-12-30 08:15 | 2026-12-30 08:52 | 1 | 0 |
| R1-09d Sửa M-4: file tạm và giới hạn bộ nhớ (`PSIM-109`) | Xong | `perf/PSIM-109-limit-temporary-files-and-memory` | #218 | 2026-12-30 10:08 | 2026-12-30 11:33 | 1 | 0 |
| R1-09e Đo QR-02 trên file 1 GB (`PSIM-110`) | Xong | `test/PSIM-110-measure-qr-02` | #224 | 2026-12-30 13:04 | 2026-12-30 13:33 | 1 | 0 |
| R1-09f S3 chỉ đọc frame SCTP (`PSIM-227`) | Xong | `perf/PSIM-227-decipher-sctp-frames-only` | #232 | 2026-12-30 15:51 | 2026-12-30 16:40 | 1 | 0 |
| R1-09g S2 đọc trace theo nhiều phần (`PSIM-228`) | Xong | `perf/PSIM-228-probe-in-parts` | #236 | 2026-12-30 17:20 | 2026-12-30 19:58 | 1 | 0 |
| R1-10a Identity graph (`PSIM-111`) | Xong | `test/PSIM-111-update-golden-identity-graph` | #212 | 2026-12-30 02:09 | 2026-12-30 08:50 | 1 | 0 |
| R1-10b Luật kết thúc và luật thay thế (`PSIM-112`) | Xong | `test/PSIM-112-update-golden-identity-lifetime` | #216 | 2026-12-30 09:07 | 2026-12-30 10:09 | 1 | 0 |
| R1-10c Tương quan 5GS qua SBI và PFCP (`PSIM-113`) | Xong | `test/PSIM-113-update-golden-5gs-correlation` | #220 | 2026-12-30 11:29 | 2026-12-30 11:58 | 1 | 0 |
| R1-10d Tương quan khi di động, và đo tương quan (`PSIM-114`) | Xong | `test/PSIM-114-update-golden-mobility-correlation` | #230 | 2026-12-30 13:42 | 2026-12-30 15:28 | 1 | 0 |
| R1-11a Ngôn ngữ signature đầy đủ (`PSIM-115`) | Xong | `feat/PSIM-115-complete-signature-language` | #222 | 2026-12-30 12:14 | 2026-12-30 12:50 | 1 | 0 |
| R1-11b Discriminator và điểm tin cậy (`PSIM-116`) | Xong | `test/PSIM-116-update-golden-confidence` | #226 | 2026-12-30 13:17 | 2026-12-30 14:03 | 1 | 0 |
| R1-11c Tự nhận kiểu đầu vào, xếp hạng instance (`PSIM-117`) | Xong | `feat/PSIM-117-recognize-input-kind` | #231 | 2026-12-30 15:21 | 2026-12-30 15:54 | 1 | 0 |
| R1-11d Đo Detect và chỉnh trọng số (`PSIM-118`) | Xong | `test/PSIM-118-update-golden-detection` | #295 | 2026-12-31 21:00 | 2026-12-31 21:13 | 1 | 0 |
| R1-12a Bind đầy đủ (`PSIM-119`) | Xong | `test/PSIM-119-update-golden-full-binding` | #243 | 2026-12-30 20:48 | 2026-12-30 21:42 | 1 | 0 |
| R1-12b Cổng bind thử của nội dung, đo Bind (`PSIM-120`) | Xong | `feat/PSIM-120-gate-content-by-trial-binding` | #298 | 2026-12-31 21:39 | 2027-01-01 15:36 | 1 | 0 |
| R1-12c Xuất bản nhiều pack (`PSIM-121`) | Xong | `feat/PSIM-121-publish-several-packs` | #245 | 2026-12-30 22:12 | 2026-12-30 23:23 | 1 | 0 |
| R1-12d Gói mang đi (`PSIM-122`) | Xong | `feat/PSIM-122-add-portable-copy` | #251 | 2026-12-31 00:53 | 2026-12-31 07:16 | 1 | 0 |
| R1-13a Danh mục định danh và ánh xạ xác định (`PSIM-123`) | Xong | `feat/PSIM-123-map-subscriber-identifiers` | #235 | 2026-12-30 17:10 | 2026-12-30 19:57 | 1 | 0 |
| R1-13b Lớp một: thay giá trị ở nhãn và ở byte (`PSIM-124`) | Xong | `feat/PSIM-124-mask-message-detail` | #242 | 2026-12-30 20:39 | 2026-12-30 21:42 | 1 | 0 |
| R1-13c Lớp hai: quét mọi cách mã hoá, dịch thời gian (`PSIM-125`) | Xong | `feat/PSIM-125-scan-real-values` | #246 | 2026-12-30 22:13 | 2026-12-30 23:23 | 1 | 0 |
| R1-13d Bật bộ lọc riêng tư ở S9 và ở log (`PSIM-126`) | Xong | `test/PSIM-126-update-golden-filtered-packs` | #248 | 2026-12-30 23:59 | 2026-12-31 00:37 | 1 | 0 |
| R1-13e Lệnh xoá trace (`PSIM-238`) | Xong | `feat/PSIM-238-purge-traces` | #252 | 2026-12-31 01:12 | 2026-12-31 07:53 | 1 | 0 |
| R1-14a Trạng thái duyệt của pack (`PSIM-127`) | Xong | `feat/PSIM-127-review-packs` | #249 | 2026-12-31 00:03 | 2026-12-31 05:50 | 1 | 0 |
| R1-14b Một tài khoản Reviewer, quyền raw, gỡ pack (`PSIM-128`) | Xong | `feat/PSIM-128-check-pack-roles` | #253 | 2026-12-31 06:17 | 2026-12-31 08:19 | 1 | 0 |
| R1-15a Bổ sung kho spec (`PSIM-129`) | Xong | `docs/PSIM-129-extend-spec-sources` | #178 | 2026-12-29 16:05 | 2026-12-29 19:18 | 1 | 0 |
| R1-15b Bộ sinh spec cho ASN.1 (`PSIM-130`) | Xong | `feat/PSIM-130-generate-asn1-spec` | #195 | 2026-12-29 19:35 | 2026-12-30 01:16 | 1 | 0 |
| R1-15c Bộ sinh spec cho OpenAPI (`PSIM-131`) | Xong | `feat/PSIM-131-generate-openapi-spec` | #198 | 2026-12-29 19:47 | 2026-12-30 07:28 | 1 | 0 |
| R1-15d Bộ đọc bảng NAS (`PSIM-132`) | Xong | `feat/PSIM-132-read-nas-tables` | #196 | 2026-12-29 19:39 | 2026-12-30 01:23 | 1 | 0 |
| R1-15e Bộ đọc bảng GTPv2-C, PFCP và Diameter (`PSIM-133`) | Xong | `feat/PSIM-133-read-tlv-tables` | #199 | 2026-12-29 19:49 | 2026-12-30 07:53 | 1 | 0 |
| R1-15f File ghi đè, cờ reviewed, báo cáo thay đổi (`PSIM-134`) | Xong | `feat/PSIM-134-add-spec-overrides` | #214 | 2026-12-30 08:13 | 2026-12-30 08:51 | 1 | 0 |
| R1-15g S8 ghép IE của spec với cây (`PSIM-135`) | Xong | `test/PSIM-135-update-golden-spec-ies` | #277 | 2026-12-31 14:08 | 2026-12-31 14:37 | 1 | 0 |
| R1-16a Nội dung 4g/4a, 4g/1a, 5g/4a, đo công thật (`PSIM-136`) | Xong | `test/PSIM-136-update-golden-first-r1-variants` | #221 | 2026-12-30 11:39 | 2026-12-30 12:27 | 1 | 0 |
| R1-16b Nội dung 5g/1a, 5g/1b (`PSIM-137`) | Xong | `test/PSIM-137-update-golden-5g-registration` | #260 | 2026-12-31 10:23 | 2026-12-31 11:11 | 1 | 0 |
| R1-16c Nội dung 4g/2a, 5g/2a (`PSIM-138`) | Xong | `test/PSIM-138-update-golden-detach` | #261 | 2026-12-31 10:23 | 2026-12-31 11:11 | 1 | 0 |
| R1-16d Nội dung 5a và 9a, hai thế hệ (`PSIM-139`) | Xong | `test/PSIM-139-update-golden-periodic-and-idle-mobility` | #268 | 2026-12-31 11:56 | 2026-12-31 12:34 | 1 | 0 |
| R1-16e Nội dung 6a, hai thế hệ (`PSIM-140`) | Xong | `test/PSIM-140-update-golden-handover` | #272 | 2026-12-31 13:06 | 2026-12-31 13:47 | 1 | 0 |
| R1-16f Nội dung 8a, hai thế hệ (`PSIM-141`) | Xong | `test/PSIM-141-update-golden-handover-with-tracking-area` | #276 | 2026-12-31 14:07 | 2026-12-31 15:48 | 1 | 0 |
| R1-16g Nội dung 7a và 10a, hai thế hệ (`PSIM-142`) | Xong | `test/PSIM-142-update-golden-coverage-loss` | #275 | 2026-12-31 14:01 | 2026-12-31 15:06 | 1 | 0 |
| R1-16h Nội dung 11a, hai thế hệ (`PSIM-143`) | Xong | `test/PSIM-143-update-golden-new-core-node` | #281 | 2026-12-31 15:17 | 2026-12-31 17:36 | 1 | 0 |
| R1-16i Story và lời kể nối giữa các case (`PSIM-144`) | Xong | `feat/PSIM-144-write-story-and-maps` | #290 | 2026-12-31 17:49 | 2026-12-31 20:17 | 1 | 0 |
| R1-17a Lược đồ nhãn, COVERAGE.md, make accuracy (`PSIM-145`) | Xong | `feat/PSIM-145-add-accuracy-labels` | #179 | 2026-12-29 16:07 | 2026-12-29 20:48 | 1 | 0 |
| R1-17b Nhãn của case 1 đến 5 (`PSIM-146`) | Xong | `test/PSIM-146-label-cases-1-to-5` | #288 | 2026-12-31 17:41 | 2026-12-31 18:06 | 1 | 0 |
| R1-17c Nhãn của case 6 đến 11 (`PSIM-147`) | Xong | `test/PSIM-147-label-cases-6-to-11` | #292 | 2026-12-31 17:53 | 2026-12-31 20:34 | 1 | 0 |
| R1-17d Golden mức 3 đến 6 (`PSIM-148`) | Xong | `test/PSIM-148-update-golden-levels-3-to-6` | #302 | 2027-01-01 16:07 | 2027-01-01 16:51 | 1 | 0 |
| R1-18a Phím tắt, zoom, kéo, tải trước (`PSIM-149`) | Xong | `feat/PSIM-149-add-diagram-keyboard` | #181 | 2026-12-29 16:13 | 2026-12-29 20:49 | 1 | 0 |
| R1-18b Gập phase, gập lifeline, nhiều màn hình (`PSIM-150`) | Xong | `feat/PSIM-150-fold-phases-and-lifelines` | #267 | 2026-12-31 11:28 | 2026-12-31 11:49 | 1 | 0 |
| R1-18c Bộ chọn pack và dải outcome (`PSIM-151`) | Xong | `feat/PSIM-151-add-pack-picker` | #270 | 2026-12-31 12:04 | 2026-12-31 12:59 | 1 | 0 |
| R1-18d So sánh 4G và 5GS (`PSIM-152`) | Xong | `feat/PSIM-152-compare-generations` | #274 | 2026-12-31 13:22 | 2026-12-31 14:06 | 1 | 0 |
| R1-18e Xuất SVG, in, tiếp cận, hiệu năng (`PSIM-153`) | Xong | `feat/PSIM-153-export-and-print-diagrams` | #278 | 2026-12-31 14:22 | 2026-12-31 15:24 | 1 | 0 |
| R1-19a Sửa lần mở popup đầu tiên (`PSIM-154`) | Xong | `fix/PSIM-154-open-first-popup-faster` | #177 | 2026-12-29 16:04 | 2026-12-29 19:17 | 1 | 0 |
| R1-19b Câu lý do của No packet và Ciphered (`PSIM-155`) | Xong | `feat/PSIM-155-explain-missing-packets` | #284 | 2026-12-31 16:37 | 2026-12-31 17:21 | 1 | 0 |
| R1-19c Bước nhiều message, message bao ngoài (`PSIM-156`) | Xong | `feat/PSIM-156-step-with-several-messages` | #273 | 2026-12-31 13:19 | 2026-12-31 13:49 | 1 | 0 |
| R1-19d Nhiều data source, so với byte gốc (`PSIM-157`) | Xong | `test/PSIM-157-update-golden-original-bytes` | #279 | 2026-12-31 14:32 | 2026-12-31 16:48 | 1 | 0 |
| R1-19e Tab Spec đầy đủ, thông tin frame, sao chép (`PSIM-158`) | Xong | `feat/PSIM-158-complete-spec-tab` | #280 | 2026-12-31 15:03 | 2026-12-31 16:07 | 1 | 0 |
| R1-20a Bản đồ của hai thế hệ (`PSIM-159`) | Xong | `feat/PSIM-159-draw-home-maps` | #294 | 2026-12-31 20:33 | 2026-12-31 20:56 | 1 | 0 |
| R1-20b Hoạt cảnh của story, bảng case (`PSIM-160`) | Xong | `feat/PSIM-160-animate-story` | #296 | 2026-12-31 21:21 | 2027-01-01 15:35 | 1 | 0 |
| R1-21a Worker và API cho S3 đến S6 (`PSIM-161`) | Xong | `feat/PSIM-161-run-analysis-stages` | #244 | 2026-12-30 22:08 | 2026-12-30 22:45 | 1 | 0 |
| R1-21b Worker và API cho S7 đến S9 (`PSIM-162`) | Xong | `feat/PSIM-162-review-and-publish-by-api` | #255 | 2026-12-31 08:47 | 2026-12-31 09:27 | 1 | 0 |
| R1-21c Studio: tải trace, Probe, Topology Map (`PSIM-163`) | Xong | `feat/PSIM-163-add-studio-upload` | #247 | 2026-12-30 23:26 | 2026-12-31 00:03 | 1 | 0 |
| R1-21d Studio: chọn instance, duyệt, xuất bản (`PSIM-164`) | Xong | `feat/PSIM-164-review-packs-in-studio` | #257 | 2026-12-31 10:03 | 2026-12-31 10:52 | 1 | 0 |
| R1-22a Phép thử bất biến, pipeline nightly (`PSIM-165`) | Xong | `test/PSIM-165-add-invariant-tests` | #305 | 2027-01-01 17:51 | 2027-01-01 18:04 | 1 | 0 |
| R1-22b Đầu cuối cho Viewer (`PSIM-166`) | Xong | `test/PSIM-166-open-viewer-in-two-browsers` | #309 | 2027-01-01 18:43 | 2027-01-02 06:14 | 1 | 0 |
| R1-22c Đầu cuối cho Studio, đo lại QR-02 (`PSIM-167`) | Xong | `test/PSIM-167-run-studio-in-ci` | #311 | 2027-01-01 19:10 | 2027-01-02 06:50 | 1 | 0 |
| R1-23a Gói phát hành, SBOM, licence (`PSIM-168`) | Xong | `build/PSIM-168-complete-release-bundle` | #182 | 2026-12-29 16:22 | 2026-12-29 20:49 | 1 | 0 |
| R1-23b Máy staging thật (`PSIM-169`) | Đang làm | `feat/PSIM-169-add-server-setup` | #307 | 2027-01-01 18:36 | 2027-01-01 21:48 | 1 | — |
| R1-23c Cài prod lần đầu (`PSIM-170`) | Chưa bắt đầu | — | — | — | — | — | — |
| R1-24a Nhận trace thật đầu tiên (`PSIM-171`) | Chưa bắt đầu | — | — | — | — | — | — |
| R1-24b Số đo 4 trên trace thật (`PSIM-172`) | Chưa bắt đầu | — | — | — | — | — | — |
| R1-25a Báo cáo nghiệm thu R1 (`PSIM-173`) | Đang làm | `docs/PSIM-173-draft-r1-acceptance-report` | #317 | 2027-01-02 15:19 | — | 1 | — |
| R1-25b Work package của R2, bản 0.2.0-rc.1 (`PSIM-174`) | Chưa bắt đầu | — | — | — | — | — | — |

Theo Bảng 2, mã và số issue đi cùng thứ tự, trừ R1-06c, R1-09f, R1-09g và R1-13e, vì bốn việc này được thêm sau khi mở R1. `make check` so các mã này với Mục 13 của IMP-PSIM-001: thiếu một mã hoặc thừa một mã thì phép thử trượt. Việc nào phải chờ việc nào nằm ở cột "Chờ" của Mục 13, không ở đây.

**Việc lùi sang R2.** Owner quyết ngày 2027-01-01 lùi R1-08f (adapter của X2AP và XnAP) sang R2. Không biến thể P1 nào cần hai adapter này, và không việc nào của R1 chờ nó, theo Bảng 44 của IMP-PSIM-001.

## Giờ công của nội dung

R1-16a đo công thật cho nội dung, để Owner biết trước công duyệt của R1-16b đến R1-16h. Người soạn là Claude, nên giờ soạn là giờ máy chạy, lấy từ đồng hồ của phiên. Giờ duyệt là giờ của Owner, và chỉ Owner cho được số này.

Bảng 3 nêu hai loại giờ đó. Cách đọc: số phút của Owner là số cho một biến thể. Owner nói số này cho ba biến thể đầu mà không nói rõ là mỗi biến thể hay cả ba, nên cách hiểu "mỗi biến thể" còn chờ Owner xác nhận.

**Bảng 3 - Giờ soạn và giờ duyệt của nội dung**

| Biến thể | Số bước | Giờ soạn | Đọc và phân tích kỹ lần đầu | Đọc nhanh sequence diagram |
|---|---|---|---|---|
| 4g/4a, ngắn | 13 | Tính chung ở dòng "Cả ba" | 20 phút | 5 phút |
| 4g/1a, dài | 31 | Tính chung ở dòng "Cả ba" | 20 phút | 5 phút |
| 5g/4a, 5GS | 16 | Tính chung ở dòng "Cả ba" | 20 phút | 5 phút |
| Cả ba của R1-16a | 60 | 0,4 giờ: đọc spec, soạn, thử trên trace lab, soát và sửa | 60 phút | 15 phút |

Theo Bảng 3, một biến thể cần khoảng 25 phút của Owner, và cả ba cần 75 phút. Nếu số phút là của cả ba, công thật chỉ bằng một phần ba. Owner cho số này ngày 2026-12-31, cùng nhận xét: lời giải thích của từng bước đúng và dễ hiểu, chưa thấy sai sót.

Với cách hiểu trên, mười tám biến thể của R1-16b đến R1-16h cần khoảng 7 giờ rưỡi. R1-16b và R1-16c có bốn biến thể trong số đó, tức là khoảng 1 giờ 40 phút.
