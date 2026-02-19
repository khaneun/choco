import unittest
from unittest.mock import MagicMock, patch
import os
import ccxt
from src.execution.order_executor import OrderExecutor

class TestOrderExecutor(unittest.TestCase):

    def setUp(self):
        """Set up a mock exchange for testing."""
        self.mock_exchange = MagicMock(spec=ccxt.bithumb)

    @patch.dict(os.environ, {"MODE": "DEV"})
    def test_execute_trade_dev_mode(self):
        """Test that in 'DEV' mode, no real order is placed and a log is printed."""
        # 1. Setup
        executor = OrderExecutor(self.mock_exchange)
        trade_details = {'order_type': 'buy', 'amount_krw': 10000}

        # 2. Call the method
        # We can use patch('builtins.print') to capture print output if needed
        with patch('builtins.print') as mock_print:
            executor.execute_trade(trade_details)

            # 3. Assertions
            # Check that no exchange methods were called
            self.mock_exchange.create_market_buy_order.assert_not_called()
            self.mock_exchange.create_market_sell_order.assert_not_called()

            # Check that the correct message was printed
            mock_print.assert_called_once_with("가상 주문 실행됨: buy for symbol BTC/KRW")
    
    @patch.dict(os.environ, {"MODE": "PROD"})
    def test_execute_buy_trade_prod_mode(self):
        """Test that a buy order is correctly placed in 'PROD' mode."""
        # 1. Setup
        executor = OrderExecutor(self.mock_exchange)
        trade_details = {'order_type': 'buy', 'amount_krw': 10000}
        
        # Mock the return value of the order
        self.mock_exchange.create_market_buy_order.return_value = {"id": "123", "info": {}}

        # 2. Call the method
        executor.execute_trade(trade_details)

        # 3. Assertions
        self.mock_exchange.create_market_buy_order.assert_called_once_with('BTC/KRW', 10000)
        self.mock_exchange.create_market_sell_order.assert_not_called()

    @patch.dict(os.environ, {"MODE": "PROD"})
    def test_execute_sell_trade_prod_mode(self):
        """Test that a sell order is correctly placed in 'PROD' mode."""
        # 1. Setup
        executor = OrderExecutor(self.mock_exchange)
        trade_details = {'order_type': 'sell', 'amount_btc': 0.01}
        
        # Mock the return value of the order
        self.mock_exchange.create_market_sell_order.return_value = {"id": "456", "info": {}}

        # 2. Call the method
        executor.execute_trade(trade_details)

        # 3. Assertions
        self.mock_exchange.create_market_sell_order.assert_called_once_with('BTC/KRW', 0.01)
        self.mock_exchange.create_market_buy_order.assert_not_called()

if __name__ == '__main__':
    unittest.main()
