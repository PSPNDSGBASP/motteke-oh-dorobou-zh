# 65c816 Dynamic Font Engine — architecture reference

Battle-tested on Motteke! Oh! Dorobou (19 ASM routines, 1161 translated entries,
1651 unique 16x16 glyphs, 105,664 bytes of glyph data).

## Why a dynamic engine at all

A SNES font bank holds a fixed number of 8x8 tiles. 16x16 CJK costs 4 tiles per character.
A typical dialogue box needs a 14-cell line and a full screen of UI needs far more unique
characters than any static bank can hold. So glyphs must be **uploaded at runtime** into
VRAM slots that the game is not using at that moment, and **evicted** when needed.

## Three VRAM pools

The key architectural decision: **not one pool, but three**, because different game
states have different lifetimes.

| Pool | Purpose | Lifetime / reset rule |
|---|---|---|
| **A — Dialogue** | Dialogue boxes, item descriptions, town guides | Circular allocation. On new dialogue-box init, clear **only the cache lookup table**, **preserving `slot_ptr`**. |
| **B — Persistent UI** | Menus, top status bar, police HUD, item lists, shop, tally, settings | **Never reset** by dialogue boxes. Size >= max simultaneous unique CJK chars on screen (33+ for 9-item screens). |
| **C — Naming screen** | 50-on player/CPU labels and default names | Activated by an **explicit VRAM/screen flag** set on Naming Screen init; cleared on dialogue/scene transition. Uses only high non-50-on tiles, **excluding controller button icons** (e.g. `(A)` = `0x1D0`). |

### Why Pool A resets its cache but not its pointer

On a new dialogue box you must forget the *old* characters so the cache doesn't return a
stale glyph id. But you must **not** rewind `slot_ptr`: earlier lines stay on screen, and
their slots are still live. If you rewind, the allocator hands out slots that are still
in use and stale cache hits ahead of `slot_ptr` morph mid-message.

### Why Pool C needs an explicit flag

The naming screen (50-on grid) uses tiles that the general dialogue allocator will happily
overwrite. Relying on a "delayed state variable" to detect it is a race. Set a dedicated
flag at the naming screen's init routine and route **both** the label printer and the name
printer to Pool C. Clear the flag on dialogue/scene transition **after saving the Chinese
high byte**.

## Slot list: table-driven, not computed

The engine must know which BG3 tiles are safe at runtime. **Maintain an explicit slot list
in ROM** (table-driven) rather than computing free ranges at runtime. The list must exclude
every tile range the game reserves for its own graphics.

Reserved ranges found by auditing BG3 VRAM across **all** gameplay states, later stages and
overlays — never only the intro cutscene:

| Range | Used by |
|---|---|
| `0x000..0x03F` | Overworld cloud shadows / weather |
| `0x100..0x10F` | Animated command icons, dice |
| `0x168..0x187` | Money digits |
| `0x1CE..0x1D3` | Controller button icons (`(A)`, `(B)`, …) |
| `0x1D4..0x1FB` | Stage big rank digits (`1`..`4位`) |

Skipping one of these ranges produces a very specific, very confusing symptom: the cloud
shadows or the rank digits turn into fragments of Chinese characters. If you see the *game's
own* graphics turning into Chinese, the pool included a reserved tile.

## WRAM and NMI concurrency

- **Avoid Bank `$7F`** (`$7Fxxxx`) unless you have verified it across **all** stages and
  map event popups — games decompress 4bpp map/event/icon buffers into `$7F` in later
  stages and your engine's buffers get destroyed.
- Place caches, the DMA ring buffer and flags in a **verified all-zero island** at the top of
  Bank `$7E` (e.g. `$7EF800..$7EFAFF`). Verify by scanning Bank 00/01 code for references.
- **NEVER share scratch bytes between the main thread and NMI.** An NMI firing mid-allocation
  corrupts the glyph id and blanks or swaps random characters. Give NMI its own private
  scratch address.
- Reset the DMA ring buffer's **count, head and tail together** — resetting only one leaves
  the queue inconsistent and you get stale uploads.
- On a scene transition that triggers an 8 KB font reload, invalidate **all** pool caches and
  the whole queue.

## NMI / VBlank DMA

- Keep total per-frame DMA inside the NTSC VBlank budget (~5.5 KB/frame).
- A full 8 KB JP font restore (needed for the naming screen) must be **split into 4 chunks of
  `0x0700` bytes** (1792 B/frame) spread over 4 frames, guarded by a dedicated VRAM-dirty
  flag.
- **Always** set `$2100 = #$80` (Forced Blank) and `$2115 = #$80` (VMAIN, +1 word increment)
  before every VRAM DMA.

## Cache keying

The cache maps a character code to a VRAM slot. Key it on the **full two-byte code**, not on
the low byte alone — Chinese uses a high-byte prefix range, so low-byte-only keying collides
between the ASCII range and the CJK range.

When a new glyph must be allocated:
1. Compute the free slot from the pool's free-slot list (or bump the circular pointer).
2. DMA the 64 bytes (4 tiles) from the ROM glyph table into that slot.
3. Store `code -> slot` in the cache.
4. Write the tile indices into the tilemap entry.

The tilemap entry for a 16x16 character needs **two** tile indices (left half, right half),
each pointing at a top tile whose bottom neighbour is `+1` in the font's vertical layout, or
at the two columns of the 2x2 tile block depending on the game's layout convention. Match
whatever the original renderer does — verify against live tilemap dumps.

## Regenerating the glyph table

The glyph ROM region is a flat table: entry `i` (character index `i`) = 64 bytes = 4 tiles of
16 bytes = TL, TR, BL, BR. Keep the Python builder deterministic and re-runnable:

- render each glyph from a crisp source bitmap at 16x16,
- map ink pixels to 2bpp palette indices,
- pack each 8x8 tile planar (plane 0 bytes 0-7, plane 1 bytes 8-15),
- emit the table as a binary blob linked into the expanded ROM bank.

Never hand-edit the blob. Regenerate it from the builder script.
