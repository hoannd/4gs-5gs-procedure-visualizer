# Giải pháp kiến trúc chi tiết — Tóm tắt điều hành

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Tóm tắt điều hành |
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
| Part | 1 of 50 |
| Sections In This Part | §A.1.1 đến §A.1.5 |
| Depends On | Tất cả part khác |
| Creation Order | 50 of 50 |

## Revision History

Bảng dưới đây là bản ghi của cả bộ tài liệu SAD-PSIM-001, vì part này đọc đầu tiên. Các part khác chỉ giữ dòng của riêng mình.

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của cả bộ: file band-0 và 50 part, viết theo Creation Order | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | **Bản vá của cả bộ, theo REV-PSIM-001.** AD-19 đến AD-22 cho năm lỗi K-01 đến K-05: định danh duy nhất toàn cục, mỗi lần chạy một thư mục, `manifest_id` chỉ băm đầu vào, `trace_id` băm dãy gói tin, mười ba lược đồ (B01, B05, C01 đến C08, C10, C11, D01, D02, D06, E07, Z02, Z03). Wireshark ghim ở 4.6.11 (B06, C04, C05, Z01, Z05). Một admin duyệt (B02, B07, C08, D06, E05, G01, G02, G05). Thêm hạng mục N6 và E20; tổng 100,6 tháng công (G02, G03, G04). Riêng part này: thêm Bảng A1-5; sửa Bảng A1-2, Bảng A1-3 | D-2, D-4, D-5, D-6, D-7 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | **Phê duyệt lần đầu của cả bộ.** Nội dung thiết kế không đổi so với bản 0.2. Chỉ các câu nói về trạng thái duyệt được sửa, ở A01, A02, G05 và file band-0 | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-25 | Author Agent (Claude) | **Bản vá theo quy ước đặt tên.** Tên mười ba port và use case (B04, B06, B07, C01, C03b, C04, C05), `test/` thay `tests/` (B04), Python 3.14 (A01, B06). Thiết kế không đổi | QD-3, QD-4, QD-9; PLAN-PSIM-001 | Platform Architect (Hoan) |
| 1.2 | 2026-12-25 | Author Agent (Claude) | **Bản vá theo ADR-PSIM-001.** Port dùng chung ở `psim_core/ports/` (B04), nơi lưu message detail và ba điểm của lược đồ database (B05), psycopg và cách cài bảng của Procrastinate (B06), khoá theo trace (C01) | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.3 | 2026-12-28 | Author Agent (Claude) | **Bản vá theo ADR-PSIM-005.** Port đọc file nội dung (B04); luật kiểm và build của DSL (D01); Spec Entry viết tay trong R0 (D05); lệnh xem thử (D06); step đóng, hai định nghĩa và hai lược đồ thêm (Z02) | ADR-PSIM-005 | Platform Architect (Hoan) |
| 1.4 | 2026-12-28 | Author Agent (Claude) | **Bản vá theo ADR-PSIM-004.** Lớp `psim_core.pipeline` và dấu hiệu stage đã xong (B04); `decipher-report.json` (B05, C01, Z02); nội dung của `run.json` và đầu vào của `psim decipher` (C01); hai biến môi trường (G02) | ADR-PSIM-004 | Platform Architect (Hoan) |
| 1.5 | 2026-12-28 | Author Agent (Claude) | **Bản vá theo ADR-PSIM-007.** Hai port cho S1 và S2 (B04); nơi lưu báo cáo của S1 và S2, và `probe.yaml` trong `adapter_rev` (B05); khoá cache của S1 và S2, S3 đọc báo cáo Probe, bước kiểm 4 chuyển sang S2 (C01); hợp đồng của `probe.yaml` (Z02) | ADR-PSIM-007 | Platform Architect (Hoan) |
| 1.6 | 2026-12-28 | Author Agent (Claude) | **Bản vá theo ADR-PSIM-006.** TypeScript ở dòng 6.0.x (B06); lược đồ của `current.json` (B07, Z02); file cấu hình `config.json` của ứng dụng web (E01) | ADR-PSIM-006 | Platform Architect (Hoan) |
| 1.7 | 2026-12-28 | Author Agent (Claude) | **Bản vá theo ADR-PSIM-002.** Bật `nas-5gs.null_decipher` kèm một luật cho adapter và Detail pass (A04, C01, C03a, C04); giá trị của `gtp.dissect_tpdu_as` và số đo của `-2` (C04); 325 tên field và hai tên hiển thị (Z01); ba mã băm của ví dụ được tính lại (B05, C01, C05, C11, E07, Z02) | ADR-PSIM-002 | Platform Architect (Hoan) |
| 1.8 | 2026-12-28 | Author Agent (Claude) | **Bản vá theo ADR-PSIM-009.** Port `ForStoringUploads` và cách xử lý worker dừng giữa chừng (B04); thư mục chờ và bảng `job_outcome` (B05); Caddy (B04, B06); các endpoint tải trace và `GET /ready` (B07); image `psim-proxy`, bước `migrate` và các tham số mới (G02) | ADR-PSIM-009 | Platform Architect (Hoan) |
| 1.9 | 2026-12-28 | Author Agent (Claude) | **Bản vá theo ADR-PSIM-010.** `dissection.yaml` trong `adapter_rev` (B05); `psim decipher` tự lập khối `inputs` (C01); luật Decode As đi qua profile (C03b, C04); cách đếm PDU, HTTP/2 và NGAP trong SBI (C04, Z01); hợp đồng của `dissection.yaml` (Z02) | ADR-PSIM-010 | Platform Architect (Hoan) |
| 1.10 | 2026-12-28 | Author Agent (Claude) | **Bản vá theo ADR-PSIM-003.** Licence của `nas-decipher` là GPL-2.0-only; bản build của CryptoMobile không gồm `pycomp128` (B06) | ADR-PSIM-003 | Platform Architect (Hoan) |
| 1.11 | 2026-12-28 | Author Agent (Claude) | **Bản vá theo ADR-PSIM-012.** `parent_frame` và `body_sub` của Message Record (C03b, C05, C08, E04, Z02); một bản ghi cho một message SBI, hai đầu của NAS trong SBI, giao diện `SBI` (C05); các trường mới của file adapter, bỏ `json_paths` (C05, Z02); cờ `malformed` và tự kiểm của worker (C04); mức 1 và mức 2 của hồi quy (G03); tên chuẩn mới (Z03) | ADR-PSIM-012 | Platform Architect (Hoan) |
| 1.12 | 2026-12-28 | Author Agent (Claude) | **Bản vá theo ADR-PSIM-008.** Các điểm được chốt khi viết renderer cơ bản (E03, D01, D06, G03, G04) | ADR-PSIM-008 | Platform Architect (Hoan) |
| 1.13 | 2026-12-28 | Author Agent (Claude) | **Bản vá theo điểm T-1 của ADR-PSIM-013.** Thứ tự của 5g/3a theo TS 23.502, clause 4.2.6 (D04a, D04c) | ADR-PSIM-013, T-1 | Platform Architect (Hoan) |
| 1.14 | 2026-12-28 | Author Agent (Claude) | **Bản vá theo điểm T-2 đến T-6 của ADR-PSIM-013.** Đầu khoá của RRC (B05, D05); `attrs.ie_type` (D05, Z02); nghĩa của `verified_by` (D06); `multi` cho mỗi phiên PDU (D04a); giao diện `Uu` (C05) | ADR-PSIM-013 | Platform Architect (Hoan) |
| 1.15 | 2026-12-28 | Author Agent (Claude) | **Bản vá theo ADR-PSIM-014.** Từ Message Index tới Evidence Pack cho một UE: hai port mới (B04); `alternatives` của binding (B05); ngoại lệ có hạn cho pack của trace lab (B07, C09, G01); phạm vi của S5, S6, S7 và S9 ở R0 (C06, C07, C08) | ADR-PSIM-014 | Platform Architect (Hoan) |
| 1.16 | 2026-12-29 | Author Agent (Claude) | **Bản vá theo ADR-PSIM-015.** Popup ba tab: tham số `tab` và `ie` (B07); lúc popup mở và cách giữ tiêu điểm (E01); phím Enter và Escape (E03); dấu ngôi sao, cách mở cây, dạng văn bản của JSON, cách tìm node từ byte, mốc thời gian (E04); phạm vi của P5 (G04) | ADR-PSIM-015 | Platform Architect (Hoan) |
| 1.17 | 2026-12-29 | Author Agent (Claude) | **Bản vá theo mục 4 của ADR-PSIM-001.** Binding ở trạng thái NO_PACKET hoặc CIPHERED phải có `reason` đọc được (Z02) | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.18 | 2026-12-29 | Author Agent (Claude) | **Bản ghi các quyết định của cổng G0.** Đóng PD-04, PD-06, PD-12 và phần R1 của PD-11 (G05); giữ Wireshark 4.6.11 cho R1 (B06, G02, Z01); trạng thái của cổng (G04) | Cổng G0 | Platform Architect (Hoan) |
| 1.19 | 2026-12-29 | Author Agent (Claude) | **Bản vá ba phát hiện K-07, K-09 và K-10 của REV-PSIM-001.** Story có chặng nối và luật kiểm (D02, D06, E01); FR-20 theo khả năng của lab (A04, Z04); lỗi nhỏ (E04, E07) | K-07, K-09, K-10 | Platform Architect (Hoan) |
| 1.20 | 2026-12-30 | Author Agent (Claude) | **Bản vá gom chung của đợt 1 giai đoạn R1.** Image `psim-keycloak`, SBOM và thủ tục nâng cấp (B06, G01, G02); vai và quyền theo trace (B04, G01); cách tính độ chính xác (G03); phím tắt, zoom và lúc tải popup (E01, E03); lệch đồng hồ và mảnh IP (B04, B05, B07, C01, C03a); NAS dùng thuật toán null (B04, C01, C03a, Z01, Z03) | ADR-PSIM-016, 017, 019, 020, 024, 025 | Platform Architect (Hoan) |
| 1.21 | 2026-12-30 | Author Agent (Claude) | **Bản vá gom hai mươi ADR của đợt 2 và đợt 3 giai đoạn R1.** Audit log, đăng nhập và quyền xem (B04, B05, B06, B07, E01, G01, G02, G05); bộ sinh Spec Entry và file ghi đè (B04, B06, D05, Z02); key log TLS và HTTP/2 (C03b, C04, E04, G02); đọc trace theo nhiều phần, file tạm và bộ nhớ (B05, C01, C04, G02); bản nháp Topology Map (B05, C01, E05); NAS sau idle (C03a, C04); adapter, tên SBI và message của di động (C05, Z01, Z02, Z03); identity graph và luật tương quan (C06, Z02); signature ghép và nội dung ba biến thể (C07, D03a, D04b, E03, G03, Z02, Z03) | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | **Bản vá gom tám ADR đã duyệt sau bản 1.21.** Điểm tin cậy và cách so khớp (C07, G03, Z02, Z03); tương quan khi đổi MME và AMF (C06, G03, Z01, Z02); kiểu đầu vào và xếp hạng instance (C01, C07); S2 và S3 đọc trace lớn (C01, C03a, C04, G02); bản trùng, bản gửi lại và cờ của Message Record (C05, Z01, Z02, Z03); lý do của NAS còn mã hoá (B05, C01, C03a, C03b, C05, E04, Z02); định danh giả và key (B05, C09, G02, Z01) | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | **Bản vá gom mười một ADR đã duyệt sau bản 1.22.** Hai lớp của bộ lọc riêng tư, dịch thời gian và log (B07, C09, G01); gán bước mã hoá và mâu thuẫn về vai (C03b, C08, E04, Z02); job và API của S2 đến S6 (B05, B07, C01, C09, E05); nhiều pack, gỡ pack và kích hoạt nội dung (B05, B07, C08, G02); tải trace và Topology Map trong Studio (B05, B06, B07, C01, E05); quy trình duyệt và một tài khoản Reviewer (B05, B07, C08, E05, G01); gói mang đi (B07, C09, D05, E01, E04, G02); xoá trace (B05, C01, G01) | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | **Mức phân loại của bộ tài liệu.** Classification của cả 51 file đổi từ Internal thành Public, vì repo ở chế độ public theo chủ ý của Owner. Thiết kế không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | **Bản vá gom bảy ADR đã duyệt sau bản 1.23.** Gán binding, duyệt và xuất bản qua API và Studio (B04, B07, C07, E05); sao lưu, phục hồi và cảnh báo (E05, G01, G02); nội dung của case 1 và case 2 (D03a, D04a, Z02, Z03); gập, tìm và lọc trên diagram (D01, E03, Z02); licence Apache-2.0 (B06). Ngoài các ADR: câu về hai chế độ của pack ở mục C.9.3 (C09) | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | **Bản vá gom mười bốn ADR đã duyệt sau bản 1.25.** Nội dung của case 5 đến 10, và họ `5g/registration-update` (C07, C08, D01, D03a, D03b, D04b, D04c, D06, Z02, Z03); tài khoản, giới hạn và gửi lại an toàn của API (B07, G01, G02); bộ chọn pack, màn hình so sánh, bước có nhiều message, xuất và in (B07, D06, E01, E03, E04); ghép IE của spec và giá trị ở tab Spec (D05, E04, Z02); khối byte gốc, mảnh của message và văn bản JSON (C03a, C04, C09, E04, Z02); câu lý do của No packet và Ciphered (E04); bố cục bản đồ Home (D02, G05) | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | **Bản vá theo ADR-PSIM-086.** Nội dung của case 11, và message mở đầu của họ `4g/attach` (C07, D03b, D04c, Z03) | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | **Bản vá gom năm ADR.** Story và hai bản đồ của màn hình Home (D02, D06, E01, Z02); tóm tắt của kết nối TLS không đọc được, và vùng mã hoá của NAS 4G (C03b, C04, C09, E04, Z02); phiên bản Wireshark trong pack (Z02); điều kiện mới của 5g/1d (C07, Z03) | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | **Bản vá gom ba ADR đã duyệt sau bản 1.28.** Hoạt cảnh của story và bảng của case ở màn hình Home (D02, E01, Z02); luật của phép bind thử (G03); gán response theo request của nó (C08) | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | **Bản vá gom hai ADR đã duyệt sau bản 1.29.** Cài, sửa và nâng cấp máy chủ bằng một lệnh (G02); trình duyệt đích và phép kiểm tiếp cận (B06, G03, G05); tên của bước, bề rộng cột theo tên trạng thái, và bảng dài ở tab Spec (E01, E03, E04). Mục A.1.4: số quyết định còn chờ | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## A.1 Tóm tắt điều hành

Chương này tóm tắt cả bộ tài liệu SAD-PSIM-001 trong vài trang. Nó được viết sau cùng, khi 49 part kia đã có, nên mọi con số ở đây được lấy từ chính các part đó. Người chỉ đọc một chương thì đọc chương này; người sắp đọc cả bộ thì dùng mục A.1.5 để chọn đường đọc.

Về trạng thái: **Anh đã duyệt toàn bộ nội dung của bộ tài liệu ngày 2026-12-25**, nên bản 1.0 ở trạng thái Approved. Bản 1.1 chỉ đổi tên và phiên bản theo NC-PSIM-001, không đổi thiết kế; Anh đã duyệt bản này cùng ngày. Bản 1.2 đưa tám điểm của ADR-PSIM-001, mà Anh đã duyệt ngày 2026-12-25, vào bốn part B04, B05, B06 và C01. Bản 1.3 đưa mười điểm của ADR-PSIM-005, mà Anh đã duyệt ngày 2026-12-28, vào năm part B04, D01, D05, D06 và Z02. Bản 1.4 đưa sáu điểm của ADR-PSIM-004, mà Anh đã duyệt cùng ngày, vào năm part B04, B05, C01, G02 và Z02. Bản 1.5 đưa tám điểm của ADR-PSIM-007, mà Anh đã duyệt cùng ngày, vào bốn part B04, B05, C01 và Z02. Bản 1.6 đưa sáu điểm của ADR-PSIM-006, mà Anh đã duyệt cùng ngày, vào bốn part B06, B07, E01 và Z02. Bản 1.7 đưa các đề xuất của ADR-PSIM-002, mà Anh đã duyệt cùng ngày, vào năm part A04, C01, C03a, C04 và Z01; sáu part khác chỉ đổi theo: một dòng thuật ngữ ở A02 và mã băm của ví dụ. Bản 1.8 đưa mười điểm của ADR-PSIM-009, mà Anh đã duyệt cùng ngày, vào năm part B04, B05, B06, B07 và G02. Bản 1.9 đưa tám điểm của ADR-PSIM-010, mà Anh đã duyệt cùng ngày, vào sáu part B05, C01, C03b, C04, Z01 và Z02. Bản 1.10 đưa quyết định của ADR-PSIM-003 về licence, mà Anh đã duyệt cùng ngày, vào part B06. Bản 1.11 đưa chín điểm của ADR-PSIM-012, mà Anh đã duyệt cùng ngày, vào tám part C03b, C04, C05, C08, E04, G03, Z02 và Z03. Bản 1.12 đưa tám điểm của ADR-PSIM-008, mà Anh đã duyệt cùng ngày, vào năm part D01, D06, E03, G03 và G04. Bản 1.13 đưa điểm T-1 của ADR-PSIM-013, mà Anh đã duyệt cùng ngày, vào hai part D04a và D04c. Bản 1.14 đưa năm điểm còn lại của ADR này, mà Anh cũng đã duyệt cùng ngày, vào sáu part B05, C05, D04a, D05, D06 và Z02. Bản 1.15 đưa tám điểm của ADR-PSIM-014, mà Anh đã duyệt cùng ngày, vào tám part B04, B05, B07, C06, C07, C08, C09 và G01. Bản 1.16 đưa tám điểm của ADR-PSIM-015, mà Anh đã duyệt ngày 2026-12-29, vào năm part B07, E01, E03, E04 và G04. Bản 1.17 đưa luật cấm `reason` rỗng của binding, theo mục 4 của ADR-PSIM-001 mà Anh đã quyết cùng ngày, vào part Z02. Bản 1.18 ghi các quyết định của cổng G0, mà Anh đã đóng cùng ngày, vào năm part B06, G02, G04, G05 và Z01. Bản 1.19 vá ba phát hiện K-07, K-09 và K-10 của REV-PSIM-001 vào tám part A04, D02, D06, E01, E04, E07, Z04 và khung quản trị; Anh duyệt bản này khi merge, theo PF-6. Bản 1.20 đưa sáu ADR của đợt 1 giai đoạn R1, là ADR-PSIM-016, 017, 019, 020, 024 và 025, mà Anh đã duyệt ngày 2026-12-29, vào mười ba part B04, B05, B06, B07, C01, C03a, E01, E03, G01, G02, G03, Z01 và Z03; lời văn của bản đó được duyệt khi merge, theo PF-6. Bản 1.21 đưa hai mươi ADR của đợt 2 và đợt 3, từ ADR-PSIM-026 đến ADR-PSIM-045, mà Anh đã duyệt ngày 2026-12-29 và 2026-12-30, vào hai mươi lăm part; dòng 1.21 ở bảng Revision History nêu tên từng part. Lời văn của bản đó được duyệt khi merge, ngày 2026-12-30. Bản 1.22 đưa tám ADR, là ADR-PSIM-046 đến 049 và 051 đến 054, mà Anh đã duyệt ngày 2026-12-30, vào mười lăm part; dòng 1.22 ở bảng Revision History nêu tên từng part. Lời văn của bản đó được duyệt khi merge, ngày 2026-12-30. Bản 1.23 đưa mười một ADR, từ ADR-PSIM-055 đến ADR-PSIM-065, mà Anh đã duyệt ngày 2026-12-30 và 2026-12-31, vào mười bốn part; dòng 1.23 ở bảng Revision History nêu tên từng part. Lời văn của bản đó được duyệt khi merge, ngày 2026-12-31. Bản 1.24 chỉ đổi Classification thành Public, không đổi thiết kế; Anh đã duyệt bản đó ngày 2026-12-31, khi merge. Bản 1.25 đưa bảy ADR, là ADR-PSIM-066 đến 069 và 071 đến 073, mà Anh đã duyệt ngày 2026-12-31, vào mười ba part, và sửa một câu ở part C09; dòng 1.25 ở bảng Revision History nêu tên từng part. Lời văn của bản đó được duyệt khi merge, ngày 2026-12-31. Bản 1.26 đưa mười bốn ADR, là ADR-PSIM-074 đến 085, 087 và 088, mà Anh đã duyệt ngày 2026-12-31, vào hai mươi hai part; dòng 1.26 ở bảng Revision History nêu tên từng part. Lời văn của bản đó được duyệt khi merge, ngày 2026-12-31. Bản 1.27 đưa tám điểm của ADR-PSIM-086, mà Anh đã duyệt cùng ngày, vào bốn part C07, D03b, D04c và Z03. Lời văn của bản đó được duyệt khi merge, cùng ngày. Bản 1.28 đưa ADR-PSIM-089 đến 091, điểm VC-5 của ADR-PSIM-085 và bốn điểm CR-7 đến CR-10 của ADR-PSIM-087, mà Anh đã duyệt cùng ngày, vào mười part; dòng 1.28 ở bảng Revision History nêu tên từng part. Lời văn của bản đó được duyệt khi merge, ngày 2027-01-01. Bản 1.29 đưa ADR-PSIM-092 đến 094, mà Anh đã duyệt ngày 2027-01-01, vào năm part C08, D02, E01, G03 và Z02. Lời văn của bản đó được duyệt khi merge, cùng ngày. Bản 1.30 đưa ADR-PSIM-095, mà Anh đã duyệt ngày 2027-01-01, và ADR-PSIM-096, mà Anh đã duyệt ngày 2027-01-01 và 2027-01-02, vào bảy part B06, E01, E03, E04, G02, G03 và G05. Lời văn của bản này được duyệt khi merge, theo PF-6. Trước đó Anh đã chốt mười hai câu trả lời Q1 đến Q12, mười điểm X-1 đến X-10, mục lục, kế hoạch 50 part, và bảy quyết định D-1 đến D-7 của báo cáo review REV-PSIM-001. Lần duyệt này không đóng ba danh sách của chương G.5: điểm mở OP, quyết định PD và đầu vào OW. Mục A.2.4 nêu cách đọc nhãn **Đề xuất — chờ duyệt** còn lại trong thân tài liệu.

**Bản 0.2 đổi gì.** Bản này vá năm lỗi mà báo cáo review tìm thấy trong hợp đồng dữ liệu, theo quyết định D-2. Nó không đổi kiến trúc, phạm vi hay mục lục. Bảng A1-5 tóm tắt. Cách đọc: cột "Lỗi" dùng mã của báo cáo review; cột cuối là nơi đọc chi tiết.

**Bảng A1-5 – Các thay đổi của bản 0.2**

| Lỗi | Bản 0.1 | Bản 0.2 | Đọc ở |
|---|---|---|---|
| K-01 | Mã của instance và của UE chỉ duy nhất trong một Decode Manifest | Mã chứa mã của lần chạy, nên duy nhất trong cả hệ thống | AD-21, B.5.2 |
| K-02 | Chạy lại Detect ghi đè kết quả cũ | Mỗi lần chạy là một thư mục riêng; lần cũ còn nguyên | AD-21, B.5.4 |
| K-03 | Decode Manifest chứa cả kết quả và mã băm của chính nó | Manifest chỉ chứa đầu vào; kết quả nằm ở `decode-report.json` | AD-20, C.1.4 |
| K-04 | `trace_id` đổi theo máy đã gộp trace | `trace_id` là hash của dãy gói tin | AD-19, C.2.2 |
| K-05 | Signature, adapter, luật liên kết, topology, lifeline và các file YAML khác chưa có lược đồ; `start` có hai cách viết | Mười ba lược đồ; một cú pháp cho mọi signature | AD-22, Phụ lục Z.2 |

Theo Bảng A1-5, cả năm lỗi nằm ở định danh và lược đồ, tức là phần mà mọi mã nguồn sẽ dựa vào. Vì vậy chúng được vá trước khi dòng mã đầu tiên được viết. Bốn quyết định khác của Anh cũng được đưa vào: ghim Wireshark 4.6.11, một admin duyệt, sao lưu tối thiểu ở R1, và work package của R1 viết vào cuối R0. Năm điểm K-06 đến K-10 của báo cáo không được vá ở bản 0.2; mục 5 của file khung quản trị giữ danh sách đó. K-07, K-09 và K-10 đã được vá ở bản 1.19.

### A.1.1 Bài toán và giải pháp trong một trang

Mục này nêu sản phẩm là gì, và ý tưởng trung tâm của kiến trúc.

**Bài toán.** PSIM là một ứng dụng web kể lại một ngày của một UE qua mười một case, từ lúc bật máy tới lúc sang thành phố khác, cho cả 4G EPS và 5GS. Mỗi case có các biến thể; tổng cộng 53 biến thể, vẽ thành 80 màn hình sequence diagram. Khi người xem bấm vào một message trên diagram, một popup hiện gói tin thật của message đó, lấy từ trace: cây IE đã giải mã, byte ở dạng hex, và cấu trúc theo spec. Sản phẩm là công cụ phát lại và giải thích, không phải bộ giả lập giao thức.

**Ý tưởng trung tâm.** Diagram và gói tin đến từ hai nguồn khác nhau, và kiến trúc giữ chúng tách nhau. Diagram là nội dung do người biên soạn, theo spec; nó đúng và đầy đủ ngay cả khi chưa có trace nào. Gói tin là bằng chứng lấy từ trace; nó được nối vào từng bước của diagram bằng một phép gán gọi là Binding. Một bước có đúng một trong bốn trạng thái: có một gói, có nhiều gói, không có gói, hoặc có gói nhưng bị mã hoá. Người xem luôn biết mình đang nhìn nội dung biên soạn hay bằng chứng.

Hình A1-1 vẽ ý tưởng đó. Cách đọc: hai dòng dữ liệu đi từ trái sang phải và gặp nhau ở Binding; phía dưới là hai bề mặt phụ.

**Hình A1-1 – Hai dòng dữ liệu và ba mặt phẳng của PSIM**

```mermaid
flowchart LR
  subgraph CP["Content plane: do người soạn"]
    SPEC["Spec của 3GPP"]
    SCN["Scenario Pack<br/>53 biến thể, 80 màn hình"]
    CAT["Message Spec Catalog"]
    SPEC --> SCN
    SPEC --> CAT
  end
  subgraph EP["Evidence plane: từ trace"]
    TR["Trace và key"]
    PIPE["Pipeline chín stage<br/>giải mã, tương quan UE, phát hiện procedure"]
    TR --> PIPE
  end
  BND["Binding<br/>bốn trạng thái, có người duyệt"]
  PACK["Evidence Pack<br/>bất biến, mặc định pseudonymized"]
  subgraph PP["Presentation plane"]
    HOME["Home: bản đồ và story"]
    DIA["Màn hình Scenario"]
    POP["Popup: Decoded, Hex, Spec"]
    HOME --> DIA
    DIA --> POP
  end
  STU["Studio: nhận trace, duyệt, xuất bản"]
  MCP["psim mcp: cho AI client"]
  SCN --> BND
  PIPE --> BND
  BND --> PACK
  SCN --> DIA
  PACK --> POP
  CAT --> POP
  STU --> PIPE
  STU --> BND
  PACK --> MCP
```

Theo Hình A1-1, hệ thống có ba mặt phẳng. Content plane giữ nội dung biên soạn, sống trong Git. Evidence plane biến một trace thành các Evidence Pack qua chín stage, từ nhận file tới xuất bản. Presentation plane hiện cả hai cho người xem, từ file tĩnh. Hai bề mặt còn lại phục vụ số ít: Studio cho người đưa trace vào và duyệt; và một MCP server cho AI client.

Bốn tính chất mà thiết kế bảo đảm, và là lý do của phần lớn các quyết định:

- **Trung thực về bằng chứng.** Bước không có gói hiện "No packet" kèm lý do; bước bị mã hoá hiện "Ciphered". Không gói nào được dựng lên để lấp chỗ trống.
- **Tái lập.** Cùng trace và cùng cấu hình giải mã cho ra Evidence Pack giống nhau từng byte. Bản Wireshark được pin, và mọi đầu vào của việc giải mã được ghi trong một Decode Manifest.
- **Riêng tư theo mặc định.** Trace đầu vào không ẩn danh, theo Q8. Thứ được xuất bản thì đã thay định danh thuê bao bằng bí danh, theo X-1, qua một bộ lọc đặt ở mọi lối ra và dừng khi nghi ngờ.
- **Máy đề xuất, người duyệt.** Tương quan, phát hiện và gán bước là tự động; việc xuất bản một Evidence Pack cần một người duyệt. Theo quyết định D-5, người đó là đúng một admin.

### A.1.2 Các quyết định kiến trúc chính

Chương B.1 ghi hai mươi hai quyết định, AD-01 đến AD-22; bốn quyết định cuối được thêm ở bản 0.2. Mục này nêu tám quyết định định hình hệ thống nhiều nhất.

Bảng A1-1 liệt kê chúng. Cách đọc: cột "Hệ quả" là điều người làm sẽ gặp hằng ngày vì quyết định đó.

**Bảng A1-1 – Tám quyết định kiến trúc chính**

| Mã | Quyết định | Hệ quả |
|---|---|---|
| AD-01 | Diagram là nội dung soạn sẵn; trace là bằng chứng | Biên soạn và pipeline làm song song; một biến thể dùng được khi chưa có trace |
| AD-02, AD-04 | Giải mã ở server, bằng Wireshark được pin trong container; hai lượt: một lượt rẻ cho cả trace, một lượt đầy đủ cho các message được dùng | Trình duyệt không giải mã gì; popup là một file JSON |
| AD-03 | Giải mã một lần; Evidence Pack bất biến | Nâng cấp không âm thầm đổi kết quả cũ; sao lưu nhẹ |
| AD-05, AD-06 | NAS có mã hoá được giải bằng một chương trình riêng, ghi ra trace dẫn xuất; TLS của SBI được mở bằng key log | Ranh giới licence sạch; key chỉ ở một nơi |
| AD-07, AD-08 | Nối message về UE bằng identity graph; nhận ra procedure bằng signature khai báo | Luật là dữ liệu, đọc được và sửa được; độ chính xác phải được đo |
| AD-09 | Bốn trạng thái binding | Trung thực về bằng chứng, ở mức từng bước |
| AD-12, AD-13 | Người xem đọc file tĩnh; privacy profile mặc định là `pseudonymized` | Phần lớn người dùng không chạm vào máy chủ ứng dụng, và không thấy định danh thật |
| AD-17 | AI nối qua một MCP server stdio; ứng dụng không gọi model; sai lệch do ứng dụng tính | Model giải thích, không tính; không ghi được gì mà một người chưa duyệt |

Theo Bảng A1-1, các quyết định có một hướng chung: đơn giản ở phía người xem, chặt chẽ ở phía dữ liệu. Phần phức tạp của hệ thống nằm trong pipeline, nơi nó chạy một lần cho mỗi trace, không nằm ở đường đi của mỗi lần bấm.

Ba phương án đã được xét và loại ở mục B.1.3: để trace điều khiển diagram; giải mã trong trình duyệt; và vẽ diagram bằng một công cụ có sẵn như Mermaid.

### A.1.3 Technology stack và third party

Anh yêu cầu chỉ rõ stack và third party. Chương B.6 làm việc đó đầy đủ, với phiên bản, licence và phương án thay thế. Mục này tóm tắt.

Bảng A1-2 nêu stack theo tầng. Cách đọc: cột "Vai trò" nói thành phần đó làm gì trong hệ thống; chi tiết ở Bảng B6-2 và sổ third party của mục B.6.3.

**Bảng A1-2 – Stack theo tầng**

| Tầng | Lựa chọn | Vai trò |
|---|---|---|
| Giải mã | Wireshark 4.6.11, được pin: tshark, sharkd, editcap, mergecap, capinfos, dumpcap | Đọc mọi giao thức; nguồn duy nhất của cây IE |
| Giải mã NAS | pycrate cùng CryptoMobile, trong chương trình riêng `nas-decipher` | Mở NAS có mã hoá khi có key |
| Backend | Python 3.14; FastAPI; Pydantic; SQLAlchemy và Alembic; Typer | API, pipeline, CLI `psim` |
| Dữ liệu | PostgreSQL 18; Parquet đọc bằng DuckDB; kho file trên đĩa | Trạng thái và hàng đợi job; Message Index; trace và pack |
| Frontend | TypeScript; React; Vite; TanStack Query và Virtual; Zustand; renderer SVG tự viết | Home, diagram, popup, Studio |
| Xác thực | OIDC, với IdP của tổ chức hoặc Keycloak | Đăng nhập và vai |
| Triển khai | Docker Compose; Caddy hoặc Nginx | Một máy chủ on-prem |
| AI | Gói `mcp` của Python | MCP server |
| Kiểm thử | pytest; Vitest; Playwright | Ba tầng đầu của Hình G3-1 |

Theo Bảng A1-2, hệ thống có đúng một dịch vụ giữ trạng thái, là PostgreSQL; nó gánh cả hàng đợi job. Không có message broker, không có kho đối tượng riêng, và không có dịch vụ cloud nào lúc chạy. Đó là hệ quả của X-5 và của yêu cầu chạy đủ trên một máy chủ.

Hai điều về third party đáng biết ở mức này. Wireshark và CryptoMobile mang licence GPL; thiết kế chỉ dùng chúng qua ranh giới tiến trình. Và ba thành phần được các chương sau đề xuất thêm, chưa có trong sổ của mục B.6.3: thư viện mật mã cho Key Store, thư viện phơi số đo cho giám sát, và một thành phần xác thực ở proxy nếu Anh chọn đòi đăng nhập để xem.

Về bằng chứng: tôi đã kiểm tên field, bảng giá trị và nhiều hành vi của tshark và sharkd trên bản 4.2.2 trong môi trường soạn thảo, cùng pycrate 0.8.1 và gói `mcp` 2.3.0. Bản pin của dự án là 4.6.11, theo quyết định D-4. Việc đầu tiên của R0 là chạy lại các phép kiểm đó trên bản pin.

### A.1.4 Lộ trình và rủi ro chính

Mục này tóm tắt chương G.4 và G.5: làm theo thứ tự nào, lớn cỡ nào, và điều gì có thể làm hỏng kế hoạch.

Bảng A1-3 nêu sáu release. Cách đọc: cột "Tháng công" là ước lượng ở mức bậc độ lớn của mục G.4.5, có thể sai tới một nửa theo cả hai chiều.

**Bảng A1-3 – Sáu release**

| Release | Nội dung | Tháng công |
|---|---|---|
| R0 | Bộ khung đi được: biến thể 3a của hai thế hệ, đủ chín stage, popup ba tab; lấy các số đo về hiệu năng | 13,5 |
| R1 | 23 biến thể P1 với bằng chứng; đủ adapter; tương quan, phát hiện, bind; privacy filter; Home và popup đầy đủ; duyệt và sao lưu mức tối thiểu | 37,1 |
| R2 | Đủ 53 biến thể; NAS có key; RRC_INACTIVE; Studio đầy đủ; kết cục lỗi, deviation engine và MCP server; gia cố bảo mật | 25,6 |
| R3 | Live capture; hai Extension Pack: N26 và NSA option 3x | 9,6 |
| R4 | Ba Extension Pack: roaming, slicing, non-3GPP access | 7,5 |
| R5 | Hai Extension Pack: IMS cùng VoNR, và charging | 7,3 |

Theo Bảng A1-3, sản phẩm lõi, tức R0 đến R2, là khoảng 76 tháng công; phần mở rộng là khoảng 24. Trong đó việc biên soạn 53 biến thể là khoảng 5 tháng công của người hiểu 3GPP. Bảy miền của Q10 được đóng gói thành bảy Extension Pack; tôi đề xuất 27 case và 41 biến thể cho chúng, và theo X-4, mỗi story chờ Anh duyệt trước khi được biên soạn.

Chương G.5 ghi hai mươi mốt rủi ro. Ba rủi ro vừa dễ xảy ra vừa nặng đều nằm ở đầu vào của sản phẩm, không ở phần mềm:

- **SBI trên trace thật không đọc được.** Một kết nối TLS hoặc HTTP/2 chỉ đọc được đầy đủ khi được bắt từ đầu, và có key log. Điều này không sửa được sau khi bắt.
- **Thiếu trace.** Bốn nhóm biến thể khó tạo trong lab mã nguồn mở, và phần lớn bảy miền mở rộng dựa vào trace thật. Thiết kế có trạng thái "xong, chờ trace" để release không bị giữ lại.
- **Khối lượng biên soạn.** Nội dung cần người vừa hiểu procedure tới mức IE vừa viết rõ. Vai đó không thay được bằng lập trình viên.

Chương G.5 còn ghi hai mươi hai điểm mở, mười ba quyết định chờ Anh, và mười một thứ dự án cần Anh cung cấp. Ba việc nên làm trước tiên: giao một đối chiếu pháp lý về dữ liệu cá nhân cho người có chuyên môn, trước khi trace thật đầu tiên vào hệ thống; bắt đầu xin trace thật ngay từ R0; và quyết định điểm còn chặn việc xuất bản của R1, là bản quyền của Message Spec Catalog.

### A.1.5 Cách đọc bộ tài liệu

Bộ tài liệu có 50 part trong 52 chương, cộng một file khung quản trị. Mục này giúp chọn phần cần đọc.

Các part được xếp thành tám band, theo chữ cái đầu của mã part. Band A là bối cảnh và yêu cầu. Band B là kiến trúc. Band C là pipeline của bằng chứng. Band D là nội dung. Band E là giao diện và MCP server. Band F là bảy miền mở rộng. Band G là các mặt cắt ngang: bảo mật, vận hành, kiểm thử, lộ trình, rủi ro. Band Z là phụ lục. Thứ tự file trong thư mục là thứ tự đọc; file đầu tiên, khung quản trị, giữ bảng tra của cả bộ.

Bảng A1-4 đề xuất đường đọc theo người đọc. Cách đọc: cột "Đọc trước" đủ để hiểu phần của mình; cột "Rồi tới" là phần chi tiết.

**Bảng A1-4 – Đường đọc theo người đọc**

| Người đọc | Đọc trước | Rồi tới |
|---|---|---|
| Người quyết định | A01, A04, B01 | G04, G05 |
| Kiến trúc sư | A04, B01, B02, B05 | B04, B06, B07, rồi band C |
| Kỹ sư giải mã và backend | B05, C01, C04 | C03a, C03b, C05 đến C08, C11, Z01, Z02, Z03 |
| Kỹ sư frontend | B07, D01, E01 | E03, E04, E05, E06, Z02 |
| Người biên soạn nội dung | A05, D01, D06 | D02, D03a đến D04c, D05, Z03 |
| Người giữ trace | A05, C01, C03a, C03b | C08, C09, E05, Z04 |
| Bảo mật và vận hành | C09, G01 | G02, G03 |
| Người dùng AI để phân tích | C11 | E07 |
| Người lập kế hoạch cho các miền mở rộng | F01 | F03, F04, F05 |

Theo Bảng A1-4, không ai cần đọc cả bộ theo thứ tự. Mỗi chương mở bằng bối cảnh của nó và kết bằng một đoạn tóm lại, nên đọc rời được. Mỗi bảng và mỗi hình có mã theo chương, và đoạn văn quanh nó nói cách đọc.

Ba quy ước giúp đọc đúng mức tin cậy của một phát biểu. Nhãn **Anh đã chốt** đi kèm mã của quyết định, ví dụ Q8, X-1 hoặc D-5. Nhãn **Đã kiểm** nghĩa là tôi đã chạy một công cụ và thấy kết quả đó, trên các phiên bản nêu ở Phụ lục Z.5. Mọi thứ không mang nhãn là thiết kế đề xuất.

Tóm lại, PSIM tách nội dung biên soạn khỏi bằng chứng từ trace, và nối chúng bằng một phép gán có bốn trạng thái và có người duyệt. Stack là Wireshark được pin, Python, PostgreSQL và React, chạy trên một máy chủ on-prem. Sản phẩm lõi ước khoảng 76 tháng công qua ba release, và điều quyết định thành công của nó là trace, key và người viết nội dung. Hai chương A.2 và A.3 tiếp theo nêu mục đích, phạm vi và thuật ngữ của bộ tài liệu.
