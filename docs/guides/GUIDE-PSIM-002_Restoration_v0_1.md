# GUIDE-PSIM-002 Phục hồi PSIM từ bản sao lưu

| Trường | Giá trị |
|---|---|
| Document ID | GUIDE-PSIM-002 |
| Version | 0.1 |
| Status | Draft |
| Date | 2026-12-31 |
| Người dùng | Người vận hành máy chủ, có quyền `sudo` |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), chưa duyệt |
| Nguồn | SAD-PSIM-001 mục G.2.4, ADR-PSIM-068 và 071 |

## 1. Runbook này dùng khi nào

Dùng runbook này khi máy chủ của PSIM mất hoặc hỏng, và khi diễn tập. Nó đưa dữ liệu của một bản sao lưu lên một máy **trống**. Mọi việc làm sau bản sao lưu đó sẽ mất, tối đa một ngày nếu sao lưu chạy đều.

Không dùng runbook này để lùi một lần nâng cấp; việc đó là của `upgrade.sh --back`. Cũng không dùng nó để lấy lại một trace đã xoá: PSIM chưa phục hồi được từng phần.

Hình 1 nêu các chặng. Cách đọc: đi từ trên xuống; nhánh "Có" quay lại phép kiểm sau khi sửa.

**Hình 1 - Các chặng của một lần phục hồi**

```mermaid
flowchart TD
    GATHER["Gom đủ thứ cần có"] --> INSTALL["Cài cùng bản phát hành, cùng tên máy"]
    INSTALL --> RESTORE["Chạy restore.sh"]
    RESTORE --> FAULT{"Lệnh nêu điểm lạ?"}
    FAULT -->|"Có"| REPAIR["Sửa, rồi restore.sh --check"]
    REPAIR --> FAULT
    FAULT -->|"Không"| AFTER["Làm các việc còn lại"]
    AFTER --> OPEN["Báo người dùng quay lại"]
```

Theo Hình 1, PSIM chỉ tự mở khi không còn điểm lạ nào. Người dùng chỉ quay lại sau chặng cuối.

## 2. Gom đủ thứ cần có

Mục này nêu thứ phải có trong tay. Bảng 1 liệt kê chúng. Cách đọc: cột "Nếu không có" cho biết hậu quả, để quyết định có đi tiếp không.

**Bảng 1 - Thứ cần có trước khi phục hồi**

| Thứ | Lấy ở đâu | Nếu không có |
|---|---|---|
| Đĩa sao lưu | Đĩa của `PSIM_BACKUP_DIR` | Không phục hồi được |
| Gói phát hành | Kho gói của tổ chức. Cùng phiên bản với máy cũ, hoặc mới hơn | Không phục hồi được. Phiên bản cũ hơn sẽ dừng ở bước migration |
| Tên máy cũ | `PSIM_PUBLIC_URL` trong bản cất của `psim.env` | Người dùng không đăng nhập được |
| Điểm neo ở ngoài máy | Nơi nhận dòng in ra của mỗi lần sao lưu | Không biết được có ai sửa bản sao lưu |
| `psim.env` | Kho cấu hình của tổ chức | Phải đặt lại từng giá trị |
| Chứng chỉ TLS và khoá | Nơi giữ của tổ chức | Dùng tạm chứng chỉ tự ký |
| Mật khẩu cũ của `psim-admin` | Nơi giữ mật khẩu | Làm thêm mục 6 |

Theo Bảng 1, hai dòng đầu là bắt buộc. Nên gắn đĩa sao lưu ở chế độ chỉ đọc cho tới khi phục hồi xong, vì đó có thể là bản duy nhất.

## 3. Phục hồi

Mục này đưa dữ liệu về. Bảng 2 nêu các bước. Cách đọc: làm theo thứ tự, trong thư mục của gói phát hành. Lệnh cài đặt giống GUIDE-PSIM-001, nhưng **không** khởi động PSIM sau khi cài.

**Bảng 2 - Các bước phục hồi**

| Bước | Lệnh hoặc việc |
|---|---|
| 1. Kiểm gói và máy | `sha256sum -c CHECKSUMS.sha256`, rồi `sudo ./scripts/preflight.sh /srv/psim` |
| 2. Nạp image | `for file in images/*.tar; do sudo docker load --input "$file"; done` |
| 3. Cài với tên máy cũ | `sudo ./scripts/install.sh --keycloak /srv/psim <tên máy cũ>`. Bỏ `--keycloak` nếu máy cũ không có |
| 4. Chép cấu hình | Chép các giá trị mà tổ chức đã đặt từ `psim.env` cũ sang `/srv/psim/psim.env`. Giữ các dòng tên image của file mới. Chép chứng chỉ vào `/srv/psim/secrets/` |
| 5. Chỉ nơi sao lưu | Gắn đĩa, và đặt `PSIM_BACKUP_DIR` trong `/srv/psim/psim.env` |
| 6. Chép nội dung cũ | Chỉ khi máy cũ có pack làm từ bản nội dung khác với gói này. Xem đoạn dưới Bảng 2 |
| 7. Phục hồi | `sudo ./scripts/restore.sh --anchor <số>:<hash> /srv/psim` |

Theo Bảng 2, bước 7 làm phần còn lại: kiểm bản xuất, chép file, nạp cơ sở dữ liệu, kiểm, khởi động, và chạy `smoke.sh`. Nó lấy bản sao lưu mới nhất; thêm `--backup <tên>` để chọn bản khác. Điểm neo phải thuộc bản sao lưu đó hoặc một bản cũ hơn. Trace lớn làm bước này lâu, vì mã băm của mọi file được tính lại.

Ở bước 6, `<bản>` là tên thư mục trong `content/scenario/` của gói phát hành đã làm ra pack:

```bash
sudo cp -r content/scenario/<bản> /srv/psim/data/publish/scenario/
sudo cp -r content/spec/<bản> /srv/psim/data/publish/spec/
```

Nếu không biết có cần bước 6 không, hãy bỏ qua. Bước 7 sẽ nêu đúng tên bản còn thiếu.

## 4. Khi lệnh dừng

`restore.sh` dừng theo hai cách. Nó dừng **trước** khi nạp dữ liệu khi có thứ chắc chắn sai. Nó dừng **sau** khi nạp khi có điểm cần người xem, mỗi điểm một dòng `look at this:`. Bảng 3 nêu các trường hợp. Cách đọc: tìm phần chữ ở cột đầu trong dòng mà lệnh in ra.

**Bảng 3 - Điểm lạ và cách xử lý**

| Dòng in ra có | Nghĩa | Làm gì |
|---|---|---|
| `has data already` | Máy này không trống | Dừng lại và kiểm mình đang ở máy nào. Lệnh chưa đổi gì |
| `the dump of ... is damaged` | Bản xuất cơ sở dữ liệu bị hỏng | Chạy lại với `--backup <tên bản cũ hơn>` |
| `data directory has files` | Máy có trace của một máy khác | Bắt đầu lại với một thư mục `data/` trống |
| `is missing`, `is damaged` | Một file không có bản chép tốt | Lấy file từ nơi khác nếu có, chép vào `data/`, rồi kiểm lại |
| `audit log:` | Chuỗi bị sửa, bị cắt, hoặc không khớp điểm neo | Báo người chịu trách nhiệm an toàn. Đừng mở PSIM trước khi họ trả lời |
| `copy the build ... of the content` | Thiếu một bản nội dung cũ | Làm bước 6 của Bảng 2, rồi kiểm lại |
| `the viewers do not see` | Một pack bị ẩn; phần sau dấu hai chấm nêu lý do | Sửa theo lý do đó, hoặc chấp nhận |
| `is published in the database, but` | Có người xuất bản hoặc gỡ pack đúng lúc sao lưu | Mở PSIM, rồi xuất bản lại hoặc gỡ pack đó |

Theo Bảng 3, chỉ dòng về audit log đòi một người khác quyết định. Sau khi sửa, kiểm lại bằng lệnh dưới đây. Lệnh này không nạp lại cơ sở dữ liệu:

```bash
sudo ./scripts/restore.sh --check --backup <tên> --anchor <số>:<hash> /srv/psim
```

Khi một điểm không sửa được và người chịu trách nhiệm đồng ý mở, khởi động bằng tay:

```bash
sudo docker compose --env-file /srv/psim/psim.env up --detach --wait
```

Muốn đổi sang một bản sao lưu khác sau khi đã nạp, phải bắt đầu lại từ một máy trống. Lệnh dưới đây xoá cơ sở dữ liệu trên máy đang gõ, nên chỉ dùng nó trên máy mới, khi chưa có người dùng nào làm việc:

```bash
sudo docker compose --env-file /srv/psim/psim.env down --volumes
```

Sau đó xoá các file trong `data/vault/` và `data/packs/`, rồi làm lại bước 7 của Bảng 2.

## 5. Các việc sau khi phục hồi

Bản sao lưu không có mọi thứ. Mục này nêu phần phải làm tay, theo thứ tự.

1. Đăng nhập bằng trình duyệt và mở một pack.
2. Chạy ngay một bản sao lưu mới, như ở mục 5 của GUIDE-PSIM-001. Gửi điểm neo mới ra ngoài máy.
3. Xoá lại những trace đã bị xoá sau bản sao lưu đó: `psim trace purge`. Hỏi các custodian, vì PSIM không biết các lần xoá này.
4. Nhập lại key log TLS của các trace lab: `psim key add-tls`.
5. Khi cần xem lại một trace, chạy lại pipeline cho nó. Kết quả cũ không có trong bản sao lưu.
6. Khi một trace cũ cần pack mới, chạy `psim key renew-pseudonyms <trace> --reason=<lý do>` trước. Giá trị giả của pack mới sẽ khác pack cũ.
7. Báo người dùng biết thời điểm của bản sao lưu. Việc họ làm sau đó phải làm lại.

Bước 3 quan trọng nhất: một trace đã xoá theo yêu cầu mà trở lại là một lỗi về quyền riêng tư. Ngay sau khi phục hồi, cảnh báo 26 giờ có thể kêu, vì cơ sở dữ liệu chỉ biết lần sao lưu trước đó. Bước 2 làm nó im.

## 6. Khi không còn mật khẩu của psim-admin

Keycloak phục hồi giữ mật khẩu cũ. File `keycloak_admin_password` mới trên máy này không có tác dụng. Mục này tạo một người quản trị tạm bằng mật khẩu trong file đó.

```bash
sudo docker compose --env-file /srv/psim/psim.env stop keycloak
sudo docker compose --env-file /srv/psim/psim.env run --rm --entrypoint sh keycloak -c '
  unset KC_BOOTSTRAP_ADMIN_USERNAME
  export KC_DB_PASSWORD="$(cat /run/secrets/keycloak_database_password)"
  export NEW_PASSWORD="$(cat /run/secrets/keycloak_admin_password)"
  exec /opt/keycloak/bin/kc.sh bootstrap-admin user --optimized \
    --username psim-recovery --password:env NEW_PASSWORD --no-prompt'
sudo docker compose --env-file /srv/psim/psim.env up --detach --wait
```

Sau đó đăng nhập ở `https://<tên máy>/auth/admin/` bằng `psim-recovery`. Đặt mật khẩu mới cho `psim-admin`, đăng nhập lại bằng `psim-admin`, rồi xoá `psim-recovery`. Người dùng thường không bị ảnh hưởng.

## 7. Diễn tập

SAD đề xuất phục hồi thử mỗi quý và trước mỗi lần nâng cấp lớn. Làm mục 2 tới mục 5 trên một máy không nối với người dùng, bằng một bản chép của đĩa sao lưu. Ghi lại ba điều: tên bản sao lưu, thời gian từ bước 1 tới lúc mở được một pack, và mọi dòng `look at this:`. Rồi xoá máy thử, vì nó có cùng dữ liệu với máy thật.

`make test-restore` làm mục 3 tự động trên hai máy giả lập. Nó chứng minh rằng các lệnh chạy được, nhưng không thay cho một lần diễn tập bằng dữ liệu của chính tổ chức.
