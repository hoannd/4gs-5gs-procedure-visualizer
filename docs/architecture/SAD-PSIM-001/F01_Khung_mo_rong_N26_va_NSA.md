# Giải pháp kiến trúc chi tiết — Extension Pack, N26, NSA option 3x

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Extension Pack, N26, NSA option 3x |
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
| Part | 37 of 50 |
| Sections In This Part | §F.1.1 đến §F.2.5 |
| Depends On | C05, C06, C07, D01 |
| Creation Order | 43 of 50 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của part | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Không đổi nội dung; đồng bộ phiên bản với cả bộ, theo PROP-FM-001 §7.4 | D-2 | — |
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
| 1.19 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | K-07, K-09, K-10 | Platform Architect (Hoan) |
| 1.20 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-016, 017, 019, 020, 024, 025 | Platform Architect (Hoan) |
| 1.21 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## F.1 Khung Extension Pack

Band F mô tả bảy miền nội dung mà Anh đã đưa vào phạm vi ở Q10: N26 interworking, NSA option 3x, roaming, slicing, non-3GPP access, IMS cùng VoNR, và charging. Chương này mở band bằng cái khung chung: một miền được đóng gói thành gì, cắm vào lõi ở đâu, và khi nào được coi là xong. Năm chương sau đi vào từng miền.

Quyết định AD-15 là nền của band: adapter, signature, scenario và Spec Entry là dữ liệu, nên thêm một miền là thêm dữ liệu. Yêu cầu FR-16 nói cùng điều đó ở dạng kiểm được: thêm một miền không sửa mã lõi. Chương này cũng nói thẳng chỗ nào yêu cầu đó giữ được trọn vẹn, và chỗ nào cần thêm một ít mã ở rìa.

Về trạng thái của nội dung trong band F, có một điều cần đặt rõ ngay từ đầu. Anh đã duyệt X-4: story của bảy miền do tôi đề xuất, rồi Anh duyệt. Vì vậy mọi story, mọi danh sách biến thể, và mọi bản đồ trong band này mang nhãn **Đề xuất — chờ duyệt**. Chúng chưa phải là phạm vi đã chốt. Band F cũng nông hơn band D một bậc, có chủ ý: nó nêu phạm vi, lifeline, cách tương quan, cách giải mã và nhu cầu trace của từng miền. Bảng bước chi tiết của từng biến thể, ở mức của chương D.3 và D.4, được viết khi miền đó được xếp lịch và story của nó đã được Anh duyệt.

Về bằng chứng: tên field và mã message mang nhãn **Đã kiểm** được đối chiếu với tshark 4.2.2 trong môi trường soạn thảo. Mô tả procedure dựa trên hiểu biết của tôi về các spec của 3GPP; số clause cần được đối chiếu lại khi biên soạn, theo quy trình ở mục D.6.4.

### F.1.1 Thành phần của một Extension Pack

Mục này nêu một Extension Pack gồm những file nào, và chúng nằm ở đâu trong kho nội dung.

Một Extension Pack là một tập dữ liệu có tên, có phiên bản, và cài được độc lập. Nó dùng đúng bố cục của pack lõi ở mục D.1.1: phần scenario nằm ở `content/scenario-packs/<tên pack>/`, cạnh thư mục `core`. Các phần khác nằm ở các cây anh em, dưới cùng tên pack. Bảng F1-1 liệt kê các thành phần. Cách đọc: cột "Bắt buộc" cho biết một pack tối thiểu cần gì.

**Bảng F1-1 – Thành phần của một Extension Pack**

| Thành phần | Nằm ở | Nội dung | Bắt buộc |
|---|---|---|---|
| Bản khai | `content/scenario-packs/<pack>/pack.yaml` | Tên, phiên bản, phiên bản lõi tối thiểu, pack phụ thuộc, danh sách những gì pack thêm | Có |
| Story và bản đồ | `…/<pack>/story/` | Các case của miền; topology; hotspot | Có |
| Scenario | `…/<pack>/<gen>/…` | Biến thể, màn hình, bước, theo DSL của chương D.1 | Có |
| Loại lifeline | `…/<pack>/lifelines.yaml` | Loại node mới, ví dụ N3IWF hoặc P-CSCF | Khi miền có node mới |
| Signature | `content/signatures/<pack>/` | Signature của các họ mới, và failure signature | Có |
| Adapter | `content/adapters/<pack>/` | Bảng field, cách đặt `msg_type`, cách lấy định danh, của giao thức mới | Khi miền có giao thức mới |
| Luật tương quan | `content/adapters/correlation/<pack>/` | Loại định danh mới; luật liên kết mới | Khi miền có định danh mới |
| Spec Entry | `content/spec-catalog/<pack>/` | Cấu trúc theo spec của các message mới | Có |
| Danh mục riêng tư | `content/adapters/<pack>/privacy.yaml` | Field mang định danh cần thay, theo mục C.9.2 | Khi miền có định danh mới |
| Phần thêm của profile Wireshark | `content/adapters/<pack>/wireshark/` | Preference, giao thức cần bật, luật Decode As | Khi cần |
| Golden trace và nhãn | Kho của phép thử | Theo mục G.3.2 | Có |

Theo Bảng F1-1, một pack nhỏ nhất gồm năm thứ: bản khai, story, scenario, signature và Spec Entry. Pack của slicing gần với mức đó, vì nó chỉ dùng giao thức đã có adapter. Pack của IMS ở đầu kia: nó thêm giao thức, node, định danh, và cả nhu cầu giải mã.

Bản khai là thứ lõi đọc đầu tiên. Ví dụ dưới đây là bản khai tôi đề xuất cho pack của N26.

```yaml
pack: n26
prefix: n26                          # tiền tố của mã biến thể, ví dụ iw/n26.1a
title: N26 interworking giữa 5GS và EPS
version: 0.1.0
requires:
  core: ">=2.0"
  packs: []
adds:
  generations: [iw]                  # thế hệ mới cho procedure nằm giữa hai hệ
  interfaces: [N26]
  lifeline_types: [smf_pgwc, upf_pgwu, hss_udm]
  adapters: []                       # dùng lại gtpv2, s1ap, ngap, nas-eps, nas-5gs, sbi
  msg_types:
    - gtpv2.ContextRequest
    - gtpv2.ContextResponse
    - gtpv2.ContextAcknowledge
    - gtpv2.ForwardRelocationRequest
    - gtpv2.ForwardRelocationResponse
    - gtpv2.ForwardRelocationCompleteNotification
    - gtpv2.ForwardRelocationCompleteAcknowledge
  identifier_kinds: []
  link_rules: [guti-mapping, n26-relocation]
  key_kinds: []
story:
  cases: 4
  map: story/map.yaml
status: proposed                     # Đề xuất — chờ duyệt, theo X-4
```

Bảng F1-2 liệt kê bảy pack. Cách đọc: cột "Release" theo lộ trình ở mục G.4.1; cột "Thêm gì" tóm tắt mức nặng của pack.

**Bảng F1-2 – Bảy Extension Pack đề xuất**

| Pack | Miền của Q10 | Chương | Release | Thêm gì so với lõi |
|---|---|---|---|---|
| `n26` | N26 interworking | F.2 | R3 | Một giao diện; node kết hợp; luật ánh xạ GUTI; dẫn xuất key khi đổi hệ |
| `nsa` | NSA option 3x | F.2 | R3 | Một loại node; các procedure EN-DC của X2AP và S1AP |
| `roaming` | Roaming | F.3 | R4 | Bản đồ hai PLMN; DRA, SEPP; N32; N9 |
| `slicing` | Chi tiết slicing | F.3 | R4 | Ba network function; các service operation của SBI |
| `non3gpp` | Non-3GPP access | F.4 | R4 | Ba giao thức; hai lớp IPsec; một bước giải mã trung gian |
| `ims` | IMS, VoLTE và VoNR | F.5 | R5 | SIP, SDP, RTP; các node IMS; ngữ cảnh cuộc gọi; IPsec trên Gm |
| `charging` | Charging | F.6 | R5 | Các application Diameter về charging; service của CHF |

Theo Bảng F1-2, bảy pack độc lập với nhau, trừ một quan hệ: phần charging ngoại tuyến của IMS cần pack `ims`. Thứ tự release đi từ pack gần lõi nhất tới pack xa nhất. Mỗi pack khai một tiền tố ngắn cho mã biến thể của nó: `roam` cho `roaming`, `slice` cho `slicing`, `n3` cho `non3gpp`, và `chg` cho `charging`; ba pack còn lại dùng chính tên pack.

### F.1.2 Điểm mở rộng: adapter, signature, scenario, spec entry

Mục này nêu một pack cắm vào lõi ở những chỗ nào, và ở mỗi chỗ nó được làm gì.

Hình F1-1 vẽ các điểm mở rộng theo stage của pipeline. Cách đọc: hàng trên là thành phần của pack; hàng dưới là stage hoặc phần của giao diện đọc thành phần đó.

**Hình F1-1 – Extension Pack cắm vào lõi ở đâu**

```mermaid
flowchart TB
  subgraph PACK["Extension Pack"]
    P1["Phần thêm của profile Wireshark"]
    P2["Bước giải mã trung gian, nếu có"]
    P3["Adapter"]
    P4["Luật tương quan"]
    P5["Signature"]
    P6["Scenario và lifeline"]
    P7["Spec Entry"]
    P8["Danh mục riêng tư"]
    P9["Story và bản đồ"]
  end
  subgraph CORE["Lõi"]
    S3["S3 Decipher"]
    S4["S4 Index pass"]
    S5["S5 Correlate"]
    S6["S6 Detect"]
    S7["S7 Bind"]
    S8["S8 Detail pass và privacy filter"]
    UI1["Màn hình Scenario và popup"]
    UI2["Home"]
  end
  P1 --> S4
  P2 --> S3
  P3 --> S4
  P4 --> S5
  P5 --> S6
  P6 --> S7
  P6 --> UI1
  P7 --> UI1
  P8 --> S8
  P9 --> UI2
```

Theo Hình F1-1, mỗi thành phần của pack có đúng một nơi đọc nó. Tám trong chín thành phần là dữ liệu. Thành phần thứ chín, bước giải mã trung gian, là mã, và cần một giải thích riêng.

Bảng F1-3 nêu từng điểm mở rộng. Cách đọc: cột "Không được" là ranh giới giữ cho lõi ổn định.

**Bảng F1-3 – Các điểm mở rộng và ranh giới**

| Điểm mở rộng | Pack được thêm | Không được |
|---|---|---|
| Adapter | Giao thức mới, theo định dạng của chương C.5: bảng field, luật đặt `msg_type`, luật lấy định danh, `txn` và cause | Đổi lược đồ của Message Record; thuộc tính riêng của giao thức đi vào `attrs` |
| Luật giao diện | Tên giao diện mới và luật suy ra nó từ hai đầu, theo Bảng C5-6 | Đổi luật của giao diện lõi |
| Luật tương quan | Loại định danh mới; luật liên kết theo các kiểu của mục C.6.2 | Luật yếu tự gộp hai UE Context |
| Signature | Họ mới; biến thể; failure signature, theo ngôn ngữ của mục C.7.1 | Đổi signature của họ lõi |
| Scenario | Thế hệ, case, biến thể, màn hình; loại lifeline mới | Thêm loại step ngoài sáu loại của mục D.1.4; đổi step id của pack khác |
| Spec Entry | Entry mới, sinh bằng bốn bộ sinh của chương D.5, hoặc viết tay với `kind` là `manual` | Sửa entry của pack khác |
| Danh mục riêng tư | Field cần thay và cách thay | Gỡ một field khỏi danh mục của lõi |
| Profile Wireshark | Preference và giao thức cần bật | Đặt một preference trái với lõi hoặc với pack khác; build báo lỗi khi có xung đột |
| Story | Các case và bản đồ của miền | Sửa story lõi |

Theo Bảng F1-3, pack chỉ thêm, không sửa. Hai pack không sửa được nhau, và không pack nào sửa được lõi. Phần thêm của profile Wireshark được trộn vào profile `psim` khi build; profile kết quả có một mã băm, và mã băm đó đi vào Decode Manifest. Cài thêm một pack vì vậy tạo ra Decode Manifest mới cho trace được giải mã lại, và không đụng tới pack bằng chứng đã có, theo Bảng G2-8.

**Chỗ cần mã.** Yêu cầu FR-16 giữ được cho phần lớn band F, nhưng không cho tất cả. Có hai trường hợp một miền cần hơn dữ liệu:

- **Khung bao mà Wireshark không mở.** Ví dụ ở chương F.4: NAS nằm trong EAP-5G, hoặc nằm trong tunnel ESP. Lõi đã có một hợp đồng cho loại việc này: `nas-decipher` đọc một file PCAPNG, ghi một file PCAPNG dẫn xuất, và ghi một báo cáo, theo mục C.3.5. Tôi đề xuất mở hợp đồng đó thành một điểm mở rộng: một pack được khai một bước dẫn xuất, là một chương trình riêng theo cùng hợp đồng. Stage S3 chạy các bước đã khai theo thứ tự. Mã của bước đó nằm ngoài lõi, trong pack, và là một tiến trình riêng như `nas-decipher`.
- **Phép biến đổi giá trị.** Ví dụ ở chương F.2: 5G-GUTI và GUTI của 4G được ánh xạ sang nhau theo một quy tắc bit. Luật tương quan là dữ liệu, nhưng phép biến đổi là một hàm. Lõi cần có một danh sách hàm biến đổi đặt tên, để luật gọi.

Ngoài hai chỗ đó, lõi cần vài chỗ tổng quát hoá để các pack là dữ liệu thuần. Bảng F1-4 nêu chúng. Cách đọc: đây là việc của lõi, cần làm trước pack đầu tiên; tôi đề xuất làm ở R2.

**Bảng F1-4 – Việc tổng quát hoá của lõi mà band F cần**

| Việc | Hiện trạng trong thiết kế lõi | Cần đổi thành |
|---|---|---|
| Mã thế hệ và mã biến thể | Lược đồ ở Phụ lục Z.2.1 chỉ nhận `4g` hoặc `5g`, và biến thể dạng `6a` | Thêm thế hệ do pack khai, ví dụ `iw`; biến thể có tiền tố pack, ví dụ `iw/n26.1a` |
| Loại định danh | Danh sách ở mục C.6.1 | Sổ đăng ký mở; pack thêm loại mới |
| Loại node và giao diện | Danh sách ở mục C.2.3 và Bảng C5-6 | Sổ đăng ký mở; một node mang được nhiều vai |
| Ngữ cảnh bảo mật NAS của một UE | Một chuỗi cho một hệ | Hai chuỗi, EPS và 5GS, có quan hệ dẫn xuất |
| Ngữ cảnh con của UE | Phiên dữ liệu | Thêm loại do pack khai: cuộc gọi, phiên charging, tunnel IPsec |
| Bước dẫn xuất ở S3 | Chỉ `nas-decipher` | Danh sách bước do pack khai, theo cùng hợp đồng |
| Hàm biến đổi của luật tương quan | Không có | Danh sách hàm đặt tên |
| Lối vào trên Home | Công tắc 4G và 5GS | Thêm mục "Mở rộng", liệt kê các pack đã cài |

Theo Bảng F1-4, dòng đầu là một thay đổi lược đồ, nên cần được quyết định sớm: step id đi vào deep link và vào Evidence Pack. Quy tắc tôi đề xuất giữ nguyên dạng bốn phần của Bảng A5-1, và chỉ nới hai phần đầu. Một bước của pack N26 có đường dẫn như `iw/n26.1a/preparation/s5`. Thay đổi này được ghi ở mục G.5.3.

### F.1.3 Story và bản đồ cho miền mở rộng

Story lõi kể mười một case của một UE qua hai thành phố. Mục này nêu cách bảy miền nối vào story đó, theo X-4.

Nguyên tắc tôi đề xuất: mỗi miền có một story ngắn của riêng nó, kể tiếp về cùng một người dùng, và có bản đồ riêng. Story lõi không bị kéo dài. Lý do: mười một case là một chuỗi đã quen với người học, lấy từ tài liệu của Netmanias; chèn thêm case vào giữa sẽ làm gãy sự tương ứng đó.

Bảng F1-5 nêu story đề xuất cho từng pack. Cách đọc: mỗi dòng là một tình huống đời thường của cùng người dùng; cột cuối là số case đề xuất.

**Bảng F1-5 – Story đề xuất cho bảy miền (Đề xuất — chờ duyệt)**

| Pack | Tình huống | Bản đồ | Số case |
|---|---|---|---|
| `n26` | Người dùng đi giữa vùng có 5G và vùng chỉ có 4G của City 1, khi đang dùng và khi máy nghỉ | City 1 với cả gNB và eNB, mạng lõi có node kết hợp | 4 |
| `nsa` | Người dùng ở một mạng 5G kiểu NSA: máy bám 4G, rồi được thêm nhánh NR | Một eNB, một en-gNB, EPC | 3 |
| `roaming` | Người dùng ra nước ngoài, bật máy ở mạng khách, rồi dùng dữ liệu | Hai PLMN, theo mục F.3.3 | 4 |
| `slicing` | Người dùng có hai slice: một cho dữ liệu thường, một của doanh nghiệp | Bản đồ 5GS của lõi, thêm NSSF, NSSAAF, NSACF | 4 |
| `non3gpp` | Người dùng về nhà và nối qua Wi-Fi | Một điểm Wi-Fi, N3IWF hoặc ePDG, mạng lõi | 4 |
| `ims` | Người dùng đăng ký thoại, gọi đi, nhận cuộc gọi, rồi cúp máy | Bản đồ lõi, thêm vùng IMS | 4 |
| `charging` | Người dùng dùng dữ liệu có hạn mức, và gọi một cuộc được tính cước | Bản đồ lõi, thêm OCS hoặc CHF | 4 |

Theo Bảng F1-5, tổng cộng có 27 case đề xuất. Các chương F.2 đến F.6 chia mỗi case thành biến thể. Con số này là một đề xuất về phạm vi, và là thứ đầu tiên Anh cần duyệt cho mỗi pack: nó quyết định khối lượng biên soạn, mà mục D.6.5 đã để ngoài ước lượng của pack lõi.

Về kỹ thuật, bản đồ của một pack dùng đúng định dạng của chương D.2. Màn hình Home vẽ mọi thứ từ dữ liệu, theo mục E.2.1, nên một bản đồ mới không cần mã mới. Một pack chọn một trong hai cách: phủ thêm node lên bản đồ lõi, hoặc khai một bản đồ riêng. Pack `roaming` cần bản đồ riêng; pack `slicing` chỉ cần phủ thêm.

Người xem tới các story này qua mục "Mở rộng" trên Home. Mỗi pack đã cài là một thẻ. Mở một thẻ dẫn tới bản đồ của pack đó, ở cùng dạng route với Home của lõi.

### F.1.4 Tiêu chí hoàn thành một pack

Mục này định nghĩa khi nào một Extension Pack được coi là xong. Bảng G3-8 đã trỏ tới mục này cho tiêu chí nghiệm thu của R3 đến R5.

Bảng F1-6 là danh sách kiểm. Cách đọc: mọi dòng phải đạt; cột "Kiểm bằng" trỏ tới phép thử hoặc người chịu trách nhiệm.

**Bảng F1-6 – Tiêu chí hoàn thành một Extension Pack**

| # | Tiêu chí | Kiểm bằng |
|---|---|---|
| 1 | Story, bản đồ và danh sách biến thể đã được Anh duyệt, trước khi biên soạn | Quyết định của Owner, theo X-4 |
| 2 | Bản khai hợp lệ; build của nội dung đạt, không có xung đột với lõi và với pack khác | CI của nội dung |
| 3 | Mọi biến thể ở trạng thái "Đã duyệt" | Quy trình ở mục D.6.1 |
| 4 | Mọi field mà adapter dùng có trong bản Wireshark được pin | So với `tshark -G fields`, như Phụ lục Z.1 |
| 5 | Mọi `msg_type` mới có trong sổ tên chuẩn, và có Spec Entry | Bảng G3-6 |
| 6 | Signature đạt các mức của Bảng G3-5 trên golden trace của pack | Mục G.3.3 |
| 7 | Luật tương quan không gộp sai trên golden trace của pack | Mục G.3.3 |
| 8 | Phép quét riêng tư đạt, với các định danh của miền | Bảng G3-2 |
| 9 | Nhu cầu giải mã được ghi rõ: loại key, nguồn key, giới hạn | Tài liệu của pack |
| 10 | Mỗi biến thể qua phép bind thử; có pack bằng chứng ở nơi có trace | Bảng G3-6 |
| 11 | Kết quả của bộ golden lõi không đổi khi pack được cài | Hồi quy của mục G.3.2 |
| 12 | Có công thức tạo trace, hoặc ghi rõ là cần trace thật | Theo mẫu của Phụ lục Z.4 |

Theo Bảng F1-6, tiêu chí 11 là tiêu chí về sự cô lập. Cài một pack không được làm đổi cách lõi nhận ra một Attach. Tiêu chí 1 đứng đầu vì lý do của propose-then-lock: không có giờ biên soạn nào được bỏ ra cho một story chưa được duyệt. Trạng thái "xong, chờ trace" của mục G.3.6 áp dụng cho biến thể của pack như cho biến thể lõi.

Tóm lại, một Extension Pack là dữ liệu có tên và có phiên bản, cắm vào chín điểm của lõi, chỉ thêm và không sửa. Lõi cần tám việc tổng quát hoá để điều đó thành hiện thực, và hai miền cần một ít mã ở rìa. Mỗi pack có story riêng, chờ Anh duyệt, và mười hai tiêu chí để được coi là xong. Chương F.2 áp khung này cho hai pack đầu tiên.

## F.2 N26 interworking và NSA option 3x

Chương này mô tả hai pack của R3. Cả hai nằm ở chỗ story lõi cố ý không đi vào: ranh giới giữa hai thế hệ. Story lõi kể 4G và 5GS như hai câu chuyện song song. Pack `n26` kể việc một UE đi từ hệ này sang hệ kia. Pack `nsa` kể kiểu triển khai 5G mà mạng lõi vẫn là EPC.

Hai pack được xếp vào R3 vì chúng gần lõi nhất: chúng dùng lại toàn bộ adapter của lõi, và không cần lớp giải mã mới. Điều chúng đòi là ở tương quan: một UE Context phải mang được định danh của cả hai hệ.

Mọi story và danh sách biến thể dưới đây là **Đề xuất — chờ duyệt**, theo X-4.

### F.2.1 Procedure trong phạm vi: handover giữa 5GS và EPS, idle mode mobility

Mục này đề xuất các procedure của pack `n26`. Chúng thuộc nhóm "interworking dựa trên N26" của TS 23.502, mục 4.11.1.

Bảng F2-1 nêu bốn case. Cách đọc: mã biến thể dùng thế hệ `iw` của Bảng F1-4; cột "Đặc điểm nhận ra" là discriminator chính.

**Bảng F2-1 – Biến thể đề xuất của pack N26 (Đề xuất — chờ duyệt)**

| Biến thể | Procedure | Đặc điểm nhận ra |
|---|---|---|
| `iw/n26.1a` | Handover từ 5GS sang EPS, UE đang kết nối | `ngap.HandoverType` là `fivegs-to-eps`; Forward Relocation Request từ AMF tới MME |
| `iw/n26.2a` | Handover từ EPS sang 5GS, UE đang kết nối | `s1ap.HandoverType` là `eps-to-5gs`; Forward Relocation Request từ MME tới AMF |
| `iw/n26.3a` | Di chuyển từ 5GS sang EPS khi máy nghỉ: TAU ở MME | TAU Request mang GUTI ánh xạ từ 5G-GUTI; Context Request từ MME tới AMF |
| `iw/n26.4a` | Di chuyển từ EPS sang 5GS khi máy nghỉ: Registration ở AMF | Registration Request kiểu cập nhật do di chuyển, mang 5G-GUTI ánh xạ; Context Request từ AMF tới MME |

Theo Bảng F2-1, hai biến thể đầu là handover, hai biến thể sau là di chuyển khi nghỉ. **Đã kiểm** trong bảng giá trị của tshark 4.2.2: `ngap.HandoverType` có giá trị 1 là `fivegs-to-eps` và 2 là `eps-to-5gs`; `s1ap.HandoverType` có giá trị 5 là `eps-to-5gs` và 6 là `fivegs-to-eps`. Hai field này cho signature một discriminator chắc chắn ngay ở message đầu của handover.

Hình F2-1 vẽ khung của biến thể `iw/n26.1a`. Cách đọc: hình chỉ nêu các message chính trên mạng lõi, theo ba phase; bảng bước đầy đủ được viết khi pack được biên soạn.

**Hình F2-1 – Khung của handover từ 5GS sang EPS qua N26 (Đề xuất — chờ duyệt)**

```mermaid
sequenceDiagram
  participant G as gNB
  participant A as AMF
  participant S as SMF+PGW-C
  participant M as MME
  participant W as S-GW
  participant E as eNB
  Note over G,E: Phase chuẩn bị
  G->>A: Handover Required, loại fivegs-to-eps
  A->>S: Lấy SM context của các PDU session
  S-->>A: SM context, đã ánh xạ sang EPS bearer
  A->>M: Forward Relocation Request, trên N26
  M->>W: Create Session Request
  W-->>M: Create Session Response
  M->>E: Handover Request
  E-->>M: Handover Request Acknowledge
  M-->>A: Forward Relocation Response
  Note over G,E: Phase thực thi
  A->>G: Handover Command
  E->>M: Handover Notify
  M->>A: Forward Relocation Complete Notification
  A-->>M: Forward Relocation Complete Acknowledge
  Note over G,E: Phase hoàn tất
  M->>W: Modify Bearer Request
  W->>S: Modify Bearer Request, trên S5
  S-->>W: Modify Bearer Response
  W-->>M: Modify Bearer Response
  A->>G: UE Context Release Command
```

Theo Hình F2-1, procedure này là họ hàng gần của hai biến thể lõi: `4g/6a`, S1 handover, và `5g/6a`, N2 handover. Nửa nguồn giống N2 handover; nửa đích giống S1 handover; N26 nối hai nửa. Sau handover, UE làm một TAU; các bước của phần đó được chép từ màn hình `tau` của lõi, với nhãn `same_as`, theo quy tắc ở mục D.1.1.

Hai thứ tôi đề xuất để ngoài phạm vi của pack: interworking không có N26, là nhóm procedure khác của cùng mục spec; và EPS fallback cho thoại. Thứ hai thuộc về pack `ims`, vì lý do của nó là một cuộc gọi.

### F.2.2 Giao diện, giao thức và lifeline thêm

Mục này nêu pack `n26` thêm gì vào từ vựng của lõi.

Điểm chính: pack không cần adapter mới. N26 là GTPv2-C giữa MME và AMF. Các message của nó là các message mà S10 dùng giữa hai MME. **Đã kiểm** trong bảng giá trị của tshark 4.2.2: các mã 130 đến 132 là Context Request, Context Response và Context Acknowledge; các mã 133 đến 136 là bốn message Forward Relocation của Hình F2-1. Bảng F2-2 nêu những gì được thêm. Cách đọc: cột "Cách thêm" trỏ tới điểm mở rộng của Bảng F1-3.

**Bảng F2-2 – Những gì pack N26 thêm**

| Thêm | Chi tiết | Cách thêm |
|---|---|---|
| Giao diện N26 | GTPv2-C, hai đầu là MME và AMF | Một luật giao diện |
| Loại lifeline `smf_pgwc` | Node kết hợp SMF và PGW-C: nói SBI, N4, và GTPv2-C trên S5 | Loại lifeline; Topology Map cho node nhiều vai |
| Loại lifeline `upf_pgwu` | Node kết hợp UPF và PGW-U | Như trên |
| Loại lifeline `hss_udm` | Node kết hợp HSS và UDM | Như trên |
| Bảy tên message của GTPv2-C | Theo bản khai ở mục F.1.1 | Sổ tên chuẩn; adapter `gtpv2` đã đọc được |
| Service operation của SBI | Lấy và cập nhật SM context giữa AMF và SMF | Bảng operation của SBI ở mục C.5.4 |
| Discriminator | Hai field `HandoverType`; kiểu đăng ký `nas-5gs.mm.5gs_reg_type`; `nas-eps.emm.guti_type` | Signature |

Theo Bảng F2-2, thứ mới thật sự là node kết hợp. Trong story lõi, một node có một vai: một địa chỉ là SMF, hoặc là P-GW. Ở đây một địa chỉ vừa trả lời SBI vừa trả lời GTPv2-C. Đó là lý do Bảng F1-4 có dòng "một node mang được nhiều vai".

Một màn hình của pack có nhiều lifeline hơn màn hình lõi: hai node RAN, hai node quản lý di động, S-GW, hai node kết hợp, và node thuê bao. Con số đó vượt mức tám lifeline hiện sẵn của Bảng D6-2. Quy tắc ẩn lifeline của mục E.3.2 xử lý việc này: mỗi phase chỉ hiện các node tham gia.

### F.2.3 Tương quan giữa ngữ cảnh EPS và ngữ cảnh 5GS

Đây là phần khó của pack. Story lõi không bao giờ cần biết rằng một IMSI ở phía EPS và một SUPI ở phía 5GS là cùng một người. Mục này nêu các luật nối hai phía.

Bảng F2-3 nêu bốn luật. Cách đọc: cột "Độ mạnh" theo thang của mục C.6.2; cột "Kiểu" cho biết luật dùng kiểu có sẵn hay cần kiểu mới.

**Bảng F2-3 – Luật tương quan giữa EPS và 5GS**

| Luật | Nối gì | Độ mạnh | Kiểu |
|---|---|---|---|
| Cùng số thuê bao | IMSI ở phía EPS với SUPI dạng IMSI ở phía 5GS | Mạnh | Cùng giá trị qua hai giao diện |
| Message trên N26 | Forward Relocation Request và Context Response mang IMSI cùng ngữ cảnh của UE; nối TEID điều khiển của N26 với cả hai phía | Mạnh | Cùng message |
| Ánh xạ GUTI | GUTI của 4G trong TAU Request với 5G-GUTI mà AMF đã cấp; và ngược lại | Mạnh, khi phép ánh xạ khớp trọn | Kiểu mới: cùng giá trị sau một phép biến đổi |
| Phiên dữ liệu | PDU session ở phía 5GS với PDN connection ở phía EPS, qua F-TEID của node kết hợp và mã EPS bearer đã cấp cho QoS flow | Mạnh | Địa chỉ hoá |

Theo Bảng F2-3, luật thứ ba là luật cần hàm biến đổi của Bảng F1-4. Spec về đánh số của 3GPP định nghĩa cách các phần của 5G-GUTI được xếp vào các phần của GUTI 4G và ngược lại. Luật khai: lấy 5G-GUTI đã biết, áp phép biến đổi, và so với GUTI vừa thấy. Luật này quan trọng nhất ở hai biến thể khi máy nghỉ: lúc UE gửi TAU Request tới MME, message đó chưa mang IMSI, và GUTI ánh xạ là sợi dây duy nhất nối nó với UE ở phía 5GS.

Hình F2-2 vẽ identity graph của một UE sau một lần di chuyển từ 5GS sang EPS khi nghỉ. Cách đọc: ô là định danh; cạnh liền là liên kết của lõi; cạnh đứt là liên kết mà pack thêm.

**Hình F2-2 – Identity graph nối hai hệ**

```mermaid
flowchart LR
  subgraph FGS["Phía 5GS"]
    SUPI["SUPI"]
    G5["5G-GUTI"]
    NG["Cặp NGAP ID"]
    PS["PDU session và SEID"]
    SUPI --- G5
    G5 --- NG
    SUPI --- PS
  end
  subgraph EPS["Phía EPS"]
    IMSI["IMSI"]
    G4["GUTI ánh xạ trong TAU Request"]
    S1["Cặp S1AP ID"]
    PDN["PDN connection và TEID"]
    G4 --- S1
    IMSI --- PDN
  end
  N26["TEID điều khiển trên N26"]
  G5 -.->|"ánh xạ GUTI"| G4
  SUPI -.->|"cùng số thuê bao"| IMSI
  N26 -.->|"Context Request và Response"| G4
  N26 -.->|"mang IMSI"| IMSI
  PS -.->|"node kết hợp và EPS bearer"| PDN
```

Theo Hình F2-2, không có cạnh của pack thì đồ thị rời thành hai UE Context. Phép đo "tỉ lệ tách" của Bảng G3-5 là thước đo đúng cho pack này: một UE thật bị chia đôi ở đúng thời điểm đổi hệ là lỗi mà pack phải tránh.

**Giải mã NAS qua ranh giới.** Khi UE đổi hệ, ngữ cảnh bảo mật NAS của hệ đích được dẫn xuất từ ngữ cảnh của hệ nguồn; TS 33.501 mô tả các phép dẫn xuất đó trong phần về interworking. Mục C.3.3 đã nói rõ rằng R2 chỉ hỗ trợ chuỗi dẫn xuất bên trong một hệ. Pack `n26` vì vậy có hai mức:

- **Mức tối thiểu.** Trace Custodian nhập key ở mức 3, tức KNASenc và KNASint, cho ngữ cảnh ở hệ đích. Cách này chạy được ngay, không cần gì mới.
- **Mức đầy đủ.** `nas-decipher` dẫn xuất key của hệ đích từ key của hệ nguồn. Đây là mã mới trong `nas-decipher`, không phải dữ liệu của pack. Tôi chưa kiểm xem pycrate và CryptoMobile có sẵn các hàm dẫn xuất này hay không.

Với trace dùng EEA0 và NEA0, câu hỏi này không đặt ra. Phần lớn trace lab thuộc loại đó.

### F.2.4 EN-DC: SgNB Addition và E-RAB Modification Indication

Mục này mô tả pack `nsa`. NSA option 3x là kiểu triển khai mà UE bám một eNB, mạng lõi là EPC, và một gNB được thêm làm node phụ để mang dữ liệu. Chữ "3x" nói về đường dữ liệu: bearer được chia ở gNB, nên S1-U từ S-GW đi tới gNB.

Nhìn từ mạng lõi, EN-DC để lại ba dấu vết. Trên X2, eNB và gNB trao đổi SgNB Addition. Trên S1-MME, eNB báo cho MME rằng điểm cuối của bearer đã đổi, bằng E-RAB Modification Indication. Trên S11, MME cập nhật S-GW bằng Modify Bearer Request. **Đã kiểm** trong tshark 4.2.2: procedure code 27 của X2AP là SgNB Addition Preparation; procedure code 50 của S1AP là E-RAB Modification Indication; và field `x2ap.SgNB_UE_X2AP_ID` tồn tại.

Bảng F2-4 nêu ba case đề xuất. Cách đọc: cột "Quan hệ với lõi" cho biết biến thể dùng lại bước của biến thể lõi nào.

**Bảng F2-4 – Biến thể đề xuất của pack NSA (Đề xuất — chờ duyệt)**

| Biến thể | Procedure | Quan hệ với lõi |
|---|---|---|
| `4g/nsa.1a` | Attach của UE có khả năng EN-DC | Là `4g/1a` với bốn điểm khác: bit khả năng `nas-eps.emm.dcnr_cap`; hạn chế truy cập trong dữ liệu thuê bao; cờ `gtpv2.dcnr`; và `nas-eps.emm.restrict_dcnr` trong Attach Accept |
| `4g/nsa.2a` | SgNB Addition, rồi chuyển đường dữ liệu sang gNB | Mới; phần cập nhật S-GW giống phase cuối của `4g/6b` |
| `4g/nsa.3a` | SgNB Release do eNB khởi tạo; đường dữ liệu về lại eNB | Mới; đối xứng với 2a |

Theo Bảng F2-4, biến thể 1a không kể lại Attach từ đầu. Các bước giống `4g/1a` được chép với nhãn `same_as`, theo quy tắc ở mục D.1.1. Bốn bước có khác biệt được viết riêng, mỗi bước với một key IE và một lời giải thích nói đúng điểm khác. Người học thấy đúng điều cần thấy: một Attach của NSA là một Attach của 4G, với vài bit nói về NR. Cả bốn field ở dòng đó **Đã kiểm** là tồn tại trong tshark 4.2.2.

Hình F2-3 vẽ khung của biến thể `4g/nsa.2a`. Cách đọc: các message RRC với UE được vẽ nhưng không quan sát được trên mạng lõi.

**Hình F2-3 – Khung của SgNB Addition với bearer chia ở gNB (Đề xuất — chờ duyệt)**

```mermaid
sequenceDiagram
  participant U as UE
  participant E as eNB, node chính
  participant G as en-gNB, node phụ
  participant M as MME
  participant W as S-GW
  Note over U,W: Phase thêm node phụ, trên X2
  E->>G: SgNB Addition Request
  G-->>E: SgNB Addition Request Acknowledge
  E->>U: RRC Connection Reconfiguration, không quan sát được
  U-->>E: RRC Connection Reconfiguration Complete, không quan sát được
  E->>G: SgNB Reconfiguration Complete
  E->>G: SN Status Transfer
  Note over U,W: Phase chuyển đường dữ liệu
  E->>M: E-RAB Modification Indication
  M->>W: Modify Bearer Request, F-TEID mới của S1-U
  W-->>M: Modify Bearer Response
  W->>E: End Marker, trên S1-U cũ
  M-->>E: E-RAB Modification Confirm
```

Theo Hình F2-3, điểm đáng dạy nhất nằm ở Modify Bearer Request: địa chỉ của F-TEID trên S1-U không còn là địa chỉ của eNB. Bước `tunnel` của scenario vẽ dải S1-U mới nối S-GW với en-gNB, và popup cho thấy đúng IE đó. Stage S1 giữ lại End Marker khi lọc user plane, theo mục C.2.2, nên bước End Marker có bằng chứng.

Pack thêm một loại lifeline, `en_gnb`. X2AP đã có adapter từ biến thể `4g/6b`. Tương quan dùng cặp định danh X2AP của EN-DC, và nối với phía S1 qua mã E-RAB.

### F.2.5 Nhu cầu trace

Mục cuối nêu trace nào cần cho hai pack, và khả năng tạo chúng trong lab.

Bảng F2-5 nêu nhu cầu. Cách đọc: cột "Tối thiểu" là mức đủ để nhận ra procedure; cột "Đầy đủ" là mức để mọi bước quan sát được có gói.

**Bảng F2-5 – Nhu cầu trace của pack N26 và pack NSA**

| Biến thể | Tối thiểu | Đầy đủ | Key |
|---|---|---|---|
| `iw/n26.1a`, `iw/n26.2a` | N2, S1-MME, N26 | Thêm S11, S5, N4, và SBI giữa AMF với SMF | NAS của cả hai hệ nếu có mã hoá; key log nếu SBI có TLS |
| `iw/n26.3a`, `iw/n26.4a` | N2 hoặc S1-MME của hệ đích, và N26 | Thêm S11, S6a, và SBI tới UDM | Như trên |
| `4g/nsa.1a` | S1-MME | Thêm S6a, S11 | NAS nếu có mã hoá |
| `4g/nsa.2a`, `4g/nsa.3a` | S1-MME, X2 giữa eNB và en-gNB | Thêm S11, và S1-U để thấy End Marker | Không |

Theo Bảng F2-5, hai pack cần đúng các điểm bắt mà story lõi đã dùng, cộng hai điểm mới: N26, và X2 giữa eNB với en-gNB.

Về khả năng tạo trace trong lab, tôi tách điều đã tra cứu khỏi điều chưa rõ:

- **EN-DC, với srsRAN 4G.** Theo [ghi chú ứng dụng về 5G NSA của srsRAN](https://docs.srsran.com/projects/4g/en/latest/app_notes/source/5g_nsa_zmq/source/), từ bản 21.10, một tiến trình srsENB tạo cả cell LTE lẫn cell NR của NSA. Tôi suy ra từ đó rằng hai cell nằm trong cùng một tiến trình, nên trao đổi SgNB Addition không xuất hiện như X2AP trên một cổng mạng để bắt. Suy luận này cần được kiểm trong lab. [Tài liệu của srsENB](https://srslte-docs.readthedocs.io/en/next/usermanuals/source/srsenb/source/4_enb_advanced.html) cũng ghi rằng các tính năng 5G của nó không còn được phát triển tiếp.
- **EN-DC, với hai node tách rời.** Một [bài của EURECOM về OpenAirInterface](https://www.eurecom.fr/publication/6314/download/comsys-publi-6314.pdf) mô tả kiến trúc EN-DC với eNB và gNB nối nhau qua X2. Một [bài phân tích của EventHelix](https://www.eventhelix.com/5G/nsa-en-dc-attach/) đọc một capture EN-DC lấy trên một mạng thử dùng Open5GS, trong đó có E-RAB Modification trên S1AP và SgNB Addition Request cùng Acknowledge trên X2AP. Hai nguồn này cho thấy trace loại cần cho `4g/nsa.2a` tạo được với Open5GS làm EPC, khi RAN là hai node thật sự tách rời.
- **N26.** Tôi chưa tra được nguồn xác nhận mạng lõi mã nguồn mở nào hỗ trợ đủ các procedure N26. Cho tới khi có, pack `n26` dựa vào trace thật mà Anh đã chốt ở Q9. Điểm này được ghi vào danh sách điểm mở ở mục G.5.2.

Tóm lại, hai pack của R3 không thêm giao thức và không thêm lớp giải mã. Pack `n26` thêm một giao diện, ba node kết hợp, và bốn luật nối ngữ cảnh EPS với ngữ cảnh 5GS, trong đó luật ánh xạ GUTI cần một hàm biến đổi ở lõi. Pack `nsa` thêm một loại node và ba biến thể, trong đó Attach chỉ là bốn điểm khác của biến thể lõi. Rủi ro chính của cả hai là nguồn trace, không phải thiết kế. Chương F.3 tiếp theo đi ra ngoài một mạng: roaming, và slicing.
