
-- Customer segmentation analysis
SELECT 
    customer_segment,
    COUNT(*) as customer_count,
    AVG(sales_amount) as avg_sales,
    SUM(sales_amount) as total_sales
FROM sales_data 
GROUP BY customer_segment
ORDER BY total_sales DESC;

-- Monthly sales trend
SELECT 
    DATE_TRUNC('month', date) as month,
    SUM(sales_amount) as monthly_sales,
    COUNT(*) as transaction_count
FROM sales_data 
GROUP BY month
ORDER BY month;

-- Top performing products
SELECT 
    product,
    SUM(sales_amount) as total_revenue,
    SUM(quantity) as total_quantity,
    AVG(sales_amount) as avg_order_value
FROM sales_data 
GROUP BY product
ORDER BY total_revenue DESC;
