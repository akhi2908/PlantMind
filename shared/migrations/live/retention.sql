-- Live database only (applied by the simulator's start script, not by `migrate`): about 110,000 points a day.
-- Raw points: compressed after 7 days, kept 12 months. Hourly means (good quality) kept beyond that.
ALTER TABLE ts_points SET (timescaledb.compress, timescaledb.compress_segmentby = 'series_key',
                           timescaledb.compress_orderby = 'ts');
SELECT add_compression_policy('ts_points', INTERVAL '7 days', if_not_exists => true);

CREATE MATERIALIZED VIEW IF NOT EXISTS ts_hourly WITH (timescaledb.continuous) AS
SELECT series_key, time_bucket(INTERVAL '1 hour', ts) AS ts,
       avg(value) FILTER (WHERE quality = 0) AS value, count(*) FILTER (WHERE quality = 0) AS n
FROM ts_points GROUP BY series_key, time_bucket(INTERVAL '1 hour', ts)
WITH NO DATA;
-- Refresh buckets up to 330 days back (inside the raw retention, so a refresh never sees dropped raw data);
-- only buckets whose raw data changed are recomputed, so a backfill is aggregated once.
SELECT add_continuous_aggregate_policy('ts_hourly', start_offset => INTERVAL '330 days',
                                       end_offset => INTERVAL '1 hour', schedule_interval => INTERVAL '1 hour',
                                       if_not_exists => true);
SELECT add_retention_policy('ts_points', INTERVAL '12 months', if_not_exists => true);
