// SPDX-License-Identifier: MPL-2.0
// The menus of the persistence canvas (SVA-P2). A place's menu offers the closed choices of the dimension that decided it, and a key claim's offers its parts, each a pick from what
// the shapes give. Each choice is one gesture of `persistence/canvasEdit.ts`, made with one `model.edit`, so one undo takes back everything it wrote. Where the profile that holds
// a value applies to other targets too, the menu asks once whether to change it for all of them or to override it for this one.

import { useState } from "react";
import { DAL, Graph, localName } from "@lattice/authoring-domain";
import {
  addKeyClaim, changeKeyClaim, claimedBy, describeClaim, keyOptions, labelOf, menuOf, refusalOf, removeKeyClaim, setEntry, KEY_DEFAULTS,
  type Context, type Gesture, type KeyClaim, type KeyContext, type MenuEntry, type Where,
} from "../persistence/canvasEdit";
import { targetLabel, type CanvasNode, type LandingPlaces, type LandingTarget, type Place } from "../persistence/landing";
import type { Baseline } from "../rdf/baseline";
import type { Option, Vocabulary } from "../rdf/vocabulary";
import { TermPicker } from "./Fields";
import { Modal } from "./kit";

/** Makes a gesture with one edit and answers why it made none. */
export type Apply = (gesture: (g: Graph) => Gesture) => string | undefined;

interface Common {
  doc: LandingPlaces;
  cfg: Graph;
  vocab: Vocabulary;
  baseline: Baseline;
  namespace: string;
  apply: Apply;
  onClose: () => void;
}

const SameTargets = (node: CanvasNode, doc: LandingPlaces): LandingTarget[] => doc.targets.filter((t) => (node.targets ?? []).includes(t.id));

/** The menu of a place: one section for each thing it offers, with the closed choices as buttons, a graph or a template as a field. */
export function PlaceMenu(props: Common & { node: CanvasNode }) {
  const place = props.node.place as Place;
  const targets = SameTargets(props.node, props.doc);
  const [chosen, setChosen] = useState(targets[0]?.id);
  const target = targets.find((t) => t.id === chosen) ?? targets[0];
  const [problem, setProblem] = useState<string>();
  const [asking, setAsking] = useState<{ entry: MenuEntry; value: string }>();
  if (!target) return null;
  const menu = menuOf(props.doc, target, place, props.cfg, props.vocab);
  const ctx: Context = { doc: props.doc, target, place, namespace: props.namespace, vocab: props.vocab };
  const make = (id: string, value: string | null, where?: Where) => {
    const why = props.apply((g) => setEntry(g, ctx, id, value, where));
    setProblem(why);
    setAsking(undefined);
  };
  const choose = (entry: MenuEntry, value: string | null) => {
    setProblem(undefined);
    if (entry.shared.length > 0 && entry.holder?.via === "winner") setAsking({ entry, value: value ?? "" });
    else make(entry.entry.id, value);
  };
  return (
    <Modal title={`Menu of ${place.label}`} subtitle={`${targetLabel(target)}, written to ${place.graph}`} onClose={props.onClose} footer={<button className="btn primary" onClick={props.onClose}>Close</button>}>
      {targets.length > 1 && (
        <label className="row small" style={{ gap: 6, marginBottom: 10 }}>
          For target
          <select className="select" aria-label="For target" value={target.id} onChange={(e) => (setChosen(e.target.value), setAsking(undefined), setProblem(undefined))}>
            {targets.map((t) => <option key={t.id} value={t.id}>{targetLabel(t)}</option>)}
          </select>
        </label>
      )}
      {menu?.entries.map((item) => (
        <section key={item.entry.id} className="edit-entry" aria-label={item.entry.title}>
          <div className="field-label">{item.entry.title}</div>
          <p className="small muted" style={{ margin: "0 0 6px" }}>
            {item.holder
              ? `${item.holder.via === "override" ? "Overridden by" : "Won by"} ${localName(item.holder.profile)}${item.holder.scopes.length ? `, through ${item.holder.scopes.map(localName).join(", ")}` : ""}.`
              : "No profile states it. The compiler's baseline default decided it."}
          </p>
          {item.entry.kind === "choice" ? (
            <div className="segmented" role="group" aria-label={item.entry.title}>
              {item.entry.options.map((o) => (
                <button key={o.iri} type="button" disabled={!item.holder} aria-pressed={item.current === o.iri} title={o.comment} onClick={() => choose(item, o.iri)}>{o.label}</button>
              ))}
              {item.entry.clearable && <button type="button" disabled={!item.holder} aria-pressed={item.holder !== null && item.current === null} onClick={() => choose(item, null)}>Not set</button>}
            </div>
          ) : (
            <TextEntry item={item} onSet={(value) => choose(item, value)} />
          )}
          {asking?.entry.entry.id === item.entry.id && (
            <div className="edit-shared" role="group" aria-label="This profile is shared">
              <p className="small" style={{ margin: "8px 0 6px" }}>
                <strong>{localName(item.holder!.profile)}</strong> also applies to {item.shared.map(targetLabel).join(", ")}.
              </p>
              <div className="row" style={{ gap: 8, flexWrap: "wrap" }}>
                <button className="btn" onClick={() => make(item.entry.id, asking.value === "" ? null : asking.value, "in-place")}>
                  Change it for every target it applies to ({[target, ...item.shared].map(targetLabel).join(", ")})
                </button>
                <button className="btn primary" onClick={() => make(item.entry.id, asking.value === "" ? null : asking.value, "override")}>
                  Override it for {targetLabel(target)} alone
                </button>
              </div>
            </div>
          )}
        </section>
      ))}
      {problem && <p role="alert" className="field-error" style={{ marginTop: 8 }}>{problem}</p>}
      {menu?.notes.map((n) => <p key={n} className="small muted">{n}</p>)}
      <p className="small muted" style={{ marginBottom: 0 }}>The canvas keeps showing the latest compilation. The new value is marked on this place until you compile.</p>
    </Modal>
  );
}

/** A graph or a template, checked as the shapes check it before it is set. */
function TextEntry({ item, onSet }: { item: MenuEntry; onSet: (value: string) => void }) {
  const [draft, setDraft] = useState(item.current ?? "");
  const [last, setLast] = useState(item.current);
  if (last !== item.current) {
    setLast(item.current);
    setDraft(item.current ?? "");
  }
  const why = draft === (item.current ?? "") ? undefined : refusalOf(item.entry, draft);
  return (
    <div>
      <div className="row" style={{ gap: 6 }}>
        <input className={`input mono${why ? " invalid" : ""}`} aria-label={item.entry.title} aria-invalid={why ? true : undefined} disabled={!item.holder} value={draft} onChange={(e) => setDraft(e.target.value)} onKeyDown={(e) => e.key === "Enter" && !why && draft !== (item.current ?? "") && onSet(draft.trim())} />
        <button className="btn sm" disabled={!item.holder || !!why || draft === (item.current ?? "")} onClick={() => onSet(draft.trim())}>Set</button>
      </div>
      {why && <div className="field-error">{why}</div>}
    </div>
  );
}

const asOptions = (options: Option[]) => options.map((o) => ({ iri: o.iri, label: o.label, group: "Properties" }));

/** A key claim's parts, each a pick from what the shapes and the root's boundary give. A new one is made by Add, and one that stands is changed by each control and removed. */
export function KeyClaimMenu(props: Common & { target: LandingTarget; constraint?: string; element: string }) {
  const { target, constraint } = props;
  const [problem, setProblem] = useState<string>();
  const ctx: KeyContext = { doc: props.doc, target, namespace: props.namespace, vocab: props.vocab, baseline: props.baseline, element: props.element };
  const options = keyOptions(props.baseline, props.vocab, target, { mergeRelation: constraint ? props.cfg.objects(constraint, DAL("mergeRelation")).length > 0 : false });
  const label = labelOf(props.baseline, props.vocab);
  const list = (c: string) => {
    const head = props.cfg.object(c, DAL("keyProperty"));
    return (head ? props.cfg.list(head) ?? [] : []).map((t) => t.value);
  };
  const standing = constraint !== undefined && props.cfg.has(constraint);
  const [draft, setDraft] = useState<KeyClaim>({ keyProperties: [], ...KEY_DEFAULTS });
  const now: KeyClaim = standing
    ? {
        keyProperties: list(constraint),
        scopeProperty: props.cfg.value(constraint, DAL("scopeProperty")),
        normalizePipeline: props.cfg.value(constraint, DAL("normalizePipeline")),
        onViolation: props.cfg.value(constraint, DAL("onViolation")),
        minEnforcementLevel: props.cfg.value(constraint, DAL("minEnforcementLevel")),
      }
    : draft;
  const set = (change: Partial<KeyClaim>) => {
    setProblem(undefined);
    if (!standing) return setDraft({ ...draft, ...change });
    setProblem(props.apply((g) => changeKeyClaim(g, ctx, constraint, change)));
  };
  const add = () => {
    const why = props.apply((g) => addKeyClaim(g, ctx, draft));
    setProblem(why);
    if (!why) props.onClose();
  };
  const remove = () => {
    const why = props.apply((g) => removeKeyClaim(g, ctx, constraint!));
    setProblem(why);
    if (!why) props.onClose();
  };
  const claimed = standing ? claimedBy(props.cfg, constraint!) : [];
  const select = (title: string, choices: Option[], value: string | undefined, key: "normalizePipeline" | "onViolation" | "minEnforcementLevel") => (
    <label className="row small" style={{ gap: 8, margin: "8px 0" }}>
      <span style={{ minWidth: 150 }}>{title}</span>
      <select className="select" aria-label={title} value={value ?? ""} onChange={(e) => set({ [key]: e.target.value })}>
        {value !== undefined && !choices.some((c) => c.iri === value) && <option value={value}>{localName(value)}</option>}
        {choices.map((c) => <option key={c.iri} value={c.iri}>{c.label}</option>)}
      </select>
    </label>
  );
  return (
    <Modal
      title={standing ? `Menu of the key claim ${props.cfg.value(constraint!, DAL("constraintId")) ?? localName(constraint!)}` : `Add a key claim to ${localName(target.aggregate.rootClass)}`}
      subtitle={standing ? describeClaim(props.cfg, constraint!, label) ?? undefined : `It applies through the class scope of ${targetLabel(target)}. Key properties and the scope property are the root's.`}
      onClose={props.onClose}
      footer={
        <>
          {standing && <button className="btn danger" onClick={remove}>Remove the key claim</button>}
          <span className="grow" />
          <button className="btn" onClick={props.onClose}>{standing ? "Close" : "Cancel"}</button>
          {!standing && <button className="btn primary" disabled={draft.keyProperties.length === 0} onClick={add}>Add the key claim</button>}
        </>
      }
    >
      <div className="field-label">Key properties</div>
      <TermPicker single={false} ordered selected={now.keyProperties} options={asOptions(options.properties)} placeholder="Pick the properties whose values make the key" onChange={(keyProperties) => set({ keyProperties })} />
      <div className="field-label" style={{ marginTop: 10 }}>Scope property</div>
      <TermPicker single selected={now.scopeProperty ? [now.scopeProperty] : []} options={asOptions(options.properties)} placeholder="Optional, the property that scopes uniqueness" onChange={(v) => set({ scopeProperty: v[0] })} />
      {standing && now.scopeProperty && <button className="btn ghost sm" onClick={() => set({ scopeProperty: undefined })}>No scope property</button>}
      {select("Normalisation", options.pipelines, now.normalizePipeline, "normalizePipeline")}
      {select("When a key is violated", options.violations, now.onViolation, "onViolation")}
      {select("Enforcement level", options.levels, now.minEnforcementLevel, "minEnforcementLevel")}
      {standing && claimed.length > 0 && <p className="small muted">{claimed.map(localName).join(", ")} claims it, so it cannot be removed while that identity profile stands.</p>}
      {problem && <p role="alert" className="field-error">{problem}</p>}
    </Modal>
  );
}

