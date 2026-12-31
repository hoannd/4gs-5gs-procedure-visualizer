"""Rules for the map of the page Home, and for the way of the UE on it."""

from collections import Counter
from collections.abc import Iterator

from psim_core.authoring.content_issue import ContentIssue, ContentRule
from psim_core.authoring.content_set import ContentFile, ContentSet
from psim_core.authoring.source_document import Location
from psim_core.model.content_files import (
    InterfaceRules,
    LifelinesFile,
    StoryFile,
    TopologyFile,
)


def list_map_issues(content: ContentSet) -> Iterator[ContentIssue]:
    """Return places outside the grid, and names that do not exist."""
    vocabulary = content.get_model(LifelinesFile)
    lifelines = set(vocabulary.lifelines) if vocabulary else set()
    for file in content.list_files(TopologyFile):
        for location, message in _list_misplaced(file.model):
            yield file.report(ContentRule.REFERENCE_MAP, location, message)
        yield from _check_names(file, lifelines)
        yield from _check_links(file)
        for story in content.list_files(StoryFile):
            yield from _check_hotspots(file, story.model)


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
    for index, link in enumerate(topology.links):
        for col, row in link.via or ():
            if col >= grid.cols or row >= grid.rows:
                message = f"[{col}, {row}] is outside the grid"
                yield ("links", index, "via"), message
    yield from _list_misplaced_buses(topology)


def _list_misplaced_buses(
    topology: TopologyFile,
) -> Iterator[tuple[Location, str]]:
    grid = topology.grid
    columns = {node.key: node.at[0] for node in topology.nodes}
    for index, bus in enumerate(topology.buses):
        first, last = bus.cols
        if not (first < last < grid.cols and bus.row < grid.rows):
            message = f"the bus {bus.interface} is not a line in the grid"
            yield ("buses", index, "cols"), message
        for key in bus.nodes:
            if key in columns and not first <= columns[key] <= last:
                message = f"the bus {bus.interface} does not reach {key}"
                yield ("buses", index, "nodes"), message


def _check_links(file: ContentFile[TopologyFile]) -> Iterator[ContentIssue]:
    generation = file.model.generation
    for index, link in enumerate(file.model.links):
        if link.hidden and link.only_for is None:
            message = "no variant shows this link: write only_for"
            yield file.report(
                ContentRule.REFERENCE_MAP, ("links", index, "hidden"), message
            )
        # The variant can come later, so it needs no file yet.
        for name in link.only_for or ():
            if not name.startswith(f"{generation}/"):
                message = f"{name} is not a variant of {generation}"
                yield file.report(
                    ContentRule.REFERENCE_MAP,
                    ("links", index, "only_for"),
                    message,
                )


def _check_hotspots(
    file: ContentFile[TopologyFile], story: StoryFile
) -> Iterator[ContentIssue]:
    """Each case of the story has one hotspot (D.2.4)."""
    found = Counter(hotspot.case for hotspot in file.model.hotspots)
    told = {
        stage.case
        for stage in story.journey
        if file.model.generation in (stage.variants or {})
    }
    for case in sorted(told | found.keys()):
        if found[case] != 1:
            message = f"case {case} has {found[case]} hotspots, not 1"
            yield file.report(ContentRule.REFERENCE_MAP, ("hotspots",), message)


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
    for index, bus in enumerate(topology.buses):
        for key in bus.nodes:
            yield ("buses", index, "nodes"), "node", key
    yield ("ue", "start", "at"), "node", topology.ue.start.at
    for index, key in enumerate(topology.ue.tai_list):
        yield ("ue", "tai_list", index), "area", key
    for index, hotspot in enumerate(topology.hotspots):
        for place in hotspot.path or (hotspot.at,):
            yield ("hotspots", index), "node or point", place
        for key in hotspot.tai_list or ():
            yield ("hotspots", index, "tai_list"), "area", key


def list_map_interface_issues(content: ContentSet) -> Iterator[ContentIssue]:
    """Return lines whose interface does not join the nodes at their ends."""
    vocabulary = content.get_model(LifelinesFile)
    rules = content.get_model(InterfaceRules)
    if vocabulary is None or rules is None:
        return
    table = {rule.interface: rule for rule in rules.interfaces}
    for file in content.list_files(TopologyFile):
        types = {
            node.key: vocabulary.lifelines[node.lifeline].type
            for node in file.model.nodes
        }
        lines: list[tuple[Location, str, str, str]] = [
            (("links", index), link.interface, link.from_, link.to)
            for index, link in enumerate(file.model.links)
        ]
        for index, bus in enumerate(file.model.buses):
            first, *others = bus.nodes
            lines += [
                (("buses", index), bus.interface, first, other)
                for other in others
            ]
        for location, interface, left, right in lines:
            rule = table.get(interface)
            if rule is None or not rule.joins(types[left], types[right]):
                message = f"{interface} does not join {left} and {right}"
                yield file.report(
                    ContentRule.MEANING_INTERFACE, location, message
                )


def list_route_issues(content: ContentSet) -> Iterator[ContentIssue]:
    """Return stages of the story that the UE cannot reach on the map."""
    for story in content.list_files(StoryFile):
        for file in content.list_files(TopologyFile):
            for index, message in _follow_route(file.model, story.model):
                yield story.report(
                    ContentRule.MEANING_STORY, ("journey", index), message
                )


def _follow_route(
    topology: TopologyFile, story: StoryFile
) -> Iterator[tuple[int, str]]:
    """Move the UE from hotspot to hotspot (table D2-2)."""
    generation = topology.generation
    hotspots = {hotspot.case: hotspot for hotspot in topology.hotspots}
    areas = {node.key: node.area for node in topology.nodes}
    place = topology.ue.start.at
    registered = topology.ue.tai_list
    for index, stage in enumerate(story.journey):
        # A stage without `variants` plays at the place where the UE is.
        if generation not in (stage.variants or {}):
            continue
        hotspot = hotspots[stage.case]
        start, *_, end = hotspot.path or (hotspot.at, hotspot.at)
        # A point is outside the coverage. The UE can come back anywhere.
        if place in areas and start != place:
            yield (
                index,
                f"the {generation} map has the UE at {place}, "
                f"but case {stage.case} starts at {start}",
            )
        place = end or place
        registered = hotspot.tai_list or registered
        area = areas.get(place)
        if area is not None and area not in registered:
            yield (
                index,
                f"after case {stage.case}, the {generation} map has the UE "
                f"in {area}, which is not in its tai_list",
            )
