"""Regression tests for the checker and worked examples. Never import the learner's file."""

import io
import unittest
from contextlib import redirect_stderr, redirect_stdout
from itertools import product
from types import SimpleNamespace
from unittest.mock import patch

if __package__:
    from . import check, reference
    from .cases import TASKS, _all_cuts
else:
    import check
    import reference
    from cases import TASKS, _all_cuts


class CheckerTests(unittest.TestCase):
    def test_reference_and_bilingual_catalog(self):
        self.assertEqual(len(TASKS), 8)
        self.assertEqual(sum(len(task.cases) for task in TASKS.values()), 71)
        for name, task in TASKS.items():
            with self.subTest(name=name):
                self.assertTrue(all(task.title + task.hint))
                for case in task.cases:
                    self.assertTrue(case.en and case.zh)
                    status, observed = check.trial(getattr(reference, name), case)
                    self.assertEqual(status, "pass", (case, observed))

    def test_wrong_return_types_and_nonfinite_values(self):
        self.assertFalse(check.matches(True, 1))
        self.assertFalse(check.matches([1], (1,)))
        self.assertFalse(check.matches([1, 2], [1]))
        self.assertFalse(check.matches(float("nan"), 0.0))
        self.assertFalse(check.matches(float("inf"), 1.0))
        self.assertFalse(check.matches(1e12 + 1, 1e12))
        self.assertTrue(check.matches([1, 1e-9], [1.0, 0.0]))

    def test_input_copies_keep_checks_independent(self):
        case = TASKS["window"].cases[0]

        def wrong(events, span):
            answer = reference.window(events, span)
            events.clear()
            return answer

        self.assertEqual(check.trial(wrong, case)[0], "mutation")
        self.assertEqual(check.trial(reference.window, case)[0], "pass")
        invalid = TASKS["window"].cases[-1]
        self.assertEqual(check.trial(lambda *_: ValueError, invalid)[0], "fail")
        self.assertEqual(check.trial(lambda *_: 1 / 0, invalid)[0], "fail")

    def test_feedback_for_split_score_groups(self):
        # A plausible mistake takes one sample at a time, even across a score tie.
        def split(scored, budget):
            best = None, 0, 0
            tp = fp = 0
            for score, label in sorted(scored, reverse=True):
                tp += label
                fp += 1 - label
                if fp <= budget and tp > best[1]:
                    best = score, tp, fp
            return best

        with patch.object(check, "solutions", return_value=SimpleNamespace(threshold=split)):
            for language, clue in [("en", "Both sixes"), ("zh", "两个 6 分样本")]:
                output = io.StringIO()
                with redirect_stdout(output):
                    self.assertEqual(check.main(["threshold", "--lang", language]), 1)
                self.assertIn(clue, output.getvalue())
                self.assertIn("(9, 1, 0)", output.getvalue())
                self.assertIn("(6, 2, 1)", output.getvalue())

    def test_hints_and_unknown_tasks_never_load_solutions(self):
        with patch.object(check, "solutions") as load:
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                self.assertEqual(check.main(["window", "--hint"]), 0)
                self.assertEqual(check.main(["--list", "--lang", "zh"]), 0)
                with self.assertRaises(SystemExit) as error:
                    check.main(["some_file.py"])
                self.assertEqual(error.exception.code, 2)
            load.assert_not_called()


class IndependentExamples(unittest.TestCase):
    def test_distinct_prefixes_against_rescanning(self):
        for users in product("ab", repeat=5):
            events = list(zip([0, 0, 2, 3, 4], users))
            for span in (1, 2, 3, 5):
                expected = [
                    len({user for t, user in events[:i+1] if t > now - span})
                    for i, (now, _) in enumerate(events)
                ]
                self.assertEqual(reference.window(events, span), expected)

    def test_earliest_waves_against_longest_paths(self):
        jobs = ["spruce", "pine", "oak", "elm"]
        possible = [(a, b) for i, a in enumerate(jobs) for b in jobs[i + 1:]]
        for selected in product([False, True], repeat=len(possible)):
            edges = [edge for edge, keep in zip(possible, selected) if keep]
            level = {}
            for job in jobs:
                level[job] = 1 + max((level[a] for a, b in edges if b == job), default=-1)
            expected = [
                sorted(job for job in jobs if level[job] == round_id)
                for round_id in range(max(level.values()) + 1)
            ]
            self.assertEqual(reference.waves(jobs[::-1], edges[::-1]), expected)

    def test_cutoffs_against_direct_classification(self):
        for rows in product(list(product(range(3), range(2))), repeat=4):
            for budget in (0, 1, 2):
                options = []
                for cutoff in {score for score, _ in rows}:
                    alerts = [label for score, label in rows if score >= cutoff]
                    tp = sum(alerts)
                    fp = len(alerts) - tp
                    if tp and fp <= budget:
                        options.append((tp, -fp, cutoff))
                tp, minus_fp, cutoff = max(options, default=(0, 0, None))
                self.assertEqual(reference.threshold(list(rows), budget), (cutoff, tp, -minus_fp))

    def test_merged_statistics_against_raw_values(self):
        def summary(values):
            mean = sum(values) / len(values)
            variance = sum((v - mean)**2 for v in values) / len(values)
            return len(values), mean, variance

        for values in product([-4, 0, 5], repeat=4):
            shards = [summary(values[:1]), summary(values[1:3]), summary(values[3:])]
            self.assertTrue(check.matches(reference.moments(shards), summary(values)))

    def test_chunk_matches_full_attention(self):
        scores = [[i - 3*j for j in range(5)] for i in range(5)]
        values = [4, 5, 8, 6, -9]
        for mask in product([False, True], repeat=5):
            full = reference.attention(scores, values, list(mask))
            for start in range(6):
                self.assertEqual(reference.attention(scores[start:], values, list(mask)), full[start:])

    def test_source_order_cannot_change_fusion(self):
        for case in TASKS["fusion"].cases:
            rankings, k = case.args
            if k >= 0:
                self.assertEqual(reference.fusion(rankings[::-1], k), case.expected)

    def test_time_lookup_against_rescanning_updates(self):
        updates = [("x", 5, 9), ("x", 1, 3), ("y", -1, 8), ("x", 2, None), ("x", 5, 0)]
        requests = list(product("xyz", range(10, -3, -1)))
        for ttl in (1, 3, 8):
            expected = []
            for key, now in requests:
                writes = [(t, i, value) for i, (name, t, value) in enumerate(updates)
                          if name == key and now - ttl < t <= now]
                expected.append(max(writes)[2] if writes else None)
            self.assertEqual(reference.asof(updates, requests, ttl), expected)

    def test_short_queues_against_every_cut_pattern(self):
        for size in range(1, 6):
            for values in product([1, 2, 3], repeat=size):
                for budget, fee in [(3, 0), (5, 2), (9, 4)]:
                    args = list(values), budget, fee
                    self.assertEqual(reference.batches(*args), _all_cuts(*args))


if __name__ == "__main__":
    unittest.main()
