# EXC-013 Cloud Development Environment

IMP-PSIM-001 bản 1.1 giả định một máy phát triển riêng. Ở R0 và R1, việc phát triển chạy trên máy cloud của Claude Code. Bản ghi này nói chỗ nào của IMP không áp dụng, vì sao, và cách giữ an toàn. Dạng của nó theo Common Coding Convention, Annex C. Bảng 1 là nội dung của bản ghi.

**Bảng 1 - Bản ghi ngoại lệ EXC-013**

| Trường | Giá trị |
|---|---|
| Record ID | EXC-013 |
| Rule | IMP-PSIM-001 Mục 3.2 (lớp chặn 2 và 3), Mục 3.6 (quyền, sandbox, hook), Mục 4.1 và 4.3 (máy phát triển riêng), Mục 4.5 (nơi đặt kho spec, và ai tải); PRE-07 không còn chặn R0-01 |
| Place | Mọi phiên cloud của Claude Code làm việc trên repo này |
| Reason | Owner chọn cloud làm môi trường phát triển chính cho R0, để bắt đầu mà không phải dựng máy trước |
| Risk | Trung bình. Đĩa của máy cloud mất sau phiên. Thread của project không áp dụng luật quyền và hook ở `.claude/settings.json` |
| Protection | Bảng 2 |
| Proposed by | Author Agent (Claude), 2026-12-25 |
| Source | Lời duyệt của Owner ngày 2026-12-25, trong project: dùng cloud cho R0, đẩy mã lên GitHub thường xuyên, có script dựng lại môi trường |
| Approved by | Platform Architect (Hoan): việc dùng cloud, 2026-12-25; câu chữ của bản ghi được duyệt khi merge, theo PF-6 |
| End date | Cổng G1, hoặc khi máy phát triển của PRE-07 sẵn sàng |
| Extension | Gia hạn từ cổng G0 tới cổng G1. Owner chọn trên thẻ quyết định, 2026-12-29 |
| Status | Approved, từ lúc merge |

Theo Bảng 1, rủi ro đáng chú ý nhất là ba hook và các luật deny không chạy trong thread của project. Tài liệu của Claude Code nói rõ điều đó, và chúng chỉ chạy trong một phiên Claude Code thường. Bảng 2 nêu thứ thay cho từng luật. Cách đọc: cột cuối cho biết máy hay người giữ luật đó trên cloud.

**Bảng 2 - Cách giữ từng luật trên máy cloud**

| Luật | Thay bằng | Ai giữ |
|---|---|---|
| Trace thật và key thật không tới model cloud (X-8) | Chúng không được đưa lên máy cloud. Đây là lớp 1 của IMP Mục 3.2, và là lớp chính | Owner |
| Không commit hay push vào `main` | Hook của Git, do script cài | Máy |
| Format và `make check` trước khi xong | Hook của Git, và pipeline `ci` | Máy |
| Không sửa SAD và `expected/` của golden | Luật trong `CLAUDE.md`; Owner xem diff khi merge. Với `expected/`: job `lint-branch-name` từ chối mọi nhánh khác `test/PSIM-<n>-update-golden-<tên>` | Người; máy với `expected/` |
| Sandbox của lệnh shell | Máy ảo riêng của từng phiên, với danh sách host được phép | Máy |
| Mã không mất khi máy bị thu hồi | Commit và push sau mỗi phần việc | Claude Code |
| Môi trường giống nhau giữa các phiên | `tools/cloud/setup_cloud_environment.sh`, bản pin và lockfile | Máy |

Bảng 2 cho thấy một luật chỉ còn người giữ: không sửa SAD. Từ R0-09, `expected/` có phép kiểm riêng ở CI, là `tools/ci/check_expected_results.sh`.

Hình 1 vẽ một phiên cloud, từ lúc bắt đầu tới lúc máy bị thu hồi.

```mermaid
flowchart LR
    A["Phiên mới, repo vừa clone"] --> B["Chạy setup_cloud_environment.sh"]
    B --> C["Làm một phần việc"]
    C --> D["make check"]
    D --> E["Commit và push lên nhánh của issue"]
    E --> F{"Còn việc?"}
    F -->|"Có"| C
    F -->|"Không"| G["Pull request, Owner merge"]
    G --> H["Máy bị thu hồi, không mất gì"]
```

**Hình 1 - Vòng đời của một phiên cloud**

Hình 1 cho thấy GitHub là nơi duy nhất giữ mã lâu dài. Máy cloud có bốn nhân và khoảng 15 GB bộ nhớ, thấp hơn đề xuất của IMP Mục 4.1. Vì vậy số đo hiệu năng của R0-15 cần được lấy trên máy chủ thật, hoặc phải ghi rõ là đo trên cloud.

**Kho spec của 3GPP.** IMP Mục 4.5 đặt kho ở `~/psim-specs/` trên máy phát triển, và Owner là người tải. Trên cloud có hai điểm khác. Claude Code tải file, sau khi Owner cho phép hai host `www.3gpp.org` và `forge.3gpp.org` ngày 2026-12-28. Bản lâu dài của kho nằm ở thư mục file riêng tư của project, `psim-specs/`, và mỗi phiên chép nó về `~/psim-specs/`. Các luật khác giữ nguyên: không file spec nào vào repo, không xuất bản kho, và đọc từng clause. `make spec-check` so bản chép với `content/spec-catalog/sources.yaml`.

Ngoại lệ này hết hiệu lực ở cổng G1. Khi đó Owner chọn: gia hạn bằng một thay đổi mới, hoặc quay về máy phát triển riêng. Lần gia hạn ở cổng G0 không đổi các luật của Bảng 2: trace thật và key thật vẫn không được đưa lên máy cloud. QR-02 được định nghĩa trên máy 8 nhân, còn máy cloud có bốn nhân, nên số đo trên cloud phải ghi rõ điều đó.
