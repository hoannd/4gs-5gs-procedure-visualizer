"""Procedure Instances as a Parquet file (tree of SAD B.5.5)."""

from collections.abc import Sequence
from typing import Any, Final

from psim_adapters.parquet_file import TEXT, write_parquet
from psim_core.model import DecodeManifest, DetectionRun, ProcedureInstance
from psim_core.model.artifact_paths import (
    DETECTION_FILE,
    get_detection_directory,
)
from psim_core.model.identifiers import parse_run_counter
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts

_SCHEMA_VERSION: Final = 1
_INSTANCES_FILE: Final = "instances.parquet"
_COLUMNS: Final = {
    "number": "UINTEGER",
    "instance_id": TEXT,
    "ue": TEXT,
    "family": TEXT,
    "signature_id": TEXT,
    "variant_key": TEXT,
    "alternatives": "STRUCT(variant_key VARCHAR, score DOUBLE)[]",
    "outcome": TEXT,
    "confidence": (
        "STRUCT(score DOUBLE, completeness DOUBLE, ending DOUBLE, "
        "classification DOUBLE, linking DOUBLE)"
    ),
    "t_start": "BIGINT",
    "t_end": "BIGINT",
    "message_keys": "STRUCT(message_key VARCHAR, ref VARCHAR)[]",
    "coverage": "STRUCT(present VARCHAR[], absent VARCHAR[], "
    "hidden_messages UINTEGER)",
    "ciphered_count": "UINTEGER",
    "parent": TEXT,
    "children": "VARCHAR[]",
    "closed_by": TEXT,
    "origin": TEXT,
}


class DuckDBInstancesAdapter:
    """Adapter of ForStoringInstances."""

    def __init__(self, artifacts: ForStoringArtifacts) -> None:
        """Take the store that has the directory of each detection."""
        self._artifacts = artifacts

    def store(
        self,
        manifest: DecodeManifest,
        run: DetectionRun,
        instances: Sequence[ProcedureInstance],
    ) -> None:
        """Write the table and `detection.json` in one operation."""
        path = get_detection_directory(
            manifest.inputs.trace_id, manifest.manifest_id, run.detection_rev
        )
        with self._artifacts.store_directory(path) as directory:
            write_parquet(
                directory / _INSTANCES_FILE,
                _COLUMNS,
                map(_build_row, instances),
                "number",
                {
                    "schema_version": _SCHEMA_VERSION,
                    "detection_rev": run.detection_rev,
                },
            )
            (directory / DETECTION_FILE).write_bytes(run.to_json())


def _build_row(instance: ProcedureInstance) -> dict[str, Any]:
    row = instance.model_dump(mode="json", exclude={"ue_id", "detection_rev"})
    _, number = parse_run_counter(instance.instance_id)
    return row | {"ue": instance.ue_id, "number": number}
