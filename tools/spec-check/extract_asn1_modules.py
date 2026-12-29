#!/usr/bin/env python3
"""Write the ASN.1 modules of the 3GPP documents on this machine.

A 3GPP document marks each part of its modules with a start tag and a stop
tag. The list sources.yaml says which modules to write: the file
asn1/<name>.asn comes from docs/<name>.docx. The result stays outside the
repository, as the documents do (IMP-PSIM-001, section 4.5).
"""

import argparse
import re
import sys
import zipfile
from collections.abc import Iterable, Iterator
from pathlib import Path, PurePosixPath
from typing import IO, Final
from xml.etree import ElementTree as ET

from check_spec_files import list_spec_errors, read_sources
from psim_core.model.errors import PsimError

TOOL_NAME: Final = "extract_asn1_modules.py"

_WORD: Final = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
_PARAGRAPH: Final = f"{_WORD}p"
_CHARACTERS: Final = {
    f"{_WORD}tab": "\t",
    f"{_WORD}br": "\n",
    f"{_WORD}noBreakHyphen": "-",
}
_START: Final = re.compile(r"--\s*ASN1START\b")
_STOP: Final = re.compile(r"--\s*ASN1STOP\b")


class ExtractionError(PsimError):
    """A document does not have the parts that it must have."""


def _iterate_lines(body: IO[bytes]) -> Iterator[str]:
    # The caller compared the SHA-256 of the document with sources.yaml, so
    # the XML is the known file from 3GPP.
    for _, element in ET.iterparse(body):  # noqa: S314
        if element.tag != _PARAGRAPH:
            continue
        text = "".join(
            (part.text or "")
            if part.tag == f"{_WORD}t"
            else _CHARACTERS.get(part.tag, "")
            for part in element.iter()
        )
        yield from text.replace("\N{NO-BREAK SPACE}", " ").split("\n")
        element.clear()


def select_asn1(lines: Iterable[str]) -> str:
    """Return the lines between the tags, without the tags.

    The examples in the documents have a different start tag.

    Raises:
        ExtractionError: There is no part, or a tag has no partner.
    """
    selected: list[str] = []
    is_open = False
    for line in lines:
        text = line.strip()
        if _START.match(text):
            if is_open:
                raise ExtractionError("a part starts in a different part")
            is_open = True
        elif _STOP.match(text):
            is_open = False
        elif is_open:
            selected.append(line.rstrip())
    if is_open:
        raise ExtractionError("the last part has no stop tag")
    if not selected:
        raise ExtractionError("the document has no ASN.1 part")
    return "\n".join(selected) + "\n"


def extract_asn1(document: Path) -> str:
    """Return the text of all modules of one Word file.

    Raises:
        ExtractionError: The parts of the document are not complete.
    """
    with (
        zipfile.ZipFile(document) as archive,
        archive.open("word/document.xml") as body,
    ):
        return select_asn1(_iterate_lines(body))


def write_modules(sources_file: Path, directory: Path) -> list[str]:
    """Write each asn1/ file of the list and return the names.

    Raises:
        PsimError: The list is not valid, or a document is not the right one.
    """
    sources = read_sources(sources_file)
    files = {source.file: source for source in sources.sources}
    names = [name for name in files if PurePosixPath(name).suffix == ".asn"]
    for name in names:
        document = f"docs/{PurePosixPath(name).stem}.docx"
        if document not in files:
            raise ExtractionError(f"{name}: {document} is not in the list")
        errors = list_spec_errors(
            sources.model_copy(update={"sources": (files[document],)}),
            directory,
        )
        if errors:
            raise ExtractionError(errors[0])
        try:
            text = extract_asn1(directory / document)
        except ExtractionError as err:
            raise ExtractionError(f"{document}: {err}") from err
        path = directory / name
        path.parent.mkdir(exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
    return names


def run(argv: list[str]) -> int:
    """Return 0 if all modules are written, or 1."""
    parser = argparse.ArgumentParser(
        prog=TOOL_NAME, description=__doc__, allow_abbrev=False
    )
    parser.add_argument("--sources", type=Path, required=True)
    parser.add_argument("--spec-dir", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        names = write_modules(args.sources, args.spec_dir)
    except PsimError as err:
        sys.stderr.write(f"{TOOL_NAME}: {err}\n")
        return 1
    sys.stdout.write("".join(f"{name}\n" for name in names))
    return 0


def main() -> int:
    """Run the tool with the arguments of the command line."""
    return run(sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())
