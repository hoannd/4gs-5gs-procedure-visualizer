import { type ReactNode, useEffect, useMemo, useRef } from "react";

import type {
  DisplayedState,
  TopologyFile,
} from "../schema/built-content-1.gen";
import { useTranslation } from "../ui/messages";
import { UEStateSymbol } from "../ui/UEStateSymbol";
import {
  BADGE_RADIUS,
  type HotspotLayout,
  type Label,
  layoutMap,
  type MapLayout,
} from "./map-layout";
import type { UEPlace } from "./story-place";
import "./story-map.css";

interface StoryMapProps {
  topology: TopologyFile;
  place: UEPlace;
  displayed: DisplayedState | undefined;
  selectedCase: number | null;
  showsHiddenNodes: boolean;
  /** Put the drawing of a case in a link, which this module does not know. */
  renderLink: (hotspot: HotspotLayout, content: ReactNode) => ReactNode;
}

/** The map of one generation in a box that scrolls when it is too narrow. */
export function StoryMap(props: StoryMapProps) {
  const { topology, place, selectedCase, showsHiddenNodes } = props;
  const { messages, pickText } = useTranslation();
  const box = useRef<HTMLDivElement>(null);
  const layout = useMemo(
    () =>
      layoutMap({
        topology,
        place,
        showsHiddenNodes,
        pickText,
        registeredLabel: messages.registeredAreas,
      }),
    [topology, place, showsHiddenNodes, pickText, messages],
  );
  const middle = layout.ue.station.x / layout.width;

  useEffect(() => {
    const element = box.current;
    element?.scrollTo({
      left: middle * element.scrollWidth - element.clientWidth / 2,
    });
  }, [middle, selectedCase]);

  return (
    <div ref={box} className="story-map-box">
      <MapDrawing
        layout={layout}
        name={messages.mapName.replace(
          "{}",
          topology.generation === "4g" ? "4G" : "5GS",
        )}
        displayed={props.displayed}
        ueLabel={[
          messages.ueName,
          ...(props.displayed ? [pickText(props.displayed.label)] : []),
        ].join(" · ")}
        selectedCase={selectedCase}
        renderLink={props.renderLink}
      />
    </div>
  );
}

interface MapDrawingProps {
  layout: MapLayout;
  name: string;
  displayed: DisplayedState | undefined;
  ueLabel: string;
  selectedCase: number | null;
  renderLink: StoryMapProps["renderLink"];
}

export function MapDrawing(props: MapDrawingProps) {
  const { layout, displayed, ueLabel, selectedCase } = props;
  const { ue, registered } = layout;
  return (
    <svg
      className="story-map"
      viewBox={`-1 -1 ${String(layout.width + 2)} ${String(layout.height + 2)}`}
      role="group"
      aria-label={props.name}
    >
      {layout.areas.map(({ key, kind, box, label }) => (
        <g key={key} className="map-area" data-kind={kind}>
          <rect {...box} rx={10} />
          <MapText {...label} />
        </g>
      ))}
      {registered && <path className="map-registered" d={registered.path} />}
      {layout.lines.map((line) => (
        <path
          key={line.key}
          className="map-line"
          d={line.path}
          data-active={line.isActive || undefined}
          data-station={line.isOfStation || undefined}
          data-special={line.isSpecial || undefined}
        >
          <title>{line.interface}</title>
        </path>
      ))}
      {layout.buses.map((bus) => (
        <g key={bus.interface}>
          <path className="map-line" d={bus.stubs} />
          <path className="map-bus" d={bus.path} />
        </g>
      ))}
      {layout.hotspots.map(
        ({ case: number, way }) =>
          way && (
            <g
              key={number}
              className="map-way"
              data-selected={number === selectedCase || undefined}
            >
              <path className="map-way-line" d={way.path} />
              <path className="map-way-arrow" d={way.arrow} />
            </g>
          ),
      )}
      <g className="map-interfaces">
        {layout.lines.map(
          ({ key, label }) => label && <MapText key={key} {...label} />,
        )}
        {layout.buses.map(({ interface: name, label }) => (
          <MapText key={name} {...label} />
        ))}
      </g>
      {registered && (
        <g className="map-registered-label">
          <MapText {...registered.label} />
        </g>
      )}
      {layout.nodes.map(({ box, label, isShared, isOptional }) => (
        // By its place, so that the switch of 4G and 5GS renames the node.
        <g
          key={`${String(box.x)}-${String(box.y)}`}
          className="map-node"
          data-shared={isShared || undefined}
          data-optional={isOptional || undefined}
        >
          <rect {...box} rx={6} />
          <text
            key={label}
            x={box.x + box.width / 2}
            y={box.y + box.height / 2 + 5}
            textAnchor="middle"
          >
            {label}
          </text>
        </g>
      ))}
      <g
        className="map-ue"
        transform={`translate(${String(ue.x)} ${String(ue.y)})`}
      >
        <rect
          width={estimateWidth(ueLabel) + 32}
          height={ue.height}
          rx={ue.height / 2}
        />
        {displayed && (
          <UEStateSymbol
            x={14}
            y={ue.height / 2}
            color={displayed.color}
            shape={displayed.shape}
          />
        )}
        <text x={26} y={ue.height / 2 + 4.5}>
          {ueLabel}
        </text>
      </g>
      {layout.hotspots.map((hotspot) => (
        <g
          key={hotspot.case}
          className="map-hotspot"
          data-case={hotspot.case}
          data-selected={hotspot.case === selectedCase || undefined}
        >
          {props.renderLink(hotspot, <HotspotContent {...hotspot} />)}
        </g>
      ))}
    </svg>
  );
}

function HotspotContent({ case: number, badge, label }: HotspotLayout) {
  return (
    <>
      <HotspotArea badge={badge} label={label} />
      <circle cx={badge.x} cy={badge.y} r={BADGE_RADIUS} />
      <text
        className="map-hotspot-number"
        x={badge.x}
        y={badge.y + 4.5}
        textAnchor="middle"
      >
        {number}
      </text>
      <MapText {...label} />
    </>
  );
}

/** The whole place of a hotspot reacts to the pointer. */
function HotspotArea({ badge, label }: Pick<HotspotLayout, "badge" | "label">) {
  const width = estimateWidth(label.text);
  const start =
    label.anchor === "start"
      ? label.x
      : label.x - (label.anchor === "end" ? width : width / 2);
  const left = Math.min(badge.x - BADGE_RADIUS, start) - 5;
  const right = Math.max(badge.x + BADGE_RADIUS, start + width) + 5;
  const top = badge.y - BADGE_RADIUS - 3;
  const bottom = Math.max(badge.y + BADGE_RADIUS, label.y + 3) + 3;
  return (
    <rect
      className="map-hotspot-area"
      x={left}
      y={top}
      width={right - left}
      height={bottom - top}
      rx={6}
    />
  );
}

/** Wide enough for the text of the map in most fonts. */
function estimateWidth(text: string): number {
  return Math.ceil(text.normalize("NFC").length * 7.8);
}

function MapText({ text, x, y, anchor }: Label) {
  return (
    <text x={x} y={y} textAnchor={anchor}>
      {text}
    </text>
  );
}
