import json
import tempfile
import unittest
from pathlib import Path

from Automated_FA.evaluate import evaluate_accuracy, read_predictions


class EvaluateAccuracyTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.data_path = Path(self.temp_dir.name)
        (self.data_path / "synthetic.json").write_text(
            json.dumps({"mistake_agent": "agent_1", "mistake_step": 1}),
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_prefixes_are_not_exact_agent_or_step_matches(self) -> None:
        predictions = {
            "synthetic.json": {
                "predicted_agent": "agent_10",
                "predicted_step": "10",
            }
        }

        accuracy = evaluate_accuracy(predictions, str(self.data_path), total_files=1)

        self.assertEqual(accuracy, (0.0, 0.0))

    def test_exact_agent_and_step_matches_are_correct(self) -> None:
        predictions = {
            "synthetic.json": {
                "predicted_agent": "agent_1",
                "predicted_step": "1",
            }
        }

        accuracy = evaluate_accuracy(predictions, str(self.data_path), total_files=1)

        self.assertEqual(accuracy, (100.0, 100.0))


class ReadPredictionsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.log = Path(self.temp_dir.name) / "eval.txt"

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def _read(self, text: str) -> dict:
        self.log.write_text(text, encoding="utf-8")
        return read_predictions(str(self.log))

    def test_standard_header_is_parsed(self) -> None:
        preds = self._read(
            "Prediction for 1.json:\nAgent Name: WebSurfer\nStep Number: 3\n"
        )
        self.assertEqual(preds, {"1.json": {"predicted_agent": "WebSurfer", "predicted_step": "3"}})

    def test_binary_search_header_is_parsed(self) -> None:
        # Header printed by _report_binary_search_error_local in Lib/local_model.py (issue #18).
        preds = self._read(
            "LLM Prediction for segment 0-10: upper half\n"
            "Prediction for 52.json (Binary Search Result):\n"
            "Agent Name: WebSurfer\nStep Number: 20\n"
            "==================================================\n"
            "Prediction for 53.json:\nAgent Name: Orchestrator\nStep Number: 0\n"
        )
        self.assertEqual(
            preds,
            {
                "52.json": {"predicted_agent": "WebSurfer", "predicted_step": "20"},
                "53.json": {"predicted_agent": "Orchestrator", "predicted_step": "0"},
            },
        )

    def test_none_step_is_not_a_prediction(self) -> None:
        preds = self._read(
            "Prediction for 82.json:\nAgent Name: None\n, Step Number: None\n"
            ", Reason for Mistake: no clear mistake.\n"
        )
        self.assertEqual(preds, {})


if __name__ == "__main__":
    unittest.main()
