// SPDX-License-Identifier: MPL-2.0
// Screenshots of the persistence canvas's edits (SVA-P2), for the maintainer to read, taken at twice the pixel density. They are taken only where CANVAS_SCREENSHOTS names a directory, which is
// never one of the repository's, so an ordinary run of the journeys skips them.
//
//     CANVAS_SCREENSHOTS=/some/directory yarn playwright test e2e/canvasScreenshots.spec.ts

import { readFileSync } from "node:fs";
import { join } from "node:path";
import { expect, test, type Locator, type Page } from "@playwright/test";
import { FIXTURE as CANVAS_FIXTURE, type Recorded as CanvasEdits } from "./canvasEdits";
import { FakeService } from "./fake-service";

const directory = process.env.CANVAS_SCREENSHOTS;
test.skip(!directory, "CANVAS_SCREENSHOTS names no directory");
test.use({ deviceScaleFactor: 2, viewport: { width: 1600, height: 1000 } });

const shot = (page: Page, name: string) => page.screenshot({ path: join(directory!, `${name}.png`) });
const landingNode = (canvas: Locator, kind: string) => canvas.locator(`.landing-node.${kind}`);

async function open(page: Page, fake: FakeService, seed?: string): Promise<Locator> {
  await fake.install(page);
  await page.goto("/");
  await page.getByRole("button", { name: "New workspace" }).first().click();
  await page.getByRole("button", { name: /^Facility agreement/ }).click();
  await page.getByRole("button", { name: "Create workspace" }).click();
  await expect(page.getByRole("heading", { name: "Overview" })).toBeVisible();
  const ws = [...fake.workspaces.keys()][0];
  if (seed) {
    fake.saveElsewhere(ws, "persistence", seed);
    await page.reload();
  }
  await page.goto(`/#/w/${ws}/persistence`);
  await page.getByRole("group", { name: "Detail pane" }).getByRole("button", { name: "Canvas" }).click();
  const canvas = page.getByRole("region", { name: "Persistence canvas" });
  await canvas.getByRole("button", { name: "Compile", exact: true }).click();
  await expect(canvas.getByRole("group", { name: "Lens" })).toBeVisible();
  return canvas;
}

test("a place's menu, a pending value, and the canvas after compiling", async ({ page }) => {
  const fake = new FakeService();
  const canvas = await open(page, fake);
  await canvas.getByRole("combobox", { name: "Target" }).selectOption({ label: "Facility" });
  await expect(landingNode(canvas, "place")).toHaveCount(7);
  await landingNode(canvas, "place").filter({ hasText: "{newRev}/add" }).click();
  await canvas.getByRole("button", { name: "Menu of Patch log, the triples added" }).click();
  const menu = page.getByRole("dialog", { name: "Menu of Patch log, the triples added" });
  await shot(page, "1-a-places-menu");
  await menu.getByRole("group", { name: "Receipt model" }).getByRole("button", { name: "No receipt" }).click();
  await menu.getByRole("button", { name: "Close" }).click();
  await expect(canvas.locator("[data-pending]")).toHaveCount(1);
  await shot(page, "2-a-pending-value");
  await canvas.getByRole("button", { name: "Compile", exact: true }).click();
  await expect(landingNode(canvas, "place")).toHaveCount(4);
  await shot(page, "5-the-canvas-after-compiling");
});

test("the shared profile's choice", async ({ page }) => {
  const fake = new FakeService();
  const shared = (JSON.parse(readFileSync(join(import.meta.dirname, CANVAS_FIXTURE), "utf-8")) as CanvasEdits).bases.find((b) => b.id === "shared")!;
  const canvas = await open(page, fake, shared.persistence);
  await canvas.getByRole("combobox", { name: "Target" }).selectOption({ label: "Branch" });
  await canvas.getByRole("button", { name: "Menu of Receipt of each write" }).click();
  const menu = page.getByRole("dialog", { name: "Menu of Receipt of each write" });
  await menu.getByRole("group", { name: "Receipt model" }).getByRole("button", { name: "Patch log" }).click();
  await expect(menu.getByRole("group", { name: "This profile is shared" })).toBeVisible();
  await shot(page, "3-the-shared-profile-choice");
});

test("adding a key claim", async ({ page }) => {
  const fake = new FakeService();
  const canvas = await open(page, fake);
  await canvas.getByRole("combobox", { name: "Target" }).selectOption({ label: "Borrower" });
  await canvas.getByRole("button", { name: "Add a key claim to Borrower" }).click();
  const dialog = page.getByRole("dialog", { name: "Add a key claim to Borrower" });
  await dialog.getByPlaceholder("Pick the properties whose values make the key").fill("legal");
  await dialog.getByRole("option", { name: /legal name/i }).click();
  await dialog.getByPlaceholder("Optional, the property that scopes uniqueness").fill("borrower region");
  await dialog.getByRole("option", { name: /borrower region/i }).click();
  await shot(page, "4-adding-a-key-claim");
});
