# Banking Transaction Processing Engine

## 1. Project Overview

The **Banking Transaction Processing Engine** is a Python-based data processing and analytics application designed to process banking transaction records, validate transaction data, identify invalid records, store valid transactions in a MySQL database, and generate business reports.

The project also provides an interactive dashboard using Streamlit and Plotly to help users analyze transaction activity, customer transactions, banking channels, transaction statuses, and financial trends.

This project demonstrates practical implementation of Python programming, data engineering concepts, SQL database integration, data validation, reporting automation, visualization, and automated testing.

## 2. Business Problem Statement

Banks process large volumes of financial transactions through multiple channels, including:

- ATM
- Online Banking
- Mobile Banking
- Bank Branches

Transaction datasets may contain duplicate records, missing information, invalid transaction amounts, incorrect dates, and inconsistent categories.

Manually checking and analyzing these records is time-consuming and can lead to reporting errors.

This project addresses these challenges by automating transaction ingestion, validation, processing, database storage, reporting, and visualization.

## 3. Project Objectives

The main objectives are:

1. Read banking transaction data from CSV files.
2. Standardize column names and transaction data.
3. Validate transaction records.
4. Identify duplicate and invalid transactions.
5. Separate valid and rejected transactions.
6. Process and categorize transaction records.
7. Store valid transactions in a MySQL database.
8. Execute SQL queries for business analytics.
9. Generate automated Excel reports.
10. Develop an interactive Streamlit dashboard.
11. Perform automated testing using Pytest.

## 4. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Pandas | Data processing and manipulation |
| MySQL | Relational database |
| SQLAlchemy | Database connectivity |
| MySQL Connector | MySQL driver |
| Python-dotenv | Environment variable management |
| OpenPyXL | Excel report generation |
| Streamlit | Interactive dashboard |
| Plotly | Interactive visualizations |
| Pytest | Automated testing |
| VS Code | Development environment |
| Git and GitHub | Version control and portfolio hosting |

## 5. Project Architecture

The project follows a modular data processing architecture.

```text
Bank Transaction CSV
        |
        v
   Data Ingestion
        |
        v
  Data Validation
        |
        +----------------------+
        |                      |
        v                      v
  Valid Transactions     Rejected Transactions
        |
        v
  Data Processing
        |
        v
   MySQL Database
        |
        v
   SQL Analytics
        |
        +----------------------+
        |                      |
        v                      v
   Excel Reports       Streamlit Dashboard
```

### Processing Workflow

**Step 1 — Data Ingestion**

Reads transaction records from the raw CSV file and standardizes column names.

**Step 2 — Data Validation**

Checks required fields, transaction IDs, transaction dates, transaction amounts, account types, transaction types, channels, and statuses.

**Step 3 — Data Separation**

Stores valid transactions in the processed folder and invalid transactions in the rejected folder.

**Step 4 — Data Processing**

Categorizes transaction records and calculates transaction summaries.

**Step 5 — Database Loading**

Loads validated transaction records into the MySQL database.

**Step 6 — SQL Analytics**

Executes analytical queries to identify customer activity, transaction trends, banking channel performance, and failed or pending transactions.

**Step 7 — Reporting**

Generates Excel reports containing multiple analytical sheets.

**Step 8 — Interactive Dashboard**

Displays transaction KPIs, charts, filters, customer summaries, and transaction details through Streamlit.

## 6. Project Folder Structure

```text
bank_transaction_engine/
│
├── data/
│   ├── raw/
│   │   └── bank_transactions.csv
│   │
│   ├── processed/
│   │   ├── cleaned_transactions.csv
│   │   └── banking_transaction_reports.xlsx
│   │
│   └── rejected/
│       └── invalid_transactions.csv
│
├── notebooks/
│   └── transaction_analysis.ipynb
│
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── database.py
│   ├── ingestion.py
│   ├── validation.py
│   ├── processing.py
│   ├── loading.py
│   ├── analytics.py
│   └── reports.py
│
├── app/
│   └── streamlit_app.py
│
├── sql/
│   ├── create_tables.sql
│   └── analytics_queries.sql
│
├── tests/
│   └── test_validation.py
│
├── requirements.txt
├── README.md
├── .gitignore
└── .env
```

## 7. Database Configuration

### Database Name

`bank_transaction_db`

### Table Name

`transactions`

### Database Schema

| Column | Data Type | Description |
|---|---|---|
| id | BIGINT | Auto-increment primary key |
| transaction_id | VARCHAR(50) | Unique transaction identifier |
| customer_id | VARCHAR(50) | Customer identifier |
| transaction_date | DATE | Transaction date |
| transaction_type | VARCHAR(20) | CREDIT, DEBIT, TRANSFER |
| amount | DECIMAL(15,2) | Transaction amount |
| account_type | VARCHAR(30) | SAVINGS or CURRENT |
| channel | VARCHAR(30) | ATM, ONLINE, BRANCH, MOBILE |
| balance | DECIMAL(15,2) | Recorded account balance |
| status | VARCHAR(20) | SUCCESS, FAILED, PENDING |
| created_at | TIMESTAMP | Database record creation time |

### MySQL Setup

1. Install MySQL Server and MySQL Workbench.
2. Open MySQL Workbench.
3. Connect to your local MySQL server.
4. Create the database:

```sql
CREATE DATABASE bank_transaction_db;
```

5. Open and execute `sql/create_tables.sql`.
6. Configure database credentials in the root `.env` file.

Example `.env` configuration:

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=YOUR_MYSQL_PASSWORD
DB_NAME=bank_transaction_db
```

**Security:** Never upload `.env` or real database passwords to GitHub. Keep `.env` inside `.gitignore`.

## 8. Installation and Environment Setup

### Prerequisites

- Windows 10/11
- Python 3.12 or compatible version
- MySQL Server
- MySQL Workbench
- Visual Studio Code

### Step 1 — Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### Step 2 — Open the Project

```bash
cd bank_transaction_engine
```

### Step 3 — Create a Virtual Environment

```bash
python -m venv venv
```

### Step 4 — Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 5 — Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6 — Configure MySQL

Create the database, execute the SQL table creation script, and configure the `.env` file.

## 9. Requirements

The project dependencies are:

```text
pandas
sqlalchemy
mysql-connector-python
python-dotenv
openpyxl
streamlit
plotly
pytest
```

Install them using:

```bash
pip install -r requirements.txt
```

## 10. How to Execute the Project

Run the modules from the project root directory.

### Step 1 — Data Ingestion

```bash
python -m src.ingestion
```

Reads the raw transaction CSV file and standardizes the data.

### Step 2 — Data Validation

```bash
python -m src.validation
```

Validates transaction records and creates:

- `cleaned_transactions.csv`
- `invalid_transactions.csv`

### Step 3 — Data Processing

```bash
python -m src.processing
```

Processes valid transactions and generates analytical summaries.

### Step 4 — Load Data into MySQL

```bash
python -m src.loading
```

Loads validated transactions into the MySQL database.

### Step 5 — Execute SQL Analytics

```bash
python -m src.analytics
```

Executes analytical queries against the MySQL database.

### Step 6 — Generate Excel Reports

```bash
python -m src.reports
```

Generates the Excel report workbook:

`data/processed/banking_transaction_reports.xlsx`

### Step 7 — Launch the Interactive Dashboard

```bash
streamlit run app/streamlit_app.py
```

Streamlit launches the dashboard in your browser.

### Step 8 — Run Automated Tests

```bash
python -m pytest -v
```

## 11. Excel Reports

The automated Excel workbook contains the following reports:

1. Dashboard Summary
2. Daily All Status
3. Daily Successful
4. Customer Summary
5. Channel Summary
6. Transaction Types
7. Failed Transactions
8. Pending Transactions
9. Customer Rankings
10. Monthly All Status
11. Monthly Successful

These reports help analyze customer activity, transaction performance, channel usage, and transaction status.

## 12. Interactive Streamlit Dashboard

The Streamlit dashboard provides:

- Total transaction count
- Successful transaction count
- Failed transaction count
- Pending transaction count
- Total transaction amount
- Successful transaction amount
- Daily transaction trend
- Transaction type analysis
- Banking channel analysis
- Transaction status distribution
- Top customer analysis
- Transaction data table
- Date filters
- Customer filters
- Transaction type filters
- Status filters
- Channel filters
- CSV data download

### Dashboard Screenshot

Add your actual dashboard screenshot to:

`docs/images/streamlit_dashboard.png`

Then include this Markdown:

```markdown
![Banking Transaction Dashboard](docs/images/streamlit_dashboard.png)
```

## 13. Automated Testing

The project uses Pytest for automated testing of transaction validation logic.

### Test Cases

| Test Case | Purpose |
|---|---|
| Valid transaction | Checks acceptance of valid data |
| Duplicate transaction | Detects duplicate transaction IDs |
| Negative amount | Rejects negative amounts |
| Zero amount | Rejects zero transaction amounts |
| Invalid transaction type | Checks transaction type validation |
| Missing customer ID | Detects missing customer information |
| Invalid transaction date | Rejects invalid dates |
| Negative balance | Rejects negative balances |
| Invalid channel | Checks channel validation |
| Multiple invalid transactions | Checks multiple validation failures |
| All transactions invalid | Checks handling of fully rejected data |

### Test Execution

```bash
python -m pytest -v
```

### Test Results

**11 tests passed successfully.**

```text
collected 11 items

tests/test_validation.py

11 passed in 4.71s
```

## 14. Sample Business Insights

The sample dataset contains 20 transactions.

| Metric | Result |
|---|---:|
| Total Transactions | 20 |
| Successful Transactions | 18 |
| Failed Transactions | 1 |
| Pending Transactions | 1 |
| Total Transaction Amount | ₹190,900 |
| Successful Transaction Amount | ₹188,200 |

### Successful Transaction Analysis

| Transaction Type | Count | Amount |
|---|---:|---:|
| CREDIT | 8 | ₹149,500 |
| DEBIT | 8 | ₹24,700 |
| TRANSFER | 2 | ₹14,000 |

### Banking Channel Analysis

| Channel | Transactions | Amount |
|---|---:|---:|
| MOBILE | 5 | ₹67,700 |
| ONLINE | 6 | ₹61,700 |
| BRANCH | 4 | ₹46,800 |
| ATM | 3 | ₹12,000 |

### Business Observations

1. CREDIT transactions represent the largest share of successful transaction value.
2. ONLINE and MOBILE channels account for substantial transaction activity.
3. Failed and pending transactions can be monitored separately for operational review.
4. Customer rankings help identify customers with higher successful transaction values.

*These figures are calculated from the project's sample dataset and are not real bank statistics.*

## 15. Future Enhancements

Potential improvements include:

- Real-time transaction ingestion.
- REST API integration using FastAPI.
- Advanced fraud detection using Machine Learning.
- Anomaly detection for unusual transaction patterns.
- Customer segmentation.
- Transaction risk scoring.
- Automated email reports.
- Docker containerization.
- Cloud deployment.
- CI/CD automation.
- Database performance optimization.
- Role-based access control.
- Enhanced audit logging and monitoring.

## 16. Important Project Scope

This is an educational banking transaction processing and analytics prototype developed for learning and portfolio demonstration.

It is not a production payment processing system or core banking platform. It does not execute actual bank transfers or maintain authoritative customer account balances.

Production banking systems require additional controls such as secure authorization, encryption, transaction idempotency, accounting and reconciliation, concurrency handling, audit controls, disaster recovery, and regulatory compliance.

## 17. Author and Portfolio

**Project:** Banking Transaction Processing Engine

**Domain:** Banking, Finance, Data Engineering and Analytics

**Programming Language:** Python

**Database:** MySQL

**Dashboard:** Streamlit and Plotly

**Testing:** Pytest

**Repository:** Add your GitHub repository URL here.

**Portfolio Objective:** Demonstrate practical skills in Python development, data validation, database integration, SQL analytics, automated reporting, dashboard development, and software testing.

## 18. Project Screenshots

### Dashboard Overview

![Dashboard Overview](docs/images/dashboard_overview.jpg)

### Daily Transaction Analysis

![Daily Transactions](docs/images/daily_transactions.png)

### Banking Channel Analysis

![Channel Analysis](docs/images/channel_analysis.png)

### Customer Analysis

![Customer Analysis](docs/images/customer_analysis.png)

### Transaction Details

![Transaction Details](docs/images/transaction_details.png)