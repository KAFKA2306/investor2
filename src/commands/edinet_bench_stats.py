import pandas as pd

from src.io.edinet_bench import (
    load_earnings_forecast,
    load_fraud_detection,
    load_industry_prediction,
)


def print_section(title: str) -> None:
    print(f"\n{title}")
    print("=" * 40)


def analyze_dataset(name: str, df: pd.DataFrame, label_col: str) -> None:
    print_section(f"Analysis for: {name}")
    print(f"Total Rows: {len(df)}")
    print(f"Unique Companies (EDINET Code): {df['edinet_code'].nunique()}")

    if label_col in df.columns:
        print("\nLabel Distribution:")
        counts = df[label_col].value_counts()
        percentages = counts.div(counts.sum()) * 100
        for (label, count), percent in zip(counts.items(), percentages, strict=True):
            print(f"  - Label {label}: {count} ({percent:.2f}%)")

    if "summary" in df.columns and isinstance(df["summary"].iloc[0], str):
        avg_len = df["summary"].str.len().mean()
        print(f"\nAverage Summary Length: {avg_len:.2f} characters")


def main() -> None:
    print("EDINET-Bench Statistics Master")
    for name, load, label_col in (
        ("Fraud Detection", load_fraud_detection, "label"),
        ("Earnings Forecast", load_earnings_forecast, "label"),
        ("Industry Prediction", load_industry_prediction, "industry"),
    ):
        try:
            dataset = load("train")
            analyze_dataset(f"{name} (Train)", dataset, label_col)
            if label_col == "industry":
                print("\nTop 10 Industries:")
                for industry, count in dataset["industry"].value_counts().head(10).items():
                    print(f"  - {industry}: {count}")
        except Exception as error:
            print(f"Error loading {name}: {error}")
    print("\nStatistics calculation complete.")


if __name__ == "__main__":
    main()
