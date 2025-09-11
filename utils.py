import requests
import pandas as pd
from db.get_data import get_symbol_data
from models import Category, TradeDirection

data_reshample_dict = {
    Category.FIVE_MINUTE:"5T",
    Category.FIFTEEN_MINUTE:"15T",
    Category.THIRTY_MINUTE:"30T",
    Category.ONE_HOUR:"1h",
    Category.THREE_HOUR:"3h",
    Category.SIX_HOUR:"6h",
    Category.TWEELVE_HOUR:"12h",
    Category.ONE_DAY:"1D",
    Category.WEEKLY:"1W",
    Category.MONTHLY:"1M",
    Category.THREE_MONTH:"3M",
    Category.SIX_MONTH:"6M",
    Category.ONE_YEAR:"1Y",
    Category.ONE_MINUTE:"1T",
}






# def get_candle_data(timeline,symbol, start_date, end_date, open_time, close_time
#                            , open_price, close_price):

#     df = get_symbol_data(symbol, start_date, end_date, columns=["time", "open", "high", "low", "close", "volume", "symbol"])
#     result = []
#     if not df.empty:
#         df['time'] = pd.to_datetime(df['time'])
#         df.set_index('time', inplace=True)

#         # Resample to 5-hour intervals with OHLC (Open-High-Low-Close) aggregation
#         ohlc_dict = {
#             'open': 'first',
#             'high': 'max',
#             'low': 'min',
#             'close': 'last',
#             'volume': 'sum'
#         }
#         # Group by 5-hour intervals
#         grouped = df.resample(data_reshample_dict[timeline]).agg(ohlc_dict)

#         # Reset index to make 'date' a column again
#         grouped.reset_index(inplace=True)
#         grouped.dropna(inplace=True)
#         # Convert to list of dictionaries (if needed)
#         result = grouped.to_dict('records')
#         return result
#     else:
#         return []


import pandas as pd

def get_candle_data(
    timeline,
    symbol,
    start_date,
    end_date,
    open_time,
    close_time,
    open_price,
    close_price,
    direction:TradeDirection,
    pip_size=0.0001
):
    df = get_symbol_data(
        symbol,
        start_date,
        end_date,
        columns=["time", "open", "high", "low", "close", "volume", "symbol"]
    )
    result = []
    if not df.empty:
        df['time'] = pd.to_datetime(df['time'])
        df.set_index('time', inplace=True)

        # Resample data
        ohlc_dict = {
            'open': 'first',
            'high': 'max',
            'low': 'min',
            'close': 'last',
            'volume': 'sum'
        }
        grouped = df.resample(data_reshample_dict[timeline]).agg(ohlc_dict)

        grouped.reset_index(inplace=True)
        grouped.dropna(inplace=True)

        # --- Calculate MAE / MFE ---
        # Restrict to period between open_time and close_time
        open_time = pd.to_datetime(open_time).tz_localize("UTC")
        close_time = pd.to_datetime(close_time).tz_localize("UTC")

        # Restrict to period between open_time and close_time
        trade_period = grouped[(grouped['time'] >= open_time) &
                            (grouped['time'] <= close_time)]

        mae = mfe = mae_pips = mfe_pips = None
        mae_time = mfe_time = None

        if not trade_period.empty:
            highs = trade_period[['time', 'high']]
            lows = trade_period[['time', 'low']]

            if direction == TradeDirection.long:  # long
                # Favorable = highest high
                mfe_row = highs.loc[highs['high'].idxmax()]
                mfe = mfe_row['high'] - open_price
                mfe_time = mfe_row['time']

                # Adverse = lowest low
                mae_row = lows.loc[lows['low'].idxmin()]
                mae = mae_row['low'] - open_price
                mae_time = mae_row['time']

            else:  # short
                # Favorable = lowest low
                mfe_row = lows.loc[lows['low'].idxmin()]
                mfe = open_price - mfe_row['low']
                mfe_time = mfe_row['time']

                # Adverse = highest high
                mae_row = highs.loc[highs['high'].idxmax()]
                mae = open_price - mae_row['high']
                mae_time = mae_row['time']

            # Convert to pips
            mfe_pips = mfe / pip_size
            mae_pips = mae / pip_size
            grouped['time'] = pd.to_datetime(grouped['time'])
            # Convert to New York time
            grouped['time_est'] = grouped['time'].dt.tz_convert('America/Chicago')
            result = grouped.to_dict('records')
            return {
                "candles": result,
                "mae": mae,
                "mfe": mfe,
                "mae_time": mae_time,
                "mfe_time": mfe_time,
                "mae_pips": mae_pips,
                "mfe_pips": mfe_pips,
                "direction": direction
            }
    else:
        return []