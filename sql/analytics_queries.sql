
USE bank_transaction_db;

-- 1. Daily transaction summary
SELECT
    transaction_date,
    COUNT(*) AS transaction_count,
    SUM(amount) AS total_amount
FROM transactions
GROUP BY transaction_date
ORDER BY transaction_date;


-- 2. Customer transaction history
SELECT
    customer_id,
    transaction_id,
    transaction_date,
    transaction_type,
    amount,
    status
FROM transactions
ORDER BY customer_id, transaction_date;


-- 3. Channel-wise successful transactions
SELECT
    channel,
    COUNT(*) AS transaction_count,
    SUM(amount) AS total_amount
FROM transactions
WHERE status = 'SUCCESS'
GROUP BY channel
ORDER BY total_amount DESC;


-- 4. Failed and pending transactions
SELECT
    transaction_id,
    customer_id,
    transaction_date,
    transaction_type,
    amount,
    status
FROM transactions
WHERE status IN ('FAILED', 'PENDING')
ORDER BY transaction_date;


-- 5. Top 5 customers by successful transaction value
SELECT
    customer_id,
    COUNT(*) AS transaction_count,
    SUM(amount) AS total_transaction_value
FROM transactions
WHERE status = 'SUCCESS'
GROUP BY customer_id
ORDER BY total_transaction_value DESC
LIMIT 5;


-- 6. Monthly transaction summary
SELECT
    DATE_FORMAT(transaction_date, '%Y-%m') AS transaction_month,
    COUNT(*) AS transaction_count,
    SUM(amount) AS total_amount
FROM transactions
GROUP BY DATE_FORMAT(transaction_date, '%Y-%m')
ORDER BY transaction_month;


-- 7. Transaction type summary
SELECT
    transaction_type,
    COUNT(*) AS transaction_count,
    SUM(amount) AS total_amount
FROM transactions
WHERE status = 'SUCCESS'
GROUP BY transaction_type;


-- 8. Customer ranking using a window function
SELECT
    customer_id,
    SUM(amount) AS total_transaction_value,
    RANK() OVER (
        ORDER BY SUM(amount) DESC
    ) AS customer_rank
FROM transactions
WHERE status = 'SUCCESS'
GROUP BY customer_id;
