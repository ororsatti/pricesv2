package main

import (
	"backend/middleware"
	"backend/repository"
	"backend/routes"
	"backend/searcher"
	"context"
	"encoding/json"
	"fmt"
	"log"
	"net/http"
	"os"
	"time"

	"github.com/jackc/pgx/v5/pgxpool"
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

func Config() *pgxpool.Config {
	const defaultMaxConns = 10
	const defaultMinConns = 0
	const defaultMaxConnLifetime = time.Hour * 1
	const defaultMaxConnIdleTime = time.Minute * 30
	const defaultHealthCheckPeriod = time.Minute
	const defaultConnectTimeout = time.Second * 5

	dbConfig, err := pgxpool.ParseConfig(makeConnString())
	if err != nil {
		log.Fatal("Failed to create a config, error", err)
	}

	dbConfig.MaxConns = defaultMaxConns
	dbConfig.MinConns = defaultMinConns
	dbConfig.MaxConnLifetime = defaultMaxConnLifetime
	dbConfig.MaxConnIdleTime = defaultMaxConnIdleTime
	dbConfig.HealthCheckPeriod = defaultHealthCheckPeriod
	dbConfig.ConnConfig.ConnectTimeout = defaultConnectTimeout

	return dbConfig
}

func main() {
	godotenv.Load("../.env")

	connection, err := pgxpool.NewWithConfig(context.Background(), Config())
	if err != nil {
		log.Fatalf("Failed to connect to db: ", err)
	}

	searcher := searcher.NewSearcher()
	queries := repository.New(connection)

	serverRoutes := http.NewServeMux()
	serverRoutes.Handle("/api/v1/products/", http.StripPrefix("/api/v1/products", routes.ProductRoutes(queries, searcher)))

	serverRoutes.HandleFunc("GET /api/v1/healthcheck/", func(w http.ResponseWriter, r *http.Request) {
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

	middleware := middleware.CreateStack(middleware.Cors, middleware.Log)
	server := &http.Server{
		Addr:    ":8080",
		Handler: middleware(serverRoutes),
	}
	server.ListenAndServe()
}
