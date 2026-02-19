import unittest
from unittest.mock import patch, MagicMock
import pandas as pd
from src.market_data.connector import Connector

class TestConnector(unittest.TestCase):

    @patch('ccxt.bithumb')
    def test_get_market_data(self, mock_bithumb):
        """
        Test fetching market data, mocking the ccxt call.
        """
        # 1. Setup the mock
        mock_exchange_instance = MagicMock()
        mock_bithumb.return_value = mock_exchange_instance

        # Sample data that fetch_ohlcv would return (list of lists)
        sample_ohlcv = [
            [1672531200000, 21000000, 21100000, 20900000, 20950000, 100], # [timestamp, open, high, low, close, volume]
            [1672534800000, 20950000, 21050000, 20850000, 20900000, 120],
        ]
        mock_exchange_instance.fetch_ohlcv.return_value = sample_ohlcv
        mock_exchange_instance.has = {'fetchOHLCV': True}

        # 2. Call the method
        connector = Connector()
        df = connector.get_market_data('BTC/KRW', limit=2)

        # 3. Assert the results
        # Check if fetch_ohlcv was called correctly
        mock_exchange_instance.fetch_ohlcv.assert_called_once_with('BTC/KRW', '1h', limit=2)

        # Check the DataFrame structure and content
        self.assertIsInstance(df, pd.DataFrame)
        self.assertEqual(len(df), 2)
        self.assertEqual(list(df.columns), ['open', 'high', 'low', 'close', 'volume'])
        self.assertEqual(df.index.name, 'timestamp')
        self.assertEqual(df['close'].iloc[0], 20950000)

if __name__ == '__main__':
    unittest.main()
