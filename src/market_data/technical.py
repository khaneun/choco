import pandas as pd
import ta

class Technical:
    def apply_indicators(self, df: pd.DataFrame):
        """
        Applies various technical indicators to the given DataFrame.

        :param df: A pandas DataFrame with 'high', 'low', 'close', 'volume' columns.
        :return: DataFrame with indicators added.
        """
        if not isinstance(df, pd.DataFrame) or not all(col in df.columns for col in ['high', 'low', 'close']):
            raise ValueError("Input must be a pandas DataFrame with 'high', 'low', and 'close' columns.")
        
        df_with_indicators = df.copy()

        # 1. RSI (14)
        df_with_indicators['rsi'] = ta.momentum.RSIIndicator(close=df_with_indicators['close'], window=14).rsi()

        # 2. Bollinger Bands (20, 2)
        bb_indicator = ta.volatility.BollingerBands(close=df_with_indicators['close'], window=20, window_dev=2)
        df_with_indicators['bb_upper'] = bb_indicator.bollinger_hband()
        df_with_indicators['bb_lower'] = bb_indicator.bollinger_lband()

        # 3. MACD (12, 26, 9)
        macd_indicator = ta.trend.MACD(close=df_with_indicators['close'], window_fast=12, window_slow=26, window_sign=9)
        df_with_indicators['macd'] = macd_indicator.macd()
        df_with_indicators['macd_signal'] = macd_indicator.macd_signal()
        df_with_indicators['macd_hist'] = macd_indicator.macd_diff()

        # 4. EMA (200)
        df_with_indicators['ema_200'] = ta.trend.EMAIndicator(close=df_with_indicators['close'], window=200).ema_indicator()

        return df_with_indicators
