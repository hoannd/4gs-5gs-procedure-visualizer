import type {
  JobView,
  ManifestLine,
  NodeSuggestion,
  ProbeView,
  Stage,
  TopologyDraft,
  TopologyMap,
  TraceView,
  Upload,
} from "../src/schema/api.gen";

export const TRACE_ID = `sha256:${"a".repeat(64)}`;
const REV = "b".repeat(64);
const WIRESHARK = { version: "4.6.11", source_sha256: "c".repeat(64) };

export function makeDraft(nodes: NodeSuggestion[]): TopologyDraft {
  return {
    schema_version: 1,
    inputs: {
      trace_id: TRACE_ID,
      probe_key: REV,
      rules_rev: REV,
      draft_rev: 2,
    },
    nodes,
    known_types: ["mme", "sgw"],
  };
}

export function makeMap(
  nodes: { name: string; type: string | string[]; addresses: string[] }[],
): TopologyMap {
  return {
    schema_version: 1,
    trace: TRACE_ID,
    nodes: nodes as unknown as TopologyMap["nodes"],
  };
}

export const TRACE: TraceView = {
  trace_id: TRACE_ID,
  trace_class: "lab",
  status: "ingested",
  capture_points: ["mme"],
  first_ts: 1_767_000_000_000_000_000,
  last_ts: 1_767_000_010_000_000_000,
  frame_count: 394,
  merged_sha256: REV,
  people: [
    {
      subject: "u1",
      name: "lan",
      role: "trace_custodian",
      since: "2026-12-30T10:00:00Z",
    },
  ],
};

export const PROBE: ProbeView = {
  ingest: {
    schema_version: 1,
    trace_id: TRACE_ID,
    ingest_key: REV,
    user_plane_filter: "",
    files: [
      {
        name: "lab.pcapng",
        capture_point: "mme",
        sha256: REV,
        clock_offset_ns: 0,
        clock_source: "reference",
        interface_ids: [0],
        packets: 400,
        kept_packets: 394,
        cut_packets: 3,
      },
    ],
  },
  report: {
    schema_version: 1,
    inputs: {
      trace_id: TRACE_ID,
      wireshark: WIRESHARK,
      key_ids: [],
      rules_rev: REV,
      engine_rev: 1,
    },
    protocols: [
      {
        protocol: "p1",
        transport: "sctp",
        port: 36412,
        frames: 40,
        messages: 41,
      },
    ],
    unknown_ports: [{ transport: "tcp", port: 8080, frames: 12 }],
    nas: [
      {
        context: "n1",
        ue_ref: "ue:1/1",
        rat: "eps",
        ciphering: "EEA2",
        source: "smc",
        deciphered: 0,
        ciphered: 6,
      },
      {
        context: "n2",
        ue_ref: "ue:2/2",
        rat: "eps",
        ciphering: "EEA0",
        source: "smc",
        deciphered: 0,
        ciphered: 12,
      },
    ],
    nas_without_context: 2,
    tls: [],
  },
  topology_draft: makeDraft([
    {
      address: "10.0.0.9",
      state: "several_types",
      hints: [
        {
          types: ["sgw"],
          reason: { vi: "lý do một", en: "reason one" },
          observations: 3,
          is_relayed: false,
        },
        {
          types: ["pgw"],
          reason: { vi: "lý do hai", en: "reason two" },
          observations: 3,
          is_relayed: false,
        },
      ],
    },
    {
      address: "10.0.0.1",
      state: "suggested",
      type: "mme",
      hints: [
        {
          types: ["mme"],
          reason: { vi: "lý do ba", en: "reason three" },
          observations: 3,
          is_relayed: false,
        },
      ],
    },
  ]),
};

export function makeJob(
  jobId: number,
  stage: Stage,
  changes: Partial<JobView> = {},
): JobView {
  return {
    job_id: jobId,
    stage,
    state: "succeeded",
    attempts: 1,
    trace_id: TRACE_ID,
    ...changes,
  };
}

export function makeManifestLine(
  changes: Partial<ManifestLine> = {},
): ManifestLine {
  return {
    manifest_id: `dm:${"d".repeat(64)}`,
    created_by: "lan",
    created_at: "2026-12-30T10:00:00Z",
    topology_rev: REV,
    wireshark: "4.6.11",
    deciphered: 12,
    ciphered: 0,
    detection_rev: REV,
    signature_rev: REV,
    variants: { "4g/3a": 1 },
    ...changes,
  };
}

/** The upload part of the API, with its faults. */
export class UploadServer {
  data: Buffer = Buffer.alloc(0);
  /** What each request to the uploads was. */
  readonly log: string[] = [];
  /** What happens to the next parts: a break before the data or after it. */
  faults: ("none" | "before" | "after" | "busy")[] = [];
  #size = 0;

  readonly answer = async (request: Request): Promise<Response> => {
    const offset = request.headers.get("upload-offset");
    this.log.push(
      offset === null ? request.method : `${request.method} ${offset}`,
    );
    if (request.method === "POST") {
      this.#size = ((await request.json()) as { size: number }).size;
      return Response.json(this.#describe(), { status: 201 });
    }
    if (request.method === "PATCH") {
      const fault = this.faults.shift();
      if (fault === "before") throw new TypeError("Failed to fetch");
      if (fault === "busy" || Number(offset) !== this.data.length) {
        return Response.json(
          { code: "input.conflict", detail: "another end" },
          { status: 409 },
        );
      }
      const part = Buffer.from(await request.arrayBuffer());
      this.data = Buffer.concat([this.data, part]);
      if (fault === "after") throw new TypeError("Failed to fetch");
    }
    return Response.json(this.#describe());
  };

  #describe(): Upload {
    return {
      upload_id: `up-${"1".repeat(32)}`,
      name: "lab.pcapng",
      size: this.#size,
      received: this.data.length,
      complete: this.data.length === this.#size,
    };
  }
}
