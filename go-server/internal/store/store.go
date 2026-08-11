package store

import (
	"database/sql"
	"encoding/json"
	"errors"
	"fmt"
	"os"
	"path/filepath"
	"strings"
	"sync"

	"users-api/internal/config"
	"users-api/internal/models"
	"users-api/internal/password"

	_ "modernc.org/sqlite"
)

var (
	ErrUserExists   = errors.New("user already exists")
	ErrUserNotFound = errors.New("user not found")
)

type Store struct {
	db          *sql.DB
	activeUsers []int64
	activeMu    sync.Mutex
}

func New() (*Store, error) {
	if err := os.MkdirAll(filepath.Dir(config.DBPath), 0o755); err != nil {
		return nil, fmt.Errorf("create data dir: %w", err)
	}

	db, err := sql.Open("sqlite", config.DBPath)
	if err != nil {
		return nil, fmt.Errorf("open database: %w", err)
	}

	store := &Store{db: db}
	if err := store.InitDB(); err != nil {
		db.Close()
		return nil, err
	}

	return store, nil
}

func (s *Store) Close() error {
	return s.db.Close()
}

func (s *Store) InitDB() error {
	_, err := s.db.Exec(`
		CREATE TABLE IF NOT EXISTS users (
			id INTEGER PRIMARY KEY AUTOINCREMENT,
			name TEXT NOT NULL UNIQUE,
			tags TEXT NOT NULL
		)
	`)
	return err
}

func (s *Store) AddUser(name string, tags []string) (int64, error) {
	userTags := append(append([]string{}, tags...), "new")

	tagsJSON, err := json.Marshal(userTags)
	if err != nil {
		return 0, fmt.Errorf("marshal tags: %w", err)
	}

	result, err := s.db.Exec(
		"INSERT INTO users (name, tags) VALUES (?, ?)",
		name,
		string(tagsJSON),
	)
	if err != nil {
		if strings.Contains(err.Error(), "UNIQUE constraint failed") {
			return 0, ErrUserExists
		}
		return 0, fmt.Errorf("insert user: %w", err)
	}

	id, err := result.LastInsertId()
	if err != nil {
		return 0, fmt.Errorf("last insert id: %w", err)
	}

	return id, nil
}

func (s *Store) GetUserByName(name string) (*models.User, error) {
	row := s.db.QueryRow(
		"SELECT id, name, tags FROM users WHERE name = ?",
		name,
	)

	var user models.User
	var tagsJSON string
	if err := row.Scan(&user.ID, &user.Name, &tagsJSON); err != nil {
		if errors.Is(err, sql.ErrNoRows) {
			return nil, ErrUserNotFound
		}
		return nil, fmt.Errorf("query user: %w", err)
	}

	if err := json.Unmarshal([]byte(tagsJSON), &user.Tags); err != nil {
		return nil, fmt.Errorf("unmarshal tags: %w", err)
	}

	return &user, nil
}

func (s *Store) StorePassword(userID int64, plainPassword string) error {
	hashed, err := password.Hash(plainPassword, "")
	if err != nil {
		return err
	}

	file, err := os.OpenFile(config.PasswordsPath, os.O_APPEND|os.O_CREATE|os.O_WRONLY, 0o644)
	if err != nil {
		return fmt.Errorf("open passwords file: %w", err)
	}
	defer file.Close()

	if _, err := fmt.Fprintf(file, "%d:%s\n", userID, hashed); err != nil {
		return fmt.Errorf("write password: %w", err)
	}

	return nil
}

func (s *Store) SetActive(userID int64) {
	s.activeMu.Lock()
	defer s.activeMu.Unlock()

	s.activeUsers = append(s.activeUsers, userID)
	if len(s.activeUsers) > config.MaxActiveUsers {
		s.activeUsers = s.activeUsers[1:]
	}
}

func (s *Store) GetActiveUsers() []int64 {
	s.activeMu.Lock()
	defer s.activeMu.Unlock()

	result := make([]int64, len(s.activeUsers))
	copy(result, s.activeUsers)
	return result
}
