from print_commit_message import compose_commit_message

ATTRIBUTED_BODY = """\
<!-- claude-projects-attribution: {"github_login":"someone"} -->
_Requested by **Someone** \u00b7 [project thread](https://example.com/x)_

Explain the reason.

Refs: PSIM-1

\U0001f916 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_abc123
"""


def test_given_attribution_when_composed_then_only_message_is_left() -> None:
    message = compose_commit_message("ci: add checks", ATTRIBUTED_BODY)

    assert message == (
        "ci: add checks\n\nExplain the reason.\n\nRefs: PSIM-1\n"
    )


def test_given_windows_line_ends_when_composed_then_unix_ends() -> None:
    message = compose_commit_message(
        "ci: add checks", "Why.\r\n\r\nRefs: PSIM-1"
    )

    assert message == "ci: add checks\n\nWhy.\n\nRefs: PSIM-1\n"


def test_given_empty_body_when_composed_then_title_only() -> None:
    assert compose_commit_message("ci: add checks", "") == "ci: add checks\n"
