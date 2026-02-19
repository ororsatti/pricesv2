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

    PRIMARY KEY (product_id, chain_id, store_id, created_at),

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TRIGGER update_product_prices_updated_at 
    BEFORE UPDATE
    ON product_prices
    FOR EACH ROW
    EXECUTE PROCEDURE update_updated_at();
-- +goose StatementEnd

-- +goose Down
-- +goose StatementBegin
DROP TRIGGER IF EXISTS update_product_prices_updated_at ON products;
DROP TABLE protuct_prices;
-- +goose StatementEnd
