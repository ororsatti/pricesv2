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

func parseInt64QueryParam(r *http.Request, paramName string, defaultValue int64) int64 {
	if len(r.URL.Query()[paramName]) == 0 {
		return defaultValue
	}
	val, err := strconv.ParseInt(r.URL.Query()[paramName][0], 10, 64)
	if err != nil {
		return defaultValue
	}

	return val
}
func parseStringQueryParam(r *http.Request, paramName string, defaultValue string) string {
	if len(r.URL.Query()[paramName]) == 0 {
		return defaultValue
	}

	return r.URL.Query()[paramName][0]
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

	// dbConfig.BeforeAcquire = func(ctx context.Context, c *pgx.Conn) bool {
	// 	log.Println("Before acquiring the connection pool to the database!!")
	// 	return true
	// }
	//
	// dbConfig.AfterRelease = func(c *pgx.Conn) bool {
	// 	log.Println("After releasing the connection pool to the database!!")
	// 	return true
	// }
	//
	// dbConfig.BeforeClose = func(c *pgx.Conn) {
	// 	log.Println("Closed the connection pool to the database!!")
	// }

	return dbConfig
}

func main() {
	godotenv.Load("../.env")

	connection, err := pgxpool.NewWithConfig(context.Background(), Config())
	if err != nil {
		log.Fatalf("Failed to connect to db: ", err)
	}

	queries := repository.New(connection)

	routes := http.NewServeMux()

	routes.HandleFunc("GET /api/v1/product/{id}/price/", func(w http.ResponseWriter, r *http.Request) {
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

	routes.HandleFunc("GET /api/v1/product/{id}/pricePerChain", func(w http.ResponseWriter, r *http.Request) {
		id := r.PathValue("id")
		startDateTimestamp := parseInt64QueryParam(r, "startDate", time.Now().AddDate(0, 0, -7).UnixMilli())
		endDateTimestamp := parseInt64QueryParam(r, "endDate", time.Now().UnixMilli())

		prices, err := queries.GetAvgProductPriceByChain(r.Context(), repository.GetAvgProductPriceByChainParams{
			ProductID: id,
			StartDate: time.UnixMilli(startDateTimestamp),
			EndDate:   time.UnixMilli(endDateTimestamp),
		})
		if err != nil {
			log.Printf("Failed to get prices for %s: %v", id, err)
			http.Error(w, fmt.Sprintf("Failed to get prices for %s:", id), http.StatusInternalServerError)
			return
		}

		type graphPoint struct {
			Price   float64 `json:"price"`
			ChainID string  `json:"chainId"`
		}
		graphData := make(map[int64][]graphPoint)

		for _, price := range prices {
			priceAsFloat, err := price.Price.Float64Value()
			if err != nil {
				log.Printf("Failed to parse prices for %s: %v", id, err)
				http.Error(w, fmt.Sprintf("Failed to parse prices for %s:", id), http.StatusInternalServerError)
				return
			}

			if graph, ok := graphData[price.RawBucket.UnixMilli()]; ok {
				graphData[price.RawBucket.UnixMilli()] = append(graph, graphPoint{
					Price:   priceAsFloat.Float64,
					ChainID: price.ChainID,
				})
			} else {
				graphData[price.RawBucket.UnixMilli()] = []graphPoint{
					{
						Price:   priceAsFloat.Float64,
						ChainID: price.ChainID,
					},
				}
			}
		}

		data, err := json.Marshal(graphData)
		if err != nil {
			log.Printf("Failed to parse prices for %s: %v", id, err)
			http.Error(w, fmt.Sprintf("Failed to parse prices for %s:", id), http.StatusInternalServerError)
			return
		}

		w.Write(data)
	})

	routes.HandleFunc("GET /api/v1/search/", func(w http.ResponseWriter, r *http.Request) {
		page := parseIntQueryParam(r, "page", 0)
		query := parseStringQueryParam(r, "query", "")

		searcher := NewSearcher()

		products, err := searcher.SearchProducts(r.Context(), query, page)
		if err != nil {
			log.Printf("Failed to get products", err)
			http.Error(w, "Failed to get products", http.StatusInternalServerError)
			return
		}

		resp, err := json.Marshal(products)
		if err != nil {
			log.Printf("Failed to parse products", err)
			http.Error(w, "Failed to parse products", http.StatusInternalServerError)
			return
		}

		w.Write(resp)
	})

	routes.HandleFunc("GET /api/v1/products/", func(w http.ResponseWriter, r *http.Request) {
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

	routes.HandleFunc("GET /api/v1/healthcheck/", func(w http.ResponseWriter, r *http.Request) {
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

	middleware := CreateStack(Cors, Log)
	server := &http.Server{
		Addr:    ":8080",
		Handler: middleware(routes),
	}
	server.ListenAndServe()
}

type Middleware func(next http.Handler) http.Handler

func CreateStack(xs ...Middleware) Middleware {
	return func(next http.Handler) http.Handler {
		for i := len(xs) - 1; i >= 0; i-- {
			x := xs[i]
			next = x(next)
		}

		return next
	}
}

func Log(next http.Handler) http.Handler {
	return http.HandlerFunc(func(writer http.ResponseWriter, req *http.Request) {
		startTime := time.Now()

		next.ServeHTTP(writer, req)

		elapsedTime := time.Since(startTime)
		log.Printf("[%s] [%s] [%s]\n", req.Method, req.URL.Path, elapsedTime)
	})
}

func Cors(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Access-Control-Allow-Origin", "*")
		w.Header().Set("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
		w.Header().Set("Access-Control-Allow-Headers", "Content-Type, Authorization")

		next.ServeHTTP(w, r)
	})
}
