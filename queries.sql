-- 1. Общий баланс по каждому типу счета
SELECT 
    account_type,
    COUNT(account_id) AS accounts_count,
    SUM(balance) AS total_balance
FROM accounts
GROUP BY account_type
ORDER BY total_balance DESC;


-- 2. Топ-10 клиентов по объему транзакций
SELECT 
    c.full_name,
    c.segment,
    COUNT(t.transaction_id) AS tx_count,
    SUM(t.amount) AS total_amount
FROM clients c
JOIN accounts a ON c.client_id = a.client_id
JOIN transactions t ON a.account_id = t.account_id
GROUP BY c.client_id, c.full_name, c.segment
ORDER BY total_amount DESC
LIMIT 10;

-- 3. Динамика транзакций по месяцам
SELECT 
    DATE_TRUNC('month', transaction_date) AS month,
    COUNT(transaction_id) AS tx_count,
    SUM(amount) AS monthly_volume
FROM transactions
GROUP BY DATE_TRUNC('month', transaction_date)
ORDER BY month;


-- 4. Выявление "спящих" счетов (нет транзакций >=3 месяцев)
SELECT a.account_id, c.full_name, a.balance
FROM accounts a
JOIN clients c ON a.client_id = c.client_id
LEFT JOIN transactions t ON a.account_id = t.account_id 
    AND t.transaction_date > CURRENT_DATE - INTERVAL '3 months'
WHERE t.transaction_id IS NULL AND a.balance > 0;


-- 5. Расчет NPL - доля просроч.
SELECT 
    -- Считаем сумму платежей с просрочкой > 90 дней
    SUM(CASE WHEN days_overdue > 90 THEN amount ELSE 0 END) AS npl_amount,
    -- Считаем общую сумму всех платежей
    SUM(amount) AS total_amount,
    -- Считаем долю в процентах
    ROUND(
        SUM(CASE WHEN days_overdue > 90 THEN amount ELSE 0 END) / SUM(amount) * 100, 
    2) AS npl_ratio_percent
FROM payments;


-- 6. Сегментация должников (клиенты с просроченностью >30)
SELECT DISTINCT 
    c.client_id, 
    c.full_name, 
    c.phone, 
    l.loan_amount
FROM clients c
JOIN loans l ON c.client_id = l.client_id
JOIN payments p ON l.loan_id = p.loan_id
WHERE p.days_overdue > 30
ORDER BY l.loan_amount DESC;

-- 7. Ранжирование клиентов по балансу внутри каждого сегмента
WITH RankedBalances AS (
    SELECT 
        c.segment,
        c.full_name,
        SUM(a.balance) AS total_balance,
        RANK() OVER (PARTITION BY c.segment ORDER BY SUM(a.balance) DESC) as rank_in_segment
    FROM clients c
    JOIN accounts a ON c.client_id = a.client_id
    GROUP BY c.segment, c.client_id, c.full_name
)
SELECT * FROM RankedBalances 
WHERE rank_in_segment <= 3;


-- 8. Накопительный итог транзакций
SELECT 
    transaction_date,
    amount,
    SUM(amount) OVER (ORDER BY transaction_date, transaction_id) as running_total
FROM transactions
WHERE account_id = 1 -- пример для одного счёта
ORDER BY transaction_date;


-- 9. Поиск дубликатов транзакций
SELECT 
    account_id, 
    transaction_date, 
    amount, 
    COUNT(*) as duplicate_count
FROM transactions
GROUP BY account_id, transaction_date, amount
HAVING COUNT(*) > 1;