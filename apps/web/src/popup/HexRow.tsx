import {
  BYTES_PER_ROW,
  formatByte,
  formatCharacter,
  formatOffset,
} from "./hex-bytes";
import { type ByteRange, containsByte } from "./ie-tree";

/** The layers of table E4-3, from the lowest to the highest. */
export interface HexMarks {
  /** The message can have bytes in several blocks. */
  pdu: ByteRange[];
  keyIEs: ByteRange[];
  masked: ByteRange[];
  /** The payload that nobody can read (table E4-7). */
  ciphered: ByteRange[];
  selected: ByteRange | null;
  /** The byte that the keys move. */
  cursor?: number;
  /** The bytes that PSIM changed, while a person compares them. */
  changed?: ReadonlySet<number> | undefined;
}

interface HexRowProps {
  bytes: Uint8Array;
  source: number;
  row: number;
  marks: HexMarks;
}

/** 16 bytes: the offset, the hexadecimal digits and the characters. */
export function HexRow({ bytes, source, row, marks }: HexRowProps) {
  const start = row * BYTES_PER_ROW;
  const cells = Array.from(
    bytes.subarray(start, start + BYTES_PER_ROW),
    (byte, index) => {
      const offset = start + index;
      const isIn = (range: ByteRange) => containsByte(range, source, offset);
      const attributes = {
        "data-offset": offset,
        "data-pdu": marks.pdu.some(isIn) || undefined,
        "data-key-ie": marks.keyIEs.some(isIn) || undefined,
        "data-ciphered": marks.ciphered.some(isIn) || undefined,
        "data-masked": marks.masked.some(isIn) || undefined,
        "data-selected":
          (marks.selected !== null && isIn(marks.selected)) || undefined,
        "data-changed": marks.changed?.has(offset) === true || undefined,
        "data-cursor": offset === marks.cursor || undefined,
      };
      return { byte, offset, attributes };
    },
  );
  return (
    <>
      <span className="hex-offset">{formatOffset(start)}</span>
      <span className="hex-digits">
        {cells.map(({ byte, offset, attributes }) => (
          <span key={offset} {...attributes}>
            {formatByte(byte)}
          </span>
        ))}
      </span>
      <span className="hex-characters" aria-hidden="true">
        {cells.map(({ byte, offset, attributes }) => (
          <span key={offset} {...attributes}>
            {formatCharacter(byte)}
          </span>
        ))}
      </span>
    </>
  );
}
