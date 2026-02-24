package main

import (
	"backend/repository"
	"context"
	"encoding/json"
	"fmt"
	"log"
	"net/http"
	"os"
	"strconv"
	"time"

	"github.com/jackc/pgx/v5"
	"github.com/joho/godotenv"
)

type PaginationResponse[T any] struct {
	Items   []T  `json: "items"`
	HasMore bool `json:"hasMore"`
}

func makeConnString() string {
	var exists bool

	var username string
	if username, exists = os.LookupEnv("POSTGRES_USER"); !exists {
		username = "postgres"
	}

	var password string
	if password, exists = os.LookupEnv("POSTGRES_PASSWORD"); !exists {
		password = ""
	}

	var port string
	if port, exists = os.LookupEnv("POSTGRES_PORT"); !exists {
		port = "5432"
	}

	var host string
	if host, exists = os.LookupEnv("POSTGRES_HOST"); !exists {
		host = "localhost"
	}

	var db string
	if db, exists = os.LookupEnv("POSTGRES_DB"); !exists {
		db = "postgres"
	}

	return fmt.Sprintf("postgres://%s:%s@%s:%s/%s", username, password, host, port, db)
}

func parseIntQueryParam(r *http.Request, paramName string, defaultValue int) int {
	if len(r.URL.Query()[paramName]) == 0 {
		return defaultValue
	}
	val, err := strconv.Atoi(r.URL.Query()[paramName][0])
	if err != nil {
		return defaultValue
	}

	return val
}

func main() {
	godotenv.Load("../.env")

	connection, err := pgx.Connect(context.TODO(), makeConnString())
	if err != nil {
		log.Fatalf("Failed to connect to db: ", err)
	}

	queries := repository.New(connection)

	http.HandleFunc("GET /api/v1/product/{id}/price/", func(w http.ResponseWriter, r *http.Request) {
		id := r.PathValue("id")

		prices, err := queries.GetProductPrice(r.Context(), repository.GetProductPriceParams{
			ProductID: id,
			StartDate: time.Now().AddDate(0, 0, -7),
			EndDate:   time.Now(),
		})
		if err != nil {
			log.Printf("Failed to get prices for %s: %v", id, err)
			http.Error(w, fmt.Sprintf("Failed to get prices for %s:", id), http.StatusInternalServerError)
			return
		}

		data, err := json.Marshal(prices)
		if err != nil {
			log.Printf("Failed to parse prices for %s: %v", id, err)
			http.Error(w, fmt.Sprintf("Failed to parse prices for %s:", id), http.StatusInternalServerError)
			return
		}

		w.Write(data)
	})

	http.HandleFunc("GET /api/v1/products/", func(w http.ResponseWriter, r *http.Request) {
		limit := parseIntQueryParam(r, "limit", 50)
		page := parseIntQueryParam(r, "page", 0)

		products, err := queries.GetProducts(r.Context(), repository.GetProductsParams{
			LimitVal:  int32(limit) + 1,
			OffsetVal: int32(limit) * int32(page),
		})
		if err != nil {
			log.Printf("Failed to get products", err)
			http.Error(w, "Failed to get products", http.StatusInternalServerError)
			return
		}

		paginationResponse := PaginationResponse[repository.Product]{}

		if len(products) < limit {
			paginationResponse.Items = products[0:]
		} else {
			paginationResponse.Items = products[0:limit]
			paginationResponse.HasMore = len(products) > limit
		}

		resp, err := json.Marshal(paginationResponse)
		if err != nil {
			log.Printf("Failed to parse products", err)
			http.Error(w, "Failed to parse products", http.StatusInternalServerError)
			return
		}

		w.Write(resp)
	})

	http.HandleFunc("GET /api/v1/healthcheck/", func(w http.ResponseWriter, r *http.Request) {
		resp, err := json.Marshal(struct {
			Ok        bool      `json:"ok"`
			Timestamp time.Time `json:"timestamp"`
		}{
			Ok:        true,
			Timestamp: time.Now(),
		})
		if err != nil {
			log.Printf("Failed to healthcheck", err)
			http.Error(w, "Failed to healthcheck", http.StatusInternalServerError)
			return
		}

		w.Write(resp)
	})

	http.ListenAndServe(":8080", nil)
}
