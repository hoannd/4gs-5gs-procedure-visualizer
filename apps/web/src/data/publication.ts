import { createContext, use } from "react";

import type { ScenarioIndex } from "../schema/built-content-1.gen";
import type { EvidenceIndex } from "../schema/evidence-pack-1.gen";
import { isOlderVersion } from "./app-version";
import { StaticFileError } from "./static-file-error";
import type { ViewerDataSource } from "./viewer-data-source";

/** What the static root shows now. The parts always fit together. */
export interface Publication {
  source: ViewerDataSource;
  scenarios: ScenarioIndex;
  evidence: EvidenceIndex;
  /** Whether the Spec Entries have the IEs, see `AppConfig`. */
  hasSpecIEs: boolean;
}

export async function readPublication(
  source: ViewerDataSource,
  appVersion: string,
  hasSpecIEs = true,
): Promise<Publication> {
  const [current, evidence] = await Promise.all([
    source.readCurrent(),
    source.readEvidenceIndex(),
  ]);
  if (isOlderVersion(appVersion, current.min_app_version)) {
    throw new StaticFileError("newer", "current.json");
  }
  const scenarios = await source.readScenarioIndex(current.content_rev);
  return { source, scenarios, evidence, hasSpecIEs };
}

export const PublicationContext = createContext<Publication | null>(null);

export function usePublication(): Publication {
  const publication = use(PublicationContext);
  if (publication === null) {
    throw new Error("usePublication needs a PublicationContext");
  }
  return publication;
}
