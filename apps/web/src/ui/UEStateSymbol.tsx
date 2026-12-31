import type { StateShape } from "../schema/built-content-1.gen";

interface UEStateSymbolProps {
  x: number;
  y: number;
  color: string;
  shape: StateShape;
}

/** The same shapes as the badge of the UE (table D2-4). */
export function UEStateSymbol(props: UEStateSymbolProps) {
  const { x, y, color, shape } = props;
  return (
    <g data-color={color} transform={`translate(${String(x)} ${String(y)})`}>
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
