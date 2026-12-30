"""Compare the table of service operations with the 3GPP files.

The table in the protocol adapter has the names (SAD-PSIM-001, C.5.4). An
OpenAPI file has no such name, so a person gives it. This module finds a path
or a callback without a name, and a name that no 3GPP document has.
"""

import re
from collections.abc import Iterable, Iterator
from pathlib import PurePosixPath
from typing import Final

from openapi_files import OpenAPIFiles, Operation, normalize_path
from psim_core.decoding.service_operations import ServiceOperationTable
from psim_core.model.protocol_adapter import (
    NotificationMapping,
    NotificationRule,
    ProtocolAdapter,
    ServiceOperation,
)
from psim_core.model.spec_generation import OpenAPICatalog, OpenAPIService
from spec_store import SpecStore
from word_headings import read_clauses, read_text

_ADDRESS: Final = re.compile(r"\{\$request\.body#(/[^}]+)\}(/.*)?")
_WORD: Final = re.compile(r"\w+")


def list_table_errors(
    catalog: OpenAPICatalog,
    adapter: ProtocolAdapter,
    files: OpenAPIFiles,
    store: SpecStore,
) -> list[str]:
    """Return one message for each path, callback or name that is wrong."""
    table = adapter.message.operations or ()
    notifications = adapter.message.notifications
    errors = [
        error
        for service in catalog.services
        for error in (
            *_list_path_errors(service, table, files),
            *_list_callback_errors(service, table, notifications, files),
        )
    ]
    return [*errors, *_list_name_errors(catalog, adapter, store)]


def _get_key(line: ServiceOperation) -> tuple[str, str]:
    """Return what `Operation.key` gives for the same operation."""
    return line.method, normalize_path(line.path)


def _list_path_errors(
    service: OpenAPIService,
    table: Iterable[ServiceOperation],
    files: OpenAPIFiles,
) -> Iterator[str]:
    """Compare the paths of a file with the table and with `unnamed`."""
    lines = {_get_key(line): line for line in table}
    search = ServiceOperationTable(lines.values())
    expected = {text for group in service.unnamed for text in group.operations}
    takes_rest = any(not group.operations for group in service.unnamed)
    unnamed = set()
    for operation in files.list_operations(service.file):
        text = f"{operation.method} {operation.resource}"
        found = search.find(operation.method, operation.path)
        line = lines.get(operation.key)
        if line is None:
            unnamed.add(text)
            if not takes_rest and text not in expected:
                yield f"{service.file}: no name for {text}"
        if found is not None and found.operation is not line:
            # S4 takes the first line that fits, so the order can be wrong.
            yield (
                f"{service.file}: {text} fits the line of "
                f"{found.operation.method} {found.operation.path}"
            )
    for text in sorted(expected - unnamed):
        yield f"{service.file}: {text} has a name, or is not in the file"


def _list_callback_errors(
    service: OpenAPIService,
    table: Iterable[ServiceOperation],
    notifications: NotificationMapping | None,
    files: OpenAPIFiles,
) -> Iterator[str]:
    names = {_get_key(line): line.operation for line in table}
    rules = notifications.types if notifications else ()
    api = PurePosixPath(service.file).stem.partition("_")[2]
    unnamed = set()
    for operation in files.list_operations(service.file):
        giver = names.get(operation.key)
        if giver is None:
            continue
        for name, callback in files.list_callbacks(operation):
            rule = find_rule(rules, giver, callback)
            if rule is None:
                unnamed.add(name)
                if name not in service.unnamed_callbacks:
                    yield f"{service.file}: no name for the callback {name}"
                continue
            # TS 29.500, annex B, says how to build the value of the header.
            if f"{api}_{name}" not in {rule.operation, *rule.callbacks}:
                yield f"{rule.operation} needs the callback {api}_{name}"
    for name in sorted(service.unnamed_callbacks.keys() - unnamed):
        yield f"{service.file}: the callback {name} has a name, or is unknown"


def find_rule(
    rules: Iterable[NotificationRule], giver: str, callback: Operation
) -> NotificationRule | None:
    """Return the rule for a callback of the operation `giver`."""
    address = _ADDRESS.fullmatch(callback.path)
    if address is None:
        return None
    return next(
        (
            rule
            for rule in rules
            if giver in rule.after
            and (rule.method, rule.uri) == (callback.method, address[1])
            and (address[2] or "") in (rule.endings or ("",))
        ),
        None,
    )


def _list_name_errors(
    catalog: OpenAPICatalog, adapter: ProtocolAdapter, store: SpecStore
) -> Iterator[str]:
    """Look for each name in the stage 2 document, or in a title of stage 3."""
    notifications = adapter.message.notifications
    names = dict.fromkeys(
        (
            *(line.operation for line in adapter.message.operations or ()),
            *(
                rule.operation
                for rule in (notifications.types if notifications else ())
            ),
        )
    )
    words = set(_WORD.findall(read_text(store.get_path(catalog.names))))
    for name in names:
        if name in words:
            continue
        service, _, title = name.rpartition("_")
        document = catalog.titles.get(service)
        if document is None or not read_clauses(
            store.get_path(document)
        ).has_title(title):
            yield f"no 3GPP document has the name {name}"
