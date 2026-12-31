/** A piece of the text, with its bytes in the block. */
export interface TextPart {
  text: string;
  start: number;
  end: number;
  /** Whether it is a name or a value, not a sign between them. */
  isWord: boolean;
}

export interface TextLine {
  depth: number;
  parts: TextPart[];
}

const OPENING = "{[";
const CLOSING = "}]";
const SIGNS = `${OPENING}${CLOSING},:`;
const SPACES = " \t\r\n";

/**
 * Put a JSON text on lines with indentation, without a change to its values.
 *
 * It does not use `JSON.parse`: each piece must keep its place in the bytes,
 * and the pattern of the privacy filter can stand where JSON has a number.
 */
export function layOutJson(
  bytes: Uint8Array,
  start: number,
  length: number,
): TextLine[] {
  const words = readParts(bytes, start, Math.min(start + length, bytes.length));
  const lines: TextLine[] = [{ depth: 0, parts: [] }];
  let depth = 0;
  words.forEach((part, index) => {
    const isSign = !part.isWord;
    const before = words[index - 1];
    const isEmpty = before !== undefined && isPair(before, part);
    if (isSign && CLOSING.includes(part.text)) {
      depth = Math.max(depth - 1, 0);
      if (!isEmpty) {
        lines.push({ depth, parts: [] });
      }
    }
    lines.at(-1)?.parts.push(part);
    if (isSign && OPENING.includes(part.text)) {
      depth += 1;
    }
    const next = words[index + 1];
    const endsLine =
      isSign &&
      (part.text === "," ||
        (OPENING.includes(part.text) && !(next && isPair(part, next))));
    // A closing sign starts its own line.
    const isNextClosing =
      next !== undefined && !next.isWord && CLOSING.includes(next.text);
    if (endsLine && next && !isNextClosing) {
      lines.push({ depth, parts: [] });
    }
  });
  return lines;
}

function isPair(first: TextPart, second: TextPart): boolean {
  return (
    !first.isWord &&
    !second.isWord &&
    [`{}`, `[]`].includes(first.text + second.text)
  );
}

function readParts(bytes: Uint8Array, start: number, end: number): TextPart[] {
  const decoder = new TextDecoder();
  const parts: TextPart[] = [];
  const read = (offset: number) => String.fromCharCode(bytes[offset] ?? 0);
  let offset = start;
  while (offset < end) {
    const first = offset;
    const char = read(first);
    offset += 1;
    if (SPACES.includes(char)) {
      continue;
    }
    const isWord = !SIGNS.includes(char);
    if (char === '"') {
      while (offset < end && read(offset) !== '"') {
        offset += read(offset) === "\\" ? 2 : 1;
      }
      offset = Math.min(offset + 1, end);
    } else if (isWord) {
      while (offset < end && !`${SIGNS}${SPACES}"`.includes(read(offset))) {
        offset += 1;
      }
    }
    parts.push({
      text: decoder.decode(bytes.subarray(first, offset)),
      start: first,
      end: offset,
      isWord,
    });
  }
  return parts;
}
