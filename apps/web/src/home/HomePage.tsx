import { useEffect } from "react";
import { Link } from "react-router";

import { usePublication } from "../data/publication";
import { useTranslation } from "../ui/messages";
import { type Generation, usePreferences } from "../ui/preferences";
import { listCases } from "./list-cases";

interface HomePageProps {
  generation: Generation;
}

/** The cases of the story as a list. The map (E.2) comes in R1. */
export function HomePage({ generation }: HomePageProps) {
  const { messages, pickText } = useTranslation();
  const { scenarios } = usePublication();
  const cases = listCases(scenarios, generation);

  useEffect(() => {
    usePreferences.setState({ generation });
  }, [generation]);

  return (
    <>
      <title>{`${generation.toUpperCase()} · PSIM`}</title>
      <h1>{messages.homeTitle}</h1>
      {cases.length === 0 && <p>{messages.noScenarios}</p>}
      <ol className="cases">
        {cases.map((item) => (
          <li key={item.number}>
            <h2>
              <span className="case-number">
                {messages.caseNumber} {item.number}
              </span>{" "}
              {item.title && pickText(item.title)}
            </h2>
            {item.story && <p>{pickText(item.story)}</p>}
            {item.variants.length === 0 && (
              <p className="muted">{messages.noVariants}</p>
            )}
            <ul className="variants">
              {item.variants.map((variant) => (
                <li key={variant.variant}>
                  <Link
                    to={`/s/${variant.variant}/${variant.screens[0] ?? ""}`}
                  >
                    <span className="variant-key">{variant.variant}</span>
                    <span>{pickText(variant.title)}</span>
                  </Link>
                </li>
              ))}
            </ul>
          </li>
        ))}
      </ol>
    </>
  );
}
