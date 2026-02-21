-- name: GetProducts :many
SELECT * FROM products p
ORDER BY p.id
LIMIT @limit_val
OFFSET @offset_val;

