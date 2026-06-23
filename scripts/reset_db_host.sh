#!/bin/bash
log() { echo "[$(date '+%H:%M:%S')] $1"; }

log "Reset MySQL..."
docker exec bench-mysql mysql -u root -prootpassword ycsb \
    -e "TRUNCATE TABLE usertable;"
log "MySQL OK"

log "Reset CockroachDB..."
docker exec bench-cockroach ./cockroach sql --insecure \
    --execute="USE ycsb; TRUNCATE TABLE usertable;"
log "CockroachDB OK"

log "Reset MongoDB..."
docker exec bench-mongo mongosh \
    -u root -p rootpassword --authenticationDatabase admin \
    --eval "use ycsb; db.usertable.deleteMany({});"
log "MongoDB OK"

log "Semua database berhasil direset."
