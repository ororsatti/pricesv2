-- +goose Up
-- +goose StatementBegin
CREATE TABLE IF NOT EXISTS product_images (
    id SERIAL PRIMARY KEY,
    product_id TEXT,
    CONSTRAINT fk_product
        FOREIGN KEY (product_id)
        REFERENCES products(id),
    image_base64 BYTEA, 
    mime_type VARCHAR(20)
);

CREATE INDEX idx_product_images_product ON product_images(product_id);
-- +goose StatementEnd

-- +goose Down
-- +goose StatementBegin
DROP INDEX IF EXISTS idx_product_images_product;
DROP TABLE productd_images;
-- +goose StatementEnd
