import ccxt
import pandas as pd

class Connector:
    def __init__(self):
        """Initializes the Bithumb exchange connector."""
        self.exchange = ccxt.bithumb()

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

    def close(self):
        """
        Closes the exchange connection.
        """
        self.exchange.close()
