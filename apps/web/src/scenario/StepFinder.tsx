import { type KeyboardEvent, type RefObject, useId } from "react";

import type { BuiltScreen } from "../schema/built-content-1.gen";
import { useTranslation } from "../ui/messages";
import { listInterfaces, type StepFilters } from "./step-search";

interface StepFinderProps {
  screen: BuiltScreen;
  filters: StepFilters;
  onFiltersChange: (filters: StepFilters) => void;
  foundCount: number;
  /** Whether a pack is open. Without one, no step has a packet. */
  hasPack: boolean;
  searchField: RefObject<HTMLInputElement | null>;
  /** Choose the next step that the search found, or the one before. */
  onFoundStep: (isBackward: boolean) => void;
  /** Go back to the steps. */
  onLeave: () => void;
}

/** The search in the screen, and the three filters (E.3.6). */
export function StepFinder(props: StepFinderProps) {
  const { screen, filters, onFiltersChange, foundCount, hasPack } = props;
  const { searchField } = props;
  const { messages } = useTranslation();
  const countId = useId();
  const { query } = filters;

  const handleKey = (event: KeyboardEvent) => {
    if (event.key === "Enter") {
      props.onFoundStep(event.shiftKey);
    } else if (event.key === "Escape" && query) {
      onFiltersChange({ ...filters, query: "" });
    } else if (event.key === "Escape") {
      props.onLeave();
    } else {
      return;
    }
    event.preventDefault();
  };
  return (
    <div className="step-finder" role="search">
      <label>
        {messages.findStep}
        <input
          ref={searchField}
          type="search"
          value={query}
          placeholder={messages.findStepHint}
          aria-keyshortcuts="/"
          aria-describedby={countId}
          onChange={(event) => {
            onFiltersChange({ ...filters, query: event.target.value });
          }}
          onKeyDown={handleKey}
        />
      </label>
      <span id={countId} role="status" className="muted">
        {query.trim() && messages.stepsFound.replace("{}", String(foundCount))}
      </span>
      <Choice
        label={messages.filterInterface}
        value={filters.interfaceName}
        options={listInterfaces(screen).map((name) => [name, name])}
        onChange={(interfaceName) => {
          onFiltersChange({ ...filters, interfaceName });
        }}
      />
      <Choice
        label={messages.filterLifeline}
        value={filters.lifeline}
        options={screen.lifelines.map((item) => [item.key, item.label])}
        onChange={(lifeline) => {
          onFiltersChange({ ...filters, lifeline });
        }}
      />
      {hasPack && (
        <label>
          <input
            type="checkbox"
            checked={filters.hasPacket}
            onChange={(event) => {
              onFiltersChange({ ...filters, hasPacket: event.target.checked });
            }}
          />
          {messages.filterPackets}
        </label>
      )}
    </div>
  );
}

interface ChoiceProps {
  label: string;
  value: string;
  options: (readonly [string, string])[];
  onChange: (value: string) => void;
}

function Choice({ label, value, options, onChange }: ChoiceProps) {
  const { messages } = useTranslation();
  return (
    <label>
      {label}
      <select
        value={value}
        onChange={(event) => {
          onChange(event.target.value);
        }}
      >
        <option value="">{messages.filterAll}</option>
        {options.map(([key, name]) => (
          <option key={key} value={key}>
            {name}
          </option>
        ))}
      </select>
    </label>
  );
}
