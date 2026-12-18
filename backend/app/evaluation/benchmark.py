"""Compare reference labels and live agent output without conflating their scales."""

import asyncio
import json
import math
import sys
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from app.agent.react_agent import ReActVerificationAgent


class EvaluationAgent(ReActVerificationAgent):
    """Reject the interactive demo's simulated and default answers."""

    def _mock_llm_response(self, prompt: str) -> str:
        raise RuntimeError("Live model unavailable. Evaluation stopped before simulation.")

    def _extract_json(self, text: str) -> dict:
        data = super()._extract_json(text)
        if not isinstance(data, dict) or not data:
            raise ValueError("Expected a non-empty JSON object from the model.")
        # The final synthesis is the last model response in verify_stream.
        self.last_response = data
        return data

    async def evaluate(self, claim: str):
        self.last_response = {}
        result = await self.verify(claim)
        score = self.last_response.get("truth_score")
        if result is None or score is None or isinstance(score, bool):
            raise ValueError("Missing final result or numeric truth_score.")
        value = float(score)
        if not math.isfinite(value) or not 0 <= value <= 100 or value != result.truth_score:
            raise ValueError("Invalid or adjusted truth_score.")
        return result


async def run_benchmark():
    claims = json.loads(Path(__file__).with_name("sample_claims.json").read_text("utf-8"))
    agent = EvaluationAgent()
    for item in claims:
        result = await agent.evaluate(item["claim"])
        print(json.dumps({
            "claim": item["claim"],
            "reference": item["ground_truth"],
            "tier": result.tier.value,
            "truth_score": result.truth_score,
            "evidence_count": len(result.evidence),
        }, ensure_ascii=False))


if __name__ == "__main__":
    asyncio.run(run_benchmark())
