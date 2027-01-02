# Kế hoạch implement PSIM — Work package của R1

## Document Control

| Field | Value |
|---|---|
| Document ID | IMP-PSIM-001 |
| Document Class | Plan |
| Title | Kế hoạch implement cho 4G EPS and 5GS Procedures Visualizer — Work package của R1 |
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
| Part | 11 of 13 |
| Sections In This Part | §13.1 đến §13.4 |
| Depends On | 1_05, 1_10 |
| Creation Order | 11 of 13 |
| Parent Document | SAD-PSIM-001 |
| Parent Version | 1.30 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 1.3 | 2026-12-29 | Author Agent (Claude) | Bản đầu của part này: work package của R1 | R0-18 của PLAN-PSIM-001; Owner approval 2026-12-29 | Platform Architect (Hoan) |
| 1.4 | 2026-12-29 | Author Agent (Claude) | Bảng 40: các câu của cổng G0 đã có trả lời | Cổng G0 | Platform Architect (Hoan) |
| 1.5 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-016, ADR-PSIM-020 | Platform Architect (Hoan) |
| 1.6 | 2026-12-30 | Author Agent (Claude) | Số work package của R1 là 98; thêm R1-06c vào Bảng 38 và Bảng 40 | ADR-PSIM-033 | Platform Architect (Hoan) |
| 1.7 | 2026-12-30 | Author Agent (Claude) | Số work package của R1 là 100; thêm R1-09f và R1-09g vào Bảng 38 và Bảng 40 | TST-PSIM-004 bản 1.1 | Platform Architect (Hoan) |
| 1.8 | 2026-12-30 | Author Agent (Claude) | Số work package của R1 là 101; thêm R1-13e vào Bảng 37, Bảng 38 và Bảng 40 | ADR-PSIM-054, Mục 6 | Platform Architect (Hoan) |
| 1.9 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-063, điểm PC-4 | Platform Architect (Hoan) |
| 1.10 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.11 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-070 | Platform Architect (Hoan) |
| 1.12 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Lời văn đề xuất, chưa có ADR; theo ADR-PSIM-079, Mục 4 | Platform Architect (Hoan) |
| 1.13 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095 | Platform Architect (Hoan) |

---

## 13. Work package của R1

> **Trạng thái: đã duyệt.** Owner duyệt phần này ngày 2026-12-29, gồm W-1 đến W-11 ở Bảng 39. Cổng G0 đã đóng cùng ngày. R1 chỉ bắt đầu khi Owner cho phép riêng.

Mục này tách hai mươi lăm step của R1 trong PLAN-PSIM-001 thành các phần việc đủ nhỏ cho một phiên Claude Code. Nó cho Owner biết R1 gồm những việc gì, việc nào chờ việc nào, và lệnh nào cho biết một việc đã xong. Người đọc có ít thời gian chỉ cần Mục 13.1 và Mục 13.4.

### 13.1 Tóm tắt

Mục này nêu kết quả và các điểm chính, để người đọc không phải đi qua tám bảng chi tiết.

- R1 có **101 work package**. Trong đó 85 việc Claude Code làm một mình, 12 việc cần Owner duyệt nội dung hoặc dán nhãn, 2 việc Owner làm với Claude Code giúp, và 2 việc của Trace Custodian.
- Chuỗi dài nhất có **16 work package** nối tiếp nhau. Thêm phiên chạy song song không rút ngắn chuỗi này.
- QR-02 giữ mức 10 phút cho 1 GB, theo quyết định của Owner ngày 2026-12-29. Năm việc R1-09a đến R1-09e đi tới mức đó, và được làm sớm.
- Việc sửa lần mở popup đầu tiên là R1-19a, và được làm sớm.
- Bảy trong 23 biến thể P1 chưa chắc bắt được trace ở lab. Owner cho phép chúng mang trạng thái "xong, chờ trace" khi đã thử mà không bắt được.

Tóm lại, khối lượng nằm chủ yếu ở phía Claude Code, nhưng nhịp của R1 do việc duyệt và việc có trace quyết định. Mục kế nêu cách lập bảng, để Owner biết nên tin con số nào.

### 13.2 Cách lập bảng

Mục này nêu nguồn, luật tách và cỡ của một work package. Có ba nguồn: Mục 7 của PLAN-PSIM-001 cho phạm vi, SAD bản 1.17 cho thiết kế, và TST-PSIM-004 cùng `STATUS.md` cho số thật của R0.

Bốn luật tách được dùng:

1. Một work package vừa một phiên, và cho ra một pull request chính.
2. Mỗi dòng có một phép kiểm chạy được. Khi việc có phần của con người, dòng nêu thêm việc xác nhận của Owner.
3. Phần có rủi ro kỹ thuật đứng trước phần dựa vào nó.
4. Mã giữ số của step và thêm một chữ cái. Vì vậy mỗi mã truy được về plan.

Bảng 36 so R0 với R1 để kiểm cỡ. Cách đọc: cột R0 là số đếm từ `STATUS.md` và GitHub; cột R1 là kế hoạch; "tháng công" là số của WBS, giả định một nhóm người làm.

**Bảng 36 – Cỡ của work package: R0 đã làm và R1 dự kiến**

| Đại lượng | R0 | R1 |
|---|---|---|
| Số work package | 19 | 101 |
| Tháng công theo WBS | 13,5 | 37,1 |
| Tháng công cho mỗi work package | 0,71 | 0,38 |
| Số phiên cho mỗi work package | 1 | 1, là giả định |
| Số lần làm lại | 0 | Chưa biết |
| Pull request đã merge cho mỗi work package | 39 cho 18, tức khoảng 2,2 | Mục tiêu dưới 1,5 |
| Thời gian từ mở tới merge pull request, trung vị | 44 phút; lâu nhất 62 giờ | Chưa biết |

Theo Bảng 36, một work package của R1 bằng khoảng một nửa cỡ của R0. Có hai lý do để tách nhỏ hơn. Một số pull request của R0 dài hơn mười nghìn dòng, nên khó đọc kỹ. Ngoài ra, R1 có nhiều chỗ chờ trace và chờ duyệt, nên việc nhỏ dễ xếp lại hơn.

Bảng 36 cũng cho thấy khoảng một nửa số pull request của R0 là bản vá sau khi duyệt hoặc cập nhật golden. Với 101 work package, tỉ lệ 2,2 sẽ thành hơn hai trăm lần merge. Vì vậy R1 theo ba luật về cách làm:

- Mỗi pull request có tối đa khoảng 3.000 dòng viết tay, không tính file sinh ra và golden.
- Bản vá SAD được gom theo nhóm việc, không tách theo từng ADR.
- `STATUS.md` ghi giờ thật từ R1-01a. R0 không ghi cột này, nên phần này **không đưa ra ngày xong** của R1.

Tóm lại, cỡ được suy từ số đếm thật, còn lịch thì chưa có cơ sở. Mục kế cho thấy các nhóm việc nối với nhau ra sao.

### 13.3 Bức tranh chung

Mục này xếp 101 work package thành tám nhóm, để tám bảng chi tiết dễ theo dõi. Bảng 37 liệt kê các nhóm. Cách đọc: cột "Kết quả" là điều nhìn thấy được khi cả nhóm xong.

**Bảng 37 – Tám nhóm work package của R1**

| Nhóm | Step | Số việc | Kết quả | Bảng |
|---|---|---|---|---|
| Khởi động và trace | R1-01, R1-02 | 8 | Có trace lab để thử, hoặc có lý do rõ khi thiếu | Bảng 41 |
| Nền tảng | R1-03, R1-04 | 7 | Có đăng nhập, audit và sao lưu | Bảng 42 |
| Đọc trace | R1-05, R1-06, R1-07, R1-09 | 15 | File 1 GB xong S4 dưới 10 phút | Bảng 43 |
| Message và tương quan | R1-08, R1-10 | 10 | Mỗi message có tên và đúng UE | Bảng 44 |
| Nhận diện, bind, riêng tư, duyệt | R1-11 đến R1-14 | 15 | Pack đủ kiểm, đã thay định danh, đã duyệt | Bảng 45 |
| Spec, nội dung, nhãn | R1-15, R1-16, R1-17 | 20 | 23 biến thể P1 có nội dung và nhãn | Bảng 46 |
| Viewer và Studio | R1-18 đến R1-21 | 16 | Người học và người chuẩn bị đều có giao diện | Bảng 47 |
| Kiểm và phát hành | R1-22 đến R1-25 | 10 | R1 chạy ở production và được nghiệm thu | Bảng 48 |

Hình 15 vẽ các nhóm của Bảng 37. Cách đọc: mũi tên đi từ nhóm phải có trước tới nhóm dùng nó; hình thoi là quyết định của Owner. Mũi tên chỉ nêu hướng chính; phụ thuộc đúng nằm ở cột "Chờ" của từng bảng.

**Hình 15 – Tám nhóm việc của R1 và hướng phụ thuộc chính**

```mermaid
flowchart TD
    G0{"Cổng G0, Owner duyệt?"}
    S["Khởi động và trace"]
    P["Nền tảng"]
    R["Đọc trace"]
    I["Message và tương quan"]
    C["Spec, nội dung, nhãn"]
    E["Nhận diện, bind, riêng tư, duyệt"]
    V["Viewer và Studio"]
    K["Kiểm và phát hành"]
    G0 -->|"Duyệt"| S
    S --> P
    S --> R
    R --> I
    S --> C
    I --> C
    I --> E
    C --> E
    P --> E
    E --> V
    C --> V
    V --> K
    E --> K
    P --> K
```

Theo Hình 15, nhóm "Message và tương quan" là chỗ hẹp: cả nội dung lẫn nhận diện đều chờ nó. Nhóm "Nền tảng" đi song song được với phần đọc trace. Mục kế xếp các nhóm này thành một thứ tự làm.

### 13.4 Thứ tự, chỗ khác plan, và quyết định

Mục này xếp 101 việc thành một thứ tự làm, rồi ghi các quyết định của Owner. Chi tiết của từng mã nằm ở tám bảng, từ Mục 13.5.

#### Thứ tự làm

Bảng 38 xếp work package thành sáu đợt. Cách đọc: một việc nằm ở đợt sớm nhất mà mọi việc nó chờ cho phép. Bảng được tính từ cột "Chờ" bằng một script, và script cũng xác nhận rằng không có vòng phụ thuộc. Trong ô, mã sau mã đầu được viết tắt.

**Bảng 38 – Sáu đợt làm việc của R1**

| Đợt | Trọng tâm | Số việc | Work package |
|---|---|---|---|
| 1 | Khởi động, trace đầu tiên, sửa M-2, popup | 18 | R1-01a, 01b, 01c, 02a, 02b, 02c, 02d, 03a, 05a, 05b, 06a, 09a, 15a, 16i, 17a, 18a, 19a, 23a |
| 2 | Adapter, audit, HTTP/2 mới, bộ sinh spec | 26 | R1-02e, 03b, 03c, 03d, 03e, 04a, 05c, 06b, 07a, 07b, 09b, 09c, 08a, 08b, 08d, 08e, 10a, 15b, 15c, 15d, 15e, 15f, 18b, 19c, 19d, 20a |
| 3 | QR-02, tương quan, đợt nội dung đầu | 22 | R1-04b, 06c, 09d, 09e, 08c, 08f, 10b, 10c, 10d, 11a, 11b, 13a, 13b, 15g, 16a, 16b, 16c, 16d, 16e, 18d, 19e, 23b |
| 4 | Nhận diện, bind, riêng tư, các biến thể còn lại | 19 | R1-09f, 11c, 11d, 12a, 12c, 13c, 13d, 13e, 14a, 16f, 16g, 16h, 17b, 17c, 18c, 19b, 20b, 21a, 21c |
| 5 | Duyệt, Studio, golden đủ sáu mức, production | 12 | R1-09g, 12b, 12d, 14b, 17d, 18e, 21b, 21d, 22a, 22b, 23c, 24a |
| 6 | Đo lại, nghiệm thu, chuẩn bị R2 | 4 | R1-22c, 24b, 25a, 25b |

Theo Bảng 38, 44 trong 101 việc nằm ở hai đợt đầu, nên R1 mở rộng ngay từ đầu rồi hẹp dần. Hình 16 vẽ chuỗi dài nhất. Cách đọc: mỗi khối chờ khối trước; trễ một khối là trễ cả R1.

**Hình 16 – Chuỗi dài nhất của R1, mười sáu work package**

```mermaid
flowchart TD
    N0["R1-01b áp bản pin Wireshark"]
    N1["R1-09a bỏ bộ lọc dài"]
    N2["R1-09b tách HTTP/2 kiểu mới"]
    N3["R1-07b HPACK và multipart"]
    N4["R1-08c operation của SBI"]
    N5["R1-16a ba biến thể đầu"]
    N6["R1-11b discriminator và độ tin cậy"]
    N7["R1-12a Bind đầy đủ"]
    N8["R1-12c xuất bản nhiều pack"]
    N9["R1-14a trạng thái duyệt"]
    N10["R1-14b một Reviewer"]
    N11["R1-21b worker S7 đến S9"]
    N12["R1-21d Studio trọn đường"]
    N13["R1-22c đầu cuối Studio"]
    N14["R1-25a báo cáo nghiệm thu"]
    N15["R1-25b work package của R2"]
    N0 --> N1 --> N2 --> N3 --> N4 --> N5 --> N6 --> N7 --> N8 --> N9 --> N10 --> N11 --> N12 --> N13 --> N14 --> N15
```

Theo Hình 16, chuỗi bắt đầu bằng HTTP/2, vì bảng operation của SBI cần cách tách mới, và nội dung 5GS cần bảng operation đó. Vì vậy R1-09a và R1-09b được làm trước, dù QR-02 chỉ được đo ở cuối nhóm.

#### Chỗ khác plan

Khi tách, có mười một chỗ mà plan để ngỏ hoặc xếp chưa hợp. Bảng 39 nêu từng chỗ và cách làm đã duyệt. Cách đọc: ở các chỗ này, Mục 13 thay cho Mục 7 của PLAN-PSIM-001.

**Bảng 39 – Mười một chỗ khác plan, đã duyệt**

| Mã | Chỗ khác | Cách làm | Lý do |
|---|---|---|---|
| W-1 | R1-02 giao việc bắt trace lab cho người | Claude Code bắt trên máy cloud, Owner xác nhận bảng kiểm | Đã làm được với 3a ở R0-04 |
| W-2 | Tự nhận kiểu đầu vào nằm ở R1-05 | Chuyển sang R1-11c | SAD C.2.4 dùng kết quả của S6 |
| W-3 | Nội dung và nhãn đi trước hoặc song song với adapter | Chờ adapter, làm theo từng đợt | Phép kiểm nội dung cần danh sách loại message của adapter |
| W-4 | Việc tốc độ E4 không có thứ tự riêng | R1-09a và R1-09b đứng trước HTTP/2 và SBI | Cách tách HTTP/2 đổi; làm sau thì phải viết lại |
| W-5 | Lớp sai lệch của renderer nằm ở R1-18 | Chuyển sang R2, cùng E17 | R1 chưa có phần tính sai lệch để hiển thị |
| W-6 | Lọc riêng tư cần bí mật theo trace, nhưng Key Store ở R2 | Giữ bí mật trong một file quyền 0600 ở `/data/keys`, xoá cùng trace; viết ADR trước R1-13a | R1 chưa có nơi giữ key |
| W-7 | Biên bản sao lưu cần hash của audit, nhưng chuỗi hash ở R2 | Ghi chuỗi hash từ R1-03b; viết ADR | Thêm về sau thì các dòng cũ không có chuỗi |
| W-8 | X2AP và XnAP nằm trong R1-08 | Giữ R1-08f ở cuối; cho phép lùi sang R2 | Không biến thể P1 nào dùng |
| W-9 | R1-18 chờ R1-03 | Bỏ phụ thuộc này | Diagram không cần đăng nhập để làm và thử |
| W-10 | SAD G.3.6 đòi pack cho mọi biến thể P1, còn plan ở R1-17 cho phép trạng thái "xong, chờ trace" | Theo plan: chấp nhận "xong, chờ trace" cho tối đa bảy biến thể ở R1-02e, kèm bằng chứng đã thử | Lab có thể không tạo được các luồng này |
| W-11 | Lần mở popup đầu vượt 300 ms | Làm R1-19a sớm | Việc nhỏ, và QR-01 là tiêu chí của R1 |

Theo Bảng 39, phần lớn là đổi thứ tự và không đổi phạm vi. Ba chỗ đổi điều R1 giao ra là W-5, W-8 và W-10. Trong đó W-10 là lớn nhất, vì nó thay đổi nghĩa của "R1 đạt".

#### Quyết định đã có và còn mở

Bảng 40 ghi câu trả lời của Owner cho phần này. Cách đọc: cột "Trạng thái" cho biết ngày chốt.

**Bảng 40 – Quyết định về work package của R1**

| Câu hỏi | Trả lời | Trạng thái |
|---|---|---|
| 97 work package và thứ tự ở Bảng 38 | Duyệt | Đã chốt 2026-12-29 |
| Thêm R1-06c, nối lại NAS sau idle | Duyệt, theo điểm N-3 của ADR-PSIM-031 | Đã chốt 2026-12-30 |
| Thêm R1-09f và R1-09g, giảm bộ nhớ của S3 và S2 | Duyệt, theo Mục 9.4 của TST-PSIM-004 bản 1.1 | Đã chốt 2026-12-30 |
| Thêm R1-13e, lệnh xoá trace | Duyệt, theo Mục 6 của ADR-PSIM-054; xong trước R1-24a | Đã chốt 2026-12-30 |
| Biến thể không bắt được trace ở lab (W-10) | Được tính "xong, chờ trace", tối đa bảy biến thể; báo cáo R1 nêu tên từng biến thể | Đã chốt 2026-12-29 |
| Lùi lớp sai lệch sang R2, và cho phép lùi X2AP, XnAP (W-5, W-8) | Đồng ý | Đã chốt 2026-12-29 |
| Sửa lần mở popup đầu trong R1 (W-11) | Có, ở R1-19a | Đã chốt 2026-12-29 |
| Hướng của hai ADR về bí mật theo trace và chuỗi hash (W-6, W-7) | Đồng ý hướng | Nội dung được duyệt ở từng ADR |
| Wireshark giữ 4.6.11 hay sang 5.0 (D-4) | Giữ 4.6.11 | Đã chốt ở cổng G0, 2026-12-29 |
| Phần còn lại của tiêu chí R1 (PD-11), khoá của Key Store (PD-06), mục tiêu sao lưu (PD-12) | Theo đề xuất của SAD, Bảng G5-3 | Đã chốt ở cổng G0, 2026-12-29 |

Theo Bảng 40, cách chia việc đã chốt. Hai dòng cuối và câu "R0 đạt hay chưa" đã có trả lời ở cổng G0: R0 đạt.

#### Kết luận

Tóm lại, R1 là 101 việc nhỏ, mỗi việc có một phép kiểm, và xếp được thành sáu đợt không có vòng. Rủi ro kỹ thuật lớn nhất là R1-09b; rủi ro phạm vi lớn nhất là bảy biến thể chưa chắc có trace. Khi Owner cho phép bắt đầu R1, việc đầu tiên là R1-01a: mở issue cho từng dòng.

---

*Hết phần này. Owner đã duyệt nội dung ngày 2026-12-29.*

---

*Hết part 11 of 13.*
