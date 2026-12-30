# ADR-PSIM-044 Message của di động: handover, S10 và GTP-U

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-044 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-30 |
| Work package | R1-08d (`PSIM-103`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả tám điểm ngày 2026-12-30 |
| Bản vá của SAD | Chưa làm; văn bản ở Mục 6 |
| Nguồn | SAD-PSIM-001 bản 1.20, mục C.2.2, C.5.2, C.5.3, C.5.5, C.6.4, Z.1, Z.2.7 và Z.3; ADR-PSIM-033; ADR-PSIM-038; ADR-PSIM-040; TS 29.281 bản 19.2.0, clause 7.2.1, 7.2.2, 7.2.3, 7.3.1 và 7.3.2; TS 29.274 bản 19.6.0, Bảng 6.1-1 và clause 7.3.8, 7.3.10, 7.3.11, 7.3.16, 7.3.17 |

## 1. Bối cảnh

Khi UE đổi trạm phát, mạng gửi các message mà PSIM chưa đọc hết. R1-08d thêm chúng: handover trên S1AP và NGAP, GTPv2-C giữa hai MME trên S10, và End Marker của GTP-U. Các case 6, 8, 9 và 11 cần các message này. Khi làm, có tám điểm mà SAD để ngỏ hoặc nói khác. Tài liệu này nêu câu trả lời mà mã đang dùng. Owner đã duyệt cả tám điểm ngày 2026-12-30.

Cách kiểm: tôi chạy S1 đến S5 và S8 trên ba trace lab 4g/6a, 4g/8a và 4g/9a, bằng Wireshark 4.6.11. Lab chưa có trace S10 và chưa có trace handover 5GS. Vì vậy tôi viết thêm 41 frame tổng hợp, và đọc chúng bằng cùng bản tshark.

Hình 1 vẽ các tunnel của một UE trong S1 handover. Cách đọc: nét liền là tunnel thường; nét đứt là tunnel chỉ có trong lúc handover; mã M là điểm ở Bảng 1.

**Hình 1 - Các tunnel của một UE trong S1 handover**

```mermaid
flowchart LR
    SRC["eNB nguồn"] -.->|"Tunnel chuyển tiếp (M-3)"| SGW["S-GW"]
    SGW -.->|"Tunnel chuyển tiếp (M-3)"| DST["eNB đích"]
    SGW ---|"Tunnel mới"| DST
    SGW -->|"End Marker trên tunnel cũ (M-1, M-8)"| SRC
```

Theo Hình 1, mỗi End Marker đi trên một tunnel. S5 phải biết tunnel đó là của UE nào, kể cả khi tunnel chỉ có trong lúc handover.

## 2. Tám điểm đã duyệt

Bảng 1 nêu tám điểm. Cách đọc: cột "SAD nói" là điều có ở SAD 1.20; cột "Mã đang làm" là điều đã duyệt; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Tám điểm đã duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| M-1 | GTP-U chỉ có hai loại message: End Marker và Error Indication | Thêm tên cho Echo Request, Echo Response và Supported Extension Headers Notification. Nếu không, chúng thành `gtp.unknown` | Dễ |
| M-2 | S10 có các message từ Identification tới Forward Relocation Complete | Thêm bốn message, mã 137 đến 140: Forward Access Context và Relocation Cancel. Bốn Spec Entry được sinh từ TS 29.274 | Dễ |
| M-3 | Định danh `s1u_teid` lấy từ một field | `s1u_teid` có ba nguồn. Hai nguồn mới là tunnel chuyển tiếp, và có vai `forwarding_dl` hoặc `forwarding_ul`. Nguồn có trường mới `with_form: address_bytes`, để đọc địa chỉ từ byte gốc | Dễ, nhưng lược đồ đổi |
| M-4 | `handover_type` là một thuộc tính của S1AP, chưa nêu giá trị | Bảy giá trị ở S1AP, bốn giá trị ở NGAP, ví dụ `intra_lte`, `eps_to_5gs`, `intra_5gs` | Vừa: signature sẽ dùng các tên này |
| M-5 | Error Indication có định danh `gtp.teid` | Lấy thêm tunnel mà bên gửi không biết, từ thân message | Dễ |
| M-6 | Chưa nêu cách S3 theo UE qua handover | Request đầu tiên của UE sau handover nêu số tạm và bộ key đã biết, nên S3 nối nó với ngữ cảnh NAS cũ. Nếu request có header mã hoá, S3 chỉ làm vậy khi thuật toán là null | Dễ; `engine_rev` thành 6 |
| M-7 | Identification Request mang nguyên message Attach Request | NAS bên trong thành một message con, có giao diện S10, đi giữa hai MME | Vừa: xem giới hạn ở Mục 5 |
| M-8 | End Marker có `gtp.teid`, chưa nêu luật nối | S5 nối End Marker với S1AP hoặc NGAP bằng TEID và địa chỉ. Luật cấp số thêm Handover Command, vì message này nêu tunnel chuyển tiếp của S-GW | Dễ |

Theo Bảng 1, chỉ M-3 đổi lược đồ của adapter. M-4 và M-7 đáng xem kỹ nhất, vì signature viết ở R1-11 sẽ dựa vào chúng.

Lý do của ba điểm khó thấy:

- **M-3.** Một message handover có nhiều địa chỉ, nhưng Wireshark cho mọi địa chỉ dạng đọc được vào cùng một field. Vì vậy không biết địa chỉ nào đi với TEID nào. Mỗi địa chỉ dạng byte thì có field riêng, nên phép ghép luôn đúng.
- **M-6.** Sau handover, mạng cấp số mới cho kết nối, và UE không gửi message mở đầu. Trước thay đổi này, một message NAS của 4g/8a không đọc được.
- **M-8.** Trước thay đổi này, End Marker của 6a và 8a không thuộc UE nào.

## 3. Kết quả

Bảng 2 nêu kết quả trên ba trace lab. Cách đọc: mỗi dòng là một trace có một UE thật; cột "Chưa đọc" đếm message không có tên và message NAS còn bị che.

**Bảng 2 - Kết quả trên trace lab**

| Trace | Message | UE Context | Message của UE | End Marker | Chưa đọc |
|---|---|---|---|---|---|
| 4g/6a, S1 handover | 275 | 1 | 72 | 3 | 0 |
| 4g/8a, S1 handover rồi TAU | 332 | 1 | 76 | 3 | 0 |
| 4g/9a | 339 | 1 | 65 | 0 | 0 |

Theo Bảng 2, mỗi trace cho đúng một UE, và mọi message có tên. Message không thuộc UE nào là message của node, ví dụ heartbeat của PFCP.

Bảng 3 nêu phần dựa vào frame tổng hợp. Cách đọc: cột "Điều được kiểm" là điều phép thử so; cột cuối nêu trace lab nào cũng có nhóm đó.

**Bảng 3 - Phần được thử bằng frame tổng hợp**

| Nhóm | Điều được kiểm | Trace lab |
|---|---|---|
| Handover trên S1AP | Tên, loại handover, cause, địa chỉ của từng TEID | 6a, 8a, một phần |
| Handover trên NGAP | Tên, loại handover, phiên PDU, TEID của N3 | Chưa có |
| GTPv2-C trên S10 | Tên, IMSI, TEID, message NAS bên trong | Chưa có |
| GTP-U | Tên, tunnel của bên nhận, tunnel trong Error Indication | 6a, 8a, chỉ End Marker |

Theo Bảng 3, handover của 5GS và S10 chưa có bằng chứng từ một mạng chạy thật. Khi lab có trace đó, trace phải được thêm vào golden.

## 4. Các phương án khác

Bảng 4 nêu các phương án không chọn. Cách đọc: mỗi dòng là một phương án cho một điểm của Bảng 1.

**Bảng 4 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| M-1 | Bỏ các message này ở S1 | Các message này có thể giải thích một lỗi của đường truyền |
| M-3 | Ghép TEID với địa chỉ theo thứ tự | Thứ tự sai ngay khi một bearer thiếu một tunnel |
| M-3 | Tạo định danh riêng cho tunnel chuyển tiếp | Mỗi luật nối phải viết hai lần, và End Marker không cho biết nó đi trên loại nào |
| M-6 | Nối theo cặp TEID ở S3 | S3 chạy trước khi có Message Index, nên nó chưa đọc TEID |
| M-7 | Không đọc NAS bên trong S10 | Mất GUTI, là đường nối giữa hai MME ở case 11 |

Theo Bảng 4, phương án của M-1 và M-7 có thể chọn lại về sau mà không đổi mã lõi, vì cả hai nằm trong `content/`.

## 5. Hệ quả và giới hạn

- `engine_rev`, `adapter_rev` và `link_rules_rev` đổi, nên `manifest_id` và mã instance của mọi trace đổi. Kết quả cũ không bị ghi đè.
- Trong `expected/`, ba trace 6a, 8a và 9a là mới. Hai trace 3a chỉ đổi `manifest_id` và `instance_id`. Các trace khác không đổi. Owner cho cập nhật `expected/` cùng pull request với mã, chỉ cho pull request này, ngày 2026-12-30.
- **Signature của Attach và TAU phải nêu giao diện NAS.** Theo M-7, bản sao của Attach Request trên S10 có cùng tên. Nếu signature không nêu giao diện, một lần Attach có thể thành hai. R1-11b và R1-16h phải theo điều này.
- **NGAP không có vai cho tunnel chuyển tiếp.** Các tunnel này có chung một field với tunnel thường. Vì vậy `n3_teid` không cho biết loại.
- **Tunnel Status, mã 253, chưa có tên.** TS 29.281 có message này, nhưng bản tshark được pin chưa đặt tên cho nó. Nó sẽ là `gtp.unknown`.
- **Container của handover** chưa trỏ tới message RRC hoặc NGAP bên trong, trong Spec Entry. Chưa work package nào nhận việc này; tôi đề xuất làm cùng R1-15g.

## 6. Văn bản cần đổi trong SAD

Bảng 5 nêu các câu cần đổi, để người viết bản vá SAD chép vào. Cách đọc: "Thêm" nghĩa là giữ câu cũ và viết câu mới ngay sau nó.

**Bảng 5 - Câu cần đổi trong SAD**

| Điểm | Vị trí | Đổi thành |
|---|---|---|
| M-1 | Mục C.5.2, ý "GTP-U" | "Có tên cho năm loại message: End Marker, Error Indication, Echo Request, Echo Response và Supported Extension Headers Notification. Gói G-PDU đã bị lọc ở stage S1." |
| M-3 | Bảng C5-3, dòng S1AP, cột "Định danh chính" | Thêm: `s1ap.dL_gTP_TEID`, `s1ap.uL_GTP_TEID` |
| M-3 | Mục C.5.2, ví dụ adapter S1AP, dòng `s1u_teid` | Thay bằng ba nguồn trong `content/adapters/s1ap.yaml` |
| M-5 | Bảng C5-3, dòng GTP-U, cột "Định danh chính" | Thêm: `gtp.teid_data` kèm `gtp.gsn_ipv4` |
| M-6 | Mục C.3, đoạn thêm theo ADR-PSIM-033 | Thêm: "Sau handover, request đầu tiên của UE nêu số tạm và bộ key đã biết, nên nó dùng tiếp ngữ cảnh cũ." |
| M-7 | Mục C.5.2, ý về GTPv2-C | Thêm: "Trên S10, NAS nằm trong một message thành message con, có giao diện S10." |
| M-8 | Bảng C6-4, dòng "Handover S1 hoặc N2" | Cột "Đường nối" thêm: "End Marker nối theo TEID và địa chỉ của bên nhận" |
| M-3, M-5 | Phụ lục Z.1 | Thêm `gtp.gsn_ipv4`, `gtp.teid_data`, `s1ap.dL_gTP_TEID`, `s1ap.dL_transportLayerAddress`, `s1ap.transportLayerAddress`, `s1ap.uL_GTP_TEID`, `s1ap.uL_TransportLayerAddress` |
| M-1, M-2 | Bảng Z3-3 | Thêm `gtp.EchoRequest`, `gtp.EchoResponse`, `gtp.SupportedExtensionHeadersNotification`, `gtpv2.ForwardAccessContextNotification`, `gtpv2.ForwardAccessContextAcknowledge`, `gtpv2.RelocationCancelRequest`, `gtpv2.RelocationCancelResponse` |
| M-3 | Mục Z.2.7, `$defs/id_source` | Thêm `with_form`, theo `schemas/protocol-adapter-1.json` |

Theo Bảng 5, chỉ Z.2.7 đổi hợp đồng. Pull request của bản vá phải bỏ phần của ADR này trong `packages/psim_core/test/test_json_schemas.py`, và trong `_NEW_FIELDS` và `_NEW_NAMES` của `packages/psim_adapters/test/test_protocol_adapters.py`. Nếu không, `make check` báo lỗi.
