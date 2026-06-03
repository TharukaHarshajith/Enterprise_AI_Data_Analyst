def suggest_chart(columns):

    if not columns or len(columns) != 2:
        return "table"

    first_col = columns[0].lower()
    second_col = columns[1].lower()

    # Time-series data
    if any(token in first_col for token in ["date", "month", "year", "time", "day"]):
        return "line"

    if any(token in second_col for token in ["date", "month", "year", "time", "day"]):
        return "line"

    return "bar"