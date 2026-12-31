# Độ phủ của bộ golden

File này cho biết mỗi biến thể trong 53 biến thể đã có nội dung, trace và nhãn chưa. Owner đọc nó để thấy R1 còn thiếu gì. Pull request nào thêm nội dung, trace hoặc nhãn của một biến thể thì sửa dòng của biến thể đó. Danh sách và phạm vi lấy từ SAD-PSIM-001, Bảng A5-2 và Bảng A5-3.

Bảng 1 nêu các giá trị của ba cột trạng thái. Cách đọc: một ô nhận đúng một giá trị của cột mình.

**Bảng 1 - Giá trị của ba cột trạng thái**

| Cột | Giá trị | Nghĩa |
|---|---|---|
| Nội dung | Chưa có; Nháp; Đã duyệt | Scenario ở `content/scenario-packs/`. "Đã duyệt" khi Owner đã duyệt |
| Trace | Chưa có; đường dẫn và nguồn; Chờ trace; Không cần | "Chờ trace" khi đã thử bắt mà không được; Bảng 4 ghi lệnh đã thử và lỗi |
| Nhãn | Chưa có; Nháp; Đã xác nhận; Không cần | File `labels.yaml`. "Đã xác nhận" khi `status` là `confirmed` |

Theo Bảng 1, chỉ một người mới đưa được một ô tới "Đã duyệt" hoặc "Đã xác nhận". Biến thể 7a không có message trên mạng lõi, nên không cần trace và nhãn.

Bảng 2 liệt kê 24 biến thể của 4G EPS. Cách đọc: cột "Phạm vi" là P1, P2 hoặc P3; R1 cần mọi dòng P1.

**Bảng 2 - Độ phủ của 4G EPS**

| Biến thể | Phạm vi | Nội dung | Trace | Nhãn | Người duyệt |
|---|---|---|---|---|---|
| 4g/1a | P1 | Đã duyệt | `lab/4g/1a`, lab | Nháp | Hoan: nội dung |
| 4g/1c | P3 | Chưa có | Chưa có | Chưa có | — |
| 4g/1d | P3 | Chưa có | Chưa có | Chưa có | — |
| 4g/2a | P1 | Đã duyệt | `lab/4g/2a`, lab | Nháp | Hoan: nội dung |
| 4g/2b | P2 | Chưa có | Chưa có | Chưa có | — |
| 4g/2c | P2 | Chưa có | Chưa có | Chưa có | — |
| 4g/2d | P2 | Chưa có | Chưa có | Chưa có | — |
| 4g/3a | P1 | Đã duyệt | `lab/4g/3a`, lab | Đã xác nhận | Hoan: nội dung, bảng kiểm, nhãn |
| 4g/3b | P2 | Chưa có | Chưa có | Chưa có | — |
| 4g/4a | P1 | Đã duyệt | `lab/4g/4a`, lab | Nháp | Hoan: nội dung |
| 4g/4b | P2 | Chưa có | Chưa có | Chưa có | — |
| 4g/5a | P1 | Đã duyệt | `lab/4g/5a`, lab | Nháp | Hoan: nội dung |
| 4g/5b | P3 | Chưa có | Chưa có | Chưa có | — |
| 4g/6a | P1 | Đã duyệt | `lab/4g/6a`, lab | Nháp | Hoan: nội dung |
| 4g/6b | P2 | Chưa có | Chưa có | Chưa có | — |
| 4g/7a | P1 | Đã duyệt | Không cần | Không cần | Hoan: nội dung |
| 4g/8a | P1 | Đã duyệt | `lab/4g/8a`, lab | Nháp | Hoan: nội dung |
| 4g/8b | P2 | Chưa có | Chưa có | Chưa có | — |
| 4g/9a | P1 | Đã duyệt | `lab/4g/9a`, lab | Nháp | Hoan: nội dung |
| 4g/10a | P1 | Đã duyệt | `lab/4g/10a`, lab | Nháp | Hoan: nội dung |
| 4g/10b | P2 | Chưa có | Chưa có | Chưa có | — |
| 4g/10c | P3 | Chưa có | Chưa có | Chưa có | — |
| 4g/11a | P1 | Đã duyệt | Chờ trace | Chưa có | Hoan: nội dung |
| 4g/11b | P3 | Chưa có | Chưa có | Chưa có | — |

Theo Bảng 2, chín biến thể P1 của 4G có trace lab, và 4g/11a chờ trace. Chỉ 4g/3a có nhãn đã xác nhận. Tám nhãn khác là nháp. Với 4g/4a và 4g/5a, Owner dán mù phần đầu, giữ ở `labels-blind.yaml`; phần còn lại và 4g/1a, 4g/2a, 4g/6a, 4g/8a, 4g/9a, 4g/10a do Claude dán, không mù. Vì chưa có trace, 4g/11a chưa có nhãn; lý do ở Bảng 4. Bảng kiểm của tám trace còn lại là bản nháp, chờ Owner đọc trace. Trace 4g/3a có cả phần 1a ở trước, và `labels.yaml` của nó có nhãn cho phần này.

Bảng 3 liệt kê 29 biến thể của 5GS, với cùng cách đọc.

**Bảng 3 - Độ phủ của 5GS**

| Biến thể | Phạm vi | Nội dung | Trace | Nhãn | Người duyệt |
|---|---|---|---|---|---|
| 5g/1a | P1 | Đã duyệt | `lab/5g/1a`, lab | Nháp | Hoan: nội dung |
| 5g/1b | P1 | Đã duyệt | `lab/5g/1b`, lab | Nháp | Hoan: nội dung |
| 5g/1c | P3 | Chưa có | Chưa có | Chưa có | — |
| 5g/1d | P3 | Chưa có | Chưa có | Chưa có | — |
| 5g/2a | P1 | Đã duyệt | `lab/5g/2a`, lab | Nháp | Hoan: nội dung |
| 5g/2b | P2 | Chưa có | Chưa có | Chưa có | — |
| 5g/2c | P2 | Chưa có | Chưa có | Chưa có | — |
| 5g/2d | P2 | Chưa có | Chưa có | Chưa có | — |
| 5g/3a | P1 | Đã duyệt | `lab/5g/3a`, lab | Đã xác nhận | Hoan: nội dung, bảng kiểm, nhãn |
| 5g/3b | P2 | Chưa có | Chưa có | Chưa có | — |
| 5g/3c | P3 | Chưa có | Chưa có | Chưa có | — |
| 5g/4a | P1 | Đã duyệt | `lab/5g/4a`, lab | Nháp | Hoan: nội dung |
| 5g/4b | P2 | Chưa có | Chưa có | Chưa có | — |
| 5g/4c | P3 | Chưa có | Chưa có | Chưa có | — |
| 5g/4d | P3 | Chưa có | Chưa có | Chưa có | — |
| 5g/5a | P1 | Đã duyệt | `lab/5g/5a`, lab | Nháp | Hoan: nội dung |
| 5g/5b | P3 | Chưa có | Chưa có | Chưa có | — |
| 5g/6a | P1 | Đã duyệt | `lab/5g/6a`, lab | Nháp | Hoan: nội dung |
| 5g/6b | P2 | Chưa có | Chưa có | Chưa có | — |
| 5g/7a | P1 | Đã duyệt | Không cần | Không cần | Hoan: nội dung |
| 5g/7b | P3 | Chưa có | Chưa có | Chưa có | — |
| 5g/8a | P1 | Đã duyệt | `lab/5g/8a`, lab | Nháp | Hoan: nội dung |
| 5g/8b | P2 | Chưa có | Chưa có | Chưa có | — |
| 5g/9a | P1 | Đã duyệt | `lab/5g/9a`, lab | Nháp | Hoan: nội dung |
| 5g/10a | P1 | Đã duyệt | `lab/5g/10a`, lab | Nháp | Hoan: nội dung |
| 5g/10b | P2 | Chưa có | Chưa có | Chưa có | — |
| 5g/10c | P3 | Chưa có | Chưa có | Chưa có | — |
| 5g/11a | P1 | Đã duyệt | `lab/5g/11a`, lab | Nháp | Hoan: nội dung |
| 5g/11b | P3 | Chưa có | Chưa có | Chưa có | — |

Theo Bảng 3, mười một biến thể P1 của 5GS có trace lab, tức là mọi biến thể P1 cần trace. Chỉ 5g/3a có nhãn đã xác nhận. Mười nhãn khác là nháp. Với 5g/2a, Owner dán mù phần đầu, giữ ở `labels-blind.yaml`; phần còn lại và 5g/1a, 5g/1b, 5g/4a, 5g/5a, 5g/6a, 5g/8a, 5g/9a, 5g/10a, 5g/11a do Claude dán, không mù. Bảng kiểm của mười trace còn lại là bản nháp. Trace 5g/3a có thêm phần 1a và 1b ở trước, và hai phần đó cũng có nhãn.

Bảng 4 ghi các biến thể đã thử bắt trace mà không được. Cách đọc: mỗi dòng có lệnh đã thử và lỗi nhận được. Tối đa bảy biến thể của P1 được ở đây, theo W-10 của IMP-PSIM-001.

**Bảng 4 - Biến thể chờ trace**

| Biến thể | Lệnh đã thử | Lỗi nhận được | Ngày |
|---|---|---|---|
| 4g/11a | `LAB_SCENARIO=11a lab/cloud/run_uml.sh 4g <thư mục>`: hai MME, mỗi MME một eNB, chung HSS | UE vào mạng ở MME 2 bằng GUTI của MME 1, nhưng MME 2 hỏi lại danh tính. `Identification Request on S10: 0`, mã thoát 1 | 2026-12-30 |

Theo Bảng 4, chỉ một biến thể chờ trace, trong khi giới hạn là bảy. Nguyên nhân là MME của Open5GS không có giao diện S10. TST-PSIM-006, Mục 4, nêu các phần mềm khác đã xem và cách có trace này.

Tóm lại, 20 trong 23 biến thể P1 có trace, hai biến thể không cần trace, và một biến thể chờ trace. Hai biến thể có đủ nội dung, trace và nhãn. Owner đã xác nhận nhãn của chúng ngày 2026-12-29.
