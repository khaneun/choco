import unittest
from unittest.mock import patch, MagicMock
import os
import json
from src.brain.llm_client import LLMClient

class TestLLMClient(unittest.TestCase):

    @patch('google.generativeai.GenerativeModel')
    @patch('google.generativeai.configure')
    def setUp(self, mock_configure, mock_genai_model):
        """Set up the LLMClient with a mocked Gemini model, mocking the os.getenv call."""
        # This setup runs before each test
        with patch.dict(os.environ, {'GEMINI_API_KEY': 'test_key'}):
            self.llm_client = LLMClient()
            self.mock_model_instance = MagicMock()
            self.llm_client.model = self.mock_model_instance

    def test_get_decision_success(self):
        """Test successful parsing of a valid JSON response from the LLM."""
        # 1. Setup the mock response
        expected_decision = {
            "decision": "buy",
            "percentage": 50,
            "reason": "RSI is low and MACD is crossing over.",
            "confidence": 85
        }
        # The API returns a response object with a 'text' attribute
        mock_response = MagicMock()
        mock_response.text = f"```json\n{json.dumps(expected_decision)}\n```"
        self.mock_model_instance.generate_content.return_value = mock_response

        # 2. Call the method
        market_data = {"rsi": 35, "macd_hist": 0.5}
        decision = self.llm_client.get_decision(market_data)

        # 3. Assert the results
        self.mock_model_instance.generate_content.assert_called_once()
        self.assertEqual(decision, expected_decision)

    def test_get_decision_invalid_json(self):
        """Test handling of a malformed JSON response from the LLM."""
        # 1. Setup the mock response with invalid JSON
        mock_response = MagicMock()
        mock_response.text = "This is not a valid JSON."
        self.mock_model_instance.generate_content.return_value = mock_response

        # 2. Call the method
        market_data = {"rsi": 35, "macd_hist": 0.5}
        decision = self.llm_client.get_decision(market_data)

        # 3. Assert the fallback response
        self.assertEqual(decision['decision'], 'hold')
        self.assertEqual(decision['percentage'], 0)
        self.assertEqual(decision['confidence'], 0)
        self.assertIn("Failed to get a valid decision", decision['reason'])

if __name__ == '__main__':
    unittest.main()
