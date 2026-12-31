"""Compare the policy with table G1-4 and test the rules of a trace."""

import pytest

from psim_core.model.access import Action, TraceAccess, authorize
from psim_core.model.errors import (
    AccessDeniedError,
    HiddenTraceError,
    NotFoundError,
)
from psim_core.model.identifiers import TraceId
from psim_core.model.jobs import Identity
from psim_core.model.vocabulary import Role, TraceClass
from psim_core.test.catalog_samples import TRACE_ID
from psim_core.test.fake_catalog_entries_adapter import (
    FakeCatalogEntriesAdapter,
)
from psim_core.test.sad_contract import load_sad_table

ALICE = "alice"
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


def _build_identity(*roles: Role, raw_permission: bool = False) -> Identity:
    return Identity(
        subject=ALICE, roles=frozenset(roles), raw_permission=raw_permission
    )


def _build_trace(
    trace_class: TraceClass = TraceClass.REAL,
    custodians: frozenset[str] = frozenset(),
    reviewers: frozenset[str] = frozenset(),
) -> TraceAccess:
    return TraceAccess(
        trace_id=TraceId(TRACE_ID),
        trace_class=trace_class,
        custodians=custodians,
        reviewers=reviewers,
    )


# Alice is in both lists, so only her roles decide.
OWN_TRACE = _build_trace(
    custodians=frozenset({ALICE}), reviewers=frozenset({ALICE})
)


def test_given_table_when_read_then_each_row_has_a_release() -> None:
    assert set(TABLE) == set(ROWS) | LATER_ROWS


@pytest.mark.parametrize(("action", "role", "cell"), CELLS)
def test_given_cell_when_asked_then_one_call_passes_and_one_fails(
    action: Action, role: Role, cell: str
) -> None:
    person = _build_identity(role, raw_permission=True)
    if cell.startswith("Có"):
        assert authorize(person, action, OWN_TRACE) is role
        # Without this role, the same person may not do it.
        with pytest.raises(AccessDeniedError):
            authorize(_build_identity(raw_permission=True), action, OWN_TRACE)
        return

    assert cell.startswith("Không") or cell == "Đề nghị"
    with pytest.raises(AccessDeniedError):
        authorize(person, action, OWN_TRACE)
    # The roles add up, so a second role with the right is enough.
    (other, *_) = (
        COLUMNS[column]
        for column, text in TABLE[_find_row(action)].items()
        if text.startswith("Có")
    )
    both = _build_identity(role, other, raw_permission=True)
    assert authorize(both, action, OWN_TRACE) is other


def _find_row(action: Action) -> str:
    (row,) = (row for row, actions in ROWS.items() if action in actions)
    return row


def test_given_proposal_of_raw_when_asked_then_only_custodian() -> None:
    action = Action.PROPOSE_RAW_PROFILE
    custodian = _build_identity(Role.TRACE_CUSTODIAN)
    assert authorize(custodian, action, OWN_TRACE) is Role.TRACE_CUSTODIAN
    for role in set(Role) - {Role.TRACE_CUSTODIAN}:
        with pytest.raises(AccessDeniedError):
            authorize(_build_identity(role), action, OWN_TRACE)


@pytest.mark.parametrize(
    ("action", "owner"),
    [
        (Action.WITHDRAW_PACK, Role.REVIEWER),
        (Action.SET_DEFAULT_PACK, Role.REVIEWER),
        (Action.EXPORT_PACKS, Role.REVIEWER),
        (Action.ACTIVATE_CONTENT, Role.ADMIN),
        (Action.CHANGE_REVIEWER, Role.ADMIN),
        (Action.BACK_UP_DATA, Role.ADMIN),
        (Action.RESTORE_DATA, Role.ADMIN),
    ],
)
def test_given_action_without_trace_when_asked_then_one_role(
    action: Action, owner: Role
) -> None:
    assert authorize(_build_identity(owner), action) is owner
    for role in set(Role) - {owner}:
        with pytest.raises(AccessDeniedError):
            authorize(_build_identity(role), action)


def test_given_purge_when_asked_then_listed_custodian_or_admin() -> None:
    action = Action.PURGE_TRACE
    custodian = _build_identity(Role.TRACE_CUSTODIAN)
    admin = _build_identity(Role.ADMIN)
    assert authorize(custodian, action, OWN_TRACE) is Role.TRACE_CUSTODIAN
    for trace in (OWN_TRACE, _build_trace(), _build_trace(TraceClass.LAB)):
        assert authorize(admin, action, trace) is Role.ADMIN
    # Not even a lab trace of somebody else.
    with pytest.raises(AccessDeniedError):
        authorize(custodian, action, _build_trace(TraceClass.LAB))
    for role in set(Role) - {Role.TRACE_CUSTODIAN, Role.ADMIN}:
        with pytest.raises(AccessDeniedError):
            authorize(_build_identity(role), action, OWN_TRACE)


@pytest.mark.parametrize("role", [Role.TRACE_CUSTODIAN, Role.REVIEWER])
def test_given_trace_when_viewed_then_real_one_needs_the_list(
    role: Role,
) -> None:
    person = _build_identity(role)
    lab = _build_trace(TraceClass.LAB)
    assert authorize(person, Action.VIEW_TRACE, lab) is role
    assert authorize(person, Action.VIEW_TRACE, OWN_TRACE) is role
    for trace in (
        _build_trace(),
        # The name is in the list of the other role.
        _build_trace(reviewers=frozenset({ALICE}))
        if role is Role.TRACE_CUSTODIAN
        else _build_trace(custodians=frozenset({ALICE})),
    ):
        with pytest.raises(HiddenTraceError):
            authorize(person, Action.VIEW_TRACE, trace)


@pytest.mark.parametrize("role", [Role.VIEWER, Role.CONTENT_AUTHOR, Role.ADMIN])
def test_given_other_role_when_trace_viewed_then_denied(role: Role) -> None:
    for trace in (_build_trace(TraceClass.LAB), OWN_TRACE):
        with pytest.raises(AccessDeniedError):
            authorize(_build_identity(role), Action.VIEW_TRACE, trace)


@pytest.mark.parametrize(
    "action",
    [Action.VIEW_RAW_PACK, Action.DOWNLOAD_TRACE, Action.MANAGE_KEYS],
)
def test_given_lab_trace_of_another_when_own_needed_then_denied(
    action: Action,
) -> None:
    person = _build_identity(Role.TRACE_CUSTODIAN)
    with pytest.raises(AccessDeniedError) as caught:
        authorize(person, action, _build_trace(TraceClass.LAB))
    # Every custodian sees a lab trace, so the answer does not hide it.
    assert not isinstance(caught.value, HiddenTraceError)
    lab = _build_trace(TraceClass.LAB, custodians=frozenset({ALICE}))
    assert authorize(person, action, lab) is Role.TRACE_CUSTODIAN


@pytest.mark.parametrize(
    "action", [Action.VIEW_RAW_PACK, Action.CHOOSE_RAW_PROFILE]
)
def test_given_reviewer_when_raw_then_permission_and_list_needed(
    action: Action,
) -> None:
    allowed = _build_identity(Role.REVIEWER, raw_permission=True)
    assert authorize(allowed, action, OWN_TRACE) is Role.REVIEWER
    with pytest.raises(AccessDeniedError):
        authorize(_build_identity(Role.REVIEWER), action, OWN_TRACE)
    with pytest.raises(HiddenTraceError):
        authorize(allowed, action, _build_trace())


def test_given_hidden_trace_when_asked_then_same_error_as_no_trace() -> None:
    with pytest.raises(HiddenTraceError) as hidden:
        authorize(
            _build_identity(Role.TRACE_CUSTODIAN),
            Action.RUN_PIPELINE,
            _build_trace(),
        )
    with pytest.raises(NotFoundError) as missing:
        FakeCatalogEntriesAdapter().retrieve_trace(TRACE_ID)
    assert hidden.value.code == missing.value.code


def test_given_two_roles_that_allow_when_asked_then_first_role() -> None:
    person = _build_identity(Role.REVIEWER, Role.TRACE_CUSTODIAN)
    role = authorize(person, Action.EDIT_BINDINGS, OWN_TRACE)
    assert role is Role.TRACE_CUSTODIAN


def test_given_no_trace_when_action_needs_one_then_fault() -> None:
    # A forgotten argument is a fault in the code, never a permission.
    with pytest.raises(ValueError, match="needs the trace"):
        authorize(_build_identity(*Role), Action.DOWNLOAD_TRACE)


def test_given_upload_when_asked_then_no_trace_needed() -> None:
    person = _build_identity(Role.TRACE_CUSTODIAN)
    assert authorize(person, Action.UPLOAD_TRACE) is Role.TRACE_CUSTODIAN
    with pytest.raises(AccessDeniedError):
        authorize(_build_identity(Role.VIEWER), Action.UPLOAD_TRACE)
