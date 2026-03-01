package routes

import (
	"net/http"
	"strconv"
)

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
