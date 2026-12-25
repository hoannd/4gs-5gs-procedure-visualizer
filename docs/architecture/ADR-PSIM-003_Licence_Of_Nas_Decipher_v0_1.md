# ADR-PSIM-003 Licence của nas-decipher

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-003 |
| Version | 0.1 |
| Status | Proposed |
| Date | 2026-12-25 |
| Work package | R0-03 (`PSIM-11`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan) |

## 1. Bối cảnh

`tools/nas-decipher` sẽ dùng CryptoMobile để giải mã NAS. R0-01 đã đặt nó dưới GPL-3.0. R0-03 đọc licence của CryptoMobile để đóng điểm mở OP-04, và thấy GPL-3.0 có thể không hợp. Tài liệu này nêu chỗ lệch và đề xuất cách sửa. Tôi không phải luật sư; pháp chế nên xác nhận trước khi phân phối ra ngoài.

## 2. Điều đã đọc

Tôi đọc phần đầu của mọi file trong CryptoMobile, ở commit `0857cbbf140c05c54688bdb2076c25eb8f3ddb89`. Bảng 1 nêu kết quả. Cách đọc: mỗi dòng là một phần của kho mã.

**Bảng 1 - Licence trong kho CryptoMobile**

| Phần | Lời ghi licence | Nhận xét |
|---|---|---|
| Mã Python và phần nối với C của tác giả | GPL "version 2 as published by the Free Software Foundation" | Không có câu "or any later version" |
| `setup.py` | `GPLv2+` | Mâu thuẫn với dòng trên |
| `license.txt` | Không có trong kho, dù các file nhắc tới nó | Không giải quyết được mâu thuẫn |
| `C_alg/`: KASUMI, SNOW 3G, ZUC | Trích từ spec của 3GPP và ETSI, không ghi licence | README nói việc dùng trong mạng và thiết bị thật có thể cần thoả thuận với GSMA hoặc ETSI |
| `C_alg/comp128.c` | GPL-2.0 cho phiên bản 1; ghi rõ licence của phiên bản 2 và 3 là "unknown" | PSIM không cần COMP128 |

Theo Bảng 1, cách đọc chặt là GPL chỉ phiên bản 2. Hai licence GPL-2.0-only và GPL-3.0 không gộp được vào một chương trình. `nas-decipher` import CryptoMobile, nên nó là một chương trình như vậy.

Ranh giới tiến trình ở mục B.6.4 của SAD thì vẫn đúng: phần còn lại của PSIM chỉ gọi `nas-decipher` qua dòng lệnh.

## 3. Quyết định đề xuất

Bảng 2 nêu ba việc. Cách đọc: cột cuối là lúc cần làm.

**Bảng 2 - Việc đề xuất**

| Mã | Việc | Khi nào |
|---|---|---|
| L-1 | Đổi licence của `tools/nas-decipher` từ GPL-3.0 sang GPL-2.0-only | Ngay khi Owner duyệt; thư mục chưa có mã |
| L-2 | Không build phần `pycomp128` của CryptoMobile | Khi viết `nas-decipher`, ở R2 |
| L-3 | Hỏi tác giả CryptoMobile xem ý định là "2" hay "2 trở lên" | Trước khi phân phối ra ngoài; Owner quyết định có hỏi hay không |

Theo Bảng 2, L-1 an toàn với cả hai cách đọc licence. Hai thư viện còn lại không cản việc này: pycrate 0.8.1 là LGPL 2.1 trở lên, và gói `cryptography` cho chọn BSD.

Phương án khác là bỏ CryptoMobile và tự viết SNOW 3G và ZUC. Tôi không chọn, vì phải tự kiểm mã mật mã, và lời nhắc của README về GSMA và ETSI vẫn áp dụng cho thuật toán.

## 4. Hệ quả

Nếu Owner duyệt L-1, cần thay file `tools/nas-decipher/LICENSE`, dòng licence trong `tools/nas-decipher/CLAUDE.md`, và ghi rõ phiên bản GPL ở mục B.6.4 của SAD. Tôi chưa đổi các file đó. Repo đang private và chưa phân phối gì, nên chưa có việc gì gấp.
