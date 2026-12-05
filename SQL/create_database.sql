-- Run this in MySQL Workbench or the MySQL command line
CREATE DATABASE IF NOT EXISTS european_bank_analytics;
USE european_bank_analytics;

-- The table "customers" is created and filled by Python/04_load_to_mysql.py
-- After loading, check it with:
-- SELECT COUNT(*) FROM customers;