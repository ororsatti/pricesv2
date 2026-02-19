-- +goose Up
-- +goose StatementBegin
CREATE OR REPLACE FUNCTION update_updated_at() RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TABLE IF NOT EXISTS chains(
    id VARCHAR(20) PRIMARY KEY,
    name TEXT,

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
); 

CREATE TRIGGER update_chains_updated_at 
    BEFORE UPDATE
    ON chains
    FOR EACH ROW
    EXECUTE PROCEDURE update_updated_at();
-- +goose StatementEnd

-- +goose Down
-- +goose StatementBegin
DROP TRIGGER IF EXISTS update_chains_updated_at ON chains;
DROP TABLE chains;
-- +goose StatementEnd
