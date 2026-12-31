import type { ReactNode } from "react";

import type { BuiltLifeline, Phase } from "../schema/built-content-1.gen";
import { useTranslation } from "../ui/messages";
import type { Zoom } from "./use-zoom";

export type ViewForm = "diagram" | "list";

interface DiagramToolbarProps {
  packPicker: ReactNode;
  form: ViewForm;
  onFormChange: (form: ViewForm) => void;
  zoom: Zoom;
  onZoomChange: (zoom: Zoom) => void;
  lifelines: BuiltLifeline[];
  hiddenLifelines: ReadonlySet<string>;
  /** Show or hide some lifelines. */
  onVisibilityChange: (keys: string[], isVisible: boolean) => void;
  collapsedGroups: ReadonlySet<string>;
  onGroupToggle: (group: string) => void;
  /** Show all lifelines, each with its own column. */
  onShowAll: () => void;
  phases: Phase[];
  collapsedPhases: ReadonlySet<string>;
  /** Fold or open all phases of the screen. */
  onPhasesFold: (isCollapsed: boolean) => void;
}

export function DiagramToolbar(props: DiagramToolbarProps) {
  const { form, onFormChange, lifelines, hiddenLifelines } = props;
  const { phases, collapsedPhases, collapsedGroups } = props;
  const { messages, pickText } = useTranslation();
  // To fold one lifeline would only hide its name.
  const groups = lifelines.filter(
    (item, index) =>
      item.group === lifelines[index + 1]?.group &&
      item.group !== lifelines[index - 1]?.group,
  );
  const forms = [
    ["diagram", messages.viewDiagram],
    ["list", messages.viewList],
  ] as const;
  return (
    <div className="diagram-toolbar">
      {props.packPicker}
      <div role="group" aria-label={messages.viewForm}>
        {forms.map(([key, label]) => (
          <button
            key={key}
            type="button"
            aria-pressed={form === key}
            aria-keyshortcuts="L"
            onClick={() => {
              onFormChange(key);
            }}
          >
            {label}
          </button>
        ))}
      </div>
      {form === "diagram" && (
        <ZoomButtons zoom={props.zoom} onZoomChange={props.onZoomChange} />
      )}
      {form === "diagram" && phases.length > 0 && (
        <div role="group" aria-label={messages.phases}>
          <button
            type="button"
            disabled={collapsedPhases.size === phases.length}
            onClick={() => {
              props.onPhasesFold(true);
            }}
          >
            {messages.foldPhases}
          </button>
          <button
            type="button"
            disabled={collapsedPhases.size === 0}
            onClick={() => {
              props.onPhasesFold(false);
            }}
          >
            {messages.openPhases}
          </button>
        </div>
      )}
      {form === "diagram" && (
        <fieldset>
          <legend>{messages.lifelines}</legend>
          {lifelines.map((item) => (
            <label key={item.key}>
              <input
                type="checkbox"
                checked={!hiddenLifelines.has(item.key)}
                onChange={(event) => {
                  props.onVisibilityChange([item.key], event.target.checked);
                }}
              />
              {item.label}
            </label>
          ))}
          <button
            type="button"
            disabled={
              hiddenLifelines.size === 0 &&
              !groups.some((item) => collapsedGroups.has(item.group))
            }
            onClick={props.onShowAll}
          >
            {messages.showAll}
          </button>
        </fieldset>
      )}
      {form === "diagram" && groups.length > 0 && (
        <fieldset>
          <legend>{messages.foldGroups}</legend>
          {groups.map((item) => (
            <label key={item.group}>
              <input
                type="checkbox"
                checked={collapsedGroups.has(item.group)}
                onChange={() => {
                  props.onGroupToggle(item.group);
                }}
              />
              {pickText(item.group_label)}
            </label>
          ))}
        </fieldset>
      )}
      <details>
        <summary>{messages.shortcuts}</summary>
        <p>{messages.shortcutKeys}</p>
      </details>
    </div>
  );
}

interface ZoomButtonsProps {
  zoom: Zoom;
  onZoomChange: (zoom: Zoom) => void;
}

export function ZoomButtons({ zoom, onZoomChange }: ZoomButtonsProps) {
  const { messages } = useTranslation();
  const zooms = [
    ["width", messages.zoomWidth, "0"],
    [1, messages.zoomActual, undefined],
    ["screen", messages.zoomScreen, undefined],
  ] as const;
  return (
    <div role="group" aria-label={messages.zoom}>
      {zooms.map(([value, label, key]) => (
        <button
          key={value}
          type="button"
          aria-pressed={zoom === value}
          aria-keyshortcuts={key}
          onClick={() => {
            onZoomChange(value);
          }}
        >
          {label}
        </button>
      ))}
    </div>
  );
}
