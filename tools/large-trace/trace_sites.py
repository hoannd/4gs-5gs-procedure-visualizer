"""What the build knows about the large trace: its nodes and its subscribers.

R0 correlates the messages of one UE only, so S5 refuses the large trace. The
measurements take the UE of each message from here: a session has one UE.
"""

from pathlib import Path
from typing import Any, Final

from ruamel.yaml import YAML

from build_large_trace import SESSION_PERIOD_NS, START_NS
from identifier_forms import Form
from lab_sources import SITE_COUNT, SOURCES, Source
from psim_core.model import TopologyMap

_LANE_COUNT: Final = SITE_COUNT * len(SOURCES)


def build_topology(golden: Path, trace_id: str) -> TopologyMap:
    """Return the nodes of all sites of a large trace."""
    nodes: list[dict[str, Any]] = []
    for source in SOURCES:
        path = (golden / source.path).with_name("topology.yaml")
        lab = YAML(typ="safe").load(path.read_text(encoding="utf-8"))
        nodes += [
            node
            | {
                "name": f"{node['name']}-{source.name}-{site:02}",
                "addresses": [
                    _move_address(address, source, site)
                    for address in node["addresses"]
                ],
            }
            for site in range(SITE_COUNT)
            for node in lab["nodes"]
        ]
    return TopologyMap.from_document(
        {"schema_version": 1, "trace": trace_id, "nodes": nodes}
    )


def _list_networks(source: Source, site: int) -> list[tuple[str, str]]:
    """Return the networks of the lab and of one site, such as `10.40.0.`."""
    return [
        (old, new)
        for form, old, new in source.list_address_rules(site)
        if form is Form.TEXT
    ]


def _move_address(address: str, source: Source, site: int) -> str:
    for old, new in _list_networks(source, site):
        if address.startswith(old):
            return new + address.removeprefix(old)
    return address


def list_networks(source_name: str) -> list[str]:
    """Return the networks of all copies of one source."""
    return [
        new
        for source in SOURCES
        if source.name == source_name
        for site in range(SITE_COUNT)
        for _, new in _list_networks(source, site)
    ]


def build_timeline_query(ue_prefix: str) -> str:
    """Return the SQL that gives each message of an index to its UE.

    Args:
        ue_prefix: Start of the UE IDs, such as `ue-88b53325b9e3-`.
    """
    # Each site has its own networks, and its sessions follow each other.
    networks = ", ".join(
        f"('{new}', {site * len(SOURCES) + index})"
        for index, source in enumerate(SOURCES)
        for site in range(SITE_COUNT)
        for _, new in _list_networks(source, site)
    )
    lane_start = f"{START_NS} + lane * {SESSION_PERIOD_NS} // {_LANE_COUNT}"
    return f"""
        SELECT frame, sub,
               '{ue_prefix}' || (
                   (ts - ({lane_start})) // {SESSION_PERIOD_NS}
                       * {_LANE_COUNT} + lane
               ) AS ue,
               'shared_value' AS link, 'strong' AS strength
        FROM read_parquet($index) AS m
        JOIN (VALUES {networks}) AS n(network, lane)
          ON n.network = regexp_extract(m.src_ip, '^[0-9]+[.][0-9]+[.][0-9]+[.]')
        ORDER BY frame, sub
    """  # noqa: E501, S608 - only constants of this program
