"""Second layer of table D1-8 for the map of the page Home."""

from collections.abc import Iterator

from psim_core.authoring.content_issue import ContentIssue, ContentRule
from psim_core.authoring.content_set import ContentFile, ContentSet
from psim_core.authoring.source_document import Location
from psim_core.model.content_files import LifelinesFile, TopologyFile


def list_map_issues(content: ContentSet) -> Iterator[ContentIssue]:
    """Return places outside the grid, and names that do not exist."""
    vocabulary = content.get_model(LifelinesFile)
    lifelines = set(vocabulary.lifelines) if vocabulary else set()
    for file in content.list_files(TopologyFile):
        for location, message in _list_misplaced(file.model):
            yield file.report(ContentRule.REFERENCE_MAP, location, message)
        yield from _check_names(file, lifelines)


def _list_misplaced(topology: TopologyFile) -> Iterator[tuple[Location, str]]:
    grid = topology.grid
    for index, area in enumerate(topology.areas):
        left, top, right, bottom = area.cells
        if not (left < right <= grid.cols and top < bottom <= grid.rows):
            message = f"area {area.key} is not a rectangle in the grid"
            yield ("areas", index, "cells"), message
    places = [
        *(
            ("nodes", i, node.key, node.at)
            for i, node in enumerate(topology.nodes)
        ),
        *(
            ("points", i, point.key, point.at)
            for i, point in enumerate(topology.points)
        ),
    ]
    for name, index, key, (col, row) in places:
        if col >= grid.cols or row >= grid.rows:
            yield (name, index, "at"), f"{key} is outside the grid"


def _check_names(
    file: ContentFile[TopologyFile], lifelines: set[str]
) -> Iterator[ContentIssue]:
    topology = file.model
    nodes = {node.key for node in topology.nodes}
    known = {
        "lifeline": lifelines,
        "area": {area.key for area in topology.areas},
        "node": nodes,
        "node or point": nodes | {point.key for point in topology.points},
    }
    for location, kind, key in _list_names(topology):
        if key is not None and key not in known[kind]:
            yield file.report(
                ContentRule.REFERENCE_MAP, location, f"no {kind} {key}"
            )


def _list_names(
    topology: TopologyFile,
) -> Iterator[tuple[Location, str, str | None]]:
    """Return each name in the file, with the kind of thing it names."""
    for index, area in enumerate(topology.areas):
        yield ("areas", index, "parent"), "area", area.parent
    for index, node in enumerate(topology.nodes):
        yield ("nodes", index, "area"), "area", node.area
        yield ("nodes", index, "lifeline"), "lifeline", node.lifeline
    for index, link in enumerate(topology.links):
        yield ("links", index, "from"), "node", link.from_
        yield ("links", index, "to"), "node", link.to
    yield ("ue", "start", "at"), "node", topology.ue.start.at
    for index, key in enumerate(topology.ue.tai_list):
        yield ("ue", "tai_list", index), "area", key
    for index, hotspot in enumerate(topology.hotspots):
        for place in hotspot.path or (hotspot.at,):
            yield ("hotspots", index), "node or point", place
