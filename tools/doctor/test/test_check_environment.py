import pytest

from check_environment import (
    DoctorError,
    Finding,
    check_libraries,
    get_series,
    get_version,
    list_libraries,
    parse_versions,
)

# Shortened output of the pinned tshark. The section "Runtime info" lists
# libraries again and must not count.
TSHARK_OUTPUT = """\
TShark (Wireshark) 4.6.11 (Git commit 6e5b8c991052).

Copyright 1998-2026 Gerald Combs <gerald@wireshark.org> and contributors.

Compile-time info:
 Bit width: 64-bit
  Compiler: GCC 13.3.0
 With:
  +brotli                  +libxml2 2.9.14          +zlib 1.3
  +Gcrypt 1.10.3           +PCRE2 10.42 2022-12-11
 Without:
  -GnuTLS              -nghttp2             -zlib-ng

Runtime info:
      OS: Linux 6.18.44
 With:
  +c-ares 1.27.0                     +nghttp2 1.59.0
"""


def test_given_versions_file_when_parsed_then_comments_are_left_out() -> None:
    text = "# A comment\nNODE_VERSION=26.15.1\n\nURL=https://a.example/?b=c\n"

    assert parse_versions(text) == {
        "NODE_VERSION": "26.15.1",
        "URL": "https://a.example/?b=c",
    }


def test_given_line_without_value_when_parsed_then_error_shows_it() -> None:
    with pytest.raises(DoctorError, match="NODE_VERSION"):
        parse_versions("NODE_VERSION\n")


@pytest.mark.parametrize(
    ("output", "want"),
    [
        pytest.param(TSHARK_OUTPUT, "4.6.11", id="tshark"),
        pytest.param("TShark (Wireshark) 5.0.0.\n", "5.0.0", id="no_commit"),
        pytest.param("v26.15.1\n", "26.15.1", id="node"),
        pytest.param("Python 3.14.6\n", "3.14.6", id="python"),
    ],
)
def test_given_program_output_when_read_then_version(
    output: str, want: str
) -> None:
    assert get_version(output) == want


def test_given_no_version_when_read_then_error() -> None:
    with pytest.raises(DoctorError, match="no version"):
        get_version("command not found\n4.6.11\n")


def test_given_patch_release_when_series_read_then_two_numbers() -> None:
    assert get_series("3.14.6") == "3.14"


def test_given_tshark_output_when_listed_then_only_compiled_in() -> None:
    want = {"brotli", "libxml2", "zlib", "Gcrypt", "PCRE2"}

    assert list_libraries(TSHARK_OUTPUT) == want


def test_given_output_without_libraries_when_listed_then_error() -> None:
    with pytest.raises(DoctorError, match="libraries"):
        list_libraries("TShark (Wireshark) 4.6.11.\n")


def test_given_build_without_nghttp2_when_checked_then_one_failure() -> None:
    findings = check_libraries("tshark", TSHARK_OUTPUT)

    assert [finding for finding in findings if not finding.is_ok] == [
        Finding("tshark: nghttp2", "present", "missing")
    ]
