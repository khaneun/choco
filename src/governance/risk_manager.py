import logging
from src.utils.config_loader import ConfigLoader

class RiskManager:
    def __init__(self):
        self.config = ConfigLoader.load_config()
        self.min_krw = self.config.get('risk.min_krw_balance', 5000)
        self.min_btc_value = self.config.get('risk.min_btc_value', 1000)
        self.rsi_overbought = self.config.get('risk.rsi_overbought', 75)

    def validate_trade(self, decision_json: dict, account_balance: dict, market_data: dict):
        """
        Validates a trading decision against risk management rules.

        :param decision_json: The decision from the LLM.
        :param account_balance: A dict with KRW and BTC balance info.
                                e.g., {'KRW': 10000, 'BTC': 0.01, 'BTC_value_in_KRW': 15000}
        :param market_data: A dict with market data, including RSI.
                            e.g., {'rsi': 75.0}
        :return: A dictionary with order details if the trade is valid, otherwise None.
        """
        decision = decision_json.get('decision')
        percentage = decision_json.get('percentage', 0)

        if decision == 'buy':
            # 1. Minimum KRW balance check
            if account_balance.get('KRW', 0) < self.min_krw:
                logging.warning(f"Trade rejected: Insufficient KRW balance for minimum order size. Balance: {account_balance.get('KRW', 0)}")
                return None

            # 2. RSI overbought check
            if market_data.get('rsi', 0) >= self.rsi_overbought:
                logging.warning(f"Trade rejected: AI hallucination suspected. Attempting to buy in overbought condition (RSI: {market_data.get('rsi', 0)}).")
                return None
            
            # Calculate order size
            order_krw = account_balance['KRW'] * (percentage / 100)
            if order_krw < self.min_krw:
                 logging.warning(f"Trade rejected: Calculated order size ({order_krw} KRW) is below the minimum of {self.min_krw} KRW.")
                 return None

            return {'order_type': 'buy', 'amount_krw': order_krw}

        elif decision == 'sell':
            # 3. Minimum BTC value check
            if account_balance.get('BTC_value_in_KRW', 0) < self.min_btc_value:
                logging.warning(f"Trade rejected: Insufficient BTC value to sell. Value: {account_balance.get('BTC_value_in_KRW', 0)}")
                return None
            
            # Calculate amount of BTC to sell
            order_btc = account_balance.get('BTC', 0) * (percentage / 100)
            
            return {'order_type': 'sell', 'amount_btc': order_btc}

        # For 'hold' decision or any other case
        return None
