import { useState } from "react";

import type { MessageDetail } from "../schema/message-detail-1.gen";
import { copyText } from "../ui/copy-text";
import { useTranslation } from "../ui/messages";

/** Whether this visit already showed the notice about real data. */
let wasRealDataNoticeShown = false;

interface CopyOptions {
  /** The text has values of a real subscriber. */
  isRealData?: boolean;
}

export interface Copying {
  copy: (text: string, options?: CopyOptions) => void;
  /** What to tell the person about the last copy. */
  notice: string;
}

/** Whether the privacy filter did not replace the identifiers. */
export function hasRealData(detail: MessageDetail): boolean {
  return detail.privacy?.profile !== "pseudonymized";
}

/** Copy a text, and tell the person what happened (table E4-10). */
export function useCopying(): Copying {
  const { messages } = useTranslation();
  const [notice, setNotice] = useState("");
  const copy = (text: string, { isRealData = false }: CopyOptions = {}) => {
    void copyText(text).then((isDone) => {
      if (!isDone) {
        setNotice(messages.copyFailed);
      } else if (isRealData && !wasRealDataNoticeShown) {
        wasRealDataNoticeShown = true;
        setNotice(`${messages.copied} ${messages.copiedRealData}`);
      } else {
        setNotice(messages.copied);
      }
    });
  };
  return { copy, notice };
}
