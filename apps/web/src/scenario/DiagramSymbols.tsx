import type { StateShape, TimerStep } from "../schema/built-content-1.gen";
import type { BindingState } from "../schema/evidence-pack-1.gen";

interface SymbolProps {
  x: number;
  y: number;
}

function move({ x, y }: SymbolProps): string {
  return `translate(${String(x)} ${String(y)})`;
}

interface BindingSymbolProps extends SymbolProps {
  state: BindingState;
  messageCount: number;
  isObservable: boolean;
}

/** The second sign of a state, next to the form of the line (table E3-4). */
export function BindingSymbol(props: BindingSymbolProps) {
  const { state, messageCount, isObservable } = props;
  switch (state) {
    case "BOUND":
      return <circle className="symbol-fill" cx={props.x} cy={props.y} r={5} />;
    case "BOUND_MULTI":
      return (
        <g transform={move(props)}>
          <circle className="symbol-fill" r={8} />
          <text className="symbol-count" y={3.5} textAnchor="middle">
            {messageCount > 99 ? "99+" : messageCount}
          </text>
        </g>
      );
    case "CIPHERED":
      return (
        <g transform={move(props)}>
          <path className="symbol-line" d="M-3 -1V-3.5a3 3 0 0 1 6 0V-1" />
          <rect
            className="symbol-fill"
            x={-5}
            y={-1}
            width={10}
            height={7}
            rx={1.5}
          />
        </g>
      );
    case "NO_PACKET":
      return isObservable ? (
        <circle className="symbol-line" cx={props.x} cy={props.y} r={4.5} />
      ) : (
        <g transform={move(props)}>
          <circle className="symbol-fill" cy={4} r={1.5} />
          <path
            className="symbol-line"
            d="M-3 1a4.2 4.2 0 0 1 6 0M-6 -2a8.4 8.4 0 0 1 12 0"
          />
        </g>
      );
  }
}

/** The message was decoded only in part. */
export function PartialMark(props: SymbolProps) {
  return (
    <g className="partial-mark" transform={move(props)}>
      <path d="M0 -6L6.5 5.5H-6.5Z" />
      <path d="M0 -2V2M0 3.5V4" />
    </g>
  );
}

interface UEStateSymbolProps extends SymbolProps {
  color: string;
  shape: StateShape;
}

/** The same shapes as the badge of the UE (table D2-4). */
export function UEStateSymbol(props: UEStateSymbolProps) {
  const { color, shape } = props;
  return (
    <g data-color={color} transform={move(props)}>
      <circle
        className={
          shape === "solid" || shape === "solid_wave"
            ? "symbol-fill"
            : "symbol-line"
        }
        r={4.5}
        strokeDasharray={shape === "dashed_outline" ? "2.5 2" : undefined}
      />
      {shape === "half_wave" && (
        <path className="symbol-fill" d="M0 -4.5a4.5 4.5 0 0 0 0 9Z" />
      )}
      {(shape === "solid_wave" || shape === "half_wave") && (
        <circle
          className="symbol-line"
          r={7.5}
          strokeDasharray={shape === "half_wave" ? "2.5 2" : undefined}
        />
      )}
    </g>
  );
}

interface TimerSymbolProps extends SymbolProps {
  event: TimerStep["event"];
}

/** A clock: empty at the start, crossed at the stop, full at the end. */
export function TimerSymbol(props: TimerSymbolProps) {
  return (
    <g className="timer" data-event={props.event} transform={move(props)}>
      <circle r={9} />
      <path d="M0 -5V0H4" />
      {props.event === "stop" && <path d="M-9 9L9 -9" />}
    </g>
  );
}
