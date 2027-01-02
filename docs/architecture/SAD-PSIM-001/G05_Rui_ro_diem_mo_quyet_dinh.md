# Giải pháp kiến trúc chi tiết — Rủi ro, điểm mở, quyết định

## Document Control

| Field | Value |
|---|---|
| Document ID | SAD-PSIM-001 |
| Document Class | Design |
| Title | Giải pháp kiến trúc chi tiết cho 4G EPS and 5GS Procedures Visualizer — Rủi ro, điểm mở, quyết định |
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
| Part | 45 of 50 |
| Sections In This Part | §G.5.1 đến §G.5.4 |
| Depends On | G04 |
| Creation Order | 48 of 50 |

## Revision History

| Version | Date | Author | Changes | Driver | Reviewed By |
|---|---|---|---|---|---|
| 0.1 | 2026-11-28 | Author Agent (Claude) | Bản nháp đầu của part | Owner instruction | — |
| 0.2 | 2026-12-25 | Author Agent (Claude) | Thêm R-21; đóng PD-08; OP-02 chạy thêm trên dòng 5.0 | D-4, D-5 | — |
| 1.0 | 2026-12-25 | Author Agent (Claude) | Mở đầu chương G.5: nêu trạng thái sau khi duyệt; các mã PD, OW và OP không đổi | Owner approval 2026-12-25 | Platform Architect (Hoan) |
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
| 1.18 | 2026-12-29 | Author Agent (Claude) | Đóng PD-04, PD-06, PD-12 và phần R1 của PD-11; Hình G5-2 | Cổng G0 | Platform Architect (Hoan) |
| 1.19 | 2026-12-29 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | K-07, K-09, K-10 | Platform Architect (Hoan) |
| 1.20 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-016, 017, 019, 020, 024, 025 | Platform Architect (Hoan) |
| 1.21 | 2026-12-30 | Author Agent (Claude) | Đóng PD-01; mười lăm quyết định còn chờ | ADR-PSIM-026 đến 045 | Platform Architect (Hoan) |
| 1.22 | 2026-12-30 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-046 đến 049, 051 đến 054 | Platform Architect (Hoan) |
| 1.23 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-055 đến 065 | Platform Architect (Hoan) |
| 1.24 | 2026-12-31 | Author Agent (Claude) | Classification là Public; nội dung part này không đổi | Owner instruction, 2026-12-31 | Platform Architect (Hoan) |
| 1.25 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-066 đến 069, 071 đến 073 | Platform Architect (Hoan) |
| 1.26 | 2026-12-31 | Author Agent (Claude) | Đóng PD-03; mười bốn quyết định còn chờ | ADR-PSIM-074 đến 085, 087, 088 | Platform Architect (Hoan) |
| 1.27 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-086 | Platform Architect (Hoan) |
| 1.28 | 2026-12-31 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-085, 087, 089 đến 091 | Platform Architect (Hoan) |
| 1.29 | 2027-01-01 | Author Agent (Claude) | Đồng bộ phiên bản; nội dung part này không đổi | ADR-PSIM-092 đến 094 | Platform Architect (Hoan) |
| 1.30 | 2027-01-02 | Author Agent (Claude) | Đóng PD-13; mười ba quyết định còn chờ; sửa số đếm ở đoạn tóm lại | ADR-PSIM-095, 096 | Platform Architect (Hoan) |

---
## G.5 Rủi ro, điểm mở và quyết định chờ duyệt

Chương này là sổ cái của những gì chưa chắc. Qua bốn mươi mấy part, các chương đã để lại ba loại ghi chú: "điều này có thể hỏng", "điều này tôi chưa kiểm", và "điều này chờ Anh quyết định". Chúng nằm rải rác, mỗi cái ở chỗ nó phát sinh. Chương này gom chúng về một nơi, đánh mã, và nói rõ từng cái cần gì để được đóng.

Bốn mục của chương là bốn loại khác nhau, và sự khác nhau đó có nghĩa. Rủi ro là điều có thể xảy ra; ta giảm nhẹ nó, không đóng được nó. Điểm mở là một câu hỏi có câu trả lời; ta trả lời nó bằng một phép thử hoặc một lần tra cứu. Quyết định chờ duyệt là một lựa chọn; chỉ Anh đóng được nó. Và việc cần Owner cung cấp là một thứ cụ thể mà nhóm phát triển không tự có được.

Anh đã duyệt toàn bộ bộ tài liệu ngày 2026-12-25, nên phần lớn thiết kế đã chốt. Lần duyệt đó không thay cho các quyết định riêng ở mục G.5.3. Mục đó chỉ liệt kê những lựa chọn mà tôi đã cố ý tách ra, vì chúng có phương án thay thế thật sự, hoặc vì chúng đổi phạm vi.

Mã trong chương theo quy ước của mục A.2.5: `R-` cho rủi ro, `OP-` cho điểm mở. Hai tiền tố mới chỉ dùng ở đây: `PD-` cho quyết định chờ duyệt, và `OW-` cho việc cần Owner cung cấp.

### G.5.1 Sổ rủi ro

Mục này liệt kê các rủi ro, mức của chúng, và điều thiết kế đã làm để giảm nhẹ.

Mức của một rủi ro là tích của hai phán đoán: khả năng xảy ra, và tác động khi xảy ra. Cả hai là phán đoán của tôi ở thời điểm thiết kế, chưa có dữ liệu của dự án. Bảng G5-1 là sổ rủi ro. Cách đọc: cột "Giảm nhẹ" nêu biện pháp đã có trong thiết kế; cột cuối trỏ tới chương mô tả nó.

**Bảng G5-1 – Sổ rủi ro**

| Mã | Rủi ro | Khả năng | Tác động | Giảm nhẹ | Ở đâu |
|---|---|---|---|---|---|
| R-01 | SBI trên trace thật không đọc được: thiếu handshake của TLS, hoặc thiếu bảng nén header của HTTP/2. Không sửa được sau khi bắt | Cao | Cao | Công thức bắt gói; key log; trạng thái CIPHERED và giải mã một phần được hiện rõ; trace lab làm dự phòng | C.3.6, C.3.7, Z.4 |
| R-02 | Không có key NAS cho trace thật | Cao | Trung bình | Ba mức key; đề xuất key từ S6a; binding theo vị trí; phía mạng lõi vẫn đọc được | C.3.3, C.8.2 |
| R-03 | Trace cho các chỗ trống của lab và cho bảy miền mở rộng không có, hoặc đến chậm | Cao | Cao | Trạng thái "xong, chờ trace"; xin trace từ R0; lab ở nơi có công cụ | G.3.6, G.4.3 |
| R-04 | Khối lượng biên soạn lớn hơn ước lượng; thiếu người vừa hiểu 3GPP vừa viết rõ | Cao | Cao | P1 trước; dùng lại bước bằng `same_as`; đo công thật sau ba biến thể đầu | D.6.5, G.4.5 |
| R-05 | Ước lượng tổng thể sai tới một nửa | Cao | Trung bình | Ba cổng quyết định; ước lượng lại ở mỗi cổng | G.4.1, G.4.5 |
| R-06 | Tương quan sai trên trace nhiều thuê bao: gộp hai UE, do TEID tái dùng hoặc giao diện thiếu | Trung bình | Cao | Luật mạnh và luật yếu tách riêng; luật yếu không gộp; mức gộp sai mục tiêu bằng 0; người duyệt | C.6, G.3.3 |
| R-07 | Phát hiện và bind kém chính xác, Reviewer phải sửa tay nhiều | Trung bình | Trung bình | Vòng đo và hiệu chỉnh; ngưỡng tin cậy; binding editor | C.7.5, G.3.3, E.5.4 |
| R-08 | Hành vi của bản Wireshark được pin khác bản 4.2.2 mà tôi đã kiểm; hoặc dissector chưa theo kịp Release 19 | Trung bình | Trung bình | Chạy lại mọi phép kiểm ở R0; báo cáo độ phủ; tab Spec độc lập với dissector | C.4.7, OP-02, D-4 |
| R-09 | Mục tiêu QR-02 về thông lượng không đạt | Trung bình | Trung bình | Số đo ở R0 trước khi đầu tư; hai làn và chia dải; mục tiêu sửa được | C.4.6, PD-04 |
| R-10 | Phạm vi của tab Spec bị thu hẹp vì bản quyền nội dung của 3GPP | Trung bình | Trung bình | Ba phương án A, B, C; ý kiến pháp lý trước khi xuất bản | D.5.8, PD-02 |
| R-11 | Bảy pack không giữ được lời hứa "không sửa mã lõi" | Trung bình | Trung bình | Tám việc tổng quát hoá làm ở R2; hai điểm mở rộng có mã được khai rõ | F.1.2 |
| R-12 | Third party đổi nhanh: giao thức MCP và SDK của nó; dòng lớn mới của Wireshark | Trung bình | Thấp | Pin phiên bản; chính sách nâng cấp; sinh lại danh mục field | B.6.6, G.2.6 |
| R-13 | Model đưa ra kết luận không có căn cứ, và kết luận đó được tin | Trung bình | Trung bình | Ứng dụng tính sai lệch, model chỉ giải thích; ba nhãn bằng chứng; bản nháp phải qua người | C.11.1, E.7.5 |
| R-14 | Dữ liệu dẫn xuất từ trace thật tới một model bên ngoài | Thấp | Cao | Privacy gate; luật chọn model; audit. Phần luật chọn model là bảo đảm về quy trình, không phải kỹ thuật | C.9.5, E.7.6 |
| R-15 | Định danh thuê bao lọt ra qua một field chưa có trong danh mục | Thấp | Rất cao | Hai lớp lọc; lỗi thì chặn; phép quét vét cạn; mặc định `pseudonymized` | C.9, G.3.1 |
| R-16 | Lộ key | Thấp | Rất cao | Mã hoá lai; chỉ `worker` mở được; khoá riêng giữ ngoài dữ liệu | C.3.9, G.1.3 |
| R-17 | File PCAP được chế tạo khai thác lỗi của dissector | Thấp | Cao | `worker` không có mạng ra ngoài; tiến trình con hạn chế; chỉ Trace Custodian tải trace | G.1.5 |
| R-18 | Vi phạm ranh giới licence: mã GPL của Wireshark hoặc CryptoMobile bị liên kết vào mã của dự án | Thấp | Cao | Ranh giới tiến trình; `nas-decipher` là chương trình riêng | B.6.4 |
| R-19 | Mất máy chủ duy nhất | Thấp | Trung bình | Sao lưu hằng ngày; phục hồi thử mỗi quý | G.2.4 |
| R-20 | Live capture trên mạng đang chạy bắt quá phạm vi | Thấp | Cao | Bộ lọc cố định; trần thời lượng và kích thước; chỉ Trace Custodian | C.10.5 |
| R-21 | Chỉ một admin duyệt nội dung 3GPP và pack, theo D-5: một lỗi hiểu spec không có người thứ hai bắt được, và việc duyệt dừng khi admin vắng | Trung bình | Cao | Đối chiếu từng bước với spec, ghi vào `verification.yaml`; bind thử trên golden trace; audit ghi `self_approved`; bật lại được `PSIM_FOUR_EYES` khi có người thứ hai | C.8.5, D.6.1, G.3.4 |

Theo Bảng G5-1, có hai mươi mốt rủi ro. R-21 được thêm ở bản 0.2, vì nó là hệ quả trực tiếp của một quyết định đã chốt. Hình G5-1 xếp chúng theo hai chiều của mức. Cách đọc: ô trên bên phải là nơi cần sự chú ý của Anh trước tiên.

**Hình G5-1 – Rủi ro theo khả năng và tác động**

```mermaid
flowchart TB
  subgraph HI["Khả năng cao"]
    direction LR
    A1["Tác động trung bình:<br/>R-02, R-05"]
    A2["Tác động cao:<br/>R-01, R-03, R-04"]
  end
  subgraph MID["Khả năng trung bình"]
    direction LR
    B1["Tác động thấp hoặc trung bình:<br/>R-07, R-08, R-09, R-10, R-11, R-12, R-13"]
    B2["Tác động cao:<br/>R-06, R-21"]
  end
  subgraph LO["Khả năng thấp"]
    direction LR
    C1["Tác động trung bình:<br/>R-19"]
    C2["Tác động cao hoặc rất cao:<br/>R-14, R-15, R-16, R-17, R-18, R-20"]
  end
  HI --> MID
  MID --> LO
```

Theo Hình G5-1, ba rủi ro vừa dễ xảy ra vừa nặng là R-01, R-03 và R-04. Điều đáng chú ý là không cái nào trong ba là rủi ro về phần mềm. Hai cái là về trace: trace thật không đọc được, và trace cần thiết không có. Cái thứ ba là về con người: nội dung cần người viết mà dự án khó có. Đây là nhận định mà tôi đã nêu ở mục G.4.3, nhìn từ phía rủi ro: thứ quyết định thành công của PSIM nằm ở đầu vào của nó nhiều hơn ở mã của nó.

Nhóm ở góc dưới bên phải là các rủi ro về bảo mật và riêng tư. Chúng khó xảy ra vì thiết kế dành nhiều biện pháp cho chúng, nhưng tác động của chúng không giảm được: một định danh đã lọt ra thì không thu lại được. Với nhóm này, biện pháp đúng không phải là theo dõi, mà là các phép thử bất biến của Bảng G3-2, chạy ở mọi bản build.

### G.5.2 Điểm mở

Mục này liệt kê các câu hỏi kỹ thuật chưa có câu trả lời. Mỗi câu có một cách trả lời và một thời điểm.

Một phần lớn các điểm mở đến từ cùng một nguồn: bộ tài liệu này được viết trong một môi trường soạn thảo, không phải trong lab của dự án. Tôi kiểm được hành vi của tshark 4.2.2 trên trace tổng hợp, và tra cứu được tài liệu công khai. Tôi không có bản Wireshark được pin, không có trace thật, và không có lab. Các điểm mở là danh sách trung thực của những gì hai giới hạn đó để lại.

Bảng G5-2 liệt kê chúng. Cách đọc: cột "Đóng bằng" là hành động trả lời câu hỏi; cột "Khi" là release mà câu trả lời phải có trước khi kết thúc.

**Bảng G5-2 – Điểm mở**

| Mã | Câu hỏi | Đóng bằng | Khi |
|---|---|---|---|
| OP-01 | Thông lượng và bộ nhớ thật của Index pass và của sharkd; kích thước Message Index so với trace; bộ nhớ đỉnh của một tiến trình tshark | Lấy các số đo của Bảng C4-6 và hai số đo của mục G.2.3, trên bản pin và trên trace của Anh | R0 |
| OP-02 | Mọi phát biểu **Đã kiểm** có còn đúng trên bản Wireshark được pin không: tên field của Phụ lục Z.1, preference mặc định, các hành vi nêu ở C.3 và C.4 | Chạy lại script sinh danh mục và các phép thử trên 4.6.11; so khác biệt. Chạy thêm một lần trên dòng 5.0, để có căn cứ cho cổng G0 | R0 |
| OP-03 | Từng dissector theo phiên bản spec nào | Lập bảng từ mã nguồn của bản pin; đặt vào Phụ lục Z.1 | R0 |
| OP-04 | CryptoMobile build được trong image được pin không; licence của nó có khớp với ranh giới tiến trình không | Build thử; đọc licence | R0, chậm nhất R2 |
| OP-05 | Mạng lõi của lab có xuất key log của TLS cho SBI không | Thử trong lab; nếu không, chạy SBI không TLS trong lab | R1 |
| OP-06 | Nguồn trace cho bốn chỗ trống của lab: X2 handover, handover của 5GS, RRC_INACTIVE, hai MME hoặc hai AMF | Trace thật theo Q9; hoặc công cụ lab khác | R2 |
| OP-07 | Ngưỡng của điểm tin cậy và các mức của Bảng G3-5 có đúng chỗ không; binding theo vị trí có đáng bật theo mặc định không | Phép đo đầu tiên trên bộ đã dán nhãn | R1 |
| OP-08 | Số clause của mọi tham chiếu spec trong scenario | Admin duyệt đối chiếu khi biên soạn; ghi vào `verification.yaml` kèm `step_hash`, theo mục D.6.4 | Liên tục |
| OP-09 | Định dạng cấu hình của AI client mà Anh chọn; cách nó mở phiên MCP; có model cục bộ dùng được không | Thử với client đó | R2 |
| OP-10 | tshark có đọc thêm key log trong khi đang chạy trên pipe không | Thử; nếu không, dùng phương án khởi động lại ở mục C.10.3 | R3 |
| OP-11 | Bốn số đo của live capture: độ trễ từng chặng; bộ lọc trên lưu lượng có VLAN và IPv6; bộ nhớ của làn TCP | Đo trong lab | R3 |
| OP-12 | Có mạng lõi lab nào hỗ trợ đủ procedure của N26 không | Tra cứu và thử; nếu không, trace thật | R3 |
| OP-13 | SgNB Addition có xuất hiện như X2AP trên dây với bộ lab NSA một tiến trình không | Thử; tôi suy luận là không | R3 |
| OP-14 | pycrate và CryptoMobile có sẵn hàm dẫn xuất key khi đổi giữa EPS và 5GS không | Đọc mã; nếu không, dùng key ở mức 3 | R3 |
| OP-15 | Lab cho roaming, và cho NSSAAF cùng NSACF | Tra cứu và thử; nếu không, trace thật | R4 |
| OP-16 | Bản Wireshark được pin lúc đó có tự mở được EAP-5G và NAS trên TCP trong tunnel không | Kiểm danh sách field và thử; nếu có, bỏ bước tách tương ứng | R4 |
| OP-17 | Lấy key của IKE SA và của tunnel từ N3IWF và UE của lab bằng cách nào; cấu hình mã hoá null được không | Thử trong lab | R4 |
| OP-18 | Mức hoàn chỉnh của ePDG và client SWu mã nguồn mở; công cụ lab cho TNGF | Thử; tra cứu | R4 |
| OP-19 | Quy tắc dựng key của ESP trên Gm từ hai key của phiên, cho từng thuật toán | Đối chiếu TS 33.203; thử trên trace lab | R5 |
| OP-20 | Có cần giữ và bóc vỏ SIP nằm trong GTP-U ở stage S1 không | Xét khi biết điểm bắt mà Anh có | R5 |
| OP-21 | Lab cho charging: hệ thống charging online và CHF | Tra cứu và thử; nếu không, trace thật | R5 |
| OP-22 | Lab VoLTE chạy được với UE giả lập, hay cần điện thoại và SIM lập trình được | Thử | R5 |

Theo Bảng G5-2, bốn điểm đầu phải đóng ở R0, và đó là lý do R0 tồn tại. OP-01 và OP-02 quan trọng nhất: chúng quyết định liệu các chương C.3 đến C.5 có đứng vững trên bản Wireshark thật của dự án hay không. Tôi chờ đợi chúng đứng vững ở phần lớn, và có khác biệt ở chi tiết, ví dụ một tên field đổi giữa hai dòng. Script sinh danh mục của Phụ lục Z.1 được viết để bắt đúng loại khác biệt đó.

Mười ba điểm cuối thuộc band F, và có chung một mẫu: câu hỏi là "có lab cho miền này không", và câu trả lời dự phòng là "trace thật". Chúng không chặn thiết kế; chúng chặn bằng chứng.

### G.5.3 Quyết định chờ duyệt

Mục này liệt kê các lựa chọn mà chỉ Anh đóng được. Với mỗi lựa chọn, tôi nêu đề xuất của mình, để Anh có một điểm bắt đầu; đề xuất đó không phải là quyết định.

Bảng G5-3 liệt kê chúng. Cách đọc: cột "Cần trước" là thời điểm muộn nhất mà quyết định còn kịp; sau thời điểm đó, một hạng mục của Bảng G4-2 bị chặn hoặc phải làm lại.

**Bảng G5-3 – Quyết định chờ duyệt**

| Mã | Quyết định | Đề xuất của tôi | Cần trước | Nguồn |
|---|---|---|---|---|
| PD-01 | Quyền xem pack `pseudonymized`: mở trong mạng nội bộ, hay đòi đăng nhập | **Anh đã chốt** ngày 2026-12-30: mặc định đòi đăng nhập; máy chỉ có trace lab được đặt `open` | Đã đóng | Bảng G1-3 |
| PD-02 | Bản quyền của Message Spec Catalog: dùng nội bộ, xin phép, hay thu hẹp tab Spec | Chờ ý kiến pháp lý; trong lúc chờ, dùng nội bộ | R1 xuất bản | Bảng D5-8 |
| PD-03 | Bố cục của bản đồ Home: hai thành phố, vị trí node, hành trình | **Anh đã chốt** ngày 2026-12-31: HSS và PCRF ở giữa, còn lại như chương D.2 | Đã đóng | D.2.1, D.2.2 |
| PD-04 | Mục tiêu QR-02 sau số đo của R0: giữ, hay sửa | **Anh đã chốt** ngày 2026-12-29: giữ 10 phút cho 1 GB, đạt trong R1 | Đã đóng ở cổng G0 | C.4.6 |
| PD-05 | Kết cục lỗi có màn hình riêng, hay là pack khác của cùng biến thể | Là pack khác của cùng biến thể, theo X-9 | Đầu R2 | C.7.9, C.8.6 |
| PD-06 | Cách giữ khoá riêng của Key Store: file trên máy chủ, hay kho bí mật của tổ chức | **Anh đã chốt** ngày 2026-12-29: file, với ba điều kiện vận hành, cho R0 đến R2 | Đã đóng ở cổng G0 | Bảng G1-5 |
| PD-07 | Nơi neo audit log | Hệ thống thu log của tổ chức nếu có; nếu không, biên bản sao lưu | R2 | G.1.4 |
| PD-08 | Luật hai người: bật, hay tắt cho nhóm nhỏ | **Anh đã chốt** ở D-5: tắt; chỉ một admin duyệt nội dung và pack | Đã đóng ngày 2026-12-25 | C.8.5, G.1.2 |
| PD-09 | Hex qua MCP: không bao giờ, hay cho Admin bật theo token | Có tham số, tắt theo mặc định | R2 | E.7.4 |
| PD-10 | Các giới hạn của kết quả tool, và các ngưỡng của deviation engine | Giá trị khởi đầu ở Bảng E7-4 và mục C.11.3; chỉnh sau khi thử | Sau lần thử đầu của R2 | E.7.4, C.11.3 |
| PD-11 | Các mức độ chính xác và tiêu chí nghiệm thu | Bảng G3-5 và Bảng G3-8. Phần của R1: **Anh đã chốt** ngày 2026-12-29 | R1: đã đóng ở cổng G0. R2 trở đi: trước release tương ứng | G.3.3, G.3.6 |
| PD-12 | Mục tiêu sao lưu: mất tối đa bao nhiêu, phục hồi trong bao lâu | **Anh đã chốt** ngày 2026-12-29: mất tối đa một ngày, phục hồi trong một ngày làm việc | Đã đóng ở cổng G0 | G.2.4 |
| PD-13 | Trình duyệt đích | **Anh đã chốt** ngày 2027-01-01: hai bản mới nhất của trình duyệt nền Chromium và của Firefox | Đã đóng | G.3.5 |
| PD-14 | Tám việc tổng quát hoá của lõi, gồm cả dạng mã biến thể của Extension Pack | Làm ở R2, như Bảng F1-4 | Giữa R2 | F.1.2 |
| PD-15 | Trường `extends` ở cấp biến thể | Thêm vào lược đồ cùng lúc với PD-14 | Giữa R2 | F.6.3 |
| PD-16 | Story, số case và danh sách biến thể của từng pack trong bảy pack, theo X-4 | 27 case và 41 biến thể, như band F | Trước release của pack | Bảng F1-5 |
| PD-17 | Kết cục từ chối của slicing là biến thể riêng, khác cách làm của lõi | Biến thể riêng | Trước R4 | F.3.4 |
| PD-18 | Các mã lý do mới: `n32_prins`, `ipsec_no_key` | Thêm cùng pack tương ứng | Trước R4 | F.3.2, F.4.3 |
| PD-19 | Mục tiêu độ trễ của live: 5 giây ở phân vị 95 | Giữ làm mục tiêu; xác nhận sau số đo | R3 | C.10.4 |
| PD-20 | Thứ tự của R3 đến R5 | Như Bảng 6 của ASB-PSIM-001; đổi được | Cổng sau R2 | G.4.1 |

Theo Bảng G5-3, bảy quyết định đã đóng: PD-01, PD-03, PD-08, PD-13, và ba quyết định của cổng G0 là PD-04, PD-06 và PD-12. PD-11 đã đóng phần của R1. Mười ba quyết định còn lại, tính cả PD-11, không cần cùng lúc. Hình G5-2 xếp chúng theo thời điểm. Cách đọc: mỗi ô là một mốc; các mã trong ô là quyết định cần có trước mốc đó.

**Hình G5-2 – Quyết định theo mốc của lộ trình**

```mermaid
flowchart LR
  M0["Cổng G0, đã đóng:<br/>PD-04, PD-06, PD-12"]
  M1["Trước khi R1 xuất bản:<br/>PD-02"]
  MD["Đã đóng trong R1:<br/>PD-01, PD-03, PD-13"]
  M2["Trong R2:<br/>PD-05, PD-07, PD-09, PD-10, PD-14, PD-15"]
  M3["Cổng sau R2:<br/>PD-16, PD-20"]
  M4["Theo từng release sau:<br/>PD-17, PD-18, PD-19"]
  MX["Trước mỗi release:<br/>PD-11"]
  M0 --> MD
  MD --> M1
  M1 --> M2
  M2 --> M3
  M3 --> M4
  MX -.-> M1
  MX -.-> M2
  MX -.-> M4
```

Theo Hình G5-2, ba quyết định cần sớm nhất đã đóng ở cổng G0, và PD-01, PD-03 cùng PD-13 đã đóng trong R1. Quyết định nặng nhất còn lại của R1 là PD-02. Nó chặn việc xuất bản, không chặn việc làm: nhóm làm được toàn bộ R1 trước khi nó được đóng, nhưng không đưa được kết quả tới người xem.

PD-16 là quyết định lớn nhất về phạm vi còn lại. Bảy story của band F là đề xuất của tôi, theo X-4. Anh có thể duyệt, sửa, hoặc bỏ từng pack; mỗi lựa chọn đổi trực tiếp các dòng X1 đến X10 của Bảng G4-2.

Còn hai quyết định Anh đã đóng mà thiết kế chi tiết làm lộ thêm một khía cạnh; tôi nêu chúng để Anh biết, không để mở lại. X-8, chọn model theo loại trace: ứng dụng không kiểm được bằng kỹ thuật model nào đang ở đầu kia, nên luật này được thực thi bằng lời khai và audit, như mục C.9.5 đã nói thẳng. X-10, không có panel AI trong Studio: Studio vẫn có hai thứ phục vụ MCP, là trang cấp token và nút chép mã, theo mục E.7.6.

### G.5.4 Việc cần Owner cung cấp

Mục cuối liệt kê những thứ cụ thể mà dự án cần từ Anh, hoặc từ tổ chức của Anh. Chúng khác các quyết định ở mục trước: đây không phải là lựa chọn, mà là đầu vào.

Bảng G5-4 liệt kê chúng. Cách đọc: cột "Để làm gì" nối mỗi đầu vào với hạng mục cần nó.

**Bảng G5-4 – Việc cần Owner cung cấp**

| Mã | Đầu vào | Để làm gì | Khi |
|---|---|---|---|
| OW-01 | Một đối chiếu pháp lý về dữ liệu cá nhân: quy định áp dụng cho việc giữ và xử lý trace có định danh thuê bao trong tổ chức của Anh | Xác nhận, hoặc sửa, thiết kế của chương C.9 và G.1; chương đó là thiết kế kỹ thuật, không phải tuyên bố tuân thủ | Trước khi nhận trace thật đầu tiên |
| OW-02 | Các thời hạn giữ: trace, key, pack, audit log, bản sao lưu | Thay các giá trị đề xuất ở Bảng G2-4 | Bản cài đặt đầu |
| OW-03 | Ý kiến pháp lý về bản quyền nội dung của 3GPP, và về việc dùng mười một case có nguồn từ Netmanias | Đóng PD-02; ràng buộc CR-04 | Trước khi R1 xuất bản |
| OW-04 | Trace thật theo Q9, bắt đầu với các biến thể P1; kèm Topology Map và cho biết điểm bắt | Golden trace; pack bằng chứng; số đo độ chính xác | Từ R0 |
| OW-05 | Key cho các trace đó: key NAS ở một trong ba mức, và key log của SBI | Giải mã ở R2 | Đầu R2 |
| OW-06 | Trace cho các chỗ trống của lab, và về sau cho từng miền mở rộng | Đóng OP-06 và các điểm mở của band F | R2, rồi theo pack |
| OW-07 | Hạ tầng: máy chủ theo Bảng G2-5; IdP; kho Git có CI; đích sao lưu; đường đưa image vào | Bản cài đặt | Cuối R0 |
| OW-08 | Hạ tầng lab của Phụ lục Z.4 | Trace lab | Giữa R0 |
| OW-09 | Người: người biên soạn, chuyên gia duyệt, và người giữ khoá dự phòng của Key Store | Vai ở Bảng G4-4; điều kiện của PD-06 | R1 |
| OW-10 | AI client mà tổ chức dùng, và cho biết có model cục bộ hay không | Hạng mục A1; đóng OP-09; áp dụng X-8 | Giữa R2 |
| OW-11 | Quyết định về số liệu sử dụng của thuê bao trong pack của miền charging | Tuỳ chọn làm tròn ở mục F.6.3 | Trước R5 |

Theo Bảng G5-4, OW-01 đứng đầu vì một lý do. Thiết kế đã đặt nhiều biện pháp bảo vệ dữ liệu thuê bao: bí danh theo mặc định, privacy filter ở mọi lối ra, hạn giữ, audit. Nhưng các biện pháp đó được chọn theo phán đoán kỹ thuật về điều hợp lý, không theo một văn bản pháp luật cụ thể. Tôi không biết quy định nào áp dụng cho tổ chức của Anh, và tôi không phải là người tư vấn pháp lý. Một người có chuyên môn cần đọc chương C.9 và G.1 trước khi trace thật đầu tiên vào hệ thống. Nếu họ đòi thêm điều gì, ví dụ một thời hạn giữ ngắn hơn hoặc một lớp phê duyệt nữa, thiết kế có chỗ cho điều đó: các thời hạn là cấu hình, và các lối ra đã được liệt kê hết ở Bảng C9-5.

OW-04 là đầu vào chi phối lịch nhiều nhất, như mục G.4.3 đã nêu. Tôi đề xuất coi việc xin trace là một hạng mục có người chịu trách nhiệm và có danh sách: Bảng A5-8 nêu điểm bắt tối thiểu của từng case của story lõi, và các bảng nhu cầu trace của band F nêu phần của từng pack.

Tóm lại, chương này chứa hai mươi mốt rủi ro, hai mươi hai điểm mở, hai mươi quyết định mà bảy đã đóng, và mười một việc cần Anh cung cấp. Ba rủi ro lớn nhất nằm ở trace và ở người viết nội dung, không ở phần mềm. Bốn điểm mở phải đóng ở R0. Trong các quyết định còn chờ, PD-02 cần trước lần xuất bản đầu. Việc đầu tiên trong mọi việc là đối chiếu pháp lý về dữ liệu cá nhân. Phụ lục Z.5 tiếp theo, theo thứ tự tạo, liệt kê các nguồn mà bộ tài liệu đã dựa vào.
