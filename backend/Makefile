TARGET_EXEC := app
PORT := 8080
VERSION := local

default: clean build lint test 

download:
	go mod download

build: download
	go build -o $(TARGET_EXEC) -ldflags '-w -X main.Version=$(VERSION)' . 

test:
	go test -shuffle=on -race -coverprofile=coverage.txt ./...

lint: download
	golangci-lint run
	go run golang.org/x/tools/gopls/internal/analysis/modernize/cmd/modernize@latest -test ./...
	go run golang.org/x/tools/cmd/deadcode@latest -test ./...

run: build
	./$(TARGET_EXEC) --port=$(PORT)

clean:
	rm -rf coverage.txt $(TARGET_EXEC) 

