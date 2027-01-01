import { Fragment, type KeyboardEvent, type ReactNode } from "react";

import type {
  BandLayout,
  DiagramLayout,
  LifelineLayout,
  PhaseLayout,
  Point,
  StepLayout,
  StepShape,
  TunnelShape,
} from "../render/diagram";
import { SUMMARY_SLOT } from "../render/layout-body";
import type { PageRow } from "../render/page-rows";
import { TUNNEL_HEIGHT } from "../render/plan-step";
import { isSelectable, type Step } from "../render/step";
import { TEXT_STYLES, type TextLine } from "../render/text";
import type { DisplayedState } from "../schema/built-content-1.gen";
import {
  countStates,
  type PhaseDescription,
  type StateCounts,
} from "./step-states";
import { UEStateSymbol } from "../ui/UEStateSymbol";
import type { PackBinding } from "../schema/evidence-pack-1.gen";
import { BindingSymbol, PartialMark, TimerSymbol } from "./DiagramSymbols";

/** The lifelines of the step below the pointer. */
type Highlight = ReadonlySet<string>;

const NOTHING: ReadonlySet<string> = new Set();

function isHighlighted({ members }: LifelineLayout, keys: Highlight) {
  return members.some((key) => keys.has(key)) || undefined;
}

export interface DiagramHeaderProps {
  layout: DiagramLayout;
  highlighted?: Highlight;
  /** Fold or open a group. The toolbar has the same for the keyboard. */
  onGroupToggle?: (group: string) => void;
  /** The size on the page for one unit of the layout. */
  scale?: number;
}

/** The names of the lifelines. They stay visible while the body scrolls. */
export function DiagramHeader(props: DiagramHeaderProps) {
  const { layout, scale = 1, highlighted = NOTHING, onGroupToggle } = props;
  const { width, headerHeight, groups, lifelines } = layout;
  return (
    <svg
      className="diagram-header"
      width={width * scale}
      height={headerHeight * scale}
      viewBox={`0 0 ${String(width)} ${String(headerHeight)}`}
      aria-hidden="true"
    >
      {groups.map((group) => (
        <g key={group.key}>
          <rect
            className="group"
            x={group.x}
            y={1}
            width={group.width}
            height={headerHeight + 10}
            rx={6}
          />
          <g
            className={group.marker ? "fold" : undefined}
            onClick={
              group.marker && onGroupToggle
                ? () => {
                    onGroupToggle(group.group);
                  }
                : undefined
            }
          >
            {group.marker && (
              <>
                <rect
                  className="fold-area"
                  x={group.x}
                  y={1}
                  width={group.width}
                  height={24}
                />
                <FoldMarker at={group.marker} isFolded={group.isCollapsed} />
              </>
            )}
            <TextLines lines={group.texts} />
          </g>
        </g>
      ))}
      {lifelines.map((lifeline) => (
        <g
          key={lifeline.key}
          data-lifeline={lifeline.key}
          data-highlighted={isHighlighted(lifeline, highlighted)}
        >
          <rect className="lifeline-box" {...lifeline.box} rx={4} />
          <TextLines lines={lifeline.texts} />
        </g>
      ))}
    </svg>
  );
}

export interface DiagramBodyProps {
  layout: DiagramLayout;
  scale?: number;
  /** Show only this part of the height. */
  row?: PageRow;
  /** `null` when there is no pack. Then no arrow shows a state. */
  bindings: ReadonlyMap<string, PackBinding> | null;
  displayedStates: ReadonlyMap<string, DisplayedState>;
  selectedStepId: string | null;
  /** In a comparison, the steps that belong to the chosen one. */
  counterpartIds?: readonly string[];
  highlighted?: Highlight;
  /** Steps that a filter does not want. They stay, but they are pale. */
  dimmedSteps?: ReadonlySet<string>;
  /** Steps that the search found. */
  foundSteps?: ReadonlySet<string>;
  describePhase?: (phase: PhaseDescription) => string;
  onPhaseToggle?: (key: string) => void;
  describeStep: (step: Step) => string;
  /** Put the elements of a step into its link. */
  renderLink: (step: Step, content: ReactNode) => ReactNode;
}

/** Draw the layout. This component does not choose any place (E.3.1). */
export function DiagramBody(props: DiagramBodyProps) {
  const { layout, scale = 1, highlighted = NOTHING } = props;
  const { width, bodyHeight } = layout;
  const { top, height } = props.row ?? { top: 0, height: bodyHeight };
  return (
    <svg
      className="diagram-body"
      width={width * scale}
      height={height * scale}
      viewBox={`0 ${String(top)} ${String(width)} ${String(height)}`}
    >
      {layout.phases.map((phase) => (
        <rect key={phase.key} className="phase" {...phase.box} />
      ))}
      {layout.bands.map((band) => (
        <rect key={band.key} className="band-box" {...band.box} />
      ))}
      {layout.groups.map((group) => (
        <rect
          key={group.key}
          className="group"
          x={group.x}
          y={-10}
          width={group.width}
          height={bodyHeight + 9}
          rx={6}
        />
      ))}
      {layout.lifelines.map((lifeline) => (
        <line
          key={lifeline.key}
          className="lifeline"
          data-highlighted={isHighlighted(lifeline, highlighted)}
          x1={lifeline.x}
          y1={0}
          x2={lifeline.x}
          y2={bodyHeight - 8}
        />
      ))}
      {layout.bands.map((band) => (
        <BandGroup key={band.key} band={band} />
      ))}
      {layout.phases.map((phase) => (
        <PhaseTitle key={phase.key} phase={phase} {...props} />
      ))}
      {layout.hidden.map((item) => (
        <g key={item.stepId} data-hidden-from={item.stepId}>
          <TextLines lines={item.texts} />
        </g>
      ))}
      {layout.steps.map((item) => (
        <StepGroup key={item.step.id} item={item} {...props} />
      ))}
    </svg>
  );
}

function BandGroup({ band }: { band: BandLayout }) {
  const { displayed, symbol } = band;
  return (
    <g className="band" data-band={band.key}>
      {symbol && displayed && (
        <UEStateSymbol
          {...symbol}
          color={displayed.color}
          shape={displayed.shape}
        />
      )}
      {band.tunnels.map((tunnel) => (
        <Tunnel key={tunnel.y} {...tunnel} />
      ))}
      <TextLines lines={band.texts} />
    </g>
  );
}

/** The title folds and opens its phase, like a button (E.3.5). */
function PhaseTitle(props: DiagramBodyProps & { phase: PhaseLayout }) {
  const { phase, bindings, foundSteps, describePhase, onPhaseToggle } = props;
  const { key, isCollapsed, summary, stepIds } = phase;
  const counts = bindings ? countStates(bindings, stepIds) : null;
  const toggle = () => {
    onPhaseToggle?.(key);
  };
  return (
    <g
      className="fold phase-title"
      data-phase={key}
      data-found={
        (isCollapsed && stepIds.some((id) => foundSteps?.has(id))) || undefined
      }
      role="button"
      tabIndex={0}
      aria-expanded={!isCollapsed}
      aria-label={describePhase?.({ key, stepCount: stepIds.length, counts })}
      onClick={toggle}
      onKeyDown={(event: KeyboardEvent) => {
        if (event.key === "Enter" || event.key === " ") {
          event.preventDefault();
          toggle();
        }
      }}
    >
      <rect className="fold-area" {...phase.titleArea} />
      <FoldMarker at={phase.marker} isFolded={isCollapsed} />
      <TextLines lines={phase.texts} />
      {summary &&
        listSummary(counts).map(([state, count], index) => {
          const x = summary.x + index * SUMMARY_SLOT + 8;
          const y = summary.y + summary.height / 2;
          return (
            <g key={state} data-state={state}>
              <BindingSymbol
                x={x}
                y={y}
                state={state}
                messageCount={1}
                isObservable
              />
              <text
                className="text-detail"
                x={x + 10}
                y={y + 4}
                fontSize={TEXT_STYLES.detail.size}
              >
                {count}
              </text>
            </g>
          );
        })}
    </g>
  );
}

/**
 * One symbol for each state that occurs. The symbol of several packets has a
 * number inside, which would be hard to read next to the count.
 */
function listSummary(counts: StateCounts | null) {
  if (!counts) {
    return [];
  }
  const items = [
    ["BOUND", counts.BOUND + counts.BOUND_MULTI],
    ["CIPHERED", counts.CIPHERED],
    ["NO_PACKET", counts.NO_PACKET],
  ] as const;
  return items.filter(([, count]) => count > 0);
}

function FoldMarker({ at, isFolded }: { at: Point; isFolded: boolean }) {
  return (
    <path
      className="fold-marker"
      transform={`translate(${String(at.x)} ${String(at.y)})`}
      d={isFolded ? "M-3 -4.5L3.5 0L-3 4.5Z" : "M-4.5 -3L0 3.5L4.5 -3Z"}
    />
  );
}

function StepGroup({
  item,
  dimmedSteps,
  foundSteps,
  bindings,
  displayedStates,
  selectedStepId,
  counterpartIds,
  describeStep,
  renderLink,
}: DiagramBodyProps & { item: StepLayout }) {
  const { step, area, shape, texts, symbol, mark } = item;
  const binding = step.kind === "message" ? bindings?.get(step.id) : undefined;
  const displayed = displayedStates.get(step.id);
  const isSelected =
    step.id === selectedStepId || counterpartIds?.includes(step.id);
  const content = (
    <>
      {/* The frame at the pointer tells more about a message. */}
      {step.kind !== "message" && <title>{describeStep(step)}</title>}
      <rect className="step-area" {...area} rx={4} />
      <Shape shape={shape} />
      {/* Before the symbols, in the order of the name of the step. */}
      <TextLines lines={texts} />
      {symbol && binding && step.kind === "message" && (
        <BindingSymbol
          {...symbol}
          state={binding.state}
          messageCount={binding.message_keys.length}
          isObservable={step.observable !== false}
        />
      )}
      {mark && binding?.decode_quality === "partial" && (
        <PartialMark {...mark} />
      )}
      {symbol && displayed && (
        <UEStateSymbol
          {...symbol}
          color={displayed.color}
          shape={displayed.shape}
        />
      )}
    </>
  );
  return (
    <g
      className="diagram-step"
      data-step={step.id}
      data-kind={step.kind}
      data-state={binding?.state}
      data-selected={isSelected ? true : undefined}
      data-dimmed={dimmedSteps?.has(step.id) ? true : undefined}
      data-found={foundSteps?.has(step.id) ? true : undefined}
    >
      {isSelectable(step) ? renderLink(step, content) : content}
    </g>
  );
}

function Shape({ shape }: { shape: StepShape }) {
  switch (shape.kind) {
    case "arrow": {
      const { fromX, toX, y, stops, passedX } = shape;
      const back = toX > fromX ? -1 : 1;
      return (
        <>
          <line className="arrow" x1={fromX} y1={y} x2={toX} y2={y} />
          <path
            className="arrow-head"
            d={`M${String(toX)} ${String(y)}l${String(back * 10)} -5v10z`}
          />
          {stops.map((x) => (
            <circle key={x} className="arrow-stop" cx={x} cy={y} r={4} />
          ))}
          {passedX !== null && (
            <circle className="arrow-pass" cx={passedX} cy={y} r={3.5} />
          )}
        </>
      );
    }
    case "box":
      return <rect className="action" {...shape.box} rx={8} />;
    case "pill":
      return <rect className="state" {...shape.box} rx={16} />;
    case "note":
      return <rect className="note" {...shape.box} />;
    case "timer":
      return <TimerSymbol {...shape} />;
    case "tunnel":
      return <Tunnel {...shape} />;
  }
}

function Tunnel(shape: TunnelShape) {
  const { left, right, y, event, blockedX } = shape;
  return (
    <g className="tunnel" data-event={event}>
      <rect
        x={left}
        y={y - TUNNEL_HEIGHT / 2}
        width={right - left}
        height={TUNNEL_HEIGHT}
      />
      {event === "modified" && <line x1={left} y1={y} x2={right} y2={y} />}
      {blockedX !== null && (
        <line
          className="tunnel-end"
          x1={blockedX}
          y1={y - TUNNEL_HEIGHT}
          x2={blockedX}
          y2={y + TUNNEL_HEIGHT}
        />
      )}
    </g>
  );
}

function TextLines({ lines }: { lines: TextLine[] }) {
  // The space is not visible. It keeps two lines from being read as one word.
  return lines.map((line) => (
    <Fragment key={`${String(line.x)} ${String(line.y)}`}>
      <text
        className={`text-${line.role}`}
        x={line.x}
        y={line.y}
        fontSize={TEXT_STYLES[line.role].size}
        fontWeight={TEXT_STYLES[line.role].weight}
      >
        {line.text}
      </text>{" "}
    </Fragment>
  ));
}
