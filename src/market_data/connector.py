import ccxt
import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv()

class Connector:
    def __init__(self):
        """Initializes the Bithumb exchange connector."""
        api_key = os.getenv("BITHUMB_API_KEY")
        secret = os.getenv("BITHUMB_SECRET")

        self.exchange = ccxt.bithumb({
            'apiKey': api_key,
            'secret': secret,
        })

    def get_market_data(self, symbol: str, limit=200):
        """
        Fetches historical OHLCV data for a given symbol from Bithumb.

        :param symbol: The trading pair symbol (e.g., 'BTC/KRW').
        :param limit: The number of candles to fetch.
        :return: A pandas DataFrame with OHLCV data.
        """
        if not self.exchange.has["fetchOHLCV"]:
            raise ccxt.NotSupported("Bithumb does not support fetching OHLCV data.")

        timeframe = '1h'
        
        ohlcv = self.exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
        df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
        df.set_index('timestamp', inplace=True)
        return df

    def get_all_symbols(self):
        """
        Fetches all available trading symbols (KRW pairs) from Bithumb.

        :return: A list of trading symbols.
        """
        self.exchange.load_markets()
        krw_symbols = [
            symbol for symbol, market in self.exchange.markets.items()
            if market['active'] and symbol.endswith('/KRW') and symbol != 'ALL/KRW'
        ]
        return krw_symbols

    def fetch_balance(self):
        """
        Fetches the current account balance.
        :return: A dictionary containing the balance.
        """
        if not self.exchange.apiKey or not self.exchange.secret:
            # Fallback for testing/public data only mode
            return {}

        try:
            return self.exchange.fetch_balance()
        except Exception as e:
            print(f"Error fetching balance: {e}")
            return {}

    def close(self):
        """
        Closes the exchange connection.
        """
        self.exchange.close()
