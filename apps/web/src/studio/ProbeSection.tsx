import { type ReactNode, useState } from "react";

import type {
  IngestedFile,
  NASContextReport,
  ProbeReport,
  ProbeView,
  TLSConnectionReport,
  TraceView,
  UnknownPortReport,
} from "../schema/api.gen";
import { type Formats, useFormats } from "./format";
import {
  fillIn,
  type StudioMessages,
  useStudioMessages,
} from "./studio-messages";

interface ProbeSectionProps {
  trace: TraceView;
  probe: ProbeView;
  /** Called with a Decode As rule for a port. */
  onDeclare: (rule: string) => void;
}

/** The Probe report: how well PSIM will read this trace (table E5-2). */
export function ProbeSection({ trace, probe, onDeclare }: ProbeSectionProps) {
  const messages = useStudioMessages();
  const { ingest, report } = probe;
  return (
    <section aria-labelledby="probe-title">
      <h2 id="probe-title">{messages.probeTitle}</h2>
      <Forecast report={report} />
      <Overview trace={trace} files={ingest.files} />
      <FileTable files={ingest.files} />
      <ProtocolTable report={report} />
      <UnknownPorts ports={report.unknown_ports} onDeclare={onDeclare} />
      <NASTable report={report} />
      <TLSTable connections={report.tls} />
      <p className="muted">{messages.noKeyEntry}</p>
    </section>
  );
}

function sum(values: readonly number[]): number {
  return values.reduce((total, value) => total + value, 0);
}

/**
 * Tell whether the messages of a context are in clear text although their
 * header says "ciphered". Algorithm number 0 changes no byte in both systems.
 */
function isNullCiphering({ ciphering }: NASContextReport): boolean {
  return /\D0$/.test(ciphering);
}

/** The report also lists each connection in clear text. */
function isTLS({ state }: TLSConnectionReport): boolean {
  return state !== "cleartext";
}

/** The conclusion of the report, so it comes first. */
function Forecast({ report }: { report: ProbeReport }) {
  const messages = useStudioMessages();
  const formats = useFormats();
  const total =
    report.nas_without_context + sum(report.nas.map((item) => item.ciphered));
  const readable = sum(
    report.nas.filter(isNullCiphering).map((item) => item.ciphered),
  );
  const lost = total - readable;
  const protectedCount = report.tls.filter(isTLS).length;
  const closed = report.tls.filter(
    ({ state }) =>
      state === "no_secret" || state === "no_handshake" || state === "failed",
  ).length;
  return (
    <div className="forecast">
      <strong>{messages.forecast}</strong>
      <p>
        {lost === 0
          ? messages.forecastNone
          : fillIn(
              messages.forecastText,
              formats.number(lost),
              formats.number(total),
              formats.number(Math.round((100 * lost) / total)),
            )}
      </p>
      {closed > 0 && (
        <p>
          {fillIn(
            messages.forecastTLS,
            formats.number(closed),
            formats.number(protectedCount),
          )}
        </p>
      )}
    </div>
  );
}

interface OverviewProps {
  trace: TraceView;
  files: readonly IngestedFile[];
}

function Overview({ trace, files }: OverviewProps) {
  const messages = useStudioMessages();
  const formats = useFormats();
  return (
    <dl className="facts">
      <dt>{messages.files}</dt>
      <dd>{formats.number(files.length)}</dd>
      <dt>{messages.timeRange}</dt>
      <dd>
        {formats.traceTime(trace.first_ts)} – {formats.traceTime(trace.last_ts)}
      </dd>
      <dt>{messages.keptPackets}</dt>
      <dd>
        {fillIn(
          messages.ofPackets,
          formats.number(sum(files.map((file) => file.kept_packets))),
          formats.number(sum(files.map((file) => file.packets))),
        )}
      </dd>
    </dl>
  );
}

interface TableProps {
  title: string;
  heads: readonly string[];
  /** What to tell when there is no row. */
  empty?: string;
  children: ReactNode[];
}

function Table({ title, heads, empty, children }: TableProps) {
  if (children.length === 0) {
    return (
      <>
        <h3>{title}</h3>
        <p className="muted">{empty}</p>
      </>
    );
  }
  return (
    <>
      <h3>{title}</h3>
      <div className="table-box">
        <table aria-label={title}>
          <thead>
            <tr>
              {heads.map((head) => (
                <th key={head}>{head}</th>
              ))}
            </tr>
          </thead>
          <tbody>{children}</tbody>
        </table>
      </div>
    </>
  );
}

function FileTable({ files }: { files: readonly IngestedFile[] }) {
  const messages = useStudioMessages();
  const formats = useFormats();
  return (
    <Table
      title={messages.warnings}
      heads={[
        messages.file,
        messages.capturePoint,
        messages.cutPackets,
        messages.clock,
      ]}
    >
      {files.map((file) => (
        <tr key={file.name}>
          <td>{file.name}</td>
          <td>{file.capture_point}</td>
          <td data-warning={file.cut_packets > 0 || undefined}>
            {formats.number(file.cut_packets)}
          </td>
          <td>{describeClock(file, files.length, messages, formats)}</td>
        </tr>
      ))}
    </Table>
  );
}

function describeClock(
  file: IngestedFile,
  fileCount: number,
  messages: StudioMessages,
  formats: Formats,
): string {
  const offset = formats.offset(file.clock_offset_ns);
  switch (file.clock_source ?? "unknown") {
    case "reference":
      return messages.clockreference;
    case "declared":
      return fillIn(messages.clockdeclared, offset);
    case "estimated":
      return fillIn(
        messages.clockestimated,
        offset,
        formats.number(file.common_packets ?? 0),
        file.clock_compared_with ?? "",
      );
    case "unknown":
      // One clock has nothing to compare with.
      return fileCount === 1 ? messages.clockreference : messages.clockunknown;
  }
}

function ProtocolTable({ report }: { report: ProbeReport }) {
  const messages = useStudioMessages();
  const formats = useFormats();
  return (
    <Table
      title={messages.protocols}
      heads={[
        messages.protocol,
        messages.port,
        messages.frames,
        messages.messageCount,
      ]}
      empty={messages.noProtocols}
    >
      {report.protocols.map((item) => (
        <tr key={`${item.protocol} ${item.transport} ${String(item.port)}`}>
          <td>{item.protocol}</td>
          <td>
            {item.transport}/{item.port}
          </td>
          <td>{formats.number(item.frames)}</td>
          <td>{formats.number(item.messages)}</td>
        </tr>
      ))}
    </Table>
  );
}

interface UnknownPortsProps {
  ports: readonly UnknownPortReport[];
  onDeclare: (rule: string) => void;
}

function UnknownPorts({ ports, onDeclare }: UnknownPortsProps) {
  const messages = useStudioMessages();
  const formats = useFormats();
  return (
    <>
      <Table
        title={messages.unknownPorts}
        heads={[messages.port, messages.frames, "Decode As"]}
        empty={messages.noUnknownPorts}
      >
        {ports.map((item) => (
          <tr key={`${item.transport} ${String(item.port)}`}>
            <td>
              {item.transport}/{item.port}
            </td>
            <td>{formats.number(item.frames)}</td>
            <td>
              <PortForm port={item} onDeclare={onDeclare} />
            </td>
          </tr>
        ))}
      </Table>
      {ports.length > 0 && <p className="muted">{messages.unknownPortsHint}</p>}
    </>
  );
}

interface PortFormProps {
  port: UnknownPortReport;
  onDeclare: (rule: string) => void;
}

function PortForm({ port, onDeclare }: PortFormProps) {
  const messages = useStudioMessages();
  const [protocol, setProtocol] = useState("");
  const place = `${port.transport}/${String(port.port)}`;
  return (
    <form
      className="inline-form"
      onSubmit={(event) => {
        event.preventDefault();
        onDeclare(`${port.transport}.port==${String(port.port)},${protocol}`);
        setProtocol("");
      }}
    >
      <input
        required
        pattern="[a-z0-9_.\-]+"
        aria-label={fillIn(messages.declareProtocol, place)}
        value={protocol}
        onChange={(event) => {
          setProtocol(event.target.value);
        }}
      />
      <button type="submit">{messages.declare}</button>
    </form>
  );
}

function NASTable({ report }: { report: ProbeReport }) {
  const messages = useStudioMessages();
  const formats = useFormats();
  return (
    <>
      <Table
        title={messages.nas}
        heads={[
          messages.ue,
          messages.algorithm,
          messages.algorithmSource,
          messages.cipheredMessages,
        ]}
        empty={messages.noNas}
      >
        {report.nas.map((item) => (
          <tr key={item.context}>
            <td>{item.ue_ref}</td>
            <td>
              {[item.ciphering, item.integrity].filter(Boolean).join(", ")}
            </td>
            <td>{messages[`source${item.source}`]}</td>
            <td>{formats.number(isNullCiphering(item) ? 0 : item.ciphered)}</td>
          </tr>
        ))}
      </Table>
      {report.nas_without_context > 0 && (
        <p>
          {fillIn(
            messages.nasWithoutContext,
            formats.number(report.nas_without_context),
          )}
        </p>
      )}
    </>
  );
}

function TLSTable({
  connections,
}: {
  connections: readonly TLSConnectionReport[];
}) {
  const messages = useStudioMessages();
  const formats = useFormats();
  const shown = connections.filter(isTLS);
  const clearCount = connections.length - shown.length;
  return (
    <>
      <Table
        title={messages.tls}
        heads={[
          messages.client,
          messages.server,
          messages.serverName,
          messages.version,
          messages.status,
        ]}
        empty={messages.noTls}
      >
        {shown.map((item) => (
          <tr key={item.stream}>
            <td>{item.client}</td>
            <td>{item.server}</td>
            <td>{item.sni}</td>
            <td>{item.version}</td>
            <td>{messages[`tls${item.state}`]}</td>
          </tr>
        ))}
      </Table>
      {clearCount > 0 && (
        <p className="muted">
          {fillIn(messages.clearConnections, formats.number(clearCount))}
        </p>
      )}
    </>
  );
}
