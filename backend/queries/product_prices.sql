-- name: GetProductPrice :many
WITH gap_filled_data AS (
    SELECT
        locf(
            avg(pp.price),
            (
                SELECT price
                FROM product_prices AS inner_pp
                WHERE inner_pp.product_id = @product_id
                  AND inner_pp.price_updated_at < @start_date
                ORDER BY inner_pp.price_updated_at DESC
                LIMIT 1
            )
        ) AS price,
        pp.product_id,
        pp.store_id,
        pp.chain_id,
        time_bucket_gapfill('1 DAY', pp.price_updated_at)::TIMESTAMPTZ AS raw_bucket
    FROM product_prices pp
    WHERE pp.product_id = @product_id
      AND pp.price_updated_at >= @start_date
      AND pp.price_updated_at < @end_date
    GROUP BY
        raw_bucket,
        pp.store_id,
        pp.chain_id,
        pp.product_id
)
SELECT
    gap_filled_data.price::DECIMAL(10,2) AS price,
    gap_filled_data.product_id,
    gap_filled_data.chain_id,
    gap_filled_data.raw_bucket,
    p.name
FROM gap_filled_data
JOIN products p
    ON p.id = gap_filled_data.product_id;


-- name: GetAvgProductPriceByChain :many
WITH gap_filled_data AS (
    SELECT
        locf(
            avg(pp.price),
            (
                SELECT price
                FROM product_prices AS inner_pp
                WHERE inner_pp.product_id = @product_id
                  AND inner_pp.price_updated_at < @start_date
                ORDER BY inner_pp.price_updated_at DESC
                LIMIT 1
            )
        ) AS price,
        pp.product_id,
        pp.chain_id,
        time_bucket_gapfill('1 DAY', pp.price_updated_at)::TIMESTAMPTZ AS raw_bucket
    FROM product_prices pp
    WHERE pp.product_id = @product_id
      AND pp.price_updated_at >= @start_date
      AND pp.price_updated_at < @end_date
    GROUP BY
        raw_bucket,
        pp.chain_id,
        pp.product_id
)
SELECT
    gap_filled_data.price::DECIMAL(10,2) AS price,
    gap_filled_data.product_id,
    gap_filled_data.chain_id,
    gap_filled_data.raw_bucket,
    p.name
FROM gap_filled_data
JOIN products p
    ON p.id = gap_filled_data.product_id;
