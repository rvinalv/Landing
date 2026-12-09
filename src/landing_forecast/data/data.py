import datetime as dt

import pandas as pd

from landing_forecast.data.connections import engine, engine_insert
from landing_forecast.data.query import (
    actual_query,
    budget_query,
    dimdate_query,
    params_query,
)


def get_params(revid: int) -> dict:

    params_df = pd.read_sql(
        params_query.format(revid=revid),
        engine
    )

    if params_df.empty:
        raise ValueError(f"No parameters found for revid={revid}")

    return dict(zip(
        ('maxsh', 'revname', 'lastActiveBudgetDemand'),
        params_df.iloc[0]
    ))

def load_data(revid: int):

    params = get_params(revid)

    dim_date = pd.read_sql(dimdate_query, engine)

    def fetch_data(query: str, flag: int) -> pd.DataFrame:

        df = pd.read_sql(
            sql=query.format(**params),
            con=engine
        )

        df["flag"] = flag

        return (
            df.sort_values(
                by=["rayvarzid", "shmonth"]
            )
            .reset_index(drop=True)
        )

    actual_df = fetch_data(actual_query, 0)
    budget_df = fetch_data(budget_query, 1)

    mapping = {dim_date.loc[i, 'shmonth']: dim_date.loc[i, 'date'] for i in dim_date.index}
    mapping_inverse = {b:a for a, b in mapping.items()}

    return dim_date, actual_df, budget_df, mapping, mapping_inverse

def load_main(revid: int,
              only_budget: bool):

    _, actual_df, budget_df, mapping, mapping_inverse = load_data(revid)

    if only_budget:
        main_df = budget_df.copy()
    else:
        main_df = pd.concat([actual_df, budget_df])

    main_df["shmonth"] = main_df["shmonth"].astype(int)
    main_df["date"] = main_df["shmonth"].map(mapping)
    main_skus = budget_df.groupby("rayvarzid")["qty"].max().reset_index()
    main_skus = main_skus.loc[main_skus["qty"] != 0]
    main_df = main_df.loc[main_df["rayvarzid"].isin(main_skus["rayvarzid"])]

    return main_df, mapping_inverse

def write_data(df: pd.DataFrame,
               revid: int,
               start_month: int,
               end_month: int
               ):

    params = get_params(revid)
    upload = df.copy()
    upload["shmonth"] = upload["shmonth"].astype("int")
    upload["qty"] = upload["qty"].astype("float")
    upload['flag'] = 2
    upload['revisionname'] = params["revname"]
    upload['InsertDate'] = dt.date.today().strftime("%Y-%m-%d")
    upload['islast'] = 0
    upload.drop('date', axis=1, inplace = True)
    upload = upload.loc[(upload["shmonth"] >= start_month) & (upload["shmonth"] <= end_month)].reset_index(drop=True)

    upload.to_sql(
        name = 'NewLanding',
        con=engine_insert,
        if_exists='append',
        index=False
    )
