import { describe, expect, it } from "vitest";

import { layOutJson } from "../src/popup/json-text";

function layOut(text: string, start = 0) {
  const bytes = new TextEncoder().encode(text);
  return layOutJson(bytes, start, bytes.length - start);
}

function format(text: string): string {
  return layOut(text)
    .map(
      ({ depth, parts }) =>
        "  ".repeat(depth) + parts.map((part) => part.text).join(""),
    )
    .join("\n");
}

describe("JSON body as text", () => {
  it("given a compact text, then each member has its own line", () => {
    expect(format('{"a":1,"b":{"c":["x, {y}",true]},"d":{},"e":[]}')).toBe(
      [
        "{",
        '  "a":1,',
        '  "b":{',
        '    "c":[',
        '      "x, {y}",',
        "      true",
        "    ]",
        "  },",
        '  "d":{},',
        '  "e":[]',
        "}",
      ].join("\n"),
    );
  });

  it("given spaces in the text, then the layout is the same", () => {
    expect(format('{\r\n "a" : [ 1 , 2 ] , "b" : { } }')).toBe(
      format('{"a":[1,2],"b":{}}'),
    );
  });

  it("given a text inside a block, then each part keeps its bytes", () => {
    const text = 'xx{"é":"a\\"b"}';
    const bytes = new TextEncoder().encode(text);

    const parts = layOut(text, 2).flatMap((line) => line.parts);

    expect(parts.map((part) => part.text)).toEqual([
      "{",
      '"é"',
      ":",
      '"a\\"b"',
      "}",
    ]);
    expect(parts[0]?.start).toBe(2);
    for (const { text: shown, start, end } of parts) {
      expect(new TextDecoder().decode(bytes.subarray(start, end))).toBe(shown);
    }
  });

  it("given a hidden value or a cut text, then the rest still shows", () => {
    expect(format('{"a":****,"b":2}')).toBe('{\n  "a":****,\n  "b":2\n}');
    expect(format('{"a":"cut')).toBe('{\n  "a":"cut');
    expect(format("")).toBe("");
  });
});
