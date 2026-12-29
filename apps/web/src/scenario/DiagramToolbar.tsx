import type { BuiltLifeline } from "../schema/built-content-1.gen";
import { useTranslation } from "../ui/messages";
import type { Zoom } from "./use-zoom";

export type ViewForm = "diagram" | "list";

interface DiagramToolbarProps {
  form: ViewForm;
  onFormChange: (form: ViewForm) => void;
  zoom: Zoom;
  onZoomChange: (zoom: Zoom) => void;
  lifelines: BuiltLifeline[];
  hiddenLifelines: ReadonlySet<string>;
  /** Show or hide some lifelines. */
  onVisibilityChange: (keys: string[], isVisible: boolean) => void;
}

export function DiagramToolbar(props: DiagramToolbarProps) {
  const { form, onFormChange, lifelines, hiddenLifelines } = props;
  const { messages } = useTranslation();
  const forms = [
    ["diagram", messages.viewDiagram],
    ["list", messages.viewList],
  ] as const;
  const zooms = [
    ["width", messages.zoomWidth, "0"],
    [1, messages.zoomActual, undefined],
    ["screen", messages.zoomScreen, undefined],
  ] as const;
  return (
    <div className="diagram-toolbar">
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
        <div role="group" aria-label={messages.zoom}>
          {zooms.map(([value, label, key]) => (
            <button
              key={value}
              type="button"
              aria-pressed={props.zoom === value}
              aria-keyshortcuts={key}
              onClick={() => {
                props.onZoomChange(value);
              }}
            >
              {label}
            </button>
          ))}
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
            disabled={hiddenLifelines.size === 0}
            onClick={() => {
              props.onVisibilityChange(
                lifelines.map((item) => item.key),
                true,
              );
            }}
          >
            {messages.showAll}
          </button>
        </fieldset>
      )}
      <details>
        <summary>{messages.shortcuts}</summary>
        <p>{messages.shortcutKeys}</p>
      </details>
    </div>
  );
}
