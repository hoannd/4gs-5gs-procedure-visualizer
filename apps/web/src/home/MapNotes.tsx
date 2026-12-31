import type { StatesFile, TopologyFile } from "../schema/built-content-1.gen";
import { useTranslation } from "../ui/messages";
import { UEStateBadge } from "../ui/UEStateBadge";
import type { UEPlace } from "./story-place";

interface MapStatusProps {
  topology: TopologyFile;
  states: StatesFile | null;
  place: UEPlace;
  caseNumber: number;
}

/** What the map shows about the UE, in words (E.2.3). */
export function MapStatus(props: MapStatusProps) {
  const { topology, states, place, caseNumber } = props;
  const { messages, pickText } = useTranslation();
  const station = topology.nodes.find(({ key }) => key === place.at);
  const areas = topology.areas
    .filter(({ key }) => place.areas.includes(key))
    .map(({ label }) => pickText(label));
  return (
    <p className="screen-band" role="status">
      <strong>{messages.ueBeforeCase.replace("{}", String(caseNumber))}</strong>
      <span>
        {station
          ? messages.ueAt.replace("{}", pickText(station.label))
          : messages.ueOutside}
      </span>
      <UEStateBadge
        state={place.state}
        states={states}
        generation={topology.generation}
      />
      {areas.length > 0 && (
        <span>
          {messages.registeredAreas}: {areas.join(", ")}
        </span>
      )}
    </p>
  );
}

interface MapLegendProps {
  topology: TopologyFile;
  states: StatesFile | null;
  showsHiddenNodes: boolean;
  onHiddenNodesChange: (isVisible: boolean) => void;
}

/** The signs of the map, for the states that the generation has. */
export function MapLegend(props: MapLegendProps) {
  const { topology, states, showsHiddenNodes, onHiddenNodesChange } = props;
  const { messages, pickText } = useTranslation();
  const hidden = topology.nodes.filter((node) => node.hidden);
  const displayed = Object.entries(states?.states ?? {}).filter(
    ([, { when }]) => topology.generation in when,
  );
  return (
    <ul className="map-legend" aria-label={messages.legend}>
      {displayed.map(([key, state]) => (
        <li key={key}>
          <span
            className="ue-state-symbol"
            data-color={state.color}
            data-shape={state.shape}
            aria-hidden="true"
          />
          {pickText(state.label)}
        </li>
      ))}
      <li>
        <span className="map-legend-line" data-line="active" />
        {messages.activeLine}
      </li>
      <li>
        <span className="map-legend-line" data-line="registered" />
        {messages.registeredAreas}
      </li>
      <li>
        <span className="map-legend-line" data-line="way" />
        {messages.wayOfUE}
      </li>
      {hidden.length > 0 && (
        <li>
          <label>
            <input
              type="checkbox"
              checked={showsHiddenNodes}
              onChange={(event) => {
                onHiddenNodesChange(event.target.checked);
              }}
            />
            {messages.showHiddenNodes.replace(
              "{}",
              hidden.map(({ label }) => pickText(label)).join(", "),
            )}
          </label>
        </li>
      )}
    </ul>
  );
}
