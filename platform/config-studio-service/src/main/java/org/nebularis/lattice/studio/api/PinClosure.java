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
 * <p>The closure has no bound on its depth, and needs none. A published version is immutable and named by a digest of its
 * content, its pins included, so it can pin only versions that existed before it, and a chain of pins is as long as the
 * versions published one after another. A cycle can be written only by editing the store outside the writer. Each graph is
 * visited once, so the walk ends where a cycle closes, and it ends at the latest after every graph of the registry.
 */
final class PinClosure {
    private PinClosure() {}

    /**
     * @param roots the graphs of the workspace's dependencies
     * @param pinned the graphs the pins of a version graph resolve to, those the registry holds
     * @return every graph reached, each once, in the order of the names
     */
    static List<String> of(Collection<String> roots, Function<String, Collection<String>> pinned) {
        TreeSet<String> seen = new TreeSet<>();
        Set<String> frontier = new TreeSet<>(roots);
        while (!frontier.isEmpty()) {
            Set<String> next = new HashSet<>();
            for (String graph : frontier) {
                if (seen.add(graph)) {
                    next.addAll(pinned.apply(graph));
                }
            }
            next.removeAll(seen);
            frontier = new TreeSet<>(next);
        }
        return new ArrayList<>(seen);
    }
}
