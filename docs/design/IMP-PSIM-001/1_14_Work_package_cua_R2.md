# Kế hoạch implement PSIM — Work package của R2

## Document Control

| Field | Value |
|---|---|
| Document ID | IMP-PSIM-001 |
| Document Class | Plan |
| Title | Kế hoạch implement cho 4G EPS and 5GS Procedures Visualizer — Work package của R2 |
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
| Part | 14 of 16 *(đề xuất; mười bốn file đã duyệt giữ bản 1.13 cho tới khi phần này được duyệt)* |
| Sections In This Part | §14.1 đến §14.4 |
| Depends On | 1_10, 1_11 |
| Creation Order | 14 of 16 |
| Parent Document | SAD-PSIM-001 |
| Parent Version | 1.30 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 1.14 | 2027-01-02 | Author Agent (Claude) | Bản nháp đầu của part này: work package của R2 | R1-25b | — |

---

## 14. Work package của R2

> **Trạng thái: đề xuất, chưa chốt.** Merge pull request chỉ đưa bản nháp vào repo. Bảng có hiệu lực khi Owner nói rõ là duyệt. R2 chưa mở, và chưa có dòng mã nào của R2 được viết.

Mục này tách mười lăm step của R2 trong PLAN-PSIM-001 thành các phần việc đủ nhỏ cho một phiên Claude Code. Nó cho Owner biết R2 gồm những việc gì, việc nào chờ việc nào, và lệnh nào cho biết một việc đã xong. Người đọc có ít thời gian chỉ cần Mục 14.1 và Mục 14.4.

### 14.1 Tóm tắt

Mục này nêu kết quả và các điều cần quyết, để người đọc không phải đi qua tám bảng chi tiết.

- R2 có **77 work package**. Claude Code làm một mình 50 việc. Owner duyệt, xác nhận hoặc dán nhãn ở 22 việc, và làm cùng Claude Code ở 4 việc. Trace Custodian làm 1 việc.
- Chuỗi dài nhất có **12 work package** nối tiếp nhau. Thêm phiên chạy song song không rút ngắn chuỗi này.
- Adapter của X2AP và XnAP, trước đây là R1-08f, nay là **R2-10a**. Nội dung của tám biến thể cần nó: `6b`, `8b` của hai thế hệ, và bốn biến thể RRC_INACTIVE.
- Phần của Owner nặng nhất ở nội dung: 30 biến thể P2 và P3 cần được duyệt, chia thành chín đợt nhỏ.
- Rủi ro lớn nhất là trace. Mới một trong 30 biến thể có sẵn công thức lab. Tám biến thể cần X2, Xn hoặc RRC_INACTIVE, và công cụ lab khó tạo ra chúng.

Tóm lại, phần lớn việc nằm ở phía Claude Code, nhưng nhịp của R2 do việc duyệt nội dung và việc có trace quyết định. Mục kế nêu cách lập bảng, để Owner biết nên tin con số nào.

### 14.2 Cách lập bảng

Mục này nêu nguồn, luật tách và cỡ của một work package. Có bốn nguồn: Mục 7 của PLAN-PSIM-001 cho phạm vi; SAD bản 1.30 cho thiết kế; `STATUS.md` cho số thật của R1; và TST-PSIM-009 bản 0.1 cho những việc R1 để lại. Bản TST đó là bản nháp, Owner chưa duyệt.

Bốn luật tách của R1 được giữ nguyên:

1. Một work package vừa một phiên, và cho ra một pull request chính.
2. Mỗi dòng có một phép kiểm chạy được. Khi việc có phần của con người, dòng nêu thêm việc của Owner.
3. Phần có rủi ro kỹ thuật đứng trước phần dựa vào nó.
4. Mã giữ số của step và thêm một chữ cái. Vì vậy mỗi mã truy được về plan.

Bảng 50 so R1 với R2 để kiểm cỡ. Cách đọc: cột R1 là số đếm từ `STATUS.md` và GitHub ngày 2027-01-02; cột R2 là đề xuất; "tháng công" là số của WBS, giả định một nhóm người làm.

**Bảng 50 – Cỡ của work package: R1 đã làm và R2 đề xuất**

| Đại lượng | R1 | R2 |
|---|---|---|
| Số work package | 101, trong đó 94 đã xong | 77 |
| Tháng công theo WBS | 37,1 | 25,6 |
| Tháng công cho mỗi work package | 0,37 | 0,33 |
| Pull request cho mỗi work package | 123 cho 94, tức khoảng 1,3 | Mục tiêu dưới 1,5 |
| Thời gian từ mở tới merge, trung vị | 89 phút; lâu nhất 18 giờ | Chưa biết |

Theo Bảng 50, một work package của R2 có cỡ gần bằng R1, nên kinh nghiệm của R1 dùng lại được. Bảng này không đưa ra ngày xong. Lý do: ba việc quyết định lịch là trace, AI client và giờ duyệt của Owner, và cả ba chưa có số.

Ba luật về cách làm của Mục 13.2 cũng giữ nguyên: mỗi pull request tối đa khoảng 3.000 dòng viết tay, bản vá SAD gom theo nhóm việc, và `STATUS.md` ghi giờ thật.

Tóm lại, cỡ được kiểm bằng số đếm thật, còn lịch thì chưa có cơ sở. Mục kế cho thấy các nhóm việc nối với nhau ra sao.

### 14.3 Bức tranh chung

Mục này xếp 77 work package thành tám nhóm, rồi kiểm rằng mọi tiêu chí của R2 và mọi việc R1 để lại đều có chủ. Bảng 51 liệt kê các nhóm. Cách đọc: cột "Kết quả" là điều nhìn thấy được khi cả nhóm xong.

**Bảng 51 – Tám nhóm work package của R2**

| Nhóm | Step | Số việc | Kết quả | Bảng |
|---|---|---|---|---|
| Khởi động và trace | R2-01 | 9 | Có trace lab và trace lỗi để thử, hoặc có lý do rõ khi thiếu | Bảng 57 |
| Key và giải mã | R2-02, R2-03 | 11 | NAS mã hoá đọc được, và key được giữ an toàn | Bảng 58 |
| Kết cục và sai lệch | R2-04, R2-05 | 10 | Một lần chạy lỗi có tên lỗi, chỗ dừng và danh sách sai lệch | Bảng 59 |
| MCP cho AI client | R2-06 | 5 | Một AI client đọc được bằng chứng, và chỉ ghi được bản nháp | Bảng 60 |
| Review và Studio | R2-07, R2-08 | 10 | Người chuẩn bị sửa được binding và đi hết sáu bước bằng giao diện | Bảng 61 |
| Nội dung, nhãn và RRC_INACTIVE | R2-09, R2-10, R2-11 | 16 | Đủ 53 biến thể có nội dung đã duyệt | Bảng 62 |
| Mở rộng và vận hành | R2-12, R2-13 | 7 | Một pack mới không cần sửa lõi; hệ thống có số đo và cảnh báo | Bảng 63 |
| Kiểm và phát hành | R2-14, R2-15 | 9 | Bản 1.0.0 chạy ở production và được nghiệm thu | Bảng 64 |

Theo Bảng 51, nhóm nội dung là nhóm lớn nhất, và là nhóm cần Owner nhiều nhất. Nhóm MCP là nhóm nhỏ nhất, nhưng nó nằm trên chuỗi dài nhất ở Mục 14.4.

Hình 18 vẽ các nhóm của Bảng 51. Cách đọc: mũi tên đi từ nhóm phải có trước tới nhóm dùng nó; hình thoi là quyết định của Owner. Mũi tên chỉ nêu hướng chính; phụ thuộc đúng nằm ở cột "Chờ" của từng bảng.

**Hình 18 – Tám nhóm việc của R2 và hướng phụ thuộc chính**

```mermaid
flowchart TD
    G1{"Cổng G1, Owner cho bắt đầu R2?"}
    A["Khởi động và trace"]
    B["Key và giải mã"]
    C["Kết cục và sai lệch"]
    D["MCP cho AI client"]
    E["Review và Studio"]
    F["Nội dung, nhãn, RRC_INACTIVE"]
    X["Mở rộng và vận hành"]
    H["Kiểm và phát hành"]
    G1 -->|"Có"| A
    A --> B
    A --> C
    A --> X
    X --> F
    A --> F
    C --> D
    B --> E
    C --> E
    D --> E
    E --> H
    F --> H
    X --> H
```

Theo Hình 18, nhóm "Review và Studio" nhận đầu vào từ ba nhóm khác, nên nó là chỗ dễ bị chờ nhất. Nhóm nội dung chỉ cần một việc của nhóm mở rộng, là R2-12a, rồi đi riêng tới cuối.

Bảng 52 nối tiêu chí nghiệm thu R2 với work package. Cách đọc: mỗi dòng là một tiêu chí của Bảng G3-8 trong SAD; cột phải là việc đưa ra bằng chứng.

**Bảng 52 – Tiêu chí của R2 và việc đưa ra bằng chứng**

| Tiêu chí | Work package |
|---|---|
| 53 biến thể có nội dung "Đã duyệt" | R2-10d đến R2-10l |
| 51 biến thể có signature, và có golden ở mức nguồn trace cho phép | R2-10d đến R2-10l, R2-11a, R2-11b, R2-11c |
| Giải mã NAS có key đạt ba phép thử của G.3.2 | R2-03b, R2-03c, R2-03d |
| SBI có TLS đọc được với key log | R2-03f |
| Studio đi hết sáu bước | R2-08e, R2-14c |
| Kết cục lỗi có failure signature, và có pack ở nơi có trace | R2-04b, R2-04c, R2-04d |
| Sai lệch giả bằng 0 trên bộ đã dán nhãn | R2-05e, R2-14a |
| Nhóm tự động của Bảng E7-10 đạt; đo với model thật có báo cáo | R2-06d, R2-06e |
| Ma trận quyền được kiểm | R2-14b |
| Một lần phục hồi thử đã làm | R2-15c |
| Các mức của Bảng G3-5 được Owner duyệt | R2-14a, R2-15b |

Theo Bảng 52, mọi tiêu chí đều có ít nhất một việc đứng sau. Ba tiêu chí cần Owner làm cùng: duyệt nội dung, đo với model thật, và phục hồi thử.

Bảng 53 làm cùng việc đó cho những điểm R1 để lại. Cách đọc: cột "Nguồn" cho biết điểm này được ghi ở đâu.

**Bảng 53 – Việc R1 để lại và chỗ nhận ở R2**

| Việc để lại | Nguồn | Nhận ở |
|---|---|---|
| Adapter của X2AP và XnAP | R1-08f; Owner quyết ngày 2027-01-01 | R2-10a |
| Lớp sai lệch trên diagram | W-5 ở Bảng 39 | R2-05d |
| Ba trace bị nhận sai kiểu | TST-PSIM-009 bản 0.1 | R2-01b |
| Outcome `late` chưa có; 50 trên 55 outcome đúng | TST-PSIM-009 bản 0.1 | R2-04a |
| SAD G.3.6 và Bảng G3-4 khác với cách làm | TST-PSIM-009 bản 0.1 | R2-01c |
| Trace của `4g/11a`, cần hai MME | R1-02e | R2-01f |
| Bí mật của bí danh còn ở file riêng | W-6 ở Bảng 39; ADR-PSIM-054 | R2-02b |
| Ba cách khi thiếu Security Mode Command | ADR-PSIM-025, điểm N-6 | R2-03e |
| Kết nối TLS không đọc được chưa thành CIPHERED | ADR-PSIM-035 | R2-03f |
| Năm timeout chưa có trong file signature | SAD, Bảng Z3-11 | R2-04b, R2-04c |
| Dấu và vùng RNA của RRC_INACTIVE ở Home | ADR-PSIM-092 | R2-09a |
| Hai dòng bất biến của MCP | R1-22a | R2-06d |

Theo Bảng 53, ba dòng dựa vào bản nháp của báo cáo R1. Nếu Owner đổi báo cáo đó thì ba dòng này đổi theo. Các việc của R1 chưa xong, ví dụ máy production và trace thật, vẫn là việc của R1 và không có ở đây.

Tóm lại, tám nhóm phủ hết tiêu chí và hết việc để lại. Mục kế xếp chúng thành một thứ tự làm.

### 14.4 Thứ tự, chỗ khác plan, và quyết định

Mục này xếp 77 việc thành một thứ tự làm, rồi nêu những điều Owner cần quyết. Chi tiết của từng mã nằm ở tám bảng, từ Mục 14.5.

#### Thứ tự làm

Bảng 54 xếp work package thành 12 đợt. Cách đọc: một việc nằm ở đợt sớm nhất mà mọi việc nó chờ cho phép. Bảng được tính từ cột "Chờ" bằng một script, và script cũng xác nhận rằng không có vòng phụ thuộc. Trong ô, mã sau mã đầu được viết tắt. Đợt không tính thời gian chờ Owner quyết hay chờ đầu vào từ bên ngoài.

**Bảng 54 – Mười hai đợt làm việc của R2**

| Đợt | Trọng tâm | Số việc | Work package |
|---|---|---|---|
| 1 | Khởi động | 1 | R2-01a |
| 2 | Mở mọi nhóm cùng lúc | 18 | R2-01b, 01c, 01d, 01e, 01f, 01g, 01h, 02a, 02d, 03a, 04a, 06a, 07a, 07c, 10a, 10c, 12a, 13a |
| 3 | Chuỗi key, failure signature, nội dung đầu | 14 | R2-02b, 03b, 03c, 04b, 04c, 05a, 06b, 07b, 07d, 07e, 10b, 10d, 12b, 13b |
| 4 | S3 có key, sai lệch, nội dung tiếp | 11 | R2-02c, 03d, 03f, 04d, 04e, 05b, 08d, 10e, 10g, 10h, 10j |
| 5 | Nhóm RRC_INACTIVE, so hai instance | 11 | R2-01i, 03e, 03g, 05c, 05d, 05e, 10f, 10k, 10l, 12c, 13c |
| 6 | Studio có key, tool MCP còn lại, nhãn P2 | 7 | R2-06c, 08a, 08b, 09a, 10i, 11a, 12d |
| 7 | Nhãn P3, hộp chờ bản nháp | 4 | R2-06d, 08c, 11b, 15d |
| 8 | Studio trọn đường, golden mới | 3 | R2-06e, 08e, 11c |
| 9 | Đo lại toàn bộ | 4 | R2-14a, 14b, 14c, 14d |
| 10 | Gói 1.0.0-rc.1 | 1 | R2-15a |
| 11 | Báo cáo nghiệm thu | 1 | R2-15b |
| 12 | Production, chuẩn bị R3 | 2 | R2-15c, 15e |

Theo Bảng 54, 43 trong 77 việc nằm ở đợt 2, 3 và 4. R2 vì vậy mở rộng rất nhanh sau việc đầu tiên, rồi hẹp dần từ đợt 6. Hình 19 vẽ một chuỗi dài nhất. Cách đọc: mỗi khối chờ khối trước; trễ một khối là trễ cả R2.

**Hình 19 – Chuỗi dài nhất của R2, mười hai work package**

```mermaid
flowchart TD
    N0["R2-01a khởi động R2"]
    N1["R2-04a ngôn ngữ failure signature"]
    N2["R2-05a deviation engine, lượt 1 đến 3"]
    N3["R2-05b deviation engine, lượt 4 đến 6"]
    N4["R2-05c so hai instance"]
    N5["R2-06c tool MCP về sai lệch và bản nháp"]
    N6["R2-08c Studio, chú thích và hộp chờ"]
    N7["R2-08e Studio trọn sáu bước"]
    N8["R2-14b ma trận quyền"]
    N9["R2-15a gói 1.0.0-rc.1"]
    N10["R2-15b báo cáo nghiệm thu"]
    N11["R2-15c nâng cấp production"]
    N0 --> N1 --> N2 --> N3 --> N4 --> N5 --> N6 --> N7 --> N8 --> N9 --> N10 --> N11
```

Theo Hình 19, chuỗi đi từ kết cục lỗi qua sai lệch và MCP, rồi mới tới Studio. Vì vậy nhóm "Kết cục và sai lệch" nên được làm trước các việc khác trong cùng đợt. Khi một đợt có nhiều việc hơn số phiên, thứ tự ưu tiên là: việc trên chuỗi này, rồi R2-12a và R2-10d, rồi các việc còn lại.

#### Chỗ khác plan

Khi tách, có chín chỗ mà plan để ngỏ hoặc xếp chưa hợp. Bảng 55 nêu từng chỗ và cách làm đề xuất. Cách đọc: khi được duyệt, Mục 14 thay cho Mục 7 của PLAN-PSIM-001 ở các chỗ này.

**Bảng 55 – Chín chỗ khác plan, đề xuất**

| Mã | Chỗ khác | Đề xuất | Lý do |
|---|---|---|---|
| Y-1 | Plan giao R2-01 cho người | Claude Code bắt trace lab, Owner xác nhận phiếu; chỉ R2-01i là của Trace Custodian | Cách này đã chạy được ở R1 |
| Y-2 | R2-01 đứng trước Key Store | Key thật chỉ nhập sau R2-02c | Key thật cần chỗ giữ an toàn và có sao lưu trước |
| Y-3 | Adapter X2AP và XnAP không thuộc step nào của R2 | Đặt ở R2-10a, làm ngay đợt 2 | `6b`, `8b` và nhóm RRC_INACTIVE cần nó |
| Y-4 | MCP bắt đầu sau deviation engine | R2-06a và R2-06b làm sớm; chỉ R2-06c chờ | Tám trong mười một tool không dùng Deviation Report |
| Y-5 | Tổng quát hoá lõi ở cuối R2; PD-14 và PD-15 ở giữa R2 | Làm R2-12a ở đợt 2, nên cần PD-14 và PD-15 ngay đầu R2 | Việc này đổi lược đồ; làm sau thì có thể phải sửa 30 biến thể mới |
| Y-6 | RRC_INACTIVE ở giao diện đứng sau Studio, và không chờ nội dung | R2-09a chờ nội dung ở R2-10l, không chờ Studio | Bốn biến thể này là thứ giao diện cần hiển thị |
| Y-7 | Truy vết clause chuyển sang chặn, nhưng không ghi lúc nào | R2-10c, trước đợt nội dung đầu | 30 biến thể mới được kiểm chặt từ đầu |
| Y-8 | Trace thật nằm trong R2-01, và mọi việc sau chờ R2-01 | Không việc nào chờ R2-01i; R2 được nghiệm thu trên trace lab | Vấn đề pháp lý hoặc nguồn trace không chặn cả R2, như R1-24 |
| Y-9 | Plan không có việc thử với người chưa biết PSIM | R2-14c, một người, một trace lab | Phép thử tự động không cho biết giao diện có dễ hiểu không |

Theo Bảng 55, tám chỗ đầu chỉ đổi thứ tự, người làm, hoặc chỗ đặt việc. Y-9 thêm một việc nhỏ. Chỗ ảnh hưởng nhiều nhất là Y-5, vì nó kéo hai quyết định từ giữa R2 về đầu R2.

#### Điều cần Owner quyết

Bảng 56 liệt kê quyết định và đầu vào còn mở. Cách đọc: cột "Đề xuất" chưa phải câu trả lời; cột "Cần trước" là việc đầu tiên bị chặn khi chưa có câu trả lời.

**Bảng 56 – Quyết định và đầu vào mà R2 cần**

| Câu hỏi | Đề xuất | Cần trước |
|---|---|---|
| 77 work package, thứ tự ở Bảng 54, và chín chỗ ở Bảng 55 | Duyệt | R2-01a |
| Đóng cổng G1 và cho bắt đầu R2 | Sau khi báo cáo R1 được duyệt | R2-01a |
| PD-14, PD-15: tám việc tổng quát hoá, và trường `extends` | Làm ở R2, như Bảng F1-4 | R2-12a, đợt 2 |
| PD-07: nơi neo audit log | Hệ thống thu log của tổ chức nếu có; nếu không thì biên bản sao lưu | R2-02d, đợt 2 |
| EXC-013: dùng máy cloud để phát triển, hết hạn ở cổng G1 | Gia hạn tới cổng G2, giữ nguyên các luật về trace và key | R2-01a |
| Bản pin của Wireshark cho R2 | Giữ 4.6.11; xét lại ở cổng G2 | R2-01a |
| PD-09: byte gốc qua MCP | Có tham số, tắt theo mặc định | R2-06b, đợt 3 |
| PD-05: kết cục lỗi có màn hình riêng hay là pack khác | Pack khác của cùng biến thể | R2-04d, đợt 4 |
| OW-09: người giữ khoá dự phòng của Key Store | Owner chỉ định | R2-02c, đợt 4 |
| PD-10: giới hạn của tool và ngưỡng sai lệch | Dùng giá trị khởi đầu của SAD, chỉnh sau số đo của R2-05e | Sau R2-05e |
| OW-10: AI client, và có model cục bộ hay không | Owner chọn | R2-06e, đợt 8 |
| PD-11, phần của R2: các mức độ chính xác | Bảng G3-5 | R2-14a, đợt 9 |
| OW-05, OW-06: key và trace thật, trace cho chỗ trống của lab | Owner cung cấp trên `prod`; không chặn R2 | R2-01i |
| PD-16: story của bảy pack | 27 case và 41 biến thể, như band F | R2-15d |

Theo Bảng 56, sáu dòng đầu cần câu trả lời trước hoặc ngay khi R2 mở. Các dòng sau đến dần theo đợt, nên không cần trả lời cùng lúc.

#### Kết luận

Tóm lại, R2 là 77 việc nhỏ, mỗi việc có một phép kiểm, và xếp được thành 12 đợt không có vòng. Rủi ro kỹ thuật lớn nhất là giải mã NAS, ở R2-03a đến R2-03e. Rủi ro phạm vi lớn nhất là tám biến thể có thể không bắt được trace; khi đó chúng mang trạng thái "xong, chờ trace", như SAD cho phép. Khi Owner duyệt bảng và cho phép bắt đầu, việc đầu tiên là R2-01a.

---

*Hết phần này. Nội dung là bản nháp, chờ Owner duyệt.*

---

*Hết part 14 of 16.*
