"""Test the readers of content files and of built content."""

import contextlib
from pathlib import Path, PurePosixPath

import pytest
from hypothesis import example, given
from hypothesis import strategies as st

from psim_adapters.filesystem.filesystem_content_adapter import (
    FilesystemContentAdapter,
)
from psim_adapters.filesystem.filesystem_content_sources_adapter import (
    FilesystemContentSourcesAdapter,
    parse_content,
)
from psim_core.authoring.source_document import ContentSyntaxError
from psim_core.model.errors import InputDataError, NotFoundError

FILE = PurePosixPath("a.yaml")


def test_given_files_when_listed_then_sorted_yaml_files(tmp_path: Path) -> None:
    for name in ("b/z.yaml", "a.yml", "b/a.yaml", "README.md"):
        path = tmp_path / name
        path.parent.mkdir(exist_ok=True)
        path.write_text("x: 1\n")

    paths = FilesystemContentSourcesAdapter(tmp_path).list_paths()

    assert list(map(str, paths)) == ["a.yml", "b/a.yaml", "b/z.yaml"]


def test_given_file_when_read_then_values_and_lines(tmp_path: Path) -> None:
    text = "title: Đăng ký\nsteps:\n  - id: s1\n    on: no\n  - {id: s2}\n"
    (tmp_path / "a.yaml").write_text(text, encoding="utf-8")

    document = FilesystemContentSourcesAdapter(tmp_path).retrieve(FILE)

    # In YAML 1.2, `on` and `no` are texts.
    assert document.value == {
        "title": "Đăng ký",
        "steps": [{"id": "s1", "on": "no"}, {"id": "s2"}],
    }
    assert document.find_line(("steps", 0, "on")) == 4
    assert document.find_line(("steps", 1, "message", "id")) == 5
    assert document.find_line(("steps", 1, "label")) == 5
    assert document.find_line(("absent",)) == 1


def test_given_scalars_when_read_then_plain_values() -> None:
    value, _ = parse_content(b"[1, 0x10, 1.5, true, null, '2', \"3\"]")

    assert value == [1, 16, 1.5, True, None, "2", "3"]
    assert isinstance(value, list)
    assert [type(item) for item in value] == [
        int,
        int,
        float,
        bool,
        type(None),
        str,
        str,
    ]


@pytest.mark.parametrize(
    ("text", "line", "reason"),
    [
        pytest.param(b"a: 1\nb: [1\n", 3, "expected", id="open-list"),
        pytest.param(b"a: 1\na: 2\n", 2, "duplicate", id="key-twice"),
        pytest.param(b"a: \xff\n", 1, "not YAML", id="not-utf-8"),
        pytest.param(b"a: 1\nb: 2027-01-05\n", 2, "quotes", id="date"),
        pytest.param(b"b: 2027-99-05\n", 1, "not YAML", id="wrong-date"),
        pytest.param(b"a: 1\n2: x\n", 2, "quotes", id="number-as-key"),
        pytest.param(b"a: &x [1]\nb: *x\n", 2, "alias", id="alias"),
        pytest.param(b"a: &x t\nb: *x\n", 2, "alias", id="alias-of-text"),
        pytest.param(b"a: &x [*x]\n", 1, "alias", id="endless-list"),
        pytest.param(b"a: 1\nb:\n  <<: {k: 1}\n", 2, "merge", id="merge-key"),
        pytest.param(b"a: 1\n---\nb: 1\n", 2, "document", id="two-documents"),
        pytest.param(b"a: 1\nb: !x\n  - 1\n", 2, "tag", id="tagged-list"),
        pytest.param(b"[" * 5000, 1, "nested", id="too-deep"),
    ],
)
def test_given_bad_file_when_read_then_error_has_line(
    text: bytes, line: int, reason: str
) -> None:
    with pytest.raises(ContentSyntaxError, match=reason) as caught:
        parse_content(text)

    assert caught.value.line == line


@given(
    st.binary(max_size=60)
    | st.text(alphabet="ab:-[]{}&*!|>'\"#,?%@`<\n 019.", max_size=60).map(
        str.encode
    )
)
@example(b"!!python/object:os.system {}")
@example(b"a: !x 1")
@example(b"!!set {a, b}")
@example(b"!!binary aGk=")
@example(b"!!\n-")
def test_given_any_bytes_when_read_then_data_or_syntax_error(
    data: bytes,
) -> None:
    with contextlib.suppress(ContentSyntaxError):
        parse_content(data)


def test_given_missing_paths_when_read_then_not_found(tmp_path: Path) -> None:
    with pytest.raises(NotFoundError):
        FilesystemContentSourcesAdapter(tmp_path / "none")
    with pytest.raises(NotFoundError):
        FilesystemContentSourcesAdapter(tmp_path).retrieve(FILE)


def test_given_build_when_read_then_bytes(tmp_path: Path) -> None:
    file = tmp_path / "publish/scenario/abc/4g/3a.json"
    file.parent.mkdir(parents=True)
    file.write_bytes(b"{}")
    adapter = FilesystemContentAdapter(tmp_path)

    path = PurePosixPath("scenario/4g/3a.json")
    assert adapter.retrieve("abc", path) == b"{}"
    assert adapter.exists("abc")
    assert not adapter.exists("abd")


@pytest.mark.parametrize("path", ["scenario/x.json", "scenario", "spec/4g"])
def test_given_no_file_when_read_then_not_found(
    tmp_path: Path, path: str
) -> None:
    (tmp_path / "publish/scenario/abc").mkdir(parents=True)

    with pytest.raises(NotFoundError):
        FilesystemContentAdapter(tmp_path).retrieve("abc", PurePosixPath(path))


def test_given_path_outside_store_when_read_then_error(tmp_path: Path) -> None:
    with pytest.raises(InputDataError):
        FilesystemContentAdapter(tmp_path).retrieve(
            "..", PurePosixPath("scenario/../../secret")
        )
