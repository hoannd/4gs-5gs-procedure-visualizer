import { useTranslation } from "../ui/messages";

interface HiddenTrafficProps {
  /** Both ends, such as `AMF → SMF`. */
  place: string;
  /** The same with the nodes of the trace, if the pack has them. */
  nodes: string | null;
}

/** The tab Decoded of a step whose ciphered packet nobody can point to. */
export function HiddenTraffic({ place, nodes }: HiddenTrafficProps) {
  const { messages } = useTranslation();
  return (
    <div className="hidden-traffic">
      <p>{messages.hiddenTraffic.replace("{}", () => nodes ?? place)}</p>
      <p className="muted">{messages.hiddenTrafficHint}</p>
    </div>
  );
}
