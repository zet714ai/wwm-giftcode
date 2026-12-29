from pathlib import Path

import pandas as pd


LAB_DIR = Path(__file__).resolve().parent
DATA_PATH = LAB_DIR / "data" / "titanic.csv"
RESULTS_DIR = LAB_DIR / "results"
TITANIC_COLUMN_LABELS = {
    "PassengerId": "Mã hành khách",
    "Survived": "Sống sót",
    "Pclass": "Hạng vé",
    "Name": "Họ tên",
    "Sex": "Giới tính",
    "Age": "Tuổi",
    "SibSp": "Số anh/chị/em hoặc vợ/chồng",
    "Parch": "Số cha/mẹ hoặc con",
    "Ticket": "Mã vé",
    "Fare": "Giá vé",
    "Cabin": "Mã cabin",
    "Embarked": "Cảng lên tàu",
}


def main():
    dataframe = pd.read_csv(DATA_PATH)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    missing_counts = dataframe.isna().sum()
    missing_summary = pd.DataFrame(
        {
            "Số ô thiếu": missing_counts,
            "Tỷ lệ thiếu (%)": (missing_counts / len(dataframe) * 100).round(2),
        }
    )
    missing_summary.index.name = "Tên cột"
    missing_summary.to_csv(
        RESULTS_DIR / "lab2_1_missing_summary.csv",
        encoding="utf-8-sig",
    )

    age = dataframe["Age"]
    comparison = pd.DataFrame(
        {
            "Mã hành khách": dataframe["PassengerId"],
            "Tuổi gốc": age,
            "Tuổi điền 0": age.fillna(0),
            "Tuổi điền dòng trước (ffill)": age.ffill(),
            "Tuổi điền dòng sau (bfill)": age.bfill(),
            "Tuổi thay NaN bằng -88": age.replace(float("nan"), -88),
            "Tuổi nội suy tuyến tính": age.interpolate(
                method="linear",
                limit_direction="forward",
            ),
            "Cảng lên tàu gốc": dataframe["Embarked"],
            "Cảng lên tàu điền Unknown": dataframe["Embarked"].fillna("Unknown"),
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
    filled_dataframe.rename(columns=TITANIC_COLUMN_LABELS).to_csv(
        RESULTS_DIR / "lab2_1_titanic_fillna.csv",
        index=False,
        encoding="utf-8-sig",
    )

    print("Số giá trị thiếu trước khi xử lý:")
    print(missing_summary.to_string())
    print(
        "\nSố ô thiếu còn lại sau khi điền Tuổi, Mã cabin và Cảng lên tàu:",
        int(filled_dataframe[["Age", "Cabin", "Embarked"]].isna().sum().sum()),
    )
    print(f"Đã lưu kết quả tại: {RESULTS_DIR}")


if __name__ == "__main__":
    main()
