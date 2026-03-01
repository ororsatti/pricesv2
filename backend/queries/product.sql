-- name: GetProduct :one
SELECT * FROM products p
WHERE p.id = @product_id;


