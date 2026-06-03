import pandas as pd

def generate_kpis(df):

    # =====================================
    # EMPTY KPI DICTIONARY
    # =====================================

    kpis = {}

    # =====================================
    # CHECK EMPTY DATAFRAME
    # =====================================

    if df.empty:

        return {
            "message": "No data available"
        }

    # =====================================
    # DETECT NUMERIC COLUMNS
    # =====================================

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    # =====================================
    # IF NO NUMERIC COLUMNS
    # =====================================

    if len(numeric_columns) == 0:

        return {
            "message": "No numeric columns found"
        }

    # =====================================
    # PRIMARY METRIC COLUMN
    # =====================================

    metric_col = numeric_columns[0]

    # =====================================
    # BASIC KPIs
    # =====================================

    kpis["metric_column"] = metric_col

    kpis["total"] = round(
        float(df[metric_col].sum()),
        2
    )

    kpis["average"] = round(
        float(df[metric_col].mean()),
        2
    )

    kpis["maximum"] = round(
        float(df[metric_col].max()),
        2
    )

    kpis["minimum"] = round(
        float(df[metric_col].min()),
        2
    )

    kpis["count"] = int(
        df[metric_col].count()
    )

    # =====================================
    # TOP CATEGORY DETECTION
    # =====================================

    non_numeric_columns = df.select_dtypes(
        exclude="number"
    ).columns.tolist()

    if len(non_numeric_columns) > 0:

        category_col = non_numeric_columns[0]

        # Row with max metric
        top_row = df.loc[
            df[metric_col].idxmax()
        ]

        kpis["top_category_column"] = category_col

        kpis["top_category"] = str(
            top_row[category_col]
        )

        kpis["top_category_value"] = round(
            float(top_row[metric_col]),
            2
        )

    # =====================================
    # GROWTH PERCENTAGE (OPTIONAL)
    # Only if dataframe has >1 rows
    # =====================================

    if len(df) > 1:

        first_value = df[metric_col].iloc[0]

        last_value = df[metric_col].iloc[-1]

        if first_value != 0:

            growth_percentage = (
                (
                    last_value - first_value
                ) / first_value
            ) * 100

            kpis["growth_percentage"] = round(
                float(growth_percentage),
                2
            )

    # =====================================
    # RETURN KPI JSON
    # =====================================

    return kpis