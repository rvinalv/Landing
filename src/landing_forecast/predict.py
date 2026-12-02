from functools import lru_cache

import pandas as pd
import torch
from chronos import Chronos2Pipeline

from landing_forecast.data.data import load_main


@lru_cache
def load_model():

    pipeline = Chronos2Pipeline.from_pretrained(
        "amazon/chronos-2",
        device_map="cuda" if torch.accelerator.is_available() else "cpu"
    )

    return pipeline

def predict(
        revid: int,
        forecast_months: int = 24,
        only_budget: bool = False
        ):

    main_df, mapping_inverse = load_main(
        revid=revid,
        only_budget=only_budget
        )

    pipeline = load_model()
    results = pipeline.predict_df(
        main_df,
        # future_df=future_df,
        prediction_length=forecast_months,  # Number of steps to forecast
        quantile_levels=[0.1, 0.5, 0.9],  # Quantiles for probabilistic forecast
        id_column="rayvarzid",  # Column identifying different time series
        timestamp_column="date",  # Column with datetime information
        target="qty",  # Column(s) with time series values to predict
    )

    results["shmonth"] = results["date"].map(mapping_inverse)
    results["shmonth"] = results["shmonth"].astype("int")
    results["rayvarzid"] = results["rayvarzid"].astype("int")
    results["qty"] = results["predictions"].where(results["predictions"] >= 0, 0)
    results["flag"] = 2

    results = results[['rayvarzid', 'shmonth', 'qty', 'flag', 'date']]
    final_df = pd.concat([main_df, results])
    final_df.reset_index(drop = True, inplace = True)

    return final_df, results
