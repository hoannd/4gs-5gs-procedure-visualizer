import { useQuery } from "@tanstack/react-query";
import { useMemo, useState } from "react";
import { Navigate, useLocation, useSearchParams } from "react-router";

import { type Publication, PublicationContext } from "../data/publication";
import type { StaticDataSource } from "../data/static-data-source";
import type { ViewerDataSource } from "../data/viewer-data-source";
import {
  findVariant,
  readScenarioView,
  type ScenarioView,
} from "../scenario/resolve-link";
import { FIRST_OPTIONS, Scenario } from "../scenario/ScenarioPage";
import type { BuiltVariant } from "../schema/built-content-1.gen";
import type { IndexedPack } from "../schema/evidence-pack-1.gen";
import { Waiting } from "./ListParts";
import { useReviewMessages } from "./review-messages";

/** The files that Studio shares with the Viewer. */
export interface StudioContent {
  files: StaticDataSource;
  /** Whether the Spec Entries have the IEs, see `AppConfig`. */
  hasSpecIEs: boolean;
}

/** Read a variant for its names. Null when the content does not have it. */
export function useVariant(
  files: StaticDataSource,
  contentRev: string | undefined,
  variantKey: string | null | undefined,
) {
  return useQuery({
    queryKey: ["studio-variant", contentRev, variantKey],
    queryFn: async (): Promise<BuiltVariant | null> => {
      const index = await files.readScenarioIndex(contentRev ?? "");
      const entry = findVariant(index, variantKey ?? "");
      return entry ? files.readVariant(index.content_rev, entry.path) : null;
    },
    enabled: contentRev !== undefined && variantKey != null,
    staleTime: Infinity,
  });
}

/** The variants that the viewers see now. S7 uses this content. */
export function useActiveVariants(files: StaticDataSource) {
  return useQuery({
    queryKey: ["active-variants"],
    queryFn: async () => {
      const { content_rev: contentRev } = await files.readCurrent();
      return (await files.readScenarioIndex(contentRev)).variants;
    },
  });
}

interface ScenarioFrameProps {
  content: StudioContent;
  /** Where the bindings and the messages come from. */
  source: ViewerDataSource;
  pack: IndexedPack;
  variant: BuiltVariant;
  screenKey: string | undefined;
  /** The address of the page. The key of a screen follows it. */
  path: string;
}

/** The page of a scenario as the viewers see it, inside Studio (E.5.4). */
export function ScenarioFrame(props: ScenarioFrameProps) {
  const { content, source, pack, variant, screenKey, path } = props;
  const messages = useReviewMessages();
  const { search } = useLocation();
  const [searchParams] = useSearchParams();
  const [options, setOptions] = useState(FIRST_OPTIONS);
  const firstKey = variant.screens[0]?.key ?? "";
  const { data, error, refetch } = useQuery({
    queryKey: ["studio-scenario", pack.pack_id, screenKey],
    queryFn: async (): Promise<ScenarioView | null> => {
      const index = await source.readScenarioIndex(pack.content_rev);
      const entry = findVariant(index, variant.variant);
      return entry
        ? readScenarioView(source, index, entry, screenKey ?? "", pack)
        : null;
    },
    enabled: screenKey !== undefined,
    staleTime: Infinity,
    structuralSharing: false,
  });
  const scenarios = data?.scenarios;
  const publication = useMemo<Publication | null>(
    () =>
      scenarios
        ? {
            source,
            scenarios,
            evidence: { schema_version: 1, version: 1, variants: {} },
            hasSpecIEs: content.hasSpecIEs,
          }
        : null,
    [source, scenarios, content.hasSpecIEs],
  );
  if (screenKey === undefined) {
    return (
      <Navigate to={{ pathname: `${path}/${firstKey}`, search }} replace />
    );
  }
  if (data === null) {
    return <p className="notice">{messages.noVariant}</p>;
  }
  if (!data || !publication) {
    return <Waiting error={error} refetch={refetch} />;
  }
  return (
    <PublicationContext value={publication}>
      <Scenario
        view={data}
        generation={variant.variant.startsWith("5g") ? "5g" : "4g"}
        stepId={searchParams.get("step")}
        options={options}
        onOptionsChange={setOptions}
        path={path}
      />
    </PublicationContext>
  );
}
