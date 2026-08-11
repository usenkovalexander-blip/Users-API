package models

type User struct {
	ID   int64    `json:"id"`
	Name string   `json:"name"`
	Tags []string `json:"tags"`
}

type CreateUserRequest struct {
	Name     string   `json:"name"`
	Tags     []string `json:"tags"`
	Password *string  `json:"password"`
}

type StorePasswordRequest struct {
	Password string `json:"password"`
}

type CreateUserResponse struct {
	ID int64 `json:"id"`
}

type ActiveUsersResponse struct {
	UserIDs []int64 `json:"user_ids"`
}

type ErrorResponse struct {
	Detail string `json:"detail"`
}

type HealthResponse struct {
	Status string `json:"status"`
}

type RootResponse struct {
	Name      string            `json:"name"`
	Version   string            `json:"version"`
	Endpoints map[string]string `json:"endpoints"`
}
