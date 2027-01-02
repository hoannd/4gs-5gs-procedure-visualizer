# Giải pháp kiến trúc chi tiết — Nguồn tham khảo

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Nguồn tham khảo |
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
| Part | 50 of 50 |
| Sections In This Part | §Z.5.1 đến §Z.5.4 |
| Depends On | G05 |
| Creation Order | 49 of 50 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của part | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Thêm công cụ đã chạy và nguồn của bản 0.2 | D-2, D-4 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản khi phê duyệt; nội dung part này không đổi | Owner approval 2026-12-25 | Platform Architect (Hoan) |
| 1.1 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | QD-1 đến QD-13 | Platform Architect (Hoan) |
| 1.2 | 2026-12-25 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.3 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-005 | Platform Architect (Hoan) |
| 1.4 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-004 | Platform Architect (Hoan) |
| 1.5 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-007 | Platform Architect (Hoan) |
| 1.6 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-006 | Platform Architect (Hoan) |
| 1.7 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-002 | Platform Architect (Hoan) |
| 1.8 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-009 | Platform Architect (Hoan) |
| 1.9 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-010 | Platform Architect (Hoan) |
| 1.10 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-003 | Platform Architect (Hoan) |
| 1.11 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-012 | Platform Architect (Hoan) |
| 1.12 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-008 | Platform Architect (Hoan) |
| 1.13 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013, T-1 | Platform Architect (Hoan) |
| 1.14 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-013 | Platform Architect (Hoan) |
| 1.15 | 2026-12-28 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-014 | Platform Architect (Hoan) |
| 1.16 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-015 | Platform Architect (Hoan) |
| 1.17 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-001 | Platform Architect (Hoan) |
| 1.18 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | Cổng G0 | Platform Architect (Hoan) |
| 1.19 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | K-07, K-09, K-10 | Platform Architect (Hoan) |
| 1.20 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-016, 017, 019, 020, 024, 025 | Platform Architect (Hoan) |
| 1.21 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## Z.5 Nguồn tham khảo

Phụ lục này liệt kê các nguồn mà bộ tài liệu đã dựa vào, và nói rõ mỗi loại nguồn được dùng tới mức nào. Nó phục vụ nhãn bằng chứng của mục A.2.4: một phát biểu mang nhãn "Đã kiểm" hoặc "Đã tra cứu" phải lần được về một công cụ, hoặc về một nguồn ở đây.

Cần nói trước về cách đọc phụ lục. Các nguồn không ngang hàng. Spec của 3GPP là chuẩn; mọi thứ khác là phụ. Tôi không đọc lại từng clause của spec khi soạn bộ tài liệu này: mô tả procedure dựa trên hiểu biết của tôi về các spec, và số clause cần được đối chiếu khi biên soạn, theo điểm mở OP-08. Các nguồn thứ cấp ở mục Z.5.4 chỉ được dùng cho một việc: ước xem một loại trace có tạo được trong lab hay không. Không quyết định thiết kế nào dựa trên chúng.

Hình Z5-1 vẽ bốn loại nguồn và mức mà mỗi loại được phép chống đỡ. Cách đọc: đi từ trên xuống, mức tin cậy giảm dần; cột bên phải là điều phải làm trước khi một phát biểu dựa trên nguồn đó được coi là chắc.

**Hình Z5-1 – Bốn loại nguồn và mức tin cậy**

```mermaid
flowchart TB
  S1["Spec của 3GPP và ETSI<br/>chuẩn cho mọi procedure và mọi cấu trúc message"]
  S2["Công cụ đã chạy<br/>căn cứ của nhãn Đã kiểm"]
  S3["Netmanias, qua SOU-PSIM-001<br/>cấu trúc của story 4G"]
  S4["Nguồn thứ cấp<br/>chỉ cho nhận định về khả năng tạo trace trong lab"]
  A1["Đối chiếu clause khi biên soạn: OP-08"]
  A2["Chạy lại trên bản Wireshark được pin: OP-02"]
  A3["Ý kiến pháp lý về việc dùng: OW-03"]
  A4["Thử trong lab: các điểm mở của band F"]
  S1 --> S2
  S2 --> S3
  S3 --> S4
  S1 -.-> A1
  S2 -.-> A2
  S3 -.-> A3
  S4 -.-> A4
```

Theo Hình Z5-1, không loại nguồn nào được dùng mà không kèm một việc còn phải làm. Đó là trạng thái thật của một bộ tài liệu thiết kế viết trước khi có lab.

Phụ lục có bốn mục, theo bốn loại nguồn. Trước đó là danh sách tài liệu của chính dự án, vì chúng là đầu vào trực tiếp:

- SOU-PSIM-001 v0.3 — tóm lược hiểu biết về dự án, gồm danh mục 53 biến thể và phần đọc lại chuỗi tài liệu của Netmanias.
- RTA-PSIM-001 v0.2 — phân tích VisualEther.
- ASB-PSIM-001 v0.2 — tóm tắt giải pháp kiến trúc, mục lục và kế hoạch part đã được Anh duyệt.
- REV-PSIM-001 — báo cáo review SAD-PSIM-001 v0.1 và IMP-PSIM-001 v0.1, ngày 2026-12-25; nguồn của các quyết định D-1 đến D-7 và của mọi thay đổi ở bản 0.2.
- PROP-FM-001 v0.5 — chuẩn front matter của dự án.
- Long Document Structuring Method v0.1 — phương pháp chia tài liệu dài.

### Z.5.1 Spec của 3GPP và ETSI

Mục này liệt kê các spec mà các chương đã dẫn. Release nền của bộ tài liệu là Release 19, theo mục D.5.8.

Bảng Z5-1 liệt kê chúng. Cách đọc: cột "Nội dung" là mô tả ngắn bằng lời của tôi, không phải tên chính thức của spec; cột "Dùng ở" là nơi dẫn chính.

**Bảng Z5-1 – Spec của 3GPP được dẫn trong bộ tài liệu**

| Spec | Nội dung | Dùng ở |
|---|---|---|
| TS 23.401 | Procedure của EPS | D.3; story 4G |
| TS 23.502 | Procedure của 5GS, gồm interworking và non-3GPP access | D.4; F.2; F.4 |
| TS 23.003 | Đánh số và định danh, gồm ánh xạ giữa GUTI của hai hệ | C.6; F.2.3 |
| TS 23.228, TS 24.229 | IMS: kiến trúc và báo hiệu SIP | F.5 |
| TS 24.301 | NAS của EPS | C.3.3; D.5.2 |
| TS 24.501 | NAS của 5GS | C.3.4; D.5.2 |
| TS 24.502 | Truy cập 5GC qua mạng non-3GPP | F.4 |
| TS 29.274 | GTPv2-C | C.5.2; D.5.5 |
| TS 29.244 | PFCP | C.5.3; D.5.5 |
| TS 29.272, TS 29.212, TS 29.214 | Diameter trên S6a, Gx và Rx | C.5.2; F.5.2 |
| TS 36.413, TS 38.413, TS 36.423, TS 38.423 | S1AP, NGAP, X2AP, XnAP: nguồn ASN.1 | D.5.3 |
| TS 36.331, TS 38.331 | RRC của LTE và của NR | D.3; D.4 |
| TS 36.304, TS 38.304, TS 38.300 | Hành vi của UE khi nghỉ; tổng quan NR, gồm RRC_INACTIVE | D.3.8; D.4.8 |
| TS 33.501 | Bảo mật của 5GS, gồm dẫn xuất key và interworking | C.3.4; F.2.3 |
| TS 33.203 | Bảo mật truy cập của IMS | F.5.3 |
| TS 32.290, TS 32.291 | Charging trên giao diện dịch vụ của CHF | F.6.2 |

Theo Bảng Z5-1, bộ tài liệu dẫn hai mươi sáu spec. Hai spec gánh phần lớn nội dung: TS 23.401 cho story 4G, và TS 23.502 cho story 5GS.

Các nguồn trực tuyến của 3GPP và ETSI mà bộ tài liệu, hoặc các tài liệu đầu vào của nó, đã dùng:

- [ETSI TS 123 502 V19.9.0](https://www.etsi.org/deliver/etsi_ts/123500_123599/123502/19.09.00_60/ts_123502v190900p.pdf) và [ETSI TS 123 501 V19.9.0](https://www.etsi.org/deliver/etsi_ts/123500_123599/123501/19.09.00_60/ts_123501v190900p.pdf): bản Release 19 đã nêu ở SOU-PSIM-001.
- [3GPP — danh sách phiên bản TS 23.502](https://www.3gpp.org/dynareport/23502.htm) và [TS 24.501](https://www.3gpp.org/dynareport/24501.htm).
- [ETSI TS 124 502 V18.6.0](https://www.etsi.org/deliver/etsi_ts/124500_124599/124502/18.06.00_60/ts_124502v180600p.pdf): mục lục, dùng để xác nhận các mục về IKE SA ở chương F.4.
- [3GPP TS 32.291, bản Release 18](https://3gpp.org/FTP/tsg_sa/WG5_TM/TSGS5_158/SA_106/32291-i80.docx) và [TS 32.290](https://3gpp.org/FTP/tsg_sa/WG5_TM/TSGS5_149/SA_100/32290-i20.doc): mục lục, dùng để xác nhận tên các service operation của CHF ở mục F.6.2.
- [3GPP — OpenAPI cho kiến trúc dựa trên dịch vụ](https://www.3gpp.org/news-events/partner-news/openapis-for-the-service-based-architecture) và [kho 5G_APIs trên 3GPP Forge](https://forge.3gpp.org/rep/all/5G_APIs/-/branches): nguồn của bộ sinh OpenAPI ở mục D.5.4.
- [3GPP — điều khoản sử dụng](https://www.3gpp.org/terms-of-use), [câu hỏi thường gặp](https://3gpp.org/about-us/3gpp-faqs), và [mẫu xin phép về bản quyền](https://www.3gpp.org/ftp/Information/3GPP-copyright-form2021.doc): căn cứ của ba phương án ở Bảng D5-8.

Một ghi chú về bản quyền, vì nó chạm vào chính phụ lục này. Bộ tài liệu dẫn spec bằng số và bằng mô tả của tôi; nó không chép lời văn của spec. Message Spec Catalog thì khác: nó sinh cấu trúc message từ spec, và phạm vi được phép của việc đó là quyết định PD-02.

### Z.5.2 Netmanias

Mục này liệt kê nguồn của story 4G.

Mười một case của story đến từ chuỗi tài liệu "LTE EMM Procedure" của Netmanias, do NMC Consulting Group xuất bản trong các năm 2013 và 2014. SOU-PSIM-001 đã đọc lại chuỗi đó từ các file mà Anh cung cấp, và ghi các đường dẫn ở Phụ lục A.2 của nó. Bảng Z5-2 chép lại danh sách. Cách đọc: cột "Dùng cho" là case của story dựa trên tài liệu đó.

**Bảng Z5-2 – Tài liệu của Netmanias**

| Tài liệu | Dùng cho |
|---|---|
| [Eleven EMM Cases in an EMM Scenario](https://www.netmanias.com/en/post/techdocs/6002/emm-lte/eleven-emm-cases-in-an-emm-scenario) | Cấu trúc của cả story |
| [EMM Procedure 6. Handover without TAU – Part 1](https://netmanias.com/en/?amp=&amp=&id=techdocs&m=view&no=6224) | Case 6 |
| [EMM Procedure 6. Handover without TAU – Part 2. X2 Handover](https://www.netmanias.com/en/?m=view&id=techdocs&no=6257&vm=pdf) | Biến thể 6b |
| [EMM Procedure 6. Handover without TAU – Part 3. S1 Handover](https://netmanias.com/en/?amp=&amp=&id=techdocs&m=view&no=6286) | Biến thể 6a |
| [EMM Procedure 10 & 11. Move to Another City and Attach](https://netmanias.com/en/post/techdocs/6354/emm-handover-lte/emm-procedure-10-11-move-to-another-city-and-attach) | Case 10 và 11 |
| Các tài liệu còn lại của chuỗi, từ file Anh đã cung cấp | Case 1 đến 5, và 7 đến 9 |

Theo Bảng Z5-2, bộ tài liệu này không đọc lại Netmanias; nó dựa vào phần tóm lược của SOU-PSIM-001. Cách dùng tuân theo ràng buộc CR-04 và mục D.6.2: story lấy cấu trúc mười một case và cách kể theo trạng thái của UE; mọi diagram được vẽ lại từ spec; không hình và không đoạn văn nào của Netmanias được chép. Phần 5GS của story không có nguồn tương ứng; nó là phép kể lại của dự án, theo Q2, dựa trên TS 23.502. Việc dùng cấu trúc mười một case có cần xin phép hay không là một phần của OW-03.

### Z.5.3 Wireshark và công cụ

Mục này liệt kê các công cụ: những công cụ mà thiết kế dựa vào, và những công cụ tôi đã chạy để kiểm.

Bảng Z5-3 nêu nhóm thứ hai trước, vì nó định nghĩa nhãn "Đã kiểm". Cách đọc: mọi phát biểu "Đã kiểm" trong bộ tài liệu đến từ một dòng của bảng này, chạy trong môi trường soạn thảo.

**Bảng Z5-3 – Công cụ đã chạy trong môi trường soạn thảo**

| Công cụ | Phiên bản | Đã dùng để kiểm |
|---|---|---|
| tshark, sharkd, editcap, dumpcap | 4.2.2 | Tên field; bảng giá trị; preference mặc định; hành vi của Index pass và Detail pass; hành vi trên pipe |
| pycrate | 0.8.1 | Chữ ký hàm giải mã NAS; danh sách IE của message ASN.1 và NAS |
| Gói `mcp` | 2.3.0 | Server, tool, prompt và resource qua stdio |
| DuckDB, pyarrow | 2.0.1, 26.0.1 | Truy vấn ví dụ trên Parquet |
| mergecap, capinfos | 4.2.2 và 4.6.11 | Ở bản 0.2: thứ tự gộp và cách gộp interface; `trace_id` của file gốc, file gộp lại, và file được ghi lại phần đầu |
| tshark, sharkd, dumpcap | 4.6.11, build từ mã nguồn | Ở bản 0.2: 352 tên field mà bộ tài liệu dùng đều còn, cùng kiểu; giải mã TLS 1.2 và TLS 1.3 bằng key log |
| ruamel.yaml, PyYAML | 0.19.1, 6.0.x | Ở bản 0.2: cách hai bản YAML đọc khoá `on` và `no` |
| jsonschema | — | Tính hợp lệ của các lược đồ và của ví dụ ở Phụ lục Z.2, mục C.11.5, và các file YAML mẫu của band C và D |
| Trình phân tích của Mermaid | — | Cú pháp của mọi hình trong bộ tài liệu |

Theo Bảng Z5-3, có một khoảng cách cần nhớ: phần lớn phép kiểm chạy trên 4.2.2, còn bản pin của dự án là 4.6.11, theo quyết định D-4. Bản 0.2 đã chạy lại ba thứ trên 4.6.11: tên và kiểu của field, `trace_id`, và giải mã TLS bằng key log. Phần còn lại phải được chạy lại ở R0: bảng giá trị, preference mặc định, và hành vi của hai lượt giải mã; đó là điểm mở OP-02. Các phép kiểm dùng trace tổng hợp do tôi dựng, không dùng trace của một mạng thật.

Tài liệu của các công cụ mà thiết kế dựa vào:

- **Wireshark.** [Tin phát hành 4.6.11](https://lists.wireshark.org/archives/wireshark-announce/202612/msg00002.html), là bản pin; [các dòng phát hành và ngày hết hỗ trợ](https://endoflife.date/wireshark), nguồn của ngày ra dòng 5.0; [ghi chú phát hành 4.6.10](https://www.wireshark.org/docs/relnotes/wireshark-4.6.10.html); [tin về bản phát triển 5.0.0rc1](https://www.wireshark.org/news/20261021.html); [vòng đời phát hành](https://www.wireshark.org/docs/wsug_html_chunked/ChIntroReleaseLifeCycle.html); [sharkd JSON RPC](https://wiki.wireshark.org/sharkd-JSON-RPC) và [man page của sharkd](https://www.wireshark.org/docs/man-pages/sharkd.html).
- **Giải mã NAS.** [pycrate trên PyPI](https://pypi.org/project/pycrate/) và [kho mã của nó](https://github.com/pycrate-org/pycrate); [CryptoMobile](https://github.com/mitshell/CryptoMobile).
- **MCP.** [Đặc tả về transport, revision 2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports.md); [tài liệu của SDK Python, dòng v2](https://py.sdk.modelcontextprotocol.io/), gồm [hướng dẫn chuyển đổi từ dòng v1](https://py.sdk.modelcontextprotocol.io/v2/migration/); [gói mcp trên PyPI](https://pypi.org/pypi/mcp).
- **Định dạng.** [JSON Schema, bản 2020-12](https://json-schema.org/draft/2020-12/schema); RFC 9457, định dạng lỗi của API ở mục B.7.6; [RFC 9850](https://www.rfc-editor.org/rfc/rfc9850.txt), định dạng key log của TLS ở mục C.3.6.
- **Hạ tầng.** [PostgreSQL](https://postgresql.org/about/news/postgresql-19-released-3449); [Procrastinate](https://pypi.org/pypi/procrastinate); [lịch phát hành của Node.js](https://nodejs.org/about/releases/).
- **Công cụ lab.** [UERANSIM, danh sách tính năng](https://github.com/aligungr/UERANSIM/wiki/Feature-Set); [srsRAN 4G, ghi chú về handover](https://docs.srsran.com/projects/4g/en/latest/app_notes/source/handover/source/index.html) và [về 5G NSA](https://docs.srsran.com/projects/4g/en/latest/app_notes/source/5g_nsa_zmq/source/).

Các công cụ đọc và vẽ trace khác, gồm VisualEther, đã được phân tích ở RTA-PSIM-001 và ở Phụ lục A.3 của SOU-PSIM-001; bộ tài liệu này dựa vào hai phân tích đó và không liệt kê lại nguồn của chúng.

### Z.5.4 Nguồn thứ cấp

Mục này liệt kê các nguồn thứ cấp: bài viết, trang dự án, thảo luận và hướng dẫn của bên thứ ba. Chúng được tìm trong lúc soạn, để trả lời các câu hỏi về khả năng tạo trace trong lab.

Bảng Z5-4 liệt kê chúng. Cách đọc: cột "Dùng cho nhận định" nêu đúng điều mà nguồn đó được dẫn để nói; cột cuối là nơi dẫn.

**Bảng Z5-4 – Nguồn thứ cấp và nhận định dựa trên chúng**

| Nguồn | Dùng cho nhận định | Ở đâu |
|---|---|---|
| [Bài trên arXiv, 2201.00779](https://arxiv.org/pdf/2201.00779) | S1 handover trong lab cần một mạng lõi khác mạng lõi đi kèm của srsRAN | Z.4 |
| [Nhật ký thay đổi của Open5GS trên máy chủ của Osmocom](https://lists.osmocom.org/hyperkitty/list/gerrit-log@lists.osmocom.org/thread/SGBGZUSQ37U2Z5Q3XGPBZHCOR6YHFSR7) | SBI của Open5GS có cấu hình chạy không TLS | Z.4 |
| [Một câu hỏi chưa được trả lời về key log của Open5GS](https://www.github.com/herlesupreeth/docker_open5gs/issues/267) | Việc lấy key log từ Open5GS chưa được xác nhận | Z.4; OP-05 |
| [Tài liệu của srsENB về tính năng 5G](https://srslte-docs.readthedocs.io/en/next/usermanuals/source/srsenb/source/4_enb_advanced.html) | Tính năng 5G của srsENB không còn được phát triển tiếp | F.2.5 |
| [Bài của EURECOM về OpenAirInterface](https://www.eurecom.fr/publication/6314/download/comsys-publi-6314.pdf) | EN-DC với eNB và gNB nối qua X2 | F.2.5 |
| [Bài phân tích một capture EN-DC của EventHelix](https://www.eventhelix.com/5G/nsa-en-dc-attach/) | Có capture EN-DC trên một mạng thử dùng Open5GS, với SgNB Addition trên X2AP | F.2.5 |
| [Danh sách tính năng của free5GC](https://beta.pkg.go.dev/github.com/fimal/free5gc) và [một hướng dẫn cài N3IWUE](https://hackmd.io/@saffanazyan/rJNdF8-Oa) | Đăng ký và lập PDU session qua N3IWF tạo được trong lab | F.4.5 |
| [Trang mô tả dự án docker_open5gs](https://awesome.ecosyste.ms/projects/github.com%2Fherlesupreeth%2Fdocker_open5gs) | Bộ lab có IMS cho VoLTE và VoNR, một ePDG, và một client SWu | F.4.5; F.5.5 |
| [Hướng dẫn VoLTE bằng Docker của Open5GS](https://git.sysmocom.de/sysmocom/open5gs/src/commit/152b4400f849eccffb878503cdde7b429e852c8f/docs/_docs/tutorial/03-VoLTE-dockerized.md) và [một bộ cấu hình VoLTE](https://github.com/s5uishida/docker_open5gs_volte_sms_config) | Lab VoLTE với Open5GS và IMS của Kamailio; Cx giữa các CSCF và HSS | F.5.5 |
| [Một thảo luận của dự án docker_open5gs](https://www.github.com/herlesupreeth/docker_open5gs/discussions/208) | Trong bộ lab VoNR đó, P-CSCF nối với PCF qua Rx | F.5.2 |
| [GSMA NG.113, hướng dẫn roaming 5GS](https://www.gsma.com/get-involved/working-groups/wp-content/uploads/2026/06/NG.113-v14.0.pdf) | Tài liệu nên đối chiếu khi biên soạn pack roaming | F.3.5 |

Theo Bảng Z5-4, mọi nhận định ở cột giữa là về việc một thứ có tồn tại hoặc có được hỗ trợ hay không. Không nhận định nào là về cách một giao thức hoạt động. Mức tin cậy của các nguồn này thấp hơn spec và thấp hơn một phép thử: một trang dự án có thể đã cũ, và một hướng dẫn có thể không còn chạy. Vì vậy mỗi nhận định dựa trên chúng đi kèm một điểm mở ở Bảng G5-2, đóng bằng việc thử trong lab.

Hai giới hạn của việc tra cứu cần được ghi lại. Tôi đọc phần mà công cụ tìm kiếm trả về của mỗi trang, không đọc trọn từng trang. Và có những câu hỏi tôi tìm mà không thấy nguồn xác nhận; chúng được ghi là "chưa tra được" ngay tại chỗ, ở các mục F.2.5, F.3.5, F.4.5 và F.6.4, không được lấp bằng phỏng đoán.

Tóm lại, bộ tài liệu đứng trên bốn loại nguồn, với bốn mức tin cậy: spec của 3GPP là chuẩn, và cần đối chiếu clause khi biên soạn; Netmanias cho cấu trúc của story 4G, qua SOU-PSIM-001; công cụ cho các phát biểu "Đã kiểm", trên bản 4.2.2 và cần chạy lại trên bản pin; và nguồn thứ cấp cho các nhận định về lab, mỗi nhận định có một điểm mở đi kèm. Part cuối theo thứ tự tạo là tóm tắt điều hành, ở đầu bộ tài liệu.
