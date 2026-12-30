# ADR-PSIM-061 Bật bộ lọc riêng tư khi xuất bản và ở log

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-061 |
| Version | 1.0 |
| Status | Proposed |
| Date | 2026-12-30 |
| Work package | R1-13d (`PSIM-126`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), chưa duyệt |
| Bản vá của SAD | Chưa làm; văn bản ở Mục 6 |
| Nguồn | SAD-PSIM-001 bản 1.22, mục B.4.5, B.7.2, C.9.3, C.9.5 và G.1; ADR-PSIM-014 (U-7), 032, 054, 055, 057, 059 |

## 1. Bối cảnh

Bộ lọc riêng tư đã có đủ hai lớp từ R1-13c, nhưng chưa bước nào của pipeline gọi nó. Pack của trace lab vẫn ra cho người xem với giá trị thật, theo ngoại lệ U-7 của ADR-PSIM-014. Ngoại lệ đó hết hạn ở work package này. SAD nêu đích đến, nhưng để ngỏ bảy điểm về cách đi tới đó. Tài liệu này nêu cách mã đang làm ở bảy điểm.

Hình 1 vẽ đường của dữ liệu từ message tới người xem. Cách đọc: đi từ trái sang phải; mỗi hình thoi là một chỗ có thể dừng.

**Hình 1 - Các chốt kiểm từ message tới người xem**

```mermaid
flowchart LR
    MSG["Message của pack, giá trị thật"] --> F1["Lớp một: thay giá trị"]
    F1 --> F2{"Lớp hai: còn giá trị thật trong message?"}
    F2 -->|"Còn"| STOP["Dừng, không có pack"]
    F2 -->|"Hết"| T{"Nhãn, tên người, tên node, lý do có giá trị thật?"}
    T -->|"Có"| STOP
    T -->|"Không"| PACK["Pack pseudonymized"]
    PACK --> G{"Pack hoặc danh sách còn raw?"}
    G -->|"Có"| STOP
    G -->|"Không"| PUB["Thư mục publish"]
    PUB --> WEB["Người xem"]
```

Theo Hình 1, không có đường nào từ message tới người xem mà không qua bộ lọc. Mọi chốt đều dừng lệnh, thay vì cảnh báo rồi đi tiếp.

## 2. Quyết định

Bảng 1 nêu bảy điểm. Cách đọc: cột "SAD nói" là điều có ở SAD 1.22; cột "Mã đang làm" là đề xuất, và chỉ thành quyết định khi Owner duyệt.

**Bảng 1 - Bảy điểm cần duyệt**

| Mã | SAD nói | Mã đang làm |
|---|---|---|
| M-1 | Mặc định là `pseudonymized`; Reviewer có quyền thì chọn được `raw` | `psim publish` luôn lọc và không có tuỳ chọn `raw`. Tuỳ chọn đó tới cùng API có kiểm vai ở R1-14b |
| M-2 | Ngoại lệ `raw` hết hiệu lực khi R1-13 xong. Không nêu việc của máy đang có pack `raw` | Còn pack `raw` trong danh sách thì `psim publish` từ chối và nêu mã pack cần gỡ. Web, bản tĩnh và gói phát hành cũng từ chối pack `raw` |
| M-3 | Lớp hai quét nhãn và byte của message | Quét thêm nhãn của pack, tên người soạn và người duyệt, tên node, và lý do của từng bước |
| M-4 | Trace thật ra được khi đã có bộ lọc | Trace `real` vẫn bị từ chối, tới khi R1-24a nhận trace thật đầu tiên |
| M-5 | Không nêu cách làm khi mất bí mật của trace. ADR-PSIM-054 đòi một lệnh có lý do và có audit | Mất bí mật thì `psim publish` dừng. Lệnh mới `psim key renew-pseudonyms <trace_id> --reason=<lý do>` tạo bí mật khác. Trace còn bí mật thì lệnh từ chối |
| M-6 | Kiểm log bằng luật tĩnh và bằng một phép thử trên trace golden | Ba lớp bảo vệ, nêu ở Bảng 2. Lớp thứ hai là phần thêm |
| M-7 | Không nêu bí mật nào dùng trong phép thử golden | Phép thử đặt một bí mật cố định trong mã test, để kết quả giống nhau ở mọi lần chạy |

Theo Bảng 1, M-1, M-2 và M-4 đổi điều người dùng làm được. M-3 và M-6 thêm chỗ kiểm. Hai điểm còn lại là công cụ.

Bảng 2 nêu ba lớp bảo vệ của log. Cách đọc: mỗi dòng là một lớp, từ lúc viết mã tới lúc chạy thật.

**Bảng 2 - Ba lớp bảo vệ của log**

| Lớp | Lúc nào | Việc làm |
|---|---|---|
| Luật tĩnh | `make check` | `check_log_calls.py` chỉ cho các tham số an toàn, như mã lỗi và mã job. Tham số lạ làm lệnh trượt |
| Che số dài | Lúc ghi một dòng | Một số đứng riêng có từ 11 chữ số được thay bằng `<number>`. IMSI và IMEI luôn dài như vậy |
| Quét log | `make test-golden`, `make e2e` | Đọc log của mọi lệnh ở mức DEBUG, và log của container api, worker, proxy. Tìm định danh của SIM thử bằng lớp hai |

Theo Bảng 2, luật tĩnh chặn lỗi của mã PSIM, còn che số dài chặn cả dòng log của thư viện bên ngoài. Phép quét cho biết hai lớp kia có đủ hay không.

Lý do của các điểm khó thấy:

- **M-1.** Pack `raw` chỉ có ích khi có đường xem riêng, có kiểm vai và có audit. Đường đó chưa có, nên một tuỳ chọn bây giờ chỉ tạo ra pack không ai mở được.
- **M-2.** Lệnh không tự gỡ pack cũ, vì gỡ pack là quyết định của một người. Pack đã gỡ không xuất bản lại được với cùng bộ binding, theo J-4 của ADR-PSIM-059, nên cần bind lại với một bản nội dung khác.
- **M-3.** Người duyệt tự gõ nhãn và lý do. Một IMSI chép vào nhãn sẽ ra tới mọi người xem dù message đã sạch. Lệnh nêu chỗ và loại giá trị, không nêu giá trị.
- **M-4.** SAD để R1-24a kiểm toàn bộ đường của trace thật: quyền, audit và lệnh xoá. Mở sớm chỉ một chốt làm mất ý nghĩa của các chốt kia.

## 3. Kết quả đo

Mục này nêu bằng chứng cho điều kiện nghiệm thu của Bảng 45 trong IMP. Mọi số đến từ lệnh chạy trên máy cloud ngày 2026-12-30, với Wireshark của bản pin.

Bảng 3 nêu kết quả. Cách đọc: mỗi dòng là một phép kiểm và điều nó tìm thấy.

**Bảng 3 - Kết quả kiểm**

| Phép kiểm | Phạm vi | Kết quả |
|---|---|---|
| `make lab-evidence` | Hai pack của 4g/3a và 5g/3a | Cả hai là `pseudonymized` |
| `make test-golden`, file của pack | Mọi file trong thư mục publish của năm trace lab, cả chữ lẫn byte | Không có định danh nào của SIM thử |
| `make test-golden`, log | Log của mọi lệnh trên mọi trace golden | Không có định danh nào của thuê bao |
| `make e2e`, log | 255 dòng log của api, worker và proxy | 0 dòng có giá trị thật |

Theo Bảng 3, điều kiện nghiệm thu đạt. Phép thử file dùng hai cách tìm độc lập: lớp hai của bộ lọc, và một phép tìm riêng các số đầu của IMSI và IMEI thử, ở dạng chữ, dạng hex và dạng đảo nửa byte. Nó cũng kiểm rằng cùng phép quét tìm thấy SIM trong message chưa lọc, ở bốn trace. Trace 4g/3a là ngoại lệ, vì message của S1 Release không mang định danh nào của UE.

File `expected/evidence.json` của năm trace lab phải đổi theo. Chỉ hai thứ đổi trong mỗi file: `privacy_profile`, và mã băm của các message. Bước, binding, và điểm tin cậy không đổi.

## 4. Các phương án khác

Bảng 4 nêu các phương án không chọn. Cách đọc: mỗi dòng là một phương án cho một điểm của Bảng 1.

**Bảng 4 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| M-1 | Cho `--privacy-profile=raw` ngay | Chưa có API kiểm vai để xem pack đó |
| M-2 | Tự gỡ mọi pack `raw` khi nâng cấp | Người học mất bằng chứng mà không ai quyết định |
| M-2 | Để pack `raw` cũ, chỉ lọc pack mới | Giá trị thật vẫn ở chỗ mọi người đọc được |
| M-3 | Tự thay giá trị thật trong nhãn | Câu của người viết bị đổi nghĩa mà họ không biết |
| M-6 | Chỉ dùng luật tĩnh | Không thấy được log của thư viện bên ngoài |
| M-7 | Bí mật ngẫu nhiên, bỏ mã băm khỏi `expected/` | Mất phép so từng message của pack |

Theo Bảng 4, các phương án khác ít việc hơn, nhưng để lại một chỗ có giá trị thật mà không ai nhìn thấy.

## 5. Hệ quả và giới hạn

Phần này nêu điều người vận hành và các work package sau cần biết.

- **Máy đã có pack `raw`.** Sau khi nâng cấp, web không mở các pack này nữa. Người vận hành gỡ từng pack, rồi xuất bản lại với một bản nội dung mới. Các bước ở `deploy/README.md`.
- **Bí mật mới sau khi mất.** Pack đã xuất bản giữ giá trị giả cũ. Pack mới có giá trị giả khác, nên không so được hai pack theo giá trị giả.
- **Nhãn chỉ có ngày.** Lớp hai tìm giờ kèm ngày, không tìm một ngày đứng riêng như 2026-12-01. Ngày đó có thể cho biết ngày thu trace.
- **Giờ duyệt.** `approved_at` là giờ thật của việc duyệt, không phải giờ của trace, nên không bị dịch.
- **`psim probe`.** Lệnh này in địa chỉ node ra màn hình của người làm Topology Map, theo ADR-PSIM-032. Phép quét log golden vì vậy bỏ qua địa chỉ node, và chỉ tìm định danh thuê bao và địa chỉ của UE.
- **TMSI và số ngắn trong log.** Che số dài không chạm tới số dưới 11 chữ số. Hai lớp còn lại của Bảng 2 lo phần đó.

Giới hạn cần nhớ nhất là nhãn chỉ có ngày, vì nó phụ thuộc vào người gõ nhãn.

## 6. Văn bản cần đổi trong SAD

Bảng 5 nêu các câu cần đổi, để người viết bản vá SAD chép vào khi ADR được duyệt. Cách đọc: "Thêm" nghĩa là giữ câu cũ và viết câu mới ngay sau nó.

**Bảng 5 - Câu cần đổi trong SAD**

| Điểm | Vị trí | Đổi thành |
|---|---|---|
| M-1, M-2 | Mục C.9.3, đoạn "Ngoại lệ có hạn" | Thay cả đoạn: "Ngoại lệ cho pack `raw` của trace lab đã hết từ R1-13d. `psim publish` luôn lọc. Khi danh sách còn pack `raw` của bản cũ, lệnh từ chối cho tới khi pack đó được gỡ." |
| M-2 | Mục B.7.2, đoạn "Pack ở chế độ `raw`" | Bỏ câu cuối, câu dẫn tới ngoại lệ ở mục C.9.3 |
| M-2 | Mục G.1, đoạn "Pack `raw`" | Bỏ câu cuối, câu dẫn tới ngoại lệ ở mục C.9.3 |
| M-3 | Mục C.9.4, cuối đoạn "Hai lớp bảo vệ" | Thêm: "Lớp hai cũng quét nhãn của pack, tên người soạn và người duyệt, tên node và lý do của binding." |
| M-4 | Mục C.9.3, sau đoạn trên | Thêm: "Pack của trace `real` bị từ chối cho tới khi R1-24a xong." |
| M-6 | Mục C.9.5, đoạn về log | Đổi "được kiểm bằng hai cách" thành "được giữ bằng ba cách". Thêm: "Cách thứ ba là lúc ghi log: một số đứng riêng có từ 11 chữ số bị thay bằng `<number>`." |

Theo Bảng 5, phần lớn thay đổi là bỏ ngoại lệ cũ. Lược đồ ở Phụ lục Z.2 không đổi.
