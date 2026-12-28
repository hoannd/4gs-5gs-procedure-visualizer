# TST-PSIM-003 Báo cáo trace lớn để đo

| Trường | Giá trị |
|---|---|
| Document ID | TST-PSIM-003 |
| Version | 0.1 |
| Status | Draft |
| Date | 2026-12-28 |
| Work package | R0-17 (`PSIM-26`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan) |

## 1. Tóm tắt

R0-15 cần một file khoảng 1 GB để lấy các số đo của IMP-PSIM-001, Bảng 33. Lab chỉ có hai trace nhỏ, nên file lớn được ghép từ nhiều bản sao của chúng. Báo cáo này nêu file có gì, nó được ghép thế nào, và nó không đo được gì.

Bảng 1 nêu file. Cách đọc: mỗi dòng là một tính chất, đọc từ lệnh tạo file hoặc từ `capinfos` của bản pin 4.6.11.

**Bảng 1 - File trace lớn**

| Mục | Giá trị |
|---|---|
| Lệnh tạo | `make large-trace`, khoảng 30 giây trên máy cloud |
| Chỗ đặt | `.data/large-trace/large-trace.pcapng`, ngoài Git |
| SHA-256 | `c0751db1a438e729a688707307f6c48fc5522c28126cc98e5424ab32da9e1a2d` |
| Độ lớn | 1 000 096 396 byte |
| Số frame | 5 021 164 |
| Thời gian trong trace | 7 giờ 40 phút 52 giây |
| Nguồn | `4g/3a` và `5g/3a` trong `test/golden/lab/`, mỗi trace 3 932 bản sao |

Theo Bảng 1, file không cần được lưu: ai có repo cũng tạo lại được đúng file đó. Chạy hai lần cho hai file giống nhau từng byte. `make large-trace` so mã băm với `tools/large-trace/large-trace.sha256` ở mỗi lần chạy.

## 2. Cách ghép

Mục này nêu các bản sao khác nhau ở đâu. Nếu các bản sao giống hệt nhau, tshark coi chúng là gói gửi lại, và số đo sẽ sai.

Hình 1 vẽ cách ghép. Cách đọc: từ trái sang phải; mỗi bản sao đi qua mọi bước.

```mermaid
flowchart LR
    A["Hai trace lab 3a"] --> B["Chép 3 932 lần mỗi trace"]
    B --> C["Đổi địa chỉ theo site"]
    C --> D["Đổi thuê bao và cổng theo phiên"]
    D --> E["Dịch thời gian, tính lại checksum"]
    E --> F["Trộn theo thời gian, ghi một file"]
```

**Hình 1 - Cách ghép trace lớn**

Theo Hình 1, có hai khái niệm. Một *site* là một mạng lab có địa chỉ riêng; có 20 site chạy cùng lúc. Một *phiên* là một bản sao; các phiên của một site nối tiếp nhau, cách nhau 140 giây, như khi lab được khởi động lại.

Bảng 2 nêu từng thứ được đổi. Cách đọc: cột "Đổi theo" cho biết hai bản sao nào có giá trị khác nhau.

**Bảng 2 - Thứ được đổi trong mỗi bản sao**

| Thứ được đổi | Đổi theo | Dạng trong gói |
|---|---|---|
| Địa chỉ IP của các node và của UE | Site | Byte, chữ, chữ nén HPACK |
| IMSI, SUPI, SUCI | Phiên | Chữ, chữ nén HPACK, số BCD |
| IMEI, IMEISV | Phiên | Chữ, số BCD |
| M-TMSI và 5G-TMSI trong GUTI | Phiên | Byte |
| Diameter Session-Id | Phiên | Chữ |
| Cổng của client TCP và SCTP | Phiên | Byte |
| Thời gian | Site và phiên | Thời gian của frame |
| Checksum của IP, TCP, UDP | Tính lại | Byte |

Theo Bảng 2, mọi giá trị mới dài bằng giá trị cũ, nên không trường độ dài nào phải đổi. IMSI vẫn thuộc mạng thử 001/01. Trong file có 7 864 IMSI khác nhau.

## 3. Tỉ lệ giao thức

Mục này cho R0-15 biết mỗi giao thức có bao nhiêu dữ liệu. Số liệu đến từ một lượt đọc cả file bằng tshark 4.6.11, với lệnh:

```bash
tools/worker/run_in_worker.sh tshark -r .data/large-trace/large-trace.pcapng \
  -d tcp.port==7777,http2 -o nas-5gs.null_decipher:TRUE \
  -q -z io,phs -z expert
```

Bảng 3 nêu kết quả. Cách đọc: mỗi frame thuộc đúng một dòng; tỉ lệ byte tính trên byte của frame, không gồm phần đầu của PCAPNG.

**Bảng 3 - Số frame và byte theo giao thức**

| Giao thức | Frame | Tỉ lệ frame | Byte | Tỉ lệ byte |
|---|---|---|---|---|
| HTTP/2 (SBI) | 1 851 972 | 36,9% | 538 172 840 | 64,9% |
| TCP không có HTTP/2 | 1 266 104 | 25,2% | 85 867 016 | 10,3% |
| SCTP không có message tầng trên | 943 680 | 18,8% | 98 756 112 | 11,9% |
| PFCP | 581 936 | 11,6% | 41 663 472 | 5,0% |
| Diameter | 117 960 | 2,3% | 29 930 384 | 3,6% |
| GTP-U (ping) | 94 368 | 1,9% | 12 896 960 | 1,6% |
| S1AP | 70 776 | 1,4% | 9 075 056 | 1,1% |
| NGAP | 62 912 | 1,3% | 9 405 344 | 1,1% |
| GTPv2-C | 31 456 | 0,6% | 4 046 028 | 0,5% |
| Tổng | 5 021 164 | 100% | 829 813 212 | 100% |

Theo Bảng 3, SBI chiếm gần hai phần ba số byte. S1AP, NGAP và GTPv2-C ít frame, nên tốc độ của riêng chúng cần được đo trên phần đã lọc.

## 4. Phép kiểm

Mục này nêu vì sao tin được rằng các bản sao đúng. Cách kiểm: đọc hai trace gốc và file lớn bằng cùng một lệnh, rồi so số đếm.

Bảng 4 nêu kết quả. Cách đọc: "đúng 3 932 lần" nghĩa là số đếm của file lớn bằng số đếm của hai trace gốc nhân 3 932.

**Bảng 4 - Kết quả kiểm**

| Phép kiểm | Đo trên | Kết quả |
|---|---|---|
| Chạy hai lần, so từng byte | File 1 GB | Giống nhau |
| Số frame của từng giao thức | File 1 GB | Đúng 3 932 lần |
| Gói lỗi (malformed) | File 1 GB | 0, như trace gốc |
| Gói SCTP gửi lại; cổng TCP bị dùng lại | File 1 GB | 0 và 0 |
| Cảnh báo TCP | File 1 GB | Đúng 3 932 lần các cảnh báo có sẵn trong trace gốc |
| IMSI, IMEISV, TMSI, SUCI, Session-Id mà tshark đọc được | File 20 MB, 79 phiên | Mỗi phiên một giá trị riêng |
| Request ghép với response của GTPv2-C, PFCP, Diameter | File 20 MB, 79 phiên | Đúng 79 lần |

Theo Bảng 4, tshark coi mỗi bản sao là một phiên riêng, và không thấy lỗi mới nào. File 20 MB được tạo bằng `make large-trace SIZE_MB=20`.

## 5. Giới hạn và việc cho R0-15

Mục này nêu điều người đo cần biết trước khi dùng file.

- **Không có độ đa dạng.** File lặp lại 1a, 1b và 3a của lab. Nó đo tốc độ và bộ nhớ theo số frame. Nó không cho biết gì về mạng thật, và không dùng được cho số đo 4 của Bảng 33.
- **Nhiều kết nối ngắn.** Mỗi phiên mở kết nối mới, nên file có khoảng 118 000 lần mở TCP. Mạng thật có ít kết nối hơn, và mỗi kết nối dài hơn. Bộ nhớ của tshark trên file này vì vậy có thể cao hơn trên trace thật cùng độ lớn. Đây là suy luận, chưa đo.
- **Khoảng 420 node.** 20 site có địa chỉ riêng, nên Topology Map của file lớn hơn của một mạng lab.
- **Phần không đổi.** Mã NF instance, địa chỉ MAC, TEID, SEID và ID của S1AP, NGAP giống nhau ở mọi bản sao. TEID, SEID và ID vẫn là duy nhất theo node và thời gian. MAC của NAS không được tính lại, nên phép kiểm integrity sẽ sai.
- **Bộ nhớ.** Lượt đọc ở Mục 3 mất 2 phút 24 giây và dùng ít nhất 9,7 GB bộ nhớ, trong một tiến trình, không có `-2`, có thống kê `expert`. Máy cloud có 15 GB. R0-15 nên đo trên các phần cắt trước khi đọc cả file với `-2`.

Tóm lại, file đủ cho tám số đo của Bảng 33, trừ số đo 4. Để có ba kích thước, chạy `make large-trace` với `SIZE_MB` khác nhau; tỉ lệ giao thức giữ nguyên, vì file luôn có cùng số bản sao của hai trace.
