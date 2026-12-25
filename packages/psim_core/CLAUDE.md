# psim_core

- Chỉ import thư viện chuẩn, Pydantic và `psim_core`. Không framework, driver hay tên công nghệ.
- Một context chỉ import `psim_core.model`, `psim_core.ports`, `psim_core.pipeline` và port của chính nó, không import context khác.
- Port là `Protocol`, ở `<context>/ports/for_<...>.py`. Port mà nhiều context dùng thì ở `psim_core/ports/` (ADR-PSIM-001). Use case ở `<context>/usecases/<verb>_<noun>_use_case.py`. Tên theo NC-PSIM-001 Bảng 5 và Bảng 6.
- Thời gian luôn đi qua port `ForReadingTime`, không gọi `datetime.now()`.
- Test đơn vị ở `test/`, dùng adapter `Fake...`, không gọi công cụ ngoài.
