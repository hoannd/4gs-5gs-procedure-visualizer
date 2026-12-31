import type { ReactNode } from "react";

import { useTranslation } from "../ui/messages";
import type { Generation } from "../ui/preferences";
import { UEStateBadge } from "../ui/UEStateBadge";
import type { ScenarioView } from "./resolve-link";
import { computeMoments, describeBands, type Moment } from "./screen-bands";

interface ScreenBandsProps {
  view: ScenarioView;
  generation: Generation;
  /** The list of the steps. */
  children: ReactNode;
}

/** The bands of the diagram in words, around the list (E.3.5). */
export function ScreenBands({ view, generation, children }: ScreenBandsProps) {
  const translation = useTranslation();
  const { variant, screen, scenarios } = view;
  const moments = computeMoments(variant, screen.key);
  const bands = describeBands(
    moments,
    scenarios.states,
    generation,
    translation,
  );
  const show = (moment: Moment, { title, tunnels }: typeof bands.enter) => (
    <p className="screen-band">
      <strong>{title}</strong>
      <UEStateBadge
        state={moment.state}
        states={scenarios.states}
        generation={generation}
      />
      {tunnels.map((tunnel) => (
        <span key={tunnel.name}>{tunnel.label}</span>
      ))}
    </p>
  );
  return (
    <>
      {show(moments.enter, bands.enter)}
      {children}
      {show(moments.leave, bands.leave)}
    </>
  );
}
