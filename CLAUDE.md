# PSIM — 4G EPS and 5GS Procedures Visualizer

Ứng dụng web visualize và replay procedure của 4G EPS và 5GS từ trace đã ghi. Không phải emulator.
Thiết kế: docs/architecture/SAD-PSIM-001/. Kế hoạch: docs/design/IMP-PSIM-001/ và docs/plans/. Trạng thái: docs/plans/STATUS.md.
Tên và quy ước mã: docs/standards/, file NC-PSIM-001. Chỗ không theo quy ước: docs/exceptions/.

## Phiên cloud
- IMPORTANT: đầu mỗi phiên cloud, chạy `tools/cloud/setup_cloud_environment.sh` ở gốc repo. Script dựng lại gói Python, hook của Git, Node.js và Docker. Chạy lại được nhiều lần.
- Đĩa của máy cloud mất sau phiên. Commit và push lên nhánh của issue sau mỗi phần việc chạy được, và trước khi dừng.
- Trong thread của project, luật quyền và hook ở `.claude/settings.json` KHÔNG có hiệu lực. Tự giữ các luật dưới đây (docs/exceptions/, EXC-013).
- Không đưa trace thật hay key thật lên máy cloud.
- Kho spec của 3GPP: `cp -r /mnt/project-files/psim-specs/ ~/psim-specs`, rồi `make spec-check`. `make spec-asn1` tách lại `asn1/` khi đổi phiên bản. `README.md` của kho nêu cách đọc một clause.

## Lệnh
- `make setup` cài mọi thứ. `make doctor` so bản đang có với bản pin.
- `make image-worker-dev` build image có tshark và sharkd của bản pin, khoảng 5 phút lần đầu. `make doctor` cần image này.
- `make field-check`: so tshark của bản pin với SAD và `content/adapters/privacy.yaml`. `ARGS="<giao thức hoặc field>"` in riêng phần đó.
- `make trace-check`: so trace lab với phiếu và bảng kiểm, cần image như trên.
- `make large-trace`: tạo trace 1 GB để đo ở `.data/large-trace/`, ngoài Git, và so mã băm. `SIZE_MB=20` cho file nhỏ hơn.
- `make measure ARGS="<phép đo> <trace>"`: một số đo của pipeline, một dòng JSON; không chạy việc khác cùng lúc. `index` và `probe` nhận `--processes <n>`; `detail` cần `index` của cùng trace, `decipher` (S3) cần `probe` (S2). `make measure-popup`: thời gian mở popup trên bản đang chạy. Kết quả R0: docs/test/TST-PSIM-004.
- `make bundle RELEASE=<version>`: gói phát hành ở `.data/releases/`, cần cây Git sạch và `deploy/release-notes/v<version>.md`. Bố cục và cách cài: `deploy/README.md`.
- `make check`: format, lint, kiểu, luật import, test đơn vị. Chạy trước khi báo xong.
- `make help` liệt kê mọi lệnh.
- `make test-database`: migration, catalog và hàng đợi job trên PostgreSQL, cần Docker. `make schemas`: sinh lại `schemas/` từ model.
- `make content-build`: kiểm và build `content/`. `CONTENT=test/content/example` build ví dụ của SAD. Xem thử: `uv run psim scenario preview 4g/3a`.
- `make spec-generate`: sinh lại `content/spec-catalog/generated/` từ kho spec, khoảng 30 giây. Danh sách message ở `generators/` (tên operation của SBI ở `adapters/sbi.yaml`), lý do của chỗ lệch ở `differences/` (ADR-PSIM-028). Không sửa tay file đã sinh: thêm tên, gợi ý hoặc ngoại lệ ở `overrides/` (ADR-PSIM-038).
- Luật ghép IE của spec với node của cây (`spec_ie`): `content/spec-catalog/match-rules.yaml`. S8 chạy lại thì ghép lại các detail đã có theo catalog hiện tại (ADR-PSIM-081).
- `make spec-changes`: catalog spec đổi gì so với `origin/main`. `BASE=<commit>` so với commit khác.
- `make test-component`: test adapter trong image worker. `make test-golden`: chạy pipeline trên trace golden và so với `expected/`; `GOLDEN_PROCESSES` là số tiến trình, mặc định 4 (ADR-PSIM-070); `ARGS="--update"` ghi lại `expected/`, chỉ trên nhánh `test/PSIM-<n>-update-golden-<tên>`. `ARGS="-m invariant"`: chỉ phép thử bất biến của Bảng G3-2 (SAD), và số phép thử của từng dòng; dòng mới của bảng cần một phép thử có `@pytest.mark.invariant("<dòng>")`.
- `tools/worker/run_in_worker.sh <lệnh>`: chạy lệnh trong image có tshark, ví dụ `python3 -m psim_cli probe --help`. `psim ingest` và `psim probe` cần nó.
- `make web-check`: kiểm, test và build `apps/web`. Test của màn hình so sánh đọc nội dung thật, do `make web-content` build ở `.data/web-content/`. `make web-preview`: mở bản build với ví dụ 4g/3a ở cổng 4173. `make web-dev`: cổng 5173, tự tải lại. `make web-types`: sinh lại kiểu từ `schemas/`.
- `make up`, `make down`: chạy PSIM bằng container ở cổng 8080, cùng image và file Compose với staging. Mọi endpoint trừ `/ready` cần token; người dùng thử là `test-<vai>`, mật khẩu ở `.data/dev/secrets/test_password` (ADR-PSIM-027). File ở `/static/` cũng đòi đăng nhập; `PSIM_VIEWER_LOGIN=open make up` để mở (ADR-PSIM-034). `make e2e`: phép thử khói trên bản đang chạy, ở cả hai chế độ đó, và so kết quả S1 đến S6 của API với `psim`. `make test-staging`: cài một gói nháp lên một máy giả lập không có Internet, nâng cấp, lùi, rồi chạy cùng phép thử; `BUNDLE=<thư mục>` thử một gói đã có.
- `make test-setup`: chạy `setup_server.sh` của gói trên một Ubuntu giả lập không có Internet và Docker; `BUNDLE=<thư mục>` như trên. `make docker-packages` lấy Docker của Ubuntu cho máy không có Internet. Cài máy staging: GUIDE-PSIM-003 (ADR-PSIM-095).
- Trên máy cloud, build image cần `BUILD_FLAGS="--network host" CA_BUNDLE=$HOME/.ccr/ca-bundle.crt`, và e2e cần `PSIM_E2E_BROWSER=/opt/pw-browsers/chromium`.
- `make schemas` cũng sinh `apps/api/openapi.json`. Đổi endpoint thì chạy lại.
- `uv run psim --help`: chín lệnh stage. `psim correlate <manifest_id> --nodes` liệt kê message không thuộc UE nào, theo node.
- `uv run psim key add-tls <trace_id> <file> --key-id=<tên>`: nhập key log TLS của một trace lab, rồi thêm `--key=<tên>` cho `psim probe` và `psim decipher` (ADR-PSIM-035).
- `uv run psim review submit|show|return|approve <instance_id> --content-rev=<build>`: quy trình duyệt; `approve` in mã pack, rồi `psim publish <pack_id>` xuất bản nó (ADR-PSIM-062).
- Worker chạy S1 đến S9; API gán binding, duyệt và xuất bản qua job, xem `apps/api/psim_api/publication_routes.py` (ADR-PSIM-066). `make e2e` so pack của API với pack của `psim` từng byte. `uv run psim instance add <ue_id> --variant=<biến thể> --start=<ns> --end=<ns> --by=<tên>` thêm một instance mà S6 không tìm ra.
- `uv run psim pack list`: pack đã xuất bản, theo biến thể; `psim pack set-default` và `psim pack withdraw` đổi danh sách đó; `withdraw` cần `--reason`. `psim content activate <content_rev>` đổi nội dung mà người xem thấy; `psim publish` thì không (ADR-PSIM-059).
- Chỉ một tài khoản duyệt, xuất bản và gỡ pack: `uv run psim reviewer show|change`. `PSIM_FOUR_EYES=on` đổi luật đó thành hai người cho mỗi pack. Mọi lệnh `psim pack` và `psim content activate` kiểm vai và ghi audit; tên người ở `--by`. Pack `raw`: `psim review approve ... --privacy-profile=raw --reason=<lý do>`, chỉ API đưa ra (ADR-PSIM-065).
- `psim review approve` mặc định thay định danh bằng giá trị giả. `psim publish` quét nhãn, và từ chối khi danh sách còn pack `raw`. `uv run psim key renew-pseudonyms <trace_id> --reason=<lý do>` tạo bí mật mới cho một trace đã mất bí mật. Lời gọi log chỉ nhận tham số an toàn: `tools/privacy/check_log_calls.py`. `make e2e` quét log của container; chạy riêng: `make e2e-log` (ADR-PSIM-061).
- `uv run psim trace purge <trace_id> --reason=<lý do>`: xoá hẳn một trace, hỏi lại trước khi xoá; chạy lại được khi bị ngắt. Chỉ pack `pseudonymized` đã xuất bản và audit log ở lại. Bảng mới có dữ liệu của trace thì thêm việc xoá ở `postgres/trace_rows.py` (ADR-PSIM-064).
- `docker compose --env-file <psim.env> run --rm backup`: sao lưu hằng ngày, gồm dump của cơ sở dữ liệu rồi `psim backup`. Chỉ `vault` và `packs` được chép; thư mục mới của `/data` mà không tính lại được thì thêm vào `filesystem_backups_adapter.py` và vào mount của service `backup` (ADR-PSIM-068).
- `restore.sh` của gói phát hành: phục hồi lên một máy trống, gọi `psim restore files` rồi `psim restore check`. `psim backup-age` trả mã 1 khi 26 giờ không có bản sao lưu mới. Runbook ở `docs/guides/`. `make test-restore`: mất một máy giả lập và phục hồi sang máy thứ hai, `BUNDLE=<thư mục>` như trên (ADR-PSIM-071).
- `psim database migrate` cũng tạo `psim_api` và `psim_worker` khi có hai file mật khẩu, và cấp lại quyền. Bảng mới mà API phải ghi thì thêm vào `postgres/accounts.py`; endpoint tạo job dùng `StarterParameter` của `job_views.py` (ADR-PSIM-075).
- `uv run psim audit verify`: đi dọc chuỗi hash của audit log, báo dòng bị sửa. Use case hỏi quyền và ghi audit qua `AccessGuard` ở `psim_core/policy/` (ADR-PSIM-026).
- `make lab-evidence APPROVED_BY=<tên>`: chạy chín stage trên mọi trace của `test/golden/lab/` và hai trace dài, xuất bản 22 pack cho 20 biến thể (`4g/3a` và `5g/1a` có hai) vào `.data/lab/publish/`, khoảng bốn phút. Lần sau dùng `LAB_DATA_DIR=<thư mục mới>`. Xem: `make web-preview WEB_CONTENT=content WEB_DATA_DIR=.data/lab`.
- `make accuracy`: so S1 đến S7 với `labels.yaml` của các trace golden, cần image như trên. `ARGS="--require detection"` làm lệnh trượt khi chưa đạt mức; `RESULTS=<thư mục>` chỉ so kết quả có sẵn. `LARGE_MB=20` đo trên một trace ghép có 158 UE biết trước (ADR-PSIM-047). Báo cáo có phép bind thử của từng biến thể; sau khi sửa một biến thể, chạy riêng nó: `ARGS="--trace test/golden/lab/4g/2a --require binding"` (ADR-PSIM-093).
- `make e2e-studio`: Playwright trên các màn hình Studio của bản đang chạy, gồm ngắt mạng lúc tải (ADR-PSIM-060), và một trace lab đi từ tải lên tới xuất bản, kèm so audit log (ADR-PSIM-067). CI chạy lệnh này trước `make e2e`, để `make e2e-log` quét cả log của nó. Chữ của các màn hình sau giải mã ở `apps/web/src/studio/review-messages.ts`.
- `make e2e-viewer`: Playwright trên web ở chế độ static, trên Chromium và Firefox, với các pack của `make lab-evidence`; mở mọi bước của mọi biến thể, và kiểm tiếp cận bằng axe ở hai theme (ADR-PSIM-096). `PROJECT=firefox` chạy một trình duyệt. Trên máy cloud, chạy `tools/cloud/install_firefox.sh` một lần trước; phép thử 60 bước đo mức 500 ms của SAD E.1.4.
- `uv run psim pack export <file.zip> --app-dir apps/web/dist-portable`: gói mang đi, chỉ có pack `pseudonymized`; `--pack` chọn pack, `--without-spec` bỏ mọi IE của spec. Lệnh kiểm vai Reviewer và ghi audit, nên cần cơ sở dữ liệu. `make portable` làm hai gói từ `make lab-evidence` và mở chúng trong container không có mạng (ADR-PSIM-063).
- Chạy một test: `uv run pytest <đường dẫn>::<tên test>`.

## Luật kiến trúc
- `psim_core` không import adapter, framework web, driver database. Port là `typing.Protocol`.
- `psim_adapters` import `psim_core`. Ba inbound adapter không import lẫn nhau.
- `tools/nas-decipher` là dự án riêng: không import mã dự án, và không được import.
- Tên giao thức, tên field và loại message chỉ nằm trong `content/`.
- Mỗi stage S1 đến S9 có một lệnh `psim <stage>`. Làm CLI trước, REST sau.
- Đọc YAML bằng `ruamel.yaml`, không dùng PyYAML: PyYAML đổi khoá `on` và `no` thành giá trị đúng sai.
- Gộp trace bằng `mergecap -I none`. Không dùng SHA-256 của file gộp làm `trace_id`.

## Luật dữ liệu
- IMPORTANT: chỉ dùng trace ở `test/golden/`. Không đọc, không xin trace thật.
- Không bịa tên field của tshark. Kiểm bằng `make field-check` trên bản pin.
- Không sửa `test/golden/**/expected/` để phép thử qua. Báo khác biệt, rồi dừng.
- Không ghi IMSI, SUPI, MSISDN hay key vào log, test và commit, trừ dữ liệu SIM thử của lab.
- Spec của 3GPP ở `~/psim-specs/`, chỉ đọc. Đọc đúng clause. Không chép lời của spec vào repo.
- Không tự nhớ số clause. Mọi clause phải được mở và ghi vào `verification.yaml` kèm phiên bản.

## Cách làm việc
- Một work package là một issue `PSIM-<n>`. Nhánh `<type>/PSIM-<n>-<mô tả>`, sống tối đa hai ngày.
- Commit và tiêu đề pull request: Conventional Commits, tiếng Anh, ASCII; footer `Refs: PSIM-<n>`.
- Không push vào main. Không merge: Owner merge.
- Port tên `For<Verb-ing><Noun>`, use case có đuôi `UseCase`, adapter mang tên công nghệ.
- Cần chi tiết thiết kế: giao subagent `sad-reader` đọc đúng chương. Không nạp cả bộ SAD.
- Điều SAD chưa nêu: viết docs/architecture/ADR-PSIM-<nnn> ở trạng thái Proposed và hỏi Owner. Không tự chốt.
- "Xong" nghĩa là lệnh kiểm của work package đạt, và đầu ra của lệnh nằm trong pull request.

## Bản đồ SAD
- model: B.5. Pipeline và Decode Manifest: C.1. intake: C.2. decoding: C.3, C.4, C.5.
- correlation: C.6. detection: C.7, Z.3. binding: C.8. privacy: C.9. API và file tĩnh: B.7, Z.2.
- content/: band D. apps/web: E.1 đến E.6. psim mcp: E.7. deploy/: G.1, G.2. test/: G.3, Z.4.
