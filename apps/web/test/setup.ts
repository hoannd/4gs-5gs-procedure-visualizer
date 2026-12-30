import "@testing-library/jest-dom/vitest";

import { cleanup } from "@testing-library/react";
import { afterEach, vi } from "vitest";

// jsdom has no layout, so it does not have this method.
Element.prototype.scrollIntoView = vi.fn();
// It has no canvas either. The page then takes the fixed table of widths.
HTMLCanvasElement.prototype.getContext = () => null;
// Without a size, a list that draws only the visible rows is empty.
Object.defineProperties(Element.prototype, {
  clientWidth: { value: 600 },
  clientHeight: { value: 600 },
});
Element.prototype.scrollTo = vi.fn();
window.ResizeObserver = class {
  readonly #callback: ResizeObserverCallback;
  constructor(callback: ResizeObserverCallback) {
    this.#callback = callback;
  }
  observe() {
    this.#callback([], this);
  }
  unobserve = vi.fn();
  disconnect = vi.fn();
};
// jsdom has its own classes for bytes, but Web Crypto comes from Node.js and
// returns the classes of Node.js. A browser has only one of each.
Object.assign(globalThis, {
  ArrayBuffer: Buffer.alloc(0).buffer.constructor,
  Uint8Array: Object.getPrototypeOf(Buffer) as unknown,
});
// Playwright tests the real dialog, with its focus.
function openDialog(this: HTMLDialogElement) {
  this.open = true;
}
function closeDialog(this: HTMLDialogElement) {
  this.open = false;
}
Object.assign(HTMLDialogElement.prototype, {
  show: openDialog,
  showModal: openDialog,
  close: closeDialog,
});
window.matchMedia = (query) =>
  Object.assign(new EventTarget(), {
    matches: false,
    media: query,
    onchange: null,
    addListener: vi.fn(),
    removeListener: vi.fn(),
  });

afterEach(() => {
  cleanup();
  localStorage.clear();
});
