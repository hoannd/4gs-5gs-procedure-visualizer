import type {
  DetailNode,
  MessageDetail,
} from "../src/schema/message-detail-1.gen";

/** The frame has the bytes 0, 1, 2 and so on, so an offset is its value. */
const FRAME_LENGTH = 48;
const PDU = { source: 0, offset: 32, length: 16 };

function makeNode(
  label: string,
  offset: number,
  length: number,
  changes: Partial<DetailNode> = {},
): DetailNode {
  return { label, kind: "field", source: 0, offset, length, ...changes };
}

/** A small message with one node of each kind of table E4-2. */
export function makeDetail(
  key: string,
  changes: Partial<MessageDetail> = {},
): MessageDetail {
  const bytes = Uint8Array.from({ length: FRAME_LENGTH }, (_, index) => index);
  return {
    schema_version: 1,
    key,
    frame: {
      number: Number.parseInt(key, 10),
      ts: 1_796_117_400_000_000_000,
      len: FRAME_LENGTH,
      cap_len: FRAME_LENGTH,
    },
    summary: {
      protocol: "s1ap",
      msg_type: "s1ap.UEContextReleaseRequest",
      msg_name: "UE Context Release Request",
    },
    cipher_state: "plain",
    decode_quality: "full",
    sources: [
      {
        id: 0,
        name: "Frame",
        kind: "frame",
        length: FRAME_LENGTH,
        bytes: btoa(String.fromCharCode(...bytes)),
      },
      { id: 1, name: "Joined", length: 3, bytes: btoa("{1}") },
    ],
    pdu: PDU,
    carrier: [
      makeNode("Frame 1532", 0, FRAME_LENGTH, { kind: "proto" }),
      makeNode("SCTP", 16, 16, { kind: "proto" }),
    ],
    tree: [
      makeNode("S1 Application Protocol", 32, 16, {
        kind: "proto",
        children: [
          makeNode("initiatingMessage", 32, 16, {
            children: [
              makeNode("MME-UE-S1AP-ID: 11", 34, 2, {
                field: "s1ap.MME_UE_S1AP_ID",
                masked: true,
              }),
              makeNode("Cause", 40, 4, {
                field: "s1ap.Cause",
                spec_ie: "Cause",
                children: [
                  makeNode("radioNetwork: user-inactivity (20)", 42, 1, {
                    field: "s1ap.radioNetwork",
                  }),
                ],
              }),
              makeNode("Unknown IE", 44, 2, { quality: "unknown" }),
              makeNode("Broken IE", 46, 2, { quality: "malformed" }),
            ],
          }),
        ],
      }),
      makeNode("JSON", 0, 3, { source: 1 }),
      { label: "Response in: 1540", kind: "generated" },
    ],
    privacy: {
      profile: "raw",
      masked: [{ source: 0, offset: 35, length: 1 }],
    },
    ...changes,
  };
}
