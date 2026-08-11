package password

import (
	"crypto/rand"
	"crypto/sha256"
	"encoding/hex"
	"fmt"

	"golang.org/x/crypto/pbkdf2"
)

const iterations = 100_000

func Hash(plainPassword, saltHex string) (string, error) {
	if saltHex == "" {
		saltBytes := make([]byte, 16)
		if _, err := rand.Read(saltBytes); err != nil {
			return "", fmt.Errorf("generate salt: %w", err)
		}
		saltHex = hex.EncodeToString(saltBytes)
	}

	digest := pbkdf2.Key([]byte(plainPassword), []byte(saltHex), iterations, 32, sha256.New)
	return fmt.Sprintf("%s$%x", saltHex, digest), nil
}
