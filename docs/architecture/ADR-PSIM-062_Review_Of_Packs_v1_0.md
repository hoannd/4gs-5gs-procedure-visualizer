# ADR-PSIM-062 Quy trình duyệt pack: gửi, trả lại, duyệt và xuất bản

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-062 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-31 |
| Work package | R1-14a (`PSIM-127`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả bảy điểm ngày 2026-12-31 |
| Bản vá của SAD | Chưa làm; văn bản ở Mục 6 |
| Nguồn | SAD-PSIM-001 bản 1.22, mục B.5.3, B.5.5, C.8.5, C.8.6, E.5.6 và G.1.4; ADR-PSIM-014, 026 và 059 |

## 1. Bối cảnh

Trước work package này, `psim publish` vừa duyệt vừa xuất bản trong một lệnh. Hai tên người là hai tuỳ chọn mà lệnh tin ngay, và không có audit. SAD mục C.8.5 đòi một quy trình có hai vai: Trace Custodian gửi, Reviewer trả lại hoặc duyệt, rồi Reviewer xuất bản.

SAD nêu quy trình, nhưng để ngỏ bảy điểm mà mã phải chọn. Tài liệu này nêu bảy điểm đó, cùng lý do của chúng. Owner đã duyệt cả bảy điểm ngày 2026-12-31.

Hình 1 vẽ các trạng thái của một lần duyệt. Cách đọc: mũi tên là một lệnh, và chữ trên mũi tên là tên của lệnh đó.

**Hình 1 - Các trạng thái của một lần duyệt**

```mermaid
stateDiagram-v2
  state "Chưa gửi" as N
  state "submitted" as S
  state "returned" as R
  state "approved, pack đã đóng" as A
  state "Pack published" as P
  state "Pack withdrawn" as W
  [*] --> N
  N --> S : psim review submit
  S --> R : psim review return
  R --> S : psim review submit
  S --> A : psim review approve
  A --> R : psim review return
  A --> P : psim publish
  P --> W : psim pack withdraw
  W --> S : psim review submit
```

Theo Hình 1, chỉ có một đường tới người xem: gửi, duyệt, rồi xuất bản. Đường nào quay lại cũng phải đi qua một lần gửi mới.

## 2. Quyết định

Bảng 1 nêu bảy điểm. Cách đọc: cột "SAD nói" là điều có ở SAD 1.22; cột "Mã đang làm" là quyết định mà Owner đã duyệt.

**Bảng 1 - Bảy quyết định**

| Mã | SAD nói | Mã đang làm |
|---|---|---|
| P-1 | Reviewer duyệt, pack được đóng, rồi Reviewer xuất bản | Hai lệnh riêng. `psim review approve` đóng pack vào Evidence Store. `psim publish <pack>` chỉ chép pack đó cho người xem |
| P-2 | Pack ghi người chuẩn bị; không nói đó là ai | Người chuẩn bị là người gửi. Bảng mới `binding_review` giữ trạng thái, người và thời điểm |
| P-3 | Reviewer đánh dấu từng dòng của Bảng C8-5, và xác nhận từng binding yếu | Lệnh duyệt đòi đủ tám câu trả lời, và tên của từng bước yếu hoặc có mâu thuẫn về vai. Thiếu một điều thì từ chối |
| P-4 | Trả lại đòi một nhận xét | Nhận xét dài 1 đến 500 ký tự và không có mười chữ số liền nhau. Trả lại được cả pack đã duyệt mà chưa xuất bản; pack đó thành `withdrawn` |
| P-5 | Không nêu. ADR-PSIM-059, điểm J-4, cấm xuất bản lại bộ binding của pack đã gỡ | Gửi lại được bộ binding đó. Lần duyệt mới tạo một pack có số mới. Pack cũ không bao giờ quay lại |
| P-6 | `self_approved: true` khi hai danh tính trùng nhau | Trùng mã người hoặc trùng tên đăng nhập đều tính là một người. Lệnh `psim` lấy tên từ `--by`, và mặc định là người dùng của máy |
| P-7 | Không nêu | `psim publish` từ chối một pack khi có pack khác của cùng lần chạy đã được xuất bản sau lúc pack này được duyệt |

Theo Bảng 1, P-1 đến P-4 hiện thực điều SAD đã nêu. P-5 đổi một điểm mà Owner đã duyệt ở ADR-PSIM-059; từ nay P-5 thay điểm đó. P-6 và P-7 là luật mới, nhỏ.

Lý do của các điểm khó thấy:

- **P-1.** Giữa hai lệnh, Reviewer có thể xem thử pack đã đóng, theo mục E.5.6. Một lệnh gộp không có chỗ cho bước đó.
- **P-2.** Khi bộ binding đang chờ duyệt, S7 không ghi lại nó. Nhờ vậy điều Reviewer duyệt đúng là điều Trace Custodian đã gửi. Lệnh gửi cũng đòi S8 đã chạy, vì Reviewer không chạy được stage.
- **P-4.** Nhận xét đi vào audit log, và log đó không xoá được. Vì vậy mã chặn dạng số giống định danh thuê bao.
- **P-5.** J-4 lo rằng một script chạy lại sẽ đưa pack bị lộ dữ liệu trở lại. Với luật mới, chạy lại `psim publish` với pack cũ vẫn bị từ chối. Muốn có pack mới thì một người phải gửi và một người phải duyệt lại từ đầu.
- **P-6.** Lệnh `psim` không đăng nhập, nên chỉ biết tên. Web thì biết mã người. So cả hai để một người dùng cả hai đường vẫn bị nhận ra là tự duyệt.

## 3. Quyền và audit

Mục này nêu ai làm được mỗi việc, và audit ghi gì. Quyền được xét bằng `AccessGuard` của ADR-PSIM-026, nên lần bị từ chối cũng có audit.

Bảng 2 liệt kê bốn việc. Cách đọc: cột "Chi tiết" là phần riêng của mỗi sự kiện, ngoài người làm, vai và thời điểm.

**Bảng 2 - Quyền và audit của bốn việc**

| Việc | Vai | Sự kiện | Chi tiết |
|---|---|---|---|
| Gửi | Trace Custodian | `submit_review` | Không có |
| Trả lại | Reviewer | `return_review` | Nhận xét, ở trường lý do |
| Duyệt | Reviewer | `approve_pack` | Mã pack, `self_approved`, privacy profile, số câu đã trả lời, số bước đã xác nhận |
| Xuất bản | Reviewer | `publish_pack` | Có đặt làm mặc định hay không |

Theo Bảng 2, duyệt pack của chính mình được phép, đúng với quyết định D-5, và luôn để lại `self_approved: true`.

Hình 2 vẽ thứ tự ghi khi duyệt. Cách đọc: đi từ trên xuống.

**Hình 2 - Thứ tự ghi khi duyệt một pack**

```mermaid
sequenceDiagram
    participant A as psim review approve
    participant K as Catalog
    participant E as Evidence Store
    participant L as Audit log
    A->>K: Kiểm quyền, lần gửi, tám câu và các bước yếu
    A->>A: Lọc message, quét tên người, tên node và lý do
    A->>K: Ghi lần duyệt, kèm người và thời điểm
    A->>E: Ghi file của pack
    A->>K: Binding thành approved
    A->>L: Ghi approve_pack
    A->>K: Ghi dòng của pack
```

Theo Hình 2, dòng của pack được ghi sau cùng. Khi lệnh bị ngắt ở giữa, chưa có pack nào để xuất bản. Chạy lại cùng lệnh thì lệnh đi tiếp, và giữ người duyệt cùng thời điểm của lần đầu. Audit luôn được ghi trước bước ghi cuối, ở cả bốn việc. Vì vậy một lần ngắt có thể để lại hai sự kiện giống nhau, nhưng không làm mất sự kiện nào.

## 4. Các phương án khác

Bảng 3 nêu các phương án không chọn. Cách đọc: mỗi dòng là một phương án cho một điểm của Bảng 1.

**Bảng 3 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| P-1 | Giữ một lệnh làm cả hai việc | Không có chỗ để xem thử; R1-21b và R1-21d vẫn cần hai việc riêng |
| P-2 | Người chuẩn bị là người chạy `psim bind` | Lệnh stage không có danh tính; worker chạy thay người dùng |
| P-3 | Một tuỳ chọn "tôi đã xem hết" | Dễ bấm cho qua; audit không nói được Reviewer đã xem gì |
| P-4 | Pack đã duyệt thì không trả lại được | Reviewer thấy lỗi lúc xem thử mà vẫn phải xuất bản rồi gỡ |
| P-5 | Giữ nguyên J-4 | Gỡ nhầm một pack thì phải tạo một bản nội dung mới chỉ để xuất bản lại |
| P-6 | Chỉ so mã người | Một người gửi bằng `psim` rồi duyệt trên web sẽ không bị đánh dấu |
| P-7 | Cho xuất bản, và thay pack mới hơn | `pack.json` đã đóng và ghi sai pack mà nó thay |

Theo Bảng 3, phương án được chọn thường đòi người dùng làm thêm một bước. Đổi lại, audit trả lời được ai đã xem gì.

## 5. Hệ quả và giới hạn

Phần này nêu điều các work package sau cần biết.

- **R1-14b.** `psim pack withdraw`, `psim pack set-default` và `psim content activate` vẫn chưa kiểm vai và chưa ghi audit. Luật một tài khoản Reviewer, `PSIM_FOUR_EYES` và quyền `raw` cũng thuộc R1-14b.
- **R1-21b.** Chưa có lệnh liệt kê các bộ binding đang chờ duyệt. Container `api` chỉ đọc được thư mục dữ liệu, nên duyệt, trả lại và xuất bản phải chạy ở worker.
- **Bộ lọc riêng tư (ADR-PSIM-061).** Bộ lọc chạy trong lệnh duyệt, trước khi lần duyệt được ghi. Khi còn giá trị thật thì lệnh từ chối, và bộ binding vẫn chờ duyệt. Nhãn chỉ có ở lúc xuất bản, nên `psim publish` quét nhãn. Lệnh đó cũng giữ hai chốt chặn pack `raw`. Trace `real` vẫn bị từ chối.
- **Danh tính của `psim`.** Ai vào được máy chủ đều chọn được tên ở `--by`. Audit ghi cách gọi là `cli`, để phân biệt với người đã đăng nhập.
- **Hai câu thiếu dữ liệu.** `psim review show` chưa có chú thích và chưa có Deviation Report để hiện. Với câu 6, nó ghi là không có chú thích. Với câu 8, nó chỉ hiện outcome.
- **Pack cũ.** Pack có trước migration 0009 không có dòng trong `binding_review`. Chúng vẫn hiện và vẫn gỡ được.
- **Hai lần ghi.** Audit và catalog ghi trong hai giao dịch. Mục 3 nêu điều đó có nghĩa gì khi bị ngắt.

Không giới hạn nào ở trên cho phép xuất bản một pack chưa được duyệt.

## 6. Văn bản cần đổi trong SAD

Bảng 4 nêu các câu cần đổi, để người viết bản vá SAD chép vào. Cách đọc: "Thêm" nghĩa là giữ câu cũ và viết câu mới ngay sau nó.

**Bảng 4 - Câu cần đổi trong SAD**

| Điểm | Vị trí | Đổi thành |
|---|---|---|
| P-1 | Mục C.8.6, "Xuất bản bằng CLI", luật thứ nhất | "`psim review submit`, `return` và `approve` làm quy trình của mục C.8.5. `psim publish` chỉ nhận một pack đã duyệt." |
| P-2 | Bảng B5-7 | Thêm dòng: "`binding_review`; khoá `instance_id`, `content_rev`; trạng thái `submitted`, `returned` hoặc `approved`, người gửi, người quyết định, thời điểm, nhận xét, các bước đã xác nhận" |
| P-2 | Mục C.8.5, đoạn "Theo Hình C8-2" | Thêm: "Người gửi là người chuẩn bị. Khi bộ binding đang chờ duyệt, S7 không ghi lại nó." |
| P-2 | Bảng G1-4 | Thêm dòng "Gửi bộ binding để duyệt": chỉ Trace Custodian. Đổi "Duyệt và xuất bản pack" thành "Trả lại, duyệt và xuất bản pack" |
| P-3 | Mục C.8.5, quy tắc 2 | Thêm: "Binding có mâu thuẫn về vai cũng phải được xác nhận riêng." |
| P-4 | Mục C.8.5, sau quy tắc 4 | Thêm: "Trả lại đòi một nhận xét. Pack đã duyệt mà chưa xuất bản cũng trả lại được; pack đó thành `withdrawn`." |
| P-4 | Hình B5-2 | Đổi nhãn "mở lại để sửa" thành "Reviewer trả lại" |
| P-5 | Mục C.8.6, đoạn "Gỡ một pack", và câu tương ứng của ADR-PSIM-059, J-4 | "Bộ binding của pack đã gỡ có thể được gửi duyệt lại. Lần duyệt mới tạo một pack có số mới." |
| P-5 | Hình B5-2 | Thêm mũi tên từ `superseded` về `draft`: "gửi duyệt lại sau khi gỡ" |
| P-6 | Mục C.8.5, quy tắc 1 | Thêm: "Hai danh tính trùng khi mã người trùng, hoặc khi tên đăng nhập trùng." |
| P-7 | Mục C.8.6, đoạn "Xuất bản" | Thêm: "Pack bị từ chối khi một pack khác của cùng lần chạy đã được xuất bản sau lúc nó được duyệt." |

Theo Bảng 4, phần lớn là câu thêm. Chỉ P-5 thay một điều đã duyệt trước đó.
