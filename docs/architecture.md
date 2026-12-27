# Why the presentation queue mattered

[Results](../README.md) · [Methodology](methodology.md)

The first clue was a mismatch. The two-GPU path moved a 4K frame to the other card in 0.67 ms, yet the game rendered fewer frames. The transport counters confirmed NVLink traffic. The next question was which work had to finish before the rendering GPU could start the next frame.

## Finding the route between the cards

The [standalone transport study](https://github.com/gilvbp/vulkan-dual-gpu-poc/blob/feature/vulkan-dmabuf-dual-gpu/docs/TRANSPORTE.md) tested two RTX 3090s on Linux. On this setup, the tested DMA-BUF paths used system memory and PCIe. Even a successful CUDA peer copy between two Vulkan-exported allocations went over PCIe at about 8 GB/s.

Using native CUDA memory at one endpoint changed the measured route to NVLink at about 52 GB/s. Each GPU shared its own Vulkan allocations with its local CUDA context. A native CUDA staging allocation let the transfer cross the bridge before a local copy placed the pixels in the destination image.

The standalone 4K RGBA8 test measured 0.63 ms for the crossing and 2.12 ms for the sum of GPU copies. These are separate measurements from the HDR game runs. The important check was traffic on the physical link, beyond the success status of an API call.

## Following a frame through the corrected path

1. The first GPU renders the game. Its queue waits on the game's completion signals and hands off the frame.
2. A separate queue on that GPU captures the image. CUDA transfers it to the second GPU over NVLink.
3. The second GPU runs frame generation. At 3× it produces two intermediate images per real frame in steady state.
4. Each generated image returns as it becomes available. The dedicated queue on the first GPU handles the output copies and presentation. The monitor stays connected to that GPU.

The earlier design moved copies to another queue but left presentation on the game queue. Waiting for an image from the second GPU could still hold up later game work. Moving presentation too gave the rendering queue an opportunity to advance independently. A separate Vulkan queue does not guarantee independent hardware execution.

## Why a longer generation interval can coexist with higher FPS

In the December 27 comparison, the measured generation interval increased from 5.6 to 10.0 ms while the previous-frame wait fell from 26.1 to 22.4 ms. A longer stage can coexist with better throughput when work overlaps. The layer observes semaphore completion from the host, so its generation interval can include transfers and scheduling delays. Adding the measured copy times again would risk double counting.

In both dual-GPU runs, sending took 0.67 ms and the return copies summed to 1.27 ms per real frame. The game results are consistent with reduced serialization. A synchronized queue trace and repeated, interleaved game runs would test this explanation more directly.
