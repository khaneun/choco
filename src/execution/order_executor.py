import os
import logging
import ccxt
from dotenv import load_dotenv

load_dotenv()

class OrderExecutor:
    def __init__(self, exchange: ccxt.Exchange):
        """
        Initializes the OrderExecutor with a ccxt exchange instance.

        :param exchange: An initialized ccxt.Exchange object.
        """
        self.exchange = exchange
        self.mode = os.getenv("MODE", "DEV")  # Default to 'DEV' if not set

    def execute_trade(self, trade_details: dict, symbol: str = 'BTC/KRW'):
        """
        Executes a trade based on the validated decision.

        :param trade_details: A dictionary from RiskManager, e.g., {'order_type': 'buy', 'amount_krw': 5000}
        :param symbol: The trading symbol, e.g., 'BTC/KRW'.
        """
        order_type = trade_details.get('order_type')
        
        if self.mode == "DEV":
            logging.info(f"[DEV MODE] Virtual order executed: {trade_details}")
            print(f"가상 주문 실행됨: {order_type} for symbol {symbol}")
            return
            
        try:
            if order_type == 'buy':
                amount_krw = trade_details.get('amount_krw')
                if not amount_krw:
                    logging.error("Buy order amount in KRW not specified.")
                    return
                # Bithumb market buy order uses the quote currency amount
                logging.info(f"Executing market buy order for {symbol} with {amount_krw} KRW.")
                order = self.exchange.create_market_buy_order(symbol, amount_krw)
                logging.info(f"Successfully placed buy order: {order}")

            elif order_type == 'sell':
                amount_btc = trade_details.get('amount_btc')
                if not amount_btc:
                    logging.error("Sell order amount in BTC not specified.")
                    return
                # Market sell order uses the base currency amount
                logging.info(f"Executing market sell order for {amount_btc} {symbol.split('/')[0]}.")
                order = self.exchange.create_market_sell_order(symbol, amount_btc)
                logging.info(f"Successfully placed sell order: {order}")
                
        except ccxt.InsufficientFunds as e:
            logging.error(f"Order execution failed: Insufficient funds. {e}")
            print(f"주문 실패: 잔고 부족. {e}")
        except Exception as e:
            logging.error(f"An unexpected error occurred during trade execution: {e}")
            print(f"주문 실패: 예기치 않은 오류 발생. {e}")

