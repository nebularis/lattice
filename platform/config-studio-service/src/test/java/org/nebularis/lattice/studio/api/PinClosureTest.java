// SPDX-License-Identifier: MPL-2.0
package org.nebularis.lattice.studio.api;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

/** The versions a job reads, each once and in a stable order (ADR-A149 decision 7). */
class PinClosureTest {
    private static PinClosure.Result of(List<String> roots, Map<String, List<String>> pins, int depth) {
        return PinClosure.of(roots, g -> pins.getOrDefault(g, List.of()), depth);
    }

    @Test
    void aChainIsReadWholeAndInTheOrderOfTheNames() {
        Map<String, List<String>> pins = Map.of("c", List.of("a"), "a", List.of("b"));
        PinClosure.Result result = of(List.of("c"), pins, 5);
        assertNull(result.failure());
        assertEquals(List.of("a", "b", "c"), result.graphs());
        assertEquals(result, of(List.of("c"), pins, 5), "the same input gives the same closure");
    }

    @Test
    void aVersionReachedTwiceIsGivenOnce() {
        Map<String, List<String>> pins = Map.of("x", List.of("z", "y"), "y", List.of("z"));
        assertEquals(List.of("x", "y", "z"), of(List.of("y", "x", "x"), pins, 5).graphs());
    }

    @Test
    void aCycleEndsWhereItCloses() {
        Map<String, List<String>> pins = Map.of("a", List.of("b"), "b", List.of("a"));
        PinClosure.Result result = of(List.of("a"), pins, 5);
        assertNull(result.failure());
        assertEquals(List.of("a", "b"), result.graphs());
        assertEquals(List.of("a"), of(List.of("a"), Map.of("a", List.of("a")), 5).graphs(), "a version pinning itself too");
    }

    @Test
    void aChainDeeperThanTheBoundFailsWithAMessage() {
        Map<String, List<String>> pins = Map.of("a", List.of("b"), "b", List.of("c"), "c", List.of("d"));
        assertEquals(List.of("a", "b", "c", "d"), of(List.of("a"), pins, 4).graphs());
        PinClosure.Result result = of(List.of("a"), pins, 3);
        assertTrue(result.graphs().isEmpty());
        assertTrue(result.failure().contains("more than 3 deep"), result.failure());
    }
}
