-- Payment value is NOT added to item revenue, avoiding double counting.
-- Date grouping uses purchase timestamp; months at the edges may be partial.

\pset null '(NULL)'
\echo '01 | Revenue and delivered orders'
SELECT COUNT(DISTINCT oi.order_id) AS delivered_orders,
       COUNT(*) AS items_sold,
       ROUND(SUM(oi.price), 2) AS merchandise_revenue_brl,
       ROUND(SUM(oi.freight_value), 2) AS freight_brl
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
WHERE o.order_status = 'delivered';

\echo '02 | Monthly merchandise revenue (delivered orders)'
SELECT TO_CHAR(DATE_TRUNC('month', o.order_purchase_timestamp), 'YYYY-MM') AS month,
       COUNT(DISTINCT o.order_id) AS delivered_orders,
       ROUND(SUM(oi.price), 2) AS merchandise_revenue_brl
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_status = 'delivered'
  AND o.order_purchase_timestamp IS NOT NULL
GROUP BY DATE_TRUNC('month', o.order_purchase_timestamp)
ORDER BY DATE_TRUNC('month', o.order_purchase_timestamp);

\echo '03 | Monthly orders by status (all orders)'
SELECT TO_CHAR(DATE_TRUNC('month', order_purchase_timestamp), 'YYYY-MM') AS month,
       COUNT(*) AS total_orders,
       COUNT(*) FILTER (WHERE order_status = 'delivered') AS delivered,
       COUNT(*) FILTER (WHERE order_status = 'canceled') AS canceled,
       COUNT(*) FILTER (WHERE order_status NOT IN ('delivered', 'canceled') OR order_status IS NULL) AS other_status
FROM orders
WHERE order_purchase_timestamp IS NOT NULL
GROUP BY DATE_TRUNC('month', order_purchase_timestamp)
ORDER BY DATE_TRUNC('month', order_purchase_timestamp);

\echo '04 | Top 10 categories by merchandise revenue (delivered)'
SELECT COALESCE(t.product_category_name_english, p.product_category_name, 'unknown') AS category,
       COUNT(*) AS items_sold,
       ROUND(SUM(oi.price), 2) AS merchandise_revenue_brl
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
JOIN products p ON p.product_id = oi.product_id
LEFT JOIN product_category_translation t ON t.product_category_name = p.product_category_name
WHERE o.order_status = 'delivered'
GROUP BY 1
ORDER BY merchandise_revenue_brl DESC, category
LIMIT 10;

\echo '05 | Top 10 sellers by merchandise revenue (delivered)'
SELECT oi.seller_id,
       s.seller_state,
       COUNT(DISTINCT oi.order_id) AS orders_served,
       COUNT(*) AS items_sold,
       ROUND(SUM(oi.price), 2) AS merchandise_revenue_brl
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
JOIN sellers s ON s.seller_id = oi.seller_id
WHERE o.order_status = 'delivered'
GROUP BY oi.seller_id, s.seller_state
ORDER BY merchandise_revenue_brl DESC, oi.seller_id
LIMIT 10;

\echo '06 | Unique buyers (all orders and delivered orders)'
SELECT COUNT(DISTINCT c.customer_unique_id) AS unique_buyers_all_orders,
       COUNT(DISTINCT c.customer_unique_id) FILTER (WHERE o.order_status = 'delivered') AS unique_buyers_delivered
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id;

\echo '07 | Repeat buyer rate (at least 2 orders, all statuses)'
WITH buyer_orders AS (
    SELECT c.customer_unique_id, COUNT(DISTINCT o.order_id) AS order_count
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    GROUP BY c.customer_unique_id
)
SELECT COUNT(*) AS unique_buyers,
       COUNT(*) FILTER (WHERE order_count >= 2) AS repeat_buyers,
       ROUND(100.0 * COUNT(*) FILTER (WHERE order_count >= 2) / NULLIF(COUNT(*), 0), 2) AS repeat_buyer_rate_pct
FROM buyer_orders;

\echo '08 | Payment methods (payment records and value, all statuses)'
SELECT COALESCE(payment_type, 'unknown') AS payment_type,
       COUNT(*) AS payment_records,
       COUNT(DISTINCT order_id) AS orders_using_method,
       ROUND(SUM(payment_value), 2) AS payment_value_brl,
       ROUND(100.0 * SUM(payment_value) / NULLIF(SUM(SUM(payment_value)) OVER (), 0), 2) AS value_share_pct
FROM order_payments
GROUP BY payment_type
ORDER BY payment_value_brl DESC NULLS LAST;

\echo '09 | Customer review scores (all reviews)'
SELECT review_score,
       COUNT(*) AS review_count,
       ROUND(100.0 * COUNT(*) / NULLIF(SUM(COUNT(*)) OVER (), 0), 2) AS review_share_pct
FROM order_reviews
GROUP BY review_score
ORDER BY review_score;

\echo '10 | Delivery time and lateness (delivered orders with dates)'
SELECT COUNT(*) AS deliveries_with_dates,
       ROUND(AVG(EXTRACT(EPOCH FROM (order_delivered_customer_date - order_purchase_timestamp)) / 86400.0)::numeric, 2) AS avg_delivery_days,
       ROUND(100.0 * COUNT(*) FILTER (WHERE order_delivered_customer_date::date > order_estimated_delivery_date::date) / NULLIF(COUNT(*), 0), 2) AS late_delivery_rate_pct
FROM orders
WHERE order_status = 'delivered'
  AND order_purchase_timestamp IS NOT NULL
  AND order_delivered_customer_date IS NOT NULL
  AND order_estimated_delivery_date IS NOT NULL
  AND order_delivered_customer_date >= order_purchase_timestamp;

\echo '11 | Top 10 customer states by delivered merchandise revenue'
SELECT c.customer_state,
       COUNT(DISTINCT o.order_id) AS delivered_orders,
       ROUND(SUM(oi.price), 2) AS merchandise_revenue_brl
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_state
ORDER BY merchandise_revenue_brl DESC, c.customer_state
LIMIT 10;

\echo '12 | Average order value (delivered, item price only)'
WITH order_totals AS (
    SELECT oi.order_id, SUM(oi.price) AS order_merchandise_total
    FROM order_items oi
    JOIN orders o ON o.order_id = oi.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY oi.order_id
)
SELECT COUNT(*) AS delivered_orders_with_items,
       ROUND(AVG(order_merchandise_total), 2) AS avg_order_value_brl,
       ROUND(MIN(order_merchandise_total), 2) AS min_order_value_brl,
       ROUND(MAX(order_merchandise_total), 2) AS max_order_value_brl
FROM order_totals;
