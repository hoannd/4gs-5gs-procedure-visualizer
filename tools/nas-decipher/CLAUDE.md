# tools/nas-decipher

- Dự án riêng, licence GPL-2.0-only (ADR-PSIM-003), có `pyproject.toml` và `uv.lock` riêng.
- Không import mã của PSIM, và mã của PSIM không import nó.
- Hợp đồng với bên ngoài là dòng lệnh và JSON.
- Không ghi giá trị key ra log hay thông báo lỗi.
- Không build phần `pycomp128` của CryptoMobile: licence của COMP128 phiên bản 2 và 3 không rõ.
