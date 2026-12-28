# TST-PSIM-002 Báo cáo đọc trace lab 3a của 4G và 5GS

| Trường | Giá trị |
|---|---|
| Document ID | TST-PSIM-002 |
| Version | 0.1 |
| Status | Draft |
| Date | 2026-12-25 |
| Work package | R0-04 (`PSIM-12`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan) |

## 1. Tóm tắt

R0 cần một trace thật sự chạy qua mạng cho biến thể 3a của mỗi thế hệ. Biến thể 3a là việc trạm xin giải phóng kết nối khi UE không dùng dữ liệu. Báo cáo này nêu hai trace đã bắt, cách chúng được đọc, và những chỗ mạng lab làm khác SAD.

Bảng 1 nêu hai trace. Cách đọc: dòng "Message của 3a" đếm các frame mang một message của scenario.

**Bảng 1 - Hai trace lab của 3a**

| Mục | 4G | 5GS |
|---|---|---|
| File trong `test/golden/lab/` | `4g/3a/lab-4g-3a.pcapng` | `5g/3a/lab-5g-3a.pcapng` |
| Độ lớn | 58 KB, 410 frame | 197 KB, 867 frame |
| Phần mềm | Open5GS 2.8.0, srsRAN 4G 26.10 | Open5GS 2.8.0, UERANSIM 3.4.0 có một chỗ sửa |
| Message của 3a | 5, ở frame 371 đến 377 | 8, ở frame 820 đến 830 |
| Cause trạm gửi | `user-inactivity` | `user-inactivity` |

Theo Bảng 1, cả hai trace có đủ message của 3a trên mạng lõi. **Owner đã xác nhận hai bảng kiểm ngày 2026-12-28.** Claude lập chúng. Sau đó, mã bước trong bảng kiểm 5GS đổi theo SAD 1.13, nên bảng này về lại `draft` và chờ Owner xác nhận lại. Mục 5 nêu cách xác nhận lại khi có thay đổi.

## 2. Cách bắt

Mục này nêu trace được tạo ra thế nào, để người đọc biết nó đáng tin tới đâu.

Lab chạy trên máy cloud, trong User-Mode Linux, vì kernel của máy đó không có SCTP. Lệnh là `LAB_STOP_AFTER=3a lab/cloud/run_uml.sh 4g <thư mục>`, và tương tự với `5g`. Hình 1 vẽ trình tự. Cách đọc: đi từ trái sang phải; việc bắt gói bao trùm mọi bước.

```mermaid
flowchart LR
    A["Bắt đầu bắt gói"] --> B["Khởi động mạng lõi và trạm"]
    B --> C["UE vào mạng: 1a, và 1b ở 5GS"]
    C --> D["Ping 4 gói"]
    D --> E["3a: trạm xin giải phóng"]
    E --> F["UE về idle, chờ 3 giây"]
    F --> G["Dừng bắt gói, tính SHA-256"]
```

**Hình 1 - Trình tự của một lần bắt**

Theo Hình 1, file chứa cả phần UE vào mạng, không chỉ 3a. Có hai lý do. Phần đó cho biết UE là ai, và trace 5GS phải có phần đầu của mỗi kết nối HTTP/2 thì header mới đọc được. Hệ quả: stage Detect sẽ thấy thêm procedure khác trước 3a.

Hai giới hạn cần nhớ khi dùng trace:

- **Thời gian của 4G không giống mạng thật.** Sóng giả lập chậm hơn thời gian thật khoảng 50 lần. Thứ tự và nội dung message thì đúng.
- **gNB được sửa một chỗ.** UERANSIM không có timer theo dõi hoạt động của UE, nên 3a được gây ra bằng lệnh `ue-release`. Bản gốc gửi cause `unspecified` với lệnh đó. Dockerfile của lab đổi nó thành `user-inactivity`, vì SAD dùng cause này để nhận ra 3a (Bảng Z3-9).

Tóm lại, trace đủ tốt để kiểm việc giải mã và nhận diện, và không dùng được để đo độ trễ.

## 3. Message của 3a

Mục này đặt từng frame cạnh bước của scenario. Đây là phần Owner nên so với Wireshark.

### 3.1 4G

Bảng 2 liệt kê năm message. Cách đọc: cột "Bước" theo ví dụ ở mục D.1.8 của SAD.

**Bảng 2 - Message của 4g/3a**

| Bước | Frame | Từ và tới | Message | Giá trị cần thấy |
|---|---|---|---|---|
| s2 | 371 | eNB → MME | UE Context Release Request | Cause 20, `user-inactivity` |
| s3 | 372 | MME → SGW-C | Release Access Bearers Request | Sequence 3 |
| s4 | 375 | SGW-C → MME | Release Access Bearers Response | Cause 16, Request accepted; sequence 3 |
| s6 | 376 | MME → eNB | UE Context Release Command | Cause 20 |
| s8 | 377 | eNB → MME | UE Context Release Complete | Cặp ID của UE là 1 và 1 |

Theo Bảng 2, thứ tự của 4G đúng như SAD. Frame 373 và 374 là PFCP giữa hai nửa của S-GW, và scenario không có bước nào cho chúng.

### 3.2 5GS

Bảng 3 liệt kê tám frame, xếp theo thời gian. Cách đọc: cột "Bước" theo Bảng D4-8 của SAD 1.13. Số bước thiếu là bước không có gói trong trace.

**Bảng 3 - Message của 5g/3a**

| Bước | Frame | Từ và tới | Message | Giá trị cần thấy |
|---|---|---|---|---|
| s2 | 820 | gNB → AMF | UE Context Release Request | Cause 20, `user-inactivity`; PDU session 1 |
| s3 | 821 | AMF → SMF | UpdateSMContext, request | `upCnxState` là `DEACTIVATED` |
| s4 | 823 | SMF → UPF | PFCP Session Modification Request | BUFF và NOCP bật, FORW tắt |
| s5 | 824 | UPF → SMF | PFCP Session Modification Response | Cause 1, accepted |
| s7 | 825 | SMF → AMF | UpdateSMContext, response, phần HEADERS | Status 200 |
| s7 | 827 | SMF → AMF | UpdateSMContext, response, phần DATA | `upCnxState` là `DEACTIVATED` |
| s8 | 829 | AMF → gNB | UE Context Release Command | Cause 20 |
| s10 | 830 | gNB → AMF | UE Context Release Complete | Cặp ID của UE là 1 và 1 |

Theo Bảng 3, AMF của Open5GS báo SMF trước, rồi mới ra lệnh cho gNB. Hình 2 vẽ thứ tự thấy trong trace.

```mermaid
sequenceDiagram
    participant G as gNB
    participant A as AMF
    participant S as SMF
    participant U as UPF
    G->>A: s2 - UE Context Release Request
    A->>S: s3 - UpdateSMContext request
    S->>U: s4 - Session Modification Request
    U->>S: s5 - Session Modification Response
    S->>A: s7 - UpdateSMContext response
    A->>G: s8 - UE Context Release Command
    G->>A: s10 - UE Context Release Complete
```

**Hình 2 - Thứ tự của 5g/3a trong trace lab**

Theo Hình 2, trace đi đúng thứ tự của Bảng D4-8. Trước SAD 1.13, bảng đó đặt s3 đến s7 sau s10; điểm T-1 của ADR-PSIM-013 đã sửa.

## 4. Kết quả đọc và điều cần biết cho các step sau

Mục này nêu bằng chứng rằng bảng kiểm đúng, rồi nêu các điểm mà trace dạy thêm.

Mọi số trong bảng kiểm được đọc hai lần, bằng hai bộ giải mã độc lập. Lần một là tshark 4.6.11 trong image `worker-dev`. Lần hai là một script riêng tự tách pcapng, SCTP, TCP, GTPv2-C và PFCP, với pycrate cho ASN.1 và thư viện `hpack` cho HTTP/2. Bảng 4 so hai lần đếm. Cách đọc: mỗi ô ghi số frame, rồi số PDU.

**Bảng 4 - Số PDU theo hai bộ giải mã**

| Trace | Giao thức | tshark 4.6.11 | Bộ giải mã thứ hai |
|---|---|---|---|
| 4G | S1AP | 18, 18 | 18, 18 |
| 4G | GTPv2-C | 8, 8 | 8, 8 |
| 4G | Diameter | 30, 30 | 30, 30 (chỉ đếm chunk SCTP) |
| 4G | PFCP | 119, 119 | 119, 119 |
| 5GS | NGAP | 16, 17 | 16, 17 |
| 5GS | PFCP | 29, 29 | 29, 29 |
| 5GS | HTTP/2 | 471, 589 | 471, 589 |

Theo Bảng 4, hai lần đọc khớp nhau, kể cả danh sách frame có nhiều PDU. ID của UE, cause, TEID và SEID của các message 3a cũng khớp. tshark không báo frame hỏng hay frame bị cắt nào. Vài lần TCP bị từ chối ở đầu trace là lúc network function gọi NRF khi NRF chưa sẵn sàng.

Bảng 5 nêu các điểm đáng chú ý. Cách đọc: cột cuối là step cần dùng tới điểm đó.

**Bảng 5 - Điều trace cho thấy**

| Điểm | Chi tiết | Ảnh hưởng tới |
|---|---|---|
| Thứ tự của 5GS khác SAD 1.12 | AMF gọi SMF trước khi ra lệnh cho gNB. TS 23.502, clause 4.2.6, bước 5, cho thứ tự này là đúng, nên SAD 1.13 đã đổi theo | R0-10b: đã giải quyết |
| Một message SBI nằm ở hai frame | Response có HEADERS ở frame 825 và DATA ở frame 827 | R0-08, R0-09 |
| Một frame có hai PDU | Frame 669 của trace 5GS có hai Uplink NAS Transport | R0-08 |
| Một PDU có field lặp | tshark cho hai giá trị `s1ap.MME_UE_S1AP_ID` ở frame 376; giá trị thứ hai do tshark tự thêm và ẩn. Không được đếm PDU bằng field này | R0-08, R0-09 |
| Hai đầu S11 dùng cùng một TEID | MME và SGW-C đều cấp giá trị 8. Chỉ địa chỉ đi kèm mới phân biệt được hai TEID | R1, stage Correlate |
| S-GW và P-GW tách đôi | Open5GS tách control plane và user plane. Topology Map ghi hai node cùng loại `sgw`, và hai node cùng loại `pgw` | R0-11 |

Theo Bảng 5, không điểm nào chặn R0-07 hay R0-08. Điểm đầu đã được giải quyết ở R0-10b, theo ADR-PSIM-013.

## 5. Việc của Owner

Owner đã xác nhận cả hai bảng kiểm ngày 2026-12-28. Mục này giữ lại cách làm, để dùng khi trace hoặc bảng kiểm thay đổi. Bảng 6 liệt kê các file của mỗi trace.

**Bảng 6 - File đi kèm mỗi trace**

| File | Nội dung | Lược đồ |
|---|---|---|
| `handover.yaml` | Phiếu bàn giao, theo mục 9.7 của IMP | `test/golden/schemas/handover-1.json` |
| `checklist.yaml` | Bảng kiểm: số PDU của mỗi giao thức, và giá trị field của từng message 3a | `test/golden/schemas/checklist-1.json` |
| `topology.yaml` | Tên node theo địa chỉ. Chưa có trường `trace`, vì stage S1 mới tính `trace_id` | Topology Map của SAD, khi R0-07 thêm `trace` |

Theo Bảng 6, chỉ `checklist.yaml` cần người xác nhận. Các bước là:

1. Mở hai trace bằng Wireshark. Với trace 5GS, chọn Decode As: TCP port 7777 là HTTP2.
2. So các frame với Bảng 2 và Bảng 3.
3. Nếu đúng, đổi `status` thành `confirmed`, điền `confirmed_by` và `confirmed_on`, hoặc nhờ Claude làm việc đó.

Hai lược đồ nằm cạnh trace, không ở `schemas/`. Thư mục `schemas/` chỉ chứa file sinh từ model của `psim_core`, còn hai loại phiếu này không đi vào pipeline.

Lệnh `make trace-check` so lại phiếu, mã băm và bảng kiểm với tshark của bản pin; CI cũng chạy lệnh này. Tóm lại, R0-07 và R0-08 có đủ đầu vào để bắt đầu, và bảng kiểm đã được Owner xác nhận.
