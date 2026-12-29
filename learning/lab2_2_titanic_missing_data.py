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

    results = {
        "dropna_any_missing_row": (
            "dropna() - Xóa dòng có giá trị thiếu",
            dataframe.dropna(),
        ),
        "dropna_all_missing_row": (
            "dropna(how='all') - Xóa dòng trống hoàn toàn",
            dataframe.dropna(how="all"),
        ),
        "dropna_columns_with_missing": (
            "dropna(axis=1) - Xóa cột có giá trị thiếu",
            dataframe.dropna(axis=1),
        ),
    }

    summary_rows = []
    for filename, (method, result) in results.items():
        result.rename(columns=TITANIC_COLUMN_LABELS).to_csv(
            RESULTS_DIR / f"lab2_2_{filename}.csv",
            index=False,
            encoding="utf-8-sig",
        )
        summary_rows.append(
            {
                "Phương pháp": method,
                "Dòng trước": len(dataframe),
                "Dòng sau": len(result),
                "Dòng bị xóa": len(dataframe) - len(result),
                "Cột trước": len(dataframe.columns),
                "Cột sau": len(result.columns),
                "Cột bị xóa": len(dataframe.columns) - len(result.columns),
            }
        )

    summary = pd.DataFrame(summary_rows)
    summary.to_csv(
        RESULTS_DIR / "lab2_2_dropna_summary.csv",
        index=False,
        encoding="utf-8-sig",
    )

    print("Số giá trị thiếu trước khi áp dụng dropna():")
    print(dataframe.isna().sum().to_string())
    print("\nSố dòng và cột trước/sau mỗi phương pháp:")
    print(summary.to_string(index=False))
    print(f"\nĐã lưu kết quả tại: {RESULTS_DIR}")


if __name__ == "__main__":
    main()
