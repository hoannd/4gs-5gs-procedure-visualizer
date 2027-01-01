# GUIDE-PSIM-003 Cài máy staging từng bước

| Trường | Giá trị |
|---|---|
| Document ID | GUIDE-PSIM-003 |
| Version | 0.1 |
| Status | Draft |
| Date | 2027-01-01 |
| Người dùng | Người cài máy staging, có quyền `sudo` |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), chưa duyệt |
| Nguồn | `deploy/README.md`, IMP-PSIM-001 mục 8, ADR-PSIM-016, ADR-PSIM-095 |

## 1. Bạn sẽ có gì sau hướng dẫn này

Hướng dẫn này đưa PSIM lên một máy chủ Ubuntu mới, kể cả khi máy không có Internet. Cuối cùng bạn có một trang web có đăng nhập, sáu pack của trace lab để xem ngay, và một bản sao lưu mỗi đêm. Máy staging chỉ dùng trace lab.

Có hai cách cài, cho cùng một kết quả. Hình 1 cho thấy chỗ hai cách tách ra và gặp lại. Cách đọc: đi từ trên xuống, và chọn một nhánh ở hình thoi.

**Hình 1 - Đường đi của việc cài máy staging**

```mermaid
flowchart TD
    PREPARE["Mục 2: Chuẩn bị máy"] --> COPY["Mục 3: Chép file sang máy"]
    COPY --> CHOOSE{"Chọn cách cài"}
    CHOOSE -->|"Nhanh"| SCRIPT["Mục 4: Một lệnh tự động"]
    CHOOSE -->|"Muốn thấy từng bước"| MANUAL["Mục 5: Từng lệnh bằng tay"]
    SCRIPT --> LOGIN["Mục 6: Đăng nhập lần đầu"]
    MANUAL --> LOGIN
    LOGIN --> ACCEPT["Mục 7: Nghiệm thu"]
```

Theo Hình 1, chỉ cần làm Mục 4 hoặc Mục 5, không làm cả hai. Tôi đề xuất Mục 4. Mục 5 giúp bạn hiểu script làm gì, và giúp bạn sửa khi một bước bị dừng.

## 2. Chuẩn bị máy

Mục này nêu thứ phải có trước lệnh đầu tiên. Bảng 1 liệt kê chúng. Cách đọc: hai dòng cuối có thể bổ sung sau.

**Bảng 1 - Thứ phải có**

| Thứ | Yêu cầu | Ghi chú |
|---|---|---|
| Máy chủ | x86_64, 4 nhân, 16 GB bộ nhớ, 200 GB SSD | Máy ảo cũng được |
| Hệ điều hành | Ubuntu Server 24.04 LTS, mới cài | Chưa có Docker. Bật OpenSSH server khi cài |
| Địa chỉ | Một địa chỉ IP cố định | Cổng 80 và 443 còn trống |
| Tên máy | Một tên DNS, hoặc chính địa chỉ IP đó | Khó đổi về sau, vì Keycloak ghi nó vào dữ liệu |
| Đồng hồ | Đúng giờ | Đồng hồ sai làm hỏng việc đăng nhập |
| Chứng chỉ TLS | Của tổ chức, cho đúng tên máy | Chưa có thì PSIM tự ký một chứng chỉ 90 ngày |
| Đĩa sao lưu | Một đĩa khác với đĩa dữ liệu | Chưa có thì bản sao lưu nằm cùng đĩa dữ liệu |

Theo Bảng 1, tên máy là điều cần quyết định trước. Nếu mạng của bạn có DNS nội bộ, hãy tạo tên trước khi cài. Nếu không, hãy dùng địa chỉ IP.

16 GB là đủ cho staging. Các container khác được dùng tối đa 4,5 GB, và script cho worker phần còn lại sau khi chừa chỗ cho hệ điều hành. Với mức đó, worker giải mã bằng hai tiến trình. Máy 8 nhân và 32 GB chỉ cần khi bạn muốn đo tốc độ trên trace 1 GB.

## 3. Chép file sang máy staging

Mục này đưa bộ cài từ máy tính của bạn sang máy staging. Bảng 2 nêu năm file cần tải. Cách đọc: file ở hai dòng cuối chỉ cần khi máy staging không có Internet.

**Bảng 2 - File cần tải về**

| File | Nội dung |
|---|---|
| `psim-release-0.2.0-rc.1.tar.gz.part-1` và `.part-2` | Gói phát hành, chia làm hai phần: image, script, nội dung và hướng dẫn |
| `psim-release-0.2.0-rc.1.tar.gz.sha256` | Mã kiểm của gói, sau khi ghép |
| `docker-packages-ubuntu-24.04.tar.gz` | Docker cho Ubuntu 24.04, khi máy không có Internet |
| `docker-packages-ubuntu-24.04.tar.gz.sha256` | Mã kiểm của file trên |

Tải các file của Bảng 2 vào một thư mục trên máy tính của bạn. Mở một cửa sổ lệnh ở thư mục đó rồi chạy lệnh dưới đây. Lệnh này chạy được trên Windows, macOS và Linux. Thay `hoan@192.168.1.50` bằng tài khoản và địa chỉ của máy staging:

```bash
scp psim-release-0.2.0-rc.1.tar.gz.part-1 psim-release-0.2.0-rc.1.tar.gz.part-2 psim-release-0.2.0-rc.1.tar.gz.sha256 docker-packages-ubuntu-24.04.tar.gz docker-packages-ubuntu-24.04.tar.gz.sha256 hoan@192.168.1.50:
```

Sau đó đăng nhập vào máy staging. Từ đây, mọi lệnh tới hết Mục 5 chạy trên máy đó:

```bash
ssh hoan@192.168.1.50
```

Ghép hai phần của gói, kiểm các file, rồi giải nén. Mỗi dòng kiểm phải có chữ `OK`. Nếu máy có Internet và bạn không chép gói Docker, bỏ hai lệnh có `docker-packages`:

```bash
cat psim-release-0.2.0-rc.1.tar.gz.part-* > psim-release-0.2.0-rc.1.tar.gz
sha256sum -c psim-release-0.2.0-rc.1.tar.gz.sha256
sha256sum -c docker-packages-ubuntu-24.04.tar.gz.sha256
tar -xzf psim-release-0.2.0-rc.1.tar.gz
tar -xzf docker-packages-ubuntu-24.04.tar.gz
cd psim-release-0.2.0-rc.1
```

Ubuntu Server mặc định dùng giờ UTC. Đặt múi giờ của bạn, để lịch sao lưu 2 giờ sáng đúng là ban đêm. Lệnh thứ hai cho bạn so đồng hồ:

```bash
sudo timedatectl set-timezone Asia/Bangkok
timedatectl
```

Giờ bạn đang ở trong thư mục của gói. Hai mục sau đều bắt đầu ở đây.

## 4. Cách nhanh: một lệnh tự động

Mục này cài tất cả bằng `setup_server.sh`. Trước hết, đặt giá trị của bạn. Sửa các giá trị này cho đúng, rồi dán cả khối:

```bash
PSIM_HOST=192.168.1.50              # tên máy hoặc địa chỉ IP mà người dùng sẽ gõ
PSIM_ADMIN_NETWORK=192.168.1.0/24   # mạng được mở trang quản trị người dùng
PSIM_USER=hoan                      # tên đăng nhập của bạn, chữ thường
```

Rồi chạy **một** trong hai lệnh dưới đây. Lệnh thứ nhất dành cho máy không có Internet:

```bash
sudo ./scripts/setup_server.sh --host "$PSIM_HOST" --admin-network "$PSIM_ADMIN_NETWORK" --user "$PSIM_USER" --packages ../docker-packages-ubuntu-24.04
```

Lệnh thứ hai dành cho máy có Internet. Nó lấy Docker từ kho của Ubuntu:

```bash
sudo ./scripts/setup_server.sh --host "$PSIM_HOST" --admin-network "$PSIM_ADMIN_NETWORK" --user "$PSIM_USER"
```

Lệnh chạy vài phút. Khi xong, nó in `=== PSIM is ready`, địa chỉ trang web, và mật khẩu đầu tiên của bạn ở dòng `First password`. Mật khẩu này chỉ hiện một lần, nên hãy ghi lại.

Bảng 3 nêu các tuỳ chọn khác. Cách đọc: thêm tuỳ chọn vào cuối lệnh trên khi bạn có thứ ở cột giữa.

**Bảng 3 - Tuỳ chọn thường dùng của `setup_server.sh`**

| Tuỳ chọn | Dùng khi | Kết quả |
|---|---|---|
| `--backup-dir /mnt/backup/psim` | Có đĩa sao lưu đã gắn ở `/mnt/backup` | Bản sao lưu nằm trên đĩa đó |
| `--certificate <file> --key <file>` | Có chứng chỉ của tổ chức | Trình duyệt không cảnh báo |
| `--worker-memory 12g` | Muốn tự chọn bộ nhớ của worker | Script không tự tính |

Các giá trị của Bảng 3 thêm sau cũng được: chạy lại `sudo ./scripts/setup_server.sh` với tuỳ chọn mới. Lệnh chạy lại giữ nguyên dữ liệu, mật khẩu và người dùng. Khi lệnh dừng giữa chừng, đọc dòng cuối, sửa theo Bảng 6, rồi chạy lại đúng lệnh cũ. Xong thì sang Mục 6.

## 5. Cách từng bước: từng lệnh bằng tay

Mục này làm đúng những việc của Mục 4, mỗi việc một lệnh. Bỏ qua mục này nếu bạn đã chạy Mục 4. Đặt giá trị trước:

```bash
PSIM_HOST=192.168.1.50
PSIM_ADMIN_NETWORK=192.168.1.0/24
PSIM_USER=hoan
```

**Bước 1. Kiểm gói.** Lệnh không in gì là đạt:

```bash
sha256sum --check --quiet CHECKSUMS.sha256
```

**Bước 2. Cài Docker.** Bỏ phần `--packages ...` khi máy có Internet. Đạt khi có dòng `Docker ... is ready`:

```bash
sudo ./scripts/prepare_server.sh --packages ../docker-packages-ubuntu-24.04
```

**Bước 3. Kiểm máy.** Không được có dòng `FAIL`. Dòng `warn` về bộ nhớ là bình thường, bước 6 sẽ xử lý nó:

```bash
sudo ./scripts/preflight.sh /srv/psim
```

**Bước 4. Nạp image.** Có năm image, và mỗi image in một dòng `Loaded image`:

```bash
for file in images/*.tar; do sudo docker load --input "$file"; done
```

**Bước 5. Tạo bản cài đặt.** Lệnh tạo thư mục, mật khẩu, chứng chỉ tự ký và cấu hình. Đạt khi có dòng `/srv/psim is ready`:

```bash
sudo ./scripts/install.sh --keycloak /srv/psim "$PSIM_HOST"
```

**Bước 6. Đặt cấu hình.** Giá trị `9g` dành cho máy 16 GB. Máy khác thì lấy tổng bộ nhớ trừ 7, tối đa `24g`:

```bash
echo "PSIM_WORKER_MEMORY=9g" | sudo tee --append /srv/psim/psim.env
echo "PSIM_ADMIN_NETWORK=$PSIM_ADMIN_NETWORK" | sudo tee --append /srv/psim/psim.env
```

**Bước 7. Khởi động.** Lệnh chờ tới khi mọi container đạt `Healthy`, thường dưới hai phút:

```bash
sudo docker compose --env-file /srv/psim/psim.env up --detach --wait
```

**Bước 8. Kiểm nhanh.** Mọi dòng phải là `ok`:

```bash
sudo ./scripts/smoke.sh /srv/psim
```

**Bước 9. Tạo người dùng đầu tiên.** Lệnh cho bạn đủ năm vai, và in mật khẩu đầu tiên một lần:

```bash
sudo ./scripts/add_user.sh /srv/psim "$PSIM_USER" viewer content_author trace_custodian reviewer admin
```

**Bước 10. Sao lưu ngay một bản.** Lệnh in tên của bản sao lưu. Dòng nhắc rằng bản sao lưu nằm cùng đĩa với dữ liệu là bình thường khi bạn chưa có đĩa thứ hai:

```bash
sudo docker compose --env-file /srv/psim/psim.env run --rm backup
```

**Bước 11. Đặt lịch sao lưu.** Máy sẽ sao lưu lúc 2 giờ sáng mỗi đêm, và chạy bù nếu lúc đó máy tắt:

```bash
sudo ./scripts/schedule_backup.sh /srv/psim
```

Sau bước 11, máy giống hệt một máy được cài bằng script của Mục 4.

## 6. Đăng nhập lần đầu

Mục này chạy trên máy tính của bạn. Nó chứng minh rằng người dùng vào được.

1. Mở `https://<tên máy hoặc IP>/`. Với chứng chỉ tự ký, trình duyệt cảnh báo; chọn đi tiếp.
2. Đăng nhập bằng tên và mật khẩu đầu tiên. Keycloak đòi đặt mật khẩu mới, rồi hỏi email và họ tên.
3. Trên bản đồ Home, mở case 3 của 4G. Bạn phải thấy diagram. Bấm một mũi tên để mở popup.

Để thêm người khác, chạy lệnh dưới đây trên máy staging, trong thư mục của gói. Ví dụ này tạo một người chỉ xem:

```bash
sudo ./scripts/add_user.sh /srv/psim lan viewer
```

Năm vai là `viewer`, `content_author`, `trace_custodian`, `reviewer` và `admin`. Chỉ một tài khoản được duyệt pack, nên đừng cho người thứ hai vai `reviewer`. Muốn sửa hoặc xoá người dùng, mở `https://<tên máy hoặc IP>/auth/admin/`. Tên đăng nhập là `psim-admin`, và lệnh này in mật khẩu:

```bash
sudo cat /srv/psim/secrets/keycloak_admin_password
```

## 7. Nghiệm thu

Mục này trả lời câu hỏi: máy staging đã dùng được chưa? Bảng 4 là danh sách kiểm. Cách đọc: mỗi dòng cần câu trả lời "có".

**Bảng 4 - Nghiệm thu máy staging**

| Câu hỏi | Cách kiểm |
|---|---|
| Mọi phần đều chạy? | `sudo ./scripts/smoke.sh /srv/psim` không có dòng `FAIL` |
| Người dùng vào và mở được popup? | Mục 6 |
| Máy tự chạy lại sau khi khởi động lại? | `sudo reboot`, chờ ba phút, rồi chạy lại `smoke.sh` |
| Lịch sao lưu đã bật? | `systemctl list-timers psim-backup.timer` có giờ kế tiếp |
| Phép thử của dự án đạt? | `make e2e` và `make measure-popup`, xem dưới đây |

Dòng cuối của Bảng 4 cần một máy phát triển: máy có repo, đã chạy `make setup`, và tới được máy staging. Phép thử cần các tài khoản thử. Chỉ tạo chúng trên staging, không bao giờ trên `prod`. Trên máy staging, cho tài khoản của bạn dùng Docker rồi đăng nhập lại; quyền này mạnh như `root`:

```bash
sudo usermod --append --groups docker "$USER"
```

Trên máy phát triển, ở gốc của repo, chạy lần lượt:

```bash
export DOCKER_HOST=ssh://hoan@192.168.1.50
tools/deploy/add_test_identities.sh .data/staging-password docker exec --interactive psim-keycloak-1
unset DOCKER_HOST
export PSIM_E2E_URL=https://192.168.1.50 PSIM_E2E_PASSWORD_FILE=$PWD/.data/staging-password
make e2e
make measure-popup
```

Gửi lại đầu ra của hai lệnh `make` cuối. Đó là bằng chứng để đóng work package R1-23b. Vài phép thử của `make e2e` bị bỏ qua, vì chúng cần chạy lệnh ngay trên máy staging; điều này là bình thường. Mốc của `make measure-popup` là `p95_ms` dưới 300.

## 8. Cập nhật lên bản mới

GitHub Actions không tới được máy này, nên việc cập nhật là do người làm. Cách làm là cùng một lệnh với lúc cài. Chép gói mới sang máy như ở Mục 3, giải nén, rồi chạy trong thư mục của gói mới:

```bash
sudo ./scripts/setup_server.sh
```

Lệnh tự nhận ra bản cũ. Nó lưu cơ sở dữ liệu, nâng cấp, đưa nội dung mới cho người xem, rồi kiểm nhanh. Dữ liệu, mật khẩu và người dùng ở lại. Khi nâng cấp không đạt, lệnh in ra đúng câu lệnh để lùi, dạng `upgrade.sh --back <trạng thái đã lưu> /srv/psim`. Vì vậy hãy giữ image cũ cho tới khi bạn chấp nhận bản mới.

## 9. Việc hằng ngày và lỗi thường gặp

Mục này là chỗ tra cứu khi máy đã chạy. Bảng 5 nêu các lệnh hay dùng. Cách đọc: thêm `sudo docker compose --env-file /srv/psim/psim.env` vào trước lệnh ở cột phải.

**Bảng 5 - Lệnh hằng ngày**

| Việc | Lệnh |
|---|---|
| Xem trạng thái | `ps` |
| Xem log của API và worker | `logs --tail 100 api worker` |
| Dừng, và chạy lại | `stop`, và `up --detach --wait` |
| Sao lưu ngay | `run --rm backup` |
| Xem tuổi của bản sao lưu | `exec -T worker psim backup-age` |
| Liệt kê pack đã xuất bản | `exec -T worker psim pack list` |

Sau khi sửa `/srv/psim/psim.env`, chạy lệnh `up --detach --wait` của Bảng 5 để giá trị mới có hiệu lực. Bảng 6 nêu các lỗi dễ gặp khi cài. Cách đọc: tìm phần chữ ở cột trái trong đầu ra của bạn.

**Bảng 6 - Lỗi thường gặp**

| Bạn thấy | Nguyên nhân | Cách sửa |
|---|---|---|
| `STOP: the copy of the release is not complete` | File chép bị lỗi | Chép lại gói, rồi giải nén lại |
| `another program uses port 443` | Máy có web server khác | `sudo ss -ltnp` cho biết chương trình nào; gỡ nó |
| `is for Ubuntu 24.04, and this is` | Gói Docker không hợp với hệ điều hành | Dùng Ubuntu 24.04, hoặc bỏ `--packages` khi có Internet |
| `Docker has images or containers in its older image store` | Máy đã có Docker và dữ liệu cũ | Dùng máy mới |
| `the clock says` ở dòng `FAIL` | Đồng hồ chậm | `sudo timedatectl set-time "2027-01-02 09:00:00"` |
| Trình duyệt không mở được trang, nhưng `smoke.sh` đạt | Mạng hoặc firewall chặn | Mở cổng 80 và 443 từ mạng của người dùng |
| Máy mất mạng với một phần công ty sau khi cài Docker | Docker dùng dải `172.17.0.0/16` tới `172.31.0.0/16`, trùng với mạng của bạn | Báo lại để đặt dải khác ở `/etc/docker/daemon.json` |
| `403` khi mở `/auth/admin/` | Máy của bạn ở ngoài `PSIM_ADMIN_NETWORK` | Chạy lại `setup_server.sh --admin-network <mạng đúng>` |
| Chứng chỉ tự ký sắp hết hạn | Nó chỉ dài 90 ngày | Xem lệnh dưới bảng này |

Theo Bảng 6, phần lớn lỗi sửa xong thì chạy lại đúng lệnh cũ. Để làm một chứng chỉ tự ký mới, chạy trong thư mục của gói:

```bash
sudo rm /srv/psim/secrets/tls_certificate /srv/psim/secrets/tls_key
sudo ./scripts/setup_server.sh
```

Khi muốn cài lại từ đầu, dùng khối dưới đây. **Nó xoá mọi trace, pack, người dùng, và cả bản sao lưu nằm trong `/srv/psim`. Không lấy lại được.** Chỉ dùng nó trên máy staging:

```bash
sudo docker compose --env-file /srv/psim/psim.env down --volumes
sudo rm -r /srv/psim
```

Sau khối đó, làm lại Mục 4. Docker và image vẫn còn trên máy, nên lần này nhanh hơn.
