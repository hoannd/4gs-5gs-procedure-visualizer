import "./diagram-export.css";

import { type ReactNode, useState } from "react";

import { useTranslation } from "../ui/messages";
import type { Generation } from "../ui/preferences";
import {
  convertToPNG,
  drawPicture,
  type Picture,
  saveFile,
} from "./export-diagram";
import { listHiddenLifelines } from "./layout-screen";
import { listCollapsedPhases } from "./phase-folding";
import { type ScenarioView, showScreen } from "./resolve-link";
import type { ViewOptions } from "./ScenarioPage";

/** `svg`, or a PNG that is this many times larger than the diagram. */
const FORMATS = ["svg", "1", "2", "3"] as const;
type Format = (typeof FORMATS)[number];

const FIRST_CHOICES = {
  allScreens: false,
  states: true,
  openPhases: true,
  showLifelines: false,
  footer: true,
  colors: false,
};
type Choice = keyof typeof FIRST_CHOICES;

interface DiagramExportProps {
  view: ScenarioView;
  generation: Generation;
  options: Pick<
    ViewOptions,
    "visibility" | "collapsedGroups" | "collapsedPhases"
  >;
}

/** Take the diagram out of the application, as a file or on paper (E.3.8). */
export function DiagramExport(props: DiagramExportProps) {
  const { view, generation, options } = props;
  const { variant, pack } = view;
  const translation = useTranslation();
  const { messages } = translation;
  const [choices, setChoices] = useState(FIRST_CHOICES);
  const [format, setFormat] = useState<Format>("svg");
  const [hasFailed, setFailed] = useState(false);

  const draw = (screen: ScenarioView["screen"]): Picture => {
    const showsAll = choices.showLifelines;
    return drawPicture(
      showScreen(view, screen),
      generation,
      {
        folding: {
          hiddenLifelines: showsAll
            ? new Set()
            : listHiddenLifelines(screen, options.visibility),
          collapsedGroups: showsAll ? new Set() : options.collapsedGroups,
          collapsedPhases: choices.openPhases
            ? new Set()
            : listCollapsedPhases(screen, options.collapsedPhases, null),
        },
        hasStates: choices.states,
        hasFooter: choices.footer,
        keepsColors: choices.colors,
      },
      translation,
    );
  };
  const save = async () => {
    const screens = choices.allScreens ? variant.screens : [view.screen];
    setFailed(false);
    try {
      for (const screen of screens) {
        const picture = draw(screen);
        const name = `${variant.variant.replace("/", "-")}-${screen.key}`;
        if (format === "svg") {
          const file = new Blob([picture.text], { type: "image/svg+xml" });
          saveFile(`${name}.svg`, file);
        } else {
          saveFile(`${name}.png`, await convertToPNG(picture, Number(format)));
        }
      }
    } catch {
      setFailed(true);
    }
  };

  const renderChoice = (key: Choice, label: string): ReactNode => (
    <label>
      <input
        type="checkbox"
        checked={choices[key]}
        onChange={(event) => {
          setChoices({ ...choices, [key]: event.target.checked });
        }}
      />
      {label}
    </label>
  );
  return (
    <details className="diagram-export">
      <summary>{messages.exportAndPrint}</summary>
      <form
        onSubmit={(event) => {
          event.preventDefault();
          void save();
        }}
      >
        {variant.screens.length > 1 && (
          <label>
            {messages.exportScope}
            <select
              value={String(choices.allScreens)}
              onChange={(event) => {
                setChoices({
                  ...choices,
                  allScreens: event.target.value === "true",
                });
              }}
            >
              <option value="false">{messages.exportScreen}</option>
              <option value="true">{messages.exportAllScreens}</option>
            </select>
          </label>
        )}
        <label>
          {messages.exportFormat}
          <select
            value={format}
            onChange={(event) => {
              const { value } = event.target;
              setFormat(FORMATS.find((item) => item === value) ?? "svg");
            }}
          >
            {FORMATS.map((item) => (
              <option key={item} value={item}>
                {item === "svg"
                  ? "SVG"
                  : messages.exportPNG.replace("{}", item)}
              </option>
            ))}
          </select>
        </label>
        {pack && renderChoice("states", messages.exportStates)}
        {renderChoice("openPhases", messages.exportOpenPhases)}
        {renderChoice("showLifelines", messages.exportShowLifelines)}
        {renderChoice("footer", messages.exportFooter)}
        {renderChoice("colors", messages.exportColors)}
        <button type="submit">{messages.exportFile}</button>
        <button
          type="button"
          onClick={() => {
            window.print();
          }}
        >
          {messages.print}
        </button>
      </form>
      {hasFailed && (
        <p role="alert" className="notice">
          {messages.exportFailed}
        </p>
      )}
    </details>
  );
}
