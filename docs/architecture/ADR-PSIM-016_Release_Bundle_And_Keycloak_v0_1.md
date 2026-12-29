# ADR-PSIM-016 Gói phát hành và Keycloak tuỳ chọn

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-016 |
| Version | 0.1 |
| Status | Proposed |
| Date | 2026-12-29 |
| Work package | R1-23a (`PSIM-168`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), chưa duyệt |

## 1. Bối cảnh

R1-23a làm gói phát hành theo bố cục ở mục 7.2 của IMP-PSIM-001 bản 1.4, thêm danh sách thành phần (SBOM) có gói hệ thống, văn bản licence, và Keycloak tuỳ chọn. Khi viết mã, có bảy điểm mà SAD-PSIM-001 bản 1.18 và IMP chưa nêu, hoặc nêu nhưng mã phải làm khác. Tài liệu này ghi bảy điểm đó để Owner quyết định. Chưa điểm nào được coi là đã chốt.

Cách tìm ra các điểm: tôi build gói, cài nó lên một máy giả lập không có Internet, thêm Keycloak, nâng cấp, rồi lùi. Mỗi chỗ phải chọn thành một điểm ở đây.

## 2. Quyết định đề xuất

Phần này nêu đường đi của gói trên máy chủ, rồi nêu từng điểm. Hình 1 vẽ đường đi đó. Cách đọc: đi từ trên xuống; mã K trên mũi tên là điểm ở Bảng 1.

**Hình 1 - Gói phát hành trên máy chủ**

```mermaid
flowchart TD
    B["Gói phát hành"] -->|"K-4"| P["preflight.sh: chỉ xem, không đổi gì"]
    P --> L["docker load từng image"]
    L --> Q{"Máy đã có PSIM?"}
    Q -->|"Chưa"| I["install.sh, có thể kèm Keycloak: K-2, K-3"]
    Q -->|"Có"| U["upgrade.sh: dừng, sao lưu, đổi image: K-5"]
    I -->|"K-6"| S["smoke.sh"]
    U --> S
    S --> R{"Đạt?"}
    R -->|"Có"| D["Mở cho người dùng"]
    R -->|"Không, sau nâng cấp"| W["upgrade.sh --back"]
```

Theo Hình 1, máy mới và máy cũ đi hai đường nhưng cùng kết thúc ở một phép kiểm. Bảng 1 nêu bảy điểm. Cách đọc: cột "SAD hoặc IMP nói" là chữ hiện có; cột "Mã đang làm" là đề xuất; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Bảy điểm chờ Owner duyệt**

| Mã | SAD hoặc IMP nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| K-1 | Cần SBOM; không nêu công cụ và định dạng | Syft 1.58.0, ghim bằng SHA-256; định dạng SPDX 2.3. Script tự thêm Wireshark vào SBOM của `psim-worker`, vì Wireshark được biên dịch từ mã nguồn nên Syft không thấy nó. Có thêm `psim-web` cho thư viện JavaScript | Dễ |
| K-2 | Bảng G2-2: dự án build bốn image; Keycloak dùng image gốc | Thêm image `psim-keycloak`, dựng từ Keycloak 26.8.4. Image gốc ghi lại file chương trình ở lần khởi động đầu, nên không chạy được với hệ file chỉ đọc của Bảng G1-7 | Dễ |
| K-3 | Trang quản trị chỉ mở cho mạng quản trị; không nêu địa chỉ | Keycloak ở `/auth/` của cùng tên máy. Tham số mới `PSIM_ADMIN_NETWORK`; mặc định không ai mở được trang quản trị và realm `master` | Khó hơn khi đã có client |
| K-4 | Mục 7.2: bố cục của gói | Đúng bố cục đó, thêm `README.md` và `env/images.env`; chưa có `psim-agent`, vì nó thuộc R3. Bộ cài của staging nay là một bản nháp của gói, cùng bố cục | Dễ |
| K-5 | Hình G2-3: sao lưu trước, rồi nạp image và dừng worker | Dừng `api` và `worker` trước, rồi mới sao lưu, để bản sao có mọi thay đổi. Có thêm `upgrade.sh --back` cho đường lùi | Dễ |
| K-6 | Mục 8.3 của IMP: kích hoạt nội dung là một bước riêng | Máy mới nhận nội dung của gói. Máy đã có nội dung thì giữ nguyên, trừ khi người vận hành dùng `--content` | Dễ |
| K-7 | Mục 8.3 của IMP: mỗi lệnh Compose trỏ tới file trong gói | `install.sh` chép file Compose vào thư mục cài đặt và ghi `COMPOSE_FILE` vào `psim.env`. Lệnh hằng ngày chỉ cần `--env-file` | Dễ |

Theo Bảng 1, hai điểm đáng đọc kỹ nhất là K-2 và K-3. K-2 thêm một image mà dự án phải build lại khi Keycloak có bản vá. K-3 đặt địa chỉ của bên phát hành token, và địa chỉ đó đi vào cấu hình của mọi client.

## 3. Các phương án khác

Bảng 2 nêu phương án đã xét cho ba điểm có nhiều hơn một cách làm hợp lý.

**Bảng 2 - Phương án khác cho K-1, K-2 và K-3**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| K-1 | Định dạng CycloneDX | Cũng dùng được, và Syft ghi được cả hai. SPDX hợp hơn với việc rà soát licence, là việc đang cần |
| K-2 | Image gốc, với hệ file ghi được | Trái với Bảng G1-7, và lần khởi động nào cũng phải dựng lại chương trình |
| K-3 | Một tên máy riêng cho Keycloak | Cần thêm một tên miền và một chứng chỉ của tổ chức |

Theo Bảng 2, các lựa chọn cùng theo một hướng: giữ biện pháp gia cố của SAD, và không đòi thêm gì ở hạ tầng của tổ chức.

## 4. Kết quả đã kiểm

Bảng 3 nêu số thành phần trong SBOM của từng image, đếm trên gói nháp ngày 2026-12-29. Cách đọc: cột "Gói hệ thống" là gói của Ubuntu, Debian, Alpine hoặc Red Hat; cột cuối đếm số dòng trong `licenses/SUMMARY.tsv` mà thành phần không tự khai licence ở dạng công cụ đọc được.

**Bảng 3 - Thành phần của từng image**

| Image | Gói hệ thống | Thư viện của ứng dụng | Không tự khai licence |
|---|---|---|---|
| `psim-api` | 92 | 34 của Python | 18 trên 128 |
| `psim-worker` | 105 | 33 của Python, cùng Wireshark 4.6.11 | 25 trên 141 |
| `psim-proxy` | 32 | 149 của Go; 15 của JavaScript ở `psim-web` | 149 trên 182 |
| `postgres` | 148 | 4 của Go | 19 trên 153 |
| `psim-keycloak` | 44 | 517 của Java | 228 trên 550 |

Theo Bảng 3, image nào cũng có gói hệ thống trong SBOM. Chỗ còn trống là licence của thư viện Go trong `psim-proxy` và của thư viện Java trong `psim-keycloak`: SBOM có tên và phiên bản của chúng, nhưng người rà soát pháp lý phải tra licence ở nguồn.

`make test-staging` cài gói lên một máy giả lập không có Internet và kiểm tám việc: checksum, preflight, cài mới, thêm Keycloak vào một database đã có dữ liệu, nâng cấp, lùi, quyền vào trang quản trị của Keycloak, và phép thử khói qua trình duyệt với hai trace lab. Phép thử chưa chứng minh được hai điều: việc nâng cấp giữa hai phiên bản khác nhau, vì nó nâng cấp lên chính bản đó; và cách chạy trên máy staging thật, là việc của R1-23b.

## 5. Giới hạn của bản này

Bảng 4 nêu những gì gói chưa làm. Cách đọc: cột cuối là nơi xử lý.

**Bảng 4 - Giới hạn và nơi xử lý**

| Giới hạn | Hệ quả | Xử lý ở |
|---|---|---|
| Keycloak chưa có realm, vai và client của PSIM | Bật Keycloak chưa làm PSIM đòi đăng nhập | R1-03c |
| Bản sao lưu của `upgrade.sh` chỉ có database và cấu hình | Không thay cho sao lưu hằng ngày; `data/` không nằm trong bản sao | R1-04a |
| Chưa quyết cách cung cấp mã nguồn của các phần GPL và LGPL | Chưa đưa gói ra ngoài tổ chức được, theo mục B.6.4 của SAD | Pháp chế và Owner |
| Không nâng cấp được từ gói 0.1.0, vì bố cục cũ khác | Cài mới. Theo ghi chép của dự án, chưa có máy thật nào cài 0.1.0 | Không cần |
| `smoke.sh` không chạy trace | Phép thử với trace là `make e2e` từ máy phát triển | R1-23b |

Theo Bảng 4, giới hạn quan trọng nhất là chưa có đăng nhập. Vì vậy API vẫn từ chối trace thật, như ở R0.

## 6. Hệ quả nếu được duyệt

SAD-PSIM-001 cần sửa Bảng B6-2, Bảng B6-4, Bảng G2-2, Bảng G2-3 và Hình G2-3. IMP-PSIM-001 cần sửa Bảng 17, mục 7.2 và các lệnh ở mục 8.3. NC-PSIM-001 cần thêm `psim-keycloak` vào danh sách image. Bản vá của ba tài liệu là một pull request riêng, sau khi Owner duyệt.
