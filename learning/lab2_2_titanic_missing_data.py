from pathlib import Path

import pandas as pd


LAB_DIR = Path(__file__).resolve().parent
DATA_PATH = LAB_DIR / "data" / "titanic.csv"
RESULTS_DIR = LAB_DIR / "results"


def main():
    dataframe = pd.read_csv(DATA_PATH)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    results = {
        "dropna_any_missing_row": dataframe.dropna(),
        "dropna_all_missing_row": dataframe.dropna(how="all"),
        "dropna_columns_with_missing": dataframe.dropna(axis=1),
    }

    summary_rows = []
    for method, result in results.items():
        result.to_csv(
            RESULTS_DIR / f"lab2_2_{method}.csv",
            index=False,
            encoding="utf-8-sig",
        )
        summary_rows.append(
            {
                "method": method,
                "rows_before": len(dataframe),
                "rows_after": len(result),
                "rows_removed": len(dataframe) - len(result),
                "columns_before": len(dataframe.columns),
                "columns_after": len(result.columns),
                "columns_removed": len(dataframe.columns) - len(result.columns),
            }
        )

    summary = pd.DataFrame(summary_rows)
    summary.to_csv(
        RESULTS_DIR / "lab2_2_dropna_summary.csv",
        index=False,
        encoding="utf-8-sig",
    )

    print("Missing values before dropna:")
    print(dataframe.isna().sum().to_string())
    print("\nRows and columns before/after each operation:")
    print(summary.to_string(index=False))
    print(f"\nResults saved in: {RESULTS_DIR}")


if __name__ == "__main__":
    main()
