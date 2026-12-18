package main

import "database/sql"

// EscalateStale moves open tickets untouched for `hours` to the "escalations" team.
func EscalateStale(db *sql.DB, hours int) (int64, error) {
	res, err := db.Exec(`UPDATE tickets SET team='escalations', updated_at=now()
		WHERE status='open' AND updated_at < now() - make_interval(hours => $1)`, hours)
	if err != nil {
		return 0, err
	}
	return res.RowsAffected()
}

func mustOpen(dsn string) *sql.DB {
	db, err := sql.Open("postgres", dsn)
	if err != nil {
		panic(err)
	}
	return db
}
