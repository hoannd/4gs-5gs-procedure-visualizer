import io
import tarfile
from pathlib import Path, PurePosixPath

import pytest

from collect_licenses import LicenseError, collect_licenses, is_license


def build_archive(files: dict[str, bytes]) -> io.BytesIO:
    archive = io.BytesIO()
    with tarfile.open(fileobj=archive, mode="w") as members:
        for name, data in files.items():
            member = tarfile.TarInfo(name)
            member.size = len(data)
            members.addfile(member, io.BytesIO(data))
    archive.seek(0)
    return archive


@pytest.mark.parametrize(
    "path",
    [
        "usr/share/doc/libpcap0.8t64/copyright",
        "usr/share/common-licenses/GPL-2",
        "usr/share/licenses/glibc/COPYING.LIB",
        "opt/psim/lib/python3.14/site-packages/a-1.dist-info/licenses/LICENSE",
        "opt/psim/lib/python3.14/site-packages/mdurl-0.1.2.dist-info/LICENSE",
        "opt/wireshark/share/doc/wireshark/COPYING",
        "opt/keycloak/LICENSE.txt",
    ],
)
def test_given_a_licence_text_when_checked_then_it_is_found(path: str) -> None:
    assert is_license(PurePosixPath(path))


@pytest.mark.parametrize(
    "path",
    [
        "usr/share/doc/libpcap0.8t64/changelog.gz",
        "opt/psim/lib/python3.14/site-packages/packaging/licenses/_spdx.py",
        "etc/passwd",
    ],
)
def test_given_another_file_when_checked_then_it_stays_out(path: str) -> None:
    assert not is_license(PurePosixPath(path))


def test_given_an_archive_when_collected_then_only_the_texts_are_copied(
    tmp_path: Path,
) -> None:
    archive = build_archive(
        {"usr/share/doc/a/copyright": b"text", "etc/passwd": b"root"}
    )

    count = collect_licenses(archive, tmp_path)

    assert count == 1
    files = [path for path in tmp_path.rglob("*") if path.is_file()]
    assert files == [tmp_path / "usr/share/doc/a/copyright"]
    assert files[0].read_bytes() == b"text"


def test_given_a_path_that_goes_up_when_collected_then_it_is_refused(
    tmp_path: Path,
) -> None:
    archive = build_archive({"usr/share/licenses/../../../a": b"text"})

    with pytest.raises(LicenseError, match="unsafe path"):
        collect_licenses(archive, tmp_path)
