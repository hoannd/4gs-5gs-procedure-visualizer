# Giải pháp kiến trúc chi tiết — Story và bản đồ Home

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Story và bản đồ Home |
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
| Part | 23 of 50 |
| Sections In This Part | §D.2.1 đến §D.2.5 |
| Depends On | D01 |
| Creation Order | 21 of 50 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của part | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Ví dụ `states.yaml` và `story.yaml`; topology khớp lược đồ mới | D-2: K-05 | — |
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
| 1.11 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-012 | Platform Architect (Hoan) |
| 1.12 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-008 | Platform Architect (Hoan) |
| 1.13 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013, T-1 | Platform Architect (Hoan) |
| 1.14 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013 | Platform Architect (Hoan) |
| 1.15 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-014 | Platform Architect (Hoan) |
| 1.16 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-015 | Platform Architect (Hoan) |
| 1.17 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.18 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Cổng G0 | Platform Architect (Hoan) |
| 1.19 | 2026-12-29 | Author Agent (Claude) | Chặng nối của story và Bảng D2-7; đường X2 và Xn giữa trạm 3 và trạm 4 | K-07, K-09, K-10 | Platform Architect (Hoan) |
| 1.20 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-016, 017, 019, 020, 024, 025 | Platform Architect (Hoan) |
| 1.21 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | Bố cục bản đồ đã duyệt: khung "Dùng chung", đường S1-U, X2 và Xn ẩn; thêm Bảng D2-8 | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Lưới và toạ độ thật của bản đồ, chỗ của NRF, trường `tai_list` của hotspot; lời kể của case có di chuyển; ba luật mới của lệnh build và ngoại lệ 5g/1b | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Mục D.2.5: nhóm RRC_INACTIVE khai ở `branches`; phần chờ nội dung | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## D.2 Story và bản đồ Home

Chương này mô tả phần nội dung đứng trên mọi biến thể: câu chuyện của một UE, và bản đồ kể câu chuyện đó. Màn hình Home là nơi người xem bắt đầu, theo yêu cầu FR-01. Nó cho thấy mạng trông ra sao, UE đang ở đâu, và 11 case xảy ra ở chỗ nào.

Story dựa trên cấu trúc 11 case của chuỗi tài liệu về EMM của Netmanias, đã tóm lược ở SOU-PSIM-001 Mục 4. Anh đã chốt ở Q2 rằng 5GS kể lại cùng 11 case. Theo ràng buộc CR-04, dự án chỉ dùng cấu trúc đó làm tham khảo; hình vẽ, bố cục bản đồ và lời văn là của dự án.

Chương có năm mục. Hai mục đầu nêu topology của 4G và của 5GS. Mục thứ ba nêu trạng thái của UE và màu. Mục thứ tư nêu hotspot, tức điểm bấm của từng case. Mục cuối xử lý RRC_INACTIVE, theo quyết định Q11.

Mọi thứ trong chương là dữ liệu của Scenario Pack, ở thư mục `story/` đã nêu ở mục D.1.1. Chương E.2 mô tả cách màn hình Home vẽ dữ liệu này. Bố cục của bản đồ ở đây Anh đã duyệt ngày 2026-12-31, ADR-PSIM-088.

### D.2.1 Topology hai thành phố của 4G

Story cần một mạng đủ lớn để cả 11 case xảy ra, và đủ nhỏ để nhìn một lần là hiểu. Mục này nêu mạng đó cho 4G.

Mạng là một PLMN phủ hai thành phố. Hình D2-1 vẽ các node và vùng. Cách đọc: khung "Dùng chung" nằm giữa hai thành phố; mỗi khung nhỏ là một tracking area; nét đứt là đường X2, ẩn theo mặc định.

**Hình D2-1 – Topology hai thành phố của 4G**

```mermaid
flowchart LR
  subgraph C1["City 1"]
    subgraph TA1["TA1"]
      E1["eNB-1"]
      E2["eNB-2"]
    end
    subgraph TA2["TA2"]
      E3["eNB-3"]
    end
    subgraph TA3["TA3"]
      E4["eNB-4"]
    end
    M1["MME-1"]
    S1["S-GW-1"]
    P1["P-GW-1"]
  end
  subgraph SH["Dùng chung"]
    PC["PCRF"]
    H["HSS"]
  end
  subgraph C2["City 2"]
    subgraph TA4["TA4"]
      E5["eNB-5"]
    end
    M2["MME-2"]
    S2["S-GW-2"]
    P2["P-GW-2"]
  end
  E1 --- M1
  E2 --- M1
  E3 --- M1
  E4 --- M1
  E1 ---|"S1-U"| S1
  E2 ---|"S1-U"| S1
  E3 ---|"S1-U"| S1
  E4 ---|"S1-U"| S1
  E1 -.-|"X2"| E2
  E3 -.-|"X2"| E4
  M1 --- S1
  S1 --- P1
  M1 --- H
  P1 --- PC
  E5 --- M2
  E5 ---|"S1-U"| S2
  M2 --- S2
  S2 --- P2
  H --- M2
  PC --- P2
  M1 ---|"S10"| M2
```

Theo Hình D2-1, HSS và PCRF đặt giữa hai thành phố và phục vụ cả hai. Mỗi thành phố có một bộ MME, S-GW và P-GW riêng. Đường nối giữa hai MME là S10; nó chỉ được dùng ở case 11.

Bảng D2-1 nêu lý do có mặt của từng phần tử. Cách đọc: cột "Cần cho case" cho biết phần tử đó phục vụ case nào; một phần tử không phục vụ case nào thì không nên có trên bản đồ.

**Bảng D2-1 – Phần tử của bản đồ 4G và lý do có mặt**

| Phần tử | Số lượng | Cần cho case |
|---|---|---|
| eNB-1 | 1 | 1 đến 5: nơi UE bật máy và sống phần đầu của story |
| eNB-2, cùng TA1 | 1 | 6: đích của handover không kèm TAU |
| eNB-3, ở TA2 | 1 | 7: đích của cell reselection bên trong TAI list |
| eNB-4, ở TA3 | 1 | 8 và 9: vùng nằm ngoài TAI list |
| eNB-5, ở TA4, City 2 | 1 | 11: nơi UE bật lại |
| MME-1, S-GW-1, P-GW-1 | Mỗi loại 1 | Mọi case ở City 1 |
| MME-2, S-GW-2, P-GW-2 | Mỗi loại 1 | 11 |
| HSS | 1 | 1, 2d, 11 |
| PCRF | 1 | 1, 2, 11 |
| Đường X2 giữa eNB-1 và eNB-2 | 1 | 6b |
| Đường X2 giữa eNB-3 và eNB-4 | 1 | 8b |

Theo Bảng D2-1, bản đồ có năm eNB và hai bộ node lõi. Con số này là mức tối thiểu để kể đủ 11 case. Tôi không vẽ SPR, dù SOU-PSIM-001 có nhắc: không biến thể nào trong 53 biến thể có bước tới SPR. Đường X2 và Xn ẩn, chỉ hiện khi mở 6b hoặc 8b.

**Hành trình của UE.** UE của story, gọi là UE A, bắt đầu ở trạng thái tắt máy, trong vùng của eNB-1. Khi attach, nó nhận TAI list gồm TA1 và TA2. Bảng D2-2 nêu hành trình. Cách đọc: cột "Ở đâu" là vị trí của UE trên bản đồ khi case xảy ra.

**Bảng D2-2 – Hành trình của UE A qua 11 case**

| Case | Tên của 4G | Ở đâu | Điều xảy ra trên bản đồ |
|---|---|---|---|
| 1 | Initial Attach | eNB-1 | UE bật máy; biểu tượng đổi màu sang connected |
| 2 | Detach | eNB-1 | UE tắt máy; đây là nhánh rẽ, sau đó story quay lại case 1 |
| 3 | S1 Release | eNB-1 | UE ngừng dùng dữ liệu; biểu tượng sang idle |
| 4 | Service Request | eNB-1 | UE có dữ liệu mới; biểu tượng sang connected |
| 5 | Periodic TAU | eNB-1 | UE đang idle, báo còn sống; biểu tượng nháy rồi về idle |
| 6 | Handover không kèm TAU | eNB-1 sang eNB-2 | UE đang connected di chuyển trong TA1 |
| 7 | Cell reselection không kèm TAU | eNB-2 sang eNB-3 | UE đang idle di chuyển sang TA2, vẫn trong TAI list |
| 8 | Handover kèm TAU | eNB-3 sang eNB-4 | UE đang connected ra khỏi TAI list; TAI list mới gồm TA3 |
| 9 | Cell reselection kèm TAU | eNB-4 sang eNB-3 | UE đang idle ra khỏi TAI list mới |
| 10 | Rời sang thành phố khác | Rời City 1 | UE ra khỏi vùng phủ; mạng xoá đăng ký |
| 11 | Initial Attach ở thành phố khác | eNB-5 | UE bật lại ở City 2, với GUTI cũ |

Theo Bảng D2-2, story là một đường đi có một nhánh rẽ ở case 2. Bảng chỉ có 11 dòng, mỗi case một dòng. Nhưng case 4 kết thúc ở connected còn case 5 bắt đầu ở idle, và năm chỗ khác cũng lệch như vậy. Story lấp các chỗ đó bằng **chặng nối**: UE lặp lại case 3 để về idle, hoặc lặp lại case 4 để sang connected, tại chỗ nó đang đứng. Bảng D2-7 ở mục D.2.4 nêu đủ các chặng nối. Vị trí cụ thể của từng case, ví dụ handover từ eNB-1 sang eNB-2, là lựa chọn của tôi để bản đồ kể được chuyện bằng ít eNB nhất. Anh có thể đổi mà không ảnh hưởng tới biến thể nào: file biến thể không chứa tên eNB của bản đồ.

File `topology-4g.yaml` ghi ba thứ: node, vùng và hành trình. Lược đồ của file nằm ở mục Z.2.10. Ví dụ rút gọn:

```yaml
generation: 4g
grid: {cols: 52, rows: 32}
areas:
  - {key: city1, label: City 1, cells: [0, 0, 30, 32]}
  - {key: ta1,   label: TA1,    cells: [1, 16, 15, 31], parent: city1}
nodes:
  - {key: enb1, lifeline: enb, label: eNB-1, at: [4, 18], area: ta1}
  - {key: mme1, lifeline: mme, label: MME-1, at: [24, 10], area: city1}
links:
  - {from: enb1, to: mme1, interface: S1-MME}
  - {from: enb1, to: enb2, interface: X2, only_for: [4g/6b], hidden: true}
ue:
  start: {at: enb1, state: {emm: EMM-DEREGISTERED, ecm: ECM-IDLE, rrc: RRC-IDLE}}
  tai_list: [ta1, ta2]
```

Vị trí được ghi theo ô lưới, không theo điểm ảnh. Lưới có 52 cột và 32 hàng, và node nằm ở giữa ô. Màn hình Home tự co giãn lưới theo kích thước cửa sổ. Trường `lifeline` nối node của bản đồ với từ vựng ở mục D.1.3, để một node trên bản đồ và một lifeline trên diagram dùng cùng tên và cùng biểu tượng.

### D.2.2 Topology của 5GS

Bản đồ 5GS kể cùng câu chuyện trên cùng địa lý. Mục này nêu điểm giữ nguyên và điểm đổi.

Nguyên tắc: hai thành phố, bốn vùng và năm trạm giữ nguyên vị trí. Người xem bật công tắc 4G và 5GS thấy cùng một bản đồ với các node khác tên. Cách này giúp so sánh: cùng một chỗ trên màn hình, MME thành AMF.

Hình D2-2 vẽ topology của 5GS. Cách đọc: giống Hình D2-1; ba ô "SBI" nối bằng nét đậm là một đường ngang chạy qua ba khung.

**Hình D2-2 – Topology của 5GS**

```mermaid
flowchart LR
  subgraph C1["City 1"]
    subgraph RA["Registration Area: TA1 và TA2"]
      G1["gNB-1"]
      G2["gNB-2"]
      G3["gNB-3"]
    end
    subgraph T3["TA3"]
      G4["gNB-4"]
    end
    U1["UPF-1"]
    SM1["SMF-1"]
    A1["AMF-1"]
    B1["SBI"]
  end
  subgraph SH["Dùng chung"]
    PF["PCF"]
    B0["SBI"]
    UD["UDM"]
    AU["AUSF"]
  end
  subgraph C2["City 2"]
    subgraph T4["TA4"]
      G5["gNB-5"]
    end
    B2["SBI"]
    A2["AMF-2"]
    SM2["SMF-2"]
    U2["UPF-2"]
  end
  G1 --- A1
  G2 --- A1
  G3 --- A1
  G4 --- A1
  G1 -.-|"Xn"| G2
  G3 -.-|"Xn"| G4
  G1 --- U1
  G2 --- U1
  G3 --- U1
  G4 --- U1
  SM1 --- U1
  A1 --- B1
  SM1 --- B1
  B1 === B0
  B0 === B2
  PF --- B0
  UD --- B0
  AU --- B0
  B2 --- A2
  B2 --- SM2
  G5 --- A2
  G5 --- U2
  SM2 --- U2
```

Theo Hình D2-2, các network function không được nối từng đôi. SBI là một đường chạy qua ba khung, và mỗi network function nối vào đường đó. UDM, AUSF và PCF đặt giữa hai thành phố, như HSS và PCRF ở Hình D2-1. Đây là cách vẽ đúng với kiến trúc dịch vụ của 5GC, và giữ cho bản đồ không rối. Bốn loại đường được vẽ riêng: N2 từ gNB tới AMF, N3 từ gNB tới UPF, N4 từ SMF tới UPF, và Xn giữa hai cặp gNB. Đường Xn ẩn, chỉ hiện khi mở 6b hoặc 8b. NRF không có trong hình, vì nó ẩn theo mặc định. Khi được bật, nó nằm trong khung "Dùng chung", giữa đường SBI và UDM.

Bảng D2-3 đặt phần tử của hai bản đồ cạnh nhau. Cách đọc: mỗi dòng là một vị trí trên bản đồ; cột cuối nêu điểm khác đáng chú ý.

**Bảng D2-3 – Phần tử tương ứng giữa bản đồ 4G và bản đồ 5GS**

| Bản đồ 4G | Bản đồ 5GS | Điểm khác |
|---|---|---|
| eNB-1 đến eNB-5 | gNB-1 đến gNB-5 | Cùng vị trí |
| TA1 đến TA4 | TA1 đến TA4 | Cùng vùng |
| TAI list gồm TA1 và TA2 | Registration Area gồm TA1 và TA2 | Đổi tên gọi |
| MME-1, MME-2 | AMF-1, AMF-2 | Phần quản lý phiên tách sang SMF |
| S-GW và P-GW, phần control plane | SMF-1, SMF-2 | Một node thay cho hai |
| S-GW và P-GW, phần user plane | UPF-1, UPF-2 | Một node thay cho hai |
| HSS | UDM và AUSF | Xác thực tách thành node riêng |
| PCRF | PCF | Thêm chính sách về truy nhập và di động |
| Không có | NRF | Chỉ hiện khi người xem bật; mặc định ẩn |
| Hai đường X2 | Hai đường Xn | Cùng vị trí |
| Đường S10 giữa hai MME | Đường SBI chạy qua hai thành phố | Chuyển UE context đi trên SBI |

Theo Bảng D2-3, phần lớn ánh xạ là một-một. Hai chỗ lệch là phần lõi gói: 4G có hai node cho mỗi mặt phẳng, 5GS có một. Bảng này cũng là dữ liệu: màn hình Home dùng nó để giữ vị trí của node khi chuyển công tắc, và chế độ so sánh ở mục E.3.7 dùng nó để đặt lifeline cạnh nhau. Trên bản đồ, S-GW đứng ở chỗ của SMF, và P-GW đứng ở chỗ của UPF.

Bảng D2-8 nêu vị trí của từng node. Cách đọc: "trái", "giữa" và "phải" là vị trí trong khung của dòng đó; hàng 1 ở trên cùng.

**Bảng D2-8 – Vị trí của node trên bản đồ**

| Khung | Hàng | 4G | 5GS |
|---|---|---|---|
| City 1 | 2, node lõi | Trái P-GW-1, giữa S-GW-1, phải MME-1 | Trái UPF-1, giữa SMF-1, phải AMF-1 |
| Dùng chung | 1 | PCRF | PCF |
| Dùng chung | 2, node lõi | HSS | UDM, rồi AUSF ngay dưới |
| City 2 | 2, node lõi | Trái MME-2, giữa S-GW-2, phải P-GW-2 | Trái AMF-2, giữa SMF-2, phải UPF-2 |
| City 1 | 3, trạm | eNB-1 và eNB-2 ở TA1, eNB-3 ở TA2 | gNB-1 và gNB-2 ở TA1, gNB-3 ở TA2 |
| City 1 | 4, trạm | eNB-4 ở TA3, ngay dưới TA2 | gNB-4 ở TA3, ngay dưới TA2 |
| City 2 | 3, trạm | eNB-5 ở TA4 | gNB-5 ở TA4 |

Theo Bảng D2-8, node giữ chỗ và đổi tên khi người xem đổi công tắc. TA3 nằm dưới TA2, nên ở case 10 UE đi thẳng từ trạm 3 ra ngoài mà không băng qua TA3. Mermaid tự xếp vị trí, nên Hình D2-1 và Hình D2-2 chỉ đúng về nhóm và đường nối; vị trí theo Bảng D2-8. Toạ độ ô lưới nằm trong hai file topology, và hai thế hệ dùng cùng các ô.

Hành trình của UE ở 5GS giống Bảng D2-2, với tên procedure của 5GS. Có một điểm khác về nội dung, đã ghi ở Bảng A5-3: case 1 của 5GS gồm hai biến thể P1, là 1a cho đăng ký và 1b cho phiên dữ liệu đầu tiên. Hotspot của case 1 trên bản đồ 5GS vì vậy mở ra hai bước của story thay vì một.

### D.2.3 Trạng thái UE và mã màu

Biểu tượng của UE trên bản đồ đổi theo trạng thái. Đây là cách story cho thấy kết quả của mỗi case mà không cần mở diagram. Mục này nêu các trạng thái, cách chuyển giữa chúng, và cách hiển thị.

Ở 4G, story dùng ba tổ hợp của ba chiều trạng thái ở Bảng D1-6. Hình D2-3 vẽ các tổ hợp và các case gây chuyển. Cách đọc: mỗi ô là một tổ hợp; số trên mũi tên là số case.

**Hình D2-3 – Trạng thái của UE và các case gây chuyển, ở 4G**

```mermaid
stateDiagram-v2
  state "Off: EMM-DEREGISTERED" as OFF
  state "Connected: EMM-REGISTERED, ECM-CONNECTED" as CON
  state "Idle: EMM-REGISTERED, ECM-IDLE" as IDL
  [*] --> OFF
  OFF --> CON : case 1 và 11
  CON --> OFF : case 2 và 10
  IDL --> OFF : case 2 và 10
  CON --> IDL : case 3
  IDL --> CON : case 4
  IDL --> IDL : case 5, 7 và 9
  CON --> CON : case 6 và 8
```

Theo Hình D2-3, mỗi case là một cạnh của đồ thị. Hình này cũng là một phép kiểm. Mục D.1.5 đã nêu phép kiểm bên trong một biến thể: các bước đổi trạng thái phải dẫn từ `before` tới `after`. Phép kiểm ở mức story thêm một điều: cặp `before` và `after` của mỗi biến thể phải là một cạnh của đồ thị này, mang đúng số case của biến thể. Một biến thể của case 3 mà có `after` là connected sẽ bị báo lỗi khi build. 5g/1b là ngoại lệ, nêu ở mục D.2.4.

Case 5 và case 9 là vòng tự nối trên trạng thái idle, nhưng UE có sang connected trong chốc lát. Hành vi đó nằm bên trong biến thể, qua các step loại `state`; đồ thị của story chỉ ghi điểm đầu và điểm cuối.

File `states.yaml` khai các tổ hợp và cách hiển thị. Lược đồ của file nằm ở mục Z.2.10. Bảng D2-4 nêu đề xuất. Cách đọc: mỗi trạng thái có ba dấu hiệu, để người không phân biệt được màu vẫn đọc được.

**Bảng D2-4 – Trạng thái của UE và cách hiển thị**

| Khoá | Tổ hợp ở 4G | Tổ hợp ở 5GS | Màu | Hình dạng | Nhãn |
|---|---|---|---|---|---|
| `off` | EMM-DEREGISTERED | RM-DEREGISTERED | Xám | Viền đứt, không tô | Off |
| `connected` | EMM-REGISTERED, ECM-CONNECTED, RRC-CONNECTED | RM-REGISTERED, CM-CONNECTED, RRC_CONNECTED | Xanh lá | Tô đặc, có sóng | Connected |
| `idle` | EMM-REGISTERED, ECM-IDLE, RRC-IDLE | RM-REGISTERED, CM-IDLE, RRC_IDLE | Xanh dương | Tô đặc, không có sóng | Idle |
| `inactive` | Không có | RM-REGISTERED, CM-CONNECTED, RRC_INACTIVE | Tím | Tô nửa, có sóng nét đứt | Inactive |

Theo Bảng D2-4, màu không bao giờ là dấu hiệu duy nhất. Hình dạng và nhãn chữ lặp lại cùng thông tin. Đây là điều kiện của yêu cầu QR-09 về accessibility. Mã màu cụ thể thuộc theme của giao diện, ở mục E.1.5; `states.yaml` chỉ ghi tên màu theo vai trò.

Đoạn dưới đây là bốn dòng của Bảng D2-4 ở dạng file:

```yaml
states:
  off:
    label: "Off"
    color: state-off
    shape: dashed_outline
    when: {4g: {emm: EMM-DEREGISTERED}, 5g: {rm: RM-DEREGISTERED}}
  connected:
    label: Connected
    color: state-connected
    shape: solid_wave
    when:
      4g: {emm: EMM-REGISTERED, ecm: ECM-CONNECTED, rrc: RRC-CONNECTED}
      5g: {rm: RM-REGISTERED, cm: CM-CONNECTED, rrc: RRC_CONNECTED}
  idle:
    label: Idle
    color: state-idle
    shape: solid
    when:
      4g: {emm: EMM-REGISTERED, ecm: ECM-IDLE, rrc: RRC-IDLE}
      5g: {rm: RM-REGISTERED, cm: CM-IDLE, rrc: RRC_IDLE}
  inactive:
    label: Inactive
    color: state-inactive
    shape: half_wave
    when:
      5g: {rm: RM-REGISTERED, cm: CM-CONNECTED, rrc: RRC_INACTIVE}
```

Trong file, `color` là tên token của theme, không phải mã màu, và `shape` nhận một trong bốn giá trị ứng với cột "Hình dạng". Trạng thái `inactive` chỉ có khoá `5g`, vì 4G không có tổ hợp này.

Cùng các khoá này được dùng ở ba nơi: biểu tượng UE trên bản đồ, dải before và after của màn hình Scenario, và badge trạng thái trên lifeline. Người xem học bộ ký hiệu một lần.

### D.2.4 Hotspot của case và điều hướng

Hotspot là điểm bấm của một case trên bản đồ. Mục này nêu hotspot chứa gì, và đường đi từ bản đồ tới một diagram.

Mỗi case có một hotspot, đặt tại nơi case xảy ra theo Bảng D2-2. Hotspot là một nhãn có số và tên case, ví dụ "3 S1 Release". Với case có di chuyển, hotspot nằm trên mũi tên giữa hai trạm. Nhiều case ở cùng một trạm thì xếp thành danh sách dưới trạm đó. Ví dụ trong file topology:

```yaml
points:
  - {key: edge-city1, at: [32, 18]}   # một điểm trên đường đi, không phải node
hotspots:
  - {case: 3, at: enb1, label: S1 Release}
  - {case: 6, path: [enb1, enb2], label: Handover}
  - {case: 8, path: [enb3, enb4], label: Handover kèm TAU, tai_list: [ta3]}
  - {case: 10, path: [enb3, edge-city1], label: Rời City 1}
```

Trường `tai_list` nêu danh sách vùng mới của UE, khi case thay danh sách cũ. Ba case có trường này: case 8 cho TA3, case 9 cho TA1 và TA2, và case 11 cho TA4.

Hình D2-4 vẽ đường điều hướng. Cách đọc: đi từ trên xuống; hình thoi là điểm rẽ theo số biến thể của case.

**Hình D2-4 – Điều hướng từ bản đồ Home tới màn hình Scenario**

```mermaid
flowchart TD
  H["Bản đồ Home, ở chế độ 4G hoặc 5GS"]
  K["Người xem bấm hotspot của một case"]
  P["Bảng của case: mô tả tình huống, trạng thái trước và sau, danh sách biến thể"]
  Q{"Case có một biến thể?"}
  V["Người xem chọn biến thể"]
  S["Màn hình Scenario của biến thể, ở màn hình đầu tiên"]
  B["Nút quay lại: về bản đồ, hotspot đó còn được chọn"]
  H --> K
  K --> P
  P --> Q
  Q -->|"Có"| S
  Q -->|"Không"| V
  V --> S
  S --> B
  B --> H
```

Theo Hình D2-4, luôn có một bảng của case ở giữa bản đồ và diagram. Bảng này ngắn. Nó cho người xem ngữ cảnh trước khi thấy một diagram dài: UE đang ở đâu, vì sao procedure này chạy, và nó kết thúc ở trạng thái nào. Với case có một biến thể, bảng có một nút duy nhất để mở diagram.

Bảng D2-5 nêu những gì bảng của case hiện cho mỗi biến thể. Cách đọc: cột "Nguồn" là nơi dữ liệu đến từ.

**Bảng D2-5 – Thông tin của một biến thể trong bảng của case**

| Thông tin | Ví dụ | Nguồn |
|---|---|---|
| Tên và mô tả ngắn | "S1 Release do eNB khởi tạo" | `title` và `summary` của biến thể |
| Luồng chính hay luồng phụ | Biến thể P1 đứng đầu và được đánh dấu là luồng của story | `scope` |
| Trạng thái trước và sau | Connected sang Idle | `before`, `after` |
| Số màn hình | 1 | Số phần tử của `screens` |
| Tình trạng bằng chứng | "Có trace: 5 trên 6 bước có gói" hoặc "Chưa có trace" | `evidence/index.json` |
| Nhãn nhóm | "RRC_INACTIVE", khi có | Biến thể thuộc nhóm ở mục D.2.5 |

Theo Bảng D2-5, tình trạng bằng chứng hiện ngay ở bảng của case. Người xem biết trước biến thể nào có popup mở được. Giá trị `scope` không được hiện bằng chữ P1, P2, P3; đó là thuật ngữ của kế hoạch làm việc. Người xem chỉ thấy biến thể nào thuộc luồng của story.

Ngoài việc bấm hotspot, Home có một chế độ "đi theo story". Ở chế độ này, người xem bấm tới và lui; bản đồ đi qua các case theo thứ tự của Bảng D2-2, di chuyển biểu tượng UE và đổi màu của nó. Mỗi chặng có nút mở biến thể P1 của case đó. Chế độ này phục vụ đào tạo: người hướng dẫn kể cả câu chuyện trong vài phút trước khi đi sâu vào một case.

Lời kể của một case có di chuyển nêu trạm và vùng của UE, vì đó là lý do UE phải báo hay không. Không có hai điều này, case 7 và case 9 đọc gần như nhau.

Thứ tự của story được khai trong `story.yaml`, dưới dạng một danh sách chặng. Nhánh rẽ ở case 2 được khai tường minh: sau case 2, story có một chặng quay lại case 1.

Cùng cách đó nối các case có trạng thái không khớp. Một chặng nối không có `variants`; nó dùng lại các biến thể mà case của nó đã khai ở chặng trước, và `note` là lời kể của nó. Case 11 cũng có `note`, dù nó có `variants`: câu này kể đoạn đường giữa hai thành phố, nơi UE không có sóng và được tắt máy. Bảng D2-7 liệt kê bảy chặng nối. Cách đọc: cột "Giữa" là hai case mà chặng đứng giữa.

**Bảng D2-7 – Bảy chặng nối của story**

| Giữa | Trạng thái lệch | Chặng nối | UE đứng ở |
|---|---|---|---|
| Case 2 và 3 | off, cần connected | Case 1. Đây là cách kể gọn; UE thật thường vào lại bằng số tạm, như 1d | eNB-1 |
| Case 4 và 5 | connected, cần idle | Case 3 | eNB-1 |
| Case 5 và 6 | idle, cần connected | Case 4 | eNB-1 |
| Case 6 và 7 | connected, cần idle | Case 3 | eNB-2 |
| Case 7 và 8 | idle, cần connected | Case 4 | eNB-3 |
| Case 8 và 9 | connected, cần idle | Case 3 | eNB-4 |
| Case 9 và 10 | idle, cần connected | Case 4 | eNB-3 |

Theo Bảng D2-7, hành trình đầy đủ có mười tám chặng: 11 case và bảy chặng nối. Chặng nối không thêm biến thể nào phải soạn. Nó diễn tại chỗ UE đang đứng, không tại hotspot của case được lặp lại.

Lệnh build kiểm hành trình của từng thế hệ. Có năm luật, và cả năm cho lỗi:

- **Tham chiếu.** Mỗi biến thể trong `journey` có file. Biến thể đầu của một chặng thuộc đúng case của chặng. Một chặng nối chỉ lặp lại một case đã được kể.
- **Trạng thái.** `after` của một biến thể bằng `before` của biến thể kế tiếp, ở mọi chiều của Bảng D1-6. Một thế hệ không có biến thể ở một chặng thì bỏ qua chặng đó.
- **Chỗ của UE.** Mỗi case bắt đầu tại trạm mà case trước kết thúc. Khi UE ở ngoài vùng phủ, nó có thể hiện ra ở bất kỳ trạm nào.
- **Vùng của UE.** Sau mỗi case, vùng của trạm nằm trong danh sách vùng của UE.
- **Bản đồ.** Mỗi case có đúng một hotspot. Mỗi đường nối đúng với hai loại node ở hai đầu. Đường gấp khúc và đường SBI nằm trong lưới.

Luật về cạnh của đồ thị nằm ở mục D.2.3. Luật về chỗ và luật về vùng bắt được lỗi mà luật về trạng thái không thấy, ví dụ case 8 đứng trước case 7.

Ví dụ dưới đây rút gọn phần `cases`, và có đủ `journey`. Lược đồ nằm ở mục Z.2.10:

```yaml
cases:
  - no: 1
    title: {4g: Initial Attach, 5g: Initial Registration}
    story: UE A bật máy trong vùng của eNB-1 và đăng ký vào mạng lần đầu.
  - no: 2
    title: {4g: Detach, 5g: Deregistration}
    story: UE A tắt máy. Mạng xoá trạng thái đăng ký của nó.
  - no: 3
    title: {4g: S1 Release, 5g: AN Release}
    story: UE A ngừng dùng dữ liệu một lúc. Trạm gốc xin giải phóng kết nối.
journey:
  - {case: 1, variants: {4g: [4g/1a], 5g: [5g/1a, 5g/1b]}}
  - {case: 2, variants: {4g: [4g/2a], 5g: [5g/2a]}}
  - {case: 1, note: UE A bật máy lại; story quay về luồng chính}
  - {case: 3, variants: {4g: [4g/3a], 5g: [5g/3a]}}
  - {case: 4, variants: {4g: [4g/4a], 5g: [5g/4a]}}
  - {case: 3, note: UE A lại ngừng dùng dữ liệu và về idle}
  - {case: 5, variants: {4g: [4g/5a], 5g: [5g/5a]}}
  - {case: 4, note: UE A lại có dữ liệu và sang connected}
  - {case: 6, variants: {4g: [4g/6a], 5g: [5g/6a]}}
  - {case: 3, note: UE A lại ngừng dùng dữ liệu và về idle}
  - {case: 7, variants: {4g: [4g/7a], 5g: [5g/7a]}}
  - {case: 4, note: UE A lại có dữ liệu và sang connected}
  - {case: 8, variants: {4g: [4g/8a], 5g: [5g/8a]}}
  - {case: 3, note: UE A lại ngừng dùng dữ liệu và về idle}
  - {case: 9, variants: {4g: [4g/9a], 5g: [5g/9a]}}
  - {case: 4, note: UE A có dữ liệu trên đường rời thành phố}
  - {case: 10, variants: {4g: [4g/10a], 5g: [5g/10a]}}
  - case: 11
    variants: {4g: [4g/11a], 5g: [5g/11a, 5g/1b]}
    note: Trên đường tới City 2, UE A không có sóng và được tắt máy.
exceptions:
  - {variant: 5g/1b, reason: "Case 1 của 5GS có hai phần; 1b chạy khi UE đã connected"}
  - {variant: 4g/5b, reason: "Nhánh phụ: periodic TAU có Active Flag kết thúc ở connected"}
```

File có ba phần. `cases` giữ tiêu đề và lời kể của từng case. `journey` là danh sách chặng; một case có thể xuất hiện nhiều lần, theo Bảng D2-7. `exceptions` khai các biến thể có cạnh trạng thái nằm ngoài đồ thị, kèm lý do, để phép kiểm ở Bảng D6-3 không báo lỗi. Tới nay chỉ 5g/1b cần ngoại lệ; dòng 4g/5b là ví dụ cho lúc biến thể đó có nội dung.

### D.2.5 RRC_INACTIVE trên bản đồ

Anh đã chốt ở Q11 rằng RRC_INACTIVE có màn hình riêng. Bốn biến thể 3c, 4c, 4d và 7b thuộc nhóm này. Mục này nêu cách nhóm đó xuất hiện trên bản đồ, vốn kể một story không có RRC_INACTIVE.

Giải pháp là không thêm case thứ 12. Story vẫn có 11 case. RRC_INACTIVE xuất hiện như một lối rẽ ở ba case đã có. Hình D2-5 vẽ đồ thị trạng thái của 5GS, có thêm trạng thái thứ tư. Cách đọc: giống Hình D2-3; nhãn trên mũi tên nét mới là mã biến thể.

**Hình D2-5 – Trạng thái của UE ở 5GS, có RRC_INACTIVE**

```mermaid
stateDiagram-v2
  state "Off" as OFF
  state "Connected" as CON
  state "Idle" as IDL
  state "Inactive: CM-CONNECTED, RRC_INACTIVE" as INA
  [*] --> OFF
  OFF --> CON : case 1 và 11
  CON --> OFF : case 2 và 10
  IDL --> OFF : case 2 và 10
  CON --> IDL : case 3, biến thể 3a và 3b
  IDL --> CON : case 4, biến thể 4a và 4b
  IDL --> IDL : case 5, 7a và 9
  CON --> CON : case 6 và 8
  CON --> INA : case 3, biến thể 3c
  INA --> CON : case 4, biến thể 4c và 4d
  INA --> INA : case 7, biến thể 7b
```

Theo Hình D2-5, trạng thái inactive song song với idle: UE vào nó từ connected, ra khỏi nó về connected, và có thể đổi cell khi đang ở trong nó. Ba case 3, 4 và 7 vì vậy có hai nhánh ở 5GS: nhánh qua idle và nhánh qua inactive.

Bảng D2-6 nêu cách bản đồ thể hiện nhóm này. Cách đọc: mọi dòng chỉ áp dụng khi công tắc ở 5GS.

**Bảng D2-6 – RRC_INACTIVE trên bản đồ Home của 5GS**

| Phần tử | Cách thể hiện |
|---|---|
| Hotspot của case 3, 4 và 7 | Có thêm một dấu nhỏ màu của trạng thái inactive, báo rằng case có biến thể RRC_INACTIVE |
| Bảng của case | Các biến thể RRC_INACTIVE nằm trong một nhóm riêng, có tiêu đề và một câu giải thích trạng thái này. Nhóm được khai ở `branches` của `story.yaml` |
| Biểu tượng UE | Dùng dòng `inactive` của Bảng D2-4 khi người xem đang ở nhánh inactive |
| RAN-based Notification Area | Một vùng viền đứt bao gNB-1 và gNB-2, bật và tắt được; mặc định tắt |
| Chế độ đi theo story | Đi theo nhánh idle; có một nút "xem nhánh RRC_INACTIVE" ở case 3 |
| Bản đồ 4G | Không có phần tử nào ở trên |

Theo Bảng D2-6, vùng RNA là phần tử duy nhất được thêm vào bản đồ. Nó cần cho biến thể 7b: UE ở trạng thái inactive đổi cell, và việc có báo cho mạng hay không phụ thuộc cell mới nằm trong hay ngoài RNA. Tôi đặt RNA gồm gNB-1 và gNB-2, để việc đi từ gNB-2 sang gNB-3 ở case 7 ra khỏi RNA và gây RNA Update.

**Phần đã có và phần chờ nội dung.** Theo ADR-PSIM-092, điểm ST-5, nhóm riêng trong bảng của case có từ R1, dù bốn biến thể của nó còn đang soạn. Dấu ở hotspot, biểu tượng ở trạng thái inactive, vùng RNA và nút "xem nhánh RRC_INACTIVE" chờ tới khi các biến thể 3c, 4c, 4d và 7b có nội dung.

Có một điểm về tính trung thực của story cần nói rõ. Nhánh inactive không có trong tài liệu gốc về 11 case; nó là phần mở rộng của dự án cho 5GS. Bảng của case ghi điều đó bằng một câu, để người xem không nghĩ rằng story 4G thiếu một phần.

Mục A.5.6 và mục C.7.3 đã ghi một giới hạn: trace mạng lõi thấy rất ít về RRC_INACTIVE. Trên bản đồ, điều này thành một hệ quả thấy được: các biến thể của nhóm này thường hiện "Chưa có trace" hoặc có ít bước có gói. Đó là thông tin đúng, và bảng của case có một dòng giải thích lý do.

Tóm lại, story là một hành trình của một UE qua hai thành phố, khai bằng dữ liệu: topology, đồ thị trạng thái và danh sách chặng. Bản đồ 5GS giữ nguyên địa lý của bản đồ 4G và thêm một trạng thái. Đồ thị trạng thái vừa là thứ người xem thấy, vừa là phép kiểm cho nội dung. Chương D.5 tiếp theo, theo thứ tự tạo, mô tả Message Spec Catalog, nguồn của tab Spec trong popup.
