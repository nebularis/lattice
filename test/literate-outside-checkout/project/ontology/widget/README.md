<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Widget — Description Logic Elements

The literate specification of an invented module, in the layout LATTICE's layers use.

---

## 1. Purpose and Scope

Widget names a made thing and its serial number. The project's [catalogue](../../repository-catalogue.md) lists it.

## 2. Namespace and Prefixes

| Document | Ontology IRI | Version IRI | Imports |
|---|---|---|---|
| `spec/widget.ttl` | <https://example.org/ontologies/widget> | <https://example.org/ontologies/widget/0.1.0> | |

| Prefix | Namespace |
|---|---|
| `wid:` | <https://example.org/ontologies/widget#> |

## 3. Extraction Contract

- Sections 1, 2 and 6 generate `spec/widget.ttl`.
- Extraction rewrites the class diagram (section 4) and the Axiom Index (6.7).

```toml repository-catalogue
[module]
kind = "standalone"
roles = ["spec"]

[module.extract]
spec = ["spec/widget.ttl"]
```

## 4. Overview

One class, `wid:Widget`, and one datatype property, `wid:serial`.

<!-- start: {"generated": "class-diagram"} -->

```mermaid
classDiagram
    class Widget {
        serial (xsd:string)
    }
```

<!-- end -->

## 5. Detailed Design

A widget has one serial number.

## 6. Description Logic Encoding

### 6.1 Classes

#### `wid:Widget`

**Definition.** A made thing with a serial number.

### 6.2 Object Properties

None.

### 6.3 Datatype Properties

#### `wid:serial`

**Definition.** The serial number of a widget.

**Domain.** `wid:Widget`

**Range.** `xsd:string`

**Characteristics.** functional

### 6.4 Individuals

None.

### 6.5 Disjointness and Keys

None.

### 6.6 Other Axioms

None.

### 6.7 Axiom Index

<!-- start: {"generated": "axiom-index"} -->

| Term | Kind | Summary |
|---|---|---|
| `wid:Widget` | Class |  |
| `wid:serial` | Datatype property | Domain `wid:Widget`. Range `xsd:string`. Functional. |

<!-- end -->

## 7. Shapes

None.

## 8. Examples

None.

## 9. Canonicalisation

Not applicable.

## 10. Formalisation

Not applicable.

## 11. Dependencies

None.

## 12. Release Notes

- **0.1.0**.
  - no effect. The first release.

## 13. Open Issues

None.
