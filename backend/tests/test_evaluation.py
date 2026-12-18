import unittest
from types import SimpleNamespace
from unittest.mock import patch

from app.evaluation.benchmark import EvaluationAgent


class EvaluationTest(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.agent = EvaluationAgent()

    async def test_provider_unavailable_never_scores_a_simulation(self):
        self.agent.client = None
        with self.assertRaisesRegex(RuntimeError, "simulation"):
            await self.agent.evaluate("Example claim")

    async def test_invalid_scores_never_use_the_display_default(self):
        for value in [None, True, "NaN", -1, 101, "unknown"]:
            with self.subTest(value=value):
                async def verify(claim):
                    self.agent.last_response = {"truth_score": value}
                    return SimpleNamespace(truth_score=50)

                with patch.object(self.agent, "verify", verify):
                    with self.assertRaises(ValueError):
                        await self.agent.evaluate("Example claim")

    async def test_valid_zero_is_preserved(self):
        async def verify(claim):
            self.agent.last_response = self.agent._extract_json('{"truth_score": 0}')
            return SimpleNamespace(truth_score=0)

        with patch.object(self.agent, "verify", verify):
            result = await self.agent.evaluate("Example claim")
            self.assertEqual(result.truth_score, 0)
