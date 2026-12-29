import io
import json
import tarfile
from pathlib import Path

import pytest

from release_manifest import check_bundle, run, write_manifest

DIGEST = "sha256:" + "a" * 64
FACTS = {"version": "0.0.0-test", "pins": {"wireshark": "4.6.11"}}


def write_sbom(bundle: Path, *urls: str) -> None:
    references = [
        {"referenceType": "purl", "referenceLocator": url} for url in urls
    ]
    (bundle / "sbom" / "psim-worker.spdx.json").write_text(
        json.dumps({"packages": [{"externalRefs": references}, {}]})
    )


@pytest.fixture
def bundle(tmp_path: Path) -> Path:
    for name in ("env", "images", "sbom"):
        (tmp_path / name).mkdir()
    (tmp_path / "env" / "images.env").write_text(
        f"PSIM_WORKER_IMAGE=ghcr.io/hoannd/psim/psim-worker:0.0.0@{DIGEST}\n"
    )
    index = json.dumps({"manifests": [{"digest": DIGEST}]}).encode()
    with tarfile.open(tmp_path / "images" / "psim-worker.tar", "w") as archive:
        member = tarfile.TarInfo("index.json")
        member.size = len(index)
        archive.addfile(member, io.BytesIO(index))
    write_sbom(
        tmp_path,
        "pkg:deb/ubuntu/libc6@2.39?arch=amd64",
        "pkg:generic/wireshark@4.6.11",
    )
    write_manifest(tmp_path, FACTS)
    return tmp_path


def test_given_a_new_bundle_when_checked_then_it_has_no_fault(
    bundle: Path,
) -> None:
    assert check_bundle(bundle) == []
    assert run(["check", str(bundle)]) == 0


def test_given_an_image_without_digest_when_checked_then_the_tool_fails(
    bundle: Path,
) -> None:
    (bundle / "env" / "images.env").write_text("PSIM_API_IMAGE=psim-api:1\n")

    assert run(["check", str(bundle)]) == 1


def test_given_three_faults_when_checked_then_all_show(
    bundle: Path,
) -> None:
    (bundle / "unknown").touch()
    (bundle / "images" / "psim-worker.tar").unlink()
    write_sbom(bundle, "pkg:deb/a@1", "pkg:generic/wireshark@4.6.11")

    assert check_bundle(bundle) == [
        "unknown is not in the manifest",
        "images/psim-worker.tar is absent",
        "sbom/psim-worker.spdx.json does not have the hash of the manifest",
        "no archive of psim-worker",
    ]


def test_given_an_sbom_without_system_packages_when_checked_then_it_is_a_fault(
    bundle: Path,
) -> None:
    write_sbom(bundle, "pkg:pypi/typer@0.29.5")
    write_manifest(bundle, FACTS)

    assert check_bundle(bundle) == [
        "sbom/psim-worker.spdx.json has no package of the operating system",
        "the SBOM of psim-worker does not have pkg:generic/wireshark@4.6.11",
    ]


def test_given_an_archive_of_another_image_when_checked_then_it_is_a_fault(
    bundle: Path,
) -> None:
    images = bundle / "env" / "images.env"
    images.write_text(images.read_text().replace("a" * 64, "b" * 64))
    write_manifest(bundle, FACTS)

    assert check_bundle(bundle) == [
        f"images/psim-worker.tar does not hold sha256:{'b' * 64}"
    ]
