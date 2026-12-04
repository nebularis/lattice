// SPDX-License-Identifier: MPL-2.0
// Mapping mode's view: the source concepts a MORK mapping scheme reads on the left, its mappings drawn as the tree their
// parent links make, each with the terms it writes and its latest review, and for the mapping picked its review and its
// editor, whose findings come from compiling the part with mork_rdf as it is edited. The dock's Sample pane runs the part over
// a sample source when the author presses Run, never by itself, and the author steps through the last run's strata, each mapping
// showing what it wrote, with counts that are marked out of date once the scheme or the sample changes. A language model proposes
// a scheme from a source vocabulary with MORK's proposal tools, and the author reviews each of its mappings here, each review a
// mork:MappingReview the next proposal learns from.

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { ChevronLeft, ChevronRight, Hammer, Library, Network, Plus, Sparkles } from "lucide-react";
import { CST, Graph, LABEL, MORK, PREFIXES, SKOS, TYPE, compact, iri, literal, namespaceOf } from "@lattice/authoring-domain";
import { api, awaitJob } from "../api";
import { isAbort, useAttach, useUnmountSignal } from "../jobs";
import type { Issue, Job } from "../rdf/report";
import { applyArtefacts, importDocument, mediaTypeOf } from "../rdf/odrl";
import { addMapping, givePath as givePathEdit, listLibraries, newLibrary, newTemplate, reviewGraph, revisionOf, schemeSummary, schemesOf, slotsOfScheme, templateChoices, unlink, useTemplate, written, type Listed, type MappingNode, type RunCost, type Scheme, type Slot, type TemplateChoice } from "../rdf/mapping";
import { runResult, type RunResult, type SampleState } from "../sample";
import { go, Modal, Spinner, Split } from "./kit";
import { NodeEditor } from "./ConfigView";
import { MappingCanvas } from "./MappingCanvas";
import { useStudio } from "./Workspace";
import { useSample } from "./RunPane";

const INDENT = 28;
const BOX_W = 240;
const BOX_H = 26;
const ROW_H = 34;
const MARGIN = 16;

/** What the list keys a scheme or a library by: where it is held and its IRI, since two dependencies may hold a library of one name. */
const keyOf = (l: Listed) => `${l.from?.iri ?? ""}|${l.scheme.iri}`;

/** The compile's findings about a template's annotations, which name the library as their focus and the template in their message (SVA-Q77), by the property each is about. */
function annotationWarnings(issues: Issue[], library: string, template: string): Record<string, Issue[]> {
  const out: Record<string, Issue[]> = {};
  for (const i of issues) {
    if (i.focus !== library || !i.message.includes(template)) continue;
    for (const property of [SKOS("prefLabel"), SKOS("definition")]) if (i.message.includes(`skos:${property.slice(SKOS("").length)}`)) (out[property] ??= []).push(i);
  }
  return out;
}

export function MappingView({ selected }: { selected?: string }) {
  const studio = useStudio();
  const graph = studio.model.state.configs.mapping!.current;
  const { dependencyGraphs, dependencyVersions } = studio.model;
  const schemes = useMemo(() => schemesOf(graph), [graph]);
  const libraries = useMemo(() => listLibraries(graph, dependencyGraphs, dependencyVersions), [graph, dependencyGraphs, dependencyVersions]);
  const listed = useMemo<Listed[]>(() => [...schemes.map((scheme): Listed => ({ scheme })), ...libraries], [schemes, libraries]);
  const prefixes = useMemo(() => ({ ...PREFIXES, ...graph.prefixes }), [graph]);
  const [source, setSource] = useState<string>();
  // The scheme the author opened from the list, which may be a library. The sample session's scheme is a scheme always, since the Sample pane lists the forms of one.
  const [viewing, setViewing] = useState<string>();
  const { session, state: sampleState } = useSample();
  // A picked mapping's scheme comes first, so a correction's link opens the scheme it is in.
  const owner = listed.find((l) => l.scheme.mappings.some((m) => m.iri === selected));
  const sampleScheme = schemes.find((s) => s.iri === sampleState.scheme) ?? schemes[0];
  const current = owner ?? listed.find((l) => keyOf(l) === viewing) ?? (sampleScheme ? listed.find((l) => l.scheme === sampleScheme) : undefined) ?? libraries[0];
  const scheme = current?.scheme;
  const readOnly = !!current?.from;
  useEffect(() => {
    if (owner && !owner.scheme.library) session?.setScheme(owner.scheme.iri);
  }, [owner?.scheme.iri, session]); // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => {
    if (sampleScheme && !schemes.some((s) => s.iri === sampleState.scheme)) session?.setScheme(sampleScheme.iri);
  }, [sampleScheme?.iri, sampleState.scheme, session]); // eslint-disable-line react-hooks/exhaustive-deps
  const sampleRun = useSampleView(sampleState);
  const open = (node: string) => go("w", studio.id, "mapping", node);
  const picked = scheme?.mappings.find((m) => m.iri === selected);
  const [busy, setBusy] = useState(false);
  const [using, setUsing] = useState(false);
  const [drawing, setDrawing] = useState<"tree" | "canvas">(() => {
    try {
      return localStorage.getItem("lattice-studio:mapping-drawing") === "canvas" ? "canvas" : "tree";
    } catch {
      return "tree";
    }
  });
  const draw = (to: "tree" | "canvas") => {
    setDrawing(to);
    try {
      localStorage.setItem("lattice-studio:mapping-drawing", to);
    } catch {
      // The drawing is remembered for this visit only.
    }
  };
  // The slots of each instantiation are read from the world, since its template may be a dependency's, and the compile's warning for one left empty from the part's findings.
  const slots = useMemo(() => (scheme ? slotsOfScheme(studio.world, scheme) : new Map<string, Slot[]>()), [studio.world, scheme]);
  const issues = studio.model.issues.mapping;
  const labelOf = (node: string) => studio.world.value(node, LABEL) ?? studio.world.value(node, SKOS("prefLabel")) ?? compact(node, prefixes);
  const slotWarning = (instantiation: string, slot: Slot): Issue | undefined => issues.find((i) => i.code === "TemplateChildNotBound" && i.focus === instantiation && i.message.includes(`<${slot.child}>`));

  /** A new mapping in the scheme, under `parent` when one is given, named by the author. A mapping of a library is labelled as a template is, with skos:prefLabel. */
  const add = (type: "Datum" | "DataMapping", parent?: string) => {
    const name = window.prompt(`Name the new ${type === "Datum" ? "datum" : "data mapping"}`);
    if (!name?.trim() || !scheme || readOnly) return;
    let node = "";
    studio.model.edit("mapping", (g) => {
      const r = addMapping(g, scheme, type, name.trim(), parent);
      node = r.iri;
      return r.graph;
    });
    open(node);
  };

  /** A template in the library, named by the author and labelled as the form labels one. */
  const addTemplate = () => {
    const name = window.prompt("Name the new template");
    if (!name?.trim() || !scheme?.library || readOnly) return;
    let made = "";
    studio.model.edit("mapping", (g) => {
      const r = newTemplate(g, scheme.iri, name.trim());
      made = r.iri;
      return r.graph;
    });
    open(made);
  };

  /** A new template library in the mapping part, minted in the namespace the part's schemes use. */
  const addLibrary = () => {
    const name = window.prompt("Name the new template library");
    if (!name?.trim()) return;
    const known = schemes[0]?.iri ?? libraries.find((l) => !l.from)?.scheme.iri;
    let made = "";
    studio.model.edit("mapping", (g) => {
      const r = newLibrary(g, known ? namespaceOf(known) : studio.baseline.namespace, name.trim());
      made = r.iri;
      return r.graph;
    });
    setViewing(`|${made}`);
    setSource(undefined);
    go("w", studio.id, "mapping");
  };

  /** A child of an instantiation that binds a slot and states the path (SVA-Q89), one edit. */
  const givePath = (instantiation: string, slot: Slot) => {
    const path = window.prompt(`Give the path that gives ${slot.label}, as the scheme's prefixes write it`);
    if (!path?.trim() || !scheme || readOnly) return;
    let made = "";
    studio.model.edit("mapping", (g) => {
      const r = givePathEdit(g, instantiation, scheme.iri, slot, path.trim());
      made = r.iri;
      return r.graph;
    });
    open(made);
  };

  /** Compiles the part as edited, saved or not, and opens the build view on the job. */
  const compile = async () => {
    setBusy(true);
    try {
      await api.submit(studio.id, "compile", "mapping", graph);
      go("w", studio.id, "build");
    } finally {
      setBusy(false);
    }
  };

  const proposed = (iri?: string) => iri && go("w", studio.id, "mapping", iri);
  if (!scheme) {
    return (
      <div className="empty">
        <Network size={28} color="var(--accent)" />
        <h3>No mapping scheme yet</h3>
        <p className="small">Import a file holding a MORK mapping scheme, such as a mapping pack, or have a language model propose one from a source vocabulary. A template library holds templates that schemes use.</p>
        <div style={{ maxWidth: 420, width: "100%", textAlign: "left" }}>
          <ProposePanel sample={sampleState.sample} onProposed={proposed} />
          <RmlImport onImported={proposed} />
          <div style={{ padding: "8px 14px" }}>
            <button className="btn sm" onClick={addLibrary}><Library size={13} /> New template library</button>
          </div>
        </div>
      </div>
    );
  }
  return (
    <Split defaultWidth={340} minWidth={280}>
      <div className="list" aria-label="Source">
        <SchemeList
          groups={[
            { title: "Schemes", rows: schemes.map((s): Listed => ({ scheme: s })) },
            { title: "Template libraries", rows: libraries, empty: "No template library yet." },
          ]}
          current={current ? keyOf(current) : undefined}
          prefixes={prefixes}
          wrote={sampleRun.result ? (m) => sampleRun.output(m).length : undefined}
          stale={sampleRun.stale}
          onSelect={(l) => {
            if (!l.scheme.library && !l.from) session?.setScheme(l.scheme.iri);
            setViewing(keyOf(l));
            setSource(undefined);
            go("w", studio.id, "mapping");
          }}
        />
        <div style={{ padding: "0 14px 8px" }}>
          <button className="btn sm" onClick={addLibrary}><Library size={13} /> New template library</button>
        </div>
        <div className="list-head">
          <div className="row">
            {scheme.library ? <Library size={16} /> : <Network size={16} />}
            <strong className="grow">{scheme.library ? "Template library" : "Mapping"}</strong>
            <span className="small muted">{scheme.mappings.length} {scheme.library ? "templates" : "mappings"}</span>
          </div>
          <div className="small muted">{scheme.label}</div>
          {current?.from && <div className="small muted">Read only, held by a dependency. {dependencyNote(current)}</div>}
          {scheme.run && <div className="small muted">{cost(scheme.run)}</div>}
          <div className="row" style={{ gap: 6 }}>
            {!readOnly && (scheme.library ? (
              <button className="btn sm" onClick={addTemplate}><Plus size={13} /> Add a template</button>
            ) : (
              <button className="btn sm" onClick={() => add("Datum")}><Plus size={13} /> Root datum</button>
            ))}
            <button className="btn sm" disabled={busy} onClick={() => void compile()}>{busy ? <Spinner /> : <Hammer size={13} />} Compile</button>
          </div>
        </div>
        <ProposePanel sample={sampleState.sample} onProposed={proposed} />
        <RmlImport onImported={proposed} />
        <h4>Source concepts it maps</h4>
        {scheme.sources.length === 0 && <div className="empty small">No mapping of the scheme names a source concept.</div>}
        {scheme.sources.map((s) => {
          const readers = scheme.mappings.filter((m) => m.source === s.iri).length;
          return (
            <div key={s.iri} className="list-item" aria-selected={s.iri === source} onClick={() => setSource(s.iri === source ? undefined : s.iri)}>
              <div className="grow" style={{ minWidth: 0 }}>
                <div className="name">{s.label}</div>
                <div className="detail mono" style={{ overflowWrap: "anywhere" }}>{s.path ?? s.representedAs.map((r) => compact(r, prefixes)).join(", ")}</div>
              </div>
              <span className="count small muted">{readers}</span>
            </div>
          );
        })}
      </div>
      <div className="detail-pane">
        <div className="editor" style={{ maxWidth: "none" }}>
          {scheme.library && !readOnly && !picked && <LibraryForm library={scheme} />}
          {picked && readOnly && <TemplateNote node={picked} library={scheme} from={current!.from!} slots={slots.get(picked.iri) ?? []} />}
          {picked && !readOnly && (
            <MappingCard node={picked} scheme={scheme} schemes={schemes} prefixes={prefixes} open={open} add={add} output={sampleRun.result ? sampleRun.output(picked.iri) : undefined} stale={sampleRun.stale}
              onUse={() => setUsing(true)} slots={slots.get(picked.iri) ?? []} slotWarning={slotWarning} />
          )}
          {picked && !readOnly && (
            <div style={{ margin: "0 -28px" }}>
              <NodeEditor key={picked.iri} part="mapping" node={picked.iri} template={picked.isTemplate} warnings={scheme.library ? annotationWarnings(issues, scheme.iri, picked.iri) : undefined} />
            </div>
          )}
          <section className="card section" aria-label={`Mappings of ${scheme.label}`}>
            <header>
              <h3 className="grow">{scheme.library ? "Templates" : "Mappings"}</h3>
              {sampleRun.result && sampleRun.stale && !scheme.library && (
                <span className="chip warn" role="note" aria-label="Counts out of date" title="The scheme, another part or the sample has changed since the last run. Run again in the Sample pane.">
                  Counts out of date
                </span>
              )}
              {sampleRun.result && !scheme.library && <Stepper run={sampleRun} />}
              <div className="mode-switch" role="group" aria-label="Drawing" style={{ margin: 0 }}>
                <button aria-pressed={drawing === "tree"} onClick={() => draw("tree")}>Tree</button>
                <button aria-pressed={drawing === "canvas"} onClick={() => draw("canvas")}>Canvas</button>
              </div>
            </header>
            {drawing === "tree" ? (
              <>
                <p className="small muted" style={{ margin: "8px 16px 0" }}>Indented under their parent. a writes a type, → a property, ← an inverse property, = an individual. The bar on the left is the latest review. A dashed row under a mapping that uses a template is a slot, a part of the template that states no path and that each instantiation gives.</p>
                <div style={{ padding: "8px 16px", overflowX: "auto" }}>
                  <Tree scheme={scheme} prefixes={prefixes} selected={selected} source={source} open={open} run={sampleRun} slots={slots} slotWarning={slotWarning} givePath={readOnly ? undefined : givePath} labelOf={labelOf} />
                </div>
              </>
            ) : (
              <>
                <p className="small muted" style={{ margin: "8px 16px 0" }}>{readOnly ? "Read only. " : "Drag from a mapping's right edge to another mapping to make it the parent, or from a source concept to say what a mapping maps for. "}Right-click a mapping, a link or the canvas for what fits there.</p>
                <MappingCanvas workspace={studio.id} scheme={scheme} graph={graph} prefixes={prefixes} selected={selected} open={open} add={add}
                  edit={(change) => studio.model.edit("mapping", change)} counts={sampleRun.result && !scheme.library ? (m) => sampleRun.output(m).length : undefined} countsStale={sampleRun.stale}
                  readOnly={readOnly} slots={slots} slotWarning={slotWarning} givePath={givePath} labelOf={labelOf} />
              </>
            )}
          </section>
          {scheme.library && !readOnly && picked && <LibraryForm library={scheme} />}
        </div>
      </div>
      {using && picked && !readOnly && <UseATemplate node={picked} scheme={scheme} libraries={libraries} onClose={() => setUsing(false)} />}
    </Split>
  );
}

/** What a dependency's library says of the version the workspace reads: followed, with the current version, or pinned. */
function dependencyNote(l: Listed): string {
  const d = l.from!;
  return d.pinned ? `Pinned at ${revisionOf(d.iri)}.` : d.version ? `Follows the lineage, now at ${revisionOf(d.version)}.` : "Follows the lineage.";
}

/** The library's own form, its label, the libraries it reads and its prefixes, with the compile's findings about the library itself. */
function LibraryForm({ library }: { library: Scheme }) {
  return (
    <section className="card section" aria-label={`Template library ${library.label}`} style={{ marginBottom: 16 }}>
      <header>
        <h3 className="grow">Template library {library.label}</h3>
      </header>
      <p className="small muted" style={{ margin: "8px 16px 0" }}>A library holds templates that other schemes use. A path in a template is read with the prefixes the library declares, whoever uses it.</p>
      <div style={{ margin: "0 -12px" }}>
        <NodeEditor key={library.iri} part="mapping" node={library.iri} />
      </div>
    </section>
  );
}

/** A template of a dependency's library, read only: what it says of itself and the slots it offers. */
function TemplateNote({ node, library, from, slots }: { node: MappingNode; library: Scheme; from: NonNullable<Listed["from"]>; slots: Slot[] }) {
  return (
    <section className="card section" aria-label={`Template ${node.label}`} style={{ marginBottom: 16 }}>
      <header style={{ flexWrap: "wrap" }}>
        <h3 className="grow">{node.label}</h3>
        <span className="chip">Read only</span>
      </header>
      <div className="fields">
        <div className="field"><div className="label"><div className="name">Library</div></div><div>{library.label}, {from.pinned ? `pinned at ${revisionOf(from.iri)}` : `followed${from.version ? `, now at ${revisionOf(from.version)}` : ""}`}</div></div>
        {node.definition && <div className="field"><div className="label"><div className="name">Definition</div></div><div>{node.definition}</div></div>}
        {node.scopeNote && <div className="field"><div className="label"><div className="name">When to use it</div></div><div>{node.scopeNote}</div></div>}
        {node.examples.length > 0 && <div className="field"><div className="label"><div className="name">Examples</div></div><div>{node.examples.map((e) => <p key={e} className="small" style={{ margin: "0 0 4px" }}>{e}</p>)}</div></div>}
        {node.slot && <div className="field"><div className="label"><div className="name">Slot</div></div><div>It states no path. Each instantiation gives it one.</div></div>}
        {slots.length > 0 && <div className="field"><div className="label"><div className="name">Slots</div></div><div>{slots.map((s) => s.label).join(", ")}</div></div>}
      </div>
    </section>
  );
}

/** The review decisions a scheme's row counts, in the order the row shows them. */
const DECISIONS = ["Accepted", "Corrected", "Rejected", "Deferred"];

/** Every mapping scheme of the workspace and every template library, in groups, each a row with what it holds, its review state and, once a sample has
 * run, how many triples the run wrote for it. A dependency's library is read only and says which version the workspace reads. The row of `current` is
 * marked, and picking a row hands it to `onSelect`. */
function SchemeList({ groups, current, prefixes, wrote, stale, onSelect }: { groups: { title: string; rows: Listed[]; empty?: string }[]; current?: string; prefixes: Record<string, string>; wrote?: (mapping: string) => number; stale?: boolean; onSelect: (row: Listed) => void }) {
  return (
    <nav aria-label="Mapping schemes" className="scheme-list">
      {groups.map((group) => (
        <section key={group.title} aria-label={group.title}>
          <h4>{group.title}</h4>
          {group.rows.length === 0 && group.empty && <div className="small muted" style={{ padding: "2px 14px 8px" }}>{group.empty}</div>}
          {group.rows.map((row) => {
            const s = row.scheme;
            const sum = schemeSummary(s);
            const review = [...DECISIONS.filter((d) => sum.reviews[d]).map((d) => `${sum.reviews[d]} ${d}`), ...(sum.toReview ? [`${sum.toReview} to review`] : [])].join(" · ");
            const triples = wrote && !s.library ? s.mappings.reduce((n, m) => n + wrote(m.iri), 0) : undefined;
            return (
              <button key={keyOf(row)} type="button" className="scheme-row" aria-current={keyOf(row) === current ? "true" : undefined} onClick={() => onSelect(row)}>
                <span className="name">{s.label}</span>
                <span className="detail mono">{compact(s.iri, prefixes)}</span>
                <span className="detail">
                  {s.library ? `${sum.mappings} templates` : `${sum.mappings} mappings · ${sum.templates} templates`}
                  {triples !== undefined && ` · ${triples} triples written${stale ? ", out of date" : ""}`}
                </span>
                {row.from && <span className="detail">Read only · {row.from.pinned ? `pinned at ${revisionOf(row.from.iri)}` : row.from.version ? `follows, now ${revisionOf(row.from.version)}` : "follows the lineage"}</span>}
                {review && <span className="detail">{review}</span>}
              </button>
            );
          })}
        </section>
      ))}
    </nav>
  );
}

/** A row of the tree: a mapping, or a slot of an instantiation drawn under it (SVA-Q89). */
type Row = { kind: "mapping"; m: MappingNode; depth: number; index: number } | { kind: "slot"; inst: MappingNode; slot: Slot; depth: number; index: number };

function Tree({ scheme, prefixes, selected, source, open, run, slots, slotWarning, givePath, labelOf }: {
  scheme: Scheme; prefixes: Record<string, string>; selected?: string; source?: string; open: (n: string) => void; run: SampleView;
  slots: Map<string, Slot[]>; slotWarning: (instantiation: string, slot: Slot) => Issue | undefined; givePath?: (instantiation: string, slot: Slot) => void;
  /** The label of a node the world holds, such as a template's child that a dependency holds. */
  labelOf: (node: string) => string;
}) {
  // A slot is drawn right under the instantiation, before the instantiation's own children.
  const rows: Row[] = [];
  for (const m of scheme.mappings) {
    rows.push({ kind: "mapping", m, depth: m.depth, index: rows.length });
    for (const slot of slots.get(m.iri) ?? []) rows.push({ kind: "slot", inst: m, slot, depth: m.depth + 1, index: rows.length });
  }
  const at = new Map(rows.flatMap((r) => (r.kind === "mapping" ? [[r.m.iri, r] as const] : [])));
  const depth = Math.max(0, ...rows.map((r) => r.depth));
  const width = MARGIN * 2 + depth * INDENT + BOX_W + 520;
  const height = MARGIN * 2 + rows.length * ROW_H;
  const x = (r: Row) => MARGIN + r.depth * INDENT;
  const y = (r: Row) => MARGIN + r.index * ROW_H;
  const press = (act: () => void) => (e: React.KeyboardEvent) => (e.key === "Enter" || e.key === " ") && act();
  const label = (n: string) => scheme.mappings.find((m) => m.iri === n)?.label ?? labelOf(n);
  const line = (p: Row, c: Row, key: string) => {
    const px = x(p) + 10;
    return <path key={key} d={`M${px} ${y(p) + BOX_H} L${px} ${y(c) + BOX_H / 2} L${x(c)} ${y(c) + BOX_H / 2}`} fill="none" style={{ stroke: "var(--border-strong)" }} strokeWidth={1.2} strokeDasharray={c.kind === "slot" ? "3 3" : undefined} />;
  };
  return (
    <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`} role="tree" aria-label={`Mappings of ${scheme.label}`} style={{ display: "block", font: "12px system-ui, sans-serif" }}>
      {rows.map((r) => {
        if (r.kind === "slot") return line(at.get(r.inst.iri)!, r, `e-slot-${r.inst.iri}-${r.slot.child}`);
        const parent = r.m.parent ? at.get(r.m.parent) : undefined;
        return parent ? line(parent, r, `e-${r.m.iri}`) : null;
      })}
      {rows.map((r) => {
        if (r.kind === "slot") {
          const filler = r.slot.filledBy[0];
          const warning = filler ? undefined : slotWarning(r.inst.iri, r.slot);
          const description = filler ? `Given by ${label(filler.node)}, by ${filler.by}${r.slot.filledBy.length > 1 ? ` and ${r.slot.filledBy.length - 1} more` : ""}` : "Left empty. Nothing is written for it.";
          const finding = warning?.message ?? "Left empty. The compile warns that nothing is written for it.";
          const act = () => (filler ? open(filler.node) : givePath?.(r.inst.iri, r.slot));
          return (
            <g key={`s-${r.inst.iri}-${r.slot.child}`} role="treeitem" aria-level={r.depth + 1} aria-label={`Slot ${r.slot.label}`} aria-selected={false}>
              <title>{`${r.slot.label}, a slot of ${r.inst.label}${r.slot.definition ? `\n${r.slot.definition}` : ""}${filler ? "" : `\n${finding}`}`}</title>
              <rect x={x(r)} y={y(r)} width={BOX_W} height={BOX_H} rx={6} strokeWidth={1.2} style={{ fill: "var(--surface-2)", stroke: filler ? "var(--border-strong)" : "var(--warn)", strokeDasharray: "4 3" }} />
              <text x={x(r) + 10} y={y(r) + BOX_H / 2 + 4} style={{ fill: "var(--text)" }}>{r.slot.label.length > 28 ? r.slot.label.slice(0, 27) + "…" : r.slot.label}</text>
              {filler ? (
                <g tabIndex={0} role="button" aria-label={`Open ${label(filler.node)}, which gives ${r.slot.label}`} style={{ cursor: "pointer" }} onClick={act} onKeyDown={press(act)}>
                  <text x={x(r) + BOX_W + 12} y={y(r) + BOX_H / 2 + 4} style={{ fill: "var(--text-2, var(--text))" }}>{description}</text>
                </g>
              ) : (
                <>
                  {givePath && (
                    <g tabIndex={0} role="button" aria-label={`Give a path for ${r.slot.label}`} style={{ cursor: "pointer" }} onClick={act} onKeyDown={press(act)}>
                      <rect x={x(r) + BOX_W + 12} y={y(r) + 3} width={92} height={BOX_H - 6} rx={5} style={{ fill: "var(--surface)", stroke: "var(--accent)" }} strokeWidth={1.2} />
                      <text x={x(r) + BOX_W + 58} y={y(r) + BOX_H / 2 + 4} textAnchor="middle" style={{ fill: "var(--accent)", fontWeight: 600 }}>Give a path</text>
                    </g>
                  )}
                  <text x={x(r) + BOX_W + (givePath ? 114 : 12)} y={y(r) + BOX_H / 2 + 4} role="note" style={{ fill: "var(--warn)" }}>{description}</text>
                </>
              )}
            </g>
          );
        }
        const m = r.m;
        const on = m.iri === selected;
        const lit = !!source && m.source === source;
        const terms = written(m, prefixes).map((w) => `${w.box} ${w.term}`).join("   ");
        const extra = [m.template && `uses ${compact(m.template, prefixes)}`, m.guard && `when ${compact(m.guard, prefixes)}`, ...m.binding.map((b) => `stands for ${label(b)}${m.reads ? `, reads ${m.reads}` : ""}`)].filter(Boolean).join(", ");
        // In a sample run, a mapping that has not run by the current step is dimmed, and one that has shows how much it wrote.
        const wrote = run.result && !scheme.library ? run.output(m.iri).length : undefined;
        const ran = !run.result || scheme.library || run.result.ran.get(m.iri) !== undefined && run.result.ran.get(m.iri)! <= run.step;
        return (
          <g key={m.iri} role="treeitem" aria-level={m.depth + 1} aria-selected={on} tabIndex={0} onClick={() => open(m.iri)} onKeyDown={press(() => open(m.iri))} style={{ cursor: "pointer", opacity: ran ? 1 : 0.4 }}>
            <title>{`${m.label} (${m.kind})${m.reads ? `\nreads ${m.reads}` : ""}`}</title>
            <rect x={x(r)} y={y(r)} width={BOX_W} height={BOX_H} rx={6}
              style={{ fill: lit ? "var(--accent-2)" : m.isTemplate ? "var(--surface-2)" : "var(--surface)", stroke: on ? "var(--accent)" : "var(--border-strong)", strokeDasharray: m.isTemplate || m.slot ? "4 3" : undefined }}
              strokeWidth={on ? 2.5 : 1.2} />
            {m.review && <rect x={x(r) + 1} y={y(r) + 4} width={4} height={BOX_H - 8} rx={2} style={{ fill: DECISION[m.review.decision] ?? "var(--text-3)" }}><title>{m.review.decision}</title></rect>}
            <text x={x(r) + 10} y={y(r) + BOX_H / 2 + 4} style={{ fill: "var(--text)", fontWeight: m.kind === "Datum" ? 600 : 400 }}>
              {m.label.length > 28 ? m.label.slice(0, 27) + "…" : m.label}
            </text>
            {wrote !== undefined && ran && (
              <text x={x(r) + BOX_W - 8} y={y(r) + BOX_H / 2 + 4} textAnchor="end" data-stale={run.stale ? "true" : undefined} style={{ fill: wrote ? "var(--accent)" : "var(--text-3)", fontWeight: 600, opacity: run.stale ? 0.5 : 1 }}>
                <title>{`${wrote} ${wrote === 1 ? "triple" : "triples"} written on the sample${run.stale ? ", counted by a run that is out of date" : ""}`}</title>
                {wrote}
              </text>
            )}
            <text x={x(r) + BOX_W + 12} y={y(r) + BOX_H / 2 + 4} style={{ fill: "var(--text-2, var(--text))" }}>
              {terms || (m.template || m.slot || m.binding.length ? "" : "writes nothing")}
              {extra && <tspan style={{ fill: "var(--text-3)" }}>{`   ${extra}`}</tspan>}
              {m.slot && <tspan style={{ fill: "var(--accent)" }}>{`${terms ? "   " : ""}A slot. Each instantiation gives its path.`}</tspan>}
            </text>
          </g>
        );
      })}
    </svg>
  );
}

const DECISION: Record<string, string> = { Accepted: "var(--ok)", Corrected: "var(--warn)", Rejected: "var(--bad)", Deferred: "var(--text-3)" };

/** The picked mapping's name, its children to add, the template it uses and the slots of it, and its latest review. Its fields and findings are in its editor. */
function MappingCard({ node, scheme, schemes, prefixes, open, add, output, stale, onUse, slots, slotWarning }: {
  node: MappingNode; scheme: Scheme; schemes: Scheme[]; prefixes: Record<string, string>; open: (n: string) => void; add: (type: "Datum" | "DataMapping", parent?: string) => void;
  output?: string[]; stale?: boolean; onUse: () => void; slots: Slot[]; slotWarning: (instantiation: string, slot: Slot) => Issue | undefined;
}) {
  const studio = useStudio();
  const all = schemes.flatMap((s) => s.mappings);
  const r = node.review;
  const used = node.template ? studio.world.value(node.template, SKOS("prefLabel")) ?? studio.world.value(node.template, LABEL) ?? compact(node.template, prefixes) : undefined;
  const empty = slots.filter((s) => s.filledBy.length === 0);
  return (
    <section className="card section" aria-label={`Mapping ${node.label}`} style={{ marginBottom: 16 }}>
      <header style={{ flexWrap: "wrap" }}>
        <h3 className="grow">{node.label}</h3>
        <button className="btn sm" onClick={onUse}>Use a template</button>
        <button className="btn sm" onClick={() => add("Datum", node.iri)}><Plus size={13} /> Child datum</button>
        <button className="btn sm" onClick={() => add("DataMapping", node.iri)}><Plus size={13} /> Child data mapping</button>
      </header>
      {node.template && (
        <div className="fields">
          <div className="field">
            <div className="label"><div className="name">Template</div></div>
            <div className="row" style={{ gap: 8, flexWrap: "wrap" }}>
              <span>Uses <button className="link" onClick={() => open(node.template!)}>{used}</button></span>
              {slots.length > 0 && <span className="small muted">{slots.length - empty.length} of {slots.length} slots given</span>}
              <button className="btn ghost sm" onClick={() => studio.model.edit("mapping", (g) => unlink(g, "template", node.iri))}>Stop using it</button>
            </div>
            {empty.map((slot) => {
              const warning = slotWarning(node.iri, slot);
              return warning ? <div key={slot.child} className="errors"><div className="field-error warn" role="note">{warning.message}</div></div> : null;
            })}
          </div>
        </div>
      )}
      {node.generatedBy && <ReviewControls node={node} scheme={schemes.find((s) => s.mappings.some((m) => m.iri === node.iri)) ?? scheme} prefixes={prefixes} />}
      {r && (
        <div className="fields">
          <div className="field">
            <div className="label"><div className="name">Review</div></div>
            <div>
              <span className="chip" style={{ color: DECISION[r.decision] }}>{r.decision}</span>
              {r.correctedBy && (
                <> by {all.some((m) => m.iri === r.correctedBy) ? <button className="link" onClick={() => open(r.correctedBy!)}>{all.find((m) => m.iri === r.correctedBy)!.label}</button> : <span className="mono">{compact(r.correctedBy, prefixes)}</span>}</>
              )}
              {r.note && <p className="small" style={{ margin: "6px 0 0" }}>{r.note}</p>}
              {(r.reviewer || r.at) && <div className="small muted">{[r.reviewer && compact(r.reviewer, prefixes), r.at?.slice(0, 10)].filter(Boolean).join(", ")}</div>}
            </div>
          </div>
        </div>
      )}
      {output && (
        <div className="fields">
          <div className="field">
            <div className="label"><div className="name">On the sample</div>{stale && <div className="small muted">out of date</div>}</div>
            {output.length === 0 ? (
              <span className="muted small">Wrote nothing by this step.</span>
            ) : (
              <pre className="mono small" style={{ margin: 0, whiteSpace: "pre-wrap", overflowWrap: "anywhere" }}>{output.map((t) => readable(t, prefixes)).join("\n")}</pre>
            )}
          </div>
        </div>
      )}
    </section>
  );
}

/** "Use a template" lists the templates of every library the scheme can read, from the mapping part and from the dependencies, each with its label and definition. Choosing one is one edit that names it and, where the scheme does not yet name its library, names that too (SVA-Q89). A library's mapping may use a template of its own library or of one it reads (SVA-Q76). */
function UseATemplate({ node, scheme, libraries, onClose }: { node: MappingNode; scheme: Scheme; libraries: Listed[]; onClose: () => void }) {
  const studio = useStudio();
  const [filter, setFilter] = useState("");
  const choices = useMemo(
    () => templateChoices(libraries, studio.world, node.iri, scheme.library ? (lib) => lib === scheme.iri || scheme.reads.includes(lib) : undefined),
    [libraries, studio.world, node.iri, scheme],
  );
  const q = filter.toLowerCase();
  const shown = choices.filter((c) => !q || c.label.toLowerCase().includes(q) || (c.definition ?? "").toLowerCase().includes(q) || c.libraryLabel.toLowerCase().includes(q));
  const choose = (c: TemplateChoice) => {
    studio.model.edit("mapping", (g) => useTemplate(g, scheme.iri, node.iri, c.iri, c.library));
    onClose();
  };
  let group = "";
  return (
    <Modal title={`Use a template for ${node.label}`} subtitle="The templates of every library the scheme can read. Choosing one names it, and names its library on the scheme where the scheme does not yet." onClose={onClose} wide
      footer={<button className="btn" onClick={onClose}>Cancel</button>}>
      <input className="input" autoFocus placeholder="Filter by label, definition or library" aria-label="Filter templates" value={filter} onChange={(e) => setFilter(e.target.value)} />
      {choices.length === 0 && <p className="small muted">No template library can be read yet. Make one with New template library, or depend on a published one.</p>}
      <ul aria-label="Templates" style={{ listStyle: "none", margin: "8px 0 0", padding: 0, display: "flex", flexDirection: "column", gap: 6 }}>
        {shown.map((c) => {
          const head = c.library !== group ? c.libraryLabel : undefined;
          group = c.library;
          return (
            <li key={`${c.library}|${c.iri}`}>
              {head && <h4 style={{ margin: "8px 0 4px" }}>{head}{c.from && <span className="chip" style={{ marginLeft: 8 }}>Dependency, read only</span>}</h4>}
              <button className="btn" style={{ width: "100%", justifyContent: "flex-start", textAlign: "left", height: "auto", padding: "8px 12px", flexDirection: "column", alignItems: "flex-start" }} onClick={() => choose(c)}>
                <strong>{c.label}</strong>
                <span className="small muted">{c.definition ?? "No definition."}</span>
              </button>
            </li>
          );
        })}
      </ul>
    </Modal>
  );
}

/** The namespace the worker's run mints under (config_studio_jobs.py). */
const MINTED = "urn:lattice:studio:mapping/";

/** An N-Triples line with each IRI compacted where a prefix covers it, and each IRI the run minted shown by its path with
 * long hashes cut, since two nodes minted from one source node share their hash. */
function readable(line: string, prefixes: Record<string, string>): string {
  return line
    .replace(/<([^>]+)>/g, (whole, iri: string) => {
      if (iri.startsWith(MINTED)) return `new:${iri.slice(MINTED.length).replace(/([0-9a-f]{8})[0-9a-f]{8,}/g, "$1…")}`;
      return Object.values(prefixes).some((base) => iri.startsWith(base)) ? compact(iri, prefixes) : whole;
    })
    .replace(/ \.$/, "");
}

/** What the last run gave, for the tree, the canvas and the scheme list, and the stratum the author steps to. */
interface SampleView {
  result?: RunResult;
  step: number;
  setStep: (n: number) => void;
  /** What a mapping wrote by the current step. */
  output: (mapping: string) => string[];
  /** Whether the counts are out of date. */
  stale: boolean;
}

/** The last run's counts from the sample session, and the step through its strata. A run that has not happened gives no counts. */
function useSampleView(state: SampleState): SampleView {
  const result = useMemo(() => (state.last ? runResult(state.last.parts) : undefined), [state.last]);
  const [at, setAt] = useState<number>();
  const step = result ? Math.max(0, Math.min(at ?? result.strata - 1, result.strata - 1)) : 0;
  const output = (mapping: string) => (result?.lines.get(mapping) ?? []).filter((o) => o.stratum <= step).flatMap((o) => o.lines);
  return { result, step, setStep: setAt, output, stale: state.stale };
}

function Stepper({ run }: { run: SampleView }) {
  const strata = run.result!.strata;
  return (
    <div className="row" style={{ gap: 4 }} aria-label="Step through the run">
      <button className="btn ghost icon sm" aria-label="Previous stratum" disabled={run.step <= 0} onClick={() => run.setStep(run.step - 1)}><ChevronLeft size={14} /></button>
      <span className="small">Stratum {run.step + 1} of {Math.max(strata, 1)}</span>
      <button className="btn ghost icon sm" aria-label="Next stratum" disabled={run.step >= strata - 1} onClick={() => run.setStep(run.step + 1)}><ChevronRight size={14} /></button>
    </div>
  );
}

/** A run's model, tokens and time, as a line. */
function cost(run: RunCost): string {
  const tokens = run.totalTokens ?? (run.inputTokens !== undefined || run.outputTokens !== undefined ? (run.inputTokens ?? 0) + (run.outputTokens ?? 0) : undefined);
  return [run.model && `proposed by ${run.model}`, tokens !== undefined && `${tokens.toLocaleString()} tokens`, run.seconds !== undefined && `${run.seconds} s`].filter(Boolean).join(", ");
}

/** One document a mapping proposal reads, with what it is read as. */
function document(node: string, content: string, media: string, role: "SourceVocabulary" | "SampleSource", namespace = ""): Graph {
  return Graph.empty().edit((e) => {
    e.add(node, TYPE, iri(CST("ImportDocument")));
    e.add(node, CST("documentContent"), literal(content));
    e.add(node, CST("documentMediaType"), literal(media));
    e.add(node, CST("documentRole"), iri(CST(role)));
    if (namespace) e.add(node, CST("sourceNamespace"), literal(namespace));
  });
}

/** Has a language model propose a scheme from a source vocabulary, checked over the sample source when there is one, and adds
 * it to the mapping part as an unsaved edit. The deployment configures the model. */
function ProposePanel({ sample, onProposed }: { sample?: string; onProposed: (scheme?: string) => void }) {
  const studio = useStudio();
  const [file, setFile] = useState<{ name: string; text: string }>();
  const [namespace, setNamespace] = useState("");
  const [state, setState] = useState<"idle" | "running" | "failed" | "done">("idle");
  const [message, setMessage] = useState<string>();
  const signal = useUnmountSignal();
  const latest = useRef(studio);
  latest.current = studio;
  /** Adds the scheme a finished proposal proposed, or says why it did not. The job is the one just submitted or the one found running when the view opened. */
  const finish = useCallback((job: Job) => {
    if (job.status === "Failed") {
      setState("failed");
      setMessage(job.failure ?? "The proposal failed.");
      return;
    }
    const current = latest.current.model.state.configs.mapping!.current;
    const applied = applyArtefacts(job.artefacts, { mapping: current });
    if (applied.edits.mapping) latest.current.model.edit("mapping", () => applied.edits.mapping!);
    const errors = job.issues.filter((i) => i.severity === "Violation").length;
    setState("done");
    setMessage(`Proposed${errors ? `, with ${errors} ${errors === 1 ? "error" : "errors"} left` : ", and its check passed"}. Review each mapping, then save.`);
    onProposed(applied.edits.mapping?.ofType(MORK("MappingScheme")).find((s) => !current.has(s))?.value);
  }, [onProposed]);
  // A proposal started before the author left the workspace goes on in the store, and is waited for again here.
  useAttach(
    studio.id,
    (job) => job.kind === "Propose" && job.target === "MappingLanguageModelProposer",
    () => { setState("running"); setMessage(undefined); },
    finish,
  );
  const propose = async () => {
    const media = file && mediaTypeOf(file.name);
    if (!file || !media || media === "application/ld+json") {
      setState("failed");
      setMessage("Give the source vocabulary as Turtle or N-Triples.");
      return;
    }
    setState("running");
    setMessage(undefined);
    try {
      const id = studio.id;
      const source = document(`urn:lattice:studio:ws:${id}:import/1`, file.text, media, "SourceVocabulary", namespace.trim());
      const samples = sample ? document(`urn:lattice:studio:ws:${id}:import/2`, sample, "text/turtle", "SampleSource") : undefined;
      const current = studio.model.state.configs.mapping!.current;
      const body = [source, samples].reduce((g: Graph, d) => (d ? g.merge(d) : g), current);
      finish(await awaitJob(await api.submit(id, "propose", "mapping-language-model", body), signal()));
    } catch (error) {
      if (isAbort(error)) return;
      setState("failed");
      setMessage(error instanceof Error ? error.message : String(error));
    }
  };
  return (
    <>
      <h4>Propose with a language model</h4>
      <div style={{ padding: "0 14px 8px", display: "flex", flexDirection: "column", gap: 6 }}>
        <label className="btn sm" style={{ alignSelf: "flex-start" }}>
          {file ? file.name : "Source vocabulary"}
          <input type="file" accept=".ttl,.nt" hidden onChange={async (e) => {
            const f = e.target.files?.[0];
            if (f) setFile({ name: f.name, text: await f.text() });
          }} />
        </label>
        <input className="input mono small" placeholder="Its namespace, to read only its own terms" aria-label="Source namespace" value={namespace} onChange={(e) => setNamespace(e.target.value)} />
        <div className="row" style={{ gap: 6 }}>
          <button className="btn sm primary" disabled={!file || state === "running"} onClick={() => void propose()}>
            {state === "running" ? <Spinner size={12} /> : <Sparkles size={13} />} Propose
          </button>
          <span className="grow small muted" role="status">
            {state === "running" ? "The model is proposing, which takes minutes" : state === "failed" ? <span style={{ color: "var(--bad)" }}>{message}</span> : message ?? (sample ? "It is checked over the sample source." : "Give a sample source above to have it checked on data.")}
          </span>
        </div>
      </div>
    </>
  );
}

/** Accept, correct, reject or defer a proposed mapping, with a note, as a mork:MappingReview in the mapping part. */
function ReviewControls({ node, scheme, prefixes }: { node: MappingNode; scheme: Scheme; prefixes: Record<string, string> }) {
  const studio = useStudio();
  const [note, setNote] = useState("");
  const [correctedBy, setCorrectedBy] = useState("");
  const decide = (decision: "Accepted" | "Corrected" | "Rejected" | "Deferred") => {
    const graph = studio.model.state.configs.mapping!.current;
    const n = graph.subjects(MORK("reviewOf"), node.iri).length + 1;
    studio.model.edit("mapping", (g) => g.merge(reviewGraph(node.iri, decision, note, new Date().toISOString(), n, decision === "Corrected" && correctedBy ? correctedBy : undefined)));
    setNote("");
  };
  return (
    <div className="fields">
      <div className="field">
        <div className="label"><div className="name">Your review</div></div>
        <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
          <textarea className="small" rows={2} value={note} placeholder="Why, which the next proposal is told" aria-label="Review note" onChange={(e) => setNote(e.target.value)} />
          <select className="select small" value={correctedBy} onChange={(e) => setCorrectedBy(e.target.value)} aria-label="Corrected by">
            <option value="">Corrected by no mapping of the scheme</option>
            {scheme.mappings.filter((m) => m.iri !== node.iri).map((m) => (
              <option key={m.iri} value={m.iri}>{m.label} ({compact(m.iri, prefixes)})</option>
            ))}
          </select>
          <div className="row" style={{ gap: 6, flexWrap: "wrap" }}>
            {(["Accepted", "Corrected", "Rejected", "Deferred"] as const).map((d) => (
              <button key={d} className="btn sm" style={{ color: DECISION[d] }} onClick={() => decide(d)}>{d === "Accepted" ? "Accept" : d === "Corrected" ? "Correct" : d === "Rejected" ? "Reject" : "Defer"}</button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

/** Reads an RML mapping into a MORK scheme in the worker, and adds it to the mapping part as an unsaved edit, saying what
 * MORK could not read. Compiling the part writes it back as RML. */
function RmlImport({ onImported }: { onImported: (scheme?: string) => void }) {
  const studio = useStudio();
  const [state, setState] = useState<"idle" | "running" | "failed" | "done">("idle");
  const [message, setMessage] = useState<string>();
  const load = async (file?: File) => {
    if (!file) return;
    const media = /\.(rml|ttl)$/i.test(file.name) ? "text/turtle" : /\.nt$/i.test(file.name) ? "application/n-triples" : undefined;
    if (!media) {
      setState("failed");
      setMessage("Give the RML mapping as Turtle (.rml or .ttl) or N-Triples.");
      return;
    }
    setState("running");
    try {
      const current = studio.model.state.configs.mapping!.current;
      const body = current.merge(importDocument(studio.id, await file.text(), media, false));
      const job = await awaitJob(await api.submit(studio.id, "propose", "rml", body));
      if (job.status === "Failed") {
        setState("failed");
        setMessage(job.failure ?? "The import failed.");
        return;
      }
      const applied = applyArtefacts(job.artefacts, { mapping: current });
      if (applied.edits.mapping) studio.model.edit("mapping", () => applied.edits.mapping!);
      const unread = job.issues.filter((i) => i.severity === "Warning");
      setState("done");
      setMessage(unread.length ? `Imported. Not read: ${unread.map((i) => i.message).join("; ")}` : "Imported, every construct read. Review it, then save.");
      onImported(applied.edits.mapping?.ofType(MORK("MappingScheme")).find((s) => !current.has(s))?.value);
    } catch (error) {
      setState("failed");
      setMessage(error instanceof Error ? error.message : String(error));
    }
  };
  return (
    <>
      <h4>Import RML</h4>
      <div style={{ padding: "0 14px 8px", display: "flex", flexDirection: "column", gap: 6 }}>
        <div className="row" style={{ gap: 6 }}>
          <label className="btn sm">
            {state === "running" ? <Spinner size={12} /> : null} RML mapping
            <input type="file" accept=".rml,.ttl,.nt" hidden onChange={(e) => void load(e.target.files?.[0])} />
          </label>
          <span className="grow small muted" role="status">
            {state === "failed" ? <span style={{ color: "var(--bad)" }}>{message}</span> : message ?? "Read into a scheme here. Compile writes RML back."}
          </span>
        </div>
      </div>
    </>
  );
}

