# Shaders

Measured FPS per pack, shader and GPU is in `data/shaders.csv`. How to measure, side effects (Flywheel falls back to off, VRAM, harmless warnings) and settings that help are kept in private notes.

Findings from the data (RTX 3050 laptop, 1280x720):

- A shader roughly halves the FPS in a big pack (kitchensink: 147-178 without, 67-101 with). The gap between shaders is 15-30%.
- MakeUp-UltraFast is the lightest tested; Complementary Unbound r5.10 the heaviest.
- Heap barely changes with a shader (peak 5.44-5.50 GB in all three kitchensink runs); the cost is VRAM and native memory.
- The kitchensink runs had under 1 GB of free RAM, so compare shaders with each other, not with other PCs.
