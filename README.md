# Dual RTX 3090 on Linux

**112.0 total FPS with NVLink vs 95.6 on one GPU (+17.2%)** in Cyberpunk 2077 at 4K HDR10 with ray tracing and LSFG 4.0 at 3×. The layer counted both rendered and interpolated frames.

**Can a second GPU improve a game's rendering rate while generating extra frames?** In one Cyberpunk 2077 benchmark, moving frame generation to a second RTX 3090 over NVLink and presenting on a dedicated Vulkan queue raised the game's average from **32.2 to 37.2 FPS (+15.5%)**. With both GPUs sharing the game's presentation queue in an earlier test, the dual-GPU configuration lost ground.

[Technical article](docs/architecture.md) · [Test protocol](docs/methodology.md) · [Game data](data/cyberpunk.csv) · [Synthetic data](data/synthetic.csv)

![Total FPS including generated frames. December 26, 99.9 vs 96.3. December 27, 95.6 vs 112.0.](figures/output.svg)

![Rendered FPS in Cyberpunk. Dual GPU lost 3.9 percent on December 26 and gained 15.5 percent on December 27.](figures/cyberpunk.svg)

## What changed in the game?

Cyberpunk 2077 built-in benchmark on Linux, 3840 × 2160, HDR10, ray tracing enabled, DLSS preset K, LSFG 4.0 at 3× and flow scale 1.0. Both configurations used frame generation. The monitor stayed on the rendering GPU.

| December 27, 2026 | Single GPU · shared | NVLink · dedicated |
|---|---:|---:|
| Average FPS reported by the game | 32.2 | **37.2** |
| Generated FPS only (estimated at full 3×) | 64.4 | **74.4** |
| Total FPS at full 3× (estimated) | 96.6 | **111.6** |
| **Total FPS measured by the layer** | **95.6** | **112.0** |
| Minimum FPS reported by the game | 26.9 | **29.8** |
| Median of window p99 frame intervals | 46.0 ms | 41.6 ms |
| Average wait for the previous frame | 26.1 ms | 22.4 ms |
| Generation interval | 5.6 ms | 10.0 ms |

At full 3×, two interpolated frames accompany each rendered frame. Multiplying the game average by two estimates generated FPS alone. Multiplying it by three estimates total FPS over the same 64 seconds.

The measured total uses a different time window. The layer covered roughly 80 seconds including time around the benchmark. Its total includes generated frames. **112 FPS describes layer output.** The game rendered 37.2 FPS on average. No input-to-display latency measurement was taken.

**Preliminary result.** One run per configuration per day. The faster of the two single-GPU runs reached 33.1 FPS, which puts the dual-GPU gain at 12.4% against that baseline. The game runs alone cannot isolate the effect of queue placement across days.

## When does offloading help?

![Synthetic LSFG 4.0 results. Dedicated NVLink loses without copy load and wins under medium and heavy copy load.](figures/synthetic.svg)

With no competing copy workload, one GPU won by a wide margin. Under heavy copy load, the dedicated dual-GPU path reached 41.2 FPS versus 35.7 FPS on one card. This benchmark uses image copies to occupy the rendering GPU. It cannot reproduce the full mix of work in a game.

## Inspect the evidence

Run `python3 tools/figures.py` with Python 3.9 or newer to regenerate the SVG charts from the published summaries. No GPU or external packages are needed for the charts.

- [Vulkan dual-GPU transport experiments](https://github.com/gilvbp/vulkan-dual-gpu-poc/tree/feature/vulkan-dmabuf-dual-gpu) include the standalone benchmark and transport measurements.
- [Earlier public LSFG experiments](https://github.com/gilvbp/lsfg-vk/blob/feat/hud/docs/NVLink-Guide.md) cover a different software version and SDR.
- [Upstream lsfg-vk](https://git.lsfg-vk.dev/lsfg-vk.git) is the base for the private experiment.

This independent research report contains original analysis, measurement summaries and chart tooling. The modified 2.1.0 build used for the HDR10 experiment remains private. No game files, proprietary DLLs, patches or modified layer binaries are distributed here.
