# Kế hoạch implement PSIM — Build và đóng gói

## Document Control

| Field | Value |
|---|---|
| Document ID | IMP-PSIM-001 |
| Document Class | Plan |
| Title | Kế hoạch implement cho 4G EPS and 5GS Procedures Visualizer — Build và đóng gói |
| Short Name | Kế hoạch implement PSIM |
| Version | 1.13 |
| Status | Approved |
| Date | 2027-01-02 |
| Classification | Public |
| Phase | — *(chưa xác định; dự án chưa có mô hình phase)* |
| Abstraction Level | — *(chưa xác định; dự án chưa có khung abstraction level)* |
| Owner | Platform Architect (Hoan) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan) |
| Writing Convention | Tiếng Việt kỹ thuật, câu ngắn; thuật ngữ 3GPP và tên công cụ giữ nguyên tiếng Anh |
| Naming Convention | Long Document Structuring Method v0.1; quy tắc tên file ở `0_00_Khung_quan_tri.md` |
| Revision Method | patch-don't-rewrite |
| Part | 7 of 13 |
| Sections In This Part | §6.1 đến §7.3 |
| Depends On | 1_04, 1_05 |
| Creation Order | 6 of 13 |
| Parent Document | SAD-PSIM-001 |
| Parent Version | 1.30 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-30 | Author Agent (Claude) | Bản nháp đầu của part này | — | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Dockerfile hai stage đã chạy thử; digest của image ở `run.json`; quy tắc của `engine_rev`; cách làm gói mang đi | P-05; SAD 0.2 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản khi phê duyệt; nội dung part này không đổi | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-25 | Author Agent (Claude) | GitHub Actions và bốn pipeline; image `runtime-wireshark` và `psim-proxy`; Dockerfile ở `deploy/images/`; `uv sync --locked`, `pylock.toml`; tag trên release branch | QD-5, QD-7, QD-8, QD-10 | Platform Architect (Hoan) |
| 1.2 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-009 | Platform Architect (Hoan) |
| 1.3 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | R0-18; Owner approval 2026-12-29 | Platform Architect (Hoan) |
| 1.4 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Cổng G0 | Platform Architect (Hoan) |
| 1.5 | 2026-12-30 | Author Agent (Claude) | Bảng 17: image `psim-keycloak`; mục 7.2: bố cục thật của gói | ADR-PSIM-016, ADR-PSIM-020 | Platform Architect (Hoan) |
| 1.6 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-033 | Platform Architect (Hoan) |
| 1.7 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | TST-PSIM-004 bản 1.1 | Platform Architect (Hoan) |
| 1.8 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-054, Mục 6 | Platform Architect (Hoan) |
| 1.9 | 2026-12-31 | Author Agent (Claude) | Mục 7.1: tuỳ chọn của gói mang đi bỏ mọi IE khỏi các Spec Entry | ADR-PSIM-063, điểm PC-4 | Platform Architect (Hoan) |
| 1.10 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.11 | 2026-12-31 | Author Agent (Claude) | Mục 6.2: năm pipeline, các bước chạy song song, lúc chạy của bước 7 | ADR-PSIM-070 | Platform Architect (Hoan) |
| 1.12 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Lời văn đề xuất, chưa có ADR; theo ADR-PSIM-079, Mục 4 | Platform Architect (Hoan) |
| 1.13 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095 | Platform Architect (Hoan) |

---

## 6. Build source code

Mục này nêu build ra những gì, bằng lệnh nào, và theo thứ tự nào trong CI. Điều quan trọng nhất của mục là tính tái lập: Decode Manifest ghi phiên bản của bộ giải mã và số `engine_rev`, nên một bản build phải nói được chính xác nó chứa gì.

### 6.1 Sản phẩm của việc build

Bảng 17 liệt kê tám sản phẩm. Cách đọc: cột "Ghi chú" nêu điều khác thường của sản phẩm đó; ba image đầu của dự án và cách đóng frontend vào `proxy` là theo SAD mục G.2.2.

**Bảng 17 – Tám sản phẩm của việc build**

| Sản phẩm | Build từ | Lệnh | Ghi chú |
|---|---|---|---|
| Image `runtime-wireshark` | Mã nguồn Wireshark của bản pin | `make image-wireshark` | Hai stage: stage build có trình biên dịch, stage chạy chỉ có thư viện. Chỉ build lại khi đổi bản pin; các image khác dùng lại từ cache |
| Image `psim-worker` | `runtime-wireshark`, các gói Python, `nas-decipher` | `make images` | `nas-decipher` nằm ở một môi trường ảo riêng trong image |
| Image `psim-api` | Các gói Python | `make images` | Không có Wireshark |
| Image `psim-agent` | `runtime-wireshark`, chỉ giữ `dumpcap` | `make images` | Cần từ R3 |
| Image `psim-proxy` | Caddy hoặc Nginx, cùng bản build của `apps/web` | `make images` | Frontend không có container riêng |
| Image `psim-keycloak` | Keycloak của bản pin, dựng trước bằng `kc.sh build` | `make images` | Tuỳ chọn, cho tổ chức chưa có IdP. Image gốc không chạy được với hệ file chỉ đọc |
| Gói nội dung | Thư mục `content/` | `make content-build` | Mang một `content_rev` |
| Lược đồ và kiểu | `psim_core.model` | `make schemas` | CI kiểm rằng file sinh ra không lệch với file đã commit |

Theo Bảng 17, image `runtime-wireshark` là gốc của mọi thứ nhạy với phiên bản. Tôi đề xuất build nó từ mã nguồn, không dùng gói của bản phân phối. Lý do: Ubuntu 24.04 đi kèm dòng 4.2, và một kho gói ngoài không giữ nguyên một bản vá. Đoạn dưới đây là Dockerfile của image đó:

```dockerfile
# deploy/images/base/runtime-wireshark/Dockerfile
FROM ubuntu:24.04 AS build
ARG WIRESHARK_URL
ARG WIRESHARK_SHA256
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential cmake ninja-build curl ca-certificates xz-utils flex python3 \
    libglib2.0-dev libpcap-dev libgcrypt20-dev libc-ares-dev libnghttp2-dev \
    libpcre2-dev libxml2-dev libspeexdsp-dev zlib1g-dev libbrotli-dev
RUN curl -fsSL -o ws.tar.xz "${WIRESHARK_URL}" \
 && echo "${WIRESHARK_SHA256}  ws.tar.xz" | sha256sum -c - \
 && mkdir src && tar -xf ws.tar.xz -C src --strip-components=1
RUN cmake -S src -B build -G Ninja -DCMAKE_BUILD_TYPE=Release \
      -DBUILD_wireshark=OFF -DBUILD_sharkd=ON -DCMAKE_INSTALL_PREFIX=/opt/wireshark \
 && cmake --build build && cmake --install build

FROM ubuntu:24.04 AS runtime
RUN apt-get update && apt-get install -y --no-install-recommends \
    libglib2.0-0t64 libpcap0.8t64 libgcrypt20 libcares2 libnghttp2-14 \
    libpcre2-8-0 libxml2 libspeexdsp1 zlib1g libbrotli1 \
 && rm -rf /var/lib/apt/lists/*
COPY --from=build /opt/wireshark /opt/wireshark
ENV PATH=/opt/wireshark/bin:$PATH LD_LIBRARY_PATH=/opt/wireshark/lib
RUN tshark --version && sharkd --version && mergecap --version
```

**Đã kiểm** ngày 2026-12-25, trên máy bốn nhân. Cả hai stage build xong từ image `ubuntu:24.04` sạch. Bước biên dịch mất khoảng bốn phút, và image cuối chiếm khoảng 400 MB. Trong image cuối, `tshark` báo đúng 4.6.11 với đủ thư viện của Bảng 11, `sharkd` nạp được một trace, và một trace TLS 1.2 cùng TLS 1.3 mở được bằng key log. Có một điểm khác với file ở trên: trong phép thử, mã nguồn là bản nén của tag `v4.6.11` trên GitLab, được chép vào thay cho bước `curl`, vì môi trường soạn thảo không ra được trang tải của Wireshark. Bước tải và so SHA-256 vì vậy chưa được chạy.

Ba điều cần nhớ về file này:

- **Hai thư viện dễ quên.** `libxml2-dev` và `libspeexdsp-dev` là bắt buộc với 4.6.11 khi build sharkd. Bản 0.1 thiếu cả hai, nên không qua được bước configure.
- **Thư viện tuỳ chọn không báo lỗi khi thiếu.** Thiếu nghttp2 thì bản build vẫn thành công, nhưng header của HTTP/2 không được giải nén, và mọi pack của SBI sai theo. Vì vậy `make doctor` đọc danh sách thư viện trong `tshark --version` và so với Bảng 11.
- **Địa chỉ và mã băm nằm ở `deploy/versions.env`.** Trang tải của Wireshark có một file chữ ký ghi SHA-256 của mỗi bản. Chép giá trị từ đó khi khởi tạo repo; plan này không ghi giá trị, vì một mã băm chép qua nhiều tay không còn đáng tin.

### 6.2 Các bước build trong CI

Hình 9 vẽ tám bước của CI. Cách đọc: đi từ trái sang phải; bước sau chỉ chạy khi bước trước đạt. Trong `ci`, các bước 4 đến 7 chạy song song để giảm thời gian chờ.

**Hình 9 – Tám bước build và kiểm trong CI**

```mermaid
flowchart LR
  A["1. check<br/>format, lint, kiểu, luật import"]
  B["2. test đơn vị<br/>pytest và Vitest"]
  C["3. image<br/>runtime-wireshark từ cache, rồi worker, api, proxy"]
  D["4. test thành phần<br/>adapter với công cụ thật"]
  E["5. golden<br/>hồi quy pipeline và bất biến"]
  F["6. nội dung<br/>validate, build, bind thử"]
  G["7. đầu cuối<br/>Playwright trên stack"]
  H["8. gói<br/>bundle, SBOM, checksum"]
  A --> B
  B --> C
  C --> D
  D --> E
  E --> F
  F --> G
  G --> H
```

Theo Hình 9, các bước rẻ và nhanh đứng trước: một lỗi format không nên phải chờ một lần build image mới lộ ra. Mọi bước dùng đúng lệnh `make` mà Anh và Claude Code chạy trên máy phát triển.

Bảng 18 nêu khi nào mỗi bước chạy. Cách đọc: cột "Chặn merge" cho biết bước đó có là điều kiện của một pull request hay không.

**Bảng 18 – Tám bước của CI: khi nào chạy và chặn gì**

| Bước | Chạy khi | Chặn merge |
|---|---|---|
| 1. check | Mọi pull request | Có |
| 2. test đơn vị | Mọi pull request | Có |
| 3. image | Pull request chạm mã hoặc `deploy/` | Có |
| 4. test thành phần | Pull request chạm `psim_adapters` hoặc `tools/` | Có |
| 5. golden | Pull request chạm pipeline hoặc `content/` | Có |
| 6. nội dung | Pull request chạm `content/` | Có |
| 7. đầu cuối | Mọi pull request, trừ khi chỉ sửa tài liệu; phần cài đặt chỉ khi `deploy/`, migration hoặc lockfile đổi; và hằng đêm | Có |
| 8. gói | Khi gắn tag trên release branch | Không |

Theo Bảng 18, CI chỉ chạy phần golden công khai trong dự án. Phần riêng, trên trace thật, chạy trên hệ thống on-prem và không thể là điều kiện chặn của CI; đây là thiết kế của SAD mục G.3.2. Hệ CI là GitHub Actions, theo QD-8. Tám bước nằm trong năm pipeline `ci`, `pull-request`, `nightly`, `release` và `manual`; NC-PSIM-001 Bảng 8 nêu tên từng job. Pipeline `ci` còn có hai việc mà tám bước này không có: kiểm tên nhánh cùng commit, và quét bí mật, thư viện và mã.

### 6.3 Giữ cho bản build tái lập được

Năm quy tắc sau giữ cho hai lần build từ cùng một commit cho cùng một kết quả:

- **Lockfile.** Repo có ba lockfile: `uv.lock` ở gốc, `uv.lock` của `tools/nas-decipher`, và `package-lock.json` của `apps/web`. CI dùng `uv sync --locked` và `npm ci`. Lệnh đầu trượt khi `uv.lock` không khớp `pyproject.toml`. Gói phát hành có thêm `pylock.toml`, xuất từ `uv.lock`.
- **Ba thành phần pin bằng tay.** Wireshark, pycrate và CryptoMobile được ghi ở `deploy/versions.env`, và đi vào Decode Manifest. Đây là theo SAD mục B.6.2. CryptoMobile không có trên PyPI, nên được build từ mã nguồn ở một commit được pin.
- **Image theo digest.** File Compose của bản phát hành trỏ tới digest của image, không trỏ tới tag. Digest đổi ở mỗi lần build, kể cả khi mã không đổi; vì vậy nó được ghi vào `run.json` của mỗi lần chạy, và không nằm trong Decode Manifest.
- **`engine_rev` là một số nguyên trong mã.** Có ba số: một cho S2 đến S4, một cho S5, một cho S6, theo SAD mục B.5.6. Pull request nào đổi cách tính kết quả của các stage đó thì tăng số tương ứng. CI giúp phát hiện chỗ quên: hồi quy golden cho kết quả khác mà `engine_rev` không đổi thì bước 5 trượt.
- **Đổi bản pin là một work package riêng.** Skill `pin-upgrade` chạy hồi quy trên golden. Khác biệt ở nhãn hiển thị là khác biệt mềm và đi vào báo cáo; mọi khác biệt khác là lỗi cho tới khi Anh quyết định khác.

Tóm lại, build có một gốc nhạy với phiên bản là `runtime-wireshark`, và tám bước mà bước nào cũng chạy được trên máy phát triển bằng cùng lệnh `make`. Mục 7 gom các sản phẩm này thành gói.

---

## 7. Đóng gói ứng dụng

Mục này nêu sản phẩm build được gom thành gói ra sao để đưa tới một máy chủ không có Internet. Nó dựa trên SAD mục G.2: tổ chức cần một cách đưa image vào máy chủ mà không cần Internet, và một bản phát hành gồm image, file Compose, ghi chú và danh mục thành phần.

### 7.1 Ba loại gói

Bảng 19 nêu ba loại gói. Cách đọc: mỗi loại có một vòng đời riêng; gói nội dung đổi thường xuyên hơn gói phát hành nhiều lần.

**Bảng 19 – Ba loại gói của dự án**

| Gói | Chứa | Dùng khi | Nguồn |
|---|---|---|---|
| Gói phát hành | Image, file Compose, file môi trường mẫu, ghi chú, danh mục thành phần | Cài đặt và nâng cấp máy chủ | Theo SAD, mục G.2.6 |
| Gói nội dung | Scenario Pack, signature, adapter và Spec Entry đã build, mang một `content_rev` | Cập nhật nội dung mà không ngừng dịch vụ | Theo SAD, mục G.2.1 |
| Gói mang đi | Bản xuất bản tĩnh, mở được trên máy không có mạng | Người học xem offline | Theo SAD, tiêu chí của R1 ở Bảng G3-8 |

Theo Bảng 19, chỉ gói phát hành chứa mã chạy. Gói nội dung được kích hoạt bằng việc đổi một con trỏ, nên người xem thấy bản mới ở lần tải lại kế tiếp. Về gói mang đi, SAD mục B.7.4 đã nêu cách làm: nén static publish root cùng bản build của frontend. Lệnh đóng gói chỉ lấy pack ở chế độ `pseudonymized`, và có tuỳ chọn bỏ mọi IE khỏi các Spec Entry khi câu hỏi bản quyền PD-02 chưa có câu trả lời. Nó là một phần của hạng mục E12.

### 7.2 Bố cục của gói phát hành

Sơ đồ dưới đây là bố cục tôi đề xuất cho gói phát hành. Cách đọc: `manifest.json` là file đọc đầu tiên; nó nói gói chứa gì và được build từ đâu.

```text
psim-release-<version>/
├── manifest.json          # version, commit, digest của image, ba bản pin, content_rev đi kèm
├── CHECKSUMS.sha256
├── README.md              # cách cài, nâng cấp và lùi
├── RELEASE_NOTES.md
├── images/                # psim-api, psim-worker, psim-proxy, postgres, psim-keycloak; từ R3 thêm psim-agent
├── compose/               # compose.yaml, compose.keycloak.yaml, compose.agent.yaml
├── env/
│   ├── psim.env.example   # các tham số của Bảng G2-3 trong SAD
│   └── images.env         # tên và digest của từng image
├── content/               # gói nội dung mặc định
├── sbom/                  # danh mục thành phần của từng image
├── licenses/              # văn bản licence của third party
├── pylock.toml            # danh sách thư viện Python theo PEP 751
└── scripts/               # preflight.sh, install.sh, upgrade.sh, smoke.sh
```

Hình 10 vẽ đường đi từ một tag tới một gói đã kiểm. Cách đọc: đi từ trên xuống; hình thoi là phép kiểm cuối trước khi giao.

**Hình 10 – Từ tag phát hành tới gói đã kiểm**

```mermaid
flowchart TB
  TAG["Gắn tag rc, rồi tag phát hành, trên release branch"]
  CI["CI chạy đủ tám bước"]
  IMG["Image mang version và digest"]
  CNT["Gói nội dung với content_rev"]
  SB["SBOM và văn bản licence"]
  BND["Gói phát hành<br/>một thư mục, nén thành một file"]
  CHK["Checksum, và chữ ký nếu tổ chức yêu cầu"]
  STG["Cài thử trên máy staging không có Internet"]
  OK{"Kiểm nhanh đạt?"}
  REL["Giao cho người vận hành"]
  FIX["Sửa, rồi build lại từ tag mới"]
  TAG --> CI
  CI --> IMG
  CI --> CNT
  CI --> SB
  IMG --> BND
  CNT --> BND
  SB --> BND
  BND --> CHK
  CHK --> STG
  STG --> OK
  OK -->|"Có"| REL
  OK -->|"Không"| FIX
  FIX --> TAG
```

Release branch có tên `release/<major>.<minor>`, ví dụ `release/0.1`. Nó được cắt từ `main` ở tag `v0.1.0-rc.1`. Tag `v0.1.0` nằm trên chính nhánh đó.

Theo Hình 10, một gói chỉ được giao sau khi đã được cài thử trên một máy không có Internet. Phép thử đó bắt được loại lỗi mà CI không thấy: một image thiếu trong gói, hoặc một bước cài đặt lặng lẽ cần mạng.

### 7.3 Version, lưu giữ image và licence

Ba quy tắc đi cùng việc đóng gói:

- **Version.** Tôi đề xuất version dạng ba số: R0 là dòng 0.1, R1 là dòng 0.2, R2 là 1.0, và R3 đến R5 là 1.1 đến 1.3. Số thứ ba tăng theo bản vá.
- **Giữ image của bản pin cũ.** Một Decode Manifest ghi phiên bản của các công cụ và `engine_rev`. Với mỗi tổ hợp còn manifest dùng tới, ít nhất một image được giữ lại; nếu không, lời hứa tái lập của QR-03 không giữ được cho trace cũ. `run.json` cho biết digest của image đã chạy. Đây là theo SAD mục G.2.4.
- **Licence.** Image `psim-worker` chứa Wireshark và CryptoMobile, là hai thành phần mang licence GPL. SAD mục B.6.4 yêu cầu pháp chế của Anh xác nhận trước khi hệ thống được phân phối ra ngoài tổ chức. Tôi không phải luật sư; thư mục `licenses/` và `sbom/` là phần chuẩn bị kỹ thuật, không phải là ý kiến pháp lý.

Tóm lại, có ba loại gói với ba vòng đời, và gói phát hành tự mô tả qua `manifest.json`. Mục 8 dùng gói đó để cài đặt.

---

*Hết part 7 of 13. Part kế theo thứ tự đọc: `1_08_Trien_khai.md`.*
