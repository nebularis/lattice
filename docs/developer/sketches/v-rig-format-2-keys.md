<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# The rig format's next version, key by key

**Unit:** `v-rig`, prefix VR ([plan](../plans/v-rig.md), [status](../status/v-rig.md)). **Status:** drafted 2026-11-26, at the maintainer's request, outside any slice. It names keys and holds no content of any rig. VR-Q20 to VR-Q22 were answered on 2026-11-26 and VR-Q23 and VR-Q24 on 2026-11-27, (a) each. The rig's owner asked for keys on 2026-11-27, passed on by the maintainer, and the keys that answer them were added on 2026-12-03 with VR-Q25 to VR-Q28, answered that day. Nothing here is built.

## 1. What this is

The [list of what a rig states](v-rig-what-a-rig-states.md) names the facts. This sketch gives each fact a key, so that the next rig is written once (the list's order of work, step 3). The maintainer's answers of 2026-11-26 set its bounds. The placing history is in (VR-Q15), a rig holds insurance agreements only (VR-Q16), every row has a key whether or not a layer has a term for it (VR-Q17), and each event states when it became known (VR-Q18).

**What carries over from format 1.** The layout, a manifest that names documents, programme files and an events file. Every key is carried as a fact in one of three states (the plan's principles 3 and 6). Keys are tracked and tokens are not (VR-Q8), so this sketch names no token, and every token written below is an example. Front matter and body stay two views of one document (principle 7). A rig may still add keys of its own, which its extension maps.

**How a key is named.** For the fact a document states, in the word format 1 already uses where it has one, and never for the layer term the key maps to today. The list asks for facts and takes no side on the questions they serve, and a key named for a term would go stale when the term moves.

## 2. Seven rules that hold for every key

| | Rule | Written |
|---|---|---|
| R1 | **A fact is written bare or qualified.** The two forms state one fact, and the second adds what is said about it. Every key of format 1 keeps its meaning and its mapping (VR-Q20) | `limit: 1000000`, or `limit: {value: 1000000, unit: XCD}` |
| R2 | **An amount states its unit**, as the qualifier `unit`. A programme's `currency` stays a fact of the programme and never supplies the unit of an amount | `{value: 250000, unit: XCD}` |
| R3 | **A proportion is written as the document writes it.** A decimal where the document gives a decimal or a percentage, and `numerator` with `denominator` where it gives a fraction. The qualifier `of` names the whole it is a proportion of | `{value: 0.6, of: layer-limit}`, `{numerator: 1, denominator: 3, of: order}` |
| R4 | **An instant is a date and a time with its offset.** Where the document writes a bare date, the rig writes the bare date, and the file's `bare_dates` states the rule the document gives for it. Where the document gives no rule, `bare_dates` is listed as not known | `2027-01-01T00:01:00+00:00`, or `2027-01-01` with `bare_dates: {time: "00:01", zone: an-invented-zone}` |
| R5 | **A fact points at the provision that states it** with the qualifier `stated_in`, a record of the locator's own fields, `section`, `clause` and `row`, with `document` where the provision is in another document | `stated_in: {section: "4", clause: "4.2"}` |
| R6 | **Whatever another key refers to has an `id`**, unique in the rig. A reference is the id | `part_of: aggregate-a` |
| R7 | **A fact stated as not known is listed under `unknown`** on its carrier or its record, as an event lists one in format 1. A key left out is a fact not stated | `unknown: [signed]` |

## 3. The keys

Each table follows a section of the list, in its order. *On* says which file or record holds the key. *Was* says where the key stands in format 1. *Term* names a layer term the key could map to where one is known. An empty Term cell means the term was not looked up for this draft, which the slice that builds the mapping does through the index. *No term* is the list's own finding.

### 3.1 The rig's own files

| Key | On | Value | Was |
|---|---|---|---|
| `format_version` | manifest | `2` | format 1 |
| `parties` | manifest | the path of the parties file (VR-Q21) | new |
| `documents`, `programmes`, `events` | manifest | as format 1 | format 1 |
| `bare_dates` | a document, a programme file, the events file | `time`, `zone`, `stated_in` | new |

### 3.2 Identity, text and time (the list's 2.1)

| Key | On | Value | Was | Term |
|---|---|---|---|---|
| `agreement` | document | the id of the agreement the document belongs to. Several documents of one agreement share it | new | the persistent identity of Foundation |
| `dated` | document | the date of the document | new | no term |
| `effective` | document | the instant its terms take effect | new | |
| `forms` | document | a list of `form`, `edition`, `issued`, true or false, and `stated_in`, so that a form listed and never issued is a fact a run can see. Format 1's `form` and `edition` stay readable | `form` and `edition`, one each, not mapped | |
| `definitions` | document | a list of `word`, `stated_in` and `scope`, a section's id or nothing for the whole agreement | new | `ins:Definition`, and TD-183 |

A reference from one provision to another stays in the body, where the tool already finds it.

### 3.3 Parties and their capacities (2.2)

| Key | On | Value | Was | Term |
|---|---|---|---|---|
| `parties` | parties file | a list of `id`, `name` and `kind` | new. Format 1 names a party by a string | `pty:Actor` |
| `kind` | a party of the parties file | a token for what the party is, one of `natural-person`, `organisation` and `body-of-persons`. Never a capacity, which stays on a document's `parties` (VR-Q25) | new | `pty:Actor`'s kinds |
| `members` | a party whose `kind` is `body-of-persons` | a list of ids of the parties it is made of (VR-Q26) | new | |
| `known_within` | a party of the parties file | a list of ids of documents and programmes within which the party has this id and no other (VR-Q24) | new | |
| `maybe_same_as` | a party of the parties file | a list of `party`, the id of a party it may be, where the rig's writer cannot tell (VR-Q24), and `ground`. A bare id stays readable, by rule R1, and states a doubt whose ground is not stated | new | |
| `ground` | an entry of `maybe_same_as` | a token for why the writer doubts, one of `spelling`, `stated-in-a-document` and `other`, or listed as not known (VR-Q26) | new | |
| `parties` | document | a list of `party`, `capacity` and `stated_in` | new | `pty:RoleOccupancy`, `pty:inRole` |
| `composition` | document | a token, for example each for its own share or bound together, with `stated_in` | new | `pty:hasCompositionRule` |
| `authorities` | document | a list of `holder`, `for`, `act`, `subject`, `bounds` and `stated_in` | new | Ensemble's K8, not built |
| `reserved` | document | a list of `party`, `matter` and `stated_in`, for what a member keeps for itself | new | Ensemble's K8, not built |

Two rules follow, each a check a tool can run (VR-Q26).

- **A natural person has an identity within one document only.** A party whose `kind` is `natural-person` and whose `known_within` lists a programme, or more than one document, is reported.
- **Every party of the parties file is bound by something.** A party that no document's `parties`, no layer's `insurers` and no `members` names is reported, since the format cannot otherwise tell a party from a string that was given an id.

A capacity that says only that a party was mentioned is no capacity. A rig's writer lists the capacity as not known, by rule R7.

### 3.4 Amounts and units (2.3)

| Key | On | Value | Was | Term |
|---|---|---|---|---|
| `unit` | every amount | a token | on the programme only, not mapped | `qnt:Unit` |
| `units` | programme | a list of `unit` and `smallest`, the smallest amount settled | new | |
| `of` | every proportion | a token or an id, for example the limit, the loss or the order | new | |
| `conversion` | document | a list of `from`, `to`, `rate` or `rate_source`, `fixed_at` and `stated_in` | new | `qnt:Conversion` |

### 3.5 The agreement and its terms (2.4)

| Key | On | Value | Was | Term |
|---|---|---|---|---|
| `period` | document | two instants, with `stated_in` | on the programme only | `fnd:hasTemporalScope` |
| `ends_on`, a qualifier of `period` | document | a token for an event, where the period closes at the earlier of its last instant and that event | new | |
| `sections` | document | a list of `id`, `covers` and `stated_in`, the heading's locator | new | `ins:Sectioning` |
| `follows_form_of` | document | as format 1, qualified by `as`, by edition or as changed from time to time, and by `condition`, with `stated_in` | not mapped | incorporation in Instrument |
| `follow_form_exceptions` | document | a list of pointers | not mapped | |
| `own_terms_prevail` | document | a token, with `stated_in` | new | |
| `changes` | the document that states the change | a list of `id`, `agreement`, `dated`, `effective`, `terms`, `agreed_by` and `stated_in`. Each of `terms` names what it changes by id or by key, with the value before and after. Each of `agreed_by` names a `party` and the parties it agreed `for` | new | `ins:Amendment`, `ldg:Supersession` |
| `governing_law` | document | as format 1 | not mapped | |

### 3.6 What each agreement does alone (2.5, and the dates sketch's 3.1)

Each key sits on a record of `sections`, or on the document where the agreement has no sections.

| Key | Value | Was | Term |
|---|---|---|---|
| `trigger` | a token, for example occurrence or claims made, with `stated_in` | for the whole agreement, not mapped | no term (`cover-basis`) |
| `retroactive_date` | an instant | not mapped | no term |
| `prior_date` | an instant before which matters already pending or already told are outside the cover. A different fact from `retroactive_date` | new | no term |
| `extended_reporting` | a list of `kind`, automatic or optional, `length`, `opens_on`, a token for the act that opens it, `adds_to_limit`, true or false, and `stated_in`. A bare length stays readable | new | no term |
| `one_loss` | a token, for example one cause or a span of hours, with `span` and `stated_in` | new | |
| `across_periods`, a qualifier of `one_loss` | true or false, with `belongs_to`, a token for the period the one loss then falls in | new | |
| `retention` | an amount, with `counts_towards`, a list of limit ids, and `stated_in` | new | |
| `each`, `condition` and `rule`, qualifiers of `retention` | `each` is a list of tokens, as on a limit. `condition` is a list of `when`, a token for an event, and `then`, a token or an amount for what the retention becomes. `rule` is a record for an amount given by rule, as on a limit (section 3.7) | new | |
| `borne_above_retention` | a proportion of loss the covered party bears above the retention, with `up_to`, an amount of loss, `reduces_limit`, true or false, and `stated_in` | new | |
| `waiting_period` | a length of time at the start of a loss for which nothing is paid, with `stated_in` | new | no term |
| `on_refusal` | a token, for what follows where a request is turned away in whole or in part, with `stated_in` | new | BHL-Q1 is open |
| `reporting` | a list of `id`, `what`, `to`, `every`, `due_within`, `specification`, `correction`, by a later entry or by replacing what was reported, `against`, a limit's id, and `stated_in` | new | no term |
| `notice` | a list of `what`, `to`, `within`, a length of time, `shortened_by`, a threshold and the shorter length, `condition_of_cover`, true or false, and `stated_in`. A different fact from `reporting`, which carries figures a party owes, and from an event's `notified_at` | new | no term |
| `territory` | a list of `of`, one of the act, the loss and the proceedings, `where`, a token, and `stated_in` | new | no term |
| `allocation` | a token for how one loss is divided where only part of it is covered or where it falls under more than one limit, with `decided_by`, a token for what decides it where the parties differ, and `stated_in` | new | |
| `settlement_refused` | a token for what follows where a covered party turns down a settlement its insurer advises, with `still_borne`, the proportion of later loss the insurer still bears, and `stated_in` | new | |
| `joins_by_rule` | a list of `joins` or `leaves`, `rule`, a token, `threshold`, `within`, a length of time, and `stated_in`, for a party that comes under the cover or leaves it during the period | new | |
| `premium` | an amount, with `for`, `due`, an instant or a list of instants, and `stated_in`. Where the agreement states how the amount is arrived at, `basis`, a token for the quantity it is measured on, `rate`, a proportion or an amount for each unit of the basis, `minimum`, `deposit`, and `adjusted`, a record of `on`, a token for the event, and `by`, a token for the rule. Only what the agreement writes (VR-Q28) | new | no term |

### 3.7 Limits as accounts (2.6)

The agreement's own limit stays `limit`, qualified. Every other limit, sublimit or aggregate is a record of `limits`, a new list on the document. Each key below is a qualifier of `limit` or a key of such a record.

| Key | Value | Term |
|---|---|---|
| `id`, `value`, `unit` | rules R6 and R2 | `ldg:statedAmount`, `ldg:unitOfAccount` |
| `rule` | where the amount is given by rule and not as a figure, a record of `greater_of` or `lesser_of`, a list of amounts and proportions, each proportion with `of`, and `cap`, an amount | |
| `section` | the id of the section it belongs to | |
| `part_of`, `in_addition_to` | a limit's id. One of the two, or neither | `ldg:partOf` |
| `each` | a list of tokens, for example each insured, each place or each loss | `ldg:keyDimension` |
| `period`, `renews`, `closes` | two instants, a token and a token | `ldg:periodRecurrence`, `ldg:resetRecurrence`, `ldg:closingRecurrence` |
| `restoration` | `to`, an amount, `by`, a list of tokens for the kinds of credit, `times`, `condition` and `stated_in` | `ldg:creditCeiling`, `ldg:restoredBy` |
| `counts`, `beside` | lists of tokens, for what counts against the limit and what is paid beside it | `ldg:countsPurpose` |
| `competing` | `rule`, `rounding`, `odd_unit`, `order`, `equal_rank`, `unplaced`, `unplaced_to`, `mixed_purposes` and `stated_in` | `ldg:MergePolicy` and its eleven properties |
| `held_for` | a list of `rank` and an amount | no term |
| `below_drawn` | on a record of `changes`, a token for whether a later amount below what is drawn is allowed and what follows | `ldg:admitsStatedBelowDrawn` |

### 3.8 Relations between agreements (2.7)

Ensemble is not built, so every key here is one a layer has no term for, except where the Term column says otherwise.

| Kind | Key | On | Value | Was |
|---|---|---|---|---|
| K1 | `under` | document | the id of the agreement this one is made under. Term: `ins:boundUnder` | new |
| K1 | `follows_form_of` | document | section 3.5 | not mapped |
| K2 | `exhaustion` | document | as format 1, a reading, qualified by `read_at` and `stated_in` | a reading |
| K2 | `underlying` | document | a list of `value`, an agreement's id, `limit`, the amount the document believes it has, and `stated_in` | a list of ids, not mapped |
| K2 | `underlying_shortfall` | document | a token, for what follows where an agreement beneath pays less than it states or cannot pay, with `stated_in` | new |
| K2 | `drop_down` | document | as format 1, a reading, qualified by `stated_in` | a reading |
| K2 | `retention`, a qualifier of `drop_down` | document | the amount borne once the agreement has dropped down | new |
| K3 | `payment_order`, `recovery_order` | programme, and a document that states one | a list of agreement ids, with `stated_in` on a document | new |
| K4 | `insurers` | a layer of the programme, and a document in no layer | section 3.9 | read in part |
| K5 | `one_agreement_for` | the master's document | a list of tokens, the purposes. Each member names the master with `under` | new |
| K6 | `shared_limits` | programme | a list of `limit`, `owner` and `drawn_by`, a list of agreement ids | new |
| K7 | `other_cover` | document | a token, for what the agreement says of other cover, with `stated_in` | new |
| K8 | `authorities`, `reserved` | document | section 3.3 | new |
| membership | `membership` | programme | a token, with `stated_in` | new |
| succession | `replaces` | the later document | the id of the agreement replaced, qualified by `act` and `stated_in` | new |
| visibility | `restricted` | document | a list of `terms`, a pointer, and `readable_by`, a list of party ids | new |

### 3.9 The programme and its placing (2.8)

| Key | On | Value | Was | Term |
|---|---|---|---|---|
| `layers`, `layer`, `position`, `document`, `documents` | programme | as format 1 | read in part | |
| `attachment` | a layer, a document | an amount, qualified by `basis`, the sum of the limits beneath or an amount of its own, and `stated_in` | the value is read | |
| `attachment_chained` | programme | as format 1 | not mapped | |
| `insurers` | a layer, and a document in no layer | a list of the keys below. On a document it is the same list, for several parties each bound for a line on one agreement | format 1, on a layer only | `pty:GroupMembership` |
| `party` | an insurer | a party's id. Format 1's `name` stays readable | new | `pty:occupiedBy` |
| `role`, `document` | an insurer | as format 1 | read | `pty:inRole` |
| `written`, `signed` | an insurer | a proportion each. Format 1's `share` stays readable | new | `pty:outwardShare` for one of them, and signed shares are Ensemble's |
| `limit` | an insurer | the line's own amount, beside its shares | new | |
| `signing` | an insurer | a pointer to the provision that signs the line | new | |
| `to_stand` | an insurer | true or false | new | |
| `states` | an insurer | a list of `state`, for example offered, written, signed or in force, `at`, `recorded_at` and `for`, a list of party ids | new | PDD-11 is open |

A market's answer to a request is a document of its own kind, with these keys beside the ones any document has.

| Key | Value | Term |
|---|---|---|
| `responds_to` | the id of the request or of the layer | |
| `standing` | a list of `aspect`, one of commitment, precision and completeness, `value`, `scope`, the whole response or a key of it, and `stated_in`. An aspect the market does not state is left out, which is the third state of a fact (STD-344) | the programme module, not built |

### 3.10 Events (2.9, and the dates sketch's 3.2)

| Key | Value | Was | Term |
|---|---|---|---|
| `id`, `programme`, `summary`, `facts`, `unknown` | as format 1 | format 1 | |
| `kind` | a token, for example a loss, a payment, a recovery, a reinstatement, a return, a report or a correction | new. Every event is a loss in format 1 | `icm:LossEvent` for one kind |
| `effective_at` | the instant it took effect | a key of `facts`, the rig's own | `ldg:effectivePosition` |
| `recorded_at` | the instant it became known | new. The file's order is the only order | `ldg:recordedPosition` |
| `notified_at` | an instant | the rig's own | no term |
| `act_at` | the instant of the act a demand alleges | new | no term |
| `claimed_at` | the instant a demand was first made | new | no term |
| `established` | a record of `by`, a token for what found a sum owed, `at`, an instant, and an amount | new | no term |
| `related_to` | the id of an earlier event this one is one loss with, with `basis`, a token | new | |
| `agreement`, `section`, `limit` | ids | new | |
| `peril`, `place` | tokens | new | `icm:peril` |
| `parts` | a list of `part`, for example paid, reserved, a sum demanded or costs incurred, an amount, `by`, a party's id, and `at` | one amount, not mapped | |
| `credit_kind` | a token, on a recovery, a reinstatement or a return | new | `ldg:creditKind` |
| `corrects` | the id of the event a correction corrects | new | |
| `reported_for` | two instants, the period a report is for | new | no term |

`act_at` and `claimed_at` are what `trigger`, `retroactive_date` and `prior_date` are read against. `established` is what one reading of `exhaustion` is read against.

## 4. An invented fragment

Every name and value below is invented for this sketch, in the manner of the synthetic mini-rig.

```yaml
# documents/xs1-001.md, front matter
id: xs1-001
agreement: agr-xs1
kind: policy
dated: 2026-12-18
period: {value: [2027-01-01, 2027-12-31], stated_in: {section: "1", row: "3"}}
bare_dates: {time: "00:01", zone: an-invented-zone, stated_in: {section: "1", row: "3"}}
limit: {id: xs1-limit, value: 2000000, unit: XCD, stated_in: {section: "1", row: "5"}}
limits:
  - id: xs1-costs
    value: 250000
    unit: XCD
    part_of: xs1-limit
    counts: [an-invented-purpose]
    stated_in: {section: "3", clause: "3.4"}
attachment: {value: 1000000, unit: XCD, basis: sum-of-underlying}
underlying:
  - {value: agr-prim, limit: {value: 1000000, unit: XCD}, stated_in: {section: "7", row: "1"}}
exhaustion: {value: payment-by-insurer, read_at: date-of-payment, stated_in: {section: "2", clause: "2.1"}}
unknown: [governing_law]
```

```yaml
# programmes/prog-001.yaml, one insurer of one layer
- party: insurer-three
  role: lead
  document: xs2-001
  written: {numerator: 2, denominator: 3, of: order}
  signed: {value: 0.6, of: layer-limit}
  to_stand: false
  states:
    - {state: written, at: 2026-12-01T10:00:00+00:00, recorded_at: 2026-12-01T10:00:00+00:00}
    - {state: signed, at: 2026-12-15T16:30:00+00:00, recorded_at: 2026-12-16T09:00:00+00:00}
```

```yaml
# events.yaml, a recovery that took effect before it became known
- id: ev-004
  kind: recovery
  programme: prog-001
  agreement: agr-prim
  limit: prim-limit
  effective_at: 2027-05-02T00:00:00+00:00
  recorded_at: 2027-09-30T12:00:00+00:00
  credit_kind: recovery-from-a-third-party
  parts:
    - {part: paid, value: 150000, unit: XCD, by: third-party-one, at: 2027-09-28T00:00:00+00:00}
```

## 5. What the tool, the scheme and the module owe

None of it is built. The lifter already carries a nested mapping as a record with a fact for each key, so most of format 2 needs a mapping row and no code (principle 6).

| What | Where | Size |
|---|---|---|
| the tool accepts `format_version: 2`, and the run record names it | `rig.py` | one line |
| rule R1, a fact written `{value: ...}` is the fact its bare form states, with qualifiers | `lift.py` | small, and VR-Q20 |
| rule R7, `unknown` on every carrier and record | `lift.py` | small |
| the parties file | `rig.py` | small, and VR-Q21 |
| `maybe_same_as` read as a list of records, with a bare id still read | `lift.py` | small, and VR-Q26 |
| the two rules of section 3.3, a natural person listed beyond one document and a party bound by nothing, each a finding | `lift.py` | small, and VR-Q26 |
| a party declared for the rig carried in the representation, which has a carrier for a document, a programme and an event and none for a party | the module and `lift.py` | VR-Q23 |
| an id of a party, an agreement, a limit, a section or an event resolves, as the id of a document does today | `lift.py` | small |
| rule R5, a pointer resolves to the body node at that locator, and one that resolves to nothing is an unresolved reference | `lift.py` | small |
| the keys of format 2 declared once, each with the fact it carries in generic words, so a run tells a key with no term from a key it does not know | the scheme and one property of the module | VR-Q22 |
| a mapping row for each key whose Term cell names a term | the tracked scheme | the larger part |
| a synthetic rig of format 2 beside the mini-rig, which stays as it is for the tests of format 1, holding the fourteen cases of the list's section 3 in small, and a body of persons with its members, a doubtful pair with a ground, a party bound by nothing and a natural person listed within a programme | the tool's tests | the largest part |

The competency questions do not change. A question that returns no row on a rig of format 1 because the format has no key for the fact can return one.

## 6. Questions for the maintainer

**VR-Q20. How a fact gains qualifiers.** A limit needs its unit and its provision, and format 1 writes it as a bare number that the scheme maps. (a) Rule R1, the lifter reads `{value: ...}` as the same fact with qualifiers. One mapping row serves both forms, and a rig of format 1 is a rig of format 2 with the version changed. It costs a rule in the lifter, and one reserved key, `value`. (b) No rule in the lifter. A qualified fact is a record, and the scheme reads it by a path, so each key that may be written both ways has two mapping rows. (c) Format 2 forbids the bare form of the keys that take qualifiers. One row each, a second tracked scheme, and the two formats share only their names. *Leaning (a).* The present rig stays a baseline at format 1, and under (a) its keys and the next rig's are the same keys, so two runs compare key by key. Answered 2026-11-26, (a), now the addendum of 2026-11-26 to [ADR-A153](../../architecture/decisions/ADR-A153-verification-rig-module.md). Decided by the maintainer. The module's constraint on a fact's three states already admits a value beside an item, as its shape is written, so the qualifiers are carried as a record on the fact. The slice that builds it shows that with an example graph first.

**VR-Q21. Where parties are declared.** (a) One file for the rig, named by the manifest, so a party in two programmes is one party. A small change to the reader. (b) A list in each programme file, with no change to the reader, and a party in two programmes declared twice under one id. *Leaning (a).* The rows on who owns a limit and whose a line is turn on one party being one node. Answered 2026-11-26, (a), now the addendum of 2026-11-26 to ADR-A153. Decided by the maintainer. The question put the cost as a small change to the reader and left out the representation's side, which is VR-Q23.

**VR-Q22. Where the keys of format 2 are declared.** The answer to VR-Q17 has the findings a missing term produces listed once, by row, which the tool can do only if it knows which keys the format has. (a) In the tracked scheme, each key declared with the row of the list it carries, as the scheme declares its reading keys today. A run then reports three things apart: a key mapped, a key of the format with no term, and a key the format does not know. It adds one property to the module, which is an addendum to its decision record and moves its version at the merge. (b) Nowhere. Every key without a mapping stays an unmapped key, and the rig's owner tells the two apart by this sketch. *Leaning (a).* The second kind is expected by design and the third is the one worth a reader's time. Answered 2026-11-26, (a), now the addendum of 2026-11-26 to ADR-A153. Decided by the maintainer. One correction to the question as it was put. The tracked scheme is a published document and cannot point at a row of a working document, so a key is declared with a statement of the fact it carries, in generic words, and the list keeps its rows to itself.

**VR-Q23. How a party declared for the rig is carried in the representation.** The module has a carrier for a document, a programme and an event, each with the id the rig gives it, and a record for whatever a fact holds. A party declared once for the rig is none of these. (a) A class for a party, a carrier with the rig's id for it, as an event is. One class and one generic word, and the module's version moves with the property VR-Q22 adds. (b) One class for anything a rig declares at its own level, with the kind as a token, so that a later file of the same sort, for example the units a rig settles in, adds no class. It costs a token that a mapping must read before it knows what it holds. (c) No carrier of its own. The lifter copies each party into the programmes that name it, as a record, which needs no class and gives back what VR-Q21 (a) was chosen to avoid, one party as several nodes. *Leaning (a).* Party is a word as generic as programme, a second file of the sort is a guess today, and (b) can still replace (a) before the module's first release that carries either. Answered 2026-11-27, (a), now the addendum of 2026-11-27 on a party as a carrier to ADR-A153. Decided by the maintainer. A party's locator names the parties file, as an event's names the events file.

**VR-Q24. How a rig states what it knows of a party's identity.** The answer to VR-Q21 has a party declared once, so that one party is one node. A rig's writer does not always know that. Two mentions in two documents may be one party or two, and a rig that gives them one id, or two, states more than its writer knows. Nothing in the draft lets a rig say so, and a question that counts the parties to a layer, or asks whose a line is, then answers with a confidence the rig does not have. A fact has three states (the plan's principle 3), and whether two parties are one is a fact. The options follow the drawing. Answered 2026-11-27, (a), now the addendum of 2026-11-27 on a party's identity to ADR-A153. Decided by the maintainer.

```mermaid
flowchart LR
  subgraph P1["programme one"]
    A["party-01"]
    B["party-02"]
    C["party-03"]
  end
  subgraph P2["programme two"]
    D["party-04"]
    E["party-05"]
  end
  B -. "maybe the same" .- C
  A -. "not stated" .- D
```

(a) Two keys on a party of the parties file. `known_within` lists the documents and programmes within which the party has this id and no other, so that two ids listed for one of them are two parties there. `maybe_same_as` lists the parties it may be, where the writer cannot tell. Across carriers no party lists, sameness is not stated, and no mapping may take two ids for two parties. In the drawing, the three parties of programme one each list it, two of them name each other as doubtful, and nothing is stated between the programmes. A writer who knows two ids are one party gives them one id, so the format needs no key for that. (b) `known_within` alone. A doubtful pair within one programme stays two parties and nothing says so. One key fewer, and the commonest doubt, one party written two ways, is silently counted twice. (c) No statement of where identity holds. Every pair of ids is taken as not known to be distinct until the rig states `distinct_from`, which is the honest default and costs a statement for each pair, 21 for the seven parties of one small programme and 1,225 for fifty, against seven and fifty entries under (a). *Leaning (a).* It states what is known in the fewest lines, the doubt is a fact a question can report beside its answer, and both keys are carried by what VR-10 already builds, since each is a list of ids.

Under any option a party's `name` is never required, and a rig may list it as not known. A natural person may be given an identity within one document only, which `known_within` states without a key of its own. A question that counts parties or joins on one then says which of its rows rest on a doubtful pair or cross a carrier no party lists, which is VR-12's to write.

**VR-Q25. What a party's `kind` states.** Section 3.3 gave `kind` on a party of the parties file no meaning and no set of values. One party acts in several capacities across agreements, so a capacity written as a kind would split the party or describe it wrongly. (a) `kind` states what the party is, a natural person, an organisation or a body of persons, and capacity stays on a document's `parties`. (b) `kind` is removed, and nothing says what a party is. *Leaning (a).* Answered 2026-12-03, (a). Decided by the maintainer.

**VR-Q26. What a rig states about a party beyond its id.** Three additions, each of which may be taken alone. `members` lists the parties a body of persons is made of. A party of the parties file must be bound by a document, a layer or a body, or it is reported. An entry of `maybe_same_as` carries a `ground`, (a) from a closed set that names spelling, (b) as free text, or (c) not at all. *Leaning all three, and (a).* A doubt drawn from spelling alone otherwise reads the same as a doubt with a ground in a document, and a question about parties can then say which of its rows rest on spelling. Answered 2026-12-03, all three, and (a). Decided by the maintainer.

**VR-Q27. Whether a document that summarises or evidences an agreement is in a rig.** VR-Q16 has a rig hold agreements only. A summary that differs from what it summarises is a case worth keeping. (a) Out of scope. (b) A document of a kind of its own, with `describes`, the agreement's id, and nothing in it a term of the agreement, which prevails. (c) A fact listed on the agreement. *Leaning (b), after VR-10 to VR-12.* Answered 2026-12-03, (b). Decided by the maintainer. Its keys are not drafted here, and no slice carries it yet.

**VR-Q28. Whether a rig states the premium an agreement writes.** (a) Out of scope by design. (b) The amount, what it is for and when it is due. (c) Those, and how the agreement says the amount is arrived at, its basis, rate, minimum, deposit and adjustment. Answered 2026-12-03, (c). Decided by the maintainer. A rig is invented, so what it states is the structure an agreement can have, and it names no agreement and no party.

## 7. Order of work

1. The maintainer's answers to VR-Q20 to VR-Q22, given on 2026-11-26, and to VR-Q23 and VR-Q24, given on 2026-11-27.
2. This draft goes to the rig's owner through the maintainer, who may ask for a key (the [protocol](../notes/rig-run-protocol.md), section 3). The owner asked on 2026-11-27, and the keys added on 2026-12-03 answer the requests, with VR-Q25 to VR-Q28.
3. What section 5 lists is built as VR-10 to VR-12 of the [plan](../plans/v-rig.md), with the synthetic rig of format 2 begun first.
4. The rig is written once, to the list and to these keys.
