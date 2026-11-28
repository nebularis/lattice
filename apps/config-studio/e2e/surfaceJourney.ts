// SPDX-License-Identifier: MPL-2.0
// The surface simulator's journeys over the facility sample (SVA-S3), shared by the unit test that builds their requests and by the Playwright journeys that type them, so that both
// mean the same moves. Each chain starts from the world file of the facility sample and makes its moves one after another, a write the persistence simulator takes or an edit by
// hand. The frames the fake service gives for each request are in fixtures/surface-simulator-journey.json, which the workers' own tests write from what the workers do with the
// requests, the run worker for a persistence and a surface step (SurfaceSimulatorJourneyTest) and the studio's Python worker for a projection step
// (test_config_studio_surface_simulator_journey.py). The browser builds each request from the frames of the move before it, as the panes do.

import { EX, ROOT } from "./journey";

export const FIXTURE = "fixtures/surface-simulator-journey.json";
/** The world file, from the e2e directory. */
export const WORLD_FILE = "../../../contracts/config-studio/samples/facility-world.trig";

export const DRAWDOWN = `${ROOT}-drawdown-1`;
export const BRANCH_ROOT = `${EX}branch-hamburg`;

/**
 * The facility of the journeys' first chain, given as Turtle in the persistence pane. The form the facility's boundary shape gives has no `drawnUnder` for its drawdown and no booking
 * branch code, which the promotion's read path and the join read, so the object is typed. It is booked at LDN, a branch the world holds.
 */
export const ACCEPTANCE_FACILITY = `@prefix ex: <${EX}> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
ex:facility-1 a ex:Facility ; ex:facilityReference "FAC-2026-001" ; ex:commitment 120000000.0 ; ex:margin 3.25 ; ex:arrangedBy ex:branch-london ; ex:borrower ex:acme-foods ;
    ex:lender ex:lender-north , ex:lender-south ; ex:bookingBranchCode "LDN" ; ex:hasDrawdown ex:facility-1-drawdown-1 .
ex:facility-1-drawdown-1 a ex:Drawdown ; ex:drawnUnder ex:facility-1 ; ex:drawnAmount 40000000.0 ; ex:drawdownDate "2026-03-15"^^xsd:date .`;

/** A facility given as Turtle, booked at a branch code the world holds no branch for. */
export const BOOKED_FACILITY = `@prefix ex: <${EX}> .
ex:facility-1 a ex:Facility ; ex:facilityReference "FAC-2026-004" ; ex:commitment 80000000.0 ; ex:margin 2.5 ; ex:borrower ex:fjord-retail ; ex:arrangedBy ex:branch-frankfurt ; ex:bookingBranchCode "HAM" .`;

/** The branch that code names. */
export const HAMBURG = `@prefix ex: <${EX}> .
ex:branch-hamburg a ex:Branch ; ex:branchCode "HAM" .`;

export type Move =
  | { kind: "create"; label: string; target: "Facility" | "Branch"; root: string; turtle: string }
  | { kind: "hand"; label: string; graph: string; add: string; remove: string };

export interface Chain {
  id: string;
  moves: Move[];
}

export const CHAINS: Chain[] = [
  {
    // The acceptance, a facility created in the persistence pane and what each contract asserted, then a drawdown retyped by hand and the vocabulary that says it is still a drawdown.
    id: "acceptance",
    moves: [
      { kind: "create", label: "create the facility", target: "Facility", root: ROOT, turtle: ACCEPTANCE_FACILITY },
      { kind: "hand", label: "retype the first drawdown", graph: "urn:g:facilities", add: `<${DRAWDOWN}> a ex:RevolvingDrawdown .`, remove: `<${DRAWDOWN}> a ex:Drawdown .` },
      { kind: "hand", label: "say a revolving drawdown is a drawdown", graph: "urn:g:vocabulary", add: "ex:RevolvingDrawdown rdfs:subClassOf ex:Drawdown .", remove: "" },
    ],
  },
  {
    // A facility booked at a branch the world does not hold, and then the branch, which the join links the facility to.
    id: "branch",
    moves: [
      { kind: "create", label: "create the facility booked at HAM", target: "Facility", root: ROOT, turtle: BOOKED_FACILITY },
      { kind: "create", label: "create the branch HAM", target: "Branch", root: BRANCH_ROOT, turtle: HAMBURG },
    ],
  },
];

export interface Entry {
  label: string;
  run: "persistence" | "surface" | "projection";
  /** The outcome the worker is expected to give a persistence step. */
  outcome?: string;
  body: string;
  frames: unknown[];
}

export interface Recorded {
  steps: Entry[];
}
