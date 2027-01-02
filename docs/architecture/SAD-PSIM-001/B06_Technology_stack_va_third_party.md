# Giải pháp kiến trúc chi tiết — Technology stack và third party

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Technology stack và third party |
| Version | 1.30 |
| Status | Approved |
| Date | 2027-01-02 |
| Classification | Public |
| Phase | — *(chưa xác định; dự án chưa có mô hình phase)* |
| Abstraction Level | — *(chưa xác định; dự án chưa có khung abstraction level)* |
| Owner | Platform Architect (Hoan) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan) |
| Writing Convention | Tiếng Việt kỹ thuật, câu ngắn; thuật ngữ 3GPP và tên công cụ giữ nguyên tiếng Anh |
| Naming Convention | Long Document Structuring Method v0.1; quy tắc tên file ở `00_Khung_quan_tri.md` |
| Revision Method | patch-don't-rewrite |
| Part | 9 of 50 |
| Sections In This Part | §B.6.1 đến §B.6.6 |
| Depends On | B01, B02 |
| Creation Order | 7 of 50 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của part | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Ghim Wireshark 4.6.11, xét 5.0 ở G0; thêm `ruamel.yaml` | D-4; D-2: K-05 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản khi phê duyệt; nội dung part này không đổi | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-25 | Author Agent (Claude) | Python 3.14; cột port theo tên mới; `NasCodec` không còn, vì pycrate nằm sau port `ForDecipheringNASMessages` | QD-3, QD-9; K-10 | Platform Architect (Hoan) |
| 1.2 | 2026-12-25 | Author Agent (Claude) | Thêm psycopg vào Bảng B6-2, Bảng B6-3 và mục B.6.4; nêu cách khoá bản Procrastinate | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.3 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-005 | Platform Architect (Hoan) |
| 1.4 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-004 | Platform Architect (Hoan) |
| 1.5 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-007 | Platform Architect (Hoan) |
| 1.6 | 2026-12-28 | Author Agent (Claude) | Bảng B6-2: TypeScript ở dòng 6.0.x, vì `typescript-eslint` chưa nhận bản 7 | ADR-PSIM-006 | Platform Architect (Hoan) |
| 1.7 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-002 | Platform Architect (Hoan) |
| 1.8 | 2026-12-28 | Author Agent (Claude) | Hình B6-1 và Bảng B6-3: proxy là Caddy | ADR-PSIM-009 | Platform Architect (Hoan) |
| 1.9 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-010 | Platform Architect (Hoan) |
| 1.10 | 2026-12-28 | Author Agent (Claude) | Bảng B6-3 và mục B.6.4: `nas-decipher` theo GPL-2.0-only; không build `pycomp128` | ADR-PSIM-003 | Platform Architect (Hoan) |
| 1.11 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-012 | Platform Architect (Hoan) |
| 1.12 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-008 | Platform Architect (Hoan) |
| 1.13 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013, T-1 | Platform Architect (Hoan) |
| 1.14 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013 | Platform Architect (Hoan) |
| 1.15 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-014 | Platform Architect (Hoan) |
| 1.16 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-015 | Platform Architect (Hoan) |
| 1.17 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.18 | 2026-12-29 | Author Agent (Claude) | Bản pin của R1 giữ 4.6.11 | Cổng G0 | Platform Architect (Hoan) |
| 1.19 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | K-07, K-09, K-10 | Platform Architect (Hoan) |
| 1.20 | 2026-12-30 | Author Agent (Claude) | Bảng B6-2: phiên bản của Keycloak; Bảng B6-4: Syft | ADR-PSIM-016, 017, 019, 020, 024, 025 | Platform Architect (Hoan) |
| 1.21 | 2026-12-30 | Author Agent (Claude) | `oauth4webapi`, PyJWT; phạm vi dùng của pycrate | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | Thêm `@noble/hashes` 2.5.1 vào Bảng B6-2 và B6-3 | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Mục B.6.4: licence của mã dự án là Apache-2.0 | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Bảng B6-4: dòng axe-core | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## B.6 Technology stack và third party

Chương này chỉ rõ công nghệ và bên thứ ba mà hệ thống dùng. Anh đã chốt stack ở X-5, theo Bảng 3 của ASB-PSIM-001. Chương này không đổi lựa chọn đó; nó thêm phiên bản, licence, rủi ro và cách nâng cấp.

### B.6.1 Tiêu chí lựa chọn

Mỗi lựa chọn trong stack được xét theo năm tiêu chí. Nêu tiêu chí trước giúp Anh kiểm từng lựa chọn mà không phải đoán lý do.

Bảng B6-1 liệt kê năm tiêu chí. Cách đọc: cột "Nguồn" dẫn về yêu cầu hoặc ràng buộc ở chương A.4.

**Bảng B6-1 – Tiêu chí lựa chọn công nghệ**

| Mã | Tiêu chí | Nguồn |
|---|---|---|
| T1 | Chạy được on-prem, cài được ngoại tuyến | CR-01 |
| T2 | Ít thành phần phải vận hành | QR-07 |
| T3 | Gần hệ sinh thái Wireshark và 3GPP | FR-05, FR-12 |
| T4 | Mã nguồn mở, licence rõ ràng | CR-02 |
| T5 | Thay được mà không sửa lõi | N5, QR-06 |

Theo Bảng B6-1, T2 và T5 kéo theo hai hướng ngược nhau: ít thành phần, nhưng mỗi thành phần phải thay được. Kiến trúc hexagonal ở chương B.4 giải quyết việc này: mỗi công nghệ nằm sau một port.

### B.6.2 Stack theo tầng và phiên bản được pin

Mục này liệt kê stack theo tầng và dòng phiên bản đề xuất. Số phiên bản chính xác được khoá trong lockfile của repo khi khởi tạo; tài liệu chỉ ghi dòng phiên bản.

Hình B6-1 vẽ stack theo tầng. Cách đọc: tầng trên dùng tầng dưới; khối bên phải là công cụ chạy như tiến trình riêng.

**Hình B6-1 – Stack theo tầng**

```mermaid
flowchart TB
  subgraph UI["Giao diện"]
    F1["TypeScript, React, Vite"]
    F2["React Router, TanStack Query, TanStack Virtual, Zustand"]
  end
  subgraph APP["Ứng dụng"]
    A1["FastAPI và Pydantic"]
    A2["Typer cho CLI psim"]
    A3["gói mcp cho psim mcp"]
    A4["Procrastinate cho job"]
  end
  subgraph DATA["Dữ liệu"]
    D1["PostgreSQL với SQLAlchemy và Alembic"]
    D2["Parquet với DuckDB"]
    D3["Hệ thống file theo hash"]
  end
  subgraph TOOLS["Công cụ chạy riêng"]
    W1["Wireshark: tshark, sharkd, dumpcap, editcap, mergecap, capinfos"]
    W2["nas-decipher: pycrate và CryptoMobile"]
  end
  subgraph OPS["Hạ tầng"]
    O1["Docker Compose"]
    O2["Caddy"]
    O3["OIDC với Keycloak"]
  end
  UI --> APP
  APP --> DATA
  APP --> TOOLS
  OPS --> APP
```

Bảng B6-2 nêu dòng phiên bản của từng thành phần. Cách đọc: cột "Căn cứ" ghi nhãn bằng chứng; dòng không có nhãn "Đã kiểm" là đề xuất cần xác nhận khi khởi tạo repo.

**Bảng B6-2 – Dòng phiên bản đề xuất**

| Tầng | Thành phần | Dòng phiên bản | Căn cứ |
|---|---|---|---|
| Decode | Wireshark | 4.6.11 | **Anh đã chốt** ở D-4: ghim 4.6.11 cho R0, xét dòng 5.0 ở cổng G0. Ở cổng đó, ngày 2026-12-29, Anh chọn giữ 4.6.11 cho R1. **Đã kiểm** ngày 2026-12-25: 4.6.11 ra ngày 2026-12-16; dòng 5.0 ra ngày 2026-12-02 |
| Ngôn ngữ backend | Python | 3.14 | **Đã kiểm** ngày 2026-12-25: pycrate 0.8.1 và CryptoMobile chạy trên Python 3.14.6, và CryptoMobile cho đúng một vector thử EEA2 của TS 33.401. Trên bản thử 3.15.0b4, phần mã hoá chưa nạp được; 3.15 vào CI khi thư viện theo kịp. Gói `mcp` cần 3.11 trở lên |
| API | FastAPI, Pydantic 2, Uvicorn | Bản stable khi khởi tạo | Khoá bằng lockfile |
| ORM | SQLAlchemy 2, Alembic | Bản stable khi khởi tạo | Khoá bằng lockfile |
| Driver của PostgreSQL | psycopg | 3.x | **Đã kiểm** ngày 2026-12-25: bản 3.3.11 chạy trên Python 3.14.6 với PostgreSQL 18.7. Procrastinate cũng dùng driver này |
| CLI | Typer | Bản stable khi khởi tạo | Khoá bằng lockfile |
| Job queue | Procrastinate | 3.x | **Đã kiểm** ngày 2026-11-27: bản 3.5.3 có trên PyPI; dự án đang tìm thêm maintainer. **Đã kiểm** ngày 2026-12-25: bản 3.12.0, khoá đúng số này vì migration chứa lược đồ SQL của nó |
| NAS | pycrate | 0.8.x | **Đã kiểm:** bản 0.8.1 cài được bằng pip |
| NAS | CryptoMobile | Theo commit được pin | **Đã kiểm:** pip không tìm thấy gói này trên PyPI; phải build từ mã nguồn |
| AI adapter | Gói `mcp` | 2.x | **Đã kiểm:** bản 2.3.0 có trong môi trường soạn thảo |
| Phân tích | DuckDB | Bản stable khi khởi tạo | Khoá bằng lockfile |
| Database | PostgreSQL | 18 | **Đã kiểm** ngày 2026-11-27: bản 19 phát hành ngày 2026-11-19; chờ bản vá đầu rồi nâng |
| Frontend | TypeScript, React, Vite và các thư viện ở Hình B6-1 | Bản stable khi khởi tạo; riêng TypeScript là 6.0.x | Khoá bằng lockfile. **Đã kiểm** ngày 2026-12-28: `typescript-eslint` 8.77.0 chỉ nhận TypeScript dưới 6.1.0, nên bản 7.1.2 chưa dùng được, theo ADR-PSIM-006 |
| Build frontend | Node.js | 26 LTS | **Đã kiểm** ngày 2026-11-27: v26 là dòng LTS mới nhất |
| Xác thực | Keycloak | 26.8.4 | Chỉ cần khi tổ chức chưa có IdP. **Đã kiểm** ngày 2026-12-29: chạy được với hệ file chỉ đọc khi image đã được dựng trước bằng `kc.sh build` |
| Xác thực | `oauth4webapi` | 3.8.9 | Licence MIT; đăng nhập OIDC trong trình duyệt |
| Frontend | `@noble/hashes` | 2.5.1 | Licence MIT; tính SHA-256 của file trong trình duyệt lúc tải trace |
| Đọc YAML của `content/` | `ruamel.yaml`, ở chế độ YAML 1.2 | 0.19.x | **Đã kiểm** với 0.19.1: PyYAML theo YAML 1.1 đổi khoá `on` và `no` không có dấu nháy thành giá trị đúng, sai; `ruamel.yaml` thì không |
| Đóng gói | Docker Engine, Docker Compose | Bản stable của bản phân phối | — |
| Kiểm thử | pytest, Vitest, Playwright | Bản stable khi khởi tạo | Khoá bằng lockfile |

Theo Bảng B6-2, chỉ ba thành phần được pin chặt bằng tay: Wireshark, pycrate và CryptoMobile. Lý do là kết quả giải mã phụ thuộc trực tiếp vào chúng, nên phiên bản của chúng được ghi vào Decode Manifest. Các thành phần khác được khoá bằng lockfile như một dự án phần mềm thông thường.

Hai lưu ý về phiên bản của Wireshark. Thứ nhất, tôi đã cài tshark 4.2.2 để kiểm tên field; đây không phải bản pin. Vì vậy mọi tên field trong bộ tài liệu cần được chạy lại trên 4.6.11, bằng công cụ mô tả ở phụ lục Z.1. Thứ hai, dòng 5.0 đã ra mắt khi bản 0.2 này được viết. R0 vẫn dùng 4.6.11, để các phép kiểm có một mốc đứng yên. Cổng sau R0 xét việc đổi sang 5.0, theo quy trình ở mục B.6.6, vì đổi trước khi R1 viết hàng loạt adapter thì rẻ hơn đổi sau đó.

### B.6.3 Sổ third party: vai trò, phiên bản, licence, rủi ro

Mục này là sổ đăng ký third party. Mỗi dòng có licence và rủi ro chính, để việc rà soát pháp lý và bảo trì có một điểm bắt đầu.

Bảng B6-3 liệt kê các third party nằm trong sản phẩm. Cách đọc: cột "Licence" ghi theo hiểu biết của tôi; dòng có dấu sao đã được đối chiếu nguồn công khai trong phiên ngày 2026-11-27, các dòng khác cần kiểm lại trên repo gốc.

**Bảng B6-3 – Third party nằm trong sản phẩm**

| Third party | Vai trò | Licence | Rủi ro chính |
|---|---|---|---|
| Wireshark | Giải mã mọi giao thức | GPL-2.0-or-later * | Dissector chậm hơn Release 19; đổi bản làm đổi kết quả |
| pycrate | Codec NAS, module ASN.1 | LGPL-2.1+ * | Độ phủ release của 3GPP có thể chậm |
| CryptoMobile | Thuật toán EEA, NEA, Milenage | GPL-2.0-only *, theo cách đọc chặt ở mục B.6.4 | Không có trên PyPI; phải tự build và tự theo dõi |
| Gói `mcp` | MCP server | MIT * | Giao thức còn đổi nhanh; pin cả SDK lẫn revision của spec |
| Procrastinate | Job queue trên PostgreSQL | MIT * | Ít maintainer; nằm sau một port để thay được |
| psycopg | Driver của PostgreSQL cho catalog và job queue | LGPL-3.0-only | Thấp; dùng như thư viện, không sửa mã |
| PostgreSQL | Catalog, queue, audit | PostgreSQL License | Một điểm lỗi; cần sao lưu |
| DuckDB | Truy vấn Parquet | MIT | Định dạng nội bộ đổi theo bản; chỉ dùng Parquet làm định dạng lưu |
| FastAPI, Pydantic, SQLAlchemy, Alembic, Typer, Uvicorn | Khung ứng dụng | MIT hoặc BSD | Thấp |
| PyJWT 2.15.1, với cryptography | Kiểm token OIDC | MIT; cryptography là Apache-2.0 hoặc BSD-3-Clause | Lỗi ở đây là lỗi bảo mật, nên theo dõi bằng `make scan-deps` |
| React, Vite, React Router, TanStack, Zustand | Khung giao diện | MIT | Thấp |
| `@noble/hashes` 2.5.1 | SHA-256 của file tải lên, trong trình duyệt | MIT | Thấp |
| Keycloak | IdP | Apache-2.0 | Thêm một dịch vụ có trạng thái |
| Caddy | Reverse proxy | Apache-2.0 | Thấp |

Bảng B6-4 liệt kê các bên không nằm trong sản phẩm nhưng dự án phụ thuộc. Cách đọc: cột "Cách dùng" cho biết ranh giới.

**Bảng B6-4 – Bên thứ ba không nằm trong sản phẩm**

| Bên thứ ba | Cách dùng | Lưu ý |
|---|---|---|
| 3GPP: spec, module ASN.1, file OpenAPI của SBI | Nguồn cho scenario 5GS và Message Spec Catalog | Soạn lại và dẫn clause; không chép nguyên văn |
| Netmanias, chuỗi "LTE EMM Procedure" | Nguồn của story 4G | Vẽ lại; không chép văn bản và hình |
| Open5GS, free5GC, UERANSIM, srsRAN | Sinh trace lab | Chạy ở môi trường lab riêng; chỉ giao file trace |
| AI client và model | Phân tích issue qua `psim mcp` | Tuỳ chọn; chọn model theo X-8 |
| VisualEther, 5g-trace-visualizer, Wiregasm | Tham khảo ý tưởng | Không tích hợp |
| Syft, bản 1.58.0 | Sinh SBOM lúc đóng gói, định dạng SPDX 2.3 | Không nằm trong sản phẩm. Wireshark được thêm vào SBOM bằng script, vì nó được biên dịch từ mã nguồn |
| axe-core 4.14.1, qua `@axe-core/playwright` | Kiểm tiếp cận trong bộ thử | MPL-2.0; không nằm trong sản phẩm |

Theo Bảng B6-3 và Bảng B6-4, không third party thương mại nào là bắt buộc. Rủi ro tập trung ở ba dòng đầu của Bảng B6-3: cả ba quyết định việc popup có nội dung hay không.

### B.6.4 Tuân thủ licence GPL, LGPL, AGPL và ranh giới tiến trình

Mục này mô tả cách bố trí kỹ thuật quanh các licence copyleft. Tôi không phải luật sư; đây không phải ý kiến pháp lý, và cần pháp chế của Anh xác nhận trước khi phân phối hệ thống ra ngoài tổ chức. Mã của dự án theo Apache-2.0, theo ADR-PSIM-072.

Hình B6-2 vẽ ranh giới giữa các tiến trình. Cách đọc: khung trái là mã của dự án; hai khung phải là tiến trình chứa mã GPL; mũi tên là cách hai bên trao đổi.

**Hình B6-2 – Ranh giới tiến trình quanh mã GPL**

```mermaid
flowchart LR
  subgraph OWN["Tiến trình của dự án"]
    WK["Pipeline worker"]
    LG["psycopg dùng như thư viện - LGPL"]
  end
  subgraph G1["Tiến trình Wireshark - GPL"]
    TS["tshark"]
    SD["sharkd"]
  end
  subgraph G2["Tiến trình nas-decipher - GPL"]
    ND["CLI nas-decipher"]
    CM["CryptoMobile"]
    ND --> CM
  end
  WK -->|"dòng lệnh, file, stdout"| TS
  WK -->|"JSON qua stdin và stdout"| SD
  WK -->|"dòng lệnh và file PCAPNG"| ND
```

Theo Hình B6-2, mã của dự án không link với mã GPL. Bốn quy tắc giữ ranh giới này:

- **Wireshark** chỉ được gọi như chương trình ngoài. Dự án không dùng libwireshark, không viết plugin dissector bằng C trong lõi.
- **`nas-decipher`** là một công cụ riêng, có repo con riêng dưới `tools/nas-decipher`. Vì nó import CryptoMobile, licence của nó là GPL-2.0-only, theo ADR-PSIM-003. Phần đầu của các file CryptoMobile ghi GPL phiên bản 2 và không có câu "or any later version", nên GPL-3.0 không hợp. Bản build không gồm phần `pycomp128`, vì licence của COMP128 phiên bản 2 và 3 không rõ. Trước khi phân phối ra ngoài, Owner quyết định có hỏi tác giả CryptoMobile về ý định của lời ghi đó hay không. Pipeline worker chỉ gọi nó qua dòng lệnh.
- **pycrate** theo LGPL nên được dùng như thư viện, không sửa mã. Nếu cần sửa, bản sửa được công bố theo LGPL. Chỉ `tools/nas-decipher` và `tools/spec-catalog` dùng pycrate. Các gói của sản phẩm không import nó.
- **psycopg** theo LGPL, và theo cùng quy tắc với pycrate: dùng như thư viện, không sửa mã.

Một migration của `psim_adapters` chứa bản chép lược đồ SQL của Procrastinate, licence MIT. File đó giữ nguyên lời licence. Khi đổi bản Procrastinate, dự án viết một migration mới từ các file nâng cấp của nó; một phép thử báo lỗi khi bản chép lệch với gói đã cài.

Các công cụ lab theo AGPL hoặc GPL, ví dụ Open5GS và UERANSIM, chạy ở môi trường riêng và không đi kèm sản phẩm. Dự án chỉ dùng file trace mà chúng sinh ra.

### B.6.5 Phương án thay thế cho từng lựa chọn

Tiêu chí T5 đòi mỗi lựa chọn có đường lui. Mục này ghi phương án thay và điều kiện kích hoạt.

Bảng B6-5 liệt kê phương án thay. Cách đọc: cột "Port" là interface ở chương B.4 che công nghệ đó; cột cuối là dấu hiệu nên đổi.

**Bảng B6-5 – Phương án thay thế**

| Lựa chọn | Phương án thay | Port che | Khi nào đổi |
|---|---|---|---|
| Procrastinate | Celery với một broker riêng | `ForQueueingJobs` | Dự án ngừng bảo trì, hoặc cần thông lượng cao |
| Hệ thống file | Kho S3 tương thích, ví dụ SeaweedFS | `ForStoringArtifacts` | Cần nhiều máy chủ. Không dùng MinIO: **Đã kiểm** ngày 2026-11-27, repo community đã bị archive |
| DuckDB trên Parquet | Bảng phân vùng trong PostgreSQL | `ForIndexingMessages` | Cần truy vấn đồng thời từ nhiều người |
| sharkd cho Detail pass | `tshark -T json -x` | `ForDecodingMessageDetails` | sharkd không xuất được data source cần thiết |
| pycrate cho NAS | Bộ codec NAS khác, hoặc tự viết phần cần dùng | `ForDecipheringNASMessages` | pycrate không theo kịp release |
| Keycloak | IdP có sẵn của tổ chức | `ForValidatingIdentities` | Tổ chức đã có OIDC |
| Caddy | Nginx | — | Theo thói quen vận hành |
| Renderer SVG tự viết | Không có phương án tương đương | — | Xem Bảng B1-3 |

Theo Bảng B6-5, mọi lựa chọn trừ renderer đều có đường lui. Renderer là rủi ro lớn nhất về công sức, nên được làm thử ngay ở R0.

### B.6.6 Chính sách nâng cấp và kiểm thử hồi quy khi đổi phiên bản

Yêu cầu QR-10 đòi việc nâng cấp không làm đổi kết quả một cách âm thầm. Mục này nêu quy trình.

Hình B6-3 vẽ quy trình nâng một thành phần giải mã. Cách đọc: đi từ trên xuống; hình thoi là điểm quyết định của Reviewer.

**Hình B6-3 – Quy trình nâng bản của thành phần giải mã**

```mermaid
flowchart TD
  A["Đề xuất bản mới của Wireshark, pycrate hoặc CryptoMobile"] --> B["Dựng image mới với bản đó"]
  B --> C["Chạy lại pipeline trên bộ golden trace"]
  C --> D["So Message Index và message detail với bản cũ"]
  D --> E{"Có khác biệt không?"}
  E -->|"Không"| F["Đổi bản pin"]
  E -->|"Có"| G["Reviewer đọc báo cáo khác biệt"]
  G --> H{"Khác biệt là cải thiện hay lỗi?"}
  H -->|"Cải thiện"| I["Cập nhật kết quả mong đợi, rồi đổi bản pin"]
  H -->|"Lỗi"| J["Giữ bản cũ, ghi lại lý do"]
  F --> K["Sinh Decode Manifest mới cho trace cần giải mã lại"]
  I --> K
```

Theo Hình B6-3, bản pin chỉ đổi sau khi có người đọc báo cáo khác biệt. Evidence Pack đã xuất bản không bị ảnh hưởng: chúng giữ `manifest_id` cũ cho tới khi có người chủ động giải mã lại.

Bảng B6-6 nêu tần suất và phạm vi kiểm thử theo loại thành phần. Cách đọc: cột cuối dẫn tới bộ kiểm thử ở chương G.3.

**Bảng B6-6 – Chính sách nâng cấp theo loại thành phần**

| Loại | Ví dụ | Khi nào nâng | Kiểm thử bắt buộc |
|---|---|---|---|
| Giải mã | Wireshark, pycrate, CryptoMobile | Khi cần dissector mới, hoặc có bản vá bảo mật | Hồi quy trên toàn bộ golden trace, G.3.2 |
| Giao thức ngoài | Gói `mcp` | Khi AI client yêu cầu revision mới | Kiểm thử tool của E.7 |
| Dữ liệu | PostgreSQL, DuckDB | Theo bản vá; bản lớn mỗi năm một lần | Sao lưu, migration, kiểm thử tích hợp |
| Ứng dụng và giao diện | FastAPI, React và thư viện | Hàng quý, qua lockfile | Bộ kiểm thử tự động |

Theo Bảng B6-6, nhóm giải mã được nâng ít nhất và kiểm kỹ nhất. Các nhóm khác theo nhịp thông thường của một dự án phần mềm.

Tóm lại, chương B.6 cố định dòng phiên bản, sổ third party, ranh giới licence, đường lui và quy trình nâng cấp. Chương B.4 cho thấy các công nghệ này được đặt sau những port nào.
