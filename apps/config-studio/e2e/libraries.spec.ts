// SPDX-License-Identifier: MPL-2.0
// Template libraries in mapping mode (SVA-M2d), against the fake service in fake-service.ts. The compilations and validations the journey reaches are what the worker gave for them,
// which fixtures/libraries.json holds (see libraries.ts).

import { readFileSync } from "node:fs";
import { join } from "node:path";
import { expect, test } from "@playwright/test";
import { Graph } from "@lattice/authoring-domain";
import { FakeService } from "./fake-service";
import { EMAIL, NAME, PERSON, ROOT, SCHEME, STAFF, TEXT } from "./libraries";
import { group, journey, libraryWorkspace, openMapping, openScheme, row, schemeList } from "./libraryJourney";

const slot = (page: import("@playwright/test").Page, label: string) => page.getByRole("treeitem", { name: `Slot ${label}` });

test("a library is built, a template annotated, and another scheme uses it, gives one slot a path, leaves one empty, and the compile says which", async ({ page }) => {
  const fake = new FakeService();
  await libraryWorkspace(page, fake);

  // The list has the two groups, the scheme in one and no library in the other.
  await expect(schemeList(page).getByRole("heading")).toHaveText(["Schemes", "Template libraries"]);
  await expect(group(page, "Schemes").getByRole("button")).toHaveCount(1);
  await expect(group(page, "Template libraries")).toContainText("No template library yet.");

  // A library is made in the mapping part, with a prefix, a template and two children that state no path, annotated as the form annotates.
  await journey(page, { until: "library" });
  const libraries = group(page, "Template libraries");
  await expect(libraries.getByRole("button")).toHaveCount(1);
  await expect(libraries.getByRole("button", { name: /^Profile templates/ })).toContainText("3 templates");
  await expect(libraries.getByRole("button", { name: /^Profile templates/ })).toHaveAttribute("aria-current", "true");
  // A library is never counted as a scheme.
  await expect(group(page, "Schemes").getByRole("button")).toHaveCount(1);
  await expect(group(page, "Schemes")).not.toContainText("Profile templates");
  // Its children that state no path are slots in the tree, and the template is not.
  const tree = page.getByRole("tree", { name: "Mappings of Profile templates" });
  await expect(tree.getByRole("treeitem")).toHaveCount(3);
  await expect(row(page, "Name")).toContainText("A slot. Each instantiation gives its path.");
  await expect(row(page, "Email")).toContainText("A slot. Each instantiation gives its path.");
  await expect(row(page, "Person")).not.toContainText("A slot");

  // The annotations are fields of the template's form, as written. The compile warns of the child with no definition, beside the field it concerns.
  await openMapping(page, "Person");
  const about = page.getByRole("region", { name: "About the template", exact: true });
  await expect(about.getByRole("textbox", { name: "Definition", exact: true })).toHaveValue(TEXT.definition);
  await expect(about.getByRole("textbox", { name: "When to use it" })).toHaveValue(TEXT.scopeNote);
  await expect(about).toContainText(TEXT.example);
  await expect(about.locator(".field-error")).toHaveCount(0);
  await openMapping(page, "Email");
  await expect(page.getByRole("region", { name: "About the template", exact: true }).locator(".field").filter({ hasText: "Definition" }).locator(".field-error"))
    .toContainText(`A template of a library states a skos:definition. ${EMAIL.iri} states none.`, { timeout: 15_000 });
  await expect(page.getByRole("region", { name: "About the template", exact: true }).locator(".field").filter({ hasText: "Preferred label" }).locator(".field-error")).toHaveCount(0);
  // The library's own form holds its prefix.
  await openScheme(page, "Profile templates");
  await expect(page.getByRole("region", { name: "Template library Profile templates", exact: true }).getByRole("list", { name: "Declared prefixes" })).toContainText("tgt:");

  // From the other scheme, a mapping uses the template, which is one edit that names the library on the scheme too.
  await journey(page, { after: "library", until: "used" });
  await expect(page.getByRole("region", { name: "Mapping Person record", exact: true })).toContainText("Uses Person");
  await expect(page.getByRole("region", { name: "Mapping Person record", exact: true })).toContainText("0 of 2 slots given");
  await expect(row(page, "Person record")).toContainText("uses staff:Person");
  // Its slots are drawn under it, empty, each with the compile's warning.
  await expect(slot(page, "Name")).toContainText(`it gives nothing for <${NAME.iri}> of its template <${PERSON.iri}>`, { timeout: 15_000 });
  await expect(slot(page, "Email")).toContainText(`it gives nothing for <${EMAIL.iri}>`);
  await expect(page.getByRole("button", { name: "Give a path for Name" })).toBeVisible();

  // One slot is given a path, which is one edit, and the other is left empty.
  await journey(page, { after: "used", until: "given" });
  await expect(slot(page, "Name")).toContainText("Given by Name, by binding");
  await expect(page.getByRole("button", { name: "Give a path for Name" })).toHaveCount(0);
  await expect(slot(page, "Email")).toContainText(`it gives nothing for <${EMAIL.iri}>`, { timeout: 15_000 });
  await expect(slot(page, "Name")).not.toContainText("it gives nothing");
  // The child that gives it is opened in its card.
  await expect(page.getByRole("region", { name: "Mapping Name", exact: true })).toBeVisible();
  // The path is a child of the instantiation that binds the slot, and nothing is written that counts by position or by index.
  await page.keyboard.press("ControlOrMeta+s");
  await expect(page.getByRole("button", { name: "Saved" })).toBeDisabled();
  const saved = fake.saves.filter((s) => s.name === "mapping").pop()!.body;
  expect(saved).toContain(`mork:readsLibrary staff:ProfileTemplates`);
  expect(saved.match(/mork:readsLibrary/g)).toHaveLength(1);
  expect(saved).toContain("mork:templateBinding staff:Name");
  expect(saved).toContain('mork:dataRef "src:name"');
  expect(saved).not.toMatch(/mappingIndex|memberList/);

  // One undo takes the path away, and redo gives it back.
  await page.getByRole("button", { name: "Undo" }).click();
  await expect(slot(page, "Name")).not.toContainText("Given by");
  await expect(page.getByRole("button", { name: "Give a path for Name" })).toBeVisible();
  await page.getByRole("button", { name: "Redo" }).click();
  await expect(slot(page, "Name")).toContainText("Given by Name, by binding");

  // The compile says nothing of the slot that was given a path and warns of the one left empty.
  await page.getByRole("button", { name: "Compile", exact: true }).click();
  await expect(page.getByLabel("Job state")).toContainText("Succeeded");
  const compiled = fake.submitted.filter((s) => s.kind === "compile" && s.target === "mapping").pop()!;
  expect(compiled.body).toContain("mork:templateBinding staff:Name");
  const unbound = page.locator("main .issue").filter({ hasText: "TemplateChildNotBound" });
  await expect(unbound).toHaveCount(1);
  await expect(unbound).toContainText(`<${EMAIL.iri}>`);
  await expect(unbound).toContainText(ROOT);
  await expect(page.locator("main .issue").filter({ hasText: `<${NAME.iri}>` })).toHaveCount(0);
  await expect(page.getByRole("listbox", { name: "Artefacts" })).toContainText("people.rq");
  expect(SCHEME).toContain(STAFF);
});

test("a template of the canvas is a slot where its child states no path, and the slots of an instantiation are drawn and given a path there", async ({ page }) => {
  const fake = new FakeService();
  await libraryWorkspace(page, fake);
  await journey(page, { until: "used" });
  await page.getByRole("group", { name: "Drawing" }).getByRole("button", { name: "Canvas" }).click();
  const slots = page.locator(".react-flow__node-slot");
  await expect(slots).toHaveCount(2);
  await expect(slots.filter({ hasText: "Name" })).toContainText("A slot, its path given by each instantiation.");
  await expect(slots.filter({ hasText: "Email" })).toContainText(`it gives nothing for <${EMAIL.iri}>`, { timeout: 15_000 });
  // A slot is given a path from its node, and the node then says who gave it.
  page.once("dialog", (d) => void d.accept("src:name"));
  await slots.filter({ hasText: "Name" }).getByRole("button", { name: "Give a path for Name" }).click();
  await expect(slots.filter({ hasText: "Name" })).toContainText("Given by Name, by binding");
  await expect(slots.filter({ hasText: "Name" }).getByRole("button")).toHaveCount(0);
  // The library's canvas draws the children that state no path as slots too.
  await schemeList(page).getByRole("button", { name: /^Profile templates/ }).click();
  await expect(page.locator(".react-flow__node-mapping").filter({ hasText: "Email" })).toContainText("A slot. Each instantiation gives its path.");
  await expect(page.locator(".react-flow__node-slot")).toHaveCount(0);
});

test("a dependency's library is listed read only with the version the workspace follows, opens on the same tree, and is used from a scheme", async ({ page }) => {
  const fake = new FakeService();
  const LINEAGE = "https://example.org/lineage/profiles";
  const VERSION = `${LINEAGE}/rev/1-3fa9c2b1`;
  const library = readFileSync(join(import.meta.dirname, "../../../ontology/mork/examples/Library/profile-library.ttl"), "utf-8");
  fake.lineages.set(LINEAGE, VERSION);
  // A published version's root is its version IRI, and a library's templates name it as their scheme.
  fake.published.set(VERSION, Graph.parse(library).edit((e) => e.rename("http://example.org/profiles#Profiles", VERSION)).toTurtle());
  const ws = await libraryWorkspace(page, fake);
  fake.workspaces.get(ws)!.dependsOn = [LINEAGE];
  await page.reload();

  // The list holds the dependency's library, read only, with the version it follows. The part holds no library.
  const row1 = group(page, "Template libraries").getByRole("button", { name: /^Profile templates/ });
  await expect(row1).toContainText("Read only · follows, now 1-3fa9c2b1", { timeout: 15_000 });
  await expect(row1).toContainText("3 templates");
  await expect(group(page, "Schemes").getByRole("button")).toHaveCount(1);
  await row1.click();
  await expect(page.getByText("Read only, held by a dependency. Follows the lineage, now at 1-3fa9c2b1.")).toBeVisible();
  await expect(page.getByRole("button", { name: "Add a template" })).toHaveCount(0);
  await expect(page.getByRole("tree", { name: "Mappings of Profile templates" }).getByRole("treeitem")).toHaveCount(3);
  await expect(row(page, "Name")).toContainText("A slot. Each instantiation gives its path.");
  // A template of it is read only: what it says of itself, and no form.
  await openMapping2(page, "Person");
  await expect(page.getByRole("region", { name: "Template Person", exact: true })).toContainText("Makes a node for each person a source holds");
  await expect(page.getByRole("region", { name: "Template Person", exact: true })).toContainText("Read only");
  await expect(page.getByRole("button", { name: "Use a template" })).toHaveCount(0);
  await expect(page.getByRole("region", { name: "About the template" })).toHaveCount(0);

  // A scheme uses a template of it, which names the lineage the workspace follows, and its slots are drawn under the mapping.
  await openScheme(page, "People");
  await openMapping(page, "Person record");
  await page.getByRole("button", { name: "Use a template" }).click();
  const dialog = page.getByRole("dialog");
  await expect(dialog.getByRole("heading", { name: /Profile templates/ })).toContainText("Dependency, read only");
  await expect(dialog.getByRole("list", { name: "Templates" }).getByRole("button")).toHaveCount(3);
  await dialog.getByRole("button", { name: /^Person\b/ }).click();
  // The fake service validates nothing of this workspace, so a slot says what an empty one says before the compile has.
  await expect(slot(page, "Name")).toContainText("Left empty. The compile warns that nothing is written for it.");
  await expect(slot(page, "Email")).toContainText("Left empty.");
  await page.keyboard.press("ControlOrMeta+s");
  await expect(page.getByRole("button", { name: "Saved" })).toBeDisabled();
  const saved = fake.saves.filter((s) => s.name === "mapping").pop()!.body;
  expect(saved).toContain(`mork:readsLibrary <${LINEAGE}>`);
  expect(saved.match(/mork:readsLibrary/g)).toHaveLength(1);
  expect(saved).toContain("mork:templateMapping <http://example.org/profiles#PersonTemplate>");
});

/** A mapping of a library a dependency holds, which opens in a card that is read only. */
async function openMapping2(page: import("@playwright/test").Page, label: string): Promise<void> {
  await row(page, label).click({ position: { x: 30, y: 13 } });
  await expect(page.getByRole("region", { name: `Template ${label}`, exact: true })).toBeVisible();
}
