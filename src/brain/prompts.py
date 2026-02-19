import os

def _read_strategy():
    """Reads the strategy from the root directory."""
    try:
        # Assuming the script is run from the root directory or `strategy.md` is in a path relative to it.
        # This path might need adjustment based on execution context.
        strategy_path = os.path.join(os.path.dirname(__file__), '..', '..', 'strategy.md')
        with open(strategy_path, 'r', encoding='utf-8') as f:
            return f.read().strip()
    except FileNotFoundError:
        return "전략 파일(strategy.md)을 찾을 수 없습니다."

_strategy = _read_strategy()

SYSTEM_PROMPT = f"""
너는 암호화폐 투자자야. 제공된 기술적 지표와 내 투자 철학을 바탕으로 매수/매도/관망을 결정해.

---
내 투자 철학:
{_strategy}
---
"""

