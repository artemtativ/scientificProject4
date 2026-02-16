import pandas as pd
import matplotlib.pyplot as plt

def create_simple_plot(df, output="plot.png"):
    print("Creating plot...")

    numeric_cols = df.select_dtypes(include="number").columns
    print("Numeric columns:", numeric_cols)

    if len(numeric_cols) == 0:
        print("No numeric columns found")
        return

    col = numeric_cols[0]

    plt.figure(figsize=(8, 5))
    plt.hist(df[col], bins=5)
    plt.title(f"Histogram of {col}")
    plt.xlabel(col)
    plt.ylabel("Frequency")
    plt.grid(True)

    plt.savefig(output)
    plt.close()

    print("Plot saved:", output)


def load_data(path):
    print("Loading file: " + path)

    try:
        if path.lower().endswith(".csv"):
            df = pd.read_csv(path)
        elif path.lower().endswith((".xlsx", ".xls")):
            df = pd.read_excel(path)
        else:
            print("Error: only .csv and .xlsx supported")
            return None

        print("Data loaded. Rows: " + str(df.shape[0]) + ", Columns: " + str(df.shape[1]))

        # duplicates
        duplicate_count = df.duplicated().sum()
        print("Duplicates found: " + str(duplicate_count))

        # missing values
        miss = df.isnull().sum()
        miss = miss[miss > 0]
        if not miss.empty:
            print("Missing values:")
            print(miss)
        else:
            print("No missing values")

        # data types
        print("Column types:")
        print(df.dtypes)

        # simple outlier check (IQR)
        nums = df.select_dtypes(include="number").columns
        for col in nums:
            q1 = df[col].quantile(0.25)
            q3 = df[col].quantile(0.75)
            iqr = q3 - q1
            low = q1 - 1.5 * iqr
            high = q3 + 1.5 * iqr
            outs = df[(df[col] < low) | (df[col] > high)].shape[0]
            if outs > 0:
                print("Possible outliers in " + col + ": " + str(outs))

        return df

    except FileNotFoundError:
        print("File not found: " + path)
        return None
    except Exception as e:
        print("Error reading file: " + str(e))
        return None


def clean_data(df):
    if df is None:
        return None

    print("Starting data cleaning")

    # remove duplicates
    before = len(df)
    df = df.drop_duplicates()
    print("Duplicates removed: " + str(before - len(df)))

    # fill missing
    nums = df.select_dtypes(include="number").columns
    cats = df.select_dtypes(include=["object", "category"]).columns

    for col in nums:
        if df[col].isnull().any():
            med = df[col].median()
            df[col] = df[col].fillna(med)
            print(col + " missing filled with median: " + str(med))

    for col in cats:
        if df[col].isnull().any():
            mod = df[col].mode()[0]
            df[col] = df[col].fillna(mod)
            print(col + " missing filled with mode: " + str(mod))

    # dates
    for col in df.columns:
        if "date" in col.lower():
            df[col] = pd.to_datetime(df[col], errors="coerce")
            print(col + " converted to datetime")

    # one-hot encoding
    if len(cats) > 0:
        df = pd.get_dummies(df, columns=cats, drop_first=True, dtype=int)
        print("Categories encoded (one-hot)")

    # simple normalization 0-1
    for col in nums:
        mx = df[col].max()
        if mx > 0:
            df[col] = df[col] / mx
            print(col + " normalized (0-1)")

    print("Cleaning finished")
    return df


def analyze_data(df):
    if df is None:
        return None

    print("Basic data analysis")
    stats = df.describe(include="all")
    print(stats)

    # отдельно выделяем ключевые метрики
    print("\nKey statistics:")
    numeric = df.select_dtypes(include="number")
    if not numeric.empty:
        print("Mean:\n" + str(numeric.mean()))
        print("\nMedian:\n" + str(numeric.median()))
        print("\nMode (first value):\n" + str(numeric.mode().iloc[0]))

    return stats


def save_report(df, stats, out="report.xlsx"):
    if df is None:
        return

    print("Saving report to: " + out)

    with pd.ExcelWriter(out, engine="openpyxl") as w:
        df.to_excel(w, sheet_name="Cleaned", index=False)
        if stats is not None:
            stats.to_excel(w, sheet_name="Stats")

    print("Report saved")


# main
if __name__ == "__main__":
    print("Script started")

    file_path = "data.csv"          # change this to your file name

    data = load_data(file_path)

    if data is not None:
        cleaned = clean_data(data.copy())
        result_stats = analyze_data(cleaned)
        save_report(cleaned, result_stats, "final_report.xlsx")

        create_simple_plot(cleaned, "simple_plot.png")
    print("Script finished")