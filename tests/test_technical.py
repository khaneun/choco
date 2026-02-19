import unittest
import pandas as pd
import numpy as np
from src.market_data.technical import Technical

class TestTechnical(unittest.TestCase):

    def setUp(self):
        """Set up a sample DataFrame for testing."""
        data = {
            'open': np.random.uniform(100, 200, size=250),
            'high': np.random.uniform(200, 250, size=250),
            'low': np.random.uniform(50, 100, size=250),
            'close': np.random.uniform(100, 200, size=250),
            'volume': np.random.uniform(1000, 5000, size=250)
        }
        self.df = pd.DataFrame(data)
        self.technical_analyzer = Technical()

    def test_apply_indicators(self):
        """Test that all indicators are added to the DataFrame."""
        df_with_indicators = self.technical_analyzer.apply_indicators(self.df)
        
        # Check if the columns have been added
        self.assertIn('rsi', df_with_indicators.columns)
        self.assertIn('bb_upper', df_with_indicators.columns)
        self.assertIn('bb_lower', df_with_indicators.columns)
        self.assertIn('macd', df_with_indicators.columns)
        self.assertIn('macd_signal', df_with_indicators.columns)
        self.assertIn('macd_hist', df_with_indicators.columns)
        self.assertIn('ema_200', df_with_indicators.columns)

        # Check that there are no NaN values in the later part of the dataframe
        # (initial values will be NaN, which is expected)
        self.assertFalse(df_with_indicators['ema_200'].iloc[-1:].isnull().any())
        self.assertFalse(df_with_indicators['rsi'].iloc[-1:].isnull().any())

if __name__ == '__main__':
    unittest.main()
