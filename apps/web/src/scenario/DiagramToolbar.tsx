import type { BuiltLifeline } from "../schema/built-content-1.gen";
import { useTranslation } from "../ui/messages";

export type ViewForm = "diagram" | "list";

interface DiagramToolbarProps {
  form: ViewForm;
  onFormChange: (form: ViewForm) => void;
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
  return (
    <div className="diagram-toolbar">
      <div role="group" aria-label={messages.viewForm}>
        {forms.map(([key, label]) => (
          <button
            key={key}
            type="button"
            aria-pressed={form === key}
            onClick={() => {
              onFormChange(key);
            }}
          >
            {label}
          </button>
        ))}
      </div>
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
    </div>
  );
}
