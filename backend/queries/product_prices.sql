-- name: GetProductPrice :many
WITH gap_filled_data AS (
    SELECT 
        time_bucket_gapfill('1 hour', price_updated_at) AS raw_bucket,
        store_id,
        locf(avg(price)) AS raw_price,
        locf(avg(price_per_unit)) AS raw_price_per_unit
    FROM product_prices
    WHERE product_id = @product_id 
        AND price_updated_at >= @start_date 
        AND price_updated_at < @end_date
        AND store_id = @store_id
    GROUP BY raw_bucket, store_id
)
SELECT 
    g.raw_bucket::TIMESTAMPTZ AS bucket,
    g.store_id,
    g.raw_price::NUMERIC(10,2) AS price,
    g.raw_price_per_unit::NUMERIC(10,2) AS price_per_unit,
    p.name,
    p.id
FROM gap_filled_data g
CROSS JOIN products p 
WHERE p.id = @product_id
    AND g.raw_price IS NOT NULL
ORDER BY bucket ASC;
