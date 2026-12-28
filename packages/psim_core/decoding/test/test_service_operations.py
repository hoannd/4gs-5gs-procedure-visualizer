import pytest

from psim_core.decoding.service_operations import ServiceOperationTable
from psim_core.model.protocol_adapter import HTTPMethod, ServiceOperation

TABLE = ServiceOperationTable(
    [
        ServiceOperation(
            method=HTTPMethod.POST, path="/n-shop/v1/orders", operation="Create"
        ),
        ServiceOperation(
            method=HTTPMethod.POST,
            path="/n-shop/v1/orders/{order}/change",
            operation="Change",
            ids=("order",),
        ),
    ]
)


@pytest.mark.parametrize(
    ("method", "path", "operation", "version", "parameters"),
    [
        ("POST", "/n-shop/v1/orders", "Create", "v1", {}),
        ("POST", "/n-shop/v3/orders?a=/b", "Create", "v3", {}),
        ("POST", "/site/a/n-shop/v1/orders", "Create", "v1", {}),
        (
            "POST",
            "/n-shop/v1/orders/id%2F7/change",
            "Change",
            "v1",
            {"order": "id/7"},
        ),
    ],
)
def test_given_path_of_the_table_when_searched_then_operation_found(
    method: str,
    path: str,
    operation: str,
    version: str,
    parameters: dict[str, str],
) -> None:
    match = TABLE.find(method, path)

    assert match
    assert match.operation.operation == operation
    assert match.api_version == version
    assert match.parameters == parameters


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("GET", "/n-shop/v1/orders"),
        ("POST", "/n-shop/v1/orders/7"),
        ("POST", "/n-shop/v1/bills"),
        ("POST", "/other/v1/orders"),
        ("POST", "/n-shop/orders"),
        ("POST", ""),
    ],
)
def test_given_other_request_when_searched_then_nothing(
    method: str, path: str
) -> None:
    assert TABLE.find(method, path) is None
