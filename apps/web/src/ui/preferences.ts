import { create } from "zustand";
import { persist } from "zustand/middleware";

import type { Language } from "./messages";

export type Theme = "system" | "light" | "dark";
export type Generation = "4g" | "5g";

interface Preferences {
  theme: Theme;
  language: Language;
  /** The generation whose Home was open last. */
  generation: Generation;
  /** Whether the popup shows the words of the author about the step. */
  isExplanationOpen: boolean;
  /** Whether the tab Decoded shows a JSON body as text. */
  isBodyText: boolean;
  /** Whether the tab Hex marks the bytes that PSIM changed. */
  isComparingBytes: boolean;
  /** Whether the tab Spec leaves out the IEs that the message lacks. */
  showsPresentIEsOnly: boolean;
}

/** Only wishes of the person are here, never data of a trace (E.1.3). */
export const usePreferences = create<Preferences>()(
  persist(
    (): Preferences => ({
      theme: "system",
      language: "vi",
      generation: "4g",
      isExplanationOpen: true,
      isBodyText: false,
      isComparingBytes: false,
      showsPresentIEsOnly: false,
    }),
    { name: "psim-preferences", version: 1 },
  ),
);
