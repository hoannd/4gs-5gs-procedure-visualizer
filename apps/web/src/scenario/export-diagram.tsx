import { flushSync } from "react-dom";
import { createRoot } from "react-dom/client";

import {
  getLineHeight,
  placeLines,
  TEXT_STYLES,
  wrapText,
} from "../render/text";
import type { Translation } from "../ui/messages";
import type { Generation } from "../ui/preferences";
import { describeSource, prepareForCopy } from "./diagram-source";
import { layoutScreen, type ScreenFolding } from "./layout-screen";
import { createTextMeasure } from "./measure-text";
import type { ScenarioView } from "./resolve-link";
import { DiagramBody, DiagramHeader } from "./SequenceDiagram";
import { listDisplayedStates } from "./step-states";

const FOOTER_EDGE = 12;
const FOOTER_GAP = 6;
const NOTHING: ReadonlySet<string> = new Set();

/** What a picture shows (table E3-6). */
export interface PictureOptions {
  folding: ScreenFolding;
  hasStates: boolean;
  hasFooter: boolean;
  keepsColors: boolean;
}

export interface Picture {
  /** A complete SVG file. */
  text: string;
  width: number;
  height: number;
}

/**
 * Draw a screen as a file that needs no style sheet. The page draws it for a
 * moment out of sight, because only the browser knows the final colors.
 */
export function drawPicture(
  view: ScenarioView,
  generation: Generation,
  options: PictureOptions,
  translation: Translation,
): Picture {
  const host = document.createElement("div");
  host.className = options.keepsColors ? "light-colors" : "print-colors";
  host.hidden = true;
  document.body.append(host);
  const root = createRoot(host);
  try {
    flushSync(() => {
      root.render(
        <PictureImage
          view={prepareForCopy(view, options.hasStates)}
          generation={generation}
          options={options}
          translation={translation}
        />,
      );
    });
    const image = host.querySelector("svg");
    if (!image) {
      throw new Error("the picture was not drawn");
    }
    const copy = copyWithStyles(image);
    return {
      text: new XMLSerializer().serializeToString(copy),
      width: Number(image.getAttribute("width")),
      height: Number(image.getAttribute("height")),
    };
  } finally {
    root.unmount();
    host.remove();
  }
}

interface PictureImageProps {
  view: ScenarioView;
  generation: Generation;
  options: PictureOptions;
  translation: Translation;
}

function PictureImage(props: PictureImageProps) {
  const { view, generation, options, translation } = props;
  const { variant, screen, scenarios, pack, bindings } = view;
  const layout = layoutScreen(view, generation, options.folding, translation);
  const { width, headerHeight, bodyHeight } = layout;
  const [name = "", versions = ""] = describeSource(
    view,
    options.hasStates,
    translation,
  );
  const measure = createTextMeasure();
  const footer = options.hasFooter
    ? placeLines(
        [name, versions].flatMap((line) =>
          wrapText(line, "detail", width - 2 * FOOTER_EDGE, measure, true),
        ),
        "detail",
        FOOTER_EDGE,
        headerHeight + bodyHeight + FOOTER_GAP,
        measure,
      )
    : [];
  const height =
    headerHeight +
    bodyHeight +
    (footer.length > 0
      ? FOOTER_GAP + footer.length * getLineHeight("detail") + FOOTER_EDGE
      : 0);
  return (
    <svg
      width={width}
      height={height}
      viewBox={`0 0 ${String(width)} ${String(height)}`}
      role="img"
    >
      <title>{name}</title>
      <rect width={width} height={height} style={{ fill: "var(--surface)" }} />
      <DiagramHeader layout={layout} />
      <g transform={`translate(0 ${String(headerHeight)})`}>
        <DiagramBody
          layout={layout}
          bindings={options.hasStates && pack ? bindings : null}
          displayedStates={listDisplayedStates(
            variant,
            screen.key,
            scenarios.states,
            generation,
          )}
          selectedStepId={null}
          dimmedSteps={NOTHING}
          describeStep={() => ""}
          renderLink={(_step, content) => content}
        />
      </g>
      <g className="diagram-header">
        {footer.map((line) => (
          <text
            key={line.y}
            x={line.x}
            y={line.y}
            fontSize={TEXT_STYLES.detail.size}
          >
            {line.text}
          </text>
        ))}
      </g>
    </svg>
  );
}

const SHAPE_STYLES = [
  "fill",
  "stroke",
  "stroke-width",
  "stroke-dasharray",
  "stroke-linejoin",
];
const TEXT_ONLY_STYLES = ["font-family", "font-size", "font-weight"];
const SHAPES = "rect, line, path, circle, text";
/** What only a person at the page needs. The title of the file stays. */
const PAGE_PARTS = ".fold-marker, .fold-area, .step-area, svg svg title";

/**
 * Write the colors and the lines into each element. An office program often
 * does not know variables, `light-dark()` or `paint-order`.
 */
function copyWithStyles(image: SVGSVGElement): SVGSVGElement {
  const copy = image.cloneNode(true) as SVGSVGElement;
  const originals = [...image.querySelectorAll(SHAPES)];
  for (const [index, element] of [...copy.querySelectorAll(SHAPES)].entries()) {
    const original = originals[index];
    if (!original) {
      continue;
    }
    const styles = getComputedStyle(original);
    const isText = element.localName === "text";
    for (const name of [...SHAPE_STYLES, ...(isText ? TEXT_ONLY_STYLES : [])]) {
      const value = styles.getPropertyValue(name);
      if (value !== "") {
        element.setAttribute(name, value);
      }
    }
    if (isText) {
      separateEdge(element);
    }
  }
  for (const element of copy.querySelectorAll(PAGE_PARTS)) {
    element.remove();
  }
  for (const element of copy.querySelectorAll("*")) {
    for (const name of element.getAttributeNames()) {
      if (/^(class|style|role|tabindex|aria-.*|data-.*)$/.test(name)) {
        element.removeAttribute(name);
      }
    }
  }
  return copy;
}

/** The edge of a text becomes a text below it, in the color of the ground. */
function separateEdge(text: Element): void {
  const stroke = text.getAttribute("stroke");
  if (stroke === null || stroke === "none") {
    return;
  }
  const edge = text.cloneNode(true) as Element;
  edge.setAttribute("fill", stroke);
  text.before(edge);
  text.setAttribute("stroke", "none");
}

/** Draw the file on a canvas, `scale` times larger than the diagram. */
export async function convertToPNG(
  { text, width, height }: Picture,
  scale: number,
): Promise<Blob> {
  const image = new Image();
  // The proxy allows images from `data:` but not from `blob:`.
  image.src = `data:image/svg+xml;charset=utf-8,${encodeURIComponent(text)}`;
  await image.decode();
  const canvas = document.createElement("canvas");
  canvas.width = width * scale;
  canvas.height = height * scale;
  canvas.getContext("2d")?.drawImage(image, 0, 0, canvas.width, canvas.height);
  const blob = await new Promise<Blob | null>((resolve) => {
    canvas.toBlob(resolve, "image/png");
  });
  if (!blob) {
    throw new Error("the canvas is too large for this browser");
  }
  return blob;
}

export function saveFile(name: string, content: Blob): void {
  const address = URL.createObjectURL(content);
  const link = document.createElement("a");
  link.href = address;
  link.download = name;
  link.click();
  // The browser reads the file after this function returns.
  setTimeout(() => {
    URL.revokeObjectURL(address);
  }, 60_000);
}
