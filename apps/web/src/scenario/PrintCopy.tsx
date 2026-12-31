import "./print-copy.css";

import { useEffect, useState } from "react";
import { createPortal, flushSync } from "react-dom";

import { cutLayout, splitIntoBlocks } from "../render/page-rows";
import { useTranslation } from "../ui/messages";
import type { Generation } from "../ui/preferences";
import { describeSource, prepareForCopy } from "./diagram-source";
import { EvidenceSummary } from "./EvidenceSummary";
import { layoutScreen, listHiddenLifelines } from "./layout-screen";
import type { ScenarioView } from "./resolve-link";
import type { ViewOptions } from "./ScenarioPage";
import { ScreenBands } from "./ScreenBands";
import { DiagramBody, DiagramHeader } from "./SequenceDiagram";
import { listDisplayedStates } from "./step-states";
import { describeStep } from "./step-text";
import { StepList } from "./StepList";

interface PrintCopyProps {
  view: ScenarioView;
  generation: Generation;
  options: Pick<ViewOptions, "visibility" | "collapsedGroups">;
}

const NOTHING: ReadonlySet<string> = new Set();

/**
 * The screen for paper: the diagram, then the list (E.3.8). It exists only
 * while the browser prints, also after a command of the browser itself.
 */
export function PrintCopy(props: PrintCopyProps) {
  const [isPrinting, setPrinting] = useState(false);
  useEffect(() => {
    const start = () => {
      // The browser takes the page as soon as this function returns.
      flushSync(() => {
        setPrinting(true);
      });
    };
    const end = () => {
      setPrinting(false);
    };
    window.addEventListener("beforeprint", start);
    window.addEventListener("afterprint", end);
    return () => {
      window.removeEventListener("beforeprint", start);
      window.removeEventListener("afterprint", end);
    };
  }, []);
  return isPrinting && createPortal(<PrintPages {...props} />, document.body);
}

function PrintPages({ generation, options, ...props }: PrintCopyProps) {
  const translation = useTranslation();
  const { messages, pickText } = translation;
  const view = prepareForCopy(props.view, true);
  const { variant, screen, scenarios, pack, bindings } = view;
  const layout = layoutScreen(
    view,
    generation,
    {
      hiddenLifelines: listHiddenLifelines(screen, options.visibility),
      collapsedGroups: options.collapsedGroups,
      collapsedPhases: NOTHING,
    },
    translation,
  );
  const displayedStates = listDisplayedStates(
    variant,
    screen.key,
    scenarios.states,
    generation,
  );
  return (
    <div className="print-copy print-colors">
      <p className="variant-key">{variant.variant}</p>
      <h1>{pickText(variant.title)}</h1>
      {variant.screens.length > 1 && <h2>{pickText(screen.title)}</h2>}
      <EvidenceSummary view={view} />
      {/* The browser repeats the head of a table on each page. */}
      <table
        role="presentation"
        className="print-diagram"
        style={{ maxWidth: layout.width }}
      >
        <thead>
          <tr>
            <td>
              <DiagramHeader layout={layout} />
            </td>
          </tr>
        </thead>
        {splitIntoBlocks(layout).map((block) => (
          <tbody key={block.key}>
            {block.rows.map((row) => (
              <tr key={row.top}>
                <td>
                  <DiagramBody
                    layout={cutLayout(layout, row)}
                    row={row}
                    bindings={pack && bindings}
                    displayedStates={displayedStates}
                    selectedStepId={null}
                    describeStep={(step) =>
                      describeStep(
                        step,
                        screen,
                        bindings.get(step.id),
                        translation,
                      )
                    }
                    renderLink={(_step, content) => content}
                  />
                </td>
              </tr>
            ))}
          </tbody>
        ))}
      </table>
      <h2>{messages.steps}</h2>
      <ScreenBands view={view} generation={generation}>
        <StepList
          screen={screen}
          bindings={bindings}
          selectedStep={null}
          dimmedSteps={NOTHING}
          foundSteps={NOTHING}
        />
      </ScreenBands>
      <footer>
        {describeSource(view, true, translation).map((line) => (
          <p key={line}>{line}</p>
        ))}
      </footer>
    </div>
  );
}
