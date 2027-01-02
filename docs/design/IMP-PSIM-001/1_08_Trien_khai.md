# Kế hoạch implement PSIM — Triển khai ứng dụng

## Document Control

| Field | Value |
|---|---|
| Document ID | IMP-PSIM-001 |
| Document Class | Plan |
| Title | Kế hoạch implement cho 4G EPS and 5GS Procedures Visualizer — Triển khai ứng dụng |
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
| Part | 8 of 13 |
| Sections In This Part | §8.1 đến §8.6 |
| Depends On | 1_06 |
| Creation Order | 7 of 13 |
| Parent Document | SAD-PSIM-001 |
| Parent Version | 1.30 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-30 | Author Agent (Claude) | Bản nháp đầu của part này | — | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | R1 có sao lưu và duyệt mức tối thiểu; giới hạn của R1 về key; `psim mcp` ở container `api` | D-5, D-6; P-10, P-11, P-15 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản khi phê duyệt; nội dung part này không đổi | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-25 | Author Agent (Claude) | Tên môi trường `prod`; CI là GitHub Actions; runbook ở `docs/guides/` | QD-8, QD-10, QD-12 | Platform Architect (Hoan) |
| 1.2 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-009 | Platform Architect (Hoan) |
| 1.3 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | R0-18; Owner approval 2026-12-29 | Platform Architect (Hoan) |
| 1.4 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Cổng G0 | Platform Architect (Hoan) |
| 1.5 | 2026-12-30 | Author Agent (Claude) | Mục 8.3: các lệnh cài đặt thật; mục 8.5: thứ tự nâng cấp và lệnh lùi | ADR-PSIM-016, ADR-PSIM-020 | Platform Architect (Hoan) |
| 1.6 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-033 | Platform Architect (Hoan) |
| 1.7 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | TST-PSIM-004 bản 1.1 | Platform Architect (Hoan) |
| 1.8 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-054, Mục 6 | Platform Architect (Hoan) |
| 1.9 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-063, điểm PC-4 | Platform Architect (Hoan) |
| 1.10 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.11 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-070 | Platform Architect (Hoan) |
| 1.12 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Lời văn đề xuất, chưa có ADR; theo ADR-PSIM-079, Mục 4 | Platform Architect (Hoan) |
| 1.13 | 2027-01-02 | Author Agent (Claude) | Mục 8.3: `setup_server.sh` và GUIDE-PSIM-003; mục 8.5: cách cập nhật staging | ADR-PSIM-095 | Platform Architect (Hoan) |

---

## 8. Triển khai ứng dụng

Mục này nêu cách đưa một gói phát hành lên máy chủ và cho nó chạy. Thiết kế triển khai là của SAD chương G.2: một máy chủ on-prem, Docker Compose, theo X-5. Plan thêm trình tự cài đặt lần đầu và việc triển khai theo từng release.

### 8.1 Bốn môi trường

Hệ thống chạy ở bốn môi trường, khác nhau ở dữ liệu được phép có mặt. Bảng 20 nêu chúng. Cách đọc: cột "Dữ liệu được phép" là ranh giới cứng; cột "AI client" áp quy tắc X-8.

**Bảng 20 – Bốn môi trường và dữ liệu được phép**

| Môi trường | Ở đâu | Dữ liệu được phép | Đăng nhập | AI client |
|---|---|---|---|---|
| `dev` | Máy phát triển | Trace lab và trace tổng hợp | Chưa có ở R0; IdP của dev từ R1 | Claude Code |
| CI | GitHub Actions | Phần golden công khai trong dự án | — | Không có |
| `staging` | Một máy chủ nhỏ, không có Internet | Trace lab | OIDC | Model cloud dùng được, vì chỉ có trace lab |
| `prod` | Máy chủ on-prem | Trace thật và trace lab | OIDC | Với trace thật: chỉ model cục bộ, trừ khi Trace Custodian cho phép khác |

Tên `prod` là tên của môi trường mà quyết định D-6 gọi là production. NC-CUDP-008 còn có môi trường `test`; PSIM chưa cần nó, vì CI làm việc đó.

Theo Bảng 20, staging có hai việc. Nó là nơi cài thử mọi gói phát hành trước khi giao. Và nó là nơi Claude Code được nối vào `psim mcp` để thử tính năng AI của R2 mà không chạm trace thật.

### 8.2 Điều kiện trước khi cài

Trước lần cài đầu tiên trên `prod`, bốn nhóm điều kiện sau phải có:

- **Máy chủ.** Linux có Docker Engine và Docker Compose; một phân vùng dữ liệu có mã hoá, gắn ở `/srv/psim/data`. Ví dụ Compose của SAD giới hạn `worker` ở 24 GB bộ nhớ, nên tôi đề xuất máy có từ 32 GB. Số đo 9 của Bảng 33 sẽ xác nhận hoặc sửa con số này.
- **Hạ tầng của tổ chức.** Một IdP theo OIDC, hoặc Keycloak đi kèm; tên miền nội bộ và chứng chỉ TLS; một đích sao lưu, bắt buộc từ R1 theo D-6; và, từ R2, một nơi giữ ngoại tuyến cho khoá riêng của Key Store.
- **Người.** Các vai Admin, Trace Custodian, Reviewer, Content Author và Viewer đã được gán. Theo D-5, vai Reviewer được gán cho đúng một tài khoản, là tài khoản Admin của Anh; công tắc `PSIM_FOUR_EYES` để ở `off`.
- **Quyết định.** Đối chiếu pháp lý OW-01 xong trước khi trace thật đầu tiên vào hệ thống; quyết định PD-01 về quyền xem xong trước khi xuất bản. Bảng 34 ở Mục 11 xếp mọi quyết định và đầu vào theo mốc.

### 8.3 Cài đặt lần đầu

Hình 11 vẽ mười hai bước của lần cài đầu. Cách đọc: đi từ trên xuống; hai hình thoi là hai phép kiểm có thể dừng thủ tục.

**Hình 11 – Mười hai bước cài đặt lần đầu trên máy chủ on-prem**

```mermaid
flowchart TD
  A["1. Chép gói phát hành, kiểm checksum"]
  B["2. Chạy preflight: Docker, dung lượng, cổng, đồng hồ"]
  C{"Preflight đạt?"}
  D["3. Nạp image bằng docker load"]
  E["4. Tạo thư mục dữ liệu và thư mục secret, đặt quyền"]
  F["5. Sinh secret: mật khẩu database, từ R2 thêm cặp khoá của Key Store"]
  G["6. Điền file môi trường"]
  H["7. Khởi động postgres, chạy migration"]
  I["8. Kích hoạt gói nội dung"]
  J["9. Khởi động api, worker và proxy"]
  K["10. Kiểm nhanh: mở Home, chạy một trace lab nhỏ, mở popup"]
  L{"Kiểm nhanh đạt?"}
  M["11. Bật psim backup hằng ngày, chạy psim restore thử trên máy trống"]
  N["12. Mở cho người dùng"]
  X["Dừng: sửa điều kiện, rồi làm lại"]
  A --> B
  B --> C
  C -->|"Có"| D
  C -->|"Không"| X
  D --> E
  E --> F
  F --> G
  G --> H
  H --> I
  I --> J
  J --> K
  K --> L
  L -->|"Có"| M
  L -->|"Không"| X
  M --> N
```

Theo Hình 11, hệ thống chỉ mở cho người dùng, và chỉ nhận trace thật đầu tiên, sau khi một lần phục hồi thử đã đạt. Hai lệnh `psim backup` và `psim restore` là hạng mục N6 của R1. SAD mục G.2.4 nói điều này rõ: một bản sao lưu chưa từng được phục hồi thử là một giả định.

Các lệnh dưới đây ứng với bước 1 đến bước 10. Đường dẫn `/srv/psim` lấy từ ví dụ Compose của SAD; các script nằm trong gói, theo ADR-PSIM-016.

```bash
cd psim-release-<version>                                       # nơi đã chép gói
sha256sum -c CHECKSUMS.sha256                                   # bước 1
sudo ./scripts/preflight.sh /srv/psim                           # bước 2
for file in images/*.tar; do sudo docker load --input "$file"; done   # bước 3
sudo ./scripts/install.sh /srv/psim <tên máy>                   # bước 4, 5, 8 và phần đầu của bước 6
sudo editor /srv/psim/psim.env                                  # bước 6: sửa tham số khi cần
sudo docker compose --env-file /srv/psim/psim.env up --detach --wait   # bước 7 và bước 9
sudo ./scripts/smoke.sh /srv/psim                               # bước 10, phần chạy trên máy chủ
```

Một lần chạy `install.sh` làm nhiều bước của Hình 11. Nó tạo thư mục, sinh secret, tạo `psim.env`, và chép file Compose vào thư mục cài đặt. Nó ghi `COMPOSE_FILE` vào `psim.env`, nên lệnh hằng ngày chỉ cần `--env-file`. Thêm `--keycloak` khi tổ chức chưa có IdP. Máy mới nhận nội dung của gói ngay ở lần chạy này. Máy đã có nội dung thì giữ nguyên, trừ khi người vận hành dùng `--content`. Migration chạy mỗi lần khởi động, trước `api` và `worker`. Phần còn lại của bước 10 là phép thử với trình duyệt, chạy bằng `make e2e` từ máy phát triển. Các phép thử gửi trace cần tài khoản thử, nên chúng bị bỏ qua trên máy chủ thật; `make test-staging` chạy đủ chúng.

Ở bước 6, hai tham số cần có là `PSIM_PUBLIC_URL`, mà `install.sh` điền theo tên máy, và `PSIM_OIDC_ISSUER`. Hai công tắc `PSIM_LIVE_ENABLED` và `PSIM_MCP_ENABLED` ở trạng thái tắt trong một bản cài mới. Danh sách đầy đủ nằm ở Bảng G2-3 của SAD. Việc kích hoạt nội dung là đổi con trỏ `current.json`, theo SAD mục B.7.4. Hướng dẫn đầy đủ cho người vận hành là `README.md` của gói.

Trên Ubuntu 24.04, `setup_server.sh` của gói làm các bước trên bằng một lệnh, gồm cả việc cài Docker và đặt lịch sao lưu. GUIDE-PSIM-003 hướng dẫn cài máy staging từng bước, theo cả hai cách. Lần phục hồi thử của bước 11 vẫn là một việc riêng.

### 8.4 Triển khai theo release

Không phải release nào cũng lên `prod`. Bảng 21 nêu mỗi release được cài ở đâu, và điều gì mới về mặt vận hành. Cách đọc: cột cuối là thứ người vận hành phải học thêm ở release đó.

**Bảng 21 – Triển khai theo release**

| Release | Cài ở đâu | Điều mới về vận hành |
|---|---|---|
| R0 | dev và staging | Chưa có đăng nhập; chỉ có trace lab. Các số đo của Bảng 33 được lấy trên máy chủ staging |
| R1 | `prod`, lần đầu | OIDC và vai; một admin duyệt, kèm audit; privacy filter; static publish; gói mang đi; sao lưu hằng ngày mức tối thiểu, và cảnh báo khi quá 26 giờ không có biên bản mới. Trace thật chỉ vào sau OW-01, PD-01 và một lần phục hồi thử đạt |
| R2 | `prod` | Key Store và sao lưu của nó; gia cố container; phục hồi từng phần, và lịch phục hồi thử mỗi quý; giám sát; `psim mcp` cho AI client |
| R3 | `prod`, thêm `capture-agent` | Phiên live; agent đặt ở điểm bắt gói |

Theo Bảng 21, R1 là lần đầu trace thật có thể vào hệ thống. **Anh đã chốt** điều đó ở D-6, kèm điều kiện sao lưu tối thiểu ngay trong R1. Hai phần khác vẫn chờ hạng mục N4 của R2: Key Store và việc gia cố container. Hệ quả là một giới hạn rõ ràng. Ở R1, `prod` chỉ nhận key log của trace lab. Trace thật có SBI qua TLS, hoặc có NAS mã hoá, chờ tới R2. Trong khoảng đó, tôi đề xuất giữ lượng trace thật ở mức tối thiểu.

### 8.5 Nâng cấp, lùi và sao lưu

Plan không thêm gì vào thiết kế của SAD ở ba việc nâng cấp, lùi và sao lưu; nó chỉ nêu nơi chúng thành việc làm. Danh sách dưới đây có thêm cách cập nhật staging:

- **Nâng cấp** theo thủ tục ở Hình G2-3 của SAD: kiểm trước, nạp image, dừng `api` và cho `worker` xử lý xong job, sao lưu, chạy migration, khởi động, kiểm nhanh. Script `upgrade.sh` của gói phát hành làm đúng trình tự đó. Bốn việc nhỏ của hình chưa có trong script: kiểm image của các bản pin cũ, chạy một trace nhỏ, kiểm chuỗi audit, và ghi audit event.
- **Lùi** là phục hồi bản sao lưu, không phải chạy migration ngược. Lệnh `upgrade.sh --back` làm việc này. Migration của database chỉ đi tới.
- **Cập nhật staging** được làm bằng tay, theo điểm SV-2 của ADR-PSIM-095: chép gói mới sang máy, rồi chạy lại `setup_server.sh`. GitHub Actions không tới được máy này, và không có đường nào từ Internet vào nó. Các lệnh ở GUIDE-PSIM-003, Mục 8.
- **Sao lưu** có mục tiêu mà SAD đề xuất: mất tối đa một ngày dữ liệu, phục hồi trong một ngày làm việc. Phần tối thiểu là N6, ở R1: sao lưu hằng ngày bốn loại dữ liệu, biên bản, `psim restore`, và cảnh báo. Phần đầy đủ là N4, ở R2, với lịch phục hồi thử mỗi quý.

Ba runbook nằm ở `docs/guides/`, mỗi runbook một file `GUIDE-PSIM-<nnn>`. Runbook cài đặt và runbook phục hồi được viết ở R1, cùng N6, vì R1 là lần đầu cần chúng. Runbook nâng cấp được viết cùng N5, ở R2. Cả ba được chạy thử trên staging trước khi dùng.

### 8.6 Nối AI client ở R2

Từ R2, AI client nối vào `psim mcp` qua stdio, bằng SSH hoặc `docker exec -i`; đây là giải pháp Anh đã chốt ở X-6. Đoạn dưới đây là file `.mcp.json` để Claude Code nối vào máy staging:

```json
{
  "mcpServers": {
    "psim": {
      "command": "ssh",
      "args": [
        "-o", "SendEnv=PSIM_MCP_TOKEN",
        "psim-staging",
        "docker", "exec", "-i", "-e", "PSIM_MCP_TOKEN", "psim-api-1",
        "psim", "mcp", "--model-locality", "cloud", "--lang", "vi"
      ],
      "env": { "PSIM_MCP_TOKEN": "${PSIM_MCP_TOKEN}" }
    }
  }
}
```

Ba điểm cần biết về file này:

- **Container là `api`.** Bản 0.1 để trống chỗ này, vì lúc đó tôi hiểu rằng hai hình của SAD nói khác nhau. Đọc đủ SAD thì không có mâu thuẫn: Hình B4-3, Hình G2-1 và mục E.7 đều đặt `psim mcp` trong container `api`, là container không đọc được Trace Vault. Điểm I-9 của Bảng 31 vì vậy đã đóng. Tên `psim-api-1` là tên mà Docker Compose đặt khi dự án có tên `psim`.
- **Khai đúng loại model.** Claude Code dùng model cloud, nên tham số là `--model-locality cloud`. Với tham số này, `list_traces` không liệt kê trace thật chưa được cho phép, theo SAD mục E.7. Trên staging điều đó không đổi gì, vì ở đó chỉ có trace lab.
- **Token không nằm trong file.** File này được commit, nên nó chỉ ghi tên biến môi trường. **Đã tra cứu:** Claude Code thay `${PSIM_MCP_TOKEN}` bằng giá trị của biến trong máy của người chạy, và hỏi trước khi dùng một server khai trong `.mcp.json`. Trên `prod`, tài khoản SSH bị giới hạn ở đúng một lệnh, theo SAD mục G.1.5.

Tóm lại, triển khai là một trình tự mười hai bước trên một máy chủ, với staging đứng trước `prod` ở mọi release. Mục 9 quay về thứ mà mọi release đều chờ: trace.

---

*Hết part 8 of 13. Part kế theo thứ tự đọc: `1_09_Thu_thap_trace.md`.*
