import json
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

PRICE_PER_MILLION_INDEXED_LINES = 2.20
PRICE_PER_GB_INGESTED = 0.10

DATA_FILE = "data/log_volume_daily.csv"

OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)


def calculate_daily_cost(indexed_lines, ingested_gb):
    indexed_cost = (
        indexed_lines / 1_000_000
    ) * PRICE_PER_MILLION_INDEXED_LINES

    ingestion_cost = (
        ingested_gb * PRICE_PER_GB_INGESTED
    )

    return indexed_cost + ingestion_cost


def create_daily_lines_chart(df):
    plt.figure(figsize=(12, 6))

    for service in df["service"].unique():

        service_df = df[
            df["service"] == service
        ]

        plt.plot(
            service_df["date"],
            service_df["ingested_lines"],
            label=service
        )

    plt.title("Daily Ingested Log Lines")
    plt.xlabel("Date")
    plt.ylabel("Lines")
    plt.legend()

    plt.tight_layout()

    plt.savefig(
        OUTPUT_DIR / "daily-lines.png"
    )

    plt.close()


def create_weekday_chart(df):

    df["day_type"] = (
        df["date"]
        .dt.dayofweek
        .apply(
            lambda x:
            "Weekend"
            if x >= 5
            else "Weekday"
        )
    )

    averages = (
        df.groupby("day_type")
        ["ingested_lines"]
        .mean()
    )

    plt.figure(figsize=(6, 4))

    plt.bar(
        averages.index,
        averages.values
    )

    plt.title(
        "Weekday vs Weekend"
    )

    plt.ylabel(
        "Average Lines"
    )

    plt.tight_layout()

    plt.savefig(
        OUTPUT_DIR /
        "weekend-vs-weekday.png"
    )

    plt.close()


def calculate_summary(df):

    services = []

    for service in df["service"].unique():

        service_df = df[
            df["service"] == service
        ]

        avg_lines = int(
            service_df[
                "ingested_lines"
            ].mean()
        )

        avg_cost = calculate_daily_cost(
            service_df[
                "indexed_lines"
            ].mean(),

            service_df[
                "ingested_gb"
            ].mean()
        )

        yearly_cost = (
            avg_cost * 365
        )

        services.append(
            {
                "service":
                    service,

                "average_daily_lines":
                    avg_lines,

                "estimated_yearly_cost":
                    round(
                        yearly_cost,
                        2
                    )
            }
        )

    services.sort(
        key=lambda x:
        x[
            "estimated_yearly_cost"
        ],
        reverse=True
    )

    return {
        "biggest_service":
            services[0],

        "services":
            services
    }


def save_summary(summary):

    with open(
        OUTPUT_DIR /
        "summary.json",
        "w"
    ) as file:

        json.dump(
            summary,
            file,
            indent=4
        )


def main():

    print(
        "Loading CSV..."
    )

    df = pd.read_csv(
        DATA_FILE
    )

    df["date"] = pd.to_datetime(
        df["date"]
    )

    create_daily_lines_chart(df)

    create_weekday_chart(df)

    summary = calculate_summary(df)

    save_summary(summary)

    print(
        "\nAnalysis Complete"
    )

    print(
        "\nLargest Service:"
    )

    print(
        summary[
            "biggest_service"
        ]["service"]
    )

    print(
        "\nEstimated Yearly Cost:"
    )

    print(
        summary[
            "biggest_service"
        ][
            "estimated_yearly_cost"
        ]
    )


if __name__ == "__main__":
    main()
