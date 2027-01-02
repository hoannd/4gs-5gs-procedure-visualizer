# Kế hoạch implement PSIM — Thứ tự implement các component

## Document Control

| Field | Value |
|---|---|
| Document ID | IMP-PSIM-001 |
| Document Class | Plan |
| Title | Kế hoạch implement cho 4G EPS and 5GS Procedures Visualizer — Thứ tự implement các component |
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
| Part | 6 of 13 |
| Sections In This Part | §5.1 đến §5.6 |
| Depends On | 1_02, 1_04 |
| Creation Order | 5 of 13 |
| Parent Document | SAD-PSIM-001 |
| Parent Version | 1.30 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-30 | Author Agent (Claude) | Bản nháp đầu của part này | — | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Bảng 14 và Hình 7 viết lại phần sai, thêm bốn mã mới; thêm Bảng 33; N6 và E20 vào R1; Hình 8 thêm C5 tới E10 | D-4 đến D-7; P-01 đến P-04, P-08, P-09, P-12 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | Mục 5.3: Bảng 14 và Bảng 33 đã được duyệt ở I-16 | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-25 | Author Agent (Claude) | Bảng 14: đường dẫn `docs/plans/`, `test/golden/lab`; image `runtime-wireshark` | QD-4, QD-10, QD-12 | Platform Architect (Hoan) |
| 1.2 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-009 | Platform Architect (Hoan) |
| 1.3 | 2026-12-29 | Author Agent (Claude) | Mục 5.4 trỏ tới Mục 13 và nêu các chỗ Mục 13 thay Hình 8 | R0-18; Owner approval 2026-12-29 | Platform Architect (Hoan) |
| 1.4 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Cổng G0 | Platform Architect (Hoan) |
| 1.5 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-016, ADR-PSIM-020 | Platform Architect (Hoan) |
| 1.6 | 2026-12-30 | Author Agent (Claude) | Mục 5.6: số work package của R1 là 98 | ADR-PSIM-033 | Platform Architect (Hoan) |
| 1.7 | 2026-12-30 | Author Agent (Claude) | Mục 5.6: số work package của R1 là 100 | TST-PSIM-004 bản 1.1 | Platform Architect (Hoan) |
| 1.8 | 2026-12-30 | Author Agent (Claude) | Mục 5.6: số work package của R1 là 101 | ADR-PSIM-054, Mục 6 | Platform Architect (Hoan) |
| 1.9 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-063, điểm PC-4 | Platform Architect (Hoan) |
| 1.10 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.11 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-070 | Platform Architect (Hoan) |
| 1.12 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Lời văn đề xuất, chưa có ADR; theo ADR-PSIM-079, Mục 4 | Platform Architect (Hoan) |
| 1.13 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095 | Platform Architect (Hoan) |

---

## 5. Thứ tự implement các component

Mục này trả lời câu hỏi làm gì trước, làm gì sau. Nó giữ nguyên sáu release và các hạng mục WBS của SAD chương G.4, rồi chia R0 thành các work package vừa một phiên Claude Code, mỗi work package có một điều kiện xong kiểm được.

### 5.1 Khung: sáu release và ba cổng

Thứ tự lớn không do plan chọn. Bảng 13 chép lại sáu release của Bảng G4-1 và gắn mã WBS của Bảng G4-2 vào từng release. Cách đọc: mã WBS có chữ đầu là nhóm: N là nền tảng, E là Evidence, C là Content, P là Presentation, A là AI, T là kiểm thử, X là mở rộng.

**Bảng 13 – Sáu release, hạng mục WBS và cổng duyệt**

| Release | Nội dung chính | Hạng mục WBS | Cổng sau release |
|---|---|---|---|
| R0 | Bộ khung đi được: biến thể 3a của hai thế hệ, đủ chín stage, popup ba tab | N1, N2, E1, E3, E5, E11, C1, P1, P2, P4, T1 | G0: số đo của Bảng 33 đạt chưa; QR-02 giữ hay sửa; Wireshark giữ 4.6.11 hay sang 5.0; duyệt work package của R1 |
| R1 | 23 biến thể P1 có bằng chứng; đủ adapter; tương quan, phát hiện, bind; privacy filter; duyệt và sao lưu mức tối thiểu; Home và popup đầy đủ | N3, N6, E2, E4, E6 đến E10, E12, E13, E20, C2, C3, C5, P3, P5, P6, P7, T2 | G1: công biên soạn thật; số đo độ chính xác đầu tiên |
| R2 | Đủ 53 biến thể; NAS có key; RRC_INACTIVE; Studio đầy đủ; deviation engine và `psim mcp` | N4, N5, E14 đến E18, C4, C6, P8, P9, A1, T3 | G2: duyệt story của từng Extension Pack |
| R3 | Live capture; pack `n26` và `nsa` | E19, P10, X1, X2, X3 | — |
| R4 | Pack `roaming`, `slicing`, `non3gpp` | X4 đến X7 | — |
| R5 | Pack `ims` và `charging` | X8, X9, X10 | — |

Theo Bảng 13, ba release đầu không đảo được thứ tự, và mỗi release kết thúc ở một cổng mà Anh quyết định. Từ R3, thứ tự mềm hơn. Toàn bộ bảng mang nhãn **Theo SAD**.

Hai hạng mục N6 và E20 là mới ở SAD 0.2. N6 là sao lưu và phục hồi mức tối thiểu; nó đến từ quyết định D-6: R1 lên production, và phải có sao lưu trước khi nhận trace thật. E20 là duyệt và xuất bản mức tối thiểu bởi một admin, theo D-5. Cùng với chúng, R1 có 20 hạng mục và khoảng 37,1 tháng công. Hai việc mới của cổng G0 đến từ D-4 và D-7.

### 5.2 Khuôn implement một component

Mọi component của backend được làm theo cùng một khuôn tám bước. Hình 6 vẽ khuôn đó. Cách đọc: đi từ trái sang phải; mỗi bước có một phép kiểm riêng, ghi ở dòng thứ hai của khối.

**Hình 6 – Khuôn tám bước để implement một component**

```mermaid
flowchart LR
  M["1. Model<br/>thực thể trong psim_core.model"]
  P["2. Port<br/>Protocol trong bounded context"]
  U["3. Use case<br/>test đơn vị với adapter giả"]
  A["4. Outbound adapter<br/>test thành phần với công cụ thật"]
  C["5. CLI<br/>lệnh psim của stage"]
  G["6. Golden<br/>hồi quy trên trace lab"]
  R["7. REST và job<br/>apps/api và apps/worker"]
  W["8. Giao diện<br/>apps/web, nếu có"]
  M --> P
  P --> U
  U --> A
  A --> C
  C --> G
  G --> R
  R --> W
```

Theo Hình 6, CLI đi trước REST. Lý do: một stage có lệnh `psim` riêng thì kiểm được mà không cần giao diện và không cần hàng đợi job. Claude Code có một lệnh trả về đạt hoặc không đạt ngay từ bước 3, và có một phép hồi quy trên trace từ bước 6.

### 5.3 Mười chín work package của R0

R0 chứng minh rằng các giả định kỹ thuật đúng: tshark và sharkd làm được việc được giao. Bảng 14 chia R0 thành mười chín work package. Bản 0.1 có mười lăm. Bản 0.2 tách R0-10 làm hai, và thêm R0-16, R0-17 và R0-18. Các mã cũ giữ nguyên, nên mã mới đứng cuối bảng dù việc của nó đến sớm hơn; thứ tự làm nằm ở Hình 7.

Cách đọc: cột "Xong khi" là phép kiểm; cột "Chờ" là work package phải xong trước. **Anh đã chốt** nội dung của Bảng 14 và Bảng 33 ở điểm I-16, ngày 2026-12-25.

**Bảng 14 – Work package của R0**

| Mã | Nội dung | WBS | Nguồn SAD | Xong khi | Chờ |
|---|---|---|---|---|---|
| R0-01 | Khởi tạo repo: bố cục của Mục 2, `Makefile`, CI tối thiểu, cấu hình Claude Code của Mục 3, hợp đồng import, file `docs/plans/STATUS.md` với đủ mười chín dòng | N1 | B.4.3 | `make check` đạt; CI xanh; `/context` thấy `CLAUDE.md`; `STATUS.md` có một dòng cho mỗi work package của R0 | — |
| R0-02 | Bản pin và image: `versions.env`, image `runtime-wireshark` hai stage và `worker-dev`, `make doctor` | N1 | B.6.2 | `make doctor` đạt: tshark và sharkd đúng bản 4.6.11, và đủ thư viện của Bảng 11 | R0-01 |
| R0-03 | Chạy lại trên bản pin các điểm SAD ghi "Đã kiểm": công cụ `field-check`, danh mục field của Z.1. Đóng OP-02, OP-03 và OP-04 | N1 | Z.1, C.3, C.4, Bảng G5-2 | Có báo cáo field trên 4.6.11, và một báo cáo thứ hai trên 5.0: có, thiếu, đổi tên. Có bảng "dissector theo bản spec nào". CryptoMobile build được trong image, và licence của nó đã được đọc. Mỗi điểm lệch thành một ADR | R0-02 |
| R0-04 | Trace lab của 3a cho 4G và 5GS, kèm phiếu bàn giao và bảng kiểm do người đọc trace lập | Phụ thuộc ngoài | Z.4 | Hai trace nằm ở `test/golden/lab`; tshark của bản pin đọc được; phiếu đủ các trường của Mục 9.7 | Lab, R0-02 |
| R0-05 | Model và khung hexagonal: thực thể của B.5, port, kho file theo hash, lược đồ database, hàng đợi job sau một port; tám lược đồ của Z.2.2 đến Z.2.5, Z.2.7 và Z.2.8 | N2 | B.4.2, B.5, Z.2 | Test đơn vị đạt; migration chạy trên database rỗng; lược đồ xuất ra nhận và từ chối đúng các ví dụ của Bảng Z2-4 và Bảng Z2-8 | R0-01 |
| R0-06 | Khung pipeline: chín lệnh `psim` của S1 đến S9, Decode Manifest, `run.json`, khoá cache, phép thử tái lập | N2, T1 | C.1, G.3.1 | Hai lần chạy cùng đầu vào cho cùng đầu ra, từng byte, trừ `run.json` | R0-05 |
| R0-07 | S1 Ingest và S2 Probe, bản tối thiểu | E1 | C.2 | Trace 3a vào được Trace Vault của dev; cùng một bộ file đưa vào theo hai thứ tự cho cùng `trace_id`; báo cáo Probe nêu giao thức và cổng | R0-06, R0-04 |
| R0-08 | Dissection engine: Index pass bằng tshark, Detail pass qua sharkd, frame nhiều PDU | E3 | C.4 | Trên trace 3a: các field thô của tshark, số PDU của mỗi frame, và cây field của sharkd khớp bảng kiểm của R0-04. Chưa so Message Index | R0-07 |
| R0-09 | Adapter cho biến thể 3a của hai thế hệ; Message Index và message detail | E5 | C.5, Z.1 | Mọi message của 3a có `msg_type`, hai node và giao diện đúng; Message Index và message detail khớp `expected`, ở mức 1 và mức 2 của Bảng G3-4 | R0-08, R0-03 |
| R0-10a | Công cụ của DSL: năm lược đồ của Z.2.1, Z.2.6, Z.2.9 và Z.2.10; `psim scenario validate`, `psim scenario build`, `psim spec build`, xem thử; lược đồ của `sources.yaml` và `make spec-check` | C1 | D.1.7, D.5.6, Z.2 | Ví dụ 4g/3a của mục D.1.8 qua validate, và bản build của nó nằm ở `/static/scenario/`; mọi phép thử âm của năm lược đồ bị từ chối | R0-05 |
| R0-10b | Nội dung của 3a cho hai thế hệ: scenario, signature, và Spec Entry viết tay | C1 | D.1.8, D.3.4, D.4.4, D.6.4, Z.3 | Mỗi bước có mã spec, phiên bản và clause trong `verification.yaml`; `where` của mỗi bước khớp message của trace 3a; Anh duyệt nội dung, theo D-5 | R0-10a, R0-09, kho spec của Mục 4.5 |
| R0-11 | S5 và S6 ở bản một UE một instance; Bind tự động, đóng Evidence Pack và xuất bản tĩnh, bản tối thiểu | E11 | C.8 | Mỗi bước của 3a mang một trạng thái binding; pack nằm ở `/static/evidence/` | R0-10b |
| R0-12 | Khung frontend: route, lớp dữ liệu, chế độ static | P1 | E.1 | Trang mở được scenario 4g/3a từ file tĩnh; Vitest đạt | R0-10a |
| R0-13 | Renderer cơ bản: layout, mũi tên, trạng thái binding | P2 | E.3.1 đến E.3.4 | Diagram 4g/3a vẽ đúng; một màn hình dài của handover, dựng tạm từ bảng bước của mục D.3.7, không có nhãn nào chồng nhau; test so ảnh đạt | R0-12 |
| R0-14 | Popup cơ bản: ba tab, trên pack của 3a, cho cả hai thế hệ | P4 | E.4.1 đến E.4.3 | Bấm một message thì mở ba tab; tab Spec đọc Spec Entry của R0-10b; Playwright đạt ở chế độ static | R0-13, R0-11 |
| R0-15 | Lấy chín số đo của Bảng 33; chạy đầu cuối trên cả stack; viết báo cáo nghiệm thu R0 | T1 | C.4.6, C.5.6, G.2.3, G.3.6 | Báo cáo có đủ các số đo của Bảng 33, đề xuất về QR-02, và bảng tiêu chí của R0 | R0-14, R0-16, R0-17 |
| R0-16 | Khung ứng dụng: `apps/api` và `apps/worker` ở mức khung, `compose.dev.yaml` và `compose.yaml`, `make up`, `make e2e`, bản staging | N1, N2 | B.4.4, G.2.1 | `make up` dựng đủ container; một job `psim ingest` gửi qua REST được worker chạy xong; `make e2e` chạy một phép thử khói; cùng bộ image chạy được ở staging | R0-06, R0-02 |
| R0-17 | Trace lớn để đo: file khoảng 1 GB, ghép từ trace lab hoặc lấy từ trace thật ở on-prem | T1 | C.4.6, G.2.3 | Có file đo ngoài Git, kèm script tạo ra nó, mã băm, số frame và tỉ lệ từng giao thức | R0-04 |
| R0-18 | Viết work package của R1 vào plan này, theo D-7 | — | G.4.1, G.4.2 | IMP-PSIM-001 có bảng work package của R1, viết bằng số đo và số phiên thật của R0; Anh nhận nó cùng báo cáo của cổng G0 | R0-15 |

Theo Bảng 14, mỗi dòng có một phép kiểm chạy được khi các dòng nó chờ đã xong. Đó là điều bản 0.1 làm sai ở hai chỗ. R0-08 đòi so Message Index, trong khi Message Index chỉ có sau adapter của R0-09. Và R0-10 gom công cụ với nội dung, trong khi nội dung cần adapter và cần spec, còn công cụ thì không.

Bảng 14 có ba chỗ là cách hiểu của tôi; Anh đã duyệt chúng ở điểm I-10 và I-16 của Bảng 31:

- **Stage S5 và S6 ở R0.** WBS đặt Correlate và Detect đầy đủ ở R1, nhưng R0 phải đi qua đủ chín stage. Tôi hiểu rằng ở R0 hai stage này là bản tầm thường: một UE, một instance. Chúng nằm trong R0-11.
- **Tab Spec ở R0.** Bộ sinh của Message Spec Catalog là hạng mục C2 của R1. Vì vậy Spec Entry cho các message của 3a được viết tay ở R0-10b, từ file spec trong kho ở Mục 4.5. R0-14 chỉ đọc chúng.
- **R0-04 và R0-18 không có mã WBS.** R0-18 là việc viết plan. Trace của 3a, tức R0-04, là một phụ thuộc ngoài. Việc dựng lab nên bắt đầu từ ngày đầu, vì đó cũng là lần thử đầu tiên của công thức ở Phụ lục Z.4; chỉ phép đọc thử bằng bản pin là chờ R0-02.

R0-15 có một danh sách số đo rộng hơn bản 0.1. SAD đặt số đo cần lấy ở ba chỗ khác nhau: năm số ở Bảng C4-6, hai số ở mục C.5.6, và hai số ở mục G.2.3. Bảng 33 gom chúng lại. Cách đọc: cột "Đo trên" cho biết file nào dùng được cho số đo đó; cột cuối là quyết định dựa vào con số.

**Bảng 33 – Chín số đo của R0, dữ liệu để đo và quyết định đi kèm**

| # | Số đo | Nguồn SAD | Đo trên | Dùng để quyết định |
|---|---|---|---|---|
| 1 | Số frame mỗi giây của Index pass, theo từng giao thức | Bảng C4-6 | File lớn của R0-17 | QR-02 giữ hay sửa; số dải |
| 2 | Bộ nhớ của tshark với `-2`, theo triệu frame | Bảng C4-6 | File lớn, cắt ở ba kích thước | Kích thước dải tối đa |
| 3 | Thời gian `load` và bộ nhớ của sharkd, theo triệu frame | Bảng C4-6 | File lớn, cắt ở ba kích thước | Khi nào Detail pass phải dùng file cắt riêng |
| 4 | Tỉ lệ frame nhiều PDU trong trace thật | Bảng C4-6 | Chỉ trace thật, ở on-prem | Giá của lượt cấu trúc |
| 5 | Thời gian một yêu cầu `frame` của sharkd | Bảng C4-6 | Trace 3a và file lớn | Studio có xem frame trực tiếp được không |
| 6 | Kích thước của Message Index, theo triệu message | C.5.6 | File lớn | Cách chia file Parquet |
| 7 | Thời gian truy vấn timeline của một UE | C.5.6 | File lớn | DuckDB trên Parquet có đủ cho Studio không |
| 8 | Kích thước Message Index so với kích thước trace, theo giao thức | G.2.3 | File lớn | Cỡ đĩa ở Bảng G2-5 |
| 9 | Bộ nhớ đỉnh của một tiến trình tshark trên một dải frame | G.2.3 | File lớn | `PSIM_WORKER_CONCURRENCY`; cỡ bộ nhớ của máy chủ |

Theo Bảng 33, tám số đo lấy được mà không cần trace thật. Riêng số đo 4 cần trace thật; nếu tới cuối R0 chưa có, báo cáo ghi "chưa đo", và không thay nó bằng con số của trace lab.

File lớn ghép từ trace lab có một giới hạn cần nói rõ. Nó lặp lại một ít procedure nhiều lần, nên nó đo tốt tốc độ và bộ nhớ theo số frame, nhưng không cho biết gì về độ đa dạng của mạng thật. Script ghép phải dịch thời gian và đổi định danh của từng bản sao; nếu không, tshark sẽ coi các bản sao là gói gửi lại. File thật vẫn là lựa chọn tốt hơn khi OW-01 và OW-04 đã xong. Khi đó Trace Custodian chạy phép đo ở on-prem, và chỉ các con số rời khỏi máy đó.

Hình 7 vẽ phụ thuộc giữa các work package. Cách đọc: mũi tên nghĩa là "phải xong trước"; ô viền đứt là việc ngoài tay Claude Code; hình thoi là cổng G0.

**Hình 7 – Phụ thuộc giữa các work package của R0**

```mermaid
flowchart LR
  W01["R0-01<br/>Khởi tạo repo"]
  W02["R0-02<br/>Bản pin và image"]
  W03["R0-03<br/>Kiểm field trên bản pin"]
  W04["R0-04<br/>Trace lab 3a"]:::ext
  W05["R0-05<br/>Model và khung hexagonal"]
  W06["R0-06<br/>Khung pipeline"]
  W07["R0-07<br/>Ingest và Probe"]
  W08["R0-08<br/>Dissection engine"]
  W09["R0-09<br/>Adapter cho 3a"]
  W10A["R0-10a<br/>Công cụ của DSL"]
  W10B["R0-10b<br/>Nội dung 3a và Spec Entry"]
  W11["R0-11<br/>Bind, pack, xuất bản"]
  W12["R0-12<br/>Khung frontend"]
  W13["R0-13<br/>Renderer cơ bản"]
  W14["R0-14<br/>Popup ba tab"]
  W15["R0-15<br/>Số đo và nghiệm thu"]
  W16["R0-16<br/>api, worker, Compose, staging"]
  W17["R0-17<br/>Trace lớn để đo"]
  W18["R0-18<br/>Work package của R1"]
  SPEC["Kho spec ngoài repo<br/>Mục 4.5"]:::ext
  G0{"Cổng G0<br/>Owner duyệt"}
  W01 --> W02
  W02 --> W03
  W02 --> W04
  W01 --> W05
  W05 --> W06
  W06 --> W07
  W04 --> W07
  W07 --> W08
  W08 --> W09
  W03 --> W09
  W05 --> W10A
  W10A --> W10B
  W09 --> W10B
  SPEC --> W10B
  W10B --> W11
  W10A --> W12
  W12 --> W13
  W13 --> W14
  W11 --> W14
  W06 --> W16
  W02 --> W16
  W04 --> W17
  W14 --> W15
  W16 --> W15
  W17 --> W15
  W15 --> W18
  W18 --> G0
  classDef ext stroke-dasharray: 5 5
```

Theo Hình 7, sau R0-05 có hai nhánh. Nhánh bằng chứng đi qua R0-06, 07, 08, 09, 10b rồi tới 11. Nhánh công cụ nội dung và giao diện đi qua R0-10a, 12, 13. Hai nhánh gặp nhau ở R0-10b và R0-14. Hai việc phụ, R0-16 và R0-17, đi song song và chỉ gặp phần còn lại ở R0-15.

Đường dài nhất là 01, 05, 06, 07, 08, 09, 10b, 11, 14, 15, 18. Khi làm một mình, thứ tự hợp lý là: 01, 02, 03, 05, 06, 10a, 07, 08, 09, 12, 10b, 11, 13, 16, 14, 17, 15, 18; R0-04 và việc tải spec chạy song song từ ngày đầu. R0-13 có thể kéo lên trước R0-07, nếu Anh muốn thử layout của màn hình handover sớm nhất có thể.

### 5.4 Ba chuỗi việc của R1

R1 là release lớn nhất. SAD mục G.4.3 nêu hai chuỗi chạy song song và chỉ gặp nhau ở Bind; plan tách thêm chuỗi trình bày. Hình 8 vẽ ba chuỗi. Cách đọc: trong một khung, việc đi tuần tự; mũi tên giữa các khung là chỗ một chuỗi cần đầu ra của chuỗi khác.

**Hình 8 – Ba chuỗi việc của R1 và các điểm gặp**

```mermaid
flowchart LR
  subgraph EV["Chuỗi bằng chứng - tuần tự, là đường găng"]
    E2["E2 Ingest và Probe đầy đủ"] --> E8["E8 NAS với EEA0 và NEA0"]
    E8 --> E7["E7 TLS với key log, HTTP/2"]
    E7 --> E6["E6 Adapter còn lại"]
    E6 --> E9["E9 Correlate"]
    E9 --> E10["E10 Detect"]
    E10 --> E12["E12 Bind đầy đủ, static publish"]
    E12 --> E13["E13 Privacy filter"]
    E13 --> E20["E20 Duyệt và xuất bản tối thiểu"]
  end
  subgraph CT["Chuỗi nội dung - bắt đầu ngay sau G0"]
    C2["C2 Bộ sinh của Spec Catalog"] --> C3["C3 Soạn 23 biến thể P1"]
    C3 --> C5["C5 Golden trace và nhãn của P1"]
  end
  subgraph PR["Chuỗi trình bày và nền tảng"]
    N3["N3 OIDC, vai, audit cơ bản"] --> P3["P3 Renderer đầy đủ"]
    P3 --> P5["P5 Popup đầy đủ"]
    P5 --> P6["P6 Home"]
    P6 --> P7["P7 Studio tối thiểu"]
    N3 --> N6["N6 Sao lưu tối thiểu"]
  end
  E4["E4 Trace lớn: hai làn, chia dải"]
  T2["T2 Hồi quy, bất biến, đầu cuối"]
  G1{"Cổng G1<br/>Owner duyệt"}
  C3 -->|"signature"| E10
  C3 -->|"bước và matcher"| E12
  C5 -->|"golden và nhãn"| E10
  C5 --> T2
  E20 --> T2
  P7 --> T2
  N3 -->|"vai và audit"| E20
  N6 --> T2
  E4 --> T2
  T2 --> G1
```

Theo Hình 8, chuỗi bằng chứng là chuỗi dài nhất, và nó nhận đầu vào từ hai chuỗi kia ở ba chỗ: signature và nhãn cho E10, bước và matcher cho E12, vai và audit cho E20. Ba chỗ đó là nơi một chuỗi chậm kéo chậm chuỗi khác.

Mục 13 tách các hạng mục của Hình 8 thành 101 work package, và cột "Chờ" ở đó là danh sách phụ thuộc đủ. Khi Hình 8 khác Mục 13 thì Mục 13 thắng. Có hai chỗ như vậy: nội dung C3 chờ adapter theo từng đợt (W-3), và P3 không chờ N3 (W-9).

Bảng 15 nêu phép kiểm và phụ thuộc ngoài của từng chuỗi. Cách đọc: cột cuối là thứ nằm ngoài tay Claude Code và ngoài tay Anh trong vai lập trình viên.

**Bảng 15 – Ba chuỗi của R1: phép kiểm và phụ thuộc ngoài**

| Chuỗi | Phép kiểm chính | Phụ thuộc ngoài |
|---|---|---|
| Bằng chứng | `make test-golden` qua sáu mức so sánh của Bảng G3-4; phép thử bất biến về riêng tư và về key; mọi pack đã xuất bản có audit event kèm `self_approved` | Trace lab của các biến thể P1; trace thật cho chỗ lab không làm được |
| Nội dung | `psim scenario validate`; phép bind thử trên golden; Anh duyệt từng biến thể | Thời gian của Anh: theo D-5, Anh là người duyệt duy nhất; kho spec của Mục 4.5; quyết định PD-02 về bản quyền của catalog |
| Trình bày và nền tảng | Vitest; Playwright; ngân sách hiệu năng của band E; một lần phục hồi thử từ bản sao lưu | IdP và đích sao lưu của tổ chức, OW-07; quyết định PD-01 về quyền xem |

Theo Hình 8 và Bảng 15, có bốn điều đáng thấy. Chuỗi nội dung không chờ pipeline: một scenario soạn được và duyệt được khi chưa có trace nào. Chuỗi bằng chứng không rút ngắn được bằng cách làm song song. Và thứ tự trong chuỗi bằng chứng có một chỗ là đề xuất của tôi: E8 và E7 đứng trước E6, vì adapter của NAS và của SBI chỉ viết được khi message đã đọc được. Điều thứ tư là mới ở bản 0.2: golden trace của P1, tức C5, phải có trước khi chỉnh Detect. Không có nhãn đúng thì không biết một signature bắt đúng hay sai.

Hình 8 dừng ở mức hạng mục WBS. Work package của R1, với phép kiểm cho từng dòng như Bảng 14, là sản phẩm của R0-18. **Anh đã chốt** điều đó ở D-7: viết chúng ở cuối R0, để dùng số đo thật thay cho phỏng đoán.

### 5.5 R2 và các release mở rộng

Bảng 16 gom hạng mục của R2 thành sáu nhóm. Cách đọc: trong một nhóm, hạng mục đi theo thứ tự ghi; các nhóm độc lập với nhau nhiều hơn so với R1.

**Bảng 16 – Sáu nhóm việc của R2**

| Nhóm | Hạng mục, theo thứ tự | Ghi chú |
|---|---|---|
| Giải mã có key | N4 Key Store, rồi E14 NAS có key | `nas-decipher` chỉ được gọi qua tiến trình. Trace lab có K và OPc của SIM thử là golden cho nhóm này |
| Kết cục lỗi và AI | E15, rồi E17, rồi A1 | Theo X-9: bắt đầu với reject và timeout. MCP server đứng sau deviation engine |
| Review và Studio | E16, rồi P8, rồi P9 | Đủ các trạng thái duyệt; binding editor; RRC_INACTIVE trên diagram. Luật hai người có trong mã nhưng tắt, theo D-5 |
| Nội dung | C4, rồi C6 | 30 biến thể P2 và P3, cùng golden trace của chúng |
| Vận hành | N5 và T3 | Giám sát, công cụ nâng cấp, phục hồi thử, đo độ chính xác |
| Chuẩn bị mở rộng | E18 | Tổng quát hoá lõi cho Extension Pack |

Theo Bảng 16, nhóm đầu và nhóm thứ hai nằm trên đường găng của R2, vì chúng cần trace và key mà lab phải tạo ra trước. Với R3 đến R5, plan không chia nhỏ hơn Bảng 13: theo X-4, mỗi Extension Pack chỉ được biên soạn sau khi Anh duyệt story của nó ở cổng G2. Work package của R2 được viết ở cuối R1, trước cổng G1, theo cùng cách với R0-18.

### 5.6 Về ước lượng

SAD mục G.4.5 ước lượng sản phẩm lõi vào khoảng 76 tháng công, ở mức bậc độ lớn, với giả định là một nhóm người. Tôi không đổi con số đó sang thời gian làm với Claude Code, vì tôi không có dữ liệu để làm việc đó một cách trung thực.

Ba khoản mà Claude Code không rút ngắn: thời gian chờ trace, key và quyết định; thời gian Anh review từng pull request; và thời gian Anh duyệt từng biến thể về mặt 3GPP. Tôi đề xuất dùng R0 để đo: `STATUS.md` ghi cho mỗi work package số phiên, thời gian thật và số lần làm lại. Cổng G0 dùng các con số đó để lập lịch cho R1.

Tóm lại, thứ tự có ba tầng: release theo SAD, work package theo phụ thuộc, và tám bước của khuôn trong mỗi component. Mục 6 nêu cách mã của các component đó được build.

---

*Hết part 6 of 13. Part kế theo thứ tự đọc: `1_06_Build_va_dong_goi.md`.*
