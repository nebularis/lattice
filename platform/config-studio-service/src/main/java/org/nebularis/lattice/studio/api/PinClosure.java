// SPDX-License-Identifier: MPL-2.0
package org.nebularis.lattice.studio.api;

import java.util.ArrayList;
import java.util.Collection;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.TreeSet;
import java.util.function.Function;

/**
 * The versions a job reads (ADR-A149 decision 7): each dependency's version and every version reachable from it by
 * {@code cst:pins}, each once, in the order of their graphs' names, so a job's description is the same whenever it is
 * written. A library that reads another library compiles from a dependency on the first alone.
 *
 * <p>A pin can be followed only so far. A version pins what was published before it, so a chain of pins is as long as the
 * versions published one after another, and a cycle can only be written by hand. Each graph is visited once, so a cycle ends
 * where it closes, and a chain deeper than {@code maxDepth} fails with a message and never goes on.
 */
final class PinClosure {
    /** How many versions deep a chain of pins may run, a dependency itself being the first. */
    static final int MAX_DEPTH = 32;

    /** The graphs of the closure in order, or, when the chain is too deep, none and the reason. */
    record Result(List<String> graphs, String failure) {}

    private PinClosure() {}

    /**
     * @param roots the graphs of the workspace's dependencies
     * @param pinned the graphs the pins of a version graph resolve to, those the registry holds
     * @param maxDepth how many versions deep a chain may run
     */
    static Result of(Collection<String> roots, Function<String, Collection<String>> pinned, int maxDepth) {
        TreeSet<String> seen = new TreeSet<>();
        Set<String> frontier = new TreeSet<>(roots);
        for (int depth = 1; !frontier.isEmpty(); depth++) {
            if (depth > maxDepth) {
                return new Result(List.of(), "the versions a dependency pins run more than " + maxDepth + " deep, at " + frontier.iterator().next()
                    + ", so a job cannot read them all");
            }
            Set<String> next = new HashSet<>();
            for (String graph : frontier) {
                if (seen.add(graph)) {
                    next.addAll(pinned.apply(graph));
                }
            }
            next.removeAll(seen);
            frontier = new TreeSet<>(next);
        }
        return new Result(new ArrayList<>(seen), null);
    }
}
