// SPDX-License-Identifier: MPL-2.0
// The studio against the real service, worker, Fuseki and RabbitMQ: a workspace from a sample,
// a refusal the compiler finds while the author edits, a compilation's SPARQL, and the import dialog holding an ontology. `mise run test:config-studio-browser`
// runs it against a stack the harness starts. With your own stack up, `yarn workspace @lattice/config-studio run test:stack`.

import { expect, test } from "@playwright/test";
import { connect, type MqttClient } from "mqtt";

const PROFILE = "https://example.org/lending#LoanApplicationStrongProfile";

test("an author edits, sees the compiler's refusal, fixes it and compiles", async ({ page }) => {
  // A job's completion reaches the page as an event over the broker's MQTT, one connection for the tab, opened with the first job
  // (PM3, PM-Q20 (d)). A frame is a binary MQTT packet, and an event's JSON is the end of a PUBLISH.
  const events: string[] = [];
  const sockets: string[] = [];
  page.on("websocket", (socket) => {
    sockets.push(socket.url());
    socket.on("framereceived", (frame) => {
      const text = Buffer.from(frame.payload as Buffer).toString("utf8");
      const at = text.search(/\{\s*"specversion"/);
      if (at >= 0) events.push(text.slice(at));
    });
  });
  await page.goto("/");
  await page.getByRole("button", { name: "New workspace" }).first().click();
  await page.getByRole("button", { name: /^Lending Loan/ }).click();
  await page.getByLabel("Name").fill(`Stack test ${Date.now()}`);
  await page.getByRole("button", { name: "Create workspace" }).click();
  await expect(page.getByRole("heading", { name: "Overview" })).toBeVisible();
  const ws = page.url().split("/w/")[1];
  await expect(page.getByRole("status", { name: "Validation" })).not.toHaveText("Validating", { timeout: 30_000 });

  await page.goto(`/#/w/${ws}/persistence/${encodeURIComponent(PROFILE)}`);
  const privacy = page.getByRole("region", { name: "Privacy" });
  await privacy.getByRole("button", { name: "Privacy" }).click();
  await privacy.getByRole("button", { name: "Personal data", exact: true }).click();
  await privacy.getByRole("button", { name: "No erasure", exact: true }).click();
  await expect(page.getByRole("status", { name: "Validation" })).toHaveText(/violation/, { timeout: 30_000 });
  await expect(page.locator(".editor")).toContainText("no lawful erasure path");

  await privacy.getByRole("button", { name: "Crypto shred", exact: true }).click();
  await expect(page.getByRole("status", { name: "Validation" })).not.toHaveText(/violation|Validating/, { timeout: 30_000 });
  await page.keyboard.press("ControlOrMeta+s");
  await expect(page.getByRole("button", { name: "Saved" })).toBeDisabled();

  await page.goto(`/#/w/${ws}/build`);
  await page.getByRole("button", { name: "Compile persistence" }).click();
  await expect(page.getByLabel("Job state")).toContainText("Succeeded", { timeout: 60_000 });
  const finished = events.map((e) => JSON.parse(e)).filter((e) => e.type === "org.nebularis.lattice.studio.job.updated" && e.data?.status === "Succeeded");
  expect(finished.length, events.join("\n")).toBeGreaterThan(0);
  if (process.env.LATTICE_STUDIO_EVENTS_TLS) expect(sockets.every((u) => u.startsWith("wss://")), sockets.join(" ")).toBe(true);
  await expect(page.getByRole("option", { name: "compiled-profile.ttl" })).toBeVisible();
  await page.getByRole("option", { name: "cas-replace.rq" }).click();
  await expect(page.locator("main .code")).toContainText("DELETE");
});

test("an author tests an interval condition and reads how a contract resolves, against the real engines", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: "New workspace" }).first().click();
  await page.getByRole("button", { name: /^Lending eligibility/ }).click();
  await page.getByLabel("Name").fill(`Stack eligibility ${Date.now()}`);
  await page.getByRole("button", { name: "Create workspace" }).click();
  await expect(page.getByRole("heading", { name: "Overview" })).toBeVisible();
  const ws = page.url().split("/w/")[1];

  await page.goto(`/#/w/${ws}/eligibility/${encodeURIComponent("https://example.org/lattice/eligibility/minimum-credit-condition")}`);
  const tests = page.getByRole("region", { name: "Tests" });
  await expect(tests.getByRole("row", { name: /question-1/ })).toContainText("Permitted", { timeout: 30_000 });
  await tests.getByLabel("Candidate value").fill("650");
  await tests.getByLabel("Expect", { exact: true }).selectOption("Permitted");
  await tests.getByRole("button", { name: "Add test" }).click();
  await expect(tests.getByLabel("fails")).toBeVisible({ timeout: 30_000 });
  await expect(page.getByRole("status", { name: "Validation" })).toHaveText(/violation/);
  await tests.getByLabel("Expected decision").first().selectOption("Denied");
  await expect(tests.getByText("0 fail")).toBeVisible({ timeout: 30_000 });

  await page.goto(`/#/w/${ws}/eligibility/${encodeURIComponent("https://example.org/lattice/eligibility/eligible-sector")}`);
  await expect(page.getByRole("region", { name: "Decision by concept" })).toContainText("2 permitted", { timeout: 30_000 });

  await page.goto(`/#/w/${ws}/vocabulary/${encodeURIComponent("https://example.org/lattice/eligibility/sector-contract")}`);
  const table = page.getByRole("table", { name: "Resolution table" });
  await expect(table.getByRole("row", { name: /Lender B/ })).toContainText("Lender B sector codes", { timeout: 30_000 });
});

test("the broker lets a browser in only as its principal, with the session's key, and onto its own tab's topics only", async ({ request }) => {
  const session = await (await request.get("/api/session")).json();
  test.skip(!session.events, "the studio offers no events");
  const name = (p: string) => Buffer.from(p).toString("base64url");
  const open = (username: string, clientId: string, password = session.eventsPassword ?? "") =>
    new Promise<MqttClient | Error>((resolve) => {
      const c = connect(session.events, { username, password, clientId, reconnectPeriod: 0, rejectUnauthorized: false, connectTimeout: 10_000 });
      c.on("connect", () => resolve(c));
      c.on("error", (e) => {
        c.end(true);
        resolve(e);
      });
    });
  // A page of another site can open a WebSocket to the broker, which checks no Origin, so neither a default user nor a local
  // principal without the key a page of the studio's own origin reads from the session gets in.
  expect(await open("guest", "studio:guest:t1", "guest"), "the broker has no guest").toBeInstanceOf(Error);
  expect(await open("developer", `studio:${name("developer")}:t1`, "local"), "a local principal without the session's key").toBeInstanceOf(Error);
  expect(await open("mallory", `studio:${name("mallory")}:t1`), "a principal the studio does not know").toBeInstanceOf(Error);
  expect(await open("developer", `studio:${name("reviewer")}:t1`), "a client id of another principal").toBeInstanceOf(Error);
  const own = await open("developer", `studio:${name("developer")}:t1`);
  expect(own).not.toBeInstanceOf(Error);
  const c = own as MqttClient;
  const granted = await c.subscribeAsync(`studio/u/${name("developer")}/t1/events`);
  expect(granted[0].qos).toBe(0);
  const refused = await c.subscribeAsync(`studio/u/${name("reviewer")}/t1/events`).catch((e: Error) => e);
  expect(refused instanceof Error || refused[0].qos === 128, "another principal's events are refused").toBe(true);
  c.end(true);
});

// Generic ontologies made here, as the fake-service journeys make them.
const OWL_HEAD = "@prefix owl: <http://www.w3.org/2002/07/owl#> . @prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .\n";
const ontologyFile = (iri: string) => ({ mimeType: "text/turtle", buffer: Buffer.from(`${OWL_HEAD}<${iri}> a owl:Ontology .\n<${iri}#T> a owl:Class ; rdfs:label "T" .\n`) });
const catalogFile = (entries: Record<string, string>) => ({
  mimeType: "application/xml",
  buffer: Buffer.from(
    `<?xml version="1.0" encoding="UTF-8"?>\n<catalog prefer="public" xmlns="urn:oasis:names:tc:entity:xmlns:xml:catalog">\n${Object.entries(entries)
      .map(([name, uri]) => `<uri name="${name}" uri="${uri}"/>`)
      .join("\n")}\n</catalog>\n`,
  ),
});

test("the imports of a baseline are listed as missing, the plan shows how each resolves, and confirming holds the resolved one in the store", async ({ page }) => {
  const stamp = Date.now();
  const importA = `https://example.org/ont/stack-${stamp}/a`;
  const importB = `https://example.org/ont/stack-${stamp}/b`;
  await page.goto("/");
  await page.getByRole("button", { name: "New workspace" }).first().click();
  await page.getByRole("button", { name: /^Your own Turtle/ }).click();
  await page.locator("#ws-name").fill(`Stack imports ${stamp}`);
  const baseline = `${OWL_HEAD}<https://example.org/ont/stack-${stamp}/base> a owl:Ontology ; owl:imports <${importA}>, <${importB}> .\n<https://example.org/ont/stack-${stamp}/base#Thing> a owl:Class ; rdfs:label "Thing" .\n`;
  await page.locator('input[type="file"]').setInputFiles({ name: "base.ttl", mimeType: "text/turtle", buffer: Buffer.from(baseline) });
  await page.getByRole("button", { name: "Create workspace" }).click();
  await expect(page.getByRole("heading", { name: "Overview" })).toBeVisible();
  const ws = page.url().split("/w/")[1];
  await page.goto(`/#/w/${ws}/baseline`);

  const list = page.getByRole("region", { name: "Ontologies" });
  await expect(list.getByText("missing", { exact: true })).toHaveCount(2, { timeout: 30_000 });
  await expect(list.getByText("2 imports are not held.")).toBeVisible();

  await page.getByRole("button", { name: "Import ontologies" }).click();
  const dialog = page.getByRole("dialog", { name: "Import ontologies" });
  await dialog.getByLabel("Files", { exact: true }).setInputFiles([
    { name: "a.ttl", ...ontologyFile(importA) },
    { name: "unrelated.ttl", ...ontologyFile(`https://example.org/ont/stack-${stamp}/unrelated`) },
    { name: "catalog-v001.xml", ...catalogFile({ [importB]: "b.ttl" }) },
  ]);
  await expect(dialog.getByLabel("Chosen files")).toContainText("catalog-v001.xml");
  await dialog.getByRole("button", { name: "Show the plan" }).click();

  const plan = dialog.getByRole("table", { name: "Import plan" });
  await expect(plan.getByRole("row")).toHaveCount(3);
  await expect(plan.getByRole("row", { name: /ont\/stack-\d+\/a/ })).toContainText("from a dropped file");
  await expect(plan.getByRole("row", { name: /ont\/stack-\d+\/b/ })).toContainText("missing");
  await expect(dialog.getByLabel("Problems with the plan")).toContainText(`The catalog maps ${importB} to b.ttl, which was not dropped.`);
  await expect(dialog.getByRole("status")).toHaveText("1 to hold now, 0 already held, 1 missing.");
  await expect(list.getByText("held", { exact: true })).toHaveCount(0);

  // Confirming sends a fence job to the worker for the file and then one request to the service, which asks the writer to hold it.
  await dialog.getByRole("button", { name: "Hold 1 import" }).click();
  await expect(dialog).toHaveCount(0, { timeout: 60_000 });
  const shown = async () => {
    await expect(list.getByText("held", { exact: true })).toHaveCount(1, { timeout: 30_000 });
    await expect(list.getByText(importA.replace("https://", ""), { exact: true })).toBeVisible();
    await expect(list.getByText("missing", { exact: true })).toHaveCount(1);
    await expect(list.getByText("1 import is not held.")).toBeVisible();
  };
  await shown();

  // A reload reads the workspace's description back from the store.
  await page.reload();
  await shown();
});
