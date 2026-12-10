from io import BytesIO


def export_csv(df):

    return df.to_csv(
        index=False
    ).encode("utf-8-sig")


def export_excel(df):

    output = BytesIO()

    with __import__("pandas").ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

        df.to_excel(
            writer,
            sheet_name="Query Results",
            index=False
        )

    return output.getvalue()