# GUIDE-PSIM-001 Cài đặt PSIM lần đầu

| Trường | Giá trị |
|---|---|
| Document ID | GUIDE-PSIM-001 |
| Version | 0.1 |
| Status | Draft |
| Date | 2026-12-31 |
| Người dùng | Người vận hành máy chủ, có quyền `sudo` |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), chưa duyệt |
| Nguồn | `deploy/README.md`, SAD-PSIM-001 mục G.2, ADR-PSIM-016, 027, 068 và 071 |

## 1. Runbook này dùng khi nào

Dùng runbook này để đưa PSIM lên một máy chủ mới, không cần Internet. Kết quả là một bản cài đặt chạy được, có người dùng, có sao lưu hằng ngày, và đã được phục hồi thử. Khi máy chủ cũ hỏng, dùng GUIDE-PSIM-002. Khi chỉ đổi phiên bản, đọc mục "Upgrade and the way back" của `deploy/README.md`.

Hình 1 nêu năm chặng. Cách đọc: đi từ trái sang phải; chưa xong một chặng thì chưa sang chặng sau.

**Hình 1 - Năm chặng của một lần cài đặt**

```mermaid
flowchart LR
    PREPARE["Chuẩn bị máy"] --> INSTALL["Cài và khởi động"]
    INSTALL --> USERS["Tạo người dùng"]
    USERS --> BACKUP["Bật sao lưu"]
    BACKUP --> DRILL["Phục hồi thử"]
```

Theo Hình 1, phục hồi thử là một phần của việc cài đặt. SAD mục G.2.4 đòi lần thử đó đạt thì bản cài đặt mới được nhận trace thật đầu tiên.

## 2. Chuẩn bị

Mục này nêu thứ phải có trước khi gõ lệnh đầu tiên. Bảng 1 liệt kê chúng. Cách đọc: cột "Kiểm bằng" cho biết cách biết là đã đủ.

**Bảng 1 - Thứ phải có**

| Thứ | Yêu cầu | Kiểm bằng |
|---|---|---|
| Máy chủ | x86_64, Docker 25 trở lên, image store của containerd | `preflight.sh` ở Bảng 2 |
| Gói phát hành | Một thư mục, chép bằng đĩa hoặc mạng nội bộ | `sha256sum -c CHECKSUMS.sha256` |
| Tên máy | Một tên DNS mà người dùng sẽ gõ. Giữ tên này về sau | Người quản trị mạng xác nhận |
| Chứng chỉ TLS | Của tổ chức, cho đúng tên máy. Lúc đầu có thể dùng chứng chỉ tự ký | Trình duyệt không cảnh báo |
| Đĩa sao lưu | Một đĩa khác với đĩa dữ liệu, đã mã hoá | `lsblk` |
| Nơi giữ ở ngoài máy | Một chỗ mà người quản trị PSIM không sửa được | Người giữ chỗ đó xác nhận |

Theo Bảng 1, tên máy là thứ khó đổi nhất: Keycloak ghi nó vào dữ liệu, và máy phục hồi sau này phải dùng lại đúng tên đó.

## 3. Cài và khởi động

Mục này đưa PSIM lên và cho nó chạy. Bảng 2 nêu các bước. Cách đọc: gõ theo thứ tự, trong thư mục của gói phát hành; cột "Đạt khi" cho biết lúc nào được đi tiếp.

**Bảng 2 - Các bước cài đặt**

| Bước | Lệnh | Đạt khi |
|---|---|---|
| 1. Kiểm bản chép | `sha256sum -c CHECKSUMS.sha256` | Mọi dòng là `OK` |
| 2. Kiểm máy | `sudo ./scripts/preflight.sh /srv/psim` | Không có dòng `FAIL` |
| 3. Nạp image | `for file in images/*.tar; do sudo docker load --input "$file"; done` | Mỗi file in một dòng `Loaded image` |
| 4. Tạo bản cài đặt | `sudo ./scripts/install.sh --keycloak /srv/psim <tên máy>` | Lệnh kết thúc với mã 0 |
| 5. Thay chứng chỉ | Chép chứng chỉ và khoá của tổ chức đè lên `secrets/tls_certificate` và `secrets/tls_key` trong `/srv/psim` | Hai file có nội dung mới |
| 6. Sửa cấu hình | Sửa `/srv/psim/psim.env`, ví dụ `PSIM_WORKER_MEMORY` khi máy có ít hơn 24 GB | Giá trị hợp với máy |
| 7. Khởi động | `sudo docker compose --env-file /srv/psim/psim.env up --detach --wait` | Mọi container là `Healthy` |
| 8. Kiểm nhanh | `sudo ./scripts/smoke.sh /srv/psim` | Mọi dòng là `ok` |

Theo Bảng 2, bước 4 có `--keycloak`, vì hiện nay PSIM chưa dùng được OIDC server của tổ chức. Lý do nằm ở mục "Login" của `deploy/README.md`. Nếu một bước không đạt, đừng đi tiếp; hãy sửa rồi chạy lại đúng bước đó.

## 4. Tạo người dùng

Sau khi khởi động, chưa ai đăng nhập được. Mục này tạo những người đầu tiên.

1. Đặt `PSIM_ADMIN_NETWORK` trong `psim.env` bằng mạng của người quản trị, rồi chạy lại bước 7 của Bảng 2.
2. Mở `https://<tên máy>/auth/admin/`. Đăng nhập bằng `psim-admin` và mật khẩu trong `/srv/psim/secrets/keycloak_admin_password`.
3. Trong realm `psim`, tạo từng người và cho họ vai của `psim-api`. Chỉ cho vai `reviewer` cho một tài khoản, trừ khi đã đặt `PSIM_FOUR_EYES=on`.
4. Nhờ một người đăng nhập vào `https://<tên máy>/` và mở một pack.
5. Cất mật khẩu của `psim-admin` vào nơi giữ mật khẩu của tổ chức. Một máy phục hồi vẫn dùng mật khẩu này.

Bước 5 hay bị quên. Quên nó không làm mất dữ liệu, nhưng lần phục hồi sẽ có thêm một việc, ở mục 6 của GUIDE-PSIM-002.

## 5. Bật sao lưu và cảnh báo

Mục này bảo vệ dữ liệu trước khi có người dùng thật. Làm xong cả bốn bước trong cùng một ngày với việc cài đặt.

1. Đặt nơi sao lưu lên đĩa riêng:

   ```bash
   sudo install -d -m 0700 -o 10001 -g 10001 /mnt/backup/psim
   echo PSIM_BACKUP_DIR=/mnt/backup/psim | sudo tee --append /srv/psim/psim.env
   ```

2. Chạy lần đầu, và đọc dòng cuối:

   ```bash
   sudo docker compose --env-file /srv/psim/psim.env run --rm backup
   ```

   Lệnh in tên bản sao lưu và điểm neo. Gửi dòng đó cùng `record.json` tới nơi giữ ở ngoài máy.

3. Cho máy chạy lệnh đó mỗi đêm. Tạo file `/etc/cron.d/psim-backup` có một dòng:

   ```text
   0 2 * * * root docker compose --env-file /srv/psim/psim.env run --rm backup
   ```

4. Cho hệ thống giám sát của tổ chức chạy lệnh dưới đây mỗi giờ, và báo cho một người khi mã trả về khác 0:

   ```bash
   sudo docker compose --env-file /srv/psim/psim.env exec -T worker psim backup-age
   ```

Lệnh ở bước 4 trả mã 1 khi 26 giờ trôi qua mà không có bản sao lưu mới. Worker cũng ghi một dòng lỗi vào log mỗi giờ, nhưng dòng đó chỉ có ích khi có người đọc log. `psim.env` không nằm trong bản sao lưu, nên hãy cất một bản ở kho cấu hình của tổ chức.

## 6. Phục hồi thử và nghiệm thu

Một bản sao lưu chưa từng được phục hồi thử thì chưa đáng tin. Mục này chứng minh rằng nó dùng được.

1. Lấy một máy trống khác, hoặc một máy ảo, không nối với người dùng.
2. Làm GUIDE-PSIM-002 trên máy đó, với một bản chép của đĩa sao lưu.
3. Ghi lại thời gian đã dùng. Mục tiêu là dưới một ngày làm việc.
4. Xoá máy thử, vì nó có cùng dữ liệu với máy thật.

Bảng 3 là bảng nghiệm thu. Cách đọc: mỗi dòng cần một câu trả lời "có" trước khi báo là đã cài xong.

**Bảng 3 - Nghiệm thu bản cài đặt**

| Câu hỏi | Ở mục |
|---|---|
| `smoke.sh` không có dòng `FAIL`? | 3 |
| Một người ngoài nhóm vận hành đã đăng nhập và mở được một pack? | 4 |
| Bản sao lưu nằm trên đĩa khác, và điểm neo đã ở ngoài máy? | 5 |
| Có người nhận được cảnh báo khi thử cho lệnh giám sát trả mã 1? | 5 |
| Lần phục hồi thử đã đạt? | 6 |

Theo Bảng 3, đủ năm câu "có" thì máy sẵn sàng cho trace lab. Trace thật còn cần work package R1-24a: tới lúc đó API vẫn từ chối chúng.
