package handler

import (
	"errors"
	"net/http"
	"strconv"
	"strings"

	"users-api/internal/models"
	"users-api/internal/store"
	"users-api/internal/httputil"
)

type Handler struct {
	store *store.Store
}

func New(s *store.Store) *Handler {
	return &Handler{store: s}
}

func (h *Handler) Root(w http.ResponseWriter, _ *http.Request) {
	httputil.WriteJSON(w, http.StatusOK, models.RootResponse{
		Name:    "Users API",
		Version: "1.0.0",
		Endpoints: map[string]string{
			"health":        "GET /health",
			"create_user":   "POST /users",
			"get_user":      "GET /users/{name}",
			"set_password":  "POST /users/{user_id}/password",
			"mark_active":   "POST /users/{user_id}/active",
			"active_users":  "GET /active-users",
		},
	})
}

func (h *Handler) Health(w http.ResponseWriter, _ *http.Request) {
	httputil.WriteJSON(w, http.StatusOK, models.HealthResponse{Status: "ok"})
}

func (h *Handler) CreateUser(w http.ResponseWriter, r *http.Request) {
	var payload models.CreateUserRequest
	if err := httputil.DecodeJSON(r, &payload); err != nil {
		httputil.WriteError(w, http.StatusBadRequest, "invalid JSON body")
		return
	}

	name := strings.TrimSpace(payload.Name)
	if name == "" || len(name) > 100 {
		httputil.WriteError(w, http.StatusBadRequest, "name must be between 1 and 100 characters")
		return
	}

	if payload.Password != nil && *payload.Password == "" {
		httputil.WriteError(w, http.StatusBadRequest, "password must not be empty")
		return
	}

	tags := payload.Tags
	if tags == nil {
		tags = []string{}
	}

	userID, err := h.store.AddUser(name, tags)
	if err != nil {
		if errors.Is(err, store.ErrUserExists) {
			httputil.WriteError(w, http.StatusConflict, "User '"+name+"' already exists")
			return
		}
		httputil.WriteError(w, http.StatusInternalServerError, "Failed to create user")
		return
	}

	if payload.Password != nil {
		if err := h.store.StorePassword(userID, *payload.Password); err != nil {
			httputil.WriteError(w, http.StatusInternalServerError, "Failed to store password")
			return
		}
	}

	httputil.WriteJSON(w, http.StatusCreated, models.CreateUserResponse{ID: userID})
}

func (h *Handler) GetUser(w http.ResponseWriter, r *http.Request) {
	name := r.PathValue("name")
	user, err := h.store.GetUserByName(name)
	if err != nil {
		if errors.Is(err, store.ErrUserNotFound) {
			httputil.WriteError(w, http.StatusNotFound, "User '"+name+"' not found")
			return
		}
		httputil.WriteError(w, http.StatusInternalServerError, "Failed to get user")
		return
	}

	httputil.WriteJSON(w, http.StatusOK, user)
}

func (h *Handler) SetPassword(w http.ResponseWriter, r *http.Request) {
	userID, err := strconv.ParseInt(r.PathValue("user_id"), 10, 64)
	if err != nil || userID <= 0 {
		httputil.WriteError(w, http.StatusBadRequest, "invalid user_id")
		return
	}

	var payload models.StorePasswordRequest
	if err := httputil.DecodeJSON(r, &payload); err != nil {
		httputil.WriteError(w, http.StatusBadRequest, "invalid JSON body")
		return
	}

	if payload.Password == "" {
		httputil.WriteError(w, http.StatusBadRequest, "password must not be empty")
		return
	}

	if err := h.store.StorePassword(userID, payload.Password); err != nil {
		httputil.WriteError(w, http.StatusInternalServerError, "Failed to store password")
		return
	}

	w.WriteHeader(http.StatusNoContent)
}

func (h *Handler) MarkActive(w http.ResponseWriter, r *http.Request) {
	userID, err := strconv.ParseInt(r.PathValue("user_id"), 10, 64)
	if err != nil || userID <= 0 {
		httputil.WriteError(w, http.StatusBadRequest, "invalid user_id")
		return
	}

	h.store.SetActive(userID)
	w.WriteHeader(http.StatusNoContent)
}

func (h *Handler) ListActiveUsers(w http.ResponseWriter, _ *http.Request) {
	userIDs := h.store.GetActiveUsers()
	if userIDs == nil {
		userIDs = []int64{}
	}

	httputil.WriteJSON(w, http.StatusOK, models.ActiveUsersResponse{UserIDs: userIDs})
}
