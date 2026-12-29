import type { KeyIE } from "../schema/built-content-1.gen";
import type {
  SpecEntry,
  SpecIE,
  SpecIEAttributes,
} from "../schema/spec-entry-1.gen";
import { useTranslation } from "../ui/messages";

interface SpecTabProps {
  entry: SpecEntry;
  keyIEs: ReadonlyMap<string, KeyIE>;
}

interface IERow {
  ie: SpecIE;
  path: string;
  level: number;
}

function listIERows(ies: SpecIE[], parentPath = "", level = 0): IERow[] {
  return ies.flatMap((ie, index) => {
    const path = `${parentPath}${String(index)}.`;
    return [
      { ie, path, level },
      ...listIERows(ie.children ?? [], path, level + 1),
    ];
  });
}

/** The structure of the message in the spec (E.4.5), without values. */
export function SpecTab({ entry, keyIEs }: SpecTabProps) {
  const { messages, pickText } = useTranslation();
  const rows = listIERows(entry.ies);
  // Each family of protocols fills other attributes (table E4-5).
  const columns = (
    [
      ["iei", messages.specIEI],
      ["format", messages.specFormat],
      ["length", messages.specLength],
      ["ie_id", messages.specIEId],
      ["criticality", messages.specCriticality],
      ["ie_type", messages.specIEType],
      ["instance", messages.specInstance],
      ["json_type", messages.specJsonType],
    ] satisfies [keyof SpecIEAttributes, string][]
  ).filter(([key]) => rows.some(({ ie }) => ie.attrs?.[key] !== undefined));
  const { source } = entry;
  const presences = {
    M: messages.presenceM,
    O: messages.presenceO,
    C: messages.presenceC,
  };
  return (
    <div className="spec-tab" tabIndex={0} role="group" aria-label={entry.name}>
      <p>
        <strong>{entry.name}</strong>
        <br />
        {[
          `${source.doc} v${source.version}`,
          ...(source.clause ? [`${messages.clause} ${source.clause}`] : []),
          entry.release,
        ].join(", ")}
      </p>
      {!entry.generated.reviewed && (
        <p className="notice">{messages.specNotReviewed}</p>
      )}
      <p className="muted">{messages.specWithoutValues}</p>
      <table>
        <thead>
          <tr>
            <th scope="col">{messages.ieName}</th>
            <th scope="col">{messages.presence}</th>
            <th scope="col">{messages.ieType}</th>
            {columns.map(([key, label]) => (
              <th key={key} scope="col">
                {label}
              </th>
            ))}
            <th scope="col">{messages.clause}</th>
          </tr>
        </thead>
        <tbody>
          {rows.map(({ ie, path, level }) => {
            const keyIE = keyIEs.get(ie.id);
            return (
              <tr key={path} data-key-ie={keyIE !== undefined || undefined}>
                <th
                  scope="row"
                  style={{
                    paddingInlineStart: `${String(0.5 + level * 1.125)}rem`,
                  }}
                >
                  {keyIE && (
                    <span
                      className="ie-mark"
                      data-mark="key"
                      role="img"
                      aria-label={messages.markKeyIE}
                      title={keyIE.why ? pickText(keyIE.why) : undefined}
                    >
                      ★
                    </span>
                  )}
                  {ie.name}
                </th>
                <td>
                  <abbr title={presences[ie.presence]}>{ie.presence}</abbr>
                </td>
                <td>{ie.type}</td>
                {columns.map(([key]) => (
                  <td key={key}>{ie.attrs?.[key]?.toString()}</td>
                ))}
                <td>{ie.ref}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
