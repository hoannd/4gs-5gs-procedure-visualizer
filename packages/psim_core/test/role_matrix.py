"""Table G1-4 of the SAD: which role may do what, in the words of the model."""

import pytest

from psim_core.model.access import Action
from psim_core.model.vocabulary import Role
from psim_core.test.sad_contract import load_sad_table

COLUMNS = {
    "Viewer": Role.VIEWER,
    "Content Author": Role.CONTENT_AUTHOR,
    "Trace Custodian": Role.TRACE_CUSTODIAN,
    "Reviewer": Role.REVIEWER,
    "Admin": Role.ADMIN,
}
# The rows of table G1-4 in R1, and the actions of each row.
ROWS = {
    "Xem pack `pseudonymized` đã xuất bản": [Action.VIEW_PUBLISHED_PACK],
    "Xem pack `raw`": [Action.VIEW_RAW_PACK],
    "Sửa Scenario Pack qua Git": [Action.EDIT_CONTENT],
    "Tải trace lên; chạy pipeline": [
        Action.UPLOAD_TRACE,
        Action.RUN_PIPELINE,
    ],
    "Tải trace gốc về": [Action.DOWNLOAD_TRACE],
    "Nhập key; gán key": [Action.MANAGE_KEYS],
    "Xoá trace": [Action.PURGE_TRACE],
    "Sửa binding; viết chú thích": [Action.EDIT_BINDINGS],
    "Gửi bộ binding để duyệt": [Action.SUBMIT_REVIEW],
    "Trả lại, duyệt và xuất bản pack": [
        Action.RETURN_REVIEW,
        Action.APPROVE_PACK,
        Action.PUBLISH_PACK,
    ],
    "Gỡ pack; đặt pack mặc định; đóng gói mang đi": [
        Action.WITHDRAW_PACK,
        Action.SET_DEFAULT_PACK,
        Action.EXPORT_PACKS,
    ],
    "Chọn chế độ `raw` cho một pack": [Action.CHOOSE_RAW_PROFILE],
    "Kích hoạt nội dung": [Action.ACTIVATE_CONTENT],
    "Đổi tài khoản Reviewer": [Action.CHANGE_REVIEWER],
    "Sao lưu dữ liệu": [Action.BACK_UP_DATA],
    "Phục hồi dữ liệu": [Action.RESTORE_DATA],
    "Đọc toàn bộ audit log": [Action.READ_AUDIT_LOG],
}
# The live view is R3. The MCP server, its tokens and cloud models are R2.
LATER_ROWS = {
    "Mở phiên Live",
    "Mở phiên MCP",
    "Cho phép model cloud trên một trace thật",
    "Cấp token MCP; quản lý cấu hình",
}
TABLE = {row.pop("Thao tác"): row for row in load_sad_table("G01", "Bảng G1-4")}
CELLS = [
    pytest.param(
        action, role, TABLE[row][column], id=f"{action.value}-{role.value}"
    )
    for row, actions in ROWS.items()
    for action in actions
    for column, role in COLUMNS.items()
]
