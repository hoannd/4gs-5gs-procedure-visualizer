# Giải pháp kiến trúc chi tiết — Kiến trúc frontend và Home

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Kiến trúc frontend và Home |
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
| Part | 31 of 50 |
| Sections In This Part | §E.1.1 đến §E.2.4 |
| Depends On | B07, D02 |
| Creation Order | 23 of 50 |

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
| 1.6 | 2026-12-28 | Author Agent (Claude) | Mục E.1.6: tên file cấu hình là `config.json`, và trường `static_root` | ADR-PSIM-006 | Platform Architect (Hoan) |
| 1.7 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-002 | Platform Architect (Hoan) |
| 1.8 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-009 | Platform Architect (Hoan) |
| 1.9 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-010 | Platform Architect (Hoan) |
| 1.10 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-003 | Platform Architect (Hoan) |
| 1.11 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-012 | Platform Architect (Hoan) |
| 1.12 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-008 | Platform Architect (Hoan) |
| 1.13 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013, T-1 | Platform Architect (Hoan) |
| 1.14 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013 | Platform Architect (Hoan) |
| 1.15 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-014 | Platform Architect (Hoan) |
| 1.16 | 2026-12-29 | Author Agent (Claude) | Mục E.1.2: popup mở khi có `step` của một message; mục E.1.4: cách mở cây; Bảng E1-5: tiêu điểm theo bề rộng cửa sổ | ADR-PSIM-015 | Platform Architect (Hoan) |
| 1.17 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.18 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Cổng G0 | Platform Architect (Hoan) |
| 1.19 | 2026-12-29 | Author Agent (Claude) | Mục E.2.3: cách diễn chặng nối | K-07, K-09, K-10 | Platform Architect (Hoan) |
| 1.20 | 2026-12-30 | Author Agent (Claude) | Bảng E1-1: lúc tải popup; mục E.1.4: lúc tải trước; Bảng E1-5: tiêu điểm khi dùng bàn phím | ADR-PSIM-016, 017, 019, 020, 024, 025 | Platform Architect (Hoan) |
| 1.21 | 2026-12-30 | Author Agent (Claude) | Các trường của `config.json`; cookie của phiên xem; Viewer khi API ngừng | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | Mục E.1.6: trường `spec_details` của `config.json` | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | Bảng E1-2: `step` của màn hình so sánh là khoá đầy đủ | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Chỗ của UE khi chưa chọn case, đường nối được tô đậm, viền của vùng đã đăng ký, công tắc, bề rộng của bản đồ, ô "Hiện NRF", token `journey` | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Nghĩa của `case` và `story`; bảng của case đổi chữ trước hoạt cảnh; trạng thái đi qua; danh sách `planned`; bốn dòng trước và sau; chỗ của tiêu điểm | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Bảng E1-5: tên của bước bắt đầu bằng chữ đang hiện | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## E.1 Kiến trúc frontend

Chương này mở đầu band E, band về presentation plane. Nó mô tả ứng dụng web mà người dùng nhìn thấy: nó được chia thành phần nào, lấy dữ liệu ra sao, và phải nhanh tới mức nào. Các chương E.2 đến E.6 sau đó mô tả từng màn hình.

Frontend là một ứng dụng một trang, viết bằng TypeScript và React, build bằng Vite, theo Bảng B6-2. Nó không có logic về giao thức. Mọi hiểu biết về 3GPP nằm trong dữ liệu mà band C và band D tạo ra; frontend chỉ vẽ dữ liệu đó. Đây là hệ quả của nguyên tắc N1, tách nội dung khỏi bằng chứng và khỏi trình bày.

Một ràng buộc định hình cả chương: theo AD-12, người xem chỉ cần file tĩnh. Ứng dụng phải chạy đầy đủ cho Viewer khi không có API, không có đăng nhập, và không có server nào ngoài một web server thường.

Các con số về hiệu năng trong chương này là mục tiêu đề xuất, chưa được đo. Chúng sẽ được đo từ R0, trên biến thể 3a.

### E.1.1 Cấu trúc ứng dụng và module

Mục này nêu các module của ứng dụng và quy tắc phụ thuộc giữa chúng. Mục tiêu của cách chia là phần của Viewer nhỏ và độc lập, còn phần của Studio chỉ được tải khi cần.

Hình E1-1 vẽ các module. Cách đọc: mũi tên là quan hệ "dùng"; hàng dưới không được dùng hàng trên.

**Hình E1-1 – Module của frontend và quan hệ phụ thuộc**

```mermaid
flowchart TD
  subgraph APP["Vỏ ứng dụng"]
    SH["app: route, layout chung, đăng nhập"]
  end
  subgraph FE["Tính năng"]
    HO["home"]
    SC["scenario"]
    PO["popup"]
    ST["studio"]
    LI["live"]
  end
  subgraph LIB["Thư viện nội bộ"]
    RD["render: tính layout của sequence diagram"]
    DA["data: lớp truy cập dữ liệu"]
    TY["schema: kiểu sinh từ JSON Schema"]
    UI["ui: thành phần giao diện dùng chung"]
  end
  SH --> HO
  SH --> SC
  SH --> ST
  SH --> LI
  SC --> PO
  ST --> SC
  LI --> SC
  HO --> DA
  SC --> RD
  SC --> DA
  PO --> DA
  ST --> DA
  LI --> DA
  DA --> TY
  RD --> TY
  HO --> UI
  SC --> UI
  PO --> UI
  ST --> UI
```

Theo Hình E1-1, Studio và Live dùng lại màn hình Scenario, không viết lại. Binding editor của Studio là màn hình Scenario với thêm các thao tác sửa. Nhờ vậy điều Trace Custodian thấy khi soạn đúng là điều Viewer sẽ thấy.

Bảng E1-1 nêu trách nhiệm của từng module. Cách đọc: cột "Tải khi" cho biết module nằm trong gói nào của bản build.

**Bảng E1-1 – Trách nhiệm của các module frontend**

| Module | Trách nhiệm | Tải khi |
|---|---|---|
| `app` | Bảng route; khung trang; chọn chế độ static hay online; đăng nhập | Luôn |
| `home` | Bản đồ, hotspot, bảng của case, chế độ đi theo story | Mở Home |
| `scenario` | Màn hình Scenario: thanh công cụ, diagram, dải before và after | Mở một biến thể |
| `popup` | Ba tab của một message | Ngay sau khi diagram hiện, để lần mở đầu tiên không phải chờ |
| `studio` | Tải trace, key, chọn instance, binding editor, review | Vào `/studio/`, sau khi đăng nhập |
| `live` | Timeline trực tiếp | Vào `/live/` |
| `render` | Từ dữ liệu của một màn hình ra toạ độ của từng phần tử; không dùng React và không chạm DOM | Cùng `scenario` |
| `data` | Một giao diện đọc dữ liệu, với hai hiện thực: file tĩnh và API | Luôn |
| `schema` | Kiểu TypeScript sinh từ Phụ lục Z.2 và từ file OpenAPI của API | Lúc build |
| `ui` | Nút, bảng, cây, hộp thoại, theo một bộ token về màu và khoảng cách | Luôn |

Theo Bảng E1-1, gói mà một Viewer tải gồm `app`, `home`, `scenario`, `popup` và các thư viện nội bộ. Mã của Studio và Live nằm ở gói riêng, và một người chỉ xem không bao giờ tải chúng.

Module `render` đáng được nói riêng. Nó là một hàm thuần: nhận dữ liệu của màn hình và kích thước chữ, trả về vị trí của lifeline, mũi tên và nhãn. Vì không phụ thuộc trình duyệt, nó kiểm thử được bằng dữ liệu và ảnh chụp kết quả, và dùng lại được cho việc xuất SVG ở mục E.3.8.

Ba quy tắc phụ thuộc, được kiểm bằng công cụ lint trong CI:

- Module tính năng không dùng lẫn nhau, trừ các mũi tên ở Hình E1-1.
- Chỉ module `data` được gọi mạng. Các module khác nhận dữ liệu qua nó.
- Kiểu dữ liệu của miền chỉ đến từ `schema`. Không module nào tự khai lại kiểu của Binding hay Message Detail.

### E.1.2 Routing và deep link

Mục B.7.5 đã định nghĩa định dạng của deep link. Mục này nêu cách frontend hiện thực nó, và bảng route đầy đủ.

Nguyên tắc: địa chỉ trên thanh URL là nguồn sự thật duy nhất cho việc người xem đang xem gì. Biến thể, màn hình, bước được chọn, pack, tab và node của cây IE đều nằm trong URL. Không có trạng thái lựa chọn nào chỉ sống trong bộ nhớ. Hệ quả là ba hành vi mà người dùng mong đợi tự có: chép link thì người nhận thấy đúng chỗ đó; nút quay lại của trình duyệt đóng popup; tải lại trang không mất vị trí.

Bảng E1-2 liệt kê các route. Cách đọc: cột "Cần đăng nhập" áp dụng ở chế độ online; ở chế độ static, các route có đăng nhập không tồn tại.

**Bảng E1-2 – Bảng route của frontend**

| Route | Màn hình | Tham số chính | Cần đăng nhập |
|---|---|---|---|
| `/` | Chuyển tới Home của thế hệ dùng lần trước, mặc định là 4G | — | Không |
| `/h/<gen>` | Home | `case`, `story` | Không |
| `/s/<gen>/<variant>/<screen>` | Scenario và popup | `step`, `pack`, `msg`, `tab`, `ie`, `rev`, theo Bảng B7-5 | Chỉ khi pack là `raw` |
| `/c/<variant>` | So sánh 4G và 5GS của một biến thể | `step`, là khoá đầy đủ của bước, ví dụ `5g/4a/main/s7` | Không |
| `/studio/traces`, `/studio/traces/<id>` | Danh sách trace; một trace | — | Có |
| `/studio/instances/<id>` | Một Procedure Instance | — | Có |
| `/studio/bindingsets/<id>` | Binding editor | `step` | Có |
| `/studio/review` | Danh sách việc của Reviewer | — | Có |
| `/live/<session_id>` | Màn hình Live | — | Có |

Theo Bảng E1-2, popup không có route riêng. Nó là một trạng thái của route Scenario: có tham số `step` của một message thì popup mở, không cần `tab`. Khi không có `tab`, Hình E4-4 chọn tab mở sẵn. Cách này giữ cho diagram vẫn hiện cạnh popup, và việc đóng popup chỉ là bỏ tham số. Một lần đóng cũng bỏ chọn bước. Điều này theo ADR-PSIM-015, điểm Y-1.

Hai tham số của Home nói hai điều khác nhau. `case` là case có bảng đang mở; khi chỉ có `case`, UE ở vị trí và trạng thái trước case đó. `story` là số của chặng vừa kể xong, từ 1 đến 18; khi có nó, UE ở vị trí và trạng thái sau chặng đó. Cần `story` vì một case có thể có mặt ở nhiều chặng, ví dụ case 3 ở bốn chặng. Điều này theo ADR-PSIM-092, điểm ST-1.

Việc đổi tham số có hai kiểu. Chọn một bước thêm một mục vào lịch sử của trình duyệt, để nút quay lại hoạt động. Đổi tab hoặc chọn một node trong cây IE thay mục hiện tại, không thêm mục mới; nếu không, người dùng phải bấm quay lại hàng chục lần để ra khỏi một popup.

**Web server.** Các route trên là đường dẫn thật, không dùng dấu thăng. Web server phải trả trang gốc của ứng dụng cho mọi đường dẫn dưới `/h/`, `/s/`, `/c/`, `/studio/` và `/live/`, như mục B.7.5 đã nêu. Với nơi không đặt được cấu hình đó, ví dụ khi mở gói mang đi từ một web server tối giản, bản build có một chế độ thay thế: đặt route sau dấu thăng. Hai chế độ dùng cùng mã; chỉ khác một tham số lúc build. Link sinh ra ở chế độ này không dùng chung được với chế độ kia, và giao diện ghi rõ điều đó khi chép link.

Mục B.7.5 cũng nêu hành vi khi một định danh trong link không còn. Frontend hiện thực Bảng B7-6 ở một chỗ duy nhất: một hàm giải link, chạy trước khi màn hình được vẽ, trả về thứ gần nhất mở được và một thông báo nếu có khác biệt.

### E.1.3 State và tải dữ liệu

Một ứng dụng một trang dễ rối khi mọi thứ nằm chung một kho trạng thái. Mục này chia trạng thái thành ba loại và giao mỗi loại cho một công cụ.

Bảng E1-3 nêu ba loại. Cách đọc: cột "Sống ở đâu" là nơi giữ giá trị; cột cuối là thư viện theo Bảng B6-2.

**Bảng E1-3 – Ba loại trạng thái của frontend**

| Loại | Ví dụ | Sống ở đâu | Công cụ |
|---|---|---|---|
| Dữ liệu từ server | Biến thể, binding, message detail, Spec Entry | Bộ đệm theo khoá, là đường dẫn của file | TanStack Query |
| Lựa chọn của người xem | Bước, pack, tab, node của cây IE | URL | React Router |
| Tuỳ chỉnh giao diện | Mức zoom, lifeline đang ẩn, theme, ngôn ngữ | Bộ nhớ; phần nên giữ thì lưu ở trình duyệt | Zustand |

Theo Bảng E1-3, không có kho trạng thái chung cho dữ liệu của miền. Một component cần binding của pack nào thì hỏi lớp `data` theo mã pack; nếu đã có trong bộ đệm thì nhận ngay.

Hình E1-2 vẽ luồng dữ liệu khi người xem bấm một bước. Cách đọc: đi từ trên xuống.

**Hình E1-2 – Luồng dữ liệu khi mở popup**

```mermaid
sequenceDiagram
  participant U as Người xem
  participant R as Router
  participant C as Component popup
  participant Q as Bộ đệm của lớp data
  participant S as Static root hoặc API
  U->>R: bấm bước s2
  R->>C: URL có step=s2
  C->>Q: xin binding của pack, đã có sẵn
  Q-->>C: message key 1532.0, spec key
  par Hai lần tải song song
    C->>Q: xin message detail 1532.0
    Q->>S: GET, nếu chưa có trong bộ đệm
    S-->>Q: JSON
  and
    C->>Q: xin Spec Entry
    Q->>S: GET, nếu chưa có trong bộ đệm
    S-->>Q: JSON
  end
  Q-->>C: dữ liệu
  C-->>U: popup với ba tab
```

Theo Hình E1-2, hai file của popup được tải song song. Lớp `data` biết file nào bất biến, theo Bảng B7-4. File bất biến được giữ trong bộ đệm suốt phiên và không bao giờ được hỏi lại. Hai file con trỏ được hỏi lại khi người xem quay lại tab của trình duyệt, để thấy bản mới xuất bản.

Lớp `data` có một giao diện và hai hiện thực. Hiện thực thứ nhất đọc file tĩnh. Hiện thực thứ hai gọi API, cho pack `raw` và cho mọi dữ liệu của Studio. Cả hai trả về cùng kiểu, sinh từ cùng lược đồ. Component không biết dữ liệu đến từ đâu.

Về kiểm dữ liệu lúc chạy: frontend tin lược đồ, vì file do chính pipeline của dự án ghi và đã được kiểm khi ghi. Nó chỉ kiểm một thứ ở mỗi file: `schema_version`. Khi gặp một phiên bản mới hơn phiên bản nó hiểu, nó báo người xem tải lại ứng dụng. File `current.json` có trường phiên bản ứng dụng tối thiểu cho đúng mục đích này, theo Bảng B7-2.

Trạng thái tuỳ chỉnh được lưu ở trình duyệt chỉ gồm sở thích: theme, ngôn ngữ, thế hệ dùng lần trước. Không dữ liệu nào của trace được lưu ở trình duyệt ngoài bộ đệm HTTP thông thường. Với pack `raw`, API đặt chính sách cache không lưu, để dữ liệu thuê bao không nằm lại trên đĩa của máy người xem.

### E.1.4 Ngân sách hiệu năng

Yêu cầu QR-01 đòi popup mở nhanh. Mục này biến yêu cầu đó thành các con số cho từng phần, và nêu kỹ thuật để đạt.

Bảng E1-4 nêu ngân sách. Cách đọc: mọi con số là mục tiêu đề xuất, đo trên một máy văn phòng thông thường qua mạng nội bộ; chúng chưa được đo.

**Bảng E1-4 – Ngân sách hiệu năng của frontend**

| Hạng mục | Mục tiêu | Kỹ thuật chính |
|---|---|---|
| Mã JavaScript của Viewer, sau nén | Dưới 250 KB | Tách gói theo route; Studio và Live ở gói riêng |
| Home hiện đầy đủ, lần đầu | Dưới 2 giây | Một file chỉ mục; bản đồ là SVG vẽ từ dữ liệu |
| Mở một màn hình Scenario có 60 bước | Dưới 500 mili giây từ lúc có dữ liệu | Layout là hàm thuần, chạy một lần mỗi màn hình |
| Zoom và kéo diagram | Mượt, không giật thấy được | Biến đổi cả nhóm SVG; không tính lại layout |
| Mở popup, phân vị 95 | Dưới 300 mili giây, theo QR-01 | Tải trước; hai file song song; file bất biến có cache |
| Cuộn cây IE có 5 000 node | Mượt | Chỉ vẽ các dòng đang thấy, bằng TanStack Virtual |
| Tab Hex của một frame 9 000 byte | Hiện trong 100 mili giây | Giải mã base64 khi mở tab; vẽ theo dòng, có ảo hoá |

Theo Bảng E1-4, mục tiêu khó nhất là popup. Ba kỹ thuật phục vụ nó:

- **Tải trước.** Khi con trỏ dừng trên một bước 100 mili giây, hoặc khi bước nhận tiêu điểm, ứng dụng tải trước message detail và Spec Entry của bước đó. Con trỏ chỉ lướt qua thì không tải. Khi người xem bấm, dữ liệu thường đã có.
- **File nhỏ.** Message detail chỉ chứa một PDU, theo mục C.4.4, không chứa cả frame với mọi tầng. Proxy phục vụ bản nén sẵn.
- **Vẽ dần.** Popup hiện khung và thông tin frame ngay; cây IE và hex được điền khi dữ liệu về. Cây mở sẵn các tầng đầu theo mục E.4.2; các tầng còn gập chỉ được vẽ khi mở.

Với diagram, tôi chọn không ảo hoá. Một màn hình có tối đa khoảng một trăm bước; SVG với vài trăm phần tử vẽ nhanh trên mọi trình duyệt hiện nay. Ảo hoá diagram sẽ làm khó việc tìm kiếm trong trang, việc in và việc xuất SVG. Nếu số đo ở R1 cho thấy màn hình dài bị chậm, biện pháp đầu tiên là chia màn hình trong nội dung, theo mục A.5.4, không phải thêm kỹ thuật vào renderer.

Ngân sách được kiểm tự động. CI đo kích thước gói ở mỗi thay đổi và từ chối khi vượt. Kiểm thử đầu cuối, ở mục G.3.5, đo thời gian mở popup trên dữ liệu mẫu.

### E.1.5 Accessibility, i18n và theme

Yêu cầu QR-09 đòi giao diện dùng được bằng bàn phím và không dựa riêng vào màu. Mục này nêu cách đạt, cùng với hai chủ đề gần: ngôn ngữ và theme.

Một sequence diagram là hình vẽ, và hình vẽ khó tiếp cận với người dùng trình đọc màn hình. Nhưng nội dung của nó là một danh sách có thứ tự: bước 1, từ node này tới node kia, message gì. Đó là cơ sở của giải pháp. Bảng E1-5 nêu các biện pháp. Cách đọc: mức mục tiêu là WCAG 2.1 mức AA.

**Bảng E1-5 – Biện pháp accessibility**

| Nhu cầu | Biện pháp |
|---|---|
| Đọc diagram bằng trình đọc màn hình | Mỗi màn hình có một dạng danh sách song song với hình vẽ: các bước theo thứ tự, mỗi bước là một câu có đủ số bước, hai đầu, tên message và trạng thái binding. Người xem chuyển được giữa hình và danh sách. Trong hình, tên của bước bắt đầu bằng chữ đang hiện, theo đúng thứ tự |
| Điều hướng bằng bàn phím | Phím mũi tên đi qua các bước, và tiêu điểm ở lại bước đang chọn; Enter đưa tiêu điểm vào popup; Escape đóng; Tab đi qua thanh công cụ. Bước đang chọn có viền rõ |
| Không dựa riêng vào màu | Trạng thái binding có nét vẽ và biểu tượng riêng, theo Bảng C8-3. Trạng thái của UE có hình dạng và nhãn, theo Bảng D2-4 |
| Tương phản | Màu chữ và nền đạt tỉ lệ tương phản của mức AA ở cả hai theme |
| Hộp thoại | Popup là một hộp thoại đúng chuẩn, và luôn trả tiêu điểm về bước khi đóng. Trên cửa sổ hẹp hơn 60 rem, nó phủ trang và giữ tiêu điểm bên trong. Trên cửa sổ rộng hơn, nó đứng cạnh diagram và không giữ tiêu điểm, để người xem chọn được bước khác |
| Chuyển động | Hoạt cảnh của story tắt khi hệ điều hành báo người dùng muốn giảm chuyển động; khi đó biểu tượng nhảy thẳng tới vị trí mới |
| Phóng to | Giao diện dùng được ở mức phóng 200 phần trăm; cỡ chữ của diagram chỉnh được |

Theo Bảng E1-5, dạng danh sách không phải là phần phụ. Nó dùng cùng dữ liệu với hình vẽ và luôn đồng bộ. Nó cũng có ích cho người sáng mắt: tìm kiếm trong trang, sao chép danh sách bước, và đọc trên màn hình hẹp.

**Ngôn ngữ.** Giao diện có hai lớp văn bản. Lớp thứ nhất là chuỗi của ứng dụng: nhãn nút, thông báo. Lớp thứ hai là văn bản của nội dung: tiêu đề, mô tả, lời giải thích trong Scenario Pack. Lớp đầu nằm trong bảng chuỗi của ứng dụng, có tiếng Việt và tiếng Anh. Lớp sau đến từ dữ liệu, theo mục D.1.2, nơi mỗi trường mô tả có thể có nhiều ngôn ngữ. Khi nội dung không có bản của ngôn ngữ đang chọn, giao diện hiện bản tiếng Việt và không báo lỗi.

Tên message, tên IE, tên giao diện và tên node không được dịch. Chúng là thuật ngữ của 3GPP, và người xem cần đúng những chữ đó để tra spec. Nhãn trong cây giải mã cũng không được dịch; chúng là đầu ra của Wireshark.

**Theme.** Có hai theme: sáng và tối. Mọi màu đến từ một bộ token đặt tên theo vai trò, ví dụ "nền", "chữ chính", "trạng thái connected", "mũi tên có gói". Token `journey`, màu cam đậm, dành cho hotspot và đường đi của UE trên bản đồ Home. Component không ghi mã màu trực tiếp. File `states.yaml` của Scenario Pack tham chiếu tên token, không tham chiếu mã màu, theo mục D.2.3. Bản in dùng một bộ token thứ ba, đen trên trắng, ở mục E.3.8.

### E.1.6 Chế độ static và chế độ online

Cùng một bản build chạy ở hai chế độ đầu của Bảng B3-3. Mục này nêu cách ứng dụng biết mình đang ở chế độ nào, và mỗi chế độ có gì.

Ứng dụng đọc một file cấu hình nhỏ khi khởi động, đặt cạnh trang gốc. File này ghi địa chỉ của static root, địa chỉ của API nếu có, và địa chỉ của dịch vụ đăng nhập nếu có. Đổi chế độ là đổi file này; không cần build lại. Tên file là `config.json`. Trường `static_root` là địa chỉ của static root; một địa chỉ tương đối được tính từ trang gốc. Các trường còn lại là `api_root`, `viewer_login`, `oidc_issuer`, `oidc_client_id` và `spec_details`; mục E.4.5 mô tả trường cuối. Trong bản cài đặt, proxy viết file này từ biến môi trường. Hình E1-3 vẽ việc khởi động. Cách đọc: đi từ trên xuống.

**Hình E1-3 – Khởi động và chọn chế độ**

```mermaid
flowchart TD
  A["Tải trang gốc và file cấu hình"]
  B["Tải current.json từ static root"]
  C{"File cấu hình có địa chỉ API?"}
  D["Chế độ static: chỉ có Home, Scenario, popup và so sánh"]
  E{"API trả lời?"}
  F["Chế độ online: thêm nút đăng nhập, Studio và Live theo vai"]
  G["Chế độ static tạm thời, kèm thông báo API không sẵn sàng"]
  A --> B
  B --> C
  C -->|"Không"| D
  C -->|"Có"| E
  E -->|"Có"| F
  E -->|"Không"| G
```

Theo Hình E1-3, việc API ngừng không làm Viewer ngừng. Người xem vẫn đi qua story và mở popup của các pack đã xuất bản. Chỉ các chức năng tạo dữ liệu mới mất. Đây là một lợi ích vận hành của AD-12. Điều này đúng khi `PSIM_VIEWER_LOGIN` là `open`; với `required`, API ngừng thì proxy không cho đọc file.

Bảng E1-6 nêu chức năng theo chế độ. Cách đọc: dấu gạch nghĩa là không có.

**Bảng E1-6 – Chức năng theo chế độ**

| Chức năng | Static | Online, chưa đăng nhập | Online, đã đăng nhập |
|---|---|---|---|
| Home, Scenario, so sánh | Có | Có | Có |
| Popup của pack `pseudonymized` | Có | Có | Có |
| Popup của pack `raw` | — | — | Theo vai |
| Studio | — | — | Trace Custodian, Reviewer, Content Author |
| Live | — | — | Trace Custodian, Reviewer |
| Audit | — | — | Admin |

Theo Bảng E1-6, ở chế độ online, người chưa đăng nhập thấy đúng thứ mà chế độ static cho thấy. Việc có đòi đăng nhập ngay cả để xem hay không là quyết định triển khai, đặt ở proxy, không ở ứng dụng; mục G.1.2 nêu các lựa chọn.

Đăng nhập dùng OIDC, theo luồng dành cho ứng dụng chạy trong trình duyệt. Token được giữ trong bộ nhớ của trang, không lưu ở kho lưu trữ của trình duyệt. Khi proxy đòi đăng nhập để xem, token truy cập cũng nằm trong cookie `psim_viewer`. Cookie này là `HttpOnly`, `SameSite=Strict`, và chỉ được gửi tới `/static/`. Sau khi tải lại, trang xin token mới từ phiên của IdP; trang không xin token khi không ai dùng nó. Vai của người dùng lấy từ token; giao diện ẩn các mục mà vai không được dùng, và API kiểm lại ở mọi lời gọi. Việc ẩn ở giao diện chỉ để tiện cho người dùng; nó không phải biện pháp bảo mật.

Tóm lại, frontend là một ứng dụng một trang chia theo tính năng, với URL làm nguồn sự thật cho lựa chọn, một lớp truy cập dữ liệu có hai hiện thực, và ngân sách hiệu năng cho từng phần. Nó chạy đủ cho người xem chỉ với file tĩnh. Chương E.2 mô tả màn hình đầu tiên trong số đó.

## E.2 Màn hình Home

Chương này mô tả màn hình mở đầu: bản đồ của story. Dữ liệu của nó đã được định nghĩa ở chương D.2: topology, trạng thái, hotspot và hành trình. Chương này nêu cách dữ liệu đó thành màn hình, và các tương tác.

Màn hình Home hiện thực yêu cầu FR-01 và nửa đầu của FR-02: người xem thấy 11 case ở cả hai thế hệ, và đi được từ một case tới một biến thể.

### E.2.1 Bố cục và thành phần

Mục này nêu các vùng của màn hình và thành phần trong mỗi vùng.

Hình E2-1 vẽ bố cục. Cách đọc: các khung lồng nhau ứng với các vùng trên màn hình, từ trên xuống.

**Hình E2-1 – Bố cục của màn hình Home**

```mermaid
flowchart TD
  subgraph PAGE["Màn hình Home"]
    subgraph TOP["Thanh trên"]
      T1["Tên sản phẩm"]
      T2["Công tắc 4G và 5GS"]
      T3["Ngôn ngữ, theme, đăng nhập"]
    end
    subgraph MID["Vùng chính"]
      M1["Bản đồ: thành phố, vùng, node, đường nối, hotspot, biểu tượng UE"]
      M2["Bảng của case: mở khi một hotspot được chọn"]
    end
    subgraph BOT["Thanh dưới"]
      B1["Điều khiển story: lui, tới, thanh tiến độ 11 case"]
      B2["Chú giải trạng thái của UE"]
    end
  end
  TOP --> MID
  MID --> BOT
```

Theo Hình E2-1, bản đồ chiếm phần lớn màn hình. Bảng của case mở bên cạnh bản đồ, không che nó, để người xem vẫn thấy case đang ở đâu.

Bảng E2-1 nêu các thành phần và nguồn dữ liệu của chúng. Cách đọc: cột "Nguồn" trỏ tới mục của chương D.2.

**Bảng E2-1 – Thành phần của màn hình Home**

| Thành phần | Vẽ gì | Nguồn |
|---|---|---|
| Bản đồ | Một SVG dựng từ lưới ô: vùng, node, đường nối | `topology-4g.yaml` hoặc `topology-5g.yaml`, mục D.2.1 và D.2.2 |
| Hotspot | Nhãn có số và tên case, tại vị trí của case | Danh sách `hotspots`, mục D.2.4 |
| Biểu tượng UE | Một biểu tượng, ở vị trí và trạng thái hiện tại của story | Hành trình và `states.yaml`, mục D.2.3 |
| Bảng của case | Tình huống, bốn điều trước và sau, danh sách biến thể. Khi chưa chọn case, chỗ này có danh sách mười một case | `story.yaml` và chỉ mục biến thể; Bảng D2-5 |
| Điều khiển story | Nút lui và tới; mười một mốc trên thanh tiến độ | Danh sách chặng trong `story.yaml` |
| Chú giải | Các dòng của Bảng D2-4 áp dụng cho thế hệ đang chọn; ở 5GS có thêm ô đánh dấu "Hiện NRF". Lựa chọn ở ô này không được nhớ sau khi rời trang | `states.yaml` |

Theo Bảng E2-1, mọi thành phần vẽ từ dữ liệu. Không có hình nền vẽ sẵn. Thêm một eNB vào file topology thì bản đồ có thêm một eNB, không cần sửa mã. Điều này cũng phục vụ Extension Pack: bản đồ hai PLMN cho roaming, ở mục F.3.3, là một file topology khác, vẽ bằng cùng thành phần.

**Đường nối.** Khi UE có kết nối với mạng lõi, các đường từ trạm của nó tới mạng lõi được tô đậm và có tên. Đường của các trạm khác thì nhạt; tên của chúng hiện khi rê chuột. SBI và S10 dùng màu trung tính.

**Vùng đã đăng ký.** Các vùng cạnh nhau trong danh sách của UE có một viền nét đứt chung, với chữ "Vùng đã đăng ký" ở cả hai thế hệ. UE ở trạng thái Off thì không có viền này.

Node trên bản đồ dùng cùng biểu tượng và cùng nhãn với lifeline của diagram, qua trường `lifeline` của file topology. Người xem thấy MME trên bản đồ và thấy lại đúng biểu tượng đó ở đầu một cột của diagram.

Trên màn hình hẹp, bảng của case mở thành một lớp phủ từ dưới lên, và thanh dưới thu lại còn điều khiển story. Bản đồ co tới 832 pixel nhờ lưới ô. Hẹp hơn mức đó, khung của bản đồ cuộn ngang, và tự cuộn tới chỗ của UE; nhờ vậy chữ vẫn đọc được trên điện thoại.

### E.2.2 Công tắc 4G và 5GS

Công tắc là thành phần nhỏ có hệ quả lớn: nó đổi cả bản đồ. Mục này nêu hành vi của nó.

Nguyên tắc đã nêu ở mục D.2.2: hai bản đồ dùng chung địa lý. Khi đổi công tắc, thành phố, vùng và trạm giữ nguyên vị trí; node đổi tên và biểu tượng theo Bảng D2-3. Bảng E2-2 nêu điều giữ lại và điều đổi. Cách đọc: mỗi dòng là một phần của trạng thái màn hình.

**Bảng E2-2 – Hành vi khi đổi công tắc 4G và 5GS**

| Phần | Khi đổi công tắc |
|---|---|
| URL | Đổi từ `/h/4g` sang `/h/5g`, hoặc ngược lại; các tham số khác được giữ khi người xem đang ở Home. Từ màn hình Scenario, công tắc mở Home không có tham số |
| Case đang chọn | Giữ nguyên số case; bảng của case hiện tên và biến thể của thế hệ mới |
| Vị trí trong story | Giữ nguyên chặng |
| Node của bản đồ | Node có tương ứng thì đổi nhãn tại chỗ; node chỉ có ở một thế hệ thì hiện ra hoặc ẩn đi |
| Biểu tượng UE | Giữ vị trí; trạng thái đổi sang tên của thế hệ mới; trạng thái inactive chỉ có ở 5GS |
| Chú giải | Đổi theo thế hệ |

Theo Bảng E2-2, công tắc không đưa người xem về đầu. Một người đang xem case 6 ở 4G bấm công tắc thì thấy case 6 ở 5GS. Đây là cách màn hình Home phục vụ quyết định Q2: cùng một câu chuyện, kể bằng hai thế hệ.

Việc đổi nhãn tại chỗ có một hoạt cảnh ngắn, để mắt người xem theo được node nào thành node nào. S-GW thành SMF và P-GW thành UPF tại chỗ, theo Bảng D2-8. Hoạt cảnh này tuân theo cùng quy tắc giảm chuyển động ở Bảng E1-5.

Có một trường hợp không đối xứng: người xem đang ở nhánh RRC_INACTIVE của 5GS và bấm sang 4G. 4G không có nhánh đó. Màn hình khi đó chuyển về nhánh idle của cùng case, và hiện một dòng báo rằng 4G không có trạng thái tương ứng.

Lựa chọn thế hệ được nhớ ở trình duyệt, là một trong các tuỳ chỉnh ở mục E.1.3. Lần mở sau, route gốc đưa người xem về thế hệ đó.

### E.2.3 UE story và hoạt cảnh trạng thái

Chế độ đi theo story biến bản đồ thành một bài kể. Mục này nêu điều xảy ra ở mỗi chặng.

Khi người xem bấm tới, màn hình chạy một chuỗi ngắn. Hình E2-2 vẽ chuỗi đó cho một chặng có di chuyển, ví dụ case 6. Cách đọc: thời gian đi từ trên xuống; cả chuỗi dài khoảng một tới hai giây.

**Hình E2-2 – Hoạt cảnh của một chặng của story**

```mermaid
sequenceDiagram
  participant U as Người xem
  participant C as Điều khiển story
  participant M as Bản đồ
  participant P as Bảng của case
  U->>C: bấm tới
  C->>P: mở bảng của case 6
  P-->>U: tình huống, trạng thái trước và sau, nút mở biến thể của story
  C->>M: chặng kế tiếp là case 6
  M->>M: tô sáng hotspot của case 6
  M->>M: di chuyển biểu tượng UE từ eNB-1 tới eNB-2
  M->>M: đổi trạng thái của biểu tượng, nếu case làm đổi trạng thái
  M->>M: đổi đường nối đang hoạt động, từ eNB-1 sang eNB-2
```

Theo Hình E2-2, hoạt cảnh có ba phần mang nghĩa: UE ở đâu, UE ở trạng thái nào, và UE đang nối với node nào. Phần thứ ba thường bị bỏ qua nhưng quan trọng: sau handover, đường từ UE tới mạng lõi đi qua trạm khác; sau case 11, nó đi qua bộ node lõi của City 2. Bảng của case đổi chữ ngay khi người xem bấm, và hoạt cảnh chạy cùng lúc, nên người đọc không phải chờ. Nút lui, việc tải lại trang và nút quay lại của trình duyệt không chạy hoạt cảnh: bản đồ hiện thẳng trạng thái cuối.

Bảng E2-3 nêu cách các loại chặng được diễn. Cách đọc: mỗi dòng là một loại chặng, theo đồ thị ở Hình D2-3 và Hình D2-5.

**Bảng E2-3 – Cách diễn các loại chặng**

| Loại chặng | Ví dụ | Bản đồ diễn |
|---|---|---|
| Đổi trạng thái tại chỗ | Case 1, 3, 4 | Biểu tượng đổi màu và hình dạng; đường nối xuất hiện hoặc mờ đi |
| Vòng tại chỗ | Case 5 | Biểu tượng sáng lên theo trạng thái connected trong chốc lát rồi về idle |
| Di chuyển, giữ trạng thái | Case 6, 7 | Biểu tượng đi dọc đường của hotspot; đường nối đổi trạm |
| Di chuyển, có cập nhật vùng | Case 8, 9 | Như trên; thêm việc vùng đã đăng ký được vẽ lại quanh vị trí mới |
| Rời mạng | Case 2, 10 | Biểu tượng về trạng thái off; với case 10, nó đi ra mép của City 1 |
| Chặng nối | Case 3 lặp lại giữa case 4 và 5 | Như loại "Đổi trạng thái tại chỗ", ở vị trí hiện tại của UE; bảng của case hiện `note` của chặng |
| Vào mạng ở nơi khác | Case 11 | Biểu tượng xuất hiện ở City 2; đường nối đi tới node lõi của City 2; đường giữa hai thành phố sáng lên trong chốc lát |

Theo Bảng E2-3, vùng đã đăng ký, tức TAI list hoặc Registration Area, là một phần tử được vẽ và thay đổi theo story. Nó giải thích bằng hình vì sao case 7 không có cập nhật vùng mà case 9 thì có.

**Trạng thái đi qua.** Ở case 5 và case 9, UE sáng lên connected trong chốc lát rồi về idle. Lệnh build tính các trạng thái này từ những bước loại `state` của biến thể, rồi ghi vào trường `states_between` của chỉ mục nội dung. Mã của web vì vậy không cần biết case nào có trạng thái đi qua.

**Chặng nối.** Bảng của case hiện `note` của chặng thay cho tình huống của case, và bản đồ không tô sáng hotspot. Tình huống và hotspot của case nói về trạm 1, còn ở chặng nối UE có thể đang ở trạm khác.

Hoạt cảnh chỉ minh hoạ. Nó không chứa nội dung nào mà bảng của case không có ở dạng chữ. Người dùng trình đọc màn hình, hoặc người đã tắt chuyển động, nhận đủ thông tin từ bảng.

Người xem không bắt buộc phải đi theo thứ tự. Thanh tiến độ có mười một mốc bấm được, mỗi case một mốc. Chặng nối của Bảng D2-7 không có mốc riêng: nó nằm giữa hai mốc và chạy khi người xem bấm tới. Ngoài ra, hotspot nào trên bản đồ cũng bấm được. Khi nhảy tới một case, biểu tượng UE được đặt vào vị trí và trạng thái trước case đó, tính từ danh sách chặng. Khi chưa chọn case, UE ở điểm bắt đầu của câu chuyện: trạm 1, trạng thái Off. Số case không có trong thế hệ đang xem được coi như chưa chọn.

### E.2.4 Chọn case và chọn biến thể

Mục này nêu bước cuối trên Home: từ bảng của case tới màn hình Scenario. Luồng điều hướng đã có ở Hình D2-4; ở đây là chi tiết của tương tác.

Bảng của case có ba phần, từ trên xuống: tình huống của UE, bằng một đoạn văn ngắn; một bảng nhỏ nêu bốn điều trước và sau, là chỗ của UE, trạng thái theo Bảng D2-4, node đang nối tới và vùng đã đăng ký; và danh sách biến thể. Bảng nhỏ này nêu bằng chữ mọi điều mà hoạt cảnh diễn. Mỗi dòng của danh sách mang các thông tin ở Bảng D2-5.

Thứ tự của danh sách theo ba quy tắc:

1. Biến thể của story đứng đầu, và là dòng được chọn sẵn.
2. Các biến thể còn lại theo thứ tự chữ cái của mã.
3. Ở 5GS, các biến thể RRC_INACTIVE đứng trong một nhóm riêng ở cuối, theo Bảng D2-6.

Bấm một dòng mở màn hình Scenario của biến thể đó, ở màn hình đầu tiên, với pack mặc định. URL đổi sang dạng `/s/<gen>/<variant>/<screen>`. Nút quay lại của trình duyệt đưa người xem về Home, với đúng case đó còn được chọn, vì lựa chọn case nằm trong URL của Home.

Tình trạng bằng chứng trên mỗi dòng đến từ chỉ mục evidence, một trong hai file con trỏ. Nó có ba dạng: "chưa có trace"; "có trace", kèm số bước có gói trên tổng số bước bind được; và, khi biến thể có pack với outcome lỗi, thêm một dấu báo có kết cục lỗi để xem. Người xem đang tìm ví dụ về một lần Attach bị từ chối thấy ngay case nào có.

Một biến thể chưa có nội dung, vì chưa tới lượt trong lộ trình, vẫn có trong danh sách với ghi chú "đang soạn", và không bấm được. Danh sách 53 biến thể vì vậy hiện đủ ngay từ R1, và người xem thấy phạm vi của sản phẩm trước khi nó đầy. Mã và tên của các biến thể này nằm ở danh sách `planned` của `story.yaml`. Khi một biến thể có file, tên thật nằm ở file đó, và lệnh build báo lỗi cho tới khi dòng của nó ở `planned` được bỏ.

Toàn bộ bảng dùng được bằng bàn phím: mũi tên lên xuống đi qua các biến thể, Enter mở, Escape đóng bảng và trả tiêu điểm về hotspot. Khi người xem bấm một link tới case trên trang Home, ví dụ một hotspot, tiêu điểm vào dòng đầu của danh sách, nên Enter mở được ngay. Khi người xem bấm "Tới", tiêu điểm ở lại nút đó.

Tóm lại, màn hình Home vẽ bản đồ từ dữ liệu của chương D.2, giữ nguyên địa lý khi đổi thế hệ, kể story bằng ba dấu hiệu là vị trí, trạng thái và đường nối, và đưa người xem tới một biến thể qua bảng của case. Chương E.3 tiếp theo mô tả màn hình mà bảng đó mở ra: sequence diagram.
