# Giải pháp kiến trúc chi tiết — Chiến lược kiểm thử

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Chiến lược kiểm thử |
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
| Part | 43 of 50 |
| Sections In This Part | §G.3.1 đến §G.3.6 |
| Depends On | C08, E04, Z04 |
| Creation Order | 42 of 50 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của part | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Phép thử bất biến về định danh; điều kiện so pack từng byte; tiêu chí R1 thêm audit và sao lưu | D-2; D-5, D-6 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản khi phê duyệt; nội dung part này không đổi | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | QD-1 đến QD-13 | Platform Architect (Hoan) |
| 1.2 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.3 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-005 | Platform Architect (Hoan) |
| 1.4 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-004 | Platform Architect (Hoan) |
| 1.5 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-007 | Platform Architect (Hoan) |
| 1.6 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-006 | Platform Architect (Hoan) |
| 1.7 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-002 | Platform Architect (Hoan) |
| 1.8 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-009 | Platform Architect (Hoan) |
| 1.9 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-010 | Platform Architect (Hoan) |
| 1.10 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-003 | Platform Architect (Hoan) |
| 1.11 | 2026-12-28 | Author Agent (Claude) | Bảng G3-4: mức 1 so thêm `kind`, `cause_class`, `attrs`, `flags` và message chứa nó; mức 2 so message của bảng kiểm; định dạng của `expected/` | ADR-PSIM-012 | Platform Architect (Hoan) |
| 1.12 | 2026-12-28 | Author Agent (Claude) | Bảng G3-6 và mục G.3.5: ảnh chụp đổi thì phép thử trượt cho tới khi ảnh được ghi lại; một file SVG đủ cho hai theme | ADR-PSIM-008 | Platform Architect (Hoan) |
| 1.13 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013, T-1 | Platform Architect (Hoan) |
| 1.14 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013 | Platform Architect (Hoan) |
| 1.15 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-014 | Platform Architect (Hoan) |
| 1.16 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-015 | Platform Architect (Hoan) |
| 1.17 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.18 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Cổng G0 | Platform Architect (Hoan) |
| 1.19 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | K-07, K-09, K-10 | Platform Architect (Hoan) |
| 1.20 | 2026-12-30 | Author Agent (Claude) | Mục G.3.3: file nhãn, hai số đo mới, cách ghép, mẫu số và cổng | ADR-PSIM-016, 017, 019, 020, 024, 025 | Platform Architect (Hoan) |
| 1.21 | 2026-12-30 | Author Agent (Claude) | Mức so golden của biến thể chưa có nội dung | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | Instance con không khớp nhãn thì không tính; phép đo trên trace ghép | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Mục G.3.4: bước được tính và bước neo của phép bind thử; Bảng G3-5: dòng "Bind thử" | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Mục G.3.5: trình duyệt đích đã chốt; công cụ và mức của phép kiểm tiếp cận | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## G.3 Chiến lược kiểm thử và nghiệm thu

Chương này mô tả cách PSIM được kiểm thử, và điều gì phải đúng để một release được coi là xong. Nhiều chương trước đã hẹn một phép thử cụ thể về đây: hồi quy khi đổi bản Wireshark, quét key trong đầu ra, quét định danh trong kết quả tool, tỉ lệ xác nhận của binding theo vị trí, đo thời gian mở popup. Chương này gom chúng vào một khung.

PSIM có một đặc điểm làm việc kiểm thử khác với một ứng dụng web thông thường. Phần khó nhất của nó không phải là mã do dự án viết, mà là cách mã đó cư xử trước dữ liệu thật: một bộ giải mã rất lớn của bên thứ ba, đọc trace từ mạng của nhiều hãng, rồi đưa qua các luật có tính kinh nghiệm để nối UE, nhận procedure và gán bước. Một phép thử đơn vị chứng minh hàm chạy đúng; nó không chứng minh signature của Attach nhận ra một Attach thật. Vì vậy chiến lược có hai trụ: kiểm thử phần mềm theo cách quen thuộc, và đo độ chính xác trên trace đã được con người dán nhãn.

Chương có sáu mục: các tầng kiểm thử; golden trace; đo độ chính xác; kiểm thử nội dung; kiểm thử giao diện; và tiêu chí nghiệm thu theo release.

Chương này là thiết kế, mang nhãn **Đề xuất — chờ duyệt**. Các ngưỡng số là giá trị tôi đề xuất để bắt đầu; chúng cần được Anh duyệt, và một số chỉ đặt được sau khi có số đo đầu tiên.

### G.3.1 Các tầng kiểm thử

Mục này nêu các tầng, mỗi tầng kiểm gì, và chạy khi nào.

Hình G3-1 vẽ các tầng. Cách đọc: đi từ dưới lên, mỗi tầng chạy chậm hơn và ít phép thử hơn tầng dưới; khung bên phải là các phép thử cắt ngang mọi tầng.

**Hình G3-1 – Các tầng kiểm thử**

```mermaid
flowchart BT
  subgraph PYR["Tầng"]
    direction BT
    U["Đơn vị: logic lõi, không có công cụ ngoài"]
    C["Thành phần: adapter chạy với công cụ thật"]
    P["Pipeline: golden trace, từ file tới pack"]
    E["Đầu cuối: giao diện trên bản build thật"]
    A["Nghiệm thu: tiêu chí của release"]
    U --> C
    C --> P
    P --> E
    E --> A
  end
  subgraph INV["Bất biến, kiểm ở mọi tầng có thể"]
    I1["Tái lập: cùng đầu vào, cùng đầu ra"]
    I2["Riêng tư: không định danh thật ở lối ra"]
    I3["Key: không giá trị key ở đầu ra nào"]
    I4["Lược đồ: mọi file sinh ra hợp lệ"]
    I5["Quyền: ma trận vai được giữ"]
  end
  P -.-> INV
  E -.-> INV
```

Theo Hình G3-1, có hai loại phép thử. Loại theo tầng kiểm một chức năng. Loại bất biến kiểm một điều phải luôn đúng, bất kể chức năng nào đang chạy.

Bảng G3-1 nêu từng tầng. Cách đọc: cột "Chạy khi" quyết định một phép thử được phép chậm tới đâu.

**Bảng G3-1 – Các tầng kiểm thử**

| Tầng | Kiểm gì | Công cụ | Chạy khi |
|---|---|---|---|
| Đơn vị | Logic của `psim_core`: identity graph, matcher, thuật toán bind, deviation engine, privacy filter, layout của renderer | pytest, Vitest | Mọi commit |
| Thành phần | Mỗi adapter với công cụ thật của nó: tshark và sharkd trong image được pin, `nas-decipher`, DuckDB, PostgreSQL | pytest, trong container | Mọi commit chạm vào adapter; hằng đêm |
| Pipeline | Một trace đi qua S1 đến S9; so với kết quả mong đợi | pytest với bộ golden trace | Hằng đêm; mọi thay đổi của bộ giải mã, signature hoặc luật tương quan |
| Đầu cuối | Hành trình của người dùng trên bản build thật | Playwright | Hằng đêm; trước mỗi release |
| Nghiệm thu | Tiêu chí của mục G.3.6 | Danh sách kiểm, một phần thủ công | Trước mỗi release |

Theo Bảng G3-1, ranh giới giữa hai tầng đầu đi theo kiến trúc hexagonal của mục B.4.2. Logic lõi được thử với port giả, nên nhanh. Adapter được thử với công cụ thật, không với bản giả của công cụ. Lý do: lỗi của adapter hầu hết đến từ hành vi thật của tshark, ví dụ một field vắng mặt, một frame có hai PDU, hoặc một preference có mặc định bất ngờ. Chương C.4 và C.3 ghi lại nhiều trường hợp như vậy, tìm được bằng cách chạy thử. Một bản giả của tshark chỉ biết những điều người viết nó đã biết.

Bảng G3-2 nêu các phép thử bất biến. Cách đọc: cột "Nguồn" trỏ tới chỗ cam kết được đặt ra.

**Bảng G3-2 – Phép thử bất biến**

| Bất biến | Cách kiểm | Nguồn |
|---|---|---|
| Tái lập | Chạy pipeline hai lần trên cùng trace và cùng Decode Manifest; pack giống nhau từng byte. Chạy với số dải frame khác nhau; Message Index giống nhau. File `run.json` không tham gia phép so, vì nó ghi thời điểm và digest của image | QR-03, C.1.3 |
| Định danh | Gộp cùng các file gốc trên hai máy khác nhau; `trace_id` giống nhau. Đổi một signature rồi phát hiện lại; instance cũ còn nguyên và mở được. Tính lại mọi mã băm từ file đã ghi; không mã nào lệch | B.5.2, B.5.6, AD-19 đến AD-21 |
| Riêng tư ở pack | Dùng golden trace có định danh đã biết; quét mọi file của pack `pseudonymized`, kể cả byte đã che, tìm từng định danh | C.9.4 |
| Riêng tư ở MCP | Gọi mọi tool, mọi trang, trên cùng trace; quét toàn bộ đầu ra | E.7.7 |
| Riêng tư ở log | Chạy pipeline; quét log của mọi container | C.9.5 |
| Key | Dùng key thử có giá trị đã biết; quét Decode Manifest, pack, log, báo cáo của `nas-decipher`, và kết quả tool | C.3.9, quy tắc 4 |
| Lược đồ | Mọi file JSON sinh ra được kiểm với lược đồ của Phụ lục Z.2 và mục C.11.5 | B.7.1 |
| Quyền | Với mỗi ô của Bảng G1-4: một lời gọi được phép thành công, một lời gọi không được phép bị từ chối và sinh audit event | G.1.2 |
| Audit | Mọi thao tác của Bảng E5-6 sinh đúng một sự kiện; chuỗi hash kiểm được | G.1.4 |
| Stdout của MCP | Chỉ có message của giao thức | E.7.1 |

Theo Bảng G3-2, ba dòng về riêng tư và một dòng về key là các phép thử vét cạn: chúng quét toàn bộ đầu ra, không lấy mẫu. Chúng rẻ để chạy, và là lưới cuối cùng trước loại lỗi mà sản phẩm ít chịu được nhất.

### G.3.2 Golden trace và kiểm thử hồi quy của pipeline

Golden trace là nền của tầng pipeline. Mục này định nghĩa nó, nêu nguồn, và nêu cách so sánh.

Một golden trace là một gói gồm năm phần: file trace; Topology Map của nó; khối `inputs` của Decode Manifest, gồm `key_id` cố định và key nếu có; kết quả mong đợi của từng stage; và nhãn do con người xác nhận, dùng ở mục G.3.3. Nó được đối xử như mã nguồn: có phiên bản, có review, và có người chịu trách nhiệm.

Bảng G3-3 nêu bốn nguồn. Cách đọc: cột "Ở đâu" quan trọng vì không phải trace nào cũng được phép nằm trong kho mã.

**Bảng G3-3 – Nguồn của golden trace**

| Nguồn | Dùng cho | Ở đâu |
|---|---|---|
| Trace lab, tạo theo Phụ lục Z.4 | Mỗi biến thể có ít nhất một trace; trace có K và OPc đã biết cho `nas-decipher`; trace SBI có key log | Kho của phép thử, cạnh mã nguồn |
| Trace tổng hợp nhỏ, sinh bằng script | Trường hợp biên: frame nhiều PDU, frame hỏng, NAS message container, tái dùng TEID | Kho mã; script sinh ra trace là một phần của phép thử |
| Trace thật do Anh cung cấp, theo Q9 | Hành vi của thiết bị thật; trace dài nhiều thuê bao | Chỉ trong Trace Vault của hệ thống on-prem; không vào kho mã |
| Trace ghi lại từ phiên live | Phát lại segment cho pipeline tăng dần | Như trace lab |

Theo Bảng G3-3, bộ golden có hai phần. Phần công khai trong nội bộ dự án chạy trong CI. Phần riêng, từ trace thật, chỉ chạy được trên hệ thống on-prem, bằng một lệnh mà Trace Custodian khởi chạy; kết quả của nó là một báo cáo không chứa định danh. Phần riêng không thể là điều kiện chặn của CI, nhưng nó là điều kiện của việc đổi bản giải mã trên hệ thống thật.

**So sánh.** Kết quả của một lần chạy được so với kết quả mong đợi ở sáu mức. Bảng G3-4 nêu chúng. Cách đọc: mức sau chỉ có nghĩa khi mức trước khớp.

**Bảng G3-4 – Sáu mức so sánh của hồi quy pipeline**

| Mức | So cái gì | Khi khác |
|---|---|---|
| 1. Message Index | Với từng message key: `msg_type`, `kind`, message chứa nó, hai node, giao diện, định danh, `txn`, `cause`, `cause_class`, `attrs`, `cipher_state`, `decode_quality`, `flags` | Lỗi cứng |
| 2. Message detail | Với các message trong bảng kiểm của trace: tên field, giá trị, vị trí byte, IE của spec đã ghép. Nhãn hiển thị được so riêng | Khác ở tên field hoặc giá trị là lỗi cứng; khác ở nhãn là khác biệt mềm |
| 3. UE Context | Cách chia message vào các UE | Lỗi cứng |
| 4. Procedure Instance | Họ, biến thể, outcome, tập message, điểm tin cậy trong một sai số nhỏ | Lỗi cứng |
| 5. Binding | Với biến thể đích: bước nào gắn với message key nào, trạng thái, `method` | Lỗi cứng |
| 6. Pack | Từng byte của pack, khi mọi phiên bản và mọi đầu vào giữ nguyên | Lỗi cứng: vi phạm QR-03 |

Theo Bảng G3-4, chỉ có một loại khác biệt mềm: nhãn hiển thị của Wireshark. Một bản Wireshark mới có thể đổi lời của một nhãn mà không đổi nghĩa. Khác biệt mềm không làm phép thử trượt; nó đi vào báo cáo để một người đọc. Mọi khác biệt khác là lỗi, cho tới khi một người quyết định rằng kết quả mới mới là đúng. Trace của biến thể chưa có scenario và signature chỉ được so ở mức 1 và 2.

Mức 1 so mọi trường mà stage S5 đến S7 đọc, vì một khác biệt ở đó làm đổi kết quả của các mức sau. Kết quả mong đợi của hai mức đầu nằm trong thư mục `expected/` của từng trace: `message-index.jsonl` có một dòng cho mỗi message key, và `message-detail/<key>.json` có một file cho mỗi message của bảng kiểm. Lệnh `make test-golden` chạy phép so này.

Mức 6 cần một điều kiện để so được từng byte. File `pack.json` ghi người duyệt và thời điểm duyệt; hai giá trị đó là đầu vào do con người tạo, không phải kết quả tính toán. Phép thử vì vậy truyền vào các giá trị cố định cho người chuẩn bị, người duyệt, thời điểm duyệt, và bộ đếm của `pack_id`. Khoá thử cũng mang `key_id` cố định, vì `key_id` nằm trong `inputs` của manifest.

Hình G3-2 vẽ vòng hồi quy. Cách đọc: đi từ trên xuống; hình thoi thứ hai là quyết định của con người, đã vẽ ở Hình B6-3 cho trường hợp đổi bản giải mã.

**Hình G3-2 – Vòng hồi quy trên golden trace**

```mermaid
flowchart TD
  A["Thay đổi: mã, bộ giải mã, signature, luật tương quan, hoặc adapter"]
  B["Chạy pipeline trên bộ golden trace"]
  C["So sáu mức với kết quả mong đợi"]
  D{"Có khác biệt cứng?"}
  E["Đạt: báo cáo liệt kê khác biệt mềm, nếu có"]
  F["Báo cáo khác biệt: theo trace, theo mức, theo message key"]
  G{"Người xét: kết quả mới đúng hơn?"}
  H["Sửa thay đổi"]
  I["Cập nhật kết quả mong đợi, qua review riêng, kèm lý do"]
  A --> B
  B --> C
  C --> D
  D -->|"Không"| E
  D -->|"Có"| F
  F --> G
  G -->|"Không"| H
  G -->|"Có"| I
  H --> B
  I --> B
```

Theo Hình G3-2, việc cập nhật kết quả mong đợi là một thay đổi có review riêng. Nó không được gộp vào cùng commit với thay đổi gây ra nó mà không ai nhìn. Một bộ kết quả mong đợi được sửa cho khớp một cách máy móc không còn kiểm được gì.

**Giải mã NAS.** Trace lab có K và OPc đã biết, theo mục Z.4.4, cho ba phép thử. Với key đúng, mọi message NAS của trace phải giải mã được, phải qua phép kiểm MAC, và phải khớp bản rõ mong đợi. Với key sai, `nas-decipher` phải báo lỗi kiểm và để nguyên message; kết quả là trạng thái CIPHERED với lý do `nas_verify_failed`. Và với key ở từng mức trong ba mức của mục C.3.3, kết quả phải giống nhau.

**Độ lớn của bộ.** Bộ golden lớn dần theo release, theo mục G.3.6. Thời gian chạy cả bộ được theo dõi; khi nó vượt một đêm, bộ được chia thành phần chạy hằng đêm và phần chạy trước release.

### G.3.3 Đo độ chính xác của detection và binding

Tương quan, phát hiện và binding dùng luật có tính kinh nghiệm: trọng số của discriminator, ngưỡng của điểm tin cậy, thứ tự ưu tiên của các pha bind. Hồi quy cho biết kết quả có đổi hay không. Nó không cho biết kết quả tốt tới đâu. Mục này nêu cách đo điều thứ hai.

**Nhãn đúng.** Mọi phép đo cần một câu trả lời đúng để so. Với mỗi golden trace, con người xác nhận ba thứ: message nào thuộc UE nào; mỗi procedure bắt đầu và kết thúc ở đâu, thuộc biến thể nào, với outcome gì; và với biến thể đích, bước nào ứng với message nào. Với trace lab, phần lớn nhãn có sẵn từ cách trace được tạo: người chạy lab biết mình vừa làm Attach với một SIM. Với trace thật, nhãn đến từ việc review trong Studio.

Có một nguy cơ vòng lặp ở đây, và cần nói ra. Một binding set đã duyệt là một nguồn nhãn tự nhiên. Nhưng Reviewer bắt đầu từ kết quả tự động, nên có xu hướng chấp nhận nó. Nhãn lấy từ đó sẽ thiên về phía hệ thống. Để giảm thiên lệch, một phần của bộ nhãn được làm mù: người dán nhãn làm việc từ trace và scenario, không thấy đề xuất của hệ thống.

**File nhãn.** Nhãn của một trace nằm ở `labels.yaml`, cạnh trace, theo lược đồ `test/golden/schemas/labels-1.json`. Nhãn chỉ tới message bằng số frame của file gốc, như Wireshark hiện. Khi một frame có nhiều message, nhãn thêm vị trí của message, ví dụ `"669.2"`. File ghi ai dán nhãn, có làm mù hay không, và đã được xác nhận hay chưa. Nhãn chưa được xác nhận vẫn được dùng để đo, và báo cáo ghi `DRAFT` cạnh tên trace.

Bảng G3-5 nêu các số đo. Cách đọc: cột "Mức đề xuất" là mục tiêu trên bộ golden; chỗ ghi "sau số đo đầu" là chỗ tôi chưa đủ căn cứ để đề xuất một con số.

**Bảng G3-5 – Số đo độ chính xác**

| Nhóm | Số đo | Định nghĩa | Mức đề xuất |
|---|---|---|---|
| Tương quan | Tỉ lệ gộp sai | Số UE Context chứa message của hai UE thật, trên tổng số | 0 |
| Tương quan | Tỉ lệ tách | Số UE thật bị chia thành nhiều UE Context, trên tổng số | Dưới 5 phần trăm |
| Tương quan | Phần liên kết yếu | Phần message được nối chỉ bằng luật kề nhau về thời gian | Báo cáo; không đặt ngưỡng |
| Tương quan | Message bị sót | Phần message của UE thật mà không thuộc UE Context nào | Báo cáo; không đặt ngưỡng |
| Tương quan | Message bị gán thừa | Phần message của node, không thuộc UE nào, mà nằm trong một UE Context | Báo cáo; không đặt ngưỡng |
| Phát hiện | Độ phủ | Phần procedure thật được nhận thành instance | Từ 95 phần trăm, với biến thể P1 |
| Phát hiện | Độ đúng | Phần instance ứng với một procedure thật | Từ 95 phần trăm |
| Phát hiện | Đúng biến thể | Phần instance có biến thể dẫn đầu là biến thể thật | Từ 90 phần trăm |
| Phát hiện | Đúng outcome | Phần instance có category của outcome đúng | Từ 95 phần trăm |
| Phát hiện | Hiệu chỉnh của điểm tin cậy | Phần instance ở mức "Chắc" mà đúng cả biến thể | Từ 95 phần trăm |
| Binding | Độ đúng theo `method` | Phần binding trỏ đúng message, tính riêng cho từng `method` | Từ 99 phần trăm cho `anchor` và `typed`; sau số đo đầu cho các loại khác |
| Binding | Độ phủ | Phần bước có message trong trace mà được gắn | Từ 95 phần trăm |
| Binding | Bind thử | Phần lần chạy có nhãn bước đạt hai ngưỡng của mục G.3.4 | Mọi lần chạy |
| Binding | Tỉ lệ xác nhận của binding theo vị trí | Phần binding `positional` mà Reviewer giữ nguyên | Sau số đo đầu |
| Binding | Số lần ghi đè trên một pack | Lấy từ audit event của Bảng E5-6 | Báo cáo; theo dõi xu hướng |
| Deviation | Sai lệch giả | Số sai lệch mức cảnh báo trở lên trên các trace thành công đã dán nhãn | 0 |

Theo Bảng G3-5, hai số đo có mức đề xuất là 0, và đó là hai lỗi nặng nhất. Gộp hai thuê bao thành một làm mọi kết luận phía sau sai, và làm bằng chứng của người này hiện dưới procedure của người kia. Báo sai lệch trên một trace tốt làm người dùng thôi tin vào lớp sai lệch. Thiết kế đã nghiêng về phía an toàn ở cả hai: luật liên kết yếu không tự gộp UE, theo mục C.6.2; và engine chỉ báo khi trace đủ để khẳng định, theo mục C.11.6.

**Ghép procedure thật với instance.** Một instance ứng với một procedure thật khi hơn một nửa số message của instance là message của đúng UE đó, trong khoảng từ đầu tới cuối procedure. Mỗi bên được ghép tối đa một lần, và cặp trùng nhiều nhất được ghép trước. Biến thể không tham gia phép ghép, để một lần nhầm biến thể hiện trong ma trận nhầm lẫn. Instance con không khớp nhãn nào thì không tính.

**Mẫu số.** Các số đo "Đúng biến thể" và "Đúng outcome" chia cho số instance đã ghép. Instance thừa đã bị trừ ở "Độ đúng", nên không bị trừ lần nữa.

**Binding được tính.** Chỉ binding của instance có đúng biến thể được tính. Khi biến thể sai, mọi bước có nhãn bị tính là không có binding. Một binding đúng khi mọi message của nó nằm trong nhãn của bước.

**Lệnh và cổng.** `make accuracy` chạy S1 tới S7 trên mọi trace có nhãn và in báo cáo. Bình thường lệnh chỉ báo cáo. Với `ARGS="--require <nhóm>"`, lệnh trượt khi một mức của nhóm đó không đạt hoặc chưa có dữ liệu. Phép đo thứ hai dùng một trace ghép có UE biết trước, bằng `make accuracy LARGE_MB=20`.

Bảy điểm về cách tính này được chốt ở ADR-PSIM-019.

Ba số đo trả lời ba câu hỏi thiết kế còn để ngỏ:

- **Binding theo vị trí có đáng tin không.** Mục C.8.2 gán message bị mã hoá vào bước theo vị trí, với độ tin cậy thấp. Nếu Reviewer sửa phần lớn các binding đó, pha này nên tắt theo mặc định. Tỉ lệ xác nhận là số đo quyết định.
- **Ngưỡng 0,8 và 0,5 có đúng chỗ không.** Hai ngưỡng của điểm tin cậy ở mục C.7.5 là giá trị khởi đầu. Số đo hiệu chỉnh cho biết mức "Chắc" có thật sự chắc không.
- **Trọng số của discriminator.** Ma trận nhầm lẫn giữa các biến thể của cùng một case, ví dụ 1a, 1c và 1d, cho biết discriminator nào yếu.

Hình G3-3 vẽ vòng hiệu chỉnh. Cách đọc: vòng này chạy mỗi khi signature, luật tương quan hoặc trọng số được sửa.

**Hình G3-3 – Vòng đo và hiệu chỉnh**

```mermaid
flowchart LR
  L["Bộ trace đã dán nhãn"]
  R["Chạy Correlate, Detect, Bind tự động"]
  M["Tính số đo của Bảng G3-5"]
  Q{"Số đo đạt và không giảm so với lần trước?"}
  OK["Chấp nhận thay đổi"]
  AN["Đọc các trường hợp sai: ma trận nhầm lẫn, danh sách binding sai"]
  FX["Sửa signature, luật hoặc trọng số"]
  OPS["Dữ liệu vận hành: ghi đè của Reviewer"]
  L --> R
  R --> M
  M --> Q
  Q -->|"Có"| OK
  Q -->|"Không"| AN
  AN --> FX
  FX --> R
  OPS -.-> L
```

Theo Hình G3-3, phép đo là một cổng của CI nội dung: một thay đổi của signature không được làm số đo giảm trên bộ đã dán nhãn. Đường đứt nét là nguồn nhãn thứ hai: mỗi lần Reviewer ghi đè một binding, hệ thống có thêm một ví dụ về chỗ nó sai.

Một lưu ý về cách đọc con số. Ở R1, bộ nhãn có vài chục trace. Một tỉ lệ 95 phần trăm trên bốn mươi instance có khoảng bất định rộng. Báo cáo vì vậy luôn ghi số đếm cạnh tỉ lệ, và các mức ở Bảng G3-5 được hiểu là mục tiêu trên bộ hiện có, không phải là lời hứa về mọi trace.

### G.3.4 Kiểm thử nội dung

Năm mươi ba biến thể là nội dung do người viết, và nội dung cũng hỏng được như mã. Mục này gom các phép kiểm của nội dung, đã nêu ở mục D.1.7 và D.6.3, và thêm một phép kiểm nối nội dung với bằng chứng.

Bảng G3-6 nêu các nhóm. Cách đọc: cột "Mức" cho biết phép kiểm chặn việc merge hay chỉ cảnh báo.

**Bảng G3-6 – Kiểm thử của nội dung**

| Nhóm | Kiểm gì | Mức |
|---|---|---|
| Hợp lệ | Bốn lớp của Bảng D1-8: lược đồ, tham chiếu, ngữ nghĩa, tính ổn định của step id. Lớp lược đồ phủ mọi loại file YAML của Bảng Z2-1 | Chặn |
| Tên message | Mọi `msg_type` có trong sổ tên chuẩn của Phụ lục Z.3 | Chặn |
| Catalog | Mọi message được dùng có Spec Entry; mọi key IE có trong Spec Entry đó | Chặn |
| Signature | Signature hợp lệ; mọi biến thể có signature, trừ hai biến thể 7a; discriminator của các biến thể cùng họ không trùng nhau | Chặn |
| Trình bày | Các quy tắc do máy kiểm của Bảng D6-2: số lifeline, số bước, độ dài nhãn | Cảnh báo |
| Vẽ | Mọi màn hình vẽ được; không có nhãn chồng nhau; ảnh chụp cấu trúc SVG không đổi ngoài ý muốn | Chặn. Khi ảnh chụp đổi có chủ ý, người sửa ghi lại ảnh trong cùng thay đổi |
| Truy vết | Mọi bước loại message có `spec_ref`; trạng thái xác nhận trong `verification.yaml` | Cảnh báo ở R1; chặn từ R2 |
| Đối xứng | `counterpart` giữa 4G và 5GS trỏ hai chiều | Chặn |
| Bind thử | Mỗi biến thể được bind tự động với golden trace của chính nó | Chặn, theo ngưỡng bên dưới |
| Catalog sinh tự động | Đầu ra của bốn bộ sinh khớp phép đối chiếu với pycrate, theo mục D.5.6 | Chặn |

Theo Bảng G3-6, dòng "bind thử" là phép kiểm có giá trị nhất, vì nó là chỗ duy nhất nội dung gặp thực tế. Một scenario có thể hợp lệ về lược đồ, đẹp về trình bày, đúng về tham chiếu, mà vẫn sai: thứ tự bước không như mạng thật làm, hoặc `where` của một bước không bao giờ khớp. Bind thử bắt được điều đó. Ngưỡng tôi đề xuất: mọi bước neo phải gắn được; và ít nhất 90 phần trăm số bước quan sát được, trên các giao diện mà trace có, phải ở trạng thái BOUND. Bước neo là bước mà message trong nhãn cũng là message signature đã khớp. Bước tuỳ chọn chỉ được tính khi nhãn nêu một message cho nó. Binding `typed_weak` không đạt, vì `where` của bước sai. Phép kiểm chạy trong `make test-golden` và trong nhóm `binding` của `make accuracy`. Các luật này theo ADR-PSIM-093. Một merge request làm một biến thể rơi dưới ngưỡng thì không merge được, cho tới khi nội dung hoặc golden trace được sửa.

Phép kiểm này cũng chạy theo chiều ngược. Khi một signature hoặc một adapter đổi, mọi biến thể được bind thử lại. Nội dung không đổi mà kết quả bind xấu đi là dấu hiệu của một lỗi ở phía pipeline.

Phần còn lại là việc của người. Lời giải thích có trả lời đúng câu hỏi của người học không, phase có được chia hợp lý không, và bước có đúng với clause của spec không: đó là việc của admin duyệt nội dung ở mục D.6.1. Máy chỉ bảo đảm rằng người review không phải tốn sức vào những gì máy thấy được.

### G.3.5 Kiểm thử giao diện

Mục này nêu cách frontend được kiểm thử, từ hàm vẽ tới hành trình của người dùng, và cách các ngân sách của Bảng E1-4 được giữ.

Bảng G3-7 nêu các nhóm. Cách đọc: cột "Trên dữ liệu nào" quan trọng vì giao diện của Viewer chạy được hoàn toàn trên file tĩnh.

**Bảng G3-7 – Kiểm thử của giao diện**

| Nhóm | Kiểm gì | Trên dữ liệu nào |
|---|---|---|
| Hàm thuần | Layout của renderer; mô hình cây IE; ánh xạ giữa node và byte; phân tích deep link | Dữ liệu nhỏ viết tay |
| Ảnh chụp của renderer | Cấu trúc SVG của cả 80 màn hình, ở hai theme | Scenario Pack thật, đã build |
| Hành trình của Viewer | Home, chọn case, chọn biến thể, màn hình Scenario, popup và ba tab, chế độ so sánh, deep link, chỉ dùng bàn phím | Một static root cố định, có pack mẫu cho cả bốn trạng thái binding |
| Hành trình của Studio | Sáu bước của chương E.5, từ tải trace tới xuất bản, với backend thật | Một golden trace nhỏ |
| Màn hình Live | Phát lại một dòng sự kiện đã ghi; các mức phục vụ; mất kết nối và nối lại | Dòng sự kiện đã ghi |
| Hiệu năng | Thời gian mở popup; mở màn hình 60 bước; cuộn cây 5 000 node; tab Hex của frame 9 000 byte | Pack mẫu có message lớn nhất của bộ golden |
| Kích thước gói | Mã JavaScript của Viewer sau nén dưới 250 KB | Bản build |
| Tiếp cận | Kiểm tự động trên mọi màn hình; danh sách kiểm thủ công với bàn phím và trình đọc màn hình | Như hành trình của Viewer |
| An toàn hiển thị | Giá trị từ trace chứa ký tự của HTML được vẽ như văn bản, ở cây IE, ở chú thích, và trong SVG xuất ra | Pack mẫu có giá trị được chế tạo |

Theo Bảng G3-7, ảnh chụp của renderer so cấu trúc SVG, không so điểm ảnh. Hai trình duyệt vẽ cùng một SVG khác nhau vài điểm ảnh; so điểm ảnh sẽ báo sai liên tục. Cấu trúc SVG, tức các phần tử và toạ độ, là đầu ra xác định của hàm layout, nên so được chính xác. Khi một ảnh chụp đổi, phép thử trượt cho tới khi người sửa ghi lại ảnh; người review thấy hình cũ và hình mới cạnh nhau. Mỗi ảnh là một file SVG tự đứng được, có sẵn kiểu dáng của cả hai theme và theo theme của máy, nên một file đủ cho hai theme.

Ba ghi chú:

- **Đo QR-01.** Thời gian mở popup được đo trong Playwright, từ lúc bấm tới lúc cây IE có dòng đầu tiên, trên bản build của release, với static root phục vụ qua proxy thật. Phép đo lặp nhiều lần trên nhiều message, và báo phân vị 95. Con số đo trong CI là để phát hiện suy giảm; con số nghiệm thu được đo trên mạng nội bộ của Anh.
- **Ngân sách là phép thử.** Mỗi dòng của Bảng E1-4 có một phép thử làm build trượt khi vượt. Một ngân sách chỉ nằm trong tài liệu sẽ bị vượt dần, từng chút một.
- **Tiếp cận.** Công cụ tự động tìm được các lỗi máy thấy: thiếu tên, tương phản thấp, thứ tự tiêu điểm. Nó không thay được việc một người dùng thử diagram bằng bàn phím và bằng trình đọc màn hình. Danh sách kiểm thủ công chạy trước mỗi release có thay đổi giao diện. Công cụ là axe-core. Mọi lỗi của WCAG 2.1 mức AA, ở hai theme, làm phép thử trượt. Công cụ này có trong Bảng B6-4.

Trình duyệt đích là hai phiên bản mới nhất của trình duyệt nền Chromium và của Firefox (PD-13). CI chạy bản đi kèm Playwright của mỗi trình duyệt. Đây là một công cụ nội bộ chạy on-prem; danh sách ngắn giữ chi phí kiểm thử ở mức hợp lý. Anh có thể thêm trình duyệt mà tổ chức dùng.

### G.3.6 Tiêu chí nghiệm thu theo release

Mục cuối nêu điều gì phải đúng để mỗi release được coi là xong. Tiêu chí được viết để kiểm được: mỗi dòng có câu trả lời có hoặc không, hoặc một con số.

Bảng G3-8 nêu tiêu chí. Cách đọc: tiêu chí của một release gồm cả tiêu chí của các release trước; cột "Phụ thuộc" nêu thứ nằm ngoài tay nhóm phát triển.

**Bảng G3-8 – Tiêu chí nghiệm thu theo release**

| Release | Tiêu chí riêng | Phụ thuộc |
|---|---|---|
| R0 | Biến thể 3a của 4G và của 5GS: với mỗi thế hệ, một trace lab đi hết S1 đến S9 và cho một pack; popup hiện ba tab trên pack đó. Phép thử tái lập đạt. Các số đo của Bảng C4-6 đã được lấy trên bản pin, và mục tiêu QR-02 được xác nhận hoặc được đề xuất sửa | Một máy chủ cỡ nhỏ; bản Wireshark được pin |
| R1 | 23 biến thể P1 có nội dung ở trạng thái "Đã duyệt". Mỗi biến thể P1 có báo hiệu với mạng lõi có ít nhất một pack `pseudonymized`, từ trace thật theo Q9, hoặc từ trace lab khi chưa có trace thật. Hai kiểu đầu vào của Q6 được nhận đúng trên bộ golden. QR-01 đạt trên mạng của Anh. Mọi phép thử bất biến của Bảng G3-2 đạt. Gói mang đi mở được trên một máy không có mạng. Báo cáo số đo đầu tiên của Bảng G3-5. Mọi pack đã xuất bản có audit event của lần duyệt, kèm `self_approved`. Bản production có sao lưu hằng ngày theo mức tối thiểu của mục G.2.4, và một lần phục hồi thử đã đạt trước khi nhận trace thật đầu tiên | Trace thật theo Q9; lab của Phụ lục Z.4; đích sao lưu của OW-07 |
| R2 | 53 biến thể có nội dung "Đã duyệt". 51 biến thể có signature, và có golden trace ở mức nguồn trace cho phép. Giải mã NAS có key đạt ba phép thử của mục G.3.2. SBI có TLS đọc được với key log. Studio đi hết sáu bước. Các kết cục lỗi theo X-9 có failure signature và có pack ở nơi có trace. Sai lệch giả bằng 0 trên bộ đã dán nhãn. Các nhóm tự động của Bảng E7-10 đạt; phép đo với model thật đã làm và có báo cáo. Ma trận quyền được kiểm; một lần phục hồi thử đã làm. Các mức của Bảng G3-5 được Anh duyệt | Trace cho các chỗ trống của lab: X2 handover, handover của 5GS, RRC_INACTIVE, hai MME hoặc hai AMF. AI client mà Anh chọn |
| R3 | Phiên live trên lab: 95 phần trăm message hiện trong mục tiêu của Bảng C10-4, đo được. Bốn điều cần đo của mục C.10.5 đã đo. Extension Pack của N26 và của NSA option 3x đạt tiêu chí hoàn thành ở mục F.1.4 | Lab có cả EPC và 5GC; hoặc trace thật |
| R4 | Extension Pack của roaming, slicing và non-3GPP access đạt tiêu chí ở mục F.1.4. IKEv2 và ESP giải mã được với key đã khai | Trace của các miền đó; key của IPsec |
| R5 | Extension Pack của IMS, VoNR và charging đạt tiêu chí ở mục F.1.4 | Trace có SIP và giao diện charging |

Theo Bảng G3-8, cột "Phụ thuộc" là rủi ro lớn nhất của việc nghiệm thu, nhất là ở R2. Phụ lục Z.4 đã nêu bốn nhóm biến thể mà công cụ lab mã nguồn mở khó tạo ra. Anh đã chốt ở Q9 rằng trace 5G SA thật có sẵn, và trace lab là phương án dự phòng. Tiêu chí của R2 vì vậy được viết là "ở mức nguồn trace cho phép". Một biến thể có nội dung đã duyệt, có signature, nhưng chưa có trace, vẫn là một biến thể dùng được: mọi mũi tên của nó được vẽ trung tính, theo Bảng E3-4. Danh sách các biến thể như vậy là một phần của báo cáo nghiệm thu, không phải là một lỗi bị che.

**Thế nào là một biến thể "xong".** Bốn điều kiện: nội dung ở trạng thái "Đã duyệt", theo mục D.6.1; có signature qua được phép đo; qua phép bind thử trên ít nhất một golden trace; và có ít nhất một pack đã xuất bản. Một biến thể đạt ba điều kiện đầu được gọi là "xong, chờ trace".

**Báo cáo nghiệm thu.** Mỗi release kết thúc bằng một báo cáo ngắn: bảng tiêu chí với kết quả; bảng số đo của Bảng G3-5 kèm số đếm; danh sách biến thể theo bốn điều kiện trên; các khác biệt mềm còn mở; và các điểm mở mới. Anh duyệt release dựa trên báo cáo đó. Theo kỷ luật propose-then-lock, bản thân các tiêu chí ở Bảng G3-8 cũng là đề xuất cho tới khi Anh duyệt chúng; tôi đề xuất duyệt tiêu chí của một release trước khi release đó bắt đầu, không phải khi nó kết thúc.

Tóm lại, chiến lược kiểm thử có hai trụ. Trụ thứ nhất là kiểm thử phần mềm theo tầng, với adapter chạy trên công cụ thật và một nhóm bất biến được quét vét cạn. Trụ thứ hai là đo độ chính xác trên trace đã dán nhãn, với hai lỗi không được phép xảy ra: gộp sai thuê bao, và báo sai lệch giả. Golden trace nối hai trụ đó, và phép bind thử nối nội dung với bằng chứng. Tiêu chí nghiệm thu của từng release kiểm được, và nói rõ chỗ nào phụ thuộc vào trace mà nhóm phát triển không tự tạo ra được. Band F tiếp theo, theo thứ tự tạo, mô tả các miền mở rộng mà R3 đến R5 mang tới.
