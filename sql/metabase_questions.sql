-- KPI 1: łączny przychód z opłaconych transakcji
SELECT ROUND(SUM(amount)::numeric, 2) AS total_revenue
FROM transactions
WHERE status = 'paid';

-- KPI 2: średnia wartość opłaconej transakcji
SELECT ROUND(AVG(amount)::numeric, 2) AS avg_paid_transaction
FROM transactions
WHERE status = 'paid';

-- KPI 3: udział transakcji opłaconych
SELECT ROUND(
    100.0 * SUM(CASE WHEN status = 'paid' THEN 1 ELSE 0 END) / COUNT(*),
    2
) AS paid_transactions_share
FROM transactions;

-- Przychód i liczba zdarzeń według kategorii
SELECT category,
       COUNT(*) AS events_count,
       ROUND(SUM(amount)::numeric, 2) AS revenue
FROM transactions
WHERE status = 'paid'
GROUP BY category
ORDER BY revenue DESC;

-- Trend sprzedaży w czasie
SELECT DATE(event_time) AS sales_date,
       COUNT(*) AS events_count,
       ROUND(SUM(amount)::numeric, 2) AS revenue
FROM transactions
WHERE status = 'paid'
GROUP BY DATE(event_time)
ORDER BY sales_date;

-- Udział statusów transakcji
SELECT status,
       COUNT(*) AS events_count,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS percentage_share
FROM transactions
GROUP BY status
ORDER BY events_count DESC;
