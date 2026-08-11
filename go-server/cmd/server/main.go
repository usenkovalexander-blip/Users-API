package main

import (
	"fmt"
	"log"
	"net/http"

	"users-api/internal/config"
	"users-api/internal/router"
	"users-api/internal/store"
)

func main() {
	s, err := store.New()
	if err != nil {
		log.Fatalf("init store: %v", err)
	}
	defer s.Close()

	addr := config.ServerAddr()
	fmt.Printf("Users API (Go) listening on http://127.0.0.1%s\n", addr)

	if err := http.ListenAndServe(addr, router.New(s)); err != nil {
		log.Fatalf("server error: %v", err)
	}
}
