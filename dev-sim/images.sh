# The images the pod runs. Sourced by build.sh, package.sh and the
# packaged run.sh. Localhost tags are built here; the rest are pulled.
SIM_IMAGES=(
    localhost/sim_plant:latest
    localhost/sim_scada:latest
    localhost/sim_flo:latest
    localhost/sim_price:latest
    localhost/sim_mm:latest
    localhost/sim_journal:latest
    localhost/sim_ear:latest
    localhost/sim_weather:latest
    localhost/sim_web:latest
    localhost/sim_frontend:latest
)
PULL_IMAGES=(
    ghcr.io/thegridelectric/dev-rabbit:latest
    docker.io/library/eclipse-mosquitto:2
    docker.io/library/postgres:16
    docker.io/timescale/timescaledb-ha:pg18-ts2.25
)
ALL_IMAGES=("${SIM_IMAGES[@]}" "${PULL_IMAGES[@]}")
BRUCE_VOLUME=sim-bruce
