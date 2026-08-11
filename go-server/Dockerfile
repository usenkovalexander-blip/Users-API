FROM golang:1.22-alpine AS builder

WORKDIR /src

COPY go.mod go.sum ./
COPY . .

RUN go mod download
RUN CGO_ENABLED=0 go build -o /users-api ./cmd/server

FROM alpine:3.20

RUN apk add --no-cache ca-certificates

WORKDIR /app

ENV DATA_DIR=/data \
    PORT=8080

RUN mkdir -p /data

COPY --from=builder /users-api /app/users-api

EXPOSE 8080

CMD ["/app/users-api"]
