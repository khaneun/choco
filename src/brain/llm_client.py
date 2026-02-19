import os
import json
import logging
from typing import Literal, Optional
from pydantic import BaseModel, Field

from google import genai
from google.genai import types
from dotenv import load_dotenv
from .prompts import SYSTEM_PROMPT
from src.utils.config_loader import ConfigLoader

# Configure logging
logger = logging.getLogger(__name__)

load_dotenv()

# 1. Pydantic을 사용해 응답 스키마를 정의합니다.
# 모델이 이 구조를 강제로 따르게 됩니다.
class TradingDecisionSchema(BaseModel):
    decision: Literal["buy", "sell", "hold"]
    percentage: int = Field(description="Integer between 10 and 100 representing the percentage of portfolio/capital to use")
    reason: str = Field(description="Specific reason for the decision based on market data")
    confidence: int = Field(description="Confidence score between 0 and 100")

class LLMClient:
    def __init__(self):
        """Initializes the Gemini API client."""
        
        # API Key 처리 로직 단순화 및 명시적 전달
        self.api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        
        if not self.api_key:
            logger.error("API Key not found. Set GEMINI_API_KEY or GOOGLE_API_KEY.")
            raise ValueError("API Key environment variable not set.")

        self.config = ConfigLoader.load_config()
        self.model = self.config.get('llm.model', "gemini-2.0-flash")

        try:
            # os.environ을 건드리지 않고 직접 주입하는 것이 더 안전합니다.
            self.client = genai.Client(api_key=self.api_key)
            logger.info(f"LLMClient initialized with model: {self.model}")
        except Exception as e:
            logger.error(f"Failed to initialize LLMClient: {e}")
            raise

    def get_decision(self, market_data: dict) -> dict:
        """
        Gets a trading decision from the Gemini model using Structured Outputs.
        """
        prompt = f"""
{SYSTEM_PROMPT}

Here is the current market data:
{json.dumps(market_data, indent=2)}

Based on this data, provide your trading decision.
"""
        temperature = self.config.get('llm.temperature', 0.1)

        try:
            # 2. Structured Outputs 설정
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    # 스키마를 직접 전달하여 모델이 이 구조를 지키도록 강제함
                    response_schema=TradingDecisionSchema,
                    temperature=temperature,
                )
            )

            # 3. 응답 처리 (SDK가 자동으로 파싱해주는 경우도 있지만, text 로딩이 가장 확실함)
            # Structured Output을 쓰면 마크다운(```json) 없이 순수 JSON 텍스트만 반환될 확률이 매우 높음
            response_text = response.text
            
            # 혹시 모를 마크다운 잔재 처리 (Structured Output 사용 시 거의 발생 안 함)
            # 하지만 방어적 코딩을 위해 남겨둘 수 있음
            if response_text.startswith("```"):
                response_text = response_text.strip("`").replace("json\n", "", 1).strip()

            decision_data = json.loads(response_text)

            # Pydantic을 통해 데이터 유효성 재검증 (선택 사항이나 안전함)
            validated_data = TradingDecisionSchema(**decision_data)
            
            # dict 형태로 변환하여 반환
            return validated_data.model_dump()

        except json.JSONDecodeError as je:
            logger.error(f"JSON parsing failed: {je}. Raw text: {response.text if 'response' in locals() else 'N/A'}")
            return self._get_fallback_response(f"JSON parsing error: {str(je)}")
            
        except Exception as e:
            logger.error(f"Error getting decision from LLM: {e}")
            return self._get_fallback_response(f"General error: {str(e)}")

    def _get_fallback_response(self, reason: str) -> dict:
        """Helper method to return a safe fallback response."""
        return {
            "decision": "hold",
            "percentage": 0,
            "reason": f"System Error: {reason}",
            "confidence": 0
        }