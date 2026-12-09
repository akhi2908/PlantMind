# PlantMind's Python services (API, live analytics, plant agents). They only connect to the database: none of
# them mounts the simulator's output folder.
FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml ./
COPY shared ./shared
COPY knowledge ./knowledge
COPY analytics ./analytics
COPY agents ./agents
COPY simulator_service ./simulator_service
COPY onboarding ./onboarding
COPY docgen ./docgen
COPY packs ./packs
RUN pip install --no-cache-dir .
ENV PYTHONUNBUFFERED=1
