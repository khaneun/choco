import schedule
import time
import logging
import pandas as pd
import sys # Add sys import (colorama 때문에 필요)
import colorama # Import colorama

from src.market_data.connector import Connector
from src.market_data.technical import Technical
from src.brain.llm_client import LLMClient
from src.governance.risk_manager import RiskManager
from src.execution.order_executor import OrderExecutor

def setup_logging():
    """Sets up logging to both console and a file."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler("trade.log"),
            logging.StreamHandler()
        ],
        force=True # Force logging configuration
    )
    colorama.init() # Initialize colorama for Windows cmd.exe

import json
from tqdm import tqdm # Import tqdm for progress bar (동기 버전)

def run_bot(): # async 제거
    """The main function to run the trading bot."""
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

        logging.info("[Step 2/7] Fetching all available symbols...")
        all_symbols = connector.get_all_symbols() # await 제거
        logging.info(f"Found {len(all_symbols)} symbols: {all_symbols}")

        # Create a list of tasks to fetch market data for all symbols sequentially
        # all_market_dfs = await asyncio.gather(*market_data_tasks, return_exceptions=True) # 비동기 코드 제거

        for i, symbol in enumerate(tqdm(all_symbols, desc="Processing symbols", file=sys.stdout, leave=True)):
            # market_df = all_market_dfs[i] # 비동기 코드 제거
            # 동기 방식으로 각 심볼에 대해 데이터를 가져옵니다.
            try:
                market_df = connector.get_market_data(symbol, limit=200) # await 제거
                logging.info(f"\n--- Processing Symbol: {symbol} ---") # tqdm.write 대신 logging.info
                
                if market_df.empty:
                    logging.warning(f"No market data fetched for {symbol}. Skipping.") # tqdm.write 대신 logging.warning
                    continue
                logging.info(f"Successfully fetched {len(market_df)} data points for {symbol}.") # tqdm.write 대신 logging.info

                # 3. Indicator Calculation
                logging.info(f"[Step 3/7] Calculating technical indicators for {symbol}...") # tqdm.write 대신 logging.info
                df_with_indicators = technical_analyzer.apply_indicators(market_df)
                latest_data = df_with_indicators.iloc[-1]
                logging.info(f"Technical indicators calculated for {symbol}.") # tqdm.write 대신 logging.info

                # 4. Prepare data for LLM
                logging.info(f"[Step 4/7] Preparing data for LLM for {symbol}...") # tqdm.write 대신 logging.info
                # TODO: account_balance와 llm_input_data를 동적으로 구성하도록 수정 필요
                # 현재는 BTC/KRW에 맞춰져 있으므로, 다른 심볼에 대해서는 임시적으로 처리
                account_balance = {
                    'KRW': 100000.0, # 예시 값
                    symbol.split('/')[0]: 0.01, # 예시 값
                    f'{symbol.split("/")[0]}_value_in_KRW': latest_data['close'] * 0.01 # 예시 값
                }
                
                llm_input_data = {
                    "symbol": symbol,
                    "current_price": f"{latest_data['close']:.2f}", # f-string 따옴표 수정
                    "rsi": f"{latest_data['rsi']:.2f}", # f-string 따옴표 수정
                    "macd_hist": f"{latest_data['macd_hist']:.4f}",
                    "bollinger_band_status": f"Upper: {latest_data['bb_upper']:.2f}, Lower: {latest_data['bb_lower']:.2f}",
                    "ema_200": f"{latest_data['ema_200']:.2f}",
                    "account_balance_krw": f"{account_balance['KRW']:.2f}"
                }
                logging.info(f"Data for LLM for {symbol}:\n{json.dumps(llm_input_data, indent=2)}") # tqdm.write 대신 logging.info

                # 5. LLM Decision Making
                logging.info(f"[Step 5/7] Getting decision from LLM for {symbol}...") # tqdm.write 대신 logging.info
                decision_json = llm_client.get_decision(llm_input_data)
                logging.info(f"LLM raw decision for {symbol}:\n{json.dumps(decision_json, indent=2, ensure_ascii=False)}") # tqdm.write 대신 logging.info

                # 6. Risk Validation
                logging.info(f"[Step 6/7] Validating trade against risk rules for {symbol}...") # tqdm.write 대신 logging.info
                validated_trade = risk_manager.validate_trade(decision_json, account_balance, market_data={'rsi': latest_data['rsi'], 'symbol': symbol})

                if not validated_trade:
                    final_action = f"Rejected: {decision_json.get('decision', 'N/A')} for {symbol}" # f-string 따옴표 수정
                    logging.warning(f"Trade rejected by Risk Manager for {symbol}.") # tqdm.write 대신 logging.warning
                else:
                    logging.info(f"Trade validated: {validated_trade} for {symbol}") # tqdm.write 대신 logging.info
                    # 7. Trade Execution
                    logging.info(f"[Step 7/7] Executing trade for {symbol}...") # tqdm.write 대신 logging.info
                    order_executor.execute_trade(validated_trade)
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
    run_bot() # asyncio.run(run_bot()) 제거

    # Schedule the bot to run every hour
    schedule.every(1).hour.do(run_bot) # 비동기 함수 스케줄링 예시 제거
    logging.info("Bot scheduled to run every 1 hour.")

    while True:
        schedule.run_pending()
        time.sleep(1)
