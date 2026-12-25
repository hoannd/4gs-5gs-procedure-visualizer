# psim_adapters

- Đây là nơi duy nhất biết tên một công nghệ. Mỗi adapter làm đúng theo một port của `psim_core`.
- Mỗi adapter có test thành phần chạy trong image worker: file `it_*.py`, marker `integration`.
- Không bịa tên field của tshark. Kiểm bằng `make field-check`.
- Gọi công cụ ngoài bằng danh sách tham số, không qua shell.
