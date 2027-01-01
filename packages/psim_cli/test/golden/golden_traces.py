"""The golden traces that run through the nine stages, and their keys."""

from pathlib import Path
from typing import NamedTuple

from psim_cli.test.golden.golden_run import GoldenRun

# Each trace runs the nine stages. Those of the first tuple have one case, and
# their levels 5 and 6 are for its variant.
ONE_CASE = (
    "lab/4g/1a",
    "lab/4g/2a",
    "lab/4g/3a",
    "lab/4g/4a",
    "lab/4g/5a",
    "lab/4g/6a",
    "lab/4g/8a",
    "lab/4g/9a",
    "lab/4g/10a",
    "lab/5g/1a",
    "lab/5g/1b",
    "lab/5g/2a",
    "lab/5g/3a",
    "lab/5g/4a",
    "lab/5g/5a",
    "lab/5g/6a",
    "lab/5g/8a",
    "lab/5g/9a",
    "lab/5g/10a",
    "lab/5g/11a",
)
# The levels 5 and 6 of these traces are for each of their procedures.
LONG_TRACES = (
    "long/4g/one-ue",
    "long/4g/three-ues",
    "long/5g/one-ue",
    "long/5g/three-ues",
    "long/5g/sbi-tls",
)
# Secrets of the TLS connections of a trace, in its directory.
KEY_LOG = "keys/sslkeylog.txt"
# The network ciphers the NAS messages, and the pipeline has no key.
WITH_CIPHERED_NAS = ("long/4g/nas-ciphered", "long/5g/nas-ciphered")
# The traces that take longest come first, so that no process has to wait for
# one of them at the end.
ALL_TRACES = (*LONG_TRACES, *WITH_CIPHERED_NAS, *ONE_CASE)


class Golden(NamedTuple):
    """The result of the pipeline, and the place of what it must be."""

    run: GoldenRun
    expected: Path
