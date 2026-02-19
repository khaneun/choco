import unittest
from unittest.mock import patch, MagicMock
import os
import json
from src.brain.llm_client import LLMClient

class TestLLMClient(unittest.TestCase):

    @patch('src.brain.llm_client.genai.Client')
    def test_get_decision_success(self, mock_genai_client):
        """Test successful parsing of a valid JSON response from the LLM."""
        # Setup mock
        mock_client_instance = mock_genai_client.return_value
        mock_models = mock_client_instance.models

        expected_decision = {
            "decision": "buy",
            "percentage": 50,
            "reason": "RSI is low and MACD is crossing over.",
            "confidence": 85
        }

        mock_response = MagicMock()
        mock_response.text = json.dumps(expected_decision)
        mock_models.generate_content.return_value = mock_response

        # Init client with mocked env
        with patch.dict(os.environ, {'GEMINI_API_KEY': 'test_key'}):
            llm_client = LLMClient()

        # Call method
        market_data = {"rsi": 35, "macd_hist": 0.5}
        decision = llm_client.get_decision(market_data)

        # Assert
        mock_models.generate_content.assert_called_once()
        self.assertEqual(decision['decision'], 'buy')
        self.assertEqual(decision['percentage'], 50)

    @patch('src.brain.llm_client.genai.Client')
    def test_get_decision_invalid_json(self, mock_genai_client):
        """Test handling of a malformed JSON response from the LLM."""
        # Setup mock
        mock_client_instance = mock_genai_client.return_value
        mock_models = mock_client_instance.models

        mock_response = MagicMock()
        mock_response.text = "This is not a valid JSON."
        mock_models.generate_content.return_value = mock_response

        # Init client with mocked env
        with patch.dict(os.environ, {'GEMINI_API_KEY': 'test_key'}):
            llm_client = LLMClient()

        # Call method
        market_data = {"rsi": 35, "macd_hist": 0.5}
        decision = llm_client.get_decision(market_data)

        # Assert fallback
        self.assertEqual(decision['decision'], 'hold')
        self.assertIn("JSON parsing error", decision['reason'])

if __name__ == '__main__':
    unittest.main()
