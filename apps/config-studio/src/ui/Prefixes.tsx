// SPDX-License-Identifier: MPL-2.0
// The prefixes a template library or a scheme declares with sh:declare, which the paths of its mappings are read with (SVA-Q88). A library
// is read with its own prefixes, whoever instantiates it, so a template's path means what its author wrote.

import { useState } from "react";
import { Plus, X } from "lucide-react";
import { addPrefix, prefixesOf, removePrefix } from "../rdf/mapping";
import type { Part } from "../state";
import { useStudio } from "./Workspace";

const PREFIX = /^[A-Za-z][A-Za-z0-9_-]*$/;
const ABSOLUTE = /^[a-z][a-z0-9+.-]*:\S+$/i;

export function PrefixesSection({ part, node }: { part: Part; node: string }) {
  const { model } = useStudio();
  const graph = model.state.configs[part]!.current;
  const declared = prefixesOf(graph, node);
  const [prefix, setPrefix] = useState("");
  const [namespace, setNamespace] = useState("");
  const taken = declared.some((p) => p.prefix === prefix.trim());
  const problem = prefix && !PREFIX.test(prefix.trim()) ? "A prefix is a name, such as src." : taken ? `${prefix.trim()} is already declared.` : namespace && !ABSOLUTE.test(namespace.trim()) ? "A namespace is an absolute IRI." : undefined;
  const ready = !!prefix.trim() && !!namespace.trim() && !problem;
  const add = () => {
    if (!ready) return;
    model.edit(part, (g) => addPrefix(g, node, prefix.trim(), namespace.trim()));
    setPrefix("");
    setNamespace("");
  };
  return (
    <div className="fields">
      <div className="field">
        <div className="label">
          <div className="name">Prefixes</div>
          <div className="prop">sh:declare</div>
        </div>
        <div>
          {declared.length === 0 && <div className="unset">None. The paths of its mappings are written with full IRIs.</div>}
          {declared.length > 0 && (
            <ul aria-label="Declared prefixes" style={{ listStyle: "none", margin: "0 0 8px", padding: 0 }}>
              {declared.map((p) => (
                <li key={p.prefix} className="row" style={{ gap: 8 }}>
                  <span className="mono">{p.prefix}:</span>
                  <span className="mono small grow" style={{ overflowWrap: "anywhere" }}>{p.namespace}</span>
                  <button className="btn ghost icon sm" aria-label={`Remove the prefix ${p.prefix}`} onClick={() => model.edit(part, (g) => removePrefix(g, node, p.prefix))}>
                    <X size={12} />
                  </button>
                </li>
              ))}
            </ul>
          )}
          <div className="row" style={{ gap: 6 }}>
            <input className="input mono" style={{ maxWidth: 96 }} placeholder="prefix" aria-label="New prefix" value={prefix} onChange={(e) => setPrefix(e.target.value)} onKeyDown={(e) => e.key === "Enter" && add()} />
            <input className="input mono grow" placeholder="http://example.org/ns#" aria-label="New prefix namespace" value={namespace} onChange={(e) => setNamespace(e.target.value)} onKeyDown={(e) => e.key === "Enter" && add()} />
            <button className="btn icon" aria-label="Declare the prefix" disabled={!ready} onClick={add}>
              <Plus size={14} />
            </button>
          </div>
          {problem && <div className="field-error warn" style={{ marginTop: 4 }}>{problem}</div>}
        </div>
      </div>
    </div>
  );
}
