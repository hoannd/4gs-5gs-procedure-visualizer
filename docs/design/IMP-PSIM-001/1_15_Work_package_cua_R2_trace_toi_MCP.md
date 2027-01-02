# Kế hoạch implement PSIM — Work package của R2, từ trace tới MCP

## Document Control

| Field | Value |
|---|---|
| Document ID | IMP-PSIM-001 |
| Document Class | Plan |
| Title | Kế hoạch implement cho 4G EPS and 5GS Procedures Visualizer — Work package của R2, từ trace tới MCP |
| Short Name | Kế hoạch implement PSIM |
| Version | 1.14 |
| Status | Draft |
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
| Part | 15 of 16 *(đề xuất; mười bốn file đã duyệt giữ bản 1.13 cho tới khi phần này được duyệt)* |
| Sections In This Part | §14.5 đến §14.8 |
| Depends On | 1_14 |
| Creation Order | 15 of 16 |
| Parent Document | SAD-PSIM-001 |
| Parent Version | 1.30 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 1.14 | 2027-01-02 | Author Agent (Claude) | Bản nháp đầu của part này: work package của R2 | R1-25b | — |

---

## 14. Work package của R2: từ trace tới MCP

> **Trạng thái: đề xuất, chưa chốt.** Merge pull request chỉ đưa bản nháp vào repo. Bảng có hiệu lực khi Owner nói rõ là duyệt. R2 chưa mở, và chưa có dòng mã nào của R2 được viết.

File này có bốn bảng đầu của Mục 14: trace, key, kết cục lỗi và MCP. Bốn bảng sau nằm ở `1_16_Work_package_cua_R2_review_toi_nghiem_thu.md`.

**Cách đọc Bảng 57 đến Bảng 64.** Tám bảng có cùng sáu cột. Cột "Người" dùng ký hiệu của plan: C là Claude Code, O là Owner, T là Trace Custodian. Cột "Chờ" ghi mã phải xong trước; mã PD và OW là quyết định và đầu vào của Owner; mã R1 là việc còn mở của R1; dấu gạch nghĩa là bắt đầu được ngay khi Owner mở R2. Chữ "(mới)" đánh dấu một lệnh chưa có. `<trace 1 GB>` là file của `make large-trace`.

### 14.5 Khởi động và trace

Nhóm này đứng đầu vì failure signature và nhãn đều cần trace. Bảng 57 có chín việc. Năm việc bắt trace lab chạy song song được, vì mỗi việc dùng kịch bản lab riêng.

**Bảng 57 – Work package khởi động và trace của R2**

| Mã | Người | Nội dung | Mục SAD | Phép kiểm chạy được | Chờ |
|---|---|---|---|---|---|
| R2-01a | C | Khởi động R2 sau cổng G1: mở issue và milestone, thêm một dòng `STATUS.md` cho mỗi work package, và đổi trạng thái của Mục 14 sang Approved | G.4.1 | `make check`: phép thử của R1-01a so đủ mã của R2, không còn bỏ qua Mục 14 vì là bản nháp | — |
| R2-01b | C | Sửa luật nhận kiểu trace cho ba trace mà R1 nhận sai: `lab/5g/11a`, `long/4g/nas-ciphered`, `long/5g/sbi-tls` | C.2.4, C.7.6 | `make test-golden` chạy đủ 27 trace và đạt, không còn danh sách bỏ ra | R2-01a |
| R2-01c | C, O duyệt | Vá SAD ở hai chỗ R1 để lại: G.3.6 và W-10 nói khác nhau về "xong, chờ trace"; Bảng G3-4 nêu mức 5 khác với mã. Viết ADR trước khi vá | G.3.2, G.3.6 | `make accuracy` và `make test-golden` in đúng tên mức và đúng luật mà bản vá nêu; `make check` đạt | R2-01a |
| R2-01d | C, O xác nhận | Trace lab 4G của `2b`, `2c`, `2d`, `3b`, `4b`, `10b` | Z.4.3 | `make trace-check` đạt trên từng trace mới, hoặc có dòng "chờ trace" ở `COVERAGE.md` kèm lệnh đã thử và lỗi | R2-01a |
| R2-01e | C, O xác nhận | Trace lab 5GS của `2b`, `2c`, `2d`, `3b`, `4b`, `10b` | Z.4.3 | Như R2-01d | R2-01a |
| R2-01f | C, O xác nhận | Trace lab của `1c`, `1d`, `5b`, `10c`, `11b` cho hai thế hệ, tức mười biến thể. `10c` cần timer ngắn để không chờ hàng giờ. `11b` cần hai MME hoặc hai AMF | Z.4.2, Z.4.3 | Như R2-01d | R2-01a |
| R2-01g | C, O xác nhận | Khảo sát tám biến thể khó bắt: `6b`, `8b` hai thế hệ cần X2 hoặc Xn; `5g/3c`, `4c`, `4d`, `7b` cần RRC_INACTIVE | Z.4.2, OP-06 | Như R2-01d; báo cáo khảo sát ghi công cụ nào đã thử cho từng biến thể | R2-01a |
| R2-01h | C, O xác nhận | Trace lỗi cho hai thế hệ: bị từ chối, hết giờ chờ, không trả lời Paging, và handover chuẩn bị thất bại | Z.3.4, Z.4.3 | `make trace-check` đạt; phiếu ghi outcome mong đợi của từng procedure | R2-01a |
| R2-01i | T | Nhập trace thật kèm key, và trace cho chỗ trống của lab. Việc này chỉ làm trên máy `prod` | C.3.9, C.9 | Trên `prod`: `psim probe` và `psim decipher` chạy xong; lệnh quét của R1-13c không thấy định danh trong pack; `psim backup` đã đạt trong 24 giờ trước đó | R2-02c, R2-03f, R1-24a, OW-05, OW-06 |

Theo Bảng 57, năm việc từ R2-01d đến R2-01h phủ đủ 30 biến thể và các kết cục lỗi. R2-01g được làm sớm để biết biến thể nào thật sự thiếu trace. Nội dung không chờ trace; chỉ nhãn và failure signature chờ. R2-01i không chặn việc nào khác.

### 14.6 Key và giải mã

Nhóm này cho PSIM đọc được NAS mã hoá. Key là dữ liệu nhạy cảm nhất của hệ thống, nên Key Store và phần giải mã đi song song, rồi gặp nhau ở R2-03d. Bảng 58 có mười một việc.

**Bảng 58 – Work package của Key Store và giải mã**

| Mã | Người | Nội dung | Mục SAD | Phép kiểm chạy được | Chờ |
|---|---|---|---|---|---|
| R2-02a | C | Key Store với cặp khoá ở file riêng (PD-06): mã hoá lai, `api` chỉ có khoá công khai, chỉ `worker` mở được; audit mỗi lần nhập và mỗi lần dùng | C.3.9, G.1.3 | `make test-component`: tiến trình của `api` không mở được key. `make test-database`: mỗi lần nhập và dùng có một audit event; quét log, manifest và pack không thấy giá trị key | R2-01a |
| R2-02b | C | Chuyển bí mật của bí danh và key log TLS vào Key Store; lệnh xoá trace xoá luôn key của trace đó | C.9.4, C.3.9 | `make lab-evidence` cho pack giống bản trước từng byte; `make test-database`: sau `psim trace purge`, Key Store không còn key nào của trace | R2-02a |
| R2-02c | C | Sao lưu và phục hồi Key Store; lệnh đổi cặp khoá; runbook phục hồi thử mỗi quý | G.2.4, G.2.6 | `make test-restore`: máy thứ hai mở được key khi có khoá riêng, và báo lỗi rõ khi không có; sau khi đổi cặp khoá, key cũ vẫn dùng được | R2-02b, OW-09 |
| R2-02d | C | Điểm neo audit ở bên ngoài; rà phần gia cố container còn thiếu so với Bảng G1-7 | G.1.4, G.1.5 | `make test-database`: cắt phần đuôi của audit log thì `psim audit verify` báo lỗi. `make e2e` đạt với cấu hình đã gia cố | R2-01a, PD-07 |
| R2-03a | C | Khung `tools/nas-decipher`, là dự án riêng: hợp đồng vào ra, key qua file descriptor, ba thuật toán mã hoá và ba thuật toán toàn vẹn của mỗi thế hệ | C.3.3, C.3.4 | `make test-nas-decipher` (mới): đạt mọi bộ số thử mà 3GPP công bố; key không có trong tham số lệnh và log; phép thử import xác nhận không nối với mã dự án | R2-01a |
| R2-03b | C | Chuỗi key của 4G với ba mức: K cùng OPc, KASME, KNAS | C.3.3 | `make test-nas-decipher`: trên `long/4g/nas-ciphered`, ba mức key cho cùng bản rõ và mọi message qua MAC; key sai cho `nas_verify_failed` | R2-03a |
| R2-03c | C | Chuỗi key của 5GS với ba mức: K cùng OPc theo 5G AKA, KAMF, KNAS; mở NAS message container | C.3.4 | Như R2-03b, trên `long/5g/nas-ciphered` | R2-03a |
| R2-03d | C | S3 gọi `nas-decipher` với key từ Key Store, rồi ghi PCAPNG dẫn xuất | C.3.5, C.3.10 | `make test-golden`: với key đúng, mọi NAS của hai trace trên mở được; với key sai, bước giữ CIPHERED và có lý do | R2-02a, R2-03b, R2-03c |
| R2-03e | C | Ba cách xử lý khi trace không có Security Mode Command; nối ngữ cảnh mã hoá sau idle | C.3.2 | `make test-golden`: cắt Security Mode Command khỏi trace thì vẫn đọc được bằng key; hai trace trên không còn message nào là `nas_no_context` khi có key | R2-03d |
| R2-03f | C | Key log TLS đi qua Key Store cho trace `real`; bản tóm tắt cho kết nối TLS không đọc được, để gán CIPHERED theo thời gian | C.3.6, C.3.10 | `make test-golden`: `long/5g/sbi-tls` mở được bằng key log; khi bỏ key log, các bước SBI là CIPHERED, không phải NO_PACKET | R2-02b |
| R2-03g | C | Key đề xuất, lấy từ S6a hoặc N12 trong chính trace; chỉ dùng khi có người xác nhận | C.3.9 | `make test-component`: trace có vector xác thực cho một đề xuất; chưa xác nhận thì S3 không dùng; đề xuất và xác nhận đều có audit event | R2-03d |

Theo Bảng 58, R2-03a là việc có rủi ro kỹ thuật cao nhất, vì mọi thứ về NAS đứng trên nó. Nó được thử bằng bộ số đã công bố trước khi chạm vào trace. Mọi phép thử trong repo chỉ dùng key của SIM thử. Key thật chỉ có ở máy `prod`, sau R2-02c. EAP-AKA' và dẫn xuất key khi di chuyển không thuộc R2, theo SAD.

Hình 20 vẽ chỗ key được phép có mặt. Cách đọc: mũi tên là đường đi của key; chỗ không có mũi tên là chỗ key không tới được.

**Hình 20 – Đường đi của key từ người nhập tới nas-decipher**

```mermaid
flowchart LR
    TC["Trace Custodian nhập key"] --> API["api: mã hoá bằng khoá công khai"]
    API --> KS["Key Store: chỉ có dạng mã hoá"]
    KS --> WK["worker: mở bằng khoá riêng"]
    WK -->|"file descriptor"| ND["nas-decipher: tiến trình ngắn"]
    ND --> PC["PCAPNG dẫn xuất, không có key"]
    API --> AU["Audit: ai, lúc nào, mã key"]
    WK --> AU
```

Theo Hình 20, giá trị của key không bao giờ tới trình duyệt, log hay pack. Audit chỉ ghi mã của key, không ghi giá trị. Khi đã có bản rõ của NAS, PSIM có thể nói chính xác hơn về kết cục lỗi, là việc của nhóm kế.

### 14.7 Kết cục và sai lệch

Nhóm này trả lời hai câu hỏi của người phân tích lỗi: procedure kết thúc ra sao, và nó khác luồng chuẩn ở đâu. Bảng 59 có mười việc. Phần lớn chuỗi dài nhất nằm ở đây, nên nhóm này được ưu tiên.

**Bảng 59 – Work package của kết cục và sai lệch**

| Mã | Người | Nội dung | Mục SAD | Phép kiểm chạy được | Chờ |
|---|---|---|---|---|---|
| R2-04a | C | Ngôn ngữ failure signature đầy đủ: `late`, `final: false`, điều kiện "có số tạm mới", giới hạn ghi đè theo trace. Sửa outcome `late` của năm trace 4G | C.7.8 | `make accuracy ARGS="--require detection"` đạt, hiện là 50 trên 55 outcome đúng; mỗi phần có một ví dụ khớp và một ví dụ không khớp ở `make test-unit` | R2-01a |
| R2-04b | C, O duyệt | Failure signature của 4G: reject, cause và timeout, gồm T3450 của `4g/tau`, T3422 của `4g/detach`, Paging không trả lời, và timer của handover S1 | Z.3.4 | `make content-build` đạt; `make accuracy` cho đúng outcome trên mọi trace lỗi 4G của R2-01h; `verification.yaml` có clause của từng timer | R2-04a, R2-01h |
| R2-04c | C, O duyệt | Failure signature của 5GS, gồm T3550 của `5g/registration-update`, Paging không trả lời, và timer của handover N2 | Z.3.4 | Như R2-04b, với 5GS | R2-04a, R2-01h |
| R2-04d | C | Pack của kết cục lỗi theo PD-05: chọn pack lỗi ở bộ chọn, tên của cause ở dải outcome, chỗ dừng trên diagram | C.7.9, C.8.6, E.3.4 | `make e2e-viewer`: mở pack lỗi của một biến thể, thấy tên cause và bước cuối cùng có gói; pack thành công vẫn là mặc định | R2-04b, R2-04c, PD-05 |
| R2-04e | C, O dán nhãn | Nhãn outcome cho trace lỗi, rồi đo lại | G.3.3 | `make accuracy`: đúng outcome từ 95 phần trăm, có số đếm cạnh tỉ lệ, tính riêng cho success, failure và timeout | R2-04b, R2-04c |
| R2-05a | C | Deviation engine, lượt 1 đến 3: trạng thái và thời điểm của bước, so key IE với `expect`, thứ tự; ghi `deviation.json` | C.11.2, C.11.3, C.11.5 | `make test-unit`: mỗi loại sai lệch của ba lượt này có một ví dụ đúng và một ví dụ không phải sai lệch; lược đồ có ở `make schemas` | R2-04a |
| R2-05b | C | Lượt 4 đến 6: message thừa, procedure chạy cùng lúc, cause lỗi, timeout, và phần `limits` | C.11.3, C.11.6 | Như R2-05a, với ba lượt này; một giao diện vắng mặt vào `limits`, không thành `missing_step` | R2-05a |
| R2-05c | C | So hai instance của cùng biến thể: điểm rẽ và các chiều của Bảng C11-4 | C.11.4 | `make test-golden`: so một lần attach thành công với một lần bị từ chối thì điểm rẽ là đúng bước đã ghi trong phiếu | R2-05b, R2-01h |
| R2-05d | C | Lớp sai lệch trên diagram và dấu ở popup, là W-5 của R1 | E.3.4, C.11.5 | `make e2e-viewer`: bật lớp này thì bước sai lệch có dấu và câu giải thích; `make web-check` kiểm tương phản ở hai theme | R2-05b |
| R2-05e | C | Đo sai lệch giả trên bộ đã dán nhãn, rồi đề xuất ngưỡng độ trễ cho PD-10 | G.3.3, C.11.3 | `make accuracy`: số sai lệch mức cảnh báo trở lên trên trace thành công bằng 0; báo cáo in phân bố độ trễ | R2-05b, R2-04e |

Theo Bảng 59, kết cục lỗi đi trước, vì deviation engine dùng lại cause và timeout của nó. Hai việc nội dung, R2-04b và R2-04c, cần Owner duyệt vì chúng nêu timer của spec. Mức "sai lệch giả bằng 0" là một tiêu chí của R2, nên R2-05e đo nó sớm, trước khi có 30 biến thể mới.

### 14.8 MCP cho AI client

Nhóm này mở dữ liệu của PSIM cho một AI client, với nhiều giới hạn. PSIM không tự gọi model nào. Bảng 60 có năm việc.

**Bảng 60 – Work package của MCP server**

| Mã | Người | Nội dung | Mục SAD | Phép kiểm chạy được | Chờ |
|---|---|---|---|---|---|
| R2-06a | C | Khung `psim mcp`: stdio, khai model lúc khởi chạy, token do Admin cấp và chỉ giữ mã băm, audit theo Bảng E7-9 | E.7.1, E.7.6, E.7.7 | `make test-mcp` (mới), nhóm giao thức và nhóm luật chọn model: stdout chỉ có message của giao thức, kể cả khi log ở mức chi tiết nhất | R2-01a |
| R2-06b | C | Tám tool đọc không cần Deviation Report; privacy gate; trần kích thước và phân trang | E.7.2, E.7.4 | `make test-mcp`, nhóm kết quả, riêng tư và giới hạn: gọi mọi tool và mọi trang, không thấy định danh nào của SIM thử | R2-06a, PD-09 |
| R2-06c | C | `get_deviations`, `compare_procedures` và `propose_annotation`; tám luật của bản nháp; ba prompt và bốn resource | E.7.2, E.7.3, E.7.5 | `make test-mcp`, nhóm hợp đồng và bằng chứng: mỗi luật có một bản nháp sai bị từ chối; một bản nháp đúng vào hộp chờ | R2-06b, R2-05c, R2-07c |
| R2-06d | C | Phép thử đầu cuối với một client theo kịch bản; đưa hai dòng bất biến của MCP vào `make test-golden` | E.7.7, G.3.2 | `make test-mcp` đạt đủ tám nhóm tự động của Bảng E7-10; `ARGS="-m invariant"` có hai dòng mới của Bảng G3-2 | R2-06c |
| R2-06e | O, C giúp | Đo với model thật trên một bộ câu hỏi cố định, chỉ dùng trace lab; người chấm là Owner | E.7.7, OP-09 | Báo cáo trong `docs/test/` có câu hỏi, câu trả lời và điểm theo ba tiêu chí của Bảng E7-10; `psim audit verify` đạt sau các phiên đo | R2-06d, OW-10 |

Theo Bảng 60, bốn việc đầu không cần model nào để thử. Chỉ R2-06e cần AI client mà Owner chọn, và nó chỉ dùng trace lab. AI chỉ ghi được bản nháp; một người phải chấp nhận thì bản nháp mới vào pack.

Tóm lại, bốn nhóm này làm ra phần phân tích mới của R2: đọc được nhiều hơn, gọi tên được lỗi, và nói được chỗ khác chuẩn. Bốn nhóm còn lại đưa phần đó tới người dùng và tới production.

---

*Hết phần này. Nội dung là bản nháp, chờ Owner duyệt.*

---

*Hết part 15 of 16.*
