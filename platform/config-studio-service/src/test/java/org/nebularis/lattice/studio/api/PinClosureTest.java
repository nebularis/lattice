// SPDX-License-Identifier: MPL-2.0
package org.nebularis.lattice.studio.api;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

/** The versions a job reads, each once and in a stable order (ADR-A149 decision 7). */
class PinClosureTest {
    private static List<String> of(List<String> roots, Map<String, List<String>> pins) {
        return PinClosure.of(roots, g -> pins.getOrDefault(g, List.of()));
    }

    @Test
    void aChainIsReadWholeAndInTheOrderOfTheNames() {
        Map<String, List<String>> pins = Map.of("c", List.of("a"), "a", List.of("b"));
        assertEquals(List.of("a", "b", "c"), of(List.of("c"), pins));
        assertEquals(of(List.of("c"), pins), of(List.of("c"), pins), "the same input gives the same closure");
    }

    @Test
    void aVersionReachedTwiceIsGivenOnce() {
        Map<String, List<String>> pins = Map.of("x", List.of("z", "y"), "y", List.of("z"));
        assertEquals(List.of("x", "y", "z"), of(List.of("y", "x", "x"), pins));
    }

    @Test
    void aCycleWrittenByHandEndsWhereItCloses() {
        Map<String, List<String>> pins = Map.of("a", List.of("b"), "b", List.of("c"), "c", List.of("a"));
        assertEquals(List.of("a", "b", "c"), of(List.of("a"), pins));
        assertEquals(List.of("a"), of(List.of("a"), Map.of("a", List.of("a"))), "a version pinning itself too");
    }

    @Test
    void aChainOfAHundredVersionsIsReadWhole() {
        Map<String, List<String>> pins = new HashMap<>();
        List<String> expected = new ArrayList<>();
        for (int n = 0; n < 100; n++) {
            expected.add(String.format("v%03d", n));
            if (n > 0) {
                pins.put(String.format("v%03d", n), List.of(String.format("v%03d", n - 1)));
            }
        }
        assertEquals(expected, of(List.of("v099"), pins));
    }
}
