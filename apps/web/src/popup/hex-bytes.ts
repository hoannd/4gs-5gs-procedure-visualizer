export const BYTES_PER_ROW = 16;

const FIRST_VISIBLE = 0x20;
const LAST_VISIBLE = 0x7e;

export function decodeBytes(base64: string): Uint8Array {
  return Uint8Array.from(atob(base64), (char) => char.charCodeAt(0));
}

export function formatByte(byte: number): string {
  return byte.toString(16).padStart(2, "0");
}

export function formatOffset(offset: number): string {
  return offset.toString(16).padStart(4, "0");
}

export function formatCharacter(byte: number): string {
  return byte >= FIRST_VISIBLE && byte <= LAST_VISIBLE
    ? String.fromCharCode(byte)
    : ".";
}

export function countRows(bytes: Uint8Array): number {
  return Math.ceil(bytes.length / BYTES_PER_ROW);
}
