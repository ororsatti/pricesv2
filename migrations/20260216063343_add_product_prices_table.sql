-- +goose Up
-- +goose StatementBegin
create table if not exists product_prices(
    product_id TEXT,
    CONSTRAINT fk_product
        FOREIGN KEY (product_id)
        REFERENCES products(id),

    chain_id varchar(20),
    CONSTRAINT fk_chain
        FOREIGN KEY (chain_id)
        REFERENCES chains(id),

    store_id varchar(20),
    CONSTRAINT fk_store
        FOREIGN KEY (store_id, chain_id)
        REFERENCES stores(id, chain_id),

    price NUMERIC NOT NULL,
    price_per_unit NUMERIC NOT NULL,
    price_updated_at TIMESTAMPTZ NOT NULL,

    PRIMARY KEY (chain_id, store_id, product_id, price_updated_at),

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
) WITH (
    tsdb.hypertable, 
    tsdb.partition_column='price_updated_at',
    tsdb.chunk_interval='1 day'
);

CREATE TRIGGER update_product_prices_updated_at 
    BEFORE UPDATE
    ON product_prices
    FOR EACH ROW
    EXECUTE PROCEDURE update_updated_at();

CREATE INDEX IF NOT EXISTS idx_product_prices_product_id ON product_prices (product_id);
CREATE INDEX IF NOT EXISTS idx_product_prices_store_chain ON product_prices (store_id, chain_id);

-- +goose StatementEnd

-- +goose Down
-- +goose StatementBegin
DROP TRIGGER IF EXISTS update_product_prices_updated_at ON products_prices;
DROP INDEX IF EXISTS idx_product_prices_store_chain;
DROP INDEX IF EXISTS idx_product_prices_product_id;
DROP TABLE product_prices;
-- +goose StatementEnd
