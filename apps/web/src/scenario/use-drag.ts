import { type MouseEvent, type PointerEvent, useRef } from "react";

/** A hand that shakes during a click does not start to drag. */
const LEAST_DISTANCE = 4;

interface Drag {
  x: number;
  y: number;
  left: number;
  top: number;
}

/**
 * Move the content of a scroll box with the mouse. A finger and a touchpad
 * scroll the box without this.
 */
export function useDrag() {
  const drag = useRef<Drag | null>(null);
  const hasMoved = useRef(false);

  const stop = (event: PointerEvent<HTMLElement>) => {
    drag.current = null;
    delete event.currentTarget.dataset.dragging;
  };
  return {
    onPointerDown: (event: PointerEvent<HTMLElement>) => {
      hasMoved.current = false;
      const box = event.currentTarget;
      const place = box.getBoundingClientRect();
      const isOnScrollBar =
        event.clientX - place.left - box.clientLeft >= box.clientWidth ||
        event.clientY - place.top - box.clientTop >= box.clientHeight;
      if (
        event.pointerType === "mouse" &&
        event.button === 0 &&
        !isOnScrollBar
      ) {
        drag.current = {
          x: event.clientX,
          y: event.clientY,
          left: box.scrollLeft,
          top: box.scrollTop,
        };
      }
    },
    onPointerMove: (event: PointerEvent<HTMLElement>) => {
      const start = drag.current;
      if (!start) {
        return;
      }
      if (event.buttons === 0) {
        // The button went up outside the box.
        stop(event);
        return;
      }
      const box = event.currentTarget;
      const x = event.clientX - start.x;
      const y = event.clientY - start.y;
      if (!hasMoved.current) {
        if (Math.hypot(x, y) < LEAST_DISTANCE) {
          return;
        }
        hasMoved.current = true;
        box.setPointerCapture(event.pointerId);
        box.dataset.dragging = "";
      }
      box.scrollLeft = start.left - x;
      box.scrollTop = start.top - y;
    },
    onPointerUp: stop,
    onPointerCancel: stop,
    // The end of a drag is not a click on a step. The key Enter also makes a
    // click, with the detail 0, and that one always counts.
    onClickCapture: (event: MouseEvent) => {
      if (hasMoved.current && event.detail > 0) {
        event.preventDefault();
        event.stopPropagation();
      }
      hasMoved.current = false;
    },
    // The browser would drag the address of the link.
    onDragStart: (event: MouseEvent) => {
      event.preventDefault();
    },
  };
}
