# syntax=docker/dockerfile:1.7
# The live simulator: ProcessSimulator's engine at the pinned releases, writing into PlantMind's database through
# PlantMind's writer (simulator_service/live.py). Its output folder (answer key, checkpoint) is this service's own
# volume; no other service mounts it.
#
# Build context `processsimulator`: a ProcessSimulator git checkout (only its .git is used; each package is taken
# at its release tag). The tags must match packs/<pack>/pack.yaml `simulator:` (tests/test_live_deploy.py checks).
FROM python:3.12-slim

ARG CORE_TAG=plantsim-v0.4.0
ARG PLANT_PACKAGES="AmmoniaSim:ammsim-v0.3.0 UreaSim:ureasim-v0.2.0"
ARG SITE_FILE=UreaSim/sites/live.yaml

RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*

COPY --from=processsimulator .git /tmp/ps.git
RUN set -e; mkdir -p /opt/ps /opt/site; \
    git --git-dir=/tmp/ps.git archive "$CORE_TAG" PlantSimCore | tar -x -C /opt/ps; \
    for spec in $PLANT_PACKAGES; do \
        git --git-dir=/tmp/ps.git archive "${spec#*:}" "${spec%%:*}" | tar -x -C /opt/ps; \
    done; \
    site_tag=$(for spec in $PLANT_PACKAGES; do case "$SITE_FILE" in "${spec%%:*}"/*) echo "${spec#*:}";; esac; done); \
    git --git-dir=/tmp/ps.git show "$site_tag:$SITE_FILE" > /opt/site/live.yaml; \
    pip install --no-cache-dir -e /opt/ps/PlantSimCore $(for spec in $PLANT_PACKAGES; do echo -e /opt/ps/${spec%%:*}; done); \
    rm -rf /tmp/ps.git

WORKDIR /app
COPY pyproject.toml ./
COPY shared ./shared
COPY simulator_service ./simulator_service
RUN pip install --no-cache-dir --no-deps . && pip install --no-cache-dir "pydantic>=2.7" pyyaml "psycopg[binary]>=3.2"

VOLUME /data/live
ENTRYPOINT ["python", "-m", "simulator_service.live", "/opt/site/live.yaml", "--out", "/data/live"]
