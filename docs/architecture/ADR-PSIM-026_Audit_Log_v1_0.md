# ADR-PSIM-026 Audit log và chuỗi hash

| Trường | Giá trị |
|---|---|
| Document ID | ADR-PSIM-026 |
| Version | 1.0 |
| Status | Approved |
| Date | 2026-12-29 |
| Work package | R1-03b (`PSIM-87`) |
| Prepared By | Author Agent (Claude) |
| Approver | Platform Architect (Hoan), duyệt cả bảy điểm ngày 2026-12-29 |
| Bản vá của SAD | Gom chung với các bản vá khác của R1; văn bản ở Bảng 6 |
| Nguồn | SAD-PSIM-001 bản 1.18, mục G.1.4; IMP-PSIM-001 bản 1.4, W-7 ở Bảng 39 và Bảng 42 |

## 1. Bối cảnh

Audit log trả lời câu hỏi "ai đã làm gì với trace này". Mục G.1.4 của SAD nêu các trường của một sự kiện, và ba lớp chống sửa: chỉ thêm, chuỗi hash, và điểm neo ở bên ngoài. IMP-PSIM-001 đưa chuỗi hash từ R2 về R1 (W-7), và đòi một ADR. Lý do của W-7: khi thêm chuỗi về sau, các dòng cũ không có hash.

Khi viết mã, có bảy điểm mà SAD để ngỏ. Tài liệu này ghi bảy điểm đó. Owner đã duyệt cả bảy điểm ngày 2026-12-29. Cách tìm ra: tôi viết mã theo chữ của SAD, rồi thử sửa từng cột của một dòng trên PostgreSQL thật. Mỗi chỗ phải chọn thành một điểm ở đây.

Hình 1 vẽ đường đi của một sự kiện. Cách đọc: đi từ trên xuống; mã A là điểm ở Bảng 1.

```mermaid
flowchart TD
    U["Use case hỏi AccessGuard. A-7"] --> Q{"Vai có được phép?"}
    Q -->|"Không"| D["Sự kiện có result là denied"]
    Q -->|"Có"| W["Use case làm việc, rồi ghi sự kiện"]
    D --> L["Chờ khoá của chuỗi. A-2"]
    W --> L
    L --> P["Đọc số thứ tự và hash của dòng cuối"]
    P --> H["Tính hash của dòng mới. A-1"]
    H --> T["Thêm dòng. Trigger chặn mọi lệnh sửa và xoá. A-3"]
    T --> V["psim audit verify đi dọc chuỗi. A-6"]
```

**Hình 1 - Đường đi của một sự kiện vào audit log**

Hình 1 cho thấy hai loại sự kiện dùng chung một đường ghi. Vì vậy một lần từ chối được bảo vệ như một lần thành công.

## 2. Quyết định

Bảng 1 nêu bảy điểm. Cách đọc: cột "Mã đang làm" là điều đã duyệt; cột cuối cho biết đổi về sau có dễ không.

**Bảng 1 - Bảy điểm đã duyệt**

| Mã | SAD nói | Mã đang làm | Đổi về sau |
|---|---|---|---|
| A-1 | Hash tính trên nội dung cùng hash trước đó. Không nêu các byte | SHA-256 trên dòng `psim-audit-v1`, rồi JSON chuẩn RFC 8785 của mọi trường, gồm `seq` và `prev_hash`. Trường trống thì vắng mặt | Khó: đổi cách tính thì log cũ báo sai |
| A-2 | Sự kiện được ghi tuần tự. Không nêu cách | Mỗi lần ghi giữ một advisory lock của PostgreSQL tới hết transaction. Số thứ tự là số của dòng cuối cộng một, nên không có lỗ | Dễ |
| A-3 | Tài khoản của `api`, `worker` và `psim mcp` chỉ được thêm và đọc | Thêm một trigger chặn `UPDATE`, `DELETE` và `TRUNCATE` với mọi tài khoản, kể cả superuser. Tài khoản riêng vẫn làm ở R1-03e | Dễ |
| A-4 | Bảng G1-6 không có chỗ cho `self_approved`, và cho các trường riêng của MCP ở Bảng E7-9 | Thêm cột `details`: các cặp tên và giá trị là chữ, số nguyên hoặc đúng sai. Cột này nằm trong hash. Chỉ chứa mã | Khó hơn khi đã có sự kiện |
| A-5 | Sự kiện không chứa định danh thuê bao. `reason` do người dùng tự nhập | Từ chối `reason` có mười chữ số liền nhau, hoặc dài hơn 500 ký tự | Dễ |
| A-6 | `psim audit verify` báo chỗ gãy | Lệnh báo số của đúng dòng bị sửa, không báo lây sang dòng sau. Dòng cuối của đầu ra là điểm neo `<seq>:<hash>`. Option `--anchor` so log với một điểm neo cũ | Dễ |
| A-7 | Mọi lần từ chối sinh một sự kiện. Không context nào được import context khác | Một lớp `AccessGuard` ở gói mới `psim_core/policy/`, dùng chung cho mọi use case. Từ chối thì ghi `denied` với tên của việc bị từ chối. Không ghi được log thì thao tác báo lỗi | Dễ |

Theo Bảng 1, A-1 và A-4 đáng đọc kỹ nhất, vì chúng cố định dạng của mọi sự kiện từ dòng đầu tiên. Năm điểm còn lại đổi được mà không chạm vào log cũ.

**Vì sao trường trống phải vắng mặt (A-1).** Khi một bản sau thêm một cột mới, các dòng cũ có giá trị trống ở cột đó. Trường trống không vào hash, nên hash của các dòng cũ vẫn đúng.

**Ví dụ để kiểm (A-1).** Bảng 2 nêu một sự kiện đầu tiên của log. Cách đọc: mỗi dòng là một trường của JSON. Phép thử `test_audit.py` giữ đúng giá trị hash này.

**Bảng 2 - Một sự kiện và hash của nó**

| Trường | Giá trị |
|---|---|
| `seq`, `prev_hash` | `1`, `null` |
| `at` | `2026-12-29T12:00:00.120000Z`; luôn là giờ UTC, với sáu chữ số sau dấu chấm |
| `actor`, `actor_role`, `actor_method` | `custodian01`, `trace_custodian`, `oidc` |
| `action`, `result` | `upload_trace`, `ok` |
| `object_kind`, `object_id` | `trace`, `sha256:3f9a0c11d2e7c88f7210ce4e1e9294b5741c16431e30533bb5fe097ae01d0ae0` |
| `reason` | `trace của phòng lab` |
| `origin_address`, `session_id` | `192.0.2.7`, `s-1` |
| `details` | `{"files": 2, "lab": true}` |
| `hash` | `e6322cb7f2fc4b13d9aa4490ac75beccec43b2559c2a6831a110b895fdc6694c` |

Theo Bảng 2, `seq` và `prev_hash` luôn có mặt, kể cả khi `prev_hash` là `null` ở dòng đầu. Một người có thể tính lại hash này bằng bất kỳ công cụ nào, không cần mã của PSIM.

## 3. Lệnh kiểm nói được gì

Mục này nêu mỗi kiểu tấn công cho ra kết quả nào, vì chuỗi hash không thấy được mọi thứ. Bảng 3 đi từ nhẹ đến nặng. Cách đọc: mọi dòng đều có phép thử, và cả năm đòi quyền của chủ bảng.

**Bảng 3 - Kiểu tấn công và kết quả của `psim audit verify`**

| Kiểu tấn công | Không có điểm neo | Có điểm neo ở ngoài |
|---|---|---|
| Sửa một byte ở bất kỳ cột nào ngoài số thứ tự | Báo đúng dòng đó | Như bên trái |
| Sửa một dòng, rồi tính lại hash của nó | Báo dòng kế tiếp không nối được | Như bên trái |
| Xoá một dòng ở giữa | Báo thiếu dòng trước số kế tiếp | Như bên trái |
| Xoá các dòng cuối | **Không thấy** | Báo dòng của điểm neo không còn |
| Viết lại cả chuỗi | **Không thấy** | Báo dòng của điểm neo đã khác |

Theo Bảng 3, hai dòng cuối là lý do phải có điểm neo. Một trường hợp riêng: sửa đúng dòng cuối cùng rồi tính lại hash của nó cũng chỉ lộ khi có điểm neo. R1-04a sẽ ghi điểm neo vào biên bản sao lưu. Trước R1-04a, chuỗi hash chỉ lộ các thay đổi ở ba dòng đầu.

## 4. Phương án khác

Bảng 4 nêu phương án khác của các điểm có lựa chọn thật.

**Bảng 4 - Phương án khác**

| Mã | Phương án khác | Vì sao không chọn |
|---|---|---|
| A-1 | Tính hash bằng hàm trong PostgreSQL | Người kiểm log phải tin chính database đang bị kiểm |
| A-2 | Khoá cả bảng | PostgreSQL đòi quyền sửa hoặc xoá cho loại khoá này, trái với A-3 |
| A-3 | Chỉ dùng tài khoản riêng | Lệnh `psim` và migration chạy bằng tài khoản chủ bảng, nên một lỗi ở đó vẫn sửa được log |
| A-4 | Thêm một cột cho mỗi loại sự kiện | Mỗi work package sau đều cần một migration cho audit |
| A-5 | Cho nhập tự do, và nhắc người dùng | Không ai xoá được một sự kiện, nên một IMSI đã ghi sẽ ở lại |
| A-7 | Mỗi use case tự bắt lỗi và ghi | Một use case quên bắt lỗi thì mất dấu vết |

Theo Bảng 4, phần lớn phương án khác đơn giản hơn lúc đầu, nhưng để lại một chỗ hở trong log. A-5 có một giá phải trả: một lý do hợp lệ có số dài, ví dụ số phiếu mười chữ số, cũng bị từ chối.

## 5. Phần chưa làm

Phần ghi và phần kiểm đã xong, nhưng chưa thao tác nào của người dùng sinh sự kiện. Bảng 5 nêu phần còn lại. Cách đọc: cột cuối là work package sẽ làm.

**Bảng 5 - Phần chưa làm**

| Phần | Hệ quả bây giờ | Làm ở |
|---|---|---|
| Use case gọi `AccessGuard`; người gọi thật từ token | Log còn trống | R1-03c |
| Tài khoản database riêng cho `api` và `worker` | Chỉ trigger bảo vệ log | R1-03e |
| Điểm neo trong biên bản sao lưu | Hai dòng cuối của Bảng 3 | R1-04a |
| Sự kiện của lệnh `psim`, với tài khoản dịch vụ và tên người dùng hệ điều hành | Lệnh `psim` chưa để lại dấu vết | Chưa xếp; đề xuất làm cùng R1-14a |
| Xoá sự kiện quá 5 năm, theo Bảng G2-4 | Trigger chặn việc này, và chuỗi phải bắt đầu ở dòng 1 | Chưa xếp; chưa cần trước năm 2031 |

Một giới hạn khác: thao tác và sự kiện của nó nằm ở hai transaction. Nếu máy dừng đúng giữa hai lần ghi, thao tác có thể đã xong mà không có sự kiện. Theo Bảng 5, hai việc chưa xếp cần được đưa vào một work package.

## 6. Văn bản cần vá trong SAD

Pull request này không sửa SAD. Bảng 6 ghi đủ văn bản để người làm bản vá chép vào. Cách đọc: cột "Chỗ" chỉ mục trong bản 1.18; cột "Văn bản mới" là câu cần thêm hoặc thay.

**Bảng 6 - Văn bản cần vá trong SAD**

| Mã | Chỗ | Cách đổi | Văn bản mới |
|---|---|---|---|
| A-1 | G.1.4, cuối lớp "Chuỗi hash" | Thêm hai câu | Hash là SHA-256 trên dòng `psim-audit-v1` và JSON chuẩn RFC 8785 của mọi trường, gồm `seq` và `prev_hash`; trường trống thì vắng mặt. Ví dụ tính sẵn nằm ở ADR-PSIM-026, Bảng 2. |
| A-2 | G.1.4, đoạn "Chuỗi hash đòi các sự kiện được ghi tuần tự" | Thêm một câu | Mỗi lần ghi giữ một advisory lock tới hết transaction, nên các dòng nối thành một chuỗi không có lỗ. |
| A-3 | G.1.4, cuối lớp "Chỉ thêm" | Thêm một câu | Một trigger còn từ chối `UPDATE`, `DELETE` và `TRUNCATE` với mọi tài khoản; muốn tắt nó phải là chủ của bảng. |
| A-4 | Bảng G1-6, trước dòng `prev_hash`, `hash` | Thêm một dòng | `details`: các trường riêng của một loại sự kiện, ví dụ `self_approved`; chỉ chứa mã, số và đúng sai. |
| A-4 | Bảng B5-7, dòng `audit_event` | Thay cột "Nội dung" | Ai làm gì, khi nào, trên đối tượng nào, theo Bảng G1-6; `event_id` là `seq` của bảng đó |
| A-5 | G.1.4, đoạn sau Bảng G1-6 | Thêm một câu | `reason` có mười chữ số liền nhau bị từ chối, vì không ai xoá được một định danh đã ghi vào log. |
| A-6 | G.1.4, cuối lớp "Neo ra ngoài" | Thêm một câu | `psim audit verify` in ra điểm neo hiện tại, và nhận một điểm neo cũ qua option `--anchor`. |
| A-7 | Bảng B4-2 | Thêm một dòng | `ForStoringAuditEvents`; ghi và đọc audit log; PostgreSQL; —; Chung |
| A-7 | Bảng B4-3 và cây ở B.4.3 | Thêm một dòng | `psim_core.policy`: được import `psim_core.model` và `psim_core.ports`; không được import context, adapter, framework web, driver database. Mọi context được import nó |

Theo Bảng 6, bản vá chạm ba part: B04, B05 và G01. Số port trong đoạn sau Bảng B4-2 cũng tăng thêm một; người làm bản vá cần đếm lại vì các ADR khác của R1 cũng có thể thêm port.
