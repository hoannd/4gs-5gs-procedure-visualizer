import type { HiddenConnection } from "../schema/evidence-pack-1.gen";
import { useTranslation } from "../ui/messages";

interface HiddenTrafficProps {
  /** Both ends, such as `AMF → SMF`. */
  place: string;
  /** The same with the nodes of the trace, if the pack has them. */
  nodes: string | null;
  /** An older pack has none. */
  connections: readonly HiddenConnection[];
}

/** The tab Decoded of a step whose ciphered packet nobody can point to. */
export function HiddenTraffic(props: HiddenTrafficProps) {
  const { place, nodes, connections } = props;
  const { messages } = useTranslation();
  return (
    <div className="hidden-traffic">
      <p>{messages.hiddenTraffic.replace("{}", () => nodes ?? place)}</p>
      {connections.length > 0 && (
        <>
          <ul className="hidden-connections">
            {connections.map((connection, index) => (
              // Two connections can have the same facts, and none moves.
              <li key={index}>
                <Connection connection={connection} />
              </li>
            ))}
          </ul>
          <p className="muted">{messages.hiddenSizeHint}</p>
        </>
      )}
      <p className="muted">{messages.hiddenTrafficHint}</p>
    </div>
  );
}

function Connection({ connection }: { connection: HiddenConnection }) {
  const { messages } = useTranslation();
  const { client, server, version, records, size } = connection;
  return (
    <dl className="popup-facts">
      <dt>{messages.connectionEnds}</dt>
      <dd>
        {client} → {server}
      </dd>
      <dt>{messages.serverName}</dt>
      <dd>{connection.server_name ?? messages.notInTrace}</dd>
      <dt>{messages.tlsVersion}</dt>
      <dd>{version ?? messages.notInTrace}</dd>
      {records !== undefined && size !== undefined && (
        <>
          <dt>{messages.hiddenData}</dt>
          <dd>
            {messages.hiddenRecords
              .replace("{}", String(records))
              .replace("{}", String(size))}
          </dd>
        </>
      )}
    </dl>
  );
}
