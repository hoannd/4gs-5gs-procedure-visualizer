import { readFileSync } from "node:fs";
import { join } from "node:path";

import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { format } from "prettier";
import { renderToStaticMarkup } from "react-dom/server";
import { createMemoryRouter, RouterProvider } from "react-router";
import { beforeEach, describe, expect, it } from "vitest";

import { ROUTES } from "../src/app/routes";
import { outlineAreas } from "../src/home/area-outline";
import { layoutMap } from "../src/home/map-layout";
import { findUEPlace } from "../src/home/story-place";
import { MapDrawing } from "../src/home/StoryMap";
import type {
  ScenarioIndex,
  TopologyFile,
} from "../src/schema/built-content-1.gen";
import { type Generation, usePreferences } from "../src/ui/preferences";
import { findDisplayedState } from "../src/ui/ue-state";
import { readRealIndex, serveRealVariants } from "./real-content";
import { serveStaticRoot } from "./static-root";

const STYLE = ["ui/theme.css", "home/story-map.css"]
  .map((path) =>
    readFileSync(join(import.meta.dirname, "../src", path), "utf8"),
  )
  .join("\n");

function getTopology(index: ScenarioIndex, generation: Generation) {
  const found = index.topologies.find((item) => item.generation === generation);
  if (!found) {
    throw new Error(`the content has no map of ${generation}`);
  }
  return found;
}

function layoutRealMap(
  topology: TopologyFile,
  index: ScenarioIndex,
  selectedCase: number | null,
  showsHiddenNodes = false,
) {
  return layoutMap({
    topology,
    place: findUEPlace(topology, index, selectedCase),
    showsHiddenNodes,
    pickText: (text) => text.vi,
    registeredLabel: "Vùng đã đăng ký",
  });
}

/** One file that a browser opens by itself, as for the diagrams. */
async function drawMap(generation: Generation, selectedCase: number) {
  const index = await readRealIndex();
  const topology = getTopology(index, generation);
  const layout = layoutRealMap(topology, index, selectedCase);
  const { state } = findUEPlace(topology, index, selectedCase);
  const displayed = findDisplayedState(state, index.states, generation);
  const map = renderToStaticMarkup(
    <MapDrawing
      layout={layout}
      name={generation}
      displayed={displayed}
      ueLabel={`UE · ${displayed?.label.vi ?? ""}`}
      selectedCase={selectedCase}
      renderLink={(_hotspot, content) => content}
    />,
  );
  const image = map.replace(
    /^<svg ([^>]*)>/,
    (_match, attributes: string) =>
      `<svg xmlns="http://www.w3.org/2000/svg" ${attributes}>\n<style>${STYLE}</style>`,
  );
  return format(image, { parser: "html", printWidth: 100 });
}

/** After a wanted change: `npm test -- --update`, then look at the images. */
describe("Image of the map of Home", () => {
  it.each(["4g", "5g"] as const)(
    "given %s before case 8, then the image is the same",
    async (generation) => {
      await expect(await drawMap(generation, 8)).toMatchFileSnapshot(
        `expected/home-${generation}.svg`,
      );
    },
  );

  it("given the two generations, then nothing but the names moves", async () => {
    const index = await readRealIndex();
    const [first, second] = (["4g", "5g"] as const).map((generation) => {
      const map = layoutRealMap(getTopology(index, generation), index, 6);
      return {
        areas: map.areas,
        ue: map.ue,
        hotspots: map.hotspots.map(({ badge, way }) => ({ badge, way })),
        stations: map.nodes
          .filter(({ label }) => label.includes("NB-"))
          .map(({ box }) => box),
      };
    });

    expect(first?.stations).toHaveLength(5);
    expect(second).toEqual(first);
  });
});

describe("Place of the UE in the story", () => {
  it.each(["4g", "5g"] as const)(
    "given %s, then each case starts where the journey says",
    async (generation) => {
      const index = await readRealIndex();
      const topology = getTopology(index, generation);
      const places = topology.hotspots.map(({ case: number }) => {
        const place = findUEPlace(topology, index, number);
        const displayed = findDisplayedState(
          place.state,
          index.states,
          generation,
        );
        const station = place.at.replace(/^[eg]nb/, "station ");
        return [number, station, displayed?.label.vi, place.areas.join()];
      });

      // Tables D2-2 and D2-7 of SAD-PSIM-001.
      expect(places).toEqual([
        [1, "station 1", "Off", ""],
        [2, "station 1", "Connected", "ta1,ta2"],
        [3, "station 1", "Connected", "ta1,ta2"],
        [4, "station 1", "Idle", "ta1,ta2"],
        [5, "station 1", "Idle", "ta1,ta2"],
        [6, "station 1", "Connected", "ta1,ta2"],
        [7, "station 2", "Idle", "ta1,ta2"],
        [8, "station 3", "Connected", "ta1,ta2"],
        [9, "station 4", "Idle", "ta3"],
        [10, "station 3", "Connected", "ta1,ta2"],
        [11, "edge-city1", "Off", ""],
      ]);
    },
  );

  it("given a connected UE, then only the lines of its station are active", async () => {
    const index = await readRealIndex();
    const topology = getTopology(index, "4g");
    const listActive = (selectedCase: number) =>
      layoutRealMap(topology, index, selectedCase)
        .lines.filter(({ isActive }) => isActive)
        .map(({ key }) => key);

    expect(listActive(8)).toEqual(["enb3-mme1-S1-MME", "enb3-sgw1-S1-U"]);
    expect(listActive(9)).toEqual([]);
  });
});

describe("Outline of areas", () => {
  it("given two neighbors, then they have one ring", () => {
    expect(
      outlineAreas([
        [1, 16, 15, 31],
        [16, 16, 29, 23],
      ]),
    ).toEqual([
      [
        [0.5, 15.5],
        [29.5, 15.5],
        [29.5, 23.5],
        [15.5, 23.5],
        [15.5, 31.5],
        [0.5, 31.5],
      ],
    ]);
  });

  it("given two areas that are apart, then each has its ring", () => {
    expect(
      outlineAreas([
        [1, 1, 3, 3],
        [8, 1, 9, 3],
      ]).map((ring) => ring.length),
    ).toEqual([4, 4]);
  });
});

describe("Page Home", () => {
  async function openHome(path: string) {
    serveStaticRoot(await serveRealVariants());
    const router = createMemoryRouter(ROUTES, { initialEntries: [path] });
    render(<RouterProvider router={router} />);
    const map = await screen.findByRole("group", { name: /^Bản đồ/ });
    return { router, map };
  }

  beforeEach(() => {
    usePreferences.setState(usePreferences.getInitialState(), true);
  });

  it("given a case, when the generation changes, then the case stays", async () => {
    const { router, map } = await openHome("/h/4g");
    expect(within(map).getAllByRole("link")).toHaveLength(11);
    await userEvent.click(
      within(map).getByRole("link", { name: "Case 9: Đổi cell, có TAU" }),
    );
    expect(router.state.location.search).toBe("?case=9");
    expect(screen.getByRole("status")).toHaveTextContent(
      /Trước case 9:.*eNB-4.*Idle.*Vùng đã đăng ký: TA3/,
    );

    await userEvent.click(screen.getByRole("link", { name: "5GS" }));

    expect(router.state.location.pathname).toBe("/h/5g");
    expect(router.state.location.search).toBe("?case=9");
    expect(
      screen.getByRole("link", { name: "Case 9: Đổi cell, có Reg." }),
    ).toHaveAttribute("aria-current", "true");
    expect(screen.getByRole("status")).toHaveTextContent(
      /gNB-4.*RM-REGISTERED/,
    );
    const [chosen] = screen
      .getAllByRole("listitem")
      .filter((item) => item.hasAttribute("aria-current"));
    expect(chosen).toHaveTextContent("5g/9a");
  });

  it("given a case that does not exist, then the story is at its start", async () => {
    await openHome("/h/4g?case=99");

    expect(screen.getByRole("status")).toHaveTextContent(
      /Trước case 1:.*eNB-1.*Off/,
    );
  });

  it("given 5GS, when NRF is asked for, then the map has it", async () => {
    const { map } = await openHome("/h/5g");
    expect(within(map).queryByText("NRF")).toBeNull();

    await userEvent.click(screen.getByRole("checkbox", { name: "Hiện NRF" }));

    expect(within(map).getByText("NRF")).toBeVisible();
  });

  it("given 4G, then the legend has no state of 5GS", async () => {
    await openHome("/h/4g");

    const legend = screen.getByRole("list", { name: "Chú giải" });
    expect(legend).toHaveTextContent("Idle");
    expect(legend).not.toHaveTextContent("Inactive");
    expect(within(legend).queryByRole("checkbox")).toBeNull();
  });
});
