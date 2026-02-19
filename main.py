import schedule
import time
import logging
import pandas as pd
import sys # Add sys import (colorama 때문에 필요)
import json
import os
from tqdm import tqdm # Import tqdm for progress bar (동기 버전)

from src.market_data.connector import Connector
from src.market_data.technical import Technical
from src.brain.llm_client import LLMClient
from src.governance.risk_manager import RiskManager
from src.execution.order_executor import OrderExecutor
from src.utils.config_loader import ConfigLoader
from src.utils.logger import setup_logging

def run_bot(): # async 제거
    """The main function to run the trading bot."""
    # Load configuration
    config = ConfigLoader.load_config()
    target_symbols = config.get('trading.symbols', [])

    log_prefix = "===== New Trading Cycle ====="
    logging.info(f"\n{log_prefix}")
    
    final_action = "None"
    connector = None # Initialize connector to None

    try:
        # 1. Initialization
        logging.info("[Step 1/7] Initializing components...")
        connector = Connector()
        technical_analyzer = Technical()
        llm_client = LLMClient()
        risk_manager = RiskManager()
        order_executor = OrderExecutor(exchange=connector.exchange)
        logging.info("Components initialized successfully.")

        logging.info("[Step 2/7] Fetching available symbols...")
        # If config has specific symbols, use them. Otherwise fetch all KRW pairs.
        if target_symbols:
            # Verify they exist
            all_available = connector.get_all_symbols()
            symbols_to_process = [s for s in target_symbols if s in all_available]
            if len(symbols_to_process) != len(target_symbols):
                logging.warning(f"Some configured symbols not found. Configured: {target_symbols}, Found: {symbols_to_process}")
        else:
            symbols_to_process = connector.get_all_symbols()

        logging.info(f"Processing {len(symbols_to_process)} symbols: {symbols_to_process}")

        for i, symbol in enumerate(tqdm(symbols_to_process, desc="Processing symbols", file=sys.stdout, leave=True)):
            try:
                limit = config.get('trading.limit', 200)
                market_df = connector.get_market_data(symbol, limit=limit) # await 제거
                logging.info(f"\n--- Processing Symbol: {symbol} ---")
                
                if market_df.empty:
                    logging.warning(f"No market data fetched for {symbol}. Skipping.")
                    continue
                logging.info(f"Successfully fetched {len(market_df)} data points for {symbol}.")

                # 3. Indicator Calculation
                logging.info(f"[Step 3/7] Calculating technical indicators for {symbol}...")
                df_with_indicators = technical_analyzer.apply_indicators(market_df)
                latest_data = df_with_indicators.iloc[-1]
                logging.info(f"Technical indicators calculated for {symbol}.")

                # 4. Prepare data for LLM
                logging.info(f"[Step 4/7] Preparing data for LLM for {symbol}...")

                # Fetch dynamic balance
                balance_info = connector.fetch_balance()
                base_currency = symbol.split('/')[0]

                if not balance_info:
                     # Fallback for dev/test without API keys
                    logging.info("Could not fetch balance (no API keys?). Using mock balance for simulation.")
                    krw_balance = 1000000.0
                    coin_balance = 0.0
                else:
                    krw_balance = balance_info.get('KRW', {}).get('free', 0.0)
                    coin_balance = balance_info.get(base_currency, {}).get('free', 0.0)

                # Estimate coin value in KRW using current price
                coin_value_in_krw = coin_balance * latest_data['close']

                account_balance = {
                    'KRW': krw_balance,
                    base_currency: coin_balance,
                    f'{base_currency}_value_in_KRW': coin_value_in_krw
                }
                
                llm_input_data = {
                    "symbol": symbol,
                    "current_price": f"{latest_data['close']:.2f}",
                    "rsi": f"{latest_data['rsi']:.2f}",
                    "macd_hist": f"{latest_data['macd_hist']:.4f}",
                    "bollinger_band_status": f"Upper: {latest_data['bb_upper']:.2f}, Lower: {latest_data['bb_lower']:.2f}",
                    "ema_200": f"{latest_data['ema_200']:.2f}",
                    "account_balance_krw": f"{account_balance['KRW']:.2f}"
                }
                logging.info(f"Data for LLM for {symbol}:\n{json.dumps(llm_input_data, indent=2)}")

                # 5. LLM Decision Making
                logging.info(f"[Step 5/7] Getting decision from LLM for {symbol}...")
                decision_json = llm_client.get_decision(llm_input_data)
                logging.info(f"LLM raw decision for {symbol}:\n{json.dumps(decision_json, indent=2, ensure_ascii=False)}")

                # 6. Risk Validation
                logging.info(f"[Step 6/7] Validating trade against risk rules for {symbol}...")
                validated_trade = risk_manager.validate_trade(decision_json, account_balance, market_data={'rsi': latest_data['rsi'], 'symbol': symbol})

                if not validated_trade:
                    final_action = f"Rejected: {decision_json.get('decision', 'N/A')} for {symbol}"
                    logging.warning(f"Trade rejected by Risk Manager for {symbol}.")
                else:
                    logging.info(f"Trade validated: {validated_trade} for {symbol}")
                    # 7. Trade Execution
                    logging.info(f"[Step 7/7] Executing trade for {symbol}...")
                    order_executor.execute_trade(validated_trade, symbol=symbol)
                    final_action = validated_trade.get('order_type', 'N/A') + f" for {symbol}"

            except Exception as e:
                logging.error(f"An error occurred while processing {symbol}: {e}", exc_info=True)
                final_action = f"Error for {symbol}"

    except Exception as e:
        logging.error(f"An error occurred in the trading cycle: {e}", exc_info=True)
        final_action = "Error"
    
    finally:
        if connector: # Check if connector was successfully initialized
            connector.close() # await 제거
            logging.info("Connector closed.")
        summary_log = f"Cycle Summary: Final Action='{final_action}'"
        logging.info(summary_log)
        logging.info("=" * len(log_prefix) + "\n")


if __name__ == "__main__":
    setup_logging()
    
    # Run once at the start
    run_bot()

    # Schedule the bot to run every hour
    schedule.every(1).hour.do(run_bot)
    logging.info("Bot scheduled to run every 1 hour.")

    while True:
        schedule.run_pending()
        time.sleep(1)
