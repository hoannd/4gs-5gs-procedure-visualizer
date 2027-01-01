import { useEffect, useMemo, useState } from "react";

import { useMediaQuery } from "../ui/use-media-query";
import type { StoryStage, UEPlace } from "./story-place";

/** In milliseconds. `story-map.css` moves the UE in the same time. */
const HIGHLIGHT_TIME = 300;
const MOVE_TIME = 900;
const STATE_TIME = 700;

interface Frame {
  start: number;
  place: UEPlace;
}

/**
 * The places that the map shows one after the other (figure E2-2): the case
 * lights up, the UE goes, then its state and its lines change.
 */
export function listFrames(stage: StoryStage): Frame[] {
  const { before, between, after, motion } = stage;
  const frames: Frame[] = [{ start: 0, place: before }];
  let start = HIGHLIGHT_TIME;
  if (motion !== "none") {
    frames.push({ start, place: { ...before, at: after.at } });
    start += MOVE_TIME;
  }
  for (const place of [...between, after]) {
    frames.push({ start, place });
    start += STATE_TIME;
  }
  // The last change has time to end, too.
  frames.push({ start, place: after });
  return frames;
}

export interface StoryPlay {
  place: UEPlace;
  isPlaying: boolean;
}

/**
 * Play one stage, then stay at its end.
 *
 * `playKey` is new for each time that a person asks for it. Without one, or
 * for a person who wants less motion, the end is there at once (table E1-5).
 */
export function useStoryPlay(
  stage: StoryStage | null,
  playKey: string | null,
  end: UEPlace,
): StoryPlay {
  const wantsLessMotion = useMediaQuery("(prefers-reduced-motion: reduce)");
  const [shown, setShown] = useState({ key: "", index: 0 });
  const frames = useMemo(
    () =>
      stage && playKey !== null && !wantsLessMotion ? listFrames(stage) : [],
    [stage, playKey, wantsLessMotion],
  );

  useEffect(() => {
    if (playKey === null) {
      return;
    }
    const timers = frames.map(({ start }, index) =>
      setTimeout(() => {
        setShown({ key: playKey, index });
      }, start),
    );
    return () => {
      timers.forEach(clearTimeout);
    };
  }, [frames, playKey]);

  const index = shown.key === playKey ? shown.index : 0;
  return {
    place: frames[index]?.place ?? end,
    isPlaying: index < frames.length - 1,
  };
}
