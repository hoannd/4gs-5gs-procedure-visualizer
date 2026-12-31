import { useQueryClient } from "@tanstack/react-query";
import { type FocusEvent, type PointerEvent, useEffect, useRef } from "react";

import { usePublication } from "../data/publication";
import { makeDetailQuery, makeSpecEntryQuery } from "../popup/message-queries";
import type { ScenarioView } from "./resolve-link";

/** A pointer that only crosses a step does not load its files. */
const REST_MILLISECONDS = 100;

/** The step around an element of the page. */
export function findStepId(target: EventTarget): string | null {
  const step =
    target instanceof Element
      ? target.closest<HTMLElement | SVGElement>("[data-step]")
      : null;
  return step?.dataset.step ?? null;
}

/** The popup reads the file again, and it tells the problem. */
function ignoreError() {
  return undefined;
}

/**
 * Read the files of a message before its popup opens (E.1.4): when the
 * pointer rests on the step, or when the step gets the focus.
 */
export function usePreload(view: ScenarioView) {
  const queryClient = useQueryClient();
  const { source } = usePublication();
  const timer = useRef<number | undefined>(undefined);
  const pointedStepId = useRef<string | null>(null);

  useEffect(
    () => () => {
      window.clearTimeout(timer.current);
    },
    [],
  );

  const preload = (stepId: string | null) => {
    const step = view.screen.steps.find((item) => item.id === stepId);
    if (step?.kind !== "message") {
      return;
    }
    const messageKey = view.bindings.get(step.id)?.message_keys[0];
    if (view.pack && messageKey !== undefined) {
      const { pack_id: packId } = view.pack;
      queryClient
        .query(makeDetailQuery(source, packId, messageKey))
        .catch(ignoreError);
    }
    if (step.spec) {
      queryClient
        .query(
          makeSpecEntryQuery(source, view.scenarios.content_rev, step.spec),
        )
        .catch(ignoreError);
    }
  };
  const point = (stepId: string | null) => {
    if (stepId === pointedStepId.current) {
      return;
    }
    pointedStepId.current = stepId;
    window.clearTimeout(timer.current);
    if (stepId !== null) {
      timer.current = window.setTimeout(() => {
        preload(stepId);
      }, REST_MILLISECONDS);
    }
  };
  return {
    onPointerOver: (event: PointerEvent) => {
      point(findStepId(event.target));
    },
    onPointerLeave: () => {
      point(null);
    },
    onFocus: (event: FocusEvent) => {
      preload(findStepId(event.target));
    },
  };
}
