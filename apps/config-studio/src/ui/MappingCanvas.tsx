// SPDX-License-Identifier: MPL-2.0
// Mapping mode's canvas, an editor for a scheme drawn with React Flow: each mapping a node, each source concept a node on the
// left, and links for each mapping's parent, its template and the concept it maps for. Dragging a link from a mapping to a
// mapping makes the first the second's parent, and from a source concept to a mapping says what the mapping maps for. A
// right click offers what fits where it lands. The canvas kit (src/canvas) draws it, lays it out and keeps the author's
// positions in this browser for the scheme, never in the graph, since where a node sits says nothing about what it maps.
// Each mapping's depth and row are its rank and order, and the source concepts are the rank before the first, as they always were.
// Its edges are routed by the kit like every canvas's, round the nodes they do not join, and keep the ids the edge menu reads.

import { useCallback, useMemo } from "react";
import { Handle, MarkerType, Position, type Connection, type Edge, type Node, type NodeProps } from "@xyflow/react";
import { compact, type Graph } from "@lattice/authoring-domain";
import { Canvas, RoutedEdge, type LayoutHints, type LayoutOptions, type MenuItem, type Point, type RoutedEdgeData } from "../canvas/kit";
import type { Issue } from "../rdf/report";
import { setParent, setSource, unlink, written, type MappingNode, type Scheme, type Slot } from "../rdf/mapping";

const slotId = (instantiation: string, slot: Slot) => `slot|${instantiation}|${slot.child}`;
const COLUMN = 280;
const ROW = 64;
const SOURCE_GAP = 40;
const LAYOUT: LayoutOptions = { direction: "LR", columnGap: COLUMN, rowGap: ROW };
const DECISION: Record<string, string> = { Accepted: "var(--ok)", Corrected: "var(--warn)", Rejected: "var(--bad)", Deferred: "var(--text-3)" };

type MappingData = { mapping: MappingNode; terms: string; note?: string; selected: boolean; count?: number; stale?: boolean };
type SourceData = { label: string; path: string };
type SlotData = { instantiation: string; slot: Slot; given?: string; warning?: string; givePath?: () => void; open: (node: string) => void };

function MappingBox({ data }: NodeProps<Node<MappingData>>) {
  const m = data.mapping;
  return (
    <div className="canvas-node" style={{ borderColor: data.selected ? "var(--accent)" : undefined, borderStyle: m.isTemplate || m.slot ? "dashed" : undefined }}>
      <Handle type="target" position={Position.Left} />
      {m.review && <span className="canvas-review" style={{ background: DECISION[m.review.decision] }} title={m.review.decision} />}
      <div className="row" style={{ gap: 6 }}>
        <strong className="grow" style={{ fontWeight: m.kind === "Datum" ? 650 : 500 }}>{m.label}</strong>
        {data.count !== undefined && (
          <span className="small" data-stale={data.stale ? "true" : undefined} title={data.stale ? "Counted by a run that is out of date" : undefined} style={{ color: data.count ? "var(--accent)" : "var(--text-3)", opacity: data.stale ? 0.5 : 1 }}>
            {data.count}
          </span>
        )}
      </div>
      <div className="small muted canvas-terms">{data.terms || (m.template ? "through its template" : "writes nothing")}</div>
      {m.slot && <div className="small canvas-terms" style={{ color: "var(--accent)" }}>A slot. Each instantiation gives its path.</div>}
      {data.note && <div className="small canvas-terms canvas-note" style={{ color: "var(--warn)" }}>{data.note}</div>}
      <Handle type="source" position={Position.Right} />
    </div>
  );
}

function SourceBox({ data }: NodeProps<Node<SourceData>>) {
  return (
    <div className="canvas-node canvas-source">
      <strong>{data.label}</strong>
      <div className="small muted mono canvas-terms">{data.path}</div>
      <Handle type="source" position={Position.Right} />
    </div>
  );
}

/** A child of a template that states no path, drawn under each instantiation that has not given it one, or with the child that stands for it. */
function SlotBox({ data }: NodeProps<Node<SlotData>>) {
  return (
    <div className="canvas-node canvas-slot" role="group" aria-label={`Slot ${data.slot.label}`} style={{ borderStyle: "dashed", borderColor: data.given ? undefined : "var(--warn)" }}>
      <Handle type="target" position={Position.Left} />
      <strong>{data.slot.label}</strong>
      <div className="small muted canvas-terms">{data.given ?? "A slot, its path given by each instantiation."}</div>
      {data.warning && <div className="small canvas-terms canvas-note" style={{ color: "var(--warn)" }} title={data.warning}>{data.warning}</div>}
      {data.givePath && (
        <button className="btn sm nodrag" aria-label={`Give a path for ${data.slot.label}`} onClick={(e) => { e.stopPropagation(); data.givePath!(); }}>Give a path</button>
      )}
    </div>
  );
}

const NODE_TYPES = { mapping: MappingBox, source: SourceBox, slot: SlotBox };
const EDGE_TYPES = { link: RoutedEdge };

/** The edge classes the stylesheet knows, around what an edge says. */
const ROUTED = (data: RoutedEdgeData): RoutedEdgeData => ({ ...data, className: "mapping-edge", labelClass: "canvas-edge-label" });

export function MappingCanvas(props: {
  workspace: string;
  scheme: Scheme;
  /** The mapping part, which a scheme of the part is edited in. A scheme held by a compile job's artefact has none and is read only. */
  graph?: Graph;
  prefixes: Record<string, string>;
  selected?: string;
  open: (node: string) => void;
  add?: (type: "Datum" | "DataMapping", parent?: string) => void;
  edit?: (change: (g: Graph) => Graph) => void;
  counts?: (mapping: string) => number | undefined;
  /** Whether the counts come from a run that is out of date. */
  countsStale?: boolean;
  /** Draws the scheme and nothing more: no link is dragged and no menu offers an edit. */
  readOnly?: boolean;
  /** What a mapping says under its name, in place of the terms it writes, for a scheme that is held without them. */
  describe?: (mapping: string) => string;
  /** What a mapping says on a line of its own under the terms it writes, such as what compiled from it and the review findings on it. */
  annotate?: (mapping: string) => string;
  /** The slots of each instantiation, drawn under it, and the compile's finding for one left empty. Giving a path is offered where `givePath` is. */
  slots?: Map<string, Slot[]>;
  slotWarning?: (instantiation: string, slot: Slot) => Issue | undefined;
  givePath?: (instantiation: string, slot: Slot) => void;
  /** The label of a child of the scheme, to say who gives a slot its path. */
  labelOf?: (node: string) => string;
}) {
  const { scheme, prefixes, selected } = props;
  const storageKey = `lattice-studio:mapping-canvas:${props.workspace}:${scheme.iri}`;

  const nodes = useMemo<Node[]>(() => {
    const at = { x: 0, y: 0 };
    const sources: Node[] = scheme.sources.map((s) => ({
      id: s.iri, type: "source", position: at, data: { label: s.label, path: s.path ?? s.representedAs.map((r) => compact(r, prefixes)).join(", ") },
    }));
    const mappings: Node[] = scheme.mappings.map((m) => ({
      id: m.iri, type: "mapping", position: at,
      data: { mapping: m, terms: props.describe ? props.describe(m.iri) : written(m, prefixes).map((w) => `${w.box} ${w.term}`).join("  "), note: props.annotate?.(m.iri) || undefined, selected: m.iri === selected, count: props.counts?.(m.iri), stale: props.countsStale },
    }));
    const slotNodes: Node[] = scheme.mappings.flatMap((m) =>
      (props.slots?.get(m.iri) ?? []).map((slot): Node => {
        const filler = slot.filledBy[0];
        const given = filler ? `Given by ${scheme.mappings.find((x) => x.iri === filler.node)?.label ?? props.labelOf?.(filler.node) ?? compact(filler.node, prefixes)}, by ${filler.by}` : undefined;
        const warning = filler ? undefined : props.slotWarning?.(m.iri, slot)?.message ?? "Left empty. The compile warns that nothing is written for it.";
        return {
          id: slotId(m.iri, slot), type: "slot", position: at,
          data: { instantiation: m.iri, slot, given, warning, open: props.open, givePath: !filler && props.givePath && !props.readOnly ? () => props.givePath!(m.iri, slot) : undefined },
        };
      }),
    );
    return [...sources, ...mappings, ...slotNodes];
  }, [scheme, prefixes, selected, props.counts, props.countsStale, props.describe, props.annotate, props.slots, props.slotWarning, props.givePath, props.readOnly]); // eslint-disable-line react-hooks/exhaustive-deps

  // The source concepts are the rank before the first, in the order the scheme lists them, and a mapping's rank is its depth and its order its row.
  const hints = useMemo<LayoutHints>(() => ({
    ...Object.fromEntries(scheme.sources.map((s, n) => [s.iri, { rank: -1, order: n }])),
    ...Object.fromEntries(scheme.mappings.map((m) => [m.iri, { rank: m.depth, order: m.row }])),
    // A slot is the rank after its instantiation, before the instantiation's own children, which follow its row.
    ...Object.fromEntries(scheme.mappings.flatMap((m) => (props.slots?.get(m.iri) ?? []).map((slot, n, all) => [slotId(m.iri, slot), { rank: m.depth + 1, order: m.row + (n + 1) / (all.length + 1) }]))),
  }), [scheme, props.slots]);
  // A source concept sits a little further left than a column, which leaves room for its links.
  const sourceIris = useMemo(() => new Set(scheme.sources.map((s) => s.iri)), [scheme]);
  const afterLayout = useCallback((positions: Map<string, Point>) => new Map([...positions].map(([id, p]) => [id, sourceIris.has(id) ? { x: p.x - SOURCE_GAP, y: p.y } : p])), [sourceIris]);

  const edges = useMemo<Edge[]>(() => {
    const ids = new Set(scheme.mappings.map((m) => m.iri));
    const named = new Map([...scheme.sources, ...scheme.mappings].map((n) => [n.iri, n.label]));
    const name = (iri: string) => named.get(iri) ?? compact(iri, prefixes);
    const out: Edge[] = [];
    for (const m of scheme.mappings) {
      if (m.parent && ids.has(m.parent)) out.push({ id: `parent|${m.iri}`, source: m.parent, target: m.iri, type: "link", markerEnd: { type: MarkerType.ArrowClosed }, data: ROUTED({ title: `${name(m.parent)} is the parent of ${m.label}` }) });
      if (m.template && ids.has(m.template)) out.push({ id: `template|${m.iri}`, source: m.template, target: m.iri, type: "link", style: { strokeDasharray: "5 4" }, data: ROUTED({ label: "template", title: `${name(m.template)} is the template of ${m.label}` }) });
      for (const slot of props.slots?.get(m.iri) ?? []) out.push({ id: `slot|${slotId(m.iri, slot)}`, source: m.iri, target: slotId(m.iri, slot), type: "link", style: { strokeDasharray: "2 3" }, data: ROUTED({ label: "slot", title: `${slot.label} is a slot of ${m.label}, given by each instantiation` }) });
      if (m.source && scheme.sources.some((s) => s.iri === m.source)) out.push({ id: `source|${m.iri}`, source: m.source, target: m.iri, type: "link", style: { strokeDasharray: "2 3" }, data: ROUTED({ title: `${m.label} maps for ${name(m.source)}` }) });
    }
    return out;
  }, [scheme, prefixes, props.slots]);

  /** A link from a mapping makes it the target's parent, and one from a source concept says what the target maps for. */
  const connect = (c: Connection) => {
    if (!c.source || !c.target || c.target.startsWith("slot|")) return;
    const isSource = scheme.sources.some((s) => s.iri === c.source);
    props.edit?.((g) => (isSource ? setSource(g, c.target!, c.source!) : setParent(g, c.target!, c.source!) ?? g));
  };

  const removeLink = (edge: Edge) => {
    const [kind, node] = edge.id.split("|") as ["parent" | "template" | "source", string];
    props.edit?.((g) => unlink(g, kind, node));
  };

  const nodeMenu = (node: Node): MenuItem[] | undefined => {
    if (node.type === "slot") {
      const data = node.data as SlotData;
      return props.givePath && !props.readOnly && data.slot.filledBy.length === 0 ? [{ label: "Give a path", run: () => props.givePath!(data.instantiation, data.slot) }] : undefined;
    }
    if (node.type !== "mapping") return;
    const m = (node.data as MappingData).mapping;
    return [
      { label: "Open in the editor", run: () => props.open(m.iri) },
      { label: "Add a child datum", run: () => props.add?.("Datum", m.iri) },
      { label: "Add a child data mapping", run: () => props.add?.("DataMapping", m.iri) },
      ...(m.parent ? [{ label: "Detach from its parent", run: () => removeLink({ id: `parent|${m.iri}`, source: m.parent!, target: m.iri }) }] : []),
      {
        label: "Delete the mapping", danger: true,
        run: () => window.confirm(`Delete ${m.label}? Links to it are removed too. You can undo this.`) && props.edit?.((g) => g.edit((e) => e.remove(m.iri))),
      },
    ];
  };

  return (
    <Canvas
      nodes={nodes}
      edges={edges}
      nodeTypes={NODE_TYPES}
      edgeTypes={EDGE_TYPES}
      routing
      hints={hints}
      options={LAYOUT}
      afterLayout={afterLayout}
      storageKey={storageKey}
      height={Math.max(420, Math.min(900, (scheme.mappings.length + 2) * 28))}
      defaultViewport={{ x: COLUMN + 60, y: 16, zoom: 0.85 }}
      onConnect={props.readOnly ? undefined : connect}
      onNodeClick={(n) => (n.type === "mapping" ? props.open(n.id) : n.type === "slot" && (n.data as SlotData).slot.filledBy[0] && props.open((n.data as SlotData).slot.filledBy[0].node))}
      nodeMenu={props.readOnly ? undefined : nodeMenu}
      edgeMenu={props.readOnly ? undefined : (edge) => edge.id.startsWith("slot|") ? undefined : [{ label: `Remove the ${edge.id.split("|")[0]} link`, run: () => removeLink(edge), danger: true }]}
      paneMenu={({ layOutAgain }) => [
        ...(props.readOnly ? [] : [{ label: "Add a root datum", run: () => props.add?.("Datum") }]),
        { label: "Lay the scheme out again", run: layOutAgain },
      ]}
    />
  );
}
