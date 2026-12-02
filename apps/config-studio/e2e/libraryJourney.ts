// SPDX-License-Identifier: MPL-2.0
// The template library journey of mapping mode (SVA-M2d) as the browser performs it: each step of e2e/libraries.ts typed into the interface. Shared by the Playwright journeys and by
// the screenshots, so that both go the way an author goes. The names the steps look for are the interface's own.

import { expect, type Locator, type Page } from "@playwright/test";
import type { FakeService } from "./fake-service";
import { ACTS, LABELS, START, type Act } from "./libraries";

const SKOS = "http://www.w3.org/2004/02/skos/core#";
const MORK = "http://www.nebularis.org/ontologies/Mork#";

/** A workspace made from START as Your own Turtle, open on mapping mode. Returns its id. */
export async function libraryWorkspace(page: Page, fake: FakeService, turtle = START): Promise<string> {
  await fake.install(page);
  await page.goto("/");
  await page.getByRole("button", { name: "New workspace" }).first().click();
  await page.getByRole("button", { name: /^Your own Turtle/ }).click();
  await page.locator("#ws-name").fill("Staff");
  await page.locator('input[type="file"]').setInputFiles({ name: "staff.ttl", mimeType: "text/turtle", buffer: Buffer.from(turtle) });
  await page.getByRole("button", { name: "Create workspace" }).click();
  await expect(page.getByRole("heading", { name: "Overview" })).toBeVisible();
  const ws = [...fake.workspaces.keys()][0];
  await page.goto(`/#/w/${ws}/mapping`);
  await expect(page.getByRole("navigation", { name: "Mapping schemes" })).toBeVisible();
  return ws;
}

export const schemeList = (page: Page) => page.getByRole("navigation", { name: "Mapping schemes" });
export const group = (page: Page, title: string) => schemeList(page).getByRole("region", { name: title });

/** A mapping's row of the tree, by the label it is drawn with. A slot is not one. */
export const row = (page: Page, label: string): Locator =>
  page.locator('g[role="treeitem"]:not([aria-label^="Slot "])').filter({ has: page.locator(":scope > text:first-of-type", { hasText: new RegExp(`^${label}$`) }) });

/** Opens a mapping of the tree in its card and editor. */
export async function openMapping(page: Page, label: string): Promise<void> {
  await row(page, label).click({ position: { x: 30, y: 13 } });
  await expect(page.getByRole("region", { name: `Mapping ${label}`, exact: true })).toBeVisible();
}

/** Opens a scheme or a library of the list by its label. */
export async function openScheme(page: Page, label: string): Promise<void> {
  await schemeList(page).getByRole("button", { name: new RegExp(`^${label}`) }).click();
  await expect(page.getByRole("tree", { name: `Mappings of ${label}` })).toBeVisible();
}

/** Types one step of the author. */
export async function perform(page: Page, act: Act): Promise<void> {
  switch (act.kind) {
    case "library":
      page.once("dialog", (d) => void d.accept(act.name));
      await page.getByRole("button", { name: "New template library" }).click();
      await expect(page.getByRole("region", { name: `Template library ${act.name}`, exact: true })).toBeVisible();
      return;
    case "prefix": {
      const prefixes = page.getByRole("region", { name: "Prefixes", exact: true });
      await prefixes.getByLabel("New prefix", { exact: true }).fill(act.prefix);
      await prefixes.getByLabel("New prefix namespace").fill(act.namespace);
      await prefixes.getByRole("button", { name: "Declare the prefix" }).click();
      await expect(prefixes.getByRole("list", { name: "Declared prefixes" })).toContainText(`${act.prefix}:`);
      return;
    }
    case "template":
      page.once("dialog", (d) => void d.accept(act.name));
      await page.getByRole("button", { name: "Add a template" }).click();
      await expect(page.getByRole("region", { name: `Mapping ${act.name}`, exact: true })).toBeVisible();
      return;
    case "child":
      await openMapping(page, LABELS[act.parent]);
      page.once("dialog", (d) => void d.accept(act.name));
      await page.getByRole("region", { name: `Mapping ${LABELS[act.parent]}`, exact: true }).getByRole("button", { name: "Child data mapping" }).click();
      await expect(page.getByRole("region", { name: `Mapping ${act.name}`, exact: true })).toBeVisible();
      return;
    case "field": {
      await openMapping(page, LABELS[act.node]);
      const name = act.property.slice(act.property.lastIndexOf("#") + 1);
      const value = act.values[0];
      if (act.property === `${MORK}exactTBoxMatch` || act.property === `${MORK}exactRBoxMatch`) {
        const picker = page.getByRole("region", { name: "Writes", exact: true }).getByPlaceholder(name === "exactTBoxMatch" ? "Pick a class it writes" : "Pick a property it writes").first();
        await picker.fill(value);
        await picker.press("Enter");
        await expect(page.getByRole("region", { name: "Writes", exact: true }).locator(`.chip[title="${value}"]`)).toBeVisible();
      } else if (act.property === `${SKOS}example`) {
        const examples = page.getByRole("region", { name: "About the template", exact: true }).getByPlaceholder("Add example");
        await examples.fill(value);
        await examples.press("Enter");
        await expect(page.getByRole("region", { name: "About the template", exact: true })).toContainText(value);
      } else {
        const label = act.property === `${SKOS}definition` ? "Definition" : act.property === `${SKOS}scopeNote` ? "When to use it" : "Preferred label";
        const field = page.getByRole("region", { name: "About the template", exact: true }).getByRole("textbox", { name: label, exact: true });
        await field.fill(value);
        await field.press("Enter");
        await expect(field).toHaveValue(value);
      }
      return;
    }
    case "use": {
      await openScheme(page, "People");
      await openMapping(page, LABELS[act.mapping]);
      await page.getByRole("button", { name: "Use a template" }).click();
      const dialog = page.getByRole("dialog");
      await dialog.getByRole("button", { name: new RegExp(`^${LABELS[act.template]}\\b`) }).click();
      await expect(dialog).toBeHidden();
      await expect(page.getByRole("region", { name: `Mapping ${LABELS[act.mapping]}`, exact: true })).toContainText(`Uses ${LABELS[act.template]}`);
      return;
    }
    case "path": {
      page.once("dialog", (d) => void d.accept(act.path));
      await page.getByRole("button", { name: `Give a path for ${LABELS[act.slot]}` }).click();
      await expect(page.getByRole("treeitem", { name: `Slot ${LABELS[act.slot]}` })).toContainText("Given by");
      return;
    }
    case "record":
      return;
  }
}

/** The steps after the record `after` and up to and including the record `until`, or from the first to the last where none is named. */
export async function journey(page: Page, { after, until }: { after?: string; until?: string } = {}): Promise<void> {
  const from = after === undefined ? 0 : ACTS.findIndex((a) => a.kind === "record" && a.id === after) + 1;
  const to = until === undefined ? ACTS.length : ACTS.findIndex((a) => a.kind === "record" && a.id === until) + 1;
  for (const act of ACTS.slice(from, to)) await perform(page, act);
}
