import { readFileSync } from "node:fs";
import { join } from "node:path";

import { act, cleanup, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { format } from "prettier";
import { renderToStaticMarkup } from "react-dom/server";
import { createMemoryRouter, RouterProvider } from "react-router";
import { beforeEach, describe, expect, it } from "vitest";

import { ROUTES } from "../src/app/routes";
import { outlineAreas } from "../src/home/area-outline";
import { layoutMap } from "../src/home/map-layout";
import { listFrames } from "../src/home/story-play";
import { getStart, listStages } from "../src/home/story-place";
import { readPosition } from "../src/home/story-position";
import { MapDrawing } from "../src/home/StoryMap";
import type {
  ScenarioIndex,
  TopologyFile,
} from "../src/schema/built-content-1.gen";
import { type Generation, usePreferences } from "../src/ui/preferences";
import { findDisplayedState } from "../src/ui/ue-state";
import { makeEvidenceIndex, makePack } from "./evidence";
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

/** The place of the UE for an address such as `case=8` or `story=3`. */
function findPlace(topology: TopologyFile, index: ScenarioIndex, search = "") {
  return readPosition(
    new URLSearchParams(search),
    listStages(topology, index),
    index.story?.cases.map(({ no }) => no) ?? [],
    getStart(topology),
  ).place;
}

function layoutRealMap(
  topology: TopologyFile,
  index: ScenarioIndex,
  selectedCase: number,
) {
  return layoutMap({
    topology,
    place: findPlace(topology, index, `case=${String(selectedCase)}`),
    showsHiddenNodes: false,
    pickText: (text) => text.vi,
    registeredLabel: "Vùng đã đăng ký",
  });
}

/** One file that a browser opens by itself, as for the diagrams. */
async function drawMap(generation: Generation, selectedCase: number) {
  const index = await readRealIndex();
  const topology = getTopology(index, generation);
  const layout = layoutRealMap(topology, index, selectedCase);
  const { state } = findPlace(topology, index, `case=${String(selectedCase)}`);
  const displayed = findDisplayedState(state, index.states, generation);
  const map = renderToStaticMarkup(
    <MapDrawing
      layout={layout}
      name={generation}
      displayed={displayed}
      ueLabel={`UE · ${displayed?.label.vi ?? ""}`}
      selectedCase={selectedCase}
      playedStage={null}
      appears={false}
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
        const place = findPlace(topology, index, `case=${String(number)}`);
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

describe("Stages of the story", () => {
  it.each(["4g", "5g"] as const)(
    "given %s, then the UE goes through the 18 stages without a gap",
    async (generation) => {
      const index = await readRealIndex();
      const stages = listStages(getTopology(index, generation), index);

      expect(stages).toHaveLength(18);
      expect(stages.filter(({ isJoining }) => isJoining)).toHaveLength(7);
      // Table E2-3: how the map plays each case.
      const cases = stages.filter(({ isJoining }) => !isJoining);
      expect(cases.map((stage) => [stage.case, stage.motion])).toEqual([
        ...[1, 2, 3, 4, 5].map((number) => [number, "none"]),
        ...[6, 7, 8, 9, 10].map((number) => [number, "way"]),
        [11, "jump"],
      ]);
      expect(
        cases
          .filter(({ between }) => between.length > 0)
          .map((stage) => stage.case),
      ).toEqual([5, 9]);
    },
  );

  it("given case 9, then the UE goes, connects, and is idle again", async () => {
    const index = await readRealIndex();
    const topology = getTopology(index, "4g");
    const [stage] = listStages(topology, index).filter(
      (item) => item.case === 9,
    );
    const frames = stage ? listFrames(stage) : [];

    expect(
      frames.map(({ place }) => [
        place.at,
        place.state.ecm,
        place.connectedAt,
        place.areas.join(),
      ]),
    ).toEqual([
      ["enb4", "ECM-IDLE", null, "ta3"],
      ["enb3", "ECM-IDLE", null, "ta3"],
      ["enb3", "ECM-CONNECTED", "enb3", "ta3"],
      ["enb3", "ECM-IDLE", null, "ta1,ta2"],
      ["enb3", "ECM-IDLE", null, "ta1,ta2"],
    ]);
    // Figure E2-2: one to two seconds.
    expect(frames.at(-2)?.start).toBeLessThanOrEqual(2000);
  });

  it("given a handover, then the lines change after the way", async () => {
    const index = await readRealIndex();
    const [stage] = listStages(getTopology(index, "5g"), index).filter(
      (item) => item.case === 6,
    );

    expect(
      stage &&
        listFrames(stage).map(({ place }) => [place.at, place.connectedAt]),
    ).toEqual([
      ["gnb1", "gnb1"],
      ["gnb2", "gnb1"],
      ["gnb2", "gnb2"],
      ["gnb2", "gnb2"],
    ]);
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
  async function openHome(path: string, files: Record<string, object> = {}) {
    serveStaticRoot({ ...(await serveRealVariants()), ...files });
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
    expect(
      within(screen.getByRole("region", { name: /^Case 9/ })).getByRole(
        "link",
        { name: /5g\/9a/ },
      ),
    ).toBeVisible();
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

  function getPanel() {
    return screen.getByRole("region", { name: /^Case/ });
  }

  it("given each case, then the panels together have the 53 variants", async () => {
    let names: string[] = [];
    const opened: string[] = [];
    for (const generation of ["4g", "5g"]) {
      for (let number = 1; number <= 11; number += 1) {
        await openHome(`/h/${generation}?case=${String(number)}`);
        const rows = [
          ...getPanel().querySelectorAll(".case-variants > li"),
        ].map((row) => row.querySelector(".variant-key")?.textContent ?? "");
        names = [...names, ...rows];
        opened.push(
          ...within(getPanel())
            .getAllByRole("link")
            .map((link) => link.getAttribute("href") ?? ""),
        );
        cleanup();
      }
    }

    expect(new Set(names).size).toBe(53);
    expect(new Set(opened).size).toBe(23);
  });

  it("given case 3 of 5GS, then the story is first and RRC_INACTIVE is last", async () => {
    await openHome("/h/5g?case=3");

    const rows = [...getPanel().querySelectorAll(".case-variants > li")].map(
      (row) => row.textContent,
    );
    expect(rows).toHaveLength(3);
    expect(rows[0]).toMatch(/^5g\/3a.*Theo câu chuyện.*Chưa có trace/);
    expect(rows[1]).toMatch(/^5g\/3b.*Đang soạn$/);
    expect(rows[2]).toMatch(/^5g\/3c/);
    expect(
      within(getPanel()).getByRole("region", { name: "RRC_INACTIVE" }),
    ).toHaveTextContent("5g/3c");
  });

  it("given the story, when next and back are used, then the stages follow", async () => {
    const { router } = await openHome("/h/4g?case=4");
    const next = screen.getByRole("button", { name: "Tới" });
    const back = screen.getByRole("button", { name: "Lui" });

    await userEvent.click(next);
    expect(router.state.location.search).toBe("?case=4&story=5");
    expect(screen.getByRole("status")).toHaveTextContent(
      /Sau case 4:.*Connected/,
    );
    await userEvent.click(next);
    // A joining stage plays case 3 again, with its own words.
    expect(router.state.location.search).toBe("?case=3&story=6");
    expect(getPanel()).toHaveTextContent("UE A dùng xong dữ liệu.");
    expect(next).toHaveFocus();

    await userEvent.click(back);
    expect(router.state.location.search).toBe("?case=4&story=5");
    expect(screen.getByText("Đã kể 5 trên 18 chặng")).toBeVisible();
  });

  it("given the two ends of the story, then a button does nothing", async () => {
    const { router } = await openHome("/h/5g?case=11&story=18");
    const next = screen.getByRole("button", { name: "Tới" });
    expect(next).toHaveAttribute("aria-disabled", "true");
    await userEvent.click(next);
    expect(router.state.location.search).toBe("?case=11&story=18");
    // The story plays a variant of case 1 here too.
    expect(getPanel()).toHaveTextContent(/5g\/11a.*5g\/1b.*5g\/11b/);

    await act(() => router.navigate("/h/5g"));
    expect(screen.getByRole("button", { name: "Lui" })).toHaveAttribute(
      "aria-disabled",
      "true",
    );
  });

  it("given less motion, when the story goes on, then the end is there at once", async () => {
    const original = window.matchMedia.bind(window);
    window.matchMedia = (query) =>
      Object.assign(original(query), { matches: query.includes("reduce") });
    try {
      const { map } = await openHome("/h/4g?case=6");
      await userEvent.click(screen.getByRole("button", { name: "Tới" }));

      expect(map).not.toHaveAttribute("data-motion");
      const active = [...map.querySelectorAll("[data-active] title")];
      expect(active.map((title) => title.textContent)).toEqual([
        "S1-MME",
        "S1-U",
      ]);
      const table = within(getPanel()).getByRole("table");
      expect(table).toHaveTextContent(/eNB-1eNB-2/);
      expect(table).toHaveTextContent(/MME-1 \(S1-MME\)/);
    } finally {
      window.matchMedia = original;
    }
  });

  it("given the keyboard, then the arrows, Enter and Escape work", async () => {
    const { router, map } = await openHome("/h/5g?story=4");
    const hotspot = within(map).getByRole("link", { name: /^Case 11:/ });
    await userEvent.click(hotspot);
    const [first, second] = within(getPanel()).getAllByRole("link");
    expect(first).toHaveFocus();
    await userEvent.keyboard("{ArrowDown}");
    expect(second).toHaveFocus();
    await userEvent.keyboard("{ArrowDown}{ArrowUp}");
    expect(first).toHaveFocus();

    await userEvent.keyboard("{Escape}");
    expect(router.state.location.search).toBe("");
    expect(screen.queryByRole("region", { name: /^Case/ })).toBeNull();
    expect(hotspot).toHaveFocus();
  });

  it("given a pack that failed, then the row of its variant tells it", async () => {
    const PACK = "ep-3f9a0c11d2e7-1";
    const packs = [
      makePack(PACK, {
        counts: { BOUND: 4, BOUND_MULTI: 0, CIPHERED: 1, NO_PACKET: 1 },
      }),
      makePack("ep-3f9a0c11d2e7-2", { outcome: "failure::cause-22" }),
    ];
    await openHome("/h/4g?case=3", {
      "evidence/index.json": makeEvidenceIndex(PACK, packs),
    });

    expect(getPanel()).toHaveTextContent(
      "Có trace: 5 trên 6 bước có góiCó trace với kết cục: thất bại",
    );
  });
});
