import type { Step } from "../render/step";
import type { SpecReference } from "../schema/built-content-1.gen";
import { useTranslation } from "../ui/messages";

interface StepExplanationProps {
  step: Step;
}

/** The words of the Content Author about one step. */
export function StepExplanation({ step }: StepExplanationProps) {
  const { messages, pickText } = useTranslation();
  const keyIEs = step.kind === "message" ? (step.key_ies ?? []) : [];
  return (
    <div className="explanation">
      {step.text && <p>{pickText(step.text)}</p>}
      {step.kind === "state" && <p>{Object.values(step.set).join(", ")}</p>}
      {keyIEs.length > 0 && (
        <>
          <h4>{messages.keyIEs}</h4>
          <dl>
            {keyIEs.map((item) => (
              <div key={item.ie}>
                <dt>{item.ie}</dt>
                {item.expect && (
                  <dd>
                    {messages.expected}: <code>{item.expect}</code>
                  </dd>
                )}
                {item.why && <dd>{pickText(item.why)}</dd>}
              </div>
            ))}
          </dl>
        </>
      )}
      {step.spec_ref && (
        <p className="muted">
          <SpecReferenceText reference={step.spec_ref} />
        </p>
      )}
    </div>
  );
}

interface SpecReferenceTextProps {
  reference: SpecReference;
}

export function SpecReferenceText({ reference }: SpecReferenceTextProps) {
  const { messages } = useTranslation();
  const parts = [`${reference.doc}, ${reference.clause}`];
  if (reference.title) {
    parts.push(reference.title);
  }
  if (reference.step !== undefined) {
    parts.push(`${messages.step} ${String(reference.step)}`);
  }
  return parts.join(", ");
}
