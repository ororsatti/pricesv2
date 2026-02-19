-- +goose Up
-- +goose StatementBegin
CREATE TABLE IF NOT EXISTS stores (
    id varchar(20) NOT NULL,
    store_type NUMERIC,
    zipcode VARCHAR(7),
    name TEXT,
    city TEXT,
    address TEXT,

    chain_id VARCHAR(20) NOT NULL,
    CONSTRAINT fk_chain
        FOREIGN KEY (chain_id)
        REFERENCES chains(id),

    PRIMARY KEY(id, chain_id),

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);


CREATE TRIGGER update_stores_updated_at 
    BEFORE UPDATE
    ON stores
    FOR EACH ROW
    EXECUTE PROCEDURE update_updated_at();
-- +goose StatementEnd

-- +goose Down
-- +goose StatementBegin
DROP TRIGGER IF EXISTS update_stores_updated_at ON stores;
DROP TABLE stores;
-- +goose StatementEnd
