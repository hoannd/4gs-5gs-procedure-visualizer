# Giải pháp kiến trúc chi tiết — TLS, HTTP/2, IPsec, quản lý key

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — TLS, HTTP/2, IPsec, quản lý key |
| Version | 1.30 |
| Status | Approved |
| Date | 2027-01-02 |
| Classification | Public |
| Phase | — *(chưa xác định; dự án chưa có mô hình phase)* |
| Abstraction Level | — *(chưa xác định; dự án chưa có khung abstraction level)* |
| Owner | Platform Architect (Hoan) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan) |
| Writing Convention | Tiếng Việt kỹ thuật, câu ngắn; thuật ngữ 3GPP và tên công cụ giữ nguyên tiếng Anh |
| Naming Convention | Long Document Structuring Method v0.1; quy tắc tên file ở `00_Khung_quan_tri.md` |
| Revision Method | patch-don't-rewrite |
| Part | 13 of 50 |
| Sections In This Part | §C.3.6 đến §C.3.10 |
| Depends On | C03a, C04 |
| Creation Order | 12 of 50 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của part | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Kết quả nhận diện TLS ghi vào Decode Report | D-2: K-03 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản khi phê duyệt; nội dung part này không đổi | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-25 | Author Agent (Claude) | Tên port `ForStoringKeys` | QD-9 | Platform Architect (Hoan) |
| 1.2 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.3 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-005 | Platform Architect (Hoan) |
| 1.4 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-004 | Platform Architect (Hoan) |
| 1.5 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-007 | Platform Architect (Hoan) |
| 1.6 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-006 | Platform Architect (Hoan) |
| 1.7 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-002 | Platform Architect (Hoan) |
| 1.8 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-009 | Platform Architect (Hoan) |
| 1.9 | 2026-12-28 | Author Agent (Claude) | Mục C.3.6 và các mục TLS: luật Decode As đi qua profile của lần chạy | ADR-PSIM-010 | Platform Architect (Hoan) |
| 1.10 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-003 | Platform Architect (Hoan) |
| 1.11 | 2026-12-28 | Author Agent (Claude) | Mục C.3.7: bản ghi của message SBI có `body_frame` và `body_sub`; phần NAS trong multipart có thêm `parent_frame` | ADR-PSIM-012 | Platform Architect (Hoan) |
| 1.12 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-008 | Platform Architect (Hoan) |
| 1.13 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013, T-1 | Platform Architect (Hoan) |
| 1.14 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013 | Platform Architect (Hoan) |
| 1.15 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-014 | Platform Architect (Hoan) |
| 1.16 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-015 | Platform Architect (Hoan) |
| 1.17 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.18 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Cổng G0 | Platform Architect (Hoan) |
| 1.19 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | K-07, K-09, K-10 | Platform Architect (Hoan) |
| 1.20 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-016, 017, 019, 020, 024, 025 | Platform Architect (Hoan) |
| 1.21 | 2026-12-30 | Author Agent (Claude) | Trạng thái và lý do của kết nối TLS; HTTP/2 mất header; Key Store ở R1 | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | Lý do của message không đọc được nằm ở `nas-notes.json` | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | Mục C.3.6: `interface` và `activity` của mỗi kết nối TLS | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Mục C.3.6: mỗi khoảng `activity` có số record và số byte | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## C.3 Giải mã bảo mật: NAS, TLS, HTTP/2 và IPsec (tiếp theo)

Part này tiếp tục chương C.3. Part trước đã xử lý NAS. Part này xử lý ba lớp bảo vệ còn lại trong Bảng C3-1: TLS trên SBI, HTTP/2 nằm bên trong TLS, và IPsec của các miền mở rộng. Hai mục cuối nêu cách hệ thống giữ key, và cách nó hành xử khi không giải mã được.

Khác với NAS, ba lớp này do chính Wireshark giải mã. Hệ thống chỉ cấp key đúng cách và kiểm kết quả. Vì vậy phần này ngắn hơn về thuật toán và dài hơn về điều kiện: trace phải có gì, key phải ở dạng nào.

### C.3.6 TLS trên SBI: key log, handshake, TLS 1.2 và TLS 1.3

Các network function của 5GC nói chuyện với nhau bằng HTTP/2. Trong mạng thật, HTTP/2 nằm trong TLS. Trong lab, nhiều bản core chạy HTTP/2 không có TLS. Mục này xử lý cả hai, theo các tình huống 5, 6 và 7 của Bảng C3-1.

**Vì sao là key log.** Quyết định AD-06 chọn key log làm cách giải mã duy nhất. Cách dùng private key của server không còn dùng được: nó chỉ hoạt động với trao đổi key kiểu RSA, còn TLS 1.3 và các bộ mã ECDHE của TLS 1.2 thì không cho phép. Key log là một file văn bản, trong đó chính network function ghi lại secret của từng kết nối. Wireshark đọc file này qua preference `tls.keylog_file`. **Đã kiểm**: preference này tồn tại trên 4.2.2.

Bảng C3-8 nêu các dòng của key log mà hệ thống cần. Cách đọc: mỗi dòng bắt đầu bằng một nhãn, theo sau là client random của kết nối và secret.

**Bảng C3-8 – Các dòng của key log theo phiên bản TLS**

| Phiên bản | Nhãn cần có | Ghi chú |
|---|---|---|
| TLS 1.2 | `CLIENT_RANDOM` | Một dòng cho mỗi kết nối |
| TLS 1.3 | `CLIENT_HANDSHAKE_TRAFFIC_SECRET`, `SERVER_HANDSHAKE_TRAFFIC_SECRET` | Để đọc phần handshake đã mã hoá |
| TLS 1.3 | `CLIENT_TRAFFIC_SECRET_0`, `SERVER_TRAFFIC_SECRET_0` | Để đọc dữ liệu ứng dụng |

Theo Bảng C3-8, để đọc HTTP/2, TLS 1.3 chỉ cần hai dòng cuối. Hai dòng của handshake mở certificate, và không bắt buộc. Thiếu hai dòng sau thì handshake đọc được nhưng HTTP/2 thì không. Stage Probe kiểm điều này trước khi giải mã.

**Điều kiện của trace.** Key log chỉ có ích khi trace thoả ba điều kiện. Bảng C3-9 nêu chúng. Cách đọc: cột "Probe kiểm bằng" là cách phát hiện sớm.

**Bảng C3-9 – Điều kiện để giải mã một kết nối TLS**

| Điều kiện | Lý do | Probe kiểm bằng |
|---|---|---|
| Trace có Client Hello của kết nối | Wireshark tìm secret theo client random | Field `tls.handshake.random` của từng `tcp.stream` |
| Trace có mọi record từ đầu kết nối | Trạng thái mã hoá phụ thuộc số thứ tự record | So thời điểm segment đầu với thời điểm handshake |
| Key log có dòng cho đúng client random | Mỗi kết nối có secret riêng | Đối chiếu danh sách client random với file key log |

Theo Bảng C3-9, kết nối SBI là điểm khó của trace thật. Hai network function thường giữ một kết nối trong nhiều giờ. Nếu việc bắt gói bắt đầu sau khi kết nối đã mở, kết nối đó không giải mã được, dù có key log. Phụ lục Z.4 hướng dẫn mở lại kết nối trước khi bắt, trong lab.

Kết quả của Probe là một bảng kết nối, về sau thành nhóm `tls` của Decode Report: với mỗi `tcp.stream`, hai đầu, tên server từ SNI, phiên bản TLS, và một trạng thái: `cleartext`, `decrypted`, `decryptable`, `no_handshake`, `no_secret` hoặc `failed`. Trạng thái không đọc được có thêm `reason`, theo Bảng E4-6. Mỗi kết nối có `interface`, và `activity` là các khoảng thời gian có dữ liệu; im lặng quá 1 giây thì bắt đầu khoảng mới. Mỗi khoảng có số record đã mã hoá và số byte của chúng. Studio hiện bảng này cho Trace Custodian trước khi chạy tiếp, để Anh biết thiếu gì.

**Kiểm kết quả.** S2 đọc trace với key log, và ghi `decrypted` khi mọi chiều có dữ liệu đều đọc được. Sau Index pass, một kết nối `decrypted` mà Message Index không có message nào thì chuyển sang `failed`, lý do `tls_verify_failed`. Hệ thống không tin rằng có key là giải mã được.

**SBI không có TLS.** Khi không có TLS, vấn đề duy nhất là Wireshark phải biết cổng nào mang HTTP/2. Nếu trace có phần đầu của kết nối, Wireshark nhận ra HTTP/2 qua chuỗi mở đầu của giao thức. Nếu không, Trace Custodian khai cổng, và hệ thống ghi luật Decode As vào profile của lần chạy, theo mục C.4.1. Probe gợi ý các cổng có khả năng: cổng có lưu lượng TCP giữa hai địa chỉ mà Topology Map coi là network function. Khi S2 thấy TLS trên một cổng mà profile đã gắn giao thức, manifest thêm luật `(none)` cho cổng đó, để Wireshark tự nhận giao thức.

**Secret nhúng trong file.** Một file PCAPNG có thể mang sẵn key log trong một khối riêng. Khi nhận một file như vậy, stage Ingest tách secret ra, chuyển vào Key Store, và lưu vào Trace Vault bản đã bỏ secret. **Đã kiểm**: editcap 4.2.2 có tham số `--discard-all-secrets` cho việc này. Lý do: trace và key phải nằm ở hai nơi, với hai quyền truy cập khác nhau. Cùng lý do đó, trace dẫn xuất không chứa secret; key log được cấp cho tshark và sharkd lúc chạy, qua một file tạm.

### C.3.7 HTTP/2: HPACK, header thiếu, multipart

Giải mã được TLS chưa có nghĩa là đọc được message. HTTP/2 có ba đặc điểm ảnh hưởng tới việc đọc. Mục này nêu từng đặc điểm và cách xử lý.

**HPACK.** HTTP/2 nén header bằng một bảng động, do hai đầu cùng xây dần từ đầu kết nối. Một header đã gửi trước đó có thể được gửi lại chỉ bằng một chỉ số. Nếu trace thiếu phần đầu kết nối, Wireshark không dựng lại được bảng, và một số header không đọc được.

Hệ quả phụ thuộc vào header nào bị thiếu. Bảng C3-10 nêu ba mức. Cách đọc: cột "Kết quả" là cách adapter ghi Message Record.

**Bảng C3-10 – Mức độ thiếu header của HTTP/2 và kết quả**

| Mức | Thiếu gì | Kết quả |
|---|---|---|
| Không thiếu | — | `decode_quality` là `full` |
| Thiếu header phụ | Ví dụ `content-type`, `user-agent` | `full` nếu body vẫn đọc được, và `partial` nếu không; có cờ `hpack_missing` |
| Thiếu `:path` hoặc `:method` | Không biết service operation | `partial`; `msg_type` là `http2.request.unknown`; body JSON vẫn hiện nếu đọc được |

Theo Bảng C3-10, một request thiếu `:path` không bị bỏ. Nó vẫn có bản ghi, vẫn hiện trong UE Timeline, và Trace Custodian có thể bind bằng tay. Điều hệ thống không làm là đoán service operation từ nội dung body; phép đoán đó sẽ là một suy luận không có căn cứ trong bằng chứng. Phần đọc được của method và path nằm trong `attrs`.

Response không có `:path`. Adapter ghép response với request qua `tcp.stream` và `http2.streamid`; mục C.5.4 mô tả. Vì vậy một response đọc được trọn vẹn vẫn là `partial` nếu request của nó thiếu `:path`. Response mà request không có trong trace mang tên `sbi.unknown` và là `partial`. Response mất `:status` vẫn được ghép với request trên cùng stream, và là `partial`.

**Message nằm trên nhiều frame.** Một message SBI gồm một frame HEADERS và không, một hoặc nhiều frame DATA. Các frame này có thể nằm trên nhiều segment TCP, xen kẽ với stream khác. Wireshark ghép body và báo frame chứa body đã ghép qua field `http2.body.reassembled.in`. **Đã kiểm**: field này tồn tại trên 4.2.2. Message key của một message SBI là frame chứa HEADERS; frame chứa body đã ghép được ghi thêm trong `body_frame`, và chỉ số con của PDU có body trong `body_sub`, để Detail pass lấy đúng cây JSON.

**Multipart.** Một số message SBI mang cả JSON và dữ liệu nhị phân, trong một body kiểu `multipart/related`. Phần nhị phân thường là một message NAS hoặc một IE của NGAP. Ví dụ: SMF nhận PDU Session Establishment Request từ AMF theo cách này. Wireshark tách các phần và giải mã phần NAS bằng dissector NAS-5GS. **Đã kiểm**: các field `mime_multipart.header.content-type` và `mime_multipart.header.content-id` tồn tại trên 4.2.2; việc giải mã phần NAS bên trong cần kiểm trên trace thật ở R0.

Phần NAS trong multipart có bản ghi riêng, với `parent_sub` trỏ tới message SBI, theo quy tắc ở mục C.4.5. Phần NAS nằm trong DATA, còn message key là của HEADERS; khi hai frame đó khác nhau, bản ghi của NAS có thêm `parent_frame`. Có một điểm lợi đáng chú ý: message NAS giữa các network function không bị mã hoá ở lớp NAS. Vì vậy, khi NAS trên N1 ở trạng thái `ciphered` nhưng SBI đọc được, người xem vẫn thấy nội dung của message session management ở bước trên N11. Popup của bước trên N1 có thể ghi chú điều này; đây là một đề xuất cho chương E.4.

**Body nén.** Header `content-encoding` cho biết body có nén hay không. Wireshark tự giải nén khi được build với thư viện tương ứng. Image pin phải có các thư viện đó; đây là một dòng trong phép tự kiểm của Hình C4-1.

### C.3.8 IKEv2 và IPsec ESP cho non-3GPP access và IMS

Hai miền mở rộng mà Anh đã đưa vào phạm vi ở Q10 dùng IPsec ngay trên đường của UE: non-3GPP access và IMS. Mục này nêu cơ chế chung; chương F.4 và F.5 nêu chi tiết theo miền.

Có hai lớp cần key. IKEv2 thiết lập tunnel, và phần lớn nội dung của nó được mã hoá sau hai message đầu. ESP mang lưu lượng bên trong tunnel; với non-3GPP access, lưu lượng đó gồm cả NAS.

Wireshark giải mã cả hai lớp khi được cấp key qua hai bảng cấu hình. **Đã kiểm**: tshark 4.2.2 nhận hai bảng tên `ikev2_decryption_table` và `esp_sa`, và có preference `esp.enable_encryption_decode`, mặc định tắt. Bảng C3-11 nêu dữ liệu cần cho mỗi lớp. Cách đọc: cột "Nguồn" là nơi Trace Custodian lấy dữ liệu.

**Bảng C3-11 – Dữ liệu key cho IKEv2 và ESP**

| Lớp | Dữ liệu cần | Nguồn |
|---|---|---|
| IKEv2 | SPI của hai đầu; key mã hoá và key toàn vẹn của hai chiều; tên thuật toán | Log của N3IWF, ePDG hoặc của UE lab |
| ESP | Địa chỉ hai đầu; SPI; thuật toán và key mã hoá; thuật toán và key toàn vẹn | Như trên; với IMS: log của P-CSCF hoặc của UE |

Theo Bảng C3-11, key của IPsec khó lấy hơn key log của TLS: không có định dạng chung, và mỗi sản phẩm ghi log theo cách riêng. Studio vì vậy nhận dữ liệu ở dạng bảng, và hệ thống đổi sang định dạng của Wireshark khi chạy.

Hai trường hợp đặc biệt:

- **ESP với mã hoá null.** Một số mạng IMS chỉ bảo vệ toàn vẹn trên Gm. Khi đó không cần key để đọc SIP. Wireshark có preference `esp.enable_null_encryption_decode_heuristic` cho trường hợp này. Extension Pack IMS bật nó theo trace, khi Trace Custodian khai rằng mạng dùng mã hoá null.
- **NAS bên trong ESP.** Với non-3GPP access, NAS đi trong tunnel IPsec, rồi lại được bảo vệ ở lớp NAS với tham số bearer bằng 2, như mục C.3.4. Muốn đọc NAS thì cần cả hai lớp key. `nas-decipher` chỉ làm việc trên byte nhìn thấy trong trace đã gộp; vì vậy việc giải mã NAS bên trong ESP cần một bước trung gian, và được thiết kế ở chương F.4.

Phần IPsec không thuộc R2. Nó được nêu ở đây để mô hình key, ở mục C.3.9, có sẵn chỗ cho hai loại key này ngay từ đầu.

### C.3.9 Quản lý key material

Key là dữ liệu nhạy cảm nhất của hệ thống, hơn cả trace: ai có key và trace thì đọc được mọi thứ. Yêu cầu QR-04 đặt các quy tắc bảo vệ. Mục này nêu cách Key Store thực thi chúng.

Bảng C3-12 liệt kê các loại key. Cách đọc: cột "Phạm vi" là thứ mà một key mở được.

**Bảng C3-12 – Các loại key trong Key Store**

| Loại | Nội dung | Phạm vi |
|---|---|---|
| `sim` | K và OPc | Mọi lần xác thực của một SIM, trong các trace được gán |
| `kasme`, `kamf` | Một key trung gian | Một ngữ cảnh bảo mật của một UE |
| `knas` | KNASenc, và KNASint nếu có | Một ngữ cảnh bảo mật của một UE |
| `tls_keylog` | File key log | Các kết nối TLS của một trace |
| `ikev2`, `esp` | Một dòng của Bảng C3-11 | Một tunnel |

Theo Bảng C3-12, loại `sim` có phạm vi rộng nhất và sống lâu nhất. Nó chỉ nên dùng cho SIM lab. Studio hiện cảnh báo khi một key loại `sim` được gán cho một trace có `trace_class` là `real`.

Sáu quy tắc của Key Store:

1. **Mã hoá khi lưu.** Mỗi key nằm trong một file riêng, `/data/keys/<key_id>.enc`, được mã hoá bằng một thuật toán có xác thực. Key chủ nằm ngoài thư mục dữ liệu và được cấp cho container lúc khởi động. Chương G.1 nêu cách giữ key chủ.
2. **Chỉ ghi, không đọc lại.** API nhận key mới và trả về `key_id`. Không endpoint nào trả lại giá trị key. Studio chỉ hiện loại, phạm vi, người nhập và ngày nhập.
3. **Chỉ worker dùng.** Chỉ context Decoding gọi port `ForStoringKeys` để lấy giá trị. Container `api` không có key chủ.
4. **Không nằm trong đầu ra.** Decode Manifest và Decode Report chỉ ghi `key_id`. Evidence Pack, log, báo cáo của `nas-decipher` và câu trả lời của MCP server không bao giờ chứa giá trị key. Một kiểm thử tự động quét các đầu ra này để tìm giá trị của key thử.
5. **Cấp cho tiến trình con qua kênh hẹp.** Key log và bảng key của IPsec được ghi vào một thư mục tạm trong bộ nhớ, chỉ user của worker đọc được, và bị xoá khi tiến trình con kết thúc. Key NAS được truyền cho `nas-decipher` qua một file descriptor.
6. **Sống cùng trace.** Khi trace chuyển sang trạng thái `purged`, ở Hình C1-2, các key chỉ gán cho trace đó bị xoá theo. Key loại `sim` có thời hạn riêng, do Trace Custodian đặt.

Ở R1, Key Store chỉ nhận key log của trace `lab`. File là `/data/keys/<key_id>.key`, quyền 0600, chưa mã hoá, và audit event chỉ ghi lúc nhập. Quy tắc 1 và event lúc dùng có hiệu lực từ R2, theo ADR-PSIM-035.

Hình C3-4 vẽ đường đi của một key, từ lúc nhập tới lúc dùng. Cách đọc: thời gian đi từ trên xuống; chú ý rằng giá trị key chỉ đi theo một chiều.

**Hình C3-4 – Đường đi của một key**

```mermaid
sequenceDiagram
  participant TC as Trace Custodian
  participant API as API
  participant KS as Key Store
  participant W as Worker
  participant T as tshark, sharkd hoặc nas-decipher
  TC->>API: nhập key, loại và phạm vi
  API->>KS: mã hoá và ghi
  KS-->>API: key_id
  API-->>TC: key_id, không có giá trị
  Note over API,KS: ghi audit event: ai nhập, loại gì, cho trace nào
  W->>KS: lấy giá trị theo key_id
  KS-->>W: giá trị key
  Note over W,KS: ghi audit event: job nào dùng key nào
  W->>T: cấp key qua file tạm hoặc file descriptor
  T-->>W: kết quả giải mã, không có key
  W->>W: xoá file tạm
```

Theo Hình C3-4, có hai audit event cho mỗi key: lúc nhập và mỗi lần dùng. Nhờ vậy, với một Evidence Pack bất kỳ, Admin trả lời được câu hỏi: pack này được tạo bằng key nào, do ai nhập.

Một điểm về licence: `nas-decipher` là tiến trình duy nhất nhận key NAS, và nó là mã GPL chạy tách biệt, theo Hình B6-2. Ranh giới tiến trình vì vậy phục vụ cả hai mục đích: tuân thủ licence và thu hẹp nơi key xuất hiện.

### C.3.10 Khi không giải mã được: trạng thái CIPHERED

Anh đã duyệt X-2: một bước có gói tin nhưng không đọc được thì hiện trạng thái CIPHERED, khác với NO_PACKET. Mục này nêu chính xác khi nào trạng thái đó xuất hiện, và người xem thấy gì.

Sự khác nhau có ý nghĩa thực tế. NO_PACKET nói rằng trace không có gói cho bước này: có thể giao diện không được bắt, hoặc message không được gửi. CIPHERED nói rằng gói có đó, đúng chỗ, đúng lúc, nhưng nội dung bị khoá. Với người phân tích sự cố, câu thứ hai loại trừ được giả thuyết "message không được gửi".

Bảng C3-13 nêu những gì vẫn biết được về một message không giải mã được. Cách đọc: đây là dữ liệu của popup ở trạng thái CIPHERED.

**Bảng C3-13 – Thông tin còn lại của một message không giải mã được**

| Loại | Vẫn biết | Không biết |
|---|---|---|
| NAS trong S1AP hoặc NGAP | Message bên ngoài và mọi IE của nó; chiều; thời điểm; độ dài; loại security header; sequence number | Loại message NAS và mọi IE của NAS |
| NAS message container | Message bên ngoài và các IE rõ của nó | Message đầy đủ |
| SBI trong TLS | Hai đầu của kết nối; tên server; thời điểm và kích thước của từng record | Stream, method, path, body |
| Lưu lượng trong ESP | Hai đầu; SPI; thời điểm; kích thước | Giao thức và nội dung bên trong |

Theo Bảng C3-13, mức thông tin còn lại rất khác nhau. Với NAS, vẫn biết chính xác có một message, ở đâu và khi nào. Với SBI trong TLS, không biết ranh giới của từng message. Sự khác nhau này dẫn tới hai cách gán.

S3 ghi lý do của từng message vào `nas-notes.json`. S4 và S8 đọc file này.

**Gán theo vị trí, cho NAS.** Một message NAS `ciphered` có bản ghi riêng trong Message Index, với `msg_type` là `nas.ciphered`. Binder gán nó cho một bước của scenario theo vị trí, như đã nêu dưới Bảng B5-4: đúng giao diện, đúng chiều, nằm giữa hai bước đã khớp chắc chắn. Binding có `method` là `positional`. Reviewer phải xác nhận từng binding loại này.

**Gán theo khoảng thời gian, cho SBI.** Với TLS không giải mã được, hệ thống không tạo bản ghi cho từng message, vì không biết ranh giới. Thay vào đó, mỗi kết nối có một bản ghi tóm tắt cho mỗi khoảng hoạt động. Một bước trên SBI nhận trạng thái CIPHERED khi có lưu lượng TLS giữa đúng hai network function của bước đó, trong khoảng thời gian của Procedure Instance. Binding loại này có `method` là `window`, và popup ghi rõ rằng không thể chỉ ra record nào là message của bước.

Hình C3-5 vẽ quy tắc chọn giữa các trạng thái cho một bước. Cách đọc: hình này chi tiết hoá hai dòng đầu của Bảng B5-4.

**Hình C3-5 – Chọn giữa NO_PACKET, CIPHERED và BOUND cho một bước**

```mermaid
flowchart TD
  A["Một bước của scenario"]
  B{"Có message đọc được khớp với bước?"}
  C{"Bước là NAS, và có message NAS ciphered đúng vị trí?"}
  D{"Bước là SBI, và có lưu lượng TLS không giải mã được<br/>giữa hai node trong khoảng thời gian của instance?"}
  X["BOUND hoặc BOUND_MULTI"]
  Y["CIPHERED, method positional"]
  Z["CIPHERED, method window"]
  N["NO_PACKET"]
  A --> B
  B -->|"Có"| X
  B -->|"Không"| C
  C -->|"Có"| Y
  C -->|"Không"| D
  D -->|"Có"| Z
  D -->|"Không"| N
```

Theo Hình C3-5, message đọc được luôn được ưu tiên. Một bước chỉ rơi vào CIPHERED khi không có message đọc được nào khớp.

Popup ở trạng thái CIPHERED có ba phần. Tab Decoded hiện phần đọc được ở Bảng C3-13, kèm một dòng nói rõ lý do: thiếu key, thiếu handshake, hoặc kiểm tra sau giải mã không đạt. Tab Hex hiện byte gốc. Tab Spec vẫn hoạt động đầy đủ, vì nó đến từ Message Spec Catalog chứ không đến từ trace; người xem vẫn học được cấu trúc của message mà bước này mong đợi. Mục E.4.6 mô tả giao diện.

Có một giới hạn cần nói thẳng. Khi một phần lớn của trace ở trạng thái `ciphered`, stage Detect có ít dữ liệu hơn để nhận ra procedure, và điểm tin cậy của Procedure Instance giảm. Mục C.7.5 nêu cách tính điểm tin cậy; mục C.11.6 nêu giới hạn tương ứng của deviation engine.

Tóm lại, chương C.3 đặt ba nguyên tắc cho việc giải mã bảo mật. Mọi kết quả giải mã phải có căn cứ và được kiểm. Key được giữ tách khỏi trace và không bao giờ đi vào đầu ra. Message không đọc được vẫn là bằng chứng, và được hiện đúng như vậy. Chương C.5 tiếp theo mô tả Message Index, nơi kết quả của Index pass trở thành các bản ghi có cấu trúc.
