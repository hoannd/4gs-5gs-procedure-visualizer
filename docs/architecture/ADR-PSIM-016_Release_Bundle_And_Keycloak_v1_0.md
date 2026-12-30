# ADR-PSIM-016 Gói phát hành và Keycloak tuỳ chọn

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-016 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-29 |
| Work package | R1-23a (`PSIM-168`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả bảy điểm ngày 2026-12-29 |
| Bản vá của SAD | SAD-PSIM-001 bản 1.20, gom chung cho đợt 1 của R1; văn bản ở Bảng 5 và Hình 2 |

## 1. Bối cảnh

R1-23a làm gói phát hành theo bố cục ở mục 7.2 của IMP-PSIM-001 bản 1.4, thêm danh sách thành phần (SBOM) có gói hệ thống, văn bản licence, và Keycloak tuỳ chọn. Khi viết mã, có bảy điểm mà SAD-PSIM-001 bản 1.18 và IMP chưa nêu, hoặc nêu nhưng mã phải làm khác. Tài liệu này ghi bảy điểm đó. Owner đã duyệt cả bảy điểm ngày 2026-12-29.

Cách tìm ra các điểm: tôi build gói, cài nó lên một máy giả lập không có Internet, thêm Keycloak, nâng cấp, rồi lùi. Mỗi chỗ phải chọn thành một điểm ở đây.

## 2. Quyết định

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

Theo Hình 1, máy mới và máy cũ đi hai đường nhưng cùng kết thúc ở một phép kiểm. Bảng 1 nêu bảy điểm. Cách đọc: cột "SAD hoặc IMP nói" là chữ hiện có; cột "Mã đang làm" là quyết định; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Bảy điểm đã duyệt**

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

## 6. Hệ quả

Phần này ghi sẵn văn bản cần đổi, để người vá tài liệu không phải đoán. Bản vá của SAD đi cùng bản 1.20 chung của đợt 1; pull request của R1-23a không sửa SAD. Bảng 5 nêu bảy chỗ của SAD-PSIM-001. Cách đọc: mỗi dòng là một chỗ; cột cuối là văn bản mới, và nơi đặt nó.

**Bảng 5 - Văn bản cần đổi trong SAD-PSIM-001**

| Mã | Chỗ cần đổi | Văn bản mới |
|---|---|---|
| K-2 | Bảng B6-2, dòng "Xác thực, Keycloak": cột phiên bản và cột ghi chú | "26.8.4" và "Chỉ cần khi tổ chức chưa có IdP. **Đã kiểm** ngày 2026-12-29: chạy được với hệ file chỉ đọc khi image đã được dựng trước bằng `kc.sh build`" |
| K-1 | Bảng B6-4, thêm một dòng cuối | "Syft, dùng để sinh SBOM lúc đóng gói, bản 1.58.0, định dạng SPDX 2.3. Không nằm trong sản phẩm. Wireshark được thêm vào SBOM bằng script, vì nó được biên dịch từ mã nguồn" |
| K-2 | Bảng G2-2, dòng `keycloak`: cột Image | "`psim-keycloak`: Keycloak, đã dựng trước cho PostgreSQL và đường dẫn `/auth`" |
| K-2 | Đoạn ngay sau Bảng G2-2, câu đầu | "Theo Bảng G2-2, có năm image do dự án build: `psim-api`, `psim-worker`, `psim-proxy`, `psim-keycloak` và `psim-agent`." Thêm cuối đoạn: "Khi có Keycloak, container chạy một lần tên `keycloak-database` tạo tài khoản và cơ sở dữ liệu riêng của nó trong `postgres`." |
| K-3 | Bảng G2-3, thêm một dòng sau `PSIM_OIDC_ISSUER` | "`PSIM_ADMIN_NETWORK`, mặc định `127.0.0.1/32`: các mạng được mở trang quản trị và realm `master` của Keycloak. Với mặc định này, không ai mở được" |
| K-3 | Bảng G1-7, dòng `keycloak`: cột Biện pháp riêng | "Ở `/auth/` của cùng tên máy. Proxy chỉ mở trang quản trị và realm `master` cho mạng ở `PSIM_ADMIN_NETWORK`" |
| K-5 | Hình G2-3, các khối B đến F và thứ tự; đoạn ngay sau hình | Xem Hình 2. Trong đoạn sau hình, "ở bước B" thành "ở bước F", và thêm câu: "Lệnh `upgrade.sh --back` làm đường lùi này." |

Theo Bảng 5, chỉ dòng cuối đổi một thủ tục; sáu dòng còn lại thêm hoặc làm rõ. Hình 2 là Hình G2-3 sau khi đổi. Cách đọc: đi từ trên xuống; so với hình cũ, việc sao lưu chuyển từ bước B xuống bước F, sau khi `api` và `worker` đã dừng.

**Hình 2 - Hình G2-3 của SAD sau khi đổi**

```mermaid
flowchart TD
  A["Nhận gói phát hành: image, file Compose, ghi chú, danh mục thành phần"]
  B["Kiểm trước: Docker, dung lượng, cổng, đồng hồ; image của các bản pin cũ còn đủ"]
  C{"Kiểm trước đạt?"}
  D["Nạp image mới vào máy chủ"]
  E["Dừng api, cho worker xử lý xong job đang chạy, rồi dừng"]
  F["Sao lưu cơ sở dữ liệu và cấu hình của bản đang chạy"]
  G["Chạy migration của cơ sở dữ liệu"]
  H["Khởi động api, worker và proxy bản mới"]
  I["Kiểm nhanh: mở một pack, chạy một trace nhỏ, kiểm chuỗi audit"]
  J{"Kiểm nhanh đạt?"}
  K["Xong: ghi audit event của lần nâng cấp"]
  R["Lùi: dùng lại image cũ, phục hồi cơ sở dữ liệu từ bản sao lưu ở bước F"]
  S["Dừng: sửa điều kiện rồi làm lại"]
  A --> B
  B --> C
  C -->|"Có"| D
  C -->|"Không"| S
  D --> E
  E --> F
  F --> G
  G --> H
  H --> I
  I --> J
  J -->|"Có"| K
  J -->|"Không"| R
```

Hình 2 là thiết kế đích. Script hiện chưa làm bốn việc trong hình: kiểm image của các bản pin cũ, chạy một trace nhỏ, kiểm chuỗi audit, và ghi audit event. Hai việc cuối chờ audit log của R1-03b.

Ba điểm K-4, K-6 và K-7 không cần sửa SAD. Chúng chạm hai tài liệu khác, và cần một bản vá riêng:

- **IMP-PSIM-001:** Bảng 17 thêm dòng image `psim-keycloak`. Mục 7.2 thêm `README.md` và `env/images.env`, đổi `keycloak` thành `psim-keycloak`, và ghi rằng `psim-agent` có từ R3. Các lệnh ở mục 8.3 đổi theo Bảng 2 của `deploy/README.md`.
- **NC-PSIM-001:** dòng "Binary" thêm `psim-keycloak`.
