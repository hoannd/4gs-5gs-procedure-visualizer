import type {
  IndexedVariant,
  ScenarioIndex,
} from "../schema/built-content-1.gen";
import type { ContentText } from "../ui/messages";
import type { Generation } from "../ui/preferences";

export interface CaseOfGeneration {
  number: number;
  title: ContentText | undefined;
  story: ContentText | undefined;
  variants: IndexedVariant[];
}

/**
 * Return the cases of one generation in the order of their numbers. A case
 * without a line in the story still shows its variants.
 */
export function listCases(
  index: ScenarioIndex,
  generation: Generation,
): CaseOfGeneration[] {
  const variants = Map.groupBy(
    index.variants.filter((item) => item.variant.startsWith(`${generation}/`)),
    // The key is `<generation>/<number of the case><letter>`.
    (item) => parseInt(item.variant.slice(generation.length + 1), 10),
  );
  const stories = new Map(index.story?.cases.map((item) => [item.no, item]));
  return [...new Set([...stories.keys(), ...variants.keys()])]
    .sort((left, right) => left - right)
    .map((number) => ({
      number,
      title: stories.get(number)?.title[generation],
      story: stories.get(number)?.story,
      variants: variants.get(number) ?? [],
    }));
}
