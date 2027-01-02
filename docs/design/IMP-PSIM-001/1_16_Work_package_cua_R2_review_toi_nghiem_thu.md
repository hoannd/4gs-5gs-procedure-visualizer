# Kế hoạch implement PSIM — Work package của R2, từ review tới nghiệm thu

## Document Control

| Field | Value |
|---|---|
| Document ID | IMP-PSIM-001 |
| Document Class | Plan |
| Title | Kế hoạch implement cho 4G EPS and 5GS Procedures Visualizer — Work package của R2, từ review tới nghiệm thu |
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
| Part | 16 of 16 *(đề xuất; mười bốn file đã duyệt giữ bản 1.13 cho tới khi phần này được duyệt)* |
| Sections In This Part | §14.9 đến §14.12 |
| Depends On | 1_14, 1_15 |
| Creation Order | 16 of 16 |
| Parent Document | SAD-PSIM-001 |
| Parent Version | 1.30 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 1.14 | 2027-01-02 | Author Agent (Claude) | Bản nháp đầu của part này: work package của R2 | R1-25b | — |

---

## 14. Work package của R2: từ review tới nghiệm thu

> **Trạng thái: đề xuất, chưa chốt.** Merge pull request chỉ đưa bản nháp vào repo. Bảng có hiệu lực khi Owner nói rõ là duyệt. R2 chưa mở, và chưa có dòng mã nào của R2 được viết.

File này có bốn bảng cuối của Mục 14: review và Studio, nội dung, phần mở rộng và vận hành, rồi kiểm và phát hành. Cách đọc các cột nằm ở đầu file `1_15_Work_package_cua_R2_trace_toi_MCP.md`.

### 14.9 Review và Studio

Nhóm này cho người chuẩn bị sửa điều máy làm chưa đúng. Các use case của R2-07 có trước, rồi màn hình của R2-08 dùng chúng. Bảng 61 có mười việc.

**Bảng 61 – Work package của review và Studio**

| Mã | Người | Nội dung | Mục SAD | Phép kiểm chạy được | Chờ |
|---|---|---|---|---|---|
| R2-07a | C | Năm thao tác ghi đè binding qua REST và CLI; chạy lại phần chưa ghi đè; hoàn tác | C.8.4 | `make test-database`: mỗi thao tác giữ nguyên ghi đè cũ khi S7 chạy lại; hoàn tác trả về đúng tập binding trước đó; mỗi thao tác có audit event | R2-01a |
| R2-07b | C | Nối và tách UE bằng tay; API đọc mọi message của trace, kể cả message chưa bind | C.8.7, B.7.3 | `make test-database`: nối hai UE rồi tách thì về như cũ; `make e2e` đọc được một message không thuộc bước nào | R2-07a |
| R2-07c | C | File chú thích `annotations.md`, trạng thái nháp và chấp nhận, kiểm riêng tư trước khi lưu | C.8.4, C.9.4 | `make test-component`: chú thích có định danh thật bị từ chối; chỉ chú thích đã chấp nhận vào pack | R2-01a |
| R2-07d | C | Bind lại khi nội dung, key, hoặc bản pin đổi: kế thừa theo Bảng C8-7, đối chiếu message giữa hai manifest, danh sách pack cần xem lại | C.8.7 | `make test-database`: mỗi dòng của Bảng C8-7 có một phép thử, và phần còn đúng được giữ | R2-07a |
| R2-07e | C | API của dòng thời gian audit cho một pack, và trang audit cho Admin | E.5.6, G.1.4 | `make e2e`: Admin đọc được đủ sự kiện của một pack theo thứ tự; vai khác nhận 403 | R2-07a |
| R2-08a | C | Studio, màn hình Key: nhập ba mức key và key log, nút "thử key", key đề xuất, cảnh báo khi dùng key loại `sim` cho trace thật | E.5.2 | `make e2e-studio`: key sai thì báo số message không qua MAC; key đúng thì giải mã lại; ô nhập không hiện lại giá trị key | R2-03d, R2-03g |
| R2-08b | C | Studio, binding editor: năm thao tác, nối và tách UE, lớp sai lệch cập nhật sau mỗi thao tác | E.5.4 | `make e2e-studio`: gán tay một message thì dòng "bước thiếu" biến mất; hoàn tác thì dòng đó trở lại | R2-07b, R2-05d |
| R2-08c | C | Studio, chú thích và hộp chờ bản nháp do AI đề xuất | E.5.5, E.7.5 | `make e2e-studio`: một bản nháp từ `psim mcp` chỉ vào pack sau khi có người chấp nhận, và ghi cả hai tên | R2-07c, R2-06c |
| R2-08d | C | Trang của Admin: audit, trạng thái hệ thống, cấp và thu hồi token MCP | E.5.6, G.2.5 | `make e2e-studio`: thu hồi token thì phiên MCP kế tiếp bị từ chối; vai khác không mở được trang | R2-07e, R2-06a, R2-13a |
| R2-08e | C | Studio trọn sáu bước với trace mã hoá, gồm bind lại sau khi thêm key; kiểm tiếp cận | E.5, G.3.5 | `make e2e-studio`: `long/4g/nas-ciphered` đi từ tải lên, nhập key, ghi đè, duyệt tới xuất bản; axe không báo lỗi nặng | R2-08a, R2-08b, R2-08c, R2-07d |

Theo Bảng 61, mỗi thao tác có CLI và REST trước khi có giao diện, đúng luật kiến trúc của repo. R2-08e là chỗ gặp nhau của key, ghi đè, chú thích và bind lại, nên lỗi ở bất kỳ phần nào cũng hiện ra ở đó.

### 14.10 Nội dung, nhãn và RRC_INACTIVE

Nhóm này cần Owner nhiều nhất. Nội dung P2 và P3 phần lớn là "thay đổi so với" một biến thể P1 đã có, nên được chia theo họ hàng của chúng. Bảng 62 có mười sáu việc; chín đợt từ R2-10d đến R2-10l có đủ 30 biến thể.

**Bảng 62 – Work package của nội dung, nhãn và RRC_INACTIVE**

| Mã | Người | Nội dung | Mục SAD | Phép kiểm chạy được | Chờ |
|---|---|---|---|---|---|
| R2-10a | C | **Adapter của X2AP và XnAP.** Việc này là R1-08f, Owner cho lùi sang R2 ngày 2027-01-01 | C.5.2, C.5.3 | `make field-check ARGS="x2ap"` và `ARGS="xnap"` đạt; phép thử trên frame tổng hợp đạt ở `make test-component` | R2-01a |
| R2-10b | C | Tương quan UE qua X2 và Xn: định danh của hai giao diện, vai eNB và gNB nguồn, End Marker; ba họ `handover-x2`, `handover-xn`, `resume` | C.6, Z.3 | `make test-component`: trên frame tổng hợp, một UE đi qua X2 hoặc Xn vẫn là một UE Context. Trace của R2-01g, nếu có, cũng đạt | R2-10a |
| R2-10c | C | Phép kiểm truy vết chuyển từ cảnh báo sang chặn; đối chiếu clause của `5g/7b` | D.6.4, G.3.4 | `make content-build` trượt khi một bước thiếu clause hoặc phiên bản; 23 biến thể P1 vẫn đạt | R2-01a |
| R2-10d | C, O duyệt | Bốn biến thể đầu, để đo lại công: `4g/3b`, `5g/3b`, `4g/4b`, `5g/4b` | D.3.4, D.3.5, D.4.4, D.4.5 | `make content-build` không lỗi; bốn dòng "Đã duyệt" ở `COVERAGE.md`; `planned` của story không còn bốn mã này; giờ soạn và giờ duyệt ghi vào `STATUS.md` | R2-10c, R2-12a |
| R2-10e | C, O duyệt | `2b`, `2c` cho hai thế hệ | D.3.3, D.4.3 | Ba phép kiểm đầu của R2-10d | R2-10d |
| R2-10f | C, O duyệt | `2d`, `10b` cho hai thế hệ. `10b` có cùng điều kiện với `2c`, nên hai biến thể luôn hoà điểm | D.3.3, D.3.11, D.4.3, D.4.11 | Như R2-10e; `make accuracy` ghi cặp hoà điểm ở `alternatives`, không tính là sai biến thể | R2-10e |
| R2-10g | C, O duyệt | `1c`, `1d` cho hai thế hệ | D.3.2, D.4.2 | Như R2-10e | R2-10d |
| R2-10h | C, O duyệt | `5b`, `11b` cho hai thế hệ | D.3.6, D.3.12, D.4.6, D.4.12 | Như R2-10e | R2-10d |
| R2-10i | C, O duyệt | `10c` cho hai thế hệ, có signature ghép giữa giải phóng và detach ngầm | D.3.11, D.4.11, Z.3 | Như R2-10e; `make test-unit`: signature ghép nhận được hai phần cách nhau ba giờ | R2-10f |
| R2-10j | C, O duyệt | `6b` cho hai thế hệ: handover qua X2 và qua Xn | D.3.7, D.4.7 | Như R2-10e | R2-10d, R2-10b |
| R2-10k | C, O duyệt | `8b` cho hai thế hệ, dùng lại luồng của `6b` | D.3.9, D.4.9 | Như R2-10e; các bước dùng lại trỏ về `6b` bằng `same_as` | R2-10j |
| R2-10l | C, O duyệt | Nhóm RRC_INACTIVE: `5g/3c`, `5g/4c`, `5g/4d`, `5g/7b` | D.4.4, D.4.5, D.4.8 | Như R2-10e; sau việc này `COVERAGE.md` có đủ 53 dòng "Đã duyệt" khi các đợt khác cũng xong | R2-10j |
| R2-09a | C | RRC_INACTIVE ở Home: dấu ở hotspot, vùng RNA gồm gNB-1 và gNB-2, nút xem nhánh, câu báo khi đổi sang 4G | D.2.5, E.2 | `make e2e-viewer`: từ Home mở được bốn biến thể của nhánh; đổi sang 4G thì có câu báo; trạng thái trên diagram là RRC_INACTIVE | R2-10l |
| R2-11a | C, O dán nhãn | Nhãn của mười sáu biến thể P2, cho các trace đang có; ít nhất ba trace dán nhãn mù | G.3.3 | `make accuracy` nhận mọi file nhãn; mỗi biến thể P2 có nhãn hoặc có dòng "chờ trace" | R2-01d, R2-01e, R2-01g, R2-10f, R2-10k |
| R2-11b | C, O dán nhãn | Nhãn của mười bốn biến thể P3, cho các trace đang có | G.3.3 | Như R2-11a, với P3 | R2-01f, R2-01g, R2-10g, R2-10h, R2-10i, R2-10l |
| R2-11c | C, O duyệt | Kết quả mong đợi của mọi golden mới, gồm trace lỗi, trên nhánh golden riêng | G.3.2 | `make test-golden` đạt sáu mức cho mọi trace; pull request chỉ chạm `expected/` | R2-11a, R2-11b, R2-04e, R2-03e |

Theo Bảng 62, R2-10a là việc X2AP và XnAP mà Owner đã lùi từ R1. Nó đứng đầu nhóm, vì `6b`, `8b` và nhóm RRC_INACTIVE chỉ quan sát được đầy đủ khi PSIM đọc được hai giao thức này. R2-10a thử bằng frame tổng hợp, nên không phải chờ trace.

Hình 21 vẽ thứ tự của các đợt nội dung. Cách đọc: mỗi ô là một work package với các biến thể của nó; số trong ngoặc là số biến thể.

**Hình 21 – Thứ tự chín đợt nội dung của R2**

```mermaid
flowchart TD
    A["R2-10a adapter X2AP và XnAP"] --> B["R2-10b tương quan qua X2 và Xn"]
    G["R2-10c truy vết chuyển sang chặn"] --> D["R2-10d: 3b, 4b (4)"]
    D --> E["R2-10e: 2b, 2c (4)"]
    E --> F["R2-10f: 2d, 10b (4)"]
    F --> I["R2-10i: 10c (2)"]
    D --> G1["R2-10g: 1c, 1d (4)"]
    D --> H["R2-10h: 5b, 11b (4)"]
    D --> J["R2-10j: 6b (2)"]
    B --> J
    J --> K["R2-10k: 8b (2)"]
    J --> L["R2-10l: 5g/3c, 4c, 4d, 7b (4)"]
    L --> M["R2-09a RRC_INACTIVE ở Home"]
```

Theo Hình 21, R2-10d là cửa vào của mọi đợt khác. Nó đo lại công thật cho bốn biến thể, và Owner có số đó trước khi nhận tám đợt còn lại. TST-PSIM-009 bản 0.1 ước khoảng 12,5 giờ duyệt cho 30 biến thể, nếu 25 phút là cho mỗi biến thể. Owner chưa xác nhận số này.

### 14.11 Mở rộng và vận hành

Nhóm này chuẩn bị cho hai việc về sau: thêm Extension Pack từ R3 mà không sửa lõi, và vận hành hệ thống lâu dài. Bảng 63 có bảy việc.

**Bảng 63 – Work package của phần mở rộng và vận hành**

| Mã | Người | Nội dung | Mục SAD | Phép kiểm chạy được | Chờ |
|---|---|---|---|---|---|
| R2-12a | C | Mã thế hệ và mã biến thể mở, ví dụ `iw/n26.1a`; trường `extends`. Viết ADR trước | F.1.2, F.6.3, Z.2.1 | `make schemas` và `make check` đạt; nội dung P1 build ra giống bản trước từng byte | R2-01a, PD-14, PD-15 |
| R2-12b | C | Sổ định danh mở; loại node và giao diện mở; một node mang nhiều vai | F.1.2, C.5, C.6 | `make test-golden` không đổi trên trace hiện có; `make test-unit`: một pack thử thêm một loại định danh và một node hai vai | R2-12a |
| R2-12c | C | Hai chuỗi bảo mật NAS, ngữ cảnh con do pack khai, bước dẫn xuất S3 do pack khai, hàm biến đổi của luật tương quan | F.1.2, C.3, C.6 | Như R2-12b, với bốn phần này | R2-12b, R2-03d |
| R2-12d | C | Mục "Mở rộng" ở Home, và một pack thử dùng đủ tám việc của Bảng F1-4 | F.1.2, E.2 | `make content-build CONTENT=<pack thử>` đạt khi pull request của pack không chạm `packages/`; `make e2e-viewer` mở được pack từ Home | R2-12c |
| R2-13a | C | Số đo theo dạng Prometheus, và lệnh kiểm nhất quán giữa cơ sở dữ liệu và file | G.2.5 | `make e2e`: đọc được mọi số đo của Bảng G2-7 thuộc R2; `psim consistency check` (mới) báo đúng khi xoá tay một file | R2-01a |
| R2-13b | C | Ngưỡng cảnh báo của Bảng G2-7 và runbook cho từng cảnh báo | G.2.5 | `make e2e`: làm đầy đĩa giả lập và dừng worker thì hai cảnh báo tương ứng bật, rồi tắt khi hết lỗi | R2-13a |
| R2-13c | O, C giúp | Nâng cấp thử trên máy staging thật từ bản của R1, rồi lùi lại | G.2.6 | `make e2e` với `PSIM_E2E_URL` của máy staging đạt ở ba lúc: trước, sau nâng cấp, và sau khi lùi | R2-13a, R2-02c, R1-23b, OW-07 |

Theo Bảng 63, R2-12a là việc duy nhất phải làm sớm, vì nó đổi lược đồ mà mọi file nội dung dùng. Các việc R2-12 sau đó đi chậm hơn được. R2-13c cần máy staging của Owner, là R1-23b.

### 14.12 Kiểm và phát hành

Nhóm cuối đo lại mọi thứ, rồi đưa bản 1.0.0 ra production. Bảng 64 có chín việc.

**Bảng 64 – Work package của phần kiểm và phát hành R2**

| Mã | Người | Nội dung | Mục SAD | Phép kiểm chạy được | Chờ |
|---|---|---|---|---|---|
| R2-14a | C | Báo cáo độ chính xác trên mọi golden, theo từng số đo của Bảng G3-5 | G.3.3 | `make accuracy` đạt mọi mức đã chốt; báo cáo ghi số đếm cạnh tỉ lệ và danh sách "chờ trace" | R2-11c, R2-05e, R2-01b, R2-01c |
| R2-14b | C | Kiểm ma trận quyền: mọi vai với mọi endpoint, gồm key, audit và token MCP | G.1.2, G.3.5 | `make e2e`: phép thử sinh từ `openapi.json`, nên một endpoint chưa khai quyền làm phép thử trượt | R2-08d, R2-08e, R2-06d |
| R2-14c | O, C giúp | Thử Studio với người thật: một người chưa dùng PSIM đi đủ sáu bước trên trace lab | E.5, G.3.5 | Biên bản ghi thời gian và chỗ vướng của từng bước; mỗi chỗ nặng có một issue và một phép thử ở `make e2e-studio` | R2-08e |
| R2-14d | C | Chạy lại phép thử bất biến, hiệu năng và trình duyệt với đủ 53 biến thể | G.3.1, E.1.4, C.4.6 | `make test-golden`, `make e2e-viewer`, `make measure-popup` và `make measure ARGS="index <trace 1 GB>"` đạt các mức của R1; pipeline `nightly` xanh hai đêm liền | R2-11c, R2-09a, R2-05d, R2-04d, R2-06d |
| R2-15a | C | Gói `1.0.0-rc.1` và release note | G.2.6, G.4.2 | `make bundle RELEASE=1.0.0-rc.1`, `make test-staging` và `make test-restore` đạt với gói này | R2-14b, R2-14d, R2-12d, R2-13b, R2-02d, R2-03f |
| R2-15b | C | Báo cáo nghiệm thu R2 theo Bảng G3-8 | G.3.6 | Mỗi tiêu chí trong báo cáo có lệnh và đầu ra; tiêu chí chưa đạt được nêu tên | R2-15a, R2-14a, R2-14c, R2-13c, R2-06e |
| R2-15c | O, C giúp | Nâng cấp `prod` lên `1.0.0`, và một lần phục hồi thử | G.2.4, G.2.6 | Phép thử khói đạt trên `prod`; `restore.sh` lên một máy trống đạt, có biên bản | R2-15b, R1-23c |
| R2-15d | C, O duyệt | Hồ sơ story của bảy Extension Pack: story, số case, danh sách biến thể | F.1.2, PD-16 | `make check` đạt; mỗi pack trong Bảng F1-2 có một mục, và số case, số biến thể khớp bảng tổng | R2-12d |
| R2-15e | C | Work package của R3 | G.4.2 | `make check`: phép thử phụ thuộc của Mục 14 đạt với bảng của R3 | R2-15b, R2-15d |

Theo Bảng 64, bốn phép đo của R2-14 chạy song song được. Báo cáo R2-15b không chờ trace thật. Mọi tiêu chí chưa đạt được nêu tên, như ở báo cáo R1.

#### Lệnh mới

Một số phép kiểm dùng lệnh chưa có. Bảng 65 nêu lệnh nào, ai tạo và ai dùng. Cách đọc: phép kiểm của một dòng chỉ chạy được sau khi work package ở cột "Tạo ở" xong. Tên lệnh là đề xuất.

**Bảng 65 – Lệnh mới mà các phép kiểm của R2 cần**

| Lệnh | Tạo ở | Dùng ở | Việc của lệnh |
|---|---|---|---|
| `make test-nas-decipher` | R2-03a | R2-03a, R2-03b, R2-03c | Thử dự án riêng `tools/nas-decipher`, không nối với mã dự án |
| `make test-mcp` | R2-06a | R2-06a, R2-06b, R2-06c, R2-06d | Chạy tiến trình `psim mcp` thật qua stdio |
| `psim consistency check` | R2-13a | R2-13a | So cơ sở dữ liệu với file ở `/data` |

Theo Bảng 65, không phép kiểm nào dùng một lệnh trước khi lệnh đó được tạo. Mọi lệnh `make` khác trong tám bảng đã có trong `Makefile`.

Tóm lại, bốn nhóm này đưa phần phân tích mới tới người dùng và tới production. Các quyết định cần có nằm ở phần đầu của Mục 14, file `1_14_Work_package_cua_R2.md`.

---

*Hết phần này. Nội dung là bản nháp, chờ Owner duyệt.*

---

*Hết part 16 of 16.*
