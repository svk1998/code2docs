package main

import (
	"log"
	"os"
	"strconv"
	"time"
)

// main runs the escalation loop: every interval it escalates stale open tickets.
func main() {
	hours, _ := strconv.Atoi(getenv("STALE_HOURS", "24"))
	interval, _ := time.ParseDuration(getenv("ESCALATE_INTERVAL", "15m"))
	db := mustOpen(os.Getenv("DATABASE_URL"))
	for {
		n, err := EscalateStale(db, hours)
		if err != nil {
			log.Printf("escalation failed: %v", err)
		} else {
			log.Printf("escalated %d tickets", n)
		}
		time.Sleep(interval)
	}
}

func getenv(k, def string) string {
	if v := os.Getenv(k); v != "" {
		return v
	}
	return def
}
