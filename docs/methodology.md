# Measurement notes

[Results](../README.md) · [Architecture](architecture.md)

## Test system and scope

Two GeForce RTX 3090 cards connected by NVLink on a Linux desktop with GNOME Wayland. The game ran through Proton. The private test build was based on lsfg-vk 2.1.0 with LSFG 4.0 for the game runs. The same graphics settings were recorded across the four runs. Preset K identifies the DLSS model preset and does not specify a resolution scaling mode.

## Game runs

The [game CSV](../data/cyberpunk.csv) contains one aggregate row per run, with FPS rounded to one decimal place. Each day paired a single-GPU run with a dual-GPU run. The first day used the shared queue for both. On the second day only the dual-GPU run used dedicated presentation. Link counters confirmed the NVLink route. Blank transfer fields mean the single-GPU path had no cross-device transfer.

| Date | Single FPS | Dual FPS | Relative change |
|---|---:|---:|---:|
| 2026-12-26 | 33.1 | 31.8 | −3.9% |
| 2026-12-27 | 32.2 | 37.2 | +15.5% |

Compute each change as `100 × (dual / single − 1)` using the same day's game averages. These are descriptive comparisons. There are too few independent runs to estimate run-to-run uncertainty reliably.

Each game benchmark lasted 64 seconds. Layer telemetry spans about 76 seconds on December 26 and 80 seconds on December 27. On the first day the game closed before the summary was written, so surrounding telemetry windows were used. Layer FPS counts real and generated frames reported by the layer. It does not measure physical scanout. The p99 column summarizes the median of per-window p99 intervals, which can differ from a percentile over all frames. Minimum FPS and 1% low are distinct metrics.

## Controlled copy workload

The [synthetic CSV](../data/synthetic.csv) reports median real FPS from three alternating runs per configuration on the same revision at 4K HDR10, 3×, flow scale 1.0, without a display frame cap. Each row compares all four combinations of GPU count and queue placement. Load labels describe increasing image-copy work, not GPU utilization percentages. The synthetic chart selects model 4.0. The CSV includes model 3.1 and the single-GPU dedicated control.

## Replication priorities

1. Freeze one build and record the driver, compositor, Proton version, display mode, sync settings, DLSS scaling mode and power limits for every run.
2. Warm up the same scene, then alternate single/shared, dual/shared and dual/dedicated runs at least five times each. Verify the actual queue and transport to detect fallback.
3. Align telemetry with game benchmark boundaries. Keep per-run numbers, report the spread and check link counters in both directions.
4. Measure input-to-display latency independently. Test repeated HDR loads and longer play sessions separately from throughput.

The charts can be regenerated from these summaries. Exact replay of the game experiment requires the private build. The public transport PoC tests data movement independently of the game.
