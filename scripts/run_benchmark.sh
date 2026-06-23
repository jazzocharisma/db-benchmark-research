#!/bin/bash
# ============================================================
# Script Benchmark Otomatis — Versi Final
# Alur: Load → Run semua workload → Reset → Load berikutnya
# ============================================================

YCSB="python3 /ycsb/bin/ycsb"
OUTPUT_BASE="/output"
WORKLOAD_DIR="/workloads"
CONFIG_DIR="/config"

WORKLOADS=("a" "b" "c" "d" "e" "f")
THREADS=(1 4 8 16)

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

log()   { echo -e "${GREEN}[$(date '+%H:%M:%S')] $1${NC}"; }
warn()  { echo -e "${YELLOW}[$(date '+%H:%M:%S')] $1${NC}"; }
error() { echo -e "${RED}[$(date '+%H:%M:%S')] $1${NC}"; }

get_binding() {
    [ "$1" == "mongodb" ] && echo "mongodb" || echo "jdbc"
}

# ── LOAD PHASE ──────────────────────────────────────────────
do_load() {
    local db=$1 volume=$2 records=$3
    local binding=$(get_binding $db)
    local out_dir="${OUTPUT_BASE}/${db}/load/${volume}"
    mkdir -p "$out_dir"

    log ">>> LOAD | $db | $volume | $records records"

    cat > /tmp/workload_load << WEOF
recordcount=${records}
operationcount=${records}
workload=site.ycsb.workloads.CoreWorkload
readallfields=true
readproportion=0
updateproportion=0
scanproportion=0
insertproportion=1
requestdistribution=zipfian
fieldcount=10
fieldlength=100
WEOF

    $YCSB load $binding \
        -P /tmp/workload_load \
        -P "${CONFIG_DIR}/${db}.properties" \
        -threads 8 \
        -s 2>&1 | tee "${out_dir}/load_result.txt"

    log "<<< LOAD selesai | $db | $volume"
}

# ── RUN PHASE ───────────────────────────────────────────────
do_run() {
    local db=$1 workload=$2 volume=$3 records=$4 threads=$5
    local binding=$(get_binding $db)
    local out_dir="${OUTPUT_BASE}/${db}/workload_${workload}/${volume}/threads_${threads}"
    mkdir -p "$out_dir"

    log ">>> RUN | $db | workload_$workload | $volume | $threads threads"

    sed "s/^recordcount=.*/recordcount=${records}/" \
        "${WORKLOAD_DIR}/workload_${workload}" > /tmp/workload_current

    $YCSB run $binding \
        -P /tmp/workload_current \
        -P "${CONFIG_DIR}/${db}.properties" \
        -threads "$threads" \
        -s 2>&1 | tee "${out_dir}/result.txt"

    log "<<< DONE | $db | workload_$workload | $volume | $threads threads"
}

# ── MAIN ────────────────────────────────────────────────────
DB=${1:-"mysql"}   # mysql | cockroachdb | mongodb

log "========================================"
log "Memulai benchmark untuk: $DB"
log "========================================"

for volume in "low" "high"; do
    [ "$volume" == "low" ] && records=100000 || records=1000000

    log "========================================"
    log "SKENARIO: $volume volume ($records records)"
    log "========================================"

    # Load data
    do_load "$DB" "$volume" "$records"

    # Run semua workload x semua thread
    for workload in "${WORKLOADS[@]}"; do
        for threads in "${THREADS[@]}"; do
            do_run "$DB" "$workload" "$volume" "$records" "$threads"
        done
    done

    log "Skenario $volume selesai untuk $DB"
    log "Siap untuk reset database sebelum skenario berikutnya"

done

log "========================================"
log "Benchmark $DB selesai!"
log "========================================"
