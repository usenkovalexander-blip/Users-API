package router

import (
	"net/http"

	"users-api/internal/handler"
	"users-api/internal/store"
)

func New(s *store.Store) http.Handler {
	h := handler.New(s)

	mux := http.NewServeMux()
	mux.HandleFunc("GET /", h.Root)
	mux.HandleFunc("GET /health", h.Health)
	mux.HandleFunc("POST /users", h.CreateUser)
	mux.HandleFunc("GET /users/{name}", h.GetUser)
	mux.HandleFunc("POST /users/{user_id}/password", h.SetPassword)
	mux.HandleFunc("POST /users/{user_id}/active", h.MarkActive)
	mux.HandleFunc("GET /active-users", h.ListActiveUsers)

	return mux
}
