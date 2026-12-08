
from pathlib import Path

import pandas as pd
from sqlalchemy import text

from src.database import get_database_engine


# --------------------------------------------------
# 1. PROJECT CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

REPORT_FOLDER = PROJECT_ROOT / "data" / "processed"

OUTPUT_FILE = REPORT_FOLDER / "banking_transaction_reports.xlsx"


# --------------------------------------------------
# 2. DATABASE REPORT QUERIES
# --------------------------------------------------

REPORT_QUERIES = {

    # All transactions, regardless of status
    "Daily All Status": """
        SELECT
            transaction_date,
            COUNT(*) AS transaction_count,
            SUM(amount) AS total_amount
        FROM transactions
        GROUP BY transaction_date
        ORDER BY transaction_date
    """,

    # Only successful transactions
    "Daily Successful": """
        SELECT
            transaction_date,
            COUNT(*) AS transaction_count,
            SUM(amount) AS total_amount
        FROM transactions
        WHERE status = 'SUCCESS'
        GROUP BY transaction_date
        ORDER BY transaction_date
    """,

    # Successful customer-wise summary
    "Customer Summary": """
        SELECT
            customer_id,
            COUNT(*) AS transaction_count,
            SUM(amount) AS total_transaction_value,
            SUM(CASE WHEN transaction_type = 'CREDIT'
                THEN amount ELSE 0 END) AS total_credit,
            SUM(CASE WHEN transaction_type = 'DEBIT'
                THEN amount ELSE 0 END) AS total_debit,
            SUM(CASE WHEN transaction_type = 'TRANSFER'
                THEN amount ELSE 0 END) AS total_transfer
        FROM transactions
        WHERE status = 'SUCCESS'
        GROUP BY customer_id
        ORDER BY total_transaction_value DESC
    """,

    # Successful transactions by channel
    "Channel Summary": """
        SELECT
            channel,
            COUNT(*) AS transaction_count,
            SUM(amount) AS total_amount
        FROM transactions
        WHERE status = 'SUCCESS'
        GROUP BY channel
        ORDER BY total_amount DESC
    """,

    # Successful credit, debit and transfer totals
    "Transaction Types": """
        SELECT
            transaction_type,
            COUNT(*) AS transaction_count,
            SUM(amount) AS total_amount
        FROM transactions
        WHERE status = 'SUCCESS'
        GROUP BY transaction_type
        ORDER BY total_amount DESC
    """,

    # Failed transactions
    "Failed Transactions": """
        SELECT
            transaction_id,
            customer_id,
            transaction_date,
            transaction_type,
            amount,
            channel,
            status
        FROM transactions
        WHERE status = 'FAILED'
        ORDER BY transaction_date
    """,

    # Pending transactions
    "Pending Transactions": """
        SELECT
            transaction_id,
            customer_id,
            transaction_date,
            transaction_type,
            amount,
            channel,
            status
        FROM transactions
        WHERE status = 'PENDING'
        ORDER BY transaction_date
    """,

    # Successful customer ranking
    "Customer Rankings": """
        SELECT
            customer_id,
            COUNT(*) AS transaction_count,
            SUM(amount) AS total_transaction_value,
            RANK() OVER (
                ORDER BY SUM(amount) DESC
            ) AS customer_rank
        FROM transactions
        WHERE status = 'SUCCESS'
        GROUP BY customer_id
        ORDER BY customer_rank
    """,

    # Monthly totals including all statuses
    "Monthly All Status": """
        SELECT
            DATE_FORMAT(transaction_date, '%Y-%m') AS transaction_month,
            COUNT(*) AS transaction_count,
            SUM(amount) AS total_amount
        FROM transactions
        GROUP BY DATE_FORMAT(transaction_date, '%Y-%m')
        ORDER BY transaction_month
    """,

    # Monthly totals for successful transactions only
    "Monthly Successful": """
        SELECT
            DATE_FORMAT(transaction_date, '%Y-%m') AS transaction_month,
            COUNT(*) AS transaction_count,
            SUM(amount) AS total_amount
        FROM transactions
        WHERE status = 'SUCCESS'
        GROUP BY DATE_FORMAT(transaction_date, '%Y-%m')
        ORDER BY transaction_month
    """
}


# --------------------------------------------------
# 3. DASHBOARD SUMMARY
# --------------------------------------------------

def get_dashboard_summary(engine):

    query = text("""
        SELECT
            COUNT(*) AS total_transactions,

            SUM(CASE WHEN status = 'SUCCESS'
                THEN 1 ELSE 0 END) AS successful_count,

            SUM(CASE WHEN status = 'FAILED'
                THEN 1 ELSE 0 END) AS failed_count,

            SUM(CASE WHEN status = 'PENDING'
                THEN 1 ELSE 0 END) AS pending_count,

            COALESCE(SUM(amount), 0) AS total_transaction_value,

            COALESCE(SUM(CASE WHEN status = 'SUCCESS'
                THEN amount ELSE 0 END), 0)
                AS successful_transaction_value,

            COALESCE(SUM(CASE
                WHEN status = 'SUCCESS'
                AND transaction_type = 'CREDIT'
                THEN amount ELSE 0 END), 0)
                AS successful_credit,

            COALESCE(SUM(CASE
                WHEN status = 'SUCCESS'
                AND transaction_type = 'DEBIT'
                THEN amount ELSE 0 END), 0)
                AS successful_debit,

            COALESCE(SUM(CASE
                WHEN status = 'SUCCESS'
                AND transaction_type = 'TRANSFER'
                THEN amount ELSE 0 END), 0)
                AS successful_transfer

        FROM transactions
    """)

    with engine.connect() as connection:
        result = connection.execute(query).mappings().one()

    dashboard = pd.DataFrame([
        ["Total Transactions", result["total_transactions"]],
        ["Successful Transactions", result["successful_count"]],
        ["Failed Transactions", result["failed_count"]],
        ["Pending Transactions", result["pending_count"]],
        ["Total Value - All Statuses",
         result["total_transaction_value"]],
        ["Successful Transaction Value",
         result["successful_transaction_value"]],
        ["Successful Credit",
         result["successful_credit"]],
        ["Successful Debit",
         result["successful_debit"]],
        ["Successful Transfer",
         result["successful_transfer"]]
    ], columns=["Metric", "Value"])

    return dashboard


# --------------------------------------------------
# 4. FETCH REPORT DATA
# --------------------------------------------------

def fetch_report_data(engine):

    reports = {}

    with engine.connect() as connection:

        for sheet_name, sql_query in REPORT_QUERIES.items():

            reports[sheet_name] = pd.read_sql_query(
                text(sql_query),
                connection
            )

    return reports


# --------------------------------------------------
# 5. EXCEL FORMATTING
# --------------------------------------------------

def format_excel_workbook(file_path):

    from openpyxl import load_workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter

    workbook = load_workbook(file_path)

    for worksheet in workbook.worksheets:

        # Header formatting
        for cell in worksheet[1]:

            cell.font = Font(
                bold=True,
                color="FFFFFF"
            )

            cell.fill = PatternFill(
                fill_type="solid",
                fgColor="1F4E78"
            )

            cell.alignment = Alignment(
                horizontal="center"
            )

        # Freeze header row
        worksheet.freeze_panes = "A2"

        # Enable filters
        if worksheet.max_row >= 2:
            worksheet.auto_filter.ref = worksheet.dimensions

        # Adjust column widths
        for column_cells in worksheet.columns:

            column_letter = get_column_letter(
                column_cells[0].column
            )

            max_length = 0

            for cell in column_cells:

                if cell.value is not None:

                    max_length = max(
                        max_length,
                        len(str(cell.value))
                    )

            worksheet.column_dimensions[
                column_letter
            ].width = min(max_length + 4, 32)

        # Format financial columns
        for column_cells in worksheet.columns:

            heading = str(
                column_cells[0].value or ""
            ).lower()

            financial_keywords = [
                 "amount",
                 "total_transaction_value",
                 "successful_transaction_value",
                 "credit",
                 "debit",
                "transfer",
                "balance"
            ]

            if any(
                keyword in heading
                for keyword in financial_keywords
            ):

                for cell in column_cells[1:]:

                    if isinstance(cell.value, (int, float)):
                        cell.number_format = '"₹"#,##0.00'

    workbook.save(file_path)




def build_visual_dashboard(file_path):

    from openpyxl import load_workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.chart import BarChart, LineChart, DoughnutChart, Reference
    from openpyxl.chart.label import DataLabelList

    workbook = load_workbook(file_path)

    # Read existing KPI data before replacing the old sheet
    old_sheet = workbook["Dashboard Summary"]

    metrics = {
        old_sheet.cell(row, 1).value:
        old_sheet.cell(row, 2).value
        for row in range(2, old_sheet.max_row + 1)
    }

    # Remove old table-style dashboard
    workbook.remove(old_sheet)

    # Create new dashboard as first worksheet
    dashboard = workbook.create_sheet(
        "Dashboard Summary", 0
    )

    dashboard.sheet_view.showGridLines = False

    # Dashboard column widths
    for column in "ABCDEFGHIJKL":
        dashboard.column_dimensions[column].width = 15

    # ------------------------------------------------
    # TITLE
    # ------------------------------------------------

    dashboard.merge_cells("A1:L2")

    title = dashboard["A1"]
    title.value = "BANKING TRANSACTION ANALYTICS DASHBOARD"

    title.font = Font(
        name="Arial",
        size=20,
        bold=True,
        color="FFFFFF"
    )

    title.fill = PatternFill(
        "solid",
        fgColor="17365D"
    )

    title.alignment = Alignment(
        horizontal="center",
        vertical="center"
    )

    dashboard.row_dimensions[1].height = 30
    dashboard.row_dimensions[2].height = 20

    dashboard.merge_cells("A3:L3")

    dashboard["A3"] = (
        "Executive Summary | Banking Transaction Processing Engine"
    )

    dashboard["A3"].font = Font(
        italic=True,
        color="666666",
        size=11
    )

    dashboard["A3"].alignment = Alignment(
        horizontal="center"
    )

    # ------------------------------------------------
    # KPI CARD FUNCTION
    # ------------------------------------------------

    def create_card(
        label_range,
        value_range,
        label,
        value,
        fill_color,
        currency=False
    ):

        dashboard.merge_cells(label_range)
        dashboard.merge_cells(value_range)

        label_cell = dashboard[label_range.split(":")[0]]
        value_cell = dashboard[value_range.split(":")[0]]

        label_cell.value = label
        value_cell.value = value

        label_cell.font = Font(
            bold=True,
            color="FFFFFF",
            size=11
        )

        label_cell.fill = PatternFill(
            "solid",
            fgColor=fill_color
        )

        label_cell.alignment = Alignment(
            horizontal="center",
            vertical="center"
        )

        value_cell.font = Font(
            bold=True,
            color="FFFFFF",
            size=19
        )

        value_cell.fill = PatternFill(
            "solid",
            fgColor=fill_color
        )

        value_cell.alignment = Alignment(
            horizontal="center",
            vertical="center"
        )

        if currency:
            value_cell.number_format = '"₹"#,##0.00'

        # Apply fill to all cells in merged card areas
        for cell_range in [label_range, value_range]:

            for row in dashboard[cell_range]:

                for cell in row:

                    cell.fill = PatternFill(
                        "solid",
                        fgColor=fill_color
                    )

    # ------------------------------------------------
    # TRANSACTION KPI CARDS
    # ------------------------------------------------

    create_card(
        "A5:C5", "A6:C7",
        "TOTAL TRANSACTIONS",
        metrics["Total Transactions"],
        "4472C4"
    )

    create_card(
        "D5:F5", "D6:F7",
        "SUCCESSFUL",
        metrics["Successful Transactions"],
        "70AD47"
    )

    create_card(
        "G5:I5", "G6:I7",
        "FAILED",
        metrics["Failed Transactions"],
        "C00000"
    )

    create_card(
        "J5:L5", "J6:L7",
        "PENDING",
        metrics["Pending Transactions"],
        "ED7D31"
    )

    # ------------------------------------------------
    # FINANCIAL KPI CARDS
    # ------------------------------------------------

    create_card(
        "A9:C9", "A10:C11",
        "TOTAL TRANSACTION VALUE",
        metrics["Total Value - All Statuses"],
        "17365D",
        True
    )

    create_card(
        "D9:F9", "D10:F11",
        "SUCCESSFUL VALUE",
        metrics["Successful Transaction Value"],
        "548235",
        True
    )

    create_card(
        "G9:I9", "G10:I11",
        "SUCCESSFUL CREDIT",
        metrics["Successful Credit"],
        "4472C4",
        True
    )

    create_card(
        "J9:L9", "J10:L11",
        "SUCCESSFUL DEBIT",
        metrics["Successful Debit"],
        "C55A11",
        True
    )

    # ------------------------------------------------
    # DAILY TRANSACTION TREND
    # ------------------------------------------------

    daily_sheet = workbook["Daily Successful"]

    if daily_sheet.max_row >= 2:

        chart = LineChart()

        chart.title = "Daily Successful Transaction Trend"
        chart.y_axis.title = "Transaction Amount (INR)"
        chart.x_axis.title = "Transaction Date"

        data = Reference(
            daily_sheet,
            min_col=3,
            min_row=1,
            max_row=daily_sheet.max_row
        )

        categories = Reference(
            daily_sheet,
            min_col=1,
            min_row=2,
            max_row=daily_sheet.max_row
        )

        chart.add_data(data, titles_from_data=True)
        chart.set_categories(categories)

        chart.height = 8
        chart.width = 16

        chart.style = 13

        dashboard.add_chart(chart, "A13")

    # ------------------------------------------------
    # CHANNEL ANALYSIS
    # ------------------------------------------------

    channel_sheet = workbook["Channel Summary"]

    if channel_sheet.max_row >= 2:

        chart = BarChart()

        chart.type = "bar"
        chart.style = 10

        chart.title = "Channel-wise Transaction Value"
        chart.x_axis.title = "Amount (INR)"
        chart.y_axis.title = "Channel"

        data = Reference(
            channel_sheet,
            min_col=3,
            min_row=1,
            max_row=channel_sheet.max_row
        )

        categories = Reference(
            channel_sheet,
            min_col=1,
            min_row=2,
            max_row=channel_sheet.max_row
        )

        chart.add_data(data, titles_from_data=True)
        chart.set_categories(categories)

        chart.height = 8
        chart.width = 16

        dashboard.add_chart(chart, "G13")

    # ------------------------------------------------
    # TRANSACTION TYPE ANALYSIS
    # ------------------------------------------------

    type_sheet = workbook["Transaction Types"]

    if type_sheet.max_row >= 2:

        chart = BarChart()

        chart.type = "col"
        chart.style = 11

        chart.title = "Credit vs Debit vs Transfer"
        chart.y_axis.title = "Amount (INR)"

        data = Reference(
            type_sheet,
            min_col=3,
            min_row=1,
            max_row=type_sheet.max_row
        )

        categories = Reference(
            type_sheet,
            min_col=1,
            min_row=2,
            max_row=type_sheet.max_row
        )

        chart.add_data(data, titles_from_data=True)
        chart.set_categories(categories)

        chart.height = 8
        chart.width = 16

        dashboard.add_chart(chart, "A30")

    # ------------------------------------------------
    # CUSTOMER RANKING
    # ------------------------------------------------

    customer_sheet = workbook["Customer Rankings"]

    if customer_sheet.max_row >= 2:

        chart = BarChart()

        chart.type = "bar"
        chart.style = 12

        chart.title = "Customer Transaction Rankings"
        chart.x_axis.title = "Successful Transaction Value"
        chart.y_axis.title = "Customer"

        data = Reference(
            customer_sheet,
            min_col=3,
            min_row=1,
            max_row=min(customer_sheet.max_row, 6)
        )

        categories = Reference(
            customer_sheet,
            min_col=1,
            min_row=2,
            max_row=min(customer_sheet.max_row, 6)
        )

        chart.add_data(data, titles_from_data=True)
        chart.set_categories(categories)

        chart.height = 8
        chart.width = 16

        dashboard.add_chart(chart, "G30")

    # ------------------------------------------------
    # TRANSACTION STATUS DOUGHNUT CHART
    # ------------------------------------------------

    data_sheet = workbook.create_sheet("_DashboardData")

    data_sheet.append(["Status", "Count"])

    data_sheet.append([
        "Successful",
        metrics["Successful Transactions"]
    ])

    data_sheet.append([
        "Failed",
        metrics["Failed Transactions"]
    ])

    data_sheet.append([
        "Pending",
        metrics["Pending Transactions"]
    ])

    chart = DoughnutChart()

    chart.title = "Transaction Status Distribution"

    data = Reference(
        data_sheet,
        min_col=2,
        min_row=1,
        max_row=4
    )

    categories = Reference(
        data_sheet,
        min_col=1,
        min_row=2,
        max_row=4
    )

    chart.add_data(data, titles_from_data=True)
    chart.set_categories(categories)

    chart.height = 8
    chart.width = 12

    chart.holeSize = 60

    chart.dataLabels = DataLabelList()
    chart.dataLabels.showPercent = True

    dashboard.add_chart(chart, "A47")

    # Hide helper data worksheet
    data_sheet.sheet_state = "hidden"

    # Dashboard print settings
    dashboard.sheet_properties.pageSetUpPr.fitToPage = True
    dashboard.page_setup.fitToWidth = 1
    dashboard.page_setup.fitToHeight = 0
    dashboard.page_setup.orientation = "landscape"

    # Select dashboard when workbook opens
    workbook.active = 0

    workbook.save(file_path)

    print("Visual dashboard created successfully.")




# --------------------------------------------------
# 6. GENERATE EXCEL REPORT
# --------------------------------------------------

def generate_excel_report():

    print("\nConnecting to MySQL database...")

    engine = get_database_engine()

    print("Database connection ready.")

    REPORT_FOLDER.mkdir(
        parents=True,
        exist_ok=True
    )

    print("\nFetching dashboard summary...")

    dashboard = get_dashboard_summary(engine)

    print("Fetching analytical reports...")

    reports = fetch_report_data(engine)

    print("\nGenerating Excel workbook...")

    with pd.ExcelWriter(
        OUTPUT_FILE,
        engine="openpyxl"
    ) as writer:

        dashboard.to_excel(
            writer,
            sheet_name="Dashboard Summary",
            index=False
        )

        for sheet_name, dataframe in reports.items():

            dataframe.to_excel(
                writer,
                sheet_name=sheet_name,
                index=False
            )

    print("Applying Excel formatting...")

    format_excel_workbook(OUTPUT_FILE)

    print("Building visual dashboard...")

    build_visual_dashboard(OUTPUT_FILE)

    print("\n------------------------------------")
    print("EXCEL REPORT GENERATED SUCCESSFULLY")
    print("------------------------------------")

    print(f"\nFile Location:\n{OUTPUT_FILE}")

    print("\nTotal worksheets:", len(reports) + 1)

    print("\nWorksheets:")

    print("1. Dashboard Summary")

    for number, sheet_name in enumerate(
        reports.keys(),
        start=2
    ):
        print(f"{number}. {sheet_name}")


# --------------------------------------------------
# 7. MAIN EXECUTION
# --------------------------------------------------

if __name__ == "__main__":

    try:
        generate_excel_report()

    except Exception as error:

        print("\nERROR WHILE GENERATING REPORT")

        print(error)

        raise
