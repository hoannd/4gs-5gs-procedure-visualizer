# ADR-PSIM-095 Cài và cập nhật máy chủ bằng một lệnh

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-095 |
| Version | 0.1 |
| Status | Proposed |
| Date | 2027-01-01 |
| Work package | R1-23b (`PSIM-169`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), chưa duyệt |
| Bản vá của SAD | Chưa làm; văn bản ở Mục 5 |
| Nguồn | SAD-PSIM-001 mục G.2, IMP-PSIM-001 mục 8, ADR-PSIM-016, ADR-PSIM-068 |

## 1. Bối cảnh

Owner sẽ cài máy staging thật, và yêu cầu gom các lệnh cài thành script chạy tự động. Gói phát hành đã có từng script riêng, nhưng người vận hành vẫn phải tự cài Docker, sửa cấu hình, tạo người dùng trên trang quản trị và đặt lịch sao lưu. R1-23b còn một điểm mở: cập nhật máy này ra sao, vì GitHub Actions không tới được nó.

Tài liệu này ghi bảy điểm mà SAD và IMP chưa nêu. Mục 2 nêu từng điểm, để Owner duyệt hoặc sửa riêng.

## 2. Quyết định đề xuất

Bảng 1 nêu bảy điểm. Cách đọc: cột cuối cho biết lý do chính.

**Bảng 1 - Bảy điểm của việc cài tự động**

| Mã | Quyết định | Lý do |
|---|---|---|
| SV-1 | `setup_server.sh` là lệnh duy nhất cho ba việc: cài mới, sửa một bản cài, và nâng cấp. Nó gọi các script đã có, không thay chúng | Người vận hành chỉ nhớ một lệnh, và mỗi bước vẫn chạy riêng được |
| SV-2 | Máy staging được cập nhật bằng tay: chép gói mới sang, rồi chạy đúng lệnh đó | Không mở đường từ Internet vào máy. Staging thử luôn cách mà `prod` sẽ dùng |
| SV-3 | Hệ điều hành được hỗ trợ tự động là Ubuntu 24.04, với Docker từ kho của Ubuntu. Máy không có Internet nhận Docker qua một file riêng, ngoài gói phát hành | Kho của Ubuntu có chữ ký và có bản vá. Gói phát hành không phụ thuộc hệ điều hành |
| SV-4 | Bộ nhớ của worker là tổng bộ nhớ trừ 6 GB, từ 4 tới 24 GB, khi người vận hành chưa đặt | Mặc định 24 GB của file Compose lớn hơn máy 16 GB của Bảng G2-5 |
| SV-5 | Lịch sao lưu là một timer của systemd | Máy tắt lúc 2 giờ sáng thì sao lưu chạy bù khi bật lại; cron bỏ qua lần đó |
| SV-6 | Nâng cấp cũng đưa nội dung mới cho người xem. `--keep-content` giữ nội dung cũ | Trên staging, nội dung mới là thứ cần xem. `upgrade.sh` chạy riêng vẫn giữ nội dung cũ |
| SV-7 | `--user` tạo một người có cả năm vai, với mật khẩu dùng một lần. `raw` không được cho | Theo D-5, một tài khoản làm việc duyệt. Bí mật không nằm trong file nào |

Theo Bảng 1, SV-2 trả lời điểm mở của R1-23b. Hình 1 vẽ cách lệnh chọn việc. Cách đọc: đi từ trên xuống; hình thoi là điều lệnh tự nhận ra.

**Hình 1 - Lệnh chọn việc phải làm**

```mermaid
flowchart TD
    A["Kiểm mã của gói, chuẩn bị Docker"] --> B{"Máy đang có bản nào?"}
    B -->|"Chưa có"| C["Cài mới với Keycloak"]
    B -->|"Cùng bản"| D["Giữ dữ liệu, sửa chỗ thiếu"]
    B -->|"Bản khác"| E["upgrade.sh: lưu, đổi image, migration"]
    C --> F["Nội dung, kiểm nhanh, lịch sao lưu"]
    D --> F
    E --> F
    F --> G["Người dùng đầu tiên, khi có --user"]
```

Theo Hình 1, chạy lại lệnh là an toàn, nên cách sửa sau một lần dừng là chạy lại đúng lệnh cũ. Tên máy là ngoại lệ: lệnh từ chối đổi nó, vì Keycloak giữ tên trong dữ liệu.

## 3. Kiểm chứng

`make test-setup` chạy lệnh hai lần trên một Ubuntu 24.04 giả lập, có systemd, không có Docker và không có Internet. Nó kiểm người dùng, lịch sao lưu, bản sao lưu, và việc lần hai giữ nguyên bí mật và cấu hình. Job `test-staging` của CI chạy phép thử này. Với một gói thứ hai, cùng phép thử đó đi qua nhánh nâng cấp.

Ngày 2027-01-01, ba việc sau cũng đạt trên máy giả lập: nâng cấp giữa hai bản nháp khác nhau; chạy từng lệnh tay của GUIDE-PSIM-003 qua SSH rồi khởi động lại máy; và chạy `make e2e` cùng `make measure-popup` từ bên ngoài, với phân vị 95 là 56 và 63 ms.

Phép thử chưa chứng minh được một điều: cách chạy trên phần cứng và mạng của Owner. Đó là phần còn lại của R1-23b.

## 4. Phương án khác

Bảng 2 nêu các cách đã xét. Cách đọc: mỗi dòng là một cách và lý do không chọn.

**Bảng 2 - Phương án khác**

| Phương án | Vì sao không chọn |
|---|---|
| Ansible | Cần thêm một máy điều khiển và một công cụ, chỉ để cài một máy |
| Runner của GitHub đặt trong mạng nội bộ | Repo ở chế độ public, nên mã từ một pull request lạ có thể chạy trong mạng của tổ chức |
| Đưa Docker vào gói phát hành | Gói nặng thêm 87 MB và bị buộc vào một bản Ubuntu |
| Kho gói của chính Docker | Thêm một nguồn phải tin, mà không có gì PSIM cần thêm |

Theo Bảng 2, mọi cách khác đều thêm một phần phải vận hành.

## 5. Văn bản vá

Khi được duyệt, bản SAD kế tiếp thêm vào mục G.2.2 một câu: "`setup_server.sh` của gói phát hành cài, sửa và nâng cấp một máy Ubuntu bằng một lệnh; các bước riêng vẫn dùng được." IMP mục 8.3 và 8.5 dẫn tới GUIDE-PSIM-003, và ghi SV-2 là cách cập nhật staging.
