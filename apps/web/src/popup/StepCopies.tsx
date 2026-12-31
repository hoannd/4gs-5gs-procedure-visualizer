import { useHref, useLocation, useSearchParams } from "react-router";

import { useTranslation } from "../ui/messages";
import {
  makeFullLink,
  makeShortLink,
  type StepAddress,
  type Tab,
} from "./popup-link";
import { useCopying } from "./use-copying";

interface StepCopiesProps {
  title: string;
  place: string;
  interfaceName: string;
  state: string | null;
  address: StepAddress;
  /** The open message, or `null` for the main one of the step. */
  messageKey: string | null;
  tab: Tab;
  /** Whether the page has evidence that the Viewer cannot open. */
  isPrivate: boolean;
}

/** The links to the step, and its facts as text (table E4-10). */
export function StepCopies(props: StepCopiesProps) {
  const { address, messageKey, tab } = props;
  const { messages } = useTranslation();
  const [searchParams] = useSearchParams();
  const page = useLocation();
  const { copy, notice } = useCopying();
  const shortLink = useHref(makeShortLink(address));
  const fullLink = useHref(
    props.isPrivate
      ? { pathname: page.pathname, search: page.search }
      : makeFullLink(address, tab, messageKey, searchParams.get("ie")),
  );
  const makeAddress = (link: string) =>
    new URL(link, window.location.href).href;
  return (
    <div className="popup-actions">
      <button
        type="button"
        title={messages.copyShortLinkHint}
        onClick={() => {
          copy(makeAddress(shortLink));
        }}
      >
        {messages.copyShortLink}
      </button>
      <button
        type="button"
        title={messages.copyFullLinkHint}
        onClick={() => {
          copy(makeAddress(fullLink));
        }}
      >
        {messages.copyFullLink}
      </button>
      <button
        type="button"
        onClick={() => {
          const lines = [
            props.title,
            `${props.place}, ${props.interfaceName}`,
            props.state,
            makeAddress(shortLink),
          ];
          copy(lines.filter((line) => line !== null).join("\n"));
        }}
      >
        {messages.copySummary}
      </button>
      <span role="status">{notice}</span>
    </div>
  );
}
