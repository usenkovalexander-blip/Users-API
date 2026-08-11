package config

import (
	"os"
	"path/filepath"
)

const (
	MaxActiveUsers = 5
	DefaultPort    = "8080"
)

var (
	DBPath        string
	PasswordsPath string
)

func init() {
	dataDir := os.Getenv("DATA_DIR")
	if dataDir == "" {
		dataDir = "."
	}
	DBPath = filepath.Join(dataDir, "users.db")
	PasswordsPath = filepath.Join(dataDir, "passwords.txt")
}

func ServerAddr() string {
	port := os.Getenv("PORT")
	if port == "" {
		port = DefaultPort
	}
	return ":" + port
}
