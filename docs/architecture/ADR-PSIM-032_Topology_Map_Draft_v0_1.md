# ADR-PSIM-032 Bản nháp Topology Map

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-032 |
| Version | 0.1 |
| Status | Proposed |
| Date | 2026-12-29 |
| Work package | R1-05c (`PSIM-95`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), chưa duyệt |
| Bản vá của SAD | Bản SAD kế tiếp sau 1.20; văn bản ở Mục 6 |
| Nguồn | SAD-PSIM-001 bản 1.19, mục C.2.3, Bảng C2-2; IMP-PSIM-001 bản 1.4, Bảng 43 |

## 1. Bối cảnh

Trace chỉ có địa chỉ, còn diagram vẽ tên node. Topology Map nối hai thứ đó, và hiện nay Trace Custodian phải tự viết file này. R1-05c làm bản nháp: hệ thống đọc vai trò của mỗi địa chỉ trong giao thức rồi gợi ý loại node. Người dùng xác nhận hoặc sửa.

Mục C.2.3 của SAD nêu tám luật ở Bảng C2-2. Khi thử các luật đó trên trace lab, có tám điểm mà SAD để ngỏ, hoặc luật cho kết quả sai nếu làm đúng từng chữ. Tài liệu này ghi tám điểm để Owner quyết định. Chưa điểm nào được coi là đã chốt.

Cách tìm ra: tôi đọc vai trò của từng địa chỉ trên 21 trace lab, so với `topology.yaml` do người viết, rồi viết luật. Trong số đó, 13 trace đã ở `main` và 8 trace ở các PR 192, 193 và 194. Hình 1 vẽ cách một địa chỉ nhận loại. Cách đọc: đi từ trên xuống; mã T là điểm ở Bảng 1.

**Hình 1 - Cách một địa chỉ nhận loại node**

```mermaid
flowchart TD
    A["S2 đọc trace một lượt"] --> B["Ghi dấu hiệu của từng địa chỉ, T-3 đến T-6"]
    B --> C{"Có dấu hiệu chỉ đúng một loại?"}
    C -->|"Không"| E["Để trống loại, ghi lý do, T-7"]
    C -->|"Có"| D{"Mọi dấu hiệu khác đều hợp với loại đó?"}
    D -->|"Không"| E
    D -->|"Có"| F["Gợi ý loại đó, kèm lý do"]
    E --> G["Trace Custodian khai loại"]
    F --> H["Trace Custodian xác nhận hoặc sửa"]
```

Theo Hình 1, hệ thống có hai câu trả lời: một loại kèm lý do, hoặc "chưa biết" kèm lý do. Nó không có câu trả lời thứ ba là đoán. Mục 2 nêu từng điểm.

## 2. Quyết định đề xuất

Bảng 1 nêu tám điểm. Cách đọc: cột "SAD nói" là chữ hiện có; cột "Mã đang làm" là đề xuất, và mã đã chạy theo đó; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Tám điểm chờ duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| T-1 | C.2.3 viết "Stage suy ra bản nháp"; các bảng khác nói đó là S1 | S2 làm bản nháp, trong cùng lượt đọc với báo cáo Probe. Kết quả là file riêng `topology-draft.json`, có khoá riêng | Dễ |
| T-2 | Không nêu nơi đặt luật | Luật nằm ở `content/adapters/topology/node-types.yaml`. File này không tính vào `adapter_rev` | Dễ |
| T-3 | Bên nhận Diameter với Application-Id của S6a là `hss`, của Gx là `pcrf` | "Nhận" là nhận request, không phải nhận kết nối. S6a chỉ tính bốn request đi tới HSS: Update Location, Authentication Information, Purge UE, Notify. Gx chỉ tính Credit Control Request | Dễ |
| T-4 | Bên nhận request HTTP/2 có path bắt đầu bằng tên service là network function tương ứng | Giữ luật, nhưng bỏ path có chữ `notify` hoặc `callback` | Dễ |
| T-5 | Bên nhận kết nối SCTP mang S1AP là `mme`, mang NGAP là `amf`; bên kia là `enb`, `gnb` | Giữ luật khi trace có gói mở kết nối. Thêm một luật: bên gửi Initial UE Message là `enb` hoặc `gnb`, bên nhận là `mme` hoặc `amf` | Dễ |
| T-6 | Bên nhận PFCP Session Establishment Request là `upf` | Ở 5GS là `upf`. Ở 4G, bên nhận có cùng loại với bên gửi: `sgw` hoặc `pgw` | Dễ |
| T-7 | Ba trường hợp cần người xử lý; không nêu cách báo | Bản nháp liệt kê mọi địa chỉ có signalling. Địa chỉ chưa có loại đứng đầu, và mang một trong bốn trạng thái ở Bảng 2 | Dễ |
| T-8 | E.5.1 nêu màn hình Studio; không nêu CLI | `psim probe` in từng node kèm lý do. `--topology-draft <file>` ghi một Topology Map dạng YAML để sửa rồi đưa cho `psim decipher`. Lệnh không ghi đè file đã có. API và màn hình thuộc R1-21c | Dễ |

Theo Bảng 1, ba điểm T-3, T-4 và T-6 sửa luật vì luật gốc cho kết quả sai trên trace lab:

- **T-3.** Trong cả mười một trace 4G, MME và HSS đều mở kết nối tới nhau; P-GW và PCRF cũng vậy. Bên nhận kết nối vì vậy không nói lên điều gì.
- **T-4.** Trong lab 5GS, NRF gửi thông báo tới path `/nnrf-nfm/v1/nf-status-notify` của AMF, SMF, AUSF, UDM và PCF. Theo chữ của SAD, cả năm node này sẽ thành `nrf`.
- **T-6.** Mục C.5.5 và `interfaces.yaml` coi SGW-C và SGW-U cùng là loại `sgw`, để suy ra giao diện Sxa. Nếu gợi ý `upf`, giao diện này sẽ không suy ra được.

Điểm T-5 thêm một luật vì trace thật thường bắt đầu khi kết nối SCTP đã mở từ lâu. Khi đó luật gốc không dùng được. Hai message này chỉ đi một chiều, nên chúng đủ để kết luận.

Bảng 2 giải thích bốn trạng thái của T-7. Cách đọc: mỗi dòng là một lý do khiến hệ thống không chọn loại.

**Bảng 2 - Bốn trạng thái của một địa chỉ chưa có loại**

| Trạng thái | Nghĩa | Ví dụ |
|---|---|---|
| `several_types` | Các dấu hiệu chỉ các loại khác nhau | AMF và SMF chung một địa chỉ |
| `relay` | Node vừa nhận vừa gửi cùng một loại request | DRA, SCP |
| `uncertain` | Trace chỉ thu hẹp được còn vài loại | Trace chỉ có PFCP: `smf`, `sgw` hoặc `pgw` |
| `no_hint` | Không luật nào khớp | NSSF chỉ gửi request, không nhận |

Theo Bảng 2, mỗi trạng thái cho người dùng biết nên nhìn vào đâu. Node đứng sau NAT hoặc load balancer thì không có dấu hiệu nào trong trace, nên người dùng vẫn phải tự biết.

## 3. Các phương án khác

Bảng 3 nêu các phương án đã xét cho ba điểm có hơn một cách hợp lý.

**Bảng 3 - Phương án khác cho T-1, T-2 và T-7**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| T-1 | S1 làm bản nháp, như chữ ở Bảng B7-3 | S1 không đọc giao thức của cả trace, nên phải thêm một lượt đọc |
| T-2 | Đặt luật trong `probe.yaml` | `adapter_rev` đổi, nên mọi `manifest_id` cũ đổi theo, dù S3 và S4 không dùng luật này |
| T-7 | Khi có nhiều loại, ghi luôn danh sách loại vào map | Một dấu hiệu sai, ví dụ từ một SCP, sẽ thành một quyết định sai mà không ai thấy |

Theo Bảng 3, các lựa chọn giữ một nguyên tắc: thêm gợi ý không làm đổi kết quả của trace cũ. `make test-golden` đạt mà không sửa file nào trong `expected/`.

## 4. Kết quả

Bảng 4 nêu kết quả so với `topology.yaml`. Cách đọc: cột "Chưa có loại" liệt kê các node mà hệ thống để người dùng khai.

**Bảng 4 - Kết quả trên trace lab**

| Trace | Số trace | Gợi ý sai | Chưa có loại |
|---|---|---|---|
| 4G | 11 | 0 | Không có |
| 5GS có PDU session | 8 | 0 | NSSF |
| 5GS 1a, chỉ có Registration | 1 | 0 | NSSF, SMF, UPF, BSF |
| 5GS với SBI trong TLS | 1 | 0 | NSSF, NRF, AUSF, UDM, PCF, BSF, UDR |

Theo Bảng 4, không gợi ý nào sai trên 21 trace. Phép thử `it_topology_draft.py` của `make test-golden` tự tìm mọi trace có `topology.yaml`, nên các trace mới được kiểm ngay khi chúng vào `main`. Ba nhóm cuối cho thấy hệ thống báo thiếu thay vì đoán.

Tôi cũng bỏ gói mở kết nối khỏi trace 4g/5a và 5g/5a để giả một trace bắt giữa chừng. Các gợi ý vẫn đủ như trước. Khi bỏ thêm cả Initial UE Message, chỉ eNB và gNB trở thành `uncertain`.

Về tốc độ, trên file 20 MB, S2 mất khoảng 5,7 giây thay vì 4,9 giây (trung vị của ba lần đo). Phần thêm này chỉ chạy một lần cho mỗi trace. Chưa đo trên file 1 GB.

## 5. Giới hạn

Bốn giới hạn của cách làm này:

- **NSSF.** Trong lab, NSSF không nhận request nào. Body của lệnh đăng ký với NRF có loại của chính NF gửi, nên một luật đọc body có thể nhận ra NSSF. Bảng C2-2 không có luật này, và R1-05c không thêm.
- **Mỗi địa chỉ một node.** Bản nháp không tự gộp hai địa chỉ của cùng một node, và không tách nhiều chức năng trên cùng địa chỉ theo cổng.
- **X2AP và XnAP.** Lab không có trace nào mang hai giao thức này. Luật để `uncertain` giữa `enb` và `gnb`, và mới được thử bằng dữ liệu tự đặt.
- **SBI trong TLS.** Khi chưa có key log, không ai đọc được path. R1-07a xử lý việc này.

Không giới hạn nào tạo ra gợi ý sai. Chúng chỉ làm người dùng phải khai thêm.

## 6. Văn bản cần đổi trong SAD

Mục này dành cho người viết bản vá SAD, sau khi Owner duyệt. Các đoạn gốc được đối chiếu với SAD bản 1.19. Bảng 5 liệt kê các chỗ. Cách đọc: cột "Điểm" là quyết định mà chỗ đó ghi lại.

**Bảng 5 - Các chỗ của SAD cần sửa**

| Mã | File của SAD | Chỗ sửa | Điểm |
|---|---|---|---|
| V-1 | `C01_Tong_quan_pipeline_va_nhan_trace.md` | Bảng C2-2 | T-3 đến T-6 |
| V-2 | `C01_Tong_quan_pipeline_va_nhan_trace.md` | C.2.3, đoạn trước và đoạn sau Bảng C2-2 | T-1, T-2, T-7, T-8 |
| V-3 | `C01_Tong_quan_pipeline_va_nhan_trace.md` | Bảng C1-1, dòng S2 | T-1 |
| V-4 | `B05_Mo_hinh_du_lieu_mien.md` | Cây thư mục, và Bảng B5-8 dòng `adapter_rev` | T-1, T-2 |
| V-5 | `B07_Hop_dong_API_va_dinh_dang.md`, `E05_Studio.md`, `Z02_JSON_Schema.md` | Chữ "S1 gợi ý" | T-1 |
| V-6 | `Z02_JSON_Schema.md` | Đoạn sau Bảng Z2-7, về hai file luật | T-2 |

Theo Bảng 5, có sáu nhóm chỗ sửa trong năm file. Lược đồ của Topology Map ở mục Z.2.7 không đổi. Văn bản của từng nhóm như sau.

**V-1.** Thay năm dòng của Bảng C2-2 bằng các dòng dưới đây; các dòng khác giữ nguyên.

> | Bên nhận kết nối SCTP mang S1AP, hoặc bên nhận S1AP Initial UE Message | `mme`; bên kia là `enb` |
> | Bên nhận kết nối SCTP mang NGAP, hoặc bên nhận NGAP Initial UE Message | `amf`; bên kia là `gnb` |
> | Bên gửi PFCP Session Establishment Request | Ở 5GS: `smf`, bên nhận là `upf`. Ở 4G: bên nhận có cùng loại với bên gửi, `sgw` hoặc `pgw` |
> | Bên nhận request của S6a: Update Location, Authentication Information, Purge UE, Notify | `hss` |
> | Bên nhận Credit Control Request của Gx | `pcrf` |

Trong dòng HTTP/2, thêm vào cuối cột "Quan sát": "; không tính path có chữ `notify` hoặc `callback`".

**V-2.** Trong đoạn trước Bảng C2-2, thay câu "Stage suy ra bản nháp từ vai trò của mỗi địa chỉ trong giao thức." bằng:

> Stage S2 suy ra bản nháp từ vai trò của mỗi địa chỉ trong giao thức, trong cùng lượt đọc với báo cáo Probe, và ghi vào `topology-draft.json`. Luật nằm ở `content/adapters/topology/node-types.yaml`.

Thêm vào sau đoạn bắt đầu bằng "Theo Bảng C2-2, phần lớn node được nhận ra tự động":

> Bản nháp liệt kê mọi địa chỉ có signalling, có TLS, hoặc có dữ liệu mà không dissector nào đọc được. Khi dấu hiệu không đủ, loại để trống và địa chỉ mang một trong bốn trạng thái: `several_types` khi các dấu hiệu chỉ nhiều loại; `relay` khi node vừa nhận vừa gửi cùng một loại request; `uncertain` khi còn vài loại có thể; `no_hint` khi không luật nào khớp. Với CLI, `psim probe --topology-draft` ghi bản nháp thành file YAML để sửa. Các điểm này được chốt ở ADR-PSIM-032.

**V-3.** Ở dòng S2 của Bảng C1-1, cột đầu vào thêm "; file luật `node-types.yaml`", cột đầu ra thêm "; `topology-draft.json`: loại node gợi ý cho từng địa chỉ".

**V-4.** Trong cây thư mục, thêm sau dòng `probe-report.json`:

> `topology/<draft_key>/topology-draft.json`: bản nháp Topology Map; `draft_key` đổi khi luật gợi ý đổi

Ở Bảng B5-8, dòng `adapter_rev`, thêm vào cột "Không đi vào hàm băm": "; luật gợi ý loại node, `topology/node-types.yaml`".

**V-5.** Ở ba file, thay "S1 gợi ý" bằng "S2 gợi ý": Bảng B7-3 dòng "Topology", mục E.5.1 đoạn "Topology", và Bảng Z2-1 dòng "Topology Map".

**V-6.** Thêm vào sau câu nêu hai model `ProbeRules` và `DissectionRules`:

> File `content/adapters/topology/node-types.yaml` cũng vậy, với model `NodeTypeRules`.

Tóm lại, sáu nhóm này chỉ ghi lại điều mã đang làm. Khi Owner đổi một điểm ở Bảng 1, văn bản của nhóm tương ứng phải đổi theo trước khi vào SAD.
