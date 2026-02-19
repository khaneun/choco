import unittest
from src.governance.risk_manager import RiskManager

class TestRiskManager(unittest.TestCase):

    def setUp(self):
        """Set up the RiskManager and sample data for each test."""
        self.risk_manager = RiskManager()
        self.decision_buy = {"decision": "buy", "percentage": 50}
        self.decision_sell = {"decision": "sell", "percentage": 100}
        self.decision_hold = {"decision": "hold"}
    
    def test_buy_pass(self):
        """Test a valid buy decision."""
        account_balance = {'KRW': 10000, 'BTC': 0, 'BTC_value_in_KRW': 0}
        market_data = {'rsi': 60}
        result = self.risk_manager.validate_trade(self.decision_buy, account_balance, market_data)
        self.assertIsNotNone(result)
        self.assertEqual(result['order_type'], 'buy')
        self.assertEqual(result['amount_krw'], 5000)

    def test_buy_fail_low_balance(self):
        """Test a buy decision rejected due to low KRW balance."""
        account_balance = {'KRW': 4999, 'BTC': 0, 'BTC_value_in_KRW': 0}
        market_data = {'rsi': 60}
        result = self.risk_manager.validate_trade(self.decision_buy, account_balance, market_data)
        self.assertIsNone(result)

    def test_buy_fail_high_rsi(self):
        """Test a buy decision rejected due to high RSI."""
        account_balance = {'KRW': 10000, 'BTC': 0, 'BTC_value_in_KRW': 0}
        market_data = {'rsi': 85}
        result = self.risk_manager.validate_trade(self.decision_buy, account_balance, market_data)
        self.assertIsNone(result)
        
    def test_buy_fail_low_calculated_amount(self):
        """Test a buy decision rejected due to calculated amount being too low."""
        account_balance = {'KRW': 8000, 'BTC': 0, 'BTC_value_in_KRW': 0}
        decision = {"decision": "buy", "percentage": 50} # 4000 KRW, less than 5000 min
        market_data = {'rsi': 60}
        result = self.risk_manager.validate_trade(decision, account_balance, market_data)
        self.assertIsNone(result)

    def test_sell_pass(self):
        """Test a valid sell decision."""
        account_balance = {'KRW': 0, 'BTC': 0.1, 'BTC_value_in_KRW': 50000}
        market_data = {} # RSI not needed for sell
        result = self.risk_manager.validate_trade(self.decision_sell, account_balance, market_data)
        self.assertIsNotNone(result)
        self.assertEqual(result['order_type'], 'sell')
        self.assertEqual(result['amount_btc'], 0.1)
        
    def test_sell_fail_low_value(self):
        """Test a sell decision rejected due to low BTC value."""
        account_balance = {'KRW': 0, 'BTC': 0.0001, 'BTC_value_in_KRW': 999}
        market_data = {}
        result = self.risk_manager.validate_trade(self.decision_sell, account_balance, market_data)
        self.assertIsNone(result)

    def test_hold_decision(self):
        """Test that a hold decision results in no action."""
        account_balance = {'KRW': 10000, 'BTC': 0.1, 'BTC_value_in_KRW': 50000}
        market_data = {'rsi': 60}
        result = self.risk_manager.validate_trade(self.decision_hold, account_balance, market_data)
        self.assertIsNone(result)

if __name__ == '__main__':
    unittest.main()
