"""Detect and bind 4g/11a without a trace.

No lab trace has S10 yet (ADR-PSIM-086). So this test builds one message for
each step of the real content, and runs S5, S6 and S7 with the real signatures.
It can't show that a real network sends these messages in this order.
"""

import json
from pathlib import Path
from typing import Any, Final

import pytest

from psim_adapters.filesystem.filesystem_content_sources_adapter import (
    FilesystemContentSourcesAdapter,
)
from psim_adapters.input_files import read_signatures
from psim_core.authoring.content_set import list_message_steps, load_content
from psim_core.authoring.usecases.build_content_use_case import (
    BuildScenariosUseCase,
)
from psim_core.authoring.usecases.validate_content_use_case import (
    ValidateContentUseCase,
)
from psim_core.correlation.link_rule_set import LinkRuleSet
from psim_core.model import LinkRules, MessageRecord, TopologyMap
from psim_core.model.artifact_paths import (
    TOPOLOGY_FILE,
    get_index_directory,
    get_manifest_directory,
)
from psim_core.model.scenario import MessageStep
from psim_core.model.vocabulary import BindingState
from psim_core.test.evidence_stages import EvidenceStages, build_fake_stages
from psim_core.test.fake_content_adapter import FakeContentAdapter
from psim_core.test.pipeline_samples import INPUTS, PLAIN_MANIFEST
from psim_core.test.signalling_samples import build_message

CONTENT: Final = Path(__file__).resolve().parents[3] / "content"
CONTENT_REV: Final = "c0ffee654321"
VARIANT: Final = "4g/11a"
ATTACH_REQUEST: Final = "nas-eps.AttachRequest"
IDENTIFICATION_REQUEST: Final = "gtpv2.IdentificationRequest"
IDENTIFICATION_RESPONSE: Final = "gtpv2.IdentificationResponse"
# The message that carries another one has the number before it.
CARRIERS: Final = {
    ATTACH_REQUEST: "s1ap.InitialUEMessage",
    "nas-eps.AttachAccept": "s1ap.InitialContextSetupRequest",
}
NODES: Final = {
    "enb": "eNB",
    "new_mme": "MME 2",
    "old_mme": "MME",
    "hss": "HSS",
    "sgw": "S-GW",
    "pgw": "P-GW",
    "pcrf": "PCRF",
}
LINK: Final = [{"kind": "link", "value": "7", "scope": "UE"}]


@pytest.fixture(name="steps", scope="module")
def _steps() -> dict[str, MessageStep]:
    content, issues = load_content(FilesystemContentSourcesAdapter(CONTENT))
    assert issues == []
    file = content.map_variants()[VARIANT]
    return {
        placed.step_id: step
        for placed, step in list_message_steps(file)
        if step.observable
    }


def _build_messages(
    steps: dict[str, MessageStep], cause_class: str
) -> list[MessageRecord]:
    """Build one message for each step, and the copy of the request on S10."""
    messages = []
    frames: dict[str, int] = {}
    for number, step in enumerate(steps.values(), 1):
        assert step.match is not None
        name = step.match.msg_type
        assert name is not None
        values: dict[str, Any] = {
            "attrs": {
                key.removeprefix("attrs."): value
                for key, value in (step.match.where or {}).items()
            },
            "ids": LINK,
            "protocol": name.rpartition(".")[0],
            "src_node": NODES.get(step.from_, "ue"),
            "dst_node": NODES.get(step.to, "ue"),
            "interface": step.interface,
        }
        if name == ATTACH_REQUEST:
            values["attrs"] = {"id_type": "guti"}
        if name == IDENTIFICATION_RESPONSE:
            values["cause_class"] = cause_class
        frames[name] = number
        messages.append((number, name, values))
    built = []
    for number, name, values in messages:
        carrier = CARRIERS.get(name)
        if carrier is None:
            place: dict[str, Any] = {"frame": number}
        else:
            frame = frames[carrier]
            place = {"frame": frame, "sub": 1, "parent_sub": 0}
        built.append(_build(place, name, values))
        if name == IDENTIFICATION_REQUEST:
            copied = {"frame": number, "sub": 1, "parent_sub": 0}
            attrs = {"attrs": {"id_type": "guti"}}
            built.append(_build(copied, ATTACH_REQUEST, values | attrs))
    return sorted(built, key=lambda item: (item.frame, item.sub))


def _build(
    place: dict[str, Any], name: str, values: dict[str, Any]
) -> MessageRecord:
    others = values | place
    frame = others.pop("frame")
    return build_message(frame, name, at=frame / 100, **others)


def _build_stages(
    directory: Path, messages: list[MessageRecord]
) -> EvidenceStages:
    stages = build_fake_stages(directory)
    # The fake stages start with the messages of another procedure.
    stages.artifacts.remove(
        get_index_directory(INPUTS.trace_id, PLAIN_MANIFEST.manifest_id)
    )
    stages.index.store(PLAIN_MANIFEST, messages)
    place = get_manifest_directory(INPUTS.trace_id, PLAIN_MANIFEST.manifest_id)
    topology = TopologyMap.from_document(
        {
            "schema_version": 1,
            "trace": INPUTS.trace_id,
            "nodes": [
                {
                    "name": name,
                    "type": role.removeprefix("new_").removeprefix("old_"),
                    "addresses": [f"192.0.2.{number}"],
                }
                for number, (role, name) in enumerate(NODES.items(), 1)
            ],
        }
    )
    stages.artifacts.store(place / TOPOLOGY_FILE, topology.to_json())
    adapters = sorted({item.protocol for item in messages})
    rule = {
        "rule": "link",
        "kind": "addressed",
        "adapters": adapters,
        "ids": ["link"],
        "strength": "strong",
    }
    stages.rules = LinkRuleSet(
        "1" * 12, (LinkRules.model_validate_json(json.dumps([rule])),)
    )
    stages.signatures = read_signatures(CONTENT)
    return stages


def test_given_context_from_old_mme_when_bound_then_each_step_has_its_message(
    steps: dict[str, MessageStep], tmp_path: Path
) -> None:
    messages = _build_messages(steps, "accept")
    stages = _build_stages(tmp_path, messages)
    BuildScenariosUseCase(
        ValidateContentUseCase(
            FilesystemContentSourcesAdapter(CONTENT),
            FakeContentAdapter(stages.artifacts),
        ),
        stages.artifacts,
    ).execute(CONTENT_REV)

    instance_id = stages.find_instance(PLAIN_MANIFEST.manifest_id)
    instance = stages.entries.retrieve_instance(instance_id)
    stages.bind.execute(instance_id, CONTENT_REV)

    assert instance.variant_key == VARIANT
    bindings = stages.entries.retrieve_bindings(instance_id, CONTENT_REV)
    names = {item.key: item.msg_type for item in messages}
    bound = {
        item.step_id: [names[key] for key in item.message_keys]
        for item in bindings
        if item.state is not BindingState.NO_PACKET
    }
    assert bound == {
        step_id: [step.match.msg_type]
        for step_id, step in steps.items()
        if step.match is not None
    }


def test_given_error_from_old_mme_when_detected_then_it_is_not_11a(
    steps: dict[str, MessageStep], tmp_path: Path
) -> None:
    stages = _build_stages(tmp_path, _build_messages(steps, "reject"))

    instance_id = stages.find_instance(PLAIN_MANIFEST.manifest_id)

    instance = stages.entries.retrieve_instance(instance_id)
    assert instance.variant_key == "4g/11b"
