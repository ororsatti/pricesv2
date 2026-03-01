package routes

import (
	"backend/repository"
	"backend/searcher"
	"encoding/json"
	"fmt"
	"log"
	"net/http"
	"time"
)

type GraphPoint struct {
	Price   float64 `json:"price"`
	ChainID string  `json:"chainId"`
}

func ProductRoutes(dbQueries *repository.Queries, searcher searcher.Searcher) *http.ServeMux {
	productRoutes := http.NewServeMux()

	productRoutes.HandleFunc("GET /graphs/price/{id}/", getPricePerChain(dbQueries))
	productRoutes.HandleFunc("GET /search/", getSearchProducts(searcher))

	return productRoutes
}

func getPricePerChain(dbQueries *repository.Queries) http.HandlerFunc {
	return func(w http.ResponseWriter, r *http.Request) {
		id := r.PathValue("id")
		if id == "" {
			log.Printf("Missing product id")
			http.Error(w, "Missing product id", http.StatusInternalServerError)
			return
		}

		startDateTimestamp := parseInt64QueryParam(r, "startDate", time.Now().AddDate(0, 0, -7).UnixMilli())
		endDateTimestamp := parseInt64QueryParam(r, "endDate", time.Now().UnixMilli())

		prices, err := dbQueries.GetAvgProductPriceByChain(r.Context(), repository.GetAvgProductPriceByChainParams{
			ProductID: id,
			StartDate: time.UnixMilli(startDateTimestamp),
			EndDate:   time.UnixMilli(endDateTimestamp),
		})
		if err != nil {
			log.Printf("Failed to get prices for %s: %v", id, err)
			http.Error(w, fmt.Sprintf("Failed to get prices for %s:", id), http.StatusInternalServerError)
			return
		}

		graphData := make(map[int64][]GraphPoint)

		for _, price := range prices {
			priceAsFloat, err := price.Price.Float64Value()
			if err != nil {
				log.Printf("Failed to parse prices for %s: %v", id, err)
				http.Error(w, fmt.Sprintf("Failed to parse prices for %s:", id), http.StatusInternalServerError)
				return
			}

			if graph, ok := graphData[price.RawBucket.UnixMilli()]; ok {
				graphData[price.RawBucket.UnixMilli()] = append(graph, GraphPoint{
					Price:   priceAsFloat.Float64,
					ChainID: price.ChainID,
				})
			} else {
				graphData[price.RawBucket.UnixMilli()] = []GraphPoint{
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
	}
}

func getSearchProducts(searcher searcher.Searcher) http.HandlerFunc {
	return func(w http.ResponseWriter, r *http.Request) {
		page := parseIntQueryParam(r, "page", 0)
		query := parseStringQueryParam(r, "query", "")

		products, err := searcher.SearchProducts(r.Context(), query, page)
		if err != nil {
			log.Printf("Failed to get products %v", err)
			http.Error(w, "Failed to get products", http.StatusInternalServerError)
			return
		}

		resp, err := json.Marshal(products)
		if err != nil {
			log.Printf("Failed to parse products %v", err)
			http.Error(w, "Failed to parse products", http.StatusInternalServerError)
			return
		}

		w.Write(resp)
	}
}
