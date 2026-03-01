package searcher

import (
	"context"
	"os"

	"github.com/typesense/typesense-go/v4/typesense"
	"github.com/typesense/typesense-go/v4/typesense/api"
	"github.com/typesense/typesense-go/v4/typesense/api/pointer"
)

type ProductSearchResult struct {
	Name         string `json:"name"`
	Id           string `json:"id"`
	Manufacturer string `json:"manufacturer"`
}

type Searcher interface {
	SearchProducts(ctx context.Context, query string, page int) ([]ProductSearchResult, error)
}

type searcher struct {
	conn               *typesense.Client
	productsCollection typesense.CollectionInterface[*ProductSearchResult]
}

func NewSearcher() Searcher {
	var exists bool

	var server string
	if server, exists = os.LookupEnv("TYPESENSE_SERVER"); !exists {
		server = "localhost:8018"
	}

	var apiKey string
	if apiKey, exists = os.LookupEnv("TYPESENSE_API_KEY"); !exists {
		apiKey = "xyz"
	}

	conn := typesense.NewClient(
		typesense.WithServer(server),
		typesense.WithAPIKey(apiKey),
	)

	return &searcher{
		conn:               conn,
		productsCollection: typesense.GenericCollection[*ProductSearchResult](conn, "products"),
	}
}

func (s *searcher) SearchProducts(ctx context.Context, query string, page int) ([]ProductSearchResult, error) {
	searchParameters := &api.SearchCollectionParams{
		Q:       pointer.String(query),
		QueryBy: pointer.String("name"),
		Page:    pointer.Int(page),
	}

	searchResult, err := s.productsCollection.Documents().Search(ctx, searchParameters)
	if err != nil {
		return nil, err
	}

	var products []ProductSearchResult

	for _, hit := range *searchResult.Hits {
		fields := (*hit.Document)

		products = append(products, ProductSearchResult{
			Name:         fields["name"].(string),
			Id:           fields["id"].(string),
			Manufacturer: fields["manufacturer"].(string),
		})
	}

	return products, nil
}
