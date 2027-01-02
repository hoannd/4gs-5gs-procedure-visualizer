# Giải pháp kiến trúc chi tiết — Popup message

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Popup message |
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
| Part | 33 of 50 |
| Sections In This Part | §E.4.1 đến §E.4.8 |
| Depends On | B07, D05, C03b |
| Creation Order | 25 of 50 |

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
| 1.11 | 2026-12-28 | Author Agent (Claude) | Chuỗi message bao ngoài được tìm theo `parent_frame` và `parent_sub` | ADR-PSIM-012 | Platform Architect (Hoan) |
| 1.12 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-008 | Platform Architect (Hoan) |
| 1.13 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013, T-1 | Platform Architect (Hoan) |
| 1.14 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013 | Platform Architect (Hoan) |
| 1.15 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-014 | Platform Architect (Hoan) |
| 1.16 | 2026-12-29 | Author Agent (Claude) | Mục E.4.1: mốc thời gian, tiêu điểm; mục E.4.2: ngôi sao, cách mở cây, dạng văn bản của JSON; mục E.4.3: cách tìm node từ byte; mục E.4.5: tab Spec khi chưa có `spec_ie` | ADR-PSIM-015 | Platform Architect (Hoan) |
| 1.17 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.18 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Cổng G0 | Platform Architect (Hoan) |
| 1.19 | 2026-12-29 | Author Agent (Claude) | Mục E.4.6: năm lý do của NO_PACKET | K-07, K-09, K-10 | Platform Architect (Hoan) |
| 1.20 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-016, 017, 019, 020, 024, 025 | Platform Architect (Hoan) |
| 1.21 | 2026-12-30 | Author Agent (Claude) | Hai lý do mới của TLS ở Bảng E4-6 | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | Hai mã lý do `nas_no_context` và `nas_partly_ciphered` | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | Hai mã lý do `ciphered_not_assigned` và `role_conflict`; tab Spec khi `spec_details` là `reference` | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | Bộ chọn message, message bao ngoài, entry của message phụ; cột giá trị của tab Spec, chú thích và sao chép; mảnh của message, byte gốc và văn bản JSON; câu lý do của No packet và Ciphered | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Bảng E4-7: tóm tắt của kết nối TLS lấy từ các đợt hoạt động | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Mục E.4.5: entry dài bắt đầu ở dạng thu gọn khi không IE nào ghép được | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## E.4 Popup message

Chương này mô tả popup: khung mở ra khi người xem bấm một bước của diagram. Popup là nơi sản phẩm giữ lời hứa chính của mình. Diagram nói procedure đi thế nào; popup cho thấy message thật, tới từng byte.

Anh đã chốt nội dung của popup ở Q4: cây IE đã giải mã, hex, và cấu trúc theo spec. Anh đã chốt ở Q5 rằng bước không có gói thì popup hiện "No packet", và đã duyệt X-2, thêm trạng thái Ciphered. Chương này hiện thực các quyết định đó, theo yêu cầu FR-05 và FR-06.

Dữ liệu của popup đến từ ba file, đã định nghĩa ở các chương trước: Message Detail, theo Phụ lục Z.2.5; Spec Entry, theo Phụ lục Z.2.6; và phần của bước trong Scenario Pack, theo chương D.1. Popup không tính toán gì về giao thức. Mọi việc ghép, đánh dấu và che đã được làm ở pipeline.

Chương có tám mục. Mục đầu nêu bố cục. Ba mục tiếp nêu tab Decoded, tab Hex và các data source. Mục thứ năm nêu tab Spec. Ba mục cuối nêu các trường hợp riêng: không có gói hoặc không đọc được, bước có nhiều message, và các thông tin phụ cùng việc sao chép.

### E.4.1 Bố cục ba tab: Decoded, Hex, Spec

Mục này nêu các vùng của popup và thứ tự của chúng. Thứ tự phản ánh một lựa chọn: lời giải thích của người soạn đứng trước dữ liệu thô.

Hình E4-1 vẽ bố cục. Cách đọc: các khung xếp từ trên xuống theo thứ tự trên màn hình.

**Hình E4-1 – Bố cục của popup**

```mermaid
flowchart TD
  subgraph POP["Popup của một bước"]
    H["Đầu: số bước, tên message, trạng thái binding, hai đầu, giao diện, thời điểm"]
    X["Phần của bước: vì sao message này được gửi ở đây, các key IE, tham chiếu spec"]
    subgraph TABS["Ba tab"]
      T1["Decoded: cây IE"]
      T2["Hex: byte"]
      T3["Spec: cấu trúc theo spec"]
    end
    N["Chú thích của pack cho bước và message này"]
    F["Chân: thông tin frame, nút sao chép, nút chuyển message"]
  end
  H --> X
  X --> TABS
  TABS --> N
  N --> F
```

Theo Hình E4-1, giữa phần đầu và ba tab có một phần ngắn do Content Author viết. Một người mới học thấy lời giải thích trước, rồi mới thấy cây IE. Một người đã quen thu phần này lại bằng một lần bấm, và lựa chọn đó được nhớ.

Bảng E4-1 nêu nội dung của phần đầu. Cách đọc: cột "Nguồn" cho biết trường nào đến từ nội dung và trường nào đến từ bằng chứng.

**Bảng E4-1 – Nội dung của phần đầu popup**

| Phần tử | Ví dụ | Nguồn |
|---|---|---|
| Số bước và tên message | "2 UE Context Release Request" | Scenario Pack |
| Trạng thái binding | Một nhãn với biểu tượng của Bảng E3-4 | `bindings.json` |
| Hai đầu | "eNB sang MME"; kèm tên node thật khi có pack | Scenario Pack; bảng `roles` |
| Giao diện và giao thức | "S1-MME, S1AP" | Scenario Pack |
| Thời điểm | Thời gian tương đối so với bước đầu của instance; rê chuột để thấy thời điểm tuyệt đối | Message Detail của message này và của message mốc |
| Cách bind | Chỉ hiện khi `method` là `positional`, `window`, `typed_weak` hoặc `manual` | `bindings.json` |

Theo Bảng E4-1, dòng cuối là một phần của sự trung thực. Khi một bước được bind bằng căn cứ yếu, popup nói điều đó ngay ở đầu, bằng một câu: ví dụ "message này được gán theo vị trí, không theo loại".

Về dòng thời điểm: mốc là message có số frame nhỏ nhất trong `bindings.json`. Message Detail chỉ có thời điểm của chính nó, nên popup đọc thêm file của message mốc, một lần cho mỗi pack. Điều này theo ADR-PSIM-015, điểm Y-6.

Ba tab luôn có mặt, theo cùng thứ tự. Tab nào không có dữ liệu thì bị làm mờ, không bị bỏ; người xem luôn thấy cùng một khung. Tab mở sẵn phụ thuộc trạng thái của bước, theo mục E.4.6.

Về kích thước: trên màn hình rộng, popup là một khung ở bên phải, chiếm khoảng hai phần năm bề ngang, và diagram vẫn hiện ở bên trái. Người xem kéo được đường ranh. Trên màn hình hẹp hơn 60 rem, popup phủ cả màn hình. Chỉ trường hợp thứ hai giữ tiêu điểm bên trong popup; cả hai trả tiêu điểm về bước khi đóng, theo Bảng E1-5.

### E.4.2 Cây IE và virtual scroll

Tab Decoded hiện cây IE của message, là thứ Wireshark đã giải mã. Mục này nêu cách cây được vẽ và cách nó giữ được tốc độ với message lớn.

Cây đến từ trường `tree` của Message Detail. Nó chỉ chứa PDU của bước, theo mục C.4.4, không chứa cả frame. Các tầng bên dưới, từ trường `carrier`, nằm trong một nhóm thu gọn ở đầu cây, tên "tầng dưới". Người muốn thấy SCTP hay IP thì mở nhóm đó.

Mỗi dòng của cây là một node. Nhãn của dòng là nhãn của Wireshark, giữ nguyên. Hệ thống thêm các dấu ở lề. Bảng E4-2 nêu các dấu. Cách đọc: cột "Nguồn" là trường của node theo Bảng Z2-2.

**Bảng E4-2 – Dấu trên một dòng của cây IE**

| Dấu | Ý nghĩa | Nguồn |
|---|---|---|
| Ngôi sao | Node là một key IE của bước này; rê chuột để đọc lời giải thích của Content Author | `spec_ie` khớp một mục của `key_ies` |
| Dấu khớp hoặc dấu lệch | Giá trị bằng hoặc khác giá trị mong đợi | Kết quả so `expect`, trong Deviation Report |
| Dấu cảnh báo | Wireshark báo lỗi giải mã ở node này | `quality` là `malformed` |
| Dấu hỏi | Dissector không đọc được tên của IE; tab Spec có thể có tên | `quality` là `unknown` |
| Ổ khoá | Nội dung của node bị mã hoá | `quality` là `ciphered` |
| Dấu che | Giá trị là định danh đã được thay ở chế độ `pseudonymized` | `masked` |
| Chữ nghiêng | Node do Wireshark sinh ra, không có trong byte | `kind` là `generated` |

Theo Bảng E4-2, kết quả so giá trị mong đợi không do trình duyệt tính. Nó đến từ Deviation Report, ở mục C.11.5. Trình duyệt chỉ vẽ dấu. Lý do: so một giá trị với một chuỗi `expect` cần hiểu định dạng của từng IE, và đó là việc của pipeline.

**Ngôi sao cần `spec_ie`.** Stage S8 điền trường này theo mục D.5.7, và phép ghép đó có từ R1-15. Khi pack chưa có `spec_ie`, cây và tab Hex không có dấu của key IE; ngôi sao chỉ có ở tab Spec. Trình duyệt không tự ghép IE theo tên, vì ghép sai sẽ thành một cảnh báo sai. Điều này theo ADR-PSIM-015, điểm Y-3.

**Mở sẵn.** Khi popup mở, cây mở hai tầng đầu. Sau đó nó mở thêm từng tầng, khi cây còn không quá 40 dòng. Lý do: một message ASN.1 có nhiều tầng vỏ, nên hai tầng đầu chưa cho thấy IE nào. Giới hạn này theo ADR-PSIM-015, điểm Y-4. Ngoài ra, đường đi tới mỗi key IE cũng được mở, để ngôi sao luôn nằm trong vùng thấy. Một bước có ba key IE cho một cây mở vừa đủ để thấy cả ba.

**Ảo hoá.** Một message handover có thể có vài nghìn node. Tab không tạo phần tử cho mọi node. Nó trải các node đang mở thành một danh sách phẳng, và chỉ vẽ các dòng nằm trong khung nhìn, bằng TanStack Virtual. Mở hoặc gập một node là chèn hoặc bỏ một đoạn của danh sách. Ngân sách ở Bảng E1-4 đặt mục tiêu cuộn mượt với 5 000 node.

**Bàn phím.** Cây là một cây đúng chuẩn về tiếp cận. Mũi tên lên xuống đi qua các dòng. Mũi tên phải mở node; mũi tên trái gập, hoặc nhảy lên node cha. Enter chọn node, tức tô vùng byte của nó.

**Tìm.** Một ô tìm lọc cây theo chữ trong nhãn hoặc theo tên field. Các nhánh chứa kết quả được mở; các dòng khớp được tô. Với cây đã ảo hoá, việc tìm chạy trên dữ liệu, không trên phần tử của trang, nên nó tìm được cả trong nhánh đang gập.

**Body JSON.** Với message của SBI, cây IE là cây JSON do Wireshark dựng. Tab có thêm một ô đánh dấu chuyển sang dạng văn bản JSON có thụt lề. Hai dạng dùng chung lựa chọn: chọn một thuộc tính ở dạng này thì dạng kia cũng chọn. Trường `bodies` của Message Detail cho biết phần nào của khối byte là JSON, vì mã web không được chứa tên giao thức. Ô đánh dấu này chỉ có khi Message Detail có `bodies`. Phím mũi tên đi qua từng tên và giá trị.

Node đang chọn nằm trong URL, ở tham số `ie`, theo Bảng B7-5. Một người có thể gửi link trỏ tới đúng một IE của một message.

### E.4.3 Hex view và tô vùng byte hai chiều

Tab Hex hiện byte của message. Giá trị của nó nằm ở mối nối với cây: người xem thấy được trường nào nằm ở byte nào. Mục này nêu cách vẽ và cách nối.

Byte được vẽ theo kiểu quen thuộc: mỗi dòng 16 byte, với offset ở bên trái, hex ở giữa, và ký tự ở bên phải. Tab có bốn lớp tô. Bảng E4-3 nêu chúng. Cách đọc: các lớp chồng lên nhau theo thứ tự từ dưới lên.

**Bảng E4-3 – Các lớp tô của tab Hex**

| Lớp | Tô gì | Nguồn |
|---|---|---|
| Vùng của PDU | Nền nhạt cho các byte thuộc message của bước; các byte của tầng dưới và của PDU khác trong cùng frame để nền thường | `pdu` của Message Detail |
| Vùng của key IE | Viền mảnh quanh byte của từng key IE | `offset` và `length` của các node có ngôi sao |
| Vùng được che | Hoa văn gạch chéo trên các byte đã bị thay ở chế độ `pseudonymized` | `privacy.masked` |
| Vùng đang chọn | Nền đậm cho byte của node đang chọn | `offset` và `length` của node |

Theo Bảng E4-3, lớp đầu trả lời một câu hỏi thường gặp với frame có nhiều PDU: phần nào của frame là message này. Với message key `1532.1`, là NAS nằm trong S1AP, vùng nền nhạt chỉ phủ phần NAS.

Việc tô đi theo hai chiều. Hình E4-2 vẽ cả hai. Cách đọc: nửa trên là từ cây sang byte; nửa dưới là từ byte sang cây.

**Hình E4-2 – Tô vùng byte theo hai chiều**

```mermaid
sequenceDiagram
  participant U as Người xem
  participant T as Cây IE
  participant X as Hex
  Note over U,X: Từ cây sang byte
  U->>T: chọn node Cause
  T->>X: source, offset và length của node
  X->>X: chuyển sang data source đó, tô vùng, cuộn tới
  Note over U,X: Từ byte sang cây
  U->>X: bấm một byte
  X->>T: source và offset của byte
  T->>T: tìm node có vùng ngắn nhất chứa byte đó
  T->>T: mở đường đi tới node, chọn nó
  T-->>U: dòng đường đi: S1AP, UEContextReleaseRequest, Cause
```

Theo Hình E4-2, chiều thứ hai cần một phép tìm: node có vùng byte ngắn nhất chứa byte đó. Nếu hai node có vùng dài bằng nhau, phép tìm lấy node sâu hơn. Nó bỏ qua node do Wireshark sinh ra. Chỉ chọn theo độ sâu là chưa đủ: nhóm "tầng dưới" có một node phủ cả frame, nên một byte của message có thể trỏ nhầm tới node đó. Quy tắc này theo ADR-PSIM-015, điểm Y-5.

Hai tab không hiện cùng lúc, nên cần một cầu nối để việc tô có nghĩa. Tab Decoded có một dải hex nhỏ ở đáy, cao vài dòng, hiện vùng byte của node đang chọn và vùng lân cận. Tab Hex có một dòng đường đi ở đầu, hiện tên của node chứa byte đang chọn, từ gốc tới lá. Người xem thấy mối nối mà không phải đổi tab; đổi tab thì thấy toàn cảnh.

Ba chi tiết:

- **Trường nhỏ hơn một byte.** Nhiều trường của NAS chỉ dài vài bit. Vùng của node khi đó là một byte. Tab tô cả byte, và khung chú giải của node ghi các bit thuộc trường, theo nhãn của Wireshark.
- **Chọn một dải byte.** Kéo chuột qua nhiều byte thì chọn một dải, để sao chép. Dải không ảnh hưởng tới cây.
- **Frame lớn.** Các dòng của tab Hex cũng được ảo hoá. Việc giải mã base64 chỉ chạy khi tab hoặc dải hex được mở lần đầu.

### E.4.4 Nhiều data source: reassembled, decrypted, deciphered

Byte của một message không phải lúc nào cũng nằm gọn trong một frame, ở dạng đọc được. Mục này nêu các trường hợp, và cách tab Hex trình bày chúng.

Message Detail mang một danh sách khối byte, ở trường `sources`. Mỗi node của cây chỉ ra nó thuộc khối nào. Bảng E4-4 nêu các loại khối. Cách đọc: cột "Xuất hiện khi" nối mỗi loại với một mục của band C.

**Bảng E4-4 – Các loại data source**

| Loại | Chứa gì | Xuất hiện khi |
|---|---|---|
| `frame` | Byte của frame, như trong trace dẫn xuất | Luôn, trừ khi khối của frame có loại `deciphered` |
| `reassembled` | Một PDU đã được ghép từ nhiều frame hoặc nhiều segment | Message S1AP bị chia mảnh; message SBI trên nhiều segment, theo mục C.3.7 |
| `decrypted` | Dữ liệu sau khi giải mã TLS hoặc ESP | SBI có TLS và có key log, theo mục C.3.6 |
| `deciphered` | Byte của frame sau khi `nas-decipher` ghi bản rõ | NAS có key, theo mục C.3.5 |
| `original` | Byte của frame trước khi giải mã NAS, lấy từ trace đã gộp | Cùng lúc với `deciphered` |

Theo Bảng E4-4, một message SBI có TLS thường có ba khối: frame, dữ liệu đã giải mã, và body đã ghép. Cây JSON của nó trỏ tới khối cuối.

Tab Hex có một bộ chọn khối ở đầu, khi message có hơn một khối. Người xem hiếm khi phải dùng nó: chọn một node trong cây thì tab tự chuyển sang khối của node đó, theo Hình E4-2. Bộ chọn dành cho người muốn xem một khối cụ thể, ví dụ frame gốc còn mã hoá.

Hình E4-3 vẽ các khối của một message NAS đã được giải mã. Cách đọc: mũi tên là quan hệ "sinh ra từ".

**Hình E4-3 – Data source của một message NAS đã giải mã**

```mermaid
flowchart LR
  O["original<br/>frame trong trace đã gộp<br/>payload NAS còn mã hoá"]
  D["deciphered<br/>frame trong trace dẫn xuất<br/>payload NAS là bản rõ"]
  T["Cây IE của message"]
  O -->|"nas-decipher"| D
  D -->|"Wireshark giải mã"| T
  T -.->|"offset và length"| D
```

Theo Hình E4-3, cây IE trỏ tới khối `deciphered`, vì đó là byte mà Wireshark đã đọc. Hai khối có cùng độ dài, theo Bảng C3-7. Tab Hex tận dụng điều đó: nó có một ô đánh dấu, có ở cả hai khối, tên "so với byte gốc", viền các byte khác nhau giữa hai khối. Tab ghi số byte khác nhau. Vùng được viền chính là payload của NAS và nửa byte của security header. Người xem thấy bằng mắt việc giải mã đã đổi gì.

Khi đang xem một khối không phải byte của trace gốc, tab hiện một dòng nói rõ: ví dụ "byte đã giải mã NAS, bằng key của ngữ cảnh nas-0003". Dòng này không chứa giá trị key. Mã ngữ cảnh và cách kiểm, là `mac` hoặc `parse`, lấy từ Message Detail và Decode Manifest.

Vùng của PDU ở Bảng E4-3 được tính trên khối chứa nó. Với một message đã ghép, khối `frame` không có vùng PDU liên tục; tab khi đó tô các mảnh thuộc message trong frame đang xem, và ghi số frame của các mảnh còn lại. Số frame và chỗ của từng mảnh lấy từ trường `fragments` của khối đã ghép.

### E.4.5 Tab cấu trúc theo spec

Tab Spec hiện Spec Entry của loại message, theo chương D.5, đặt cạnh giá trị thật khi có. Mục này nêu cách trình bày.

Đầu tab ghi nguồn: tên tài liệu, phiên bản, clause và release, từ trường `source` của entry. Nếu entry có `reviewed` là `false`, đầu tab có thêm một dấu "chưa được đối chiếu với spec".

Thân tab là một bảng, mỗi dòng một IE của entry, theo thứ tự của spec. Bảng có các cột chung và các cột theo họ giao thức. Bảng E4-5 nêu chúng. Cách đọc: cột riêng lấy từ `attrs`, theo Bảng Z2-3.

**Bảng E4-5 – Cột của tab Spec**

| Cột | Nội dung | Áp dụng cho |
|---|---|---|
| Tên IE | `name`; dòng có con thì mở được | Mọi họ |
| Giá trị trong message này | Nhãn của node đã ghép; trống khi vắng | Mọi họ, khi bước có gói đọc được |
| Presence | Bắt buộc, tuỳ chọn hoặc có điều kiện | Mọi họ |
| Kiểu | `type` | Mọi họ |
| Clause | `ref`; với nơi cho phép, là link tới trang tra cứu spec | Mọi họ |
| IEI, format, độ dài | `attrs.iei`, `attrs.format`, `attrs.length` | NAS |
| Mã IE, criticality | `attrs.ie_id`, `attrs.criticality` | S1AP, NGAP, X2AP, XnAP |
| Instance | `attrs.instance` | GTPv2-C |
| Kiểu JSON | `attrs.json_type` | SBI |

Theo Bảng E4-5, cột "giá trị trong message này" là thứ biến bảng của spec thành một công cụ đọc message. Mỗi dòng ở một trong năm tình trạng của Bảng D5-7, và được vẽ theo cột "hiển thị" của bảng đó: giá trị, dòng mờ, cảnh báo, tên kèm byte thô, hoặc nhóm "không có trong entry" ở cuối. Một IE lặp lại hiện ba giá trị đầu; phần còn lại mở bằng một nút. Khi IE cha vắng, các dòng con được thu lại. Khi không IE nào của message ghép được, entry có hơn 1.000 dòng bắt đầu ở dạng thu gọn.

Cột này cần `spec_ie`, nên nó có từ R1-15. Trước lúc đó, tab Spec chỉ hiện cấu trúc, và nói rõ rằng giá trị nằm ở tab Decoded, theo ADR-PSIM-015, điểm Y-3.

Ba tương tác:

- **Sang cây.** Bấm vào giá trị của một dòng thì chuyển sang tab Decoded và chọn node tương ứng. Chiều ngược lại cũng có: một node có `spec_ie` có nút "xem trong Spec".
- **Key IE.** Dòng của một key IE có ngôi sao và lời giải thích của Content Author, giống trong cây.
- **Lọc.** Một nút chuyển giữa "mọi IE" và "chỉ IE có mặt". Với message có hàng chục IE tuỳ chọn, chế độ thứ hai cho một bảng ngắn. IE bắt buộc mà vắng luôn ở lại bảng.

Tab này cố ý không hiện lời định nghĩa của IE. Nó hiện tên, cấu trúc và nơi tra. Lý do nằm ở mục D.5.8: catalog chỉ giữ sự kiện về cấu trúc. Lời giải thích mà người xem đọc được là lời của Content Author, ở `why`.

Khi `config.json` có `spec_details` là `reference`, tab chỉ hiện tên message, nguồn, clause và link tới tài liệu ở 3GPP.

Khi một bước không có `spec`, ví dụ một message mà catalog chưa có entry, tab bị làm mờ và ghi "chưa có entry cho message này". Kiểm tra của Scenario Pack ngăn điều này cho mọi step quan sát được, theo Bảng D1-8; nó chỉ xảy ra với message ngoài scenario, do lớp sai lệch hiện. Message không phải message chính dùng loại của chính nó làm mã của entry.

### E.4.6 Trạng thái No packet và Ciphered

Hai trạng thái này là lúc popup không có message đọc được để hiện. Mục này nêu popup hiện gì thay vào đó. Nguyên tắc: nói rõ lý do, và vẫn cho người xem thứ còn cho được.

Hình E4-4 vẽ cách popup chọn tab mở sẵn. Cách đọc: đi từ trên xuống.

**Hình E4-4 – Chọn tab mở sẵn theo trạng thái của bước**

```mermaid
flowchart TD
  A["Người xem mở popup của một bước"]
  B{"URL có tham số tab?"}
  C["Mở tab đó, nếu tab có dữ liệu"]
  D{"Trạng thái của bước?"}
  E["BOUND hoặc BOUND_MULTI: mở Decoded"]
  F["CIPHERED: mở Decoded, hiện phần đọc được và lý do"]
  G["NO_PACKET: mở Spec"]
  A --> B
  B -->|"Có"| C
  B -->|"Không"| D
  D --> E
  D --> F
  D --> G
```

Theo Hình E4-4, một bước NO_PACKET mở thẳng vào tab Spec. Người xem không thấy một khung trống với dòng "No packet"; họ thấy dòng đó ở đầu, và bên dưới là cấu trúc của message mà bước mong đợi.

**No packet.** Phần đầu của popup hiện trạng thái và một câu lý do. Lý do đến từ trường `reason` của binding. Bảng E4-6 nêu các mã và câu tương ứng. Cách đọc: cột đầu là giá trị trong `bindings.json`; phần sau dấu hai chấm là tham số.

**Bảng E4-6 – Mã lý do và câu hiển thị**

| Mã | Trạng thái | Câu hiển thị |
|---|---|---|
| `no_evidence` | NO_PACKET | Biến thể này chưa có trace được xuất bản |
| `not_observable:<giao diện>` | NO_PACKET | Message đi trên giao diện vô tuyến; trace mạng lõi không có nó |
| `interface_missing:<giao diện>` | NO_PACKET | Trace này không bắt giao diện đó |
| `not_found` | NO_PACKET | Trace có giao diện này, nhưng không tìm thấy message của bước |
| `same_node` | NO_PACKET | Hai chức năng nằm trên cùng một node; message không đi ra mạng |
| `ciphered_not_assigned` | NO_PACKET | Có message mã hoá ở khoảng này, nhưng không rõ message nào là của bước |
| `role_conflict:<lifeline>` | NO_PACKET | Có message đúng loại, nhưng ở một node khác với node của lifeline; cuối câu nêu tên lifeline đó |
| `nas_no_key` | CIPHERED | Message NAS bị mã hoá, và không có key cho ngữ cảnh này |
| `nas_verify_failed` | CIPHERED | Có key, nhưng kết quả giải mã không qua được phép kiểm |
| `nas_fragmented` | CIPHERED | Message NAS nằm trên nhiều frame; chưa hỗ trợ giải mã |
| `nas_no_context` | CIPHERED | Message NAS bị mã hoá, và trace không cho biết ngữ cảnh bảo mật của nó |
| `nas_partly_ciphered` | CIPHERED | Một phần của message NAS bị mã hoá; chưa hỗ trợ đọc phần đó |
| `tls_no_secret` | CIPHERED | Kết nối TLS không có secret trong key log |
| `tls_no_handshake` | CIPHERED | Trace không có phần đầu của kết nối TLS |
| `tls_no_client_hello` | CIPHERED | Trace có phần mở kết nối, nhưng thiếu Client Hello của TLS |
| `tls_verify_failed` | CIPHERED | Có secret, nhưng không đọc được message của kết nối TLS |

Theo Bảng E4-6, bảy lý do của NO_PACKET khác nhau về ý nghĩa. Ba lý do đầu nói về giới hạn của trace. Lý do `same_node` là bình thường: message không đi ra mạng nên không trace nào có nó. Lý do `not_found` thì khác: giao diện có, mà message không có. Với một bước không phải `optional`, đó có thể là một sai lệch thật, và deviation engine báo nó. Hai lý do `ciphered_not_assigned` và `role_conflict` nói rằng trace có message, nhưng S7 không gắn message đó với bước. Người duyệt xem lại hai lý do này. Popup vẽ `not_found` nổi hơn sáu lý do kia.

Khi biến thể chưa có pack, bước không quan sát được dùng câu của `not_observable`; bước khác dùng câu của `no_evidence`. Trang của một biến thể không có signature nói rằng không trace nào có nó. Giá trị không có trong bảng là lời của người duyệt, và popup hiện nguyên lời đó.

Ở trạng thái NO_PACKET, tab Decoded và tab Hex bị làm mờ. Phần của bước, với lời giải thích và các key IE, vẫn hiện đầy đủ; tab Spec hiện entry không kèm giá trị.

**Ciphered.** Trạng thái này có nhiều hơn để hiện, theo Bảng C3-13. Bảng E4-7 nêu nội dung của từng tab. Cách đọc: hai cột ứng với hai cách gán ở mục C.3.10.

**Bảng E4-7 – Nội dung popup ở trạng thái CIPHERED**

| Phần | NAS, gán theo vị trí | SBI, gán theo khoảng thời gian |
|---|---|---|
| Đầu | Trạng thái, lý do, và câu "gán theo vị trí" | Trạng thái, lý do, và câu "không chỉ ra được record nào là message của bước" |
| Decoded | Security header của NAS: loại, sequence number. Bên dưới là message S1AP hoặc NGAP bao ngoài, đọc được đầy đủ | Tóm tắt của kết nối: hai đầu, tên server, phiên bản TLS, số record và kích thước trong các đợt hoạt động có phần chung với instance. Pack cũ không có tóm tắt của kết nối; khi đó tab chỉ nêu hai đầu |
| Hex | Byte của frame; vùng của payload mã hoá có hoa văn riêng. Vùng này là byte của node có `quality` là `ciphered` | Bị làm mờ |
| Spec | Entry của message mà bước mong đợi, không kèm giá trị | Như bên trái |

Theo Bảng E4-7, với NAS, người xem vẫn có một frame thật để nhìn, và thấy đúng chỗ payload bị khoá. Với SBI, không có frame nào để chỉ; popup nói thẳng điều đó. Popup cũng nói rõ rằng số record có thể gồm message của việc khác, vì một đợt hoạt động có thể dài hơn procedure.

Mục C.3.7 đã nêu một điểm lợi: nội dung của một message session management bị mã hoá trên N1 có thể đọc được ở bước SBI tương ứng. Popup không tự suy ra mối nối này. Nếu Content Author đã ghi nó trong lời giải thích của bước, người xem thấy nó ở phần của bước. Đây là một ví dụ của việc đặt hiểu biết vào nội dung, không vào mã.

### E.4.7 Step có nhiều frame

Một bước có thể có hơn một message làm bằng chứng. Đây là trạng thái BOUND_MULTI. Mục này nêu cách popup trình bày nhiều message, và một trường hợp gần với nó: message lồng trong message.

Có ba lý do khiến một bước có nhiều message, và popup gọi tên từng lý do. Bảng E4-8 nêu chúng. Cách đọc: cột "Nhãn trong bộ chọn" là chữ hiện cạnh mỗi message.

**Bảng E4-8 – Lý do một bước có nhiều message**

| Lý do | Ví dụ | Nhãn trong bộ chọn |
|---|---|---|
| Bước chờ nhiều message, theo `multi` | Một message cho mỗi bearer | Thứ tự và thời điểm |
| Message đi qua node trung gian, theo `via` | Hai chặng qua DRA hoặc SCP | Tên hai đầu của từng chặng |
| Trace Custodian thêm message vào bước | Một message bổ sung đáng xem | "Thêm thủ công" |

Theo Bảng E4-8, bản gửi lại không tạo ra BOUND_MULTI. Một message được gửi lại ba lần vẫn là một bước BOUND với một message chính; số lần gửi lại được hiện ở phần đầu, và danh sách các bản gửi lại nằm trong lớp sai lệch.

Mỗi dòng luôn có thứ tự, thời điểm, hai đầu và số frame. Nhãn 'Thêm thủ công' chờ một trường mới của `bindings.json`.

Khi bước có nhiều message, chân của popup có một bộ chọn: danh sách message key, mỗi dòng kèm thời điểm và nhãn ở Bảng E4-8. Message đầu trong `message_keys` là message chính và được mở sẵn. Chọn message khác đổi nội dung của ba tab, và ghi `msg` vào URL. Hai phím ngoặc vuông chuyển giữa các message mà không cần chuột.

**Message lồng nhau.** Một bước NAS trỏ tới bản ghi của NAS, ví dụ `1532.1`. Message đó nằm trong một message S1AP, là `1532.0`. Đây không phải BOUND_MULTI: bước có một message. Nhưng người xem có thể muốn thấy cái bao ngoài. Popup có một dòng cho cả chuỗi, từ trong ra ngoài, ví dụ 'Attach Request nằm trong Initial UE Message'. Mỗi tên là một nút, và tên đang mở được tô. Khi mở message bao ngoài, hai đầu, giao diện, frame và tab Spec theo message đó. Tiêu đề và lời giải thích vẫn của bước. Ngôi sao của key IE và câu về cách gán bị ẩn. Câu lý do cũng bị ẩn. Chuỗi bao ngoài có thể dài hơn một tầng: một message session management nằm trong một message mobility management, nằm trong một message NGAP.

Để các nút đó hoạt động, Evidence Pack phải có Message Detail của message bao ngoài. Stage S8 vì vậy lấy chi tiết cho cả chuỗi cha của mỗi message được bind, theo `parent_frame` và `parent_sub`. Đây là một bổ sung cho mô tả ở mục C.8.6, nơi tôi chỉ nêu các message được bind.

### E.4.8 Thông tin frame, chú thích và sao chép

Mục cuối nêu ba phần phụ của popup: thông tin về frame, chú thích của pack, và các thao tác sao chép.

**Thông tin frame.** Chân của popup có một nhóm thu gọn, mở ra thành một bảng nhỏ. Bảng E4-9 nêu nội dung. Cách đọc: cột "Ở chế độ pseudonymized" cho biết giá trị có bị thay hay không.

**Bảng E4-9 – Thông tin frame trong popup**

| Trường | Nội dung | Ở chế độ `pseudonymized` |
|---|---|---|
| Message key | Số frame và chỉ số con | Giữ nguyên |
| Thời điểm | Tuyệt đối theo UTC; tương đối so với đầu instance; khoảng cách tới bước trước | Tương đối giữ nguyên; tuyệt đối có thể bị dịch, theo chương C.9 |
| Độ dài | Của frame và của PDU; có ghi chú khi frame bị cắt lúc bắt | Giữ nguyên |
| Điểm bắt | Tên của điểm bắt gói | Giữ nguyên |
| Địa chỉ | IP và cổng của hai đầu | Bị thay bằng tên node |
| Giải mã | Phiên bản Wireshark và mã Decode Manifest; `cipher_state`; `decode_quality` | Giữ nguyên |
| Bằng chứng | Mã pack; `content_rev`; người duyệt và ngày duyệt | Tên người có thể bị ẩn theo cấu hình |

Theo Bảng E4-9, popup cho người xem biết message này được giải mã bằng công cụ nào và ai đã duyệt bằng chứng. Đây là mặt người dùng thấy của nguyên tắc N3 về tính tái lập.

**Chú thích.** Các chú thích của pack gắn với bước này hoặc với message này hiện dưới ba tab. Mỗi chú thích có tên tác giả. Chú thích có nguồn gốc là bản nháp của AI được ghi rõ: "do AI đề xuất, đã được" kèm tên người chấp nhận. Lược đồ ở Phụ lục Z.2.4 bảo đảm không chú thích của AI nào tới được đây mà chưa có người chấp nhận. Web chỉ đọc `annotations.json` khi `files` của `pack.json` có file đó.

Chú thích khác với lời giải thích ở phần của bước. Lời giải thích nói về procedure nói chung và đi cùng Scenario Pack. Chú thích nói về trace này và đi cùng Evidence Pack. Hai thứ được vẽ khác nhau để người xem không lẫn.

**Sao chép.** Bảng E4-10 nêu các thao tác. Cách đọc: cột cuối nêu điều kiện khi pack là `raw`.

**Bảng E4-10 – Thao tác sao chép trong popup**

| Thao tác | Kết quả | Với pack `raw` |
|---|---|---|
| Chép link ngắn | Link tới bước, luôn mở bản mới nhất | Được |
| Chép link đầy đủ | Link có pack, message, tab, node và `content_rev`. Ở Studio, với bằng chứng chưa xuất bản: địa chỉ của trang đang mở | Được; người mở phải có quyền |
| Chép dòng của cây | Nhãn của node | Được; có nhắc rằng nội dung là dữ liệu thật |
| Chép nhánh của cây | Node và các con, dạng văn bản thụt lề | Như trên |
| Chép tên field | Tên field của Wireshark, để dùng trong filter | Được |
| Chép byte | Dải byte đang chọn, dạng hex | Như dòng của cây |
| Chép tóm tắt của bước | Số bước, tên message, hai đầu, trạng thái, link ngắn | Được |

Theo Bảng E4-10, link không bao giờ chứa dữ liệu của trace, như mục B.7.5 đã nêu. Các thao tác chép nội dung thì có thể chứa. Với pack `pseudonymized`, nội dung đã được thay, nên chép là an toàn. Với pack `raw`, người xem đã có quyền thấy dữ liệu; giao diện không chặn việc chép, mà nhắc ở lần chép nội dung đầu tiên sau mỗi lần tải trang rằng nội dung chứa dữ liệu thuê bao thật.

Popup không có nút tải frame về dạng PCAP. Viewer làm việc với bằng chứng đã đóng gói, không với trace. Trace Custodian lấy được frame từ Studio, ở chương E.5, và việc đó được ghi audit.

Tóm lại, popup đặt lời giải thích của người soạn lên trước, rồi cho ba cách nhìn một message: cây IE với các dấu về chất lượng và key IE, byte với việc tô hai chiều và nhiều data source, và cấu trúc theo spec với giá trị thật đặt cạnh. Khi không có gói hoặc không đọc được, nó nói rõ lý do và vẫn cho tab Spec. Chương E.5 tiếp theo mô tả Studio, nơi các Evidence Pack mà popup này đọc được tạo ra.
