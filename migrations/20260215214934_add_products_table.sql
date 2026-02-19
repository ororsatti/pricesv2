-- +goose Up
-- +goose StatementBegin
CREATE TABLE IF NOT EXISTS products(
    id TEXT PRIMARY KEY,
    name TEXT,
    description TEXT,
    quantity NUMERIC,
    unit_of_measure TEXT,
    manufacture_name TEXT,
    manufacture_country TEXT,

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TRIGGER update_products_updated_at 
    BEFORE UPDATE
    ON products
    FOR EACH ROW
    EXECUTE PROCEDURE update_updated_at();

-- +goose StatementEnd

-- +goose Down
-- +goose StatementBegin
DROP TRIGGER IF EXISTS update_products_updated_at ON products;
DROP TABLE products;
-- +goose StatementEnd
