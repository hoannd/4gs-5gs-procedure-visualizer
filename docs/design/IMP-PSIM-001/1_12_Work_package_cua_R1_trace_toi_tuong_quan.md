# Kế hoạch implement PSIM — Work package của R1, từ trace tới tương quan

## Document Control

| Field | Value |
|---|---|
| Document ID | IMP-PSIM-001 |
| Document Class | Plan |
| Title | Kế hoạch implement cho 4G EPS and 5GS Procedures Visualizer — Work package của R1, từ trace tới tương quan |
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
| Part | 12 of 13 |
| Sections In This Part | §13.5 đến §13.8 |
| Depends On | 1_11 |
| Creation Order | 12 of 13 |
| Parent Document | SAD-PSIM-001 |
| Parent Version | 1.30 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 1.3 | 2026-12-29 | Author Agent (Claude) | Bản đầu của part này: work package của R1 | R0-18 của PLAN-PSIM-001; Owner approval 2026-12-29 | Platform Architect (Hoan) |
| 1.4 | 2026-12-29 | Author Agent (Claude) | Câu trạng thái đầu part theo cổng G0 | Cổng G0 | Platform Architect (Hoan) |
| 1.5 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-016, ADR-PSIM-020 | Platform Architect (Hoan) |
| 1.6 | 2026-12-30 | Author Agent (Claude) | Bảng 43: thêm R1-06c | ADR-PSIM-033 | Platform Architect (Hoan) |
| 1.7 | 2026-12-30 | Author Agent (Claude) | Bảng 43 và Hình 17: thêm R1-09f và R1-09g | TST-PSIM-004 bản 1.1 | Platform Architect (Hoan) |
| 1.8 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-054, Mục 6 | Platform Architect (Hoan) |
| 1.9 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-063, điểm PC-4 | Platform Architect (Hoan) |
| 1.10 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.11 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-070 | Platform Architect (Hoan) |
| 1.12 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Lời văn đề xuất, chưa có ADR; theo ADR-PSIM-079, Mục 4 | Platform Architect (Hoan) |
| 1.13 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095 | Platform Architect (Hoan) |

---

## 13. Work package của R1: từ trace tới tương quan

> **Trạng thái: đã duyệt.** Owner duyệt phần này ngày 2026-12-29, gồm W-1 đến W-11 ở Bảng 39. Cổng G0 đã đóng cùng ngày. R1 chỉ bắt đầu khi Owner cho phép riêng.

File này có bốn bảng đầu của Mục 13: từ trace lab tới message đã gom theo UE. Bốn bảng sau nằm ở `1_13_Work_package_cua_R1_nhan_dien_toi_nghiem_thu.md`.

**Cách đọc Bảng 41 đến Bảng 48.** Tám bảng có cùng sáu cột. Cột "Người" dùng ký hiệu của plan: C là Claude Code, O là Owner, T là Trace Custodian. Cột "Chờ" ghi mã phải xong trước; mã PD và OW là quyết định và đầu vào của Owner; dấu gạch nghĩa là bắt đầu được ngay sau G0. Chữ "(mới)" đánh dấu một lệnh chưa có. `<trace 20 MB>`, `<trace 200 MB>` và `<trace 1 GB>` là file của `make large-trace`.

### 13.5 Khởi động và trace

Nhóm này đứng đầu vì mọi phép kiểm về sau cần trace thật của lab. Bảng 41 có tám việc; ba việc đầu bắt đầu được ngay sau G0.

**Bảng 41 – Work package khởi động và trace**

| Mã | Người | Nội dung | Mục SAD | Phép kiểm chạy được | Chờ |
|---|---|---|---|---|---|
| R1-01a | C | Khởi động R1 sau cổng G0: issue và milestone, một dòng `STATUS.md` cho mỗi work package, có cột giờ mở và giờ merge pull request | G.4.1 | `make check` có phép thử mới so mã trong `STATUS.md` với Mục 13: không thiếu, không thừa mã nào | — |
| R1-01b | C | Áp bản pin của Wireshark mà Owner chọn ở G0. Giữ 4.6.11 thì chỉ chạy lại phép kiểm; sang 5.0 thì đổi `deploy/versions.env` và báo khác biệt | C.4.1, B.6.2 | `make doctor`, `make field-check` và `make test-golden` đạt trên bản đã chọn | — |
| R1-01c | C | Vá SAD cho các phát hiện còn mở của review: K-07 về công thức lab, K-09 về story nhảy trạng thái, K-10 về lỗi nhỏ | D.2, E.4.6, Z.4 | `make content-build` có phép thử âm mới: một step có trường lạ bị từ chối, và một story nhảy trạng thái bị từ chối | — |
| R1-02a | C | Trace lab của 1a, 2a, 4a, 5a cho hai thế hệ và `5g/1b`; mỗi biến thể một file, thêm một trace dài mỗi thế hệ | Z.4.3 | `make trace-check` đạt trên mười một trace mới; Owner xác nhận bảng kiểm | R1-01b |
| R1-02b | C | Lab 4G có hai eNB: trace của `4g/6a`, `4g/8a`, `4g/9a` | Z.4.1, Z.4.3 | `make trace-check` đạt trên ba trace mới; mỗi trace có đủ message mở đầu và kết thúc của họ procedure ở Bảng Z3-1 | R1-01b |
| R1-02c | C | Trace nhiều thuê bao: ít nhất ba UE chạy xen kẽ, cho mỗi thế hệ, trong đó một UE về idle rồi quay lại | C.6.4, Q6 | `make trace-check` đạt; phiếu ghi UE nào ứng với định danh thử nào | R1-01b |
| R1-02d | C | Trace thử giải mã: NAS có mã hoá cho hai thế hệ; SBI qua TLS kèm key log. Nếu network function không cho key log thì dùng trace tổng hợp giữa một client và một server | Z.4.4, OP-05 | `make trace-check` đạt; tshark trong image mở được HTTP/2 của trace TLS bằng key log đã giao | R1-01b |
| R1-02e | C | Khảo sát bảy biến thể lab chưa chắc: `4g/10a`, `4g/11a`, `5g/6a`, `5g/8a`, `5g/9a`, `5g/10a`, `5g/11a`; thử PacketRusher, và lab có hai MME hoặc hai AMF | Z.4.2, OP-06 | Mỗi biến thể trong bảy có một trace qua `make trace-check`, hoặc một dòng "chờ trace" ở `COVERAGE.md` kèm lệnh đã thử và lỗi nhận được | R1-02b |

Theo Bảng 41, Claude Code tự bắt được trace lab trên máy cloud, như đã làm với 3a ở R0. Owner chỉ xác nhận bảng kiểm. R1-02e là việc cần làm sớm, vì nó cho biết biến thể nào thật sự thiếu trace.

### 13.6 Nền tảng: quyền, audit, sao lưu

Trace thật chỉ được vào hệ thống khi đã có người dùng, audit và bản sao lưu. Bảng 42 làm ba thứ đó. Nhóm này không chờ trace, nên hợp để chạy song song.

**Bảng 42 – Work package của quyền, audit và sao lưu**

| Mã | Người | Nội dung | Mục SAD | Phép kiểm chạy được | Chờ |
|---|---|---|---|---|---|
| R1-03a | C | Vai, hàm chính sách ở tầng use case, và luật theo đối tượng của trace | G.1.2 | `make test-unit`: mỗi ô của Bảng G1-4 thuộc phạm vi R1 có một lời gọi được phép và một lời gọi bị từ chối | R1-01a |
| R1-03b | C | Audit log chỉ cho thêm, với các trường của Bảng G1-6, gồm chuỗi hash | G.1.4 | `make test-database`: sửa hoặc xoá một dòng bị từ chối; đổi một byte thì phép kiểm chuỗi chỉ đúng dòng sai | R1-03a |
| R1-03c | C | API kiểm token OIDC; Keycloak cho dev; bản ghi trace có tên người tải. Trace `real` vẫn bị từ chối theo mặc định cho tới R1-24a | G.1.2, B.7.3 | `make e2e`: thiếu token, token hết hạn và token sai đối tượng nhận đều cho 401; vai không đủ quyền cho 403 và một audit event | R1-03a |
| R1-03d | C | Web đăng nhập bằng PKCE; proxy theo `PSIM_VIEWER_LOGIN` | G.1.2, E.1.6 | `make e2e`: với `required`, file dưới `/static/` không tải được khi chưa đăng nhập; với chế độ mở thì tải được | R1-03c, PD-01 |
| R1-03e | C | Phần API mà ADR-PSIM-009 để lại: tài khoản database riêng cho `api` và `worker`, `Idempotency-Key`, xoá upload bỏ dở, giới hạn tần suất, kiểm đĩa còn dưới 10 phần trăm | G.1.2, B.7.1 | `make test-database`: tài khoản `api` không sửa được audit; gửi lại `POST /traces` với cùng khoá chỉ tạo một job | R1-03b |
| R1-04a | C | `psim backup`: PostgreSQL, `packs`, `vault`, cấu hình Keycloak; biên bản có điểm neo của audit log | G.2.4 | `make test-database`: biên bản có thời điểm, danh sách file, số thứ tự và hash cuối của audit; lần hai chỉ chép file mới | R1-03b, PD-12 |
| R1-04b | C | `psim restore`, cảnh báo sau 26 giờ, runbook cài đặt và runbook phục hồi | G.2.4 | `make test-restore` (mới): phục hồi trên một máy giả lập trống, rồi phép thử khói đạt; đồng hồ giả ở giờ 25 không báo, ở giờ 27 có báo | R1-04a |

Theo Bảng 42, R1-03b là việc mở khoá: audit log phải có trước sao lưu, trước việc duyệt và trước việc nhận trace thật.

### 13.7 Đọc trace và mức QR-02

Nhóm này sửa điểm chưa đạt của R0. Ở TST-PSIM-004, S4 mất 987 giây cho file 200 MB, và ước tính khoảng 80 phút cho 1 GB. Bảng 43 có bảy việc cho tốc độ và bộ nhớ (R1-09) và tám việc cho gộp file, giải mã và HTTP/2.

**Bảng 43 – Work package của phần đọc trace**

| Mã | Người | Nội dung | Mục SAD | Phép kiểm chạy được | Chờ |
|---|---|---|---|---|---|
| R1-05a | C | Gộp nhiều điểm bắt; ước lượng và chỉnh lệch đồng hồ; cho nhập độ lệch bằng tay | C.2.2 | `make test-component`: với hai file tổng hợp lệch 750 ms, sai số ước lượng dưới 1 ms; đổi thứ tự file vẫn cho cùng `trace_id` | R1-01b |
| R1-05b | C | Bỏ mọi mảnh IP của gói user plane; Probe gán đúng NAS khi một frame có hai UE, và không đếm thừa Security Mode Command gửi lại | C.2.2, C.3.2 | `make test-component`: không byte user plane nào của gói tổng hợp bị chia mảnh còn lại sau S1; báo cáo Probe có đúng số ngữ cảnh NAS | R1-01b |
| R1-05c | C | Bản nháp Topology Map, theo Bảng C2-2 | C.2.3 | `make test-golden`: trên mọi trace lab, loại node gợi ý khớp `topology.yaml`; node không gợi ý được phải được liệt kê, không đoán | R1-05a |
| R1-06a | C | S3 đọc NAS dùng EEA0 và NEA0, ghi trace dẫn xuất và phần NAS của `decode-report.json` | C.3.3 đến C.3.5 | `make test-golden`: mọi NAS dùng thuật toán null có loại message; trace dẫn xuất giữ nguyên số frame và độ dài từng frame | R1-01b |
| R1-06b | C | Trạng thái CIPHERED cho NAS có mã hoá; Security Context; luật cho NAS message container của ADR-PSIM-002 | C.3.4, C.3.10 | `make test-golden` trên trace NAS mã hoá: mọi NAS không đọc được là `ciphered` kèm lý do; không message nào bị đọc thành loại sai | R1-06a, R1-02d |
| R1-06c | C | Nối lại ngữ cảnh NAS sau idle: S3 nối kết nối mới với ngữ cảnh cũ bằng S-TMSI hoặc 5G-S-TMSI, theo ADR-PSIM-033 | C.3.2, C.4.2 | `make test-golden`: trên trace lab của case 4 và case 5, và hai trace dài, không NAS nào dùng thuật toán null còn là `nas.ciphered` | R1-06a, R1-08a, R1-08b |
| R1-07a | C | TLS với key log của trace lab: TLS 1.2 và 1.3, phiên bản và trạng thái của từng kết nối, mã lý do khi không mở được | C.3.6, C.3.9 | `make test-component`: hai phiên bản TLS mở được; thiếu Client Hello, thiếu đầu kết nối và thiếu dòng key cho ba mã lý do khác nhau; giá trị key không có trong log, manifest và báo cáo | R1-06a, R1-02d |
| R1-07b | C | HTTP/2: header HPACK thiếu, body multipart | C.3.7 | `make test-component`: trace cắt mất phần đầu kết nối cho `decode_quality` là `partial`, không đoán tên operation; mỗi phần của multipart là một message | R1-09b |
| R1-09a | C | Sửa M-2: bỏ display filter liệt kê số frame khi danh sách dài | C.4.5, C.4.6 | `make measure ARGS="index <trace 20 MB>"`: S4 dưới 120 giây, hiện là 404 giây; Message Index không đổi một byte | R1-01b |
| R1-09b | C | Sửa M-1: tách các PDU của HTTP/2 từ danh sách field, không đọc PDML | C.4.5 | `make test-golden` đạt mà không đổi `expected/`; `make measure ARGS="index <trace 200 MB>"`: S4 dưới 180 giây, hiện là 987 giây | R1-09a |
| R1-09c | C | Sửa M-3: hai làn, chia dải frame cho SCTP và UDP, chia làn TCP theo kết nối; ADR và bản vá C.2.5, C.4.6 | C.2.5, C.4.6 | `make test-component`: Message Index giống nhau từng byte khi chạy với 1, 2 và 4 tiến trình, kể cả khi ranh giới dải cắt qua một mảnh SCTP | R1-09b |
| R1-09d | C | Sửa M-4: file tạm ở đĩa dữ liệu; mặc định của `PSIM_WORKER_CONCURRENCY`; file cắt cho Detail pass từ 1 triệu frame | C.4.4, C.4.6, G.2.2 | `make measure ARGS="index <trace 1 GB>"` chạy xong với `/tmp` 2 GB và tổng bộ nhớ dưới 24 GB; Detail pass của một instance dùng dưới 1 GB | R1-09c |
| R1-09e | C | Đo QR-02 trên file 1 GB, và cập nhật TST-PSIM-004 | C.4.6 | `make measure ARGS="index <trace 1 GB>"`: S4 dưới 600 giây. Đo trên máy 4 nhân của cloud trước; đo lại trên máy 8 nhân khi có staging | R1-09d |
| R1-09f | C | S3 chỉ đọc các frame SCTP; trace có SCTP trong tunnel vẫn đọc nguyên; viết ADR | C.3.5, C.4.6 | `make test-component`: trace dẫn xuất giống từng byte so với cách đọc nguyên, kể cả trace có SCTP trong tunnel; `make measure ARGS="decipher <trace 1 GB>"`: tổng bộ nhớ dưới 2 GB, hiện là 10,9 GB | R1-09e |
| R1-09g | C | S2 đọc trace theo nhiều phần, dùng cách chia của R1-09c, rồi trộn frame lại đúng thứ tự; viết ADR | C.2.5, C.3.2, C.4.6 | `make test-component`: báo cáo Probe và bản nháp Topology Map giống từng byte khi chạy với 1, 2 và 4 tiến trình, và khi đọc nguyên trace; `make measure ARGS="probe <trace 1 GB>"`: tổng bộ nhớ dưới 4 GB với 4 tiến trình, hiện là 10,8 GB | R1-09f |

Hình 17 vẽ thứ tự của bảy việc R1-09 trong Bảng 43. Cách đọc: bốn khối đầu là bốn nguyên nhân chậm của TST-PSIM-004, hai khối cuối là hai stage tốn bộ nhớ; hình thoi là chỗ phải dừng nếu kết quả sai.

**Hình 17 – Đường đi tới mức 10 phút cho 1 GB**

```mermaid
flowchart TD
    A["R1-09a bỏ bộ lọc dài, M-2"]
    B["R1-09b đọc HTTP/2 từ danh sách field, M-1"]
    Q{"Message Index có giống cách cũ?"}
    X["Dừng và báo Owner"]
    C["R1-09c chia làn TCP theo kết nối, M-3"]
    D["R1-09d file tạm và giới hạn bộ nhớ, M-4"]
    E{"S4 của 1 GB dưới 600 giây?"}
    F["QR-02 đạt trên máy cloud"]
    Y["Gửi Owner số đo và các cách còn lại"]
    G["R1-09f S3 chỉ đọc frame SCTP"]
    H["R1-09g S2 đọc trace theo nhiều phần"]
    A --> B --> Q
    Q -->|"Không"| X
    Q -->|"Có"| C
    C --> D --> E
    E -->|"Có"| F
    F --> G --> H
    E -->|"Không"| Y
```

Theo Bảng 43 và Hình 17, R1-09b quyết định kết quả. Lượt đọc PDML chiếm hơn chín phần mười thời gian, nên các việc khác không bù được nếu nó hỏng. Khi bỏ lượt đó, ước tính cho 1 GB là khoảng 10 phút với một tiến trình: 6,4 phút của tshark và khoảng 3 phút của Python. Mức này sát ngưỡng, nên R1-09c vẫn cần. Các mức 120 và 180 giây ở R1-09a và R1-09b là mục tiêu suy từ số đo, chưa phải số đã đo. R1-09e đã cho 312 đến 345 giây với bốn tiến trình, nên QR-02 đạt trên máy cloud. R1-09f và R1-09g không cần cho QR-02; chúng bỏ giới hạn bộ nhớ của S2 và S3. Mức 2 GB và 4 GB của hai việc này cũng là mục tiêu suy từ số đo.

### 13.8 Message và tương quan

Nhóm này biến frame thành message có tên, rồi gom message theo UE. Bảng 44 có sáu việc cho adapter và bốn việc cho tương quan.

**Bảng 44 – Work package của adapter và tương quan**

| Mã | Người | Nội dung | Mục SAD | Phép kiểm chạy được | Chờ |
|---|---|---|---|---|---|
| R1-08a | C | Adapter 4G cho case 1 đến 5: S1AP, NAS-EPS, GTPv2-C, Diameter S6a và Gx | C.5.2, Z.1 | `make field-check` đạt; `make test-golden` mức 1 và 2 đạt trên trace 4G của R1-02a; không còn bản ghi `.unknown` | R1-06a, R1-02a |
| R1-08b | C | Adapter 5GS cho case 1 đến 5, phần N2, N1 và N4: NGAP, NAS-5GS, PFCP | C.5.3, Z.1 | Như R1-08a, trên trace 5GS của R1-02a, trừ message SBI | R1-06a, R1-02a |
| R1-08c | C | SBI: bảng operation sinh từ OpenAPI; notification qua callback | C.5.4, Z.3 | `make test-golden`: mọi request SBI của trace 5GS có tên operation; phép thử so từng tên trong `sbi.yaml` với OpenAPI của kho spec | R1-07b, R1-08b, R1-15c |
| R1-08d | C | Message của di động: handover trên S1AP và NGAP, GTPv2-C trên S10, End Marker của GTP-U | C.5.2, C.5.3 | `make field-check` đạt; `make test-golden` mức 1 và 2 đạt trên trace của R1-02b; message chưa có trace có phép thử trên frame tổng hợp | R1-08a, R1-08b, R1-02b |
| R1-08e | C | Các trường còn thiếu của Message Record: `dup_of`, `retrans_of`, `len`, và ba cờ `unreassembled`, `multi_ue`, `unknown_ie` | C.5.1 | `make test-component`: một gói bắt ở hai điểm cho một bản ghi gốc và một bản ghi có `dup_of`; một gói gửi lại có `retrans_of` | R1-05a, R1-08a |
| R1-08f | C | Adapter của X2AP và XnAP. Không biến thể P1 nào cần nó, nên lùi được sang R2 | C.5.2, C.5.3 | `make field-check ARGS="x2ap"` và `ARGS="xnap"` đạt; phép thử trên frame tổng hợp đạt | R1-08d |
| R1-10a | C | Identity graph: union-find, luật nối mạnh, gộp context, ghi nhận mâu thuẫn; bỏ giới hạn một UE | C.6.2, C.6.3 | `make test-unit`: hai context có hai IMSI không bao giờ gộp; đảo thứ tự đọc file cho cùng kết quả. `make test-golden` mức 3 đạt cho trace 4G | R1-08a, R1-08b |
| R1-10b | C | Luật kết thúc và luật thay thế: tái dùng TEID, đổi GUTI, UE về idle rồi quay lại | C.6.4 | `make test-golden` mức 3 trên trace nhiều thuê bao 4G: số UE Context bằng số UE thật | R1-10a, R1-02c |
| R1-10c | C | Tương quan 5GS qua SBI và PFCP | C.6.5 | `make test-golden` mức 3 trên trace nhiều thuê bao 5GS: số UE Context bằng số UE thật | R1-10b, R1-08c |
| R1-10d | C | Handover, đổi MME hoặc AMF, message nhiều UE, timeline của node, luật yếu ở lượt hai; đo tương quan | C.6.4, C.6.6, G.3.3 | `make accuracy` (mới, từ R1-17a): gộp sai bằng 0 và tách dưới 5 phần trăm, trên golden và trên file ghép 20 MB có UE biết trước | R1-10c, R1-08d, R1-17a |

Theo Bảng 44, adapter 4G và 5GS đi song song được. Tương quan thì phải nối tiếp, vì mỗi việc thêm luật lên cùng một đồ thị. R1-08f không chặn việc nào, nên là ứng viên đầu tiên để lùi khi thiếu thời gian.

Tóm lại, bốn nhóm này cho ra một Message Index đúng và nhanh, có UE cho từng message. File kế dùng nó để nhận diện, bind và trình bày.

---

*Hết phần này. Owner đã duyệt nội dung ngày 2026-12-29.*

---

*Hết part 12 of 13.*
