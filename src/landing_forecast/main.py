import argparse

from landing_forecast.data.data import write_data
from landing_forecast.predict import predict

if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Generate demand forecasts."
    )

    parser.add_argument(
        "--revid",
        type=int,
        required=True,
        help="Revision ID"
    )

    parser.add_argument(
        "--forecasts",
        type=int,
        default=24,
        help="Number of months to forecast (default: 24)"
    )

    parser.add_argument(
            "--start",
            type=int,
            required=True,
            help="First landing month"
        )

    parser.add_argument(
                "--end",
                type=int,
                required=True,
                help="Last landing month"
            )
    
    parser.add_argument(
        "--budget",
        action="store_true",
        help="Use budget data only"
    )

    args = parser.parse_args()

    final_df, results = predict(
        revid=args.revid,
        forecast_months=args.forecasts,
        only_budget=args.budget
    )

    write_data(
        df=final_df,
        revid=args.revid,
        start_month=args.start,
        end_month=args.end
    )
