import type { ReactNode } from "react";

import type { DiagramLayout, StepLayout, StepShape } from "../render/diagram";
import { isSelectable, type Step } from "../render/step";
import { TEXT_STYLES, type TextLine } from "../render/text";
import type { DisplayedState } from "../schema/built-content-1.gen";
import type { PackBinding } from "../schema/evidence-pack-1.gen";
import {
  BindingSymbol,
  PartialMark,
  TimerSymbol,
  UEStateSymbol,
} from "./DiagramSymbols";

export interface DiagramHeaderProps {
  layout: DiagramLayout;
  /** The size on the page for one unit of the layout. */
  scale?: number;
}

/** The names of the lifelines. They stay visible while the body scrolls. */
export function DiagramHeader({ layout, scale = 1 }: DiagramHeaderProps) {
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
          <TextLines lines={group.texts} />
        </g>
      ))}
      {lifelines.map((lifeline) => (
        <g key={lifeline.key} data-lifeline={lifeline.key}>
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
  /** `null` when there is no pack. Then no arrow shows a state. */
  bindings: ReadonlyMap<string, PackBinding> | null;
  displayedStates: ReadonlyMap<string, DisplayedState>;
  selectedStepId: string | null;
  describeStep: (step: Step) => string;
  /** Put the elements of a step into its link. */
  renderLink: (step: Step, content: ReactNode) => ReactNode;
}

/** Draw the layout. This component does not choose any place (E.3.1). */
export function DiagramBody(props: DiagramBodyProps) {
  const { layout, scale = 1 } = props;
  const { width, bodyHeight } = layout;
  return (
    <svg
      className="diagram-body"
      width={width * scale}
      height={bodyHeight * scale}
      viewBox={`0 0 ${String(width)} ${String(bodyHeight)}`}
    >
      {layout.phases.map((phase) => (
        <rect key={phase.key} className="phase" {...phase.box} />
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
          x1={lifeline.x}
          y1={0}
          x2={lifeline.x}
          y2={bodyHeight - 8}
        />
      ))}
      {layout.phases.map((phase) => (
        <TextLines key={phase.key} lines={phase.texts} />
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

function StepGroup({
  item,
  bindings,
  displayedStates,
  selectedStepId,
  describeStep,
  renderLink,
}: DiagramBodyProps & { item: StepLayout }) {
  const { step, area, shape, texts, symbol, mark } = item;
  const binding = step.kind === "message" ? bindings?.get(step.id) : undefined;
  const displayed = displayedStates.get(step.id);
  const content = (
    <>
      <title>{describeStep(step)}</title>
      <rect className="step-area" {...area} rx={4} />
      <Shape shape={shape} />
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
      <TextLines lines={texts} />
    </>
  );
  return (
    <g
      className="diagram-step"
      data-step={step.id}
      data-kind={step.kind}
      data-state={binding?.state}
      data-selected={step.id === selectedStepId || undefined}
    >
      {isSelectable(step) ? renderLink(step, content) : content}
    </g>
  );
}

function Shape({ shape }: { shape: StepShape }) {
  switch (shape.kind) {
    case "arrow": {
      const { fromX, toX, y, stops } = shape;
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

const TUNNEL_HEIGHT = 12;

function Tunnel(shape: Extract<StepShape, { kind: "tunnel" }>) {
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
  return lines.map((line) => (
    <text
      key={`${String(line.x)} ${String(line.y)}`}
      className={`text-${line.role}`}
      x={line.x}
      y={line.y}
      fontSize={TEXT_STYLES[line.role].size}
      fontWeight={TEXT_STYLES[line.role].weight}
    >
      {line.text}
    </text>
  ));
}
