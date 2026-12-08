
USE bank_transaction_db;

CREATE TABLE IF NOT EXISTS transactions (

    id BIGINT AUTO_INCREMENT PRIMARY KEY,

    transaction_id VARCHAR(50) NOT NULL UNIQUE,

    customer_id VARCHAR(50) NOT NULL,

    transaction_date DATE NOT NULL,

    transaction_type VARCHAR(20) NOT NULL,

    amount DECIMAL(15,2) NOT NULL,

    account_type VARCHAR(30) NOT NULL,

    channel VARCHAR(30) NOT NULL,

    balance DECIMAL(15,2) NOT NULL,

    status VARCHAR(20) NOT NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

);
