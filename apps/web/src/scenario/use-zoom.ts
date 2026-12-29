import {
  type KeyboardEvent,
  type RefObject,
  useEffect,
  useEffectEvent,
  useLayoutEffect,
  useRef,
  useState,
} from "react";

import { hasModifier } from "./step-focus";

/** A fixed scale, or a scale that follows the size of the box. */
export type Zoom = number | "width" | "screen";

const LEAST_SCALE = 0.1;
const MOST_SCALE = 4;
const SCALE_PER_KEY = 1.25;
/** One notch of a wheel is a large value, one move of a touchpad is small. */
const MOST_WHEEL_DELTA = 20;
const SCALE_PER_WHEEL_DELTA = 0.01;

interface Size {
  width: number;
  height: number;
}

/** The scale of a drawing with this size, in a box with that size. */
export function computeScale(
  zoom: Zoom,
  drawing: Size,
  box: Size | null,
): number {
  if (typeof zoom === "number") {
    return clampScale(zoom);
  }
  if (!box) {
    return 1;
  }
  const scale = box.width / drawing.width;
  return clampScale(
    zoom === "width" ? scale : Math.min(scale, box.height / drawing.height),
  );
}

function clampScale(scale: number): number {
  return Math.min(Math.max(scale, LEAST_SCALE), MOST_SCALE);
}

/** A point of the drawing that stays at one point of the box. */
interface Anchor {
  x: number;
  y: number;
  drawingX: number;
  drawingY: number;
  /** Where the box was scrolled to, after the last zoom at this point. */
  left: number;
  top: number;
}

/**
 * Zoom a drawing inside its scroll box (E.3.6). Only the scale changes; the
 * layout does not run again.
 */
export function useZoom(
  frame: RefObject<HTMLElement | null>,
  drawing: Size,
  zoom: Zoom,
  onZoomChange: (zoom: Zoom) => void,
) {
  const [box, setBox] = useState<Size | null>(null);
  const scale = computeScale(zoom, drawing, box);
  // Some events can come before the next drawing. Each adds to the last one.
  const wantedScale = useRef(scale);
  const anchor = useRef<Anchor | null>(null);
  const isZooming = useRef(false);

  useEffect(() => {
    const element = frame.current;
    if (!element) {
      return;
    }
    const observer = new ResizeObserver(() => {
      const { clientWidth: width, clientHeight: height } = element;
      setBox((current) =>
        current?.width === width && current.height === height
          ? current
          : { width, height },
      );
    });
    observer.observe(element);
    return () => {
      observer.disconnect();
    };
  }, [frame]);

  useLayoutEffect(() => {
    const element = frame.current;
    const point = anchor.current;
    if (element && point && isZooming.current) {
      element.scrollTo({
        left: point.drawingX * scale - point.x,
        top: point.drawingY * scale - point.y,
        behavior: "instant",
      });
      point.left = element.scrollLeft;
      point.top = element.scrollTop;
    } else {
      anchor.current = null;
    }
    isZooming.current = false;
    wantedScale.current = scale;
  }, [frame, scale]);

  const multiply = (
    element: HTMLElement,
    factor: number,
    x: number,
    y: number,
  ) => {
    const next = clampScale(wantedScale.current * factor);
    if (next !== wantedScale.current) {
      const { scrollLeft: left, scrollTop: top } = element;
      const last = anchor.current;
      // A small drawing cannot scroll, so its point leaves the pointer. The
      // next zoom at the same place brings that first point back.
      const isSamePlace =
        last?.x === x && last.y === y && last.left === left && last.top === top;
      if (!isSamePlace) {
        anchor.current = {
          x,
          y,
          drawingX: (left + x) / scale,
          drawingY: (top + y) / scale,
          left,
          top,
        };
      }
      isZooming.current = true;
      wantedScale.current = next;
      onZoomChange(next);
    }
  };

  const handleWheel = useEffectEvent((event: WheelEvent) => {
    const element = frame.current;
    // Without the key, the wheel scrolls. A browser reports the pinch of a
    // touchpad as a wheel with Ctrl.
    if (!element || !(event.ctrlKey || event.metaKey)) {
      return;
    }
    event.preventDefault();
    const delta =
      event.deltaMode === WheelEvent.DOM_DELTA_PIXEL
        ? event.deltaY
        : Math.sign(event.deltaY) * MOST_WHEEL_DELTA;
    const limited = Math.min(
      Math.max(delta, -MOST_WHEEL_DELTA),
      MOST_WHEEL_DELTA,
    );
    const place = element.getBoundingClientRect();
    multiply(
      element,
      Math.exp(-limited * SCALE_PER_WHEEL_DELTA),
      event.clientX - place.left - element.clientLeft,
      event.clientY - place.top - element.clientTop,
    );
  });
  useEffect(() => {
    // React listens to the wheel in a passive way, which cannot stop the
    // zoom of the whole page.
    const element = frame.current;
    const listener = (event: WheelEvent) => {
      handleWheel(event);
    };
    element?.addEventListener("wheel", listener, { passive: false });
    return () => {
      element?.removeEventListener("wheel", listener);
    };
  }, [frame]);

  const handleKey = (event: KeyboardEvent<HTMLElement>) => {
    if (hasModifier(event)) {
      return;
    }
    const { currentTarget: element, key } = event;
    if (key === "0") {
      onZoomChange("width");
    } else if (key === "+" || key === "=" || key === "-") {
      multiply(
        element,
        key === "-" ? 1 / SCALE_PER_KEY : SCALE_PER_KEY,
        element.clientWidth / 2,
        element.clientHeight / 2,
      );
    } else {
      return;
    }
    event.preventDefault();
  };
  return { scale, boxWidth: box?.width ?? null, handleKey };
}
