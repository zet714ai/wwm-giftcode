from pathlib import Path

import pandas as pd


LAB_DIR = Path(__file__).resolve().parent
DATA_PATH = LAB_DIR / "data" / "titanic.csv"
RESULTS_DIR = LAB_DIR / "results"


def main():
    dataframe = pd.read_csv(DATA_PATH)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    missing_counts = dataframe.isna().sum()
    missing_summary = pd.DataFrame(
        {
            "missing_count": missing_counts,
            "missing_percent": (missing_counts / len(dataframe) * 100).round(2),
        }
    )
    missing_summary.index.name = "column"
    missing_summary.to_csv(
        RESULTS_DIR / "lab2_1_missing_summary.csv",
        encoding="utf-8-sig",
    )

    age = dataframe["Age"]
    comparison = pd.DataFrame(
        {
            "PassengerId": dataframe["PassengerId"],
            "Age_original": age,
            "Age_fillna_zero": age.fillna(0),
            "Age_ffill": age.ffill(),
            "Age_bfill": age.bfill(),
            "Age_replace_minus_88": age.replace(float("nan"), -88),
            "Age_interpolate_linear": age.interpolate(
                method="linear",
                limit_direction="forward",
            ),
            "Embarked_original": dataframe["Embarked"],
            "Embarked_fillna_unknown": dataframe["Embarked"].fillna("Unknown"),
        }
    )
    comparison.to_csv(
        RESULTS_DIR / "lab2_1_imputation_comparison.csv",
        index=False,
        encoding="utf-8-sig",
    )

    filled_dataframe = dataframe.fillna(
        {
            "Age": 0,
            "Cabin": "Unknown",
            "Embarked": "Unknown",
        }
    )
    filled_dataframe.to_csv(
        RESULTS_DIR / "lab2_1_titanic_fillna.csv",
        index=False,
        encoding="utf-8-sig",
    )

    print("Missing values before processing:")
    print(missing_summary.to_string())
    print(
        "\nMissing cells after filling Age, Cabin, and Embarked:",
        int(filled_dataframe[["Age", "Cabin", "Embarked"]].isna().sum().sum()),
    )
    print(f"Results saved in: {RESULTS_DIR}")


if __name__ == "__main__":
    main()
