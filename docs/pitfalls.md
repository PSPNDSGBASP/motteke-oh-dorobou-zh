# Pitfalls — symptom → root cause → fix → prevention

Every entry here is a bug that actually shipped and was diagnosed from VRAM/WRAM dumps.
Read before writing a new hook: these are architectural failures, not cosmetic ones.

---

### 1. Stage 2+ map or map event popup shows large 4bpp tile corruption

**Cause.** Engine caches / DMA queue placed in Bank `$7F` (`$7F6000` or `$7FE000`) collided
with the game's decompressed 4bpp map/event buffers.
**Fix.** Move all engine WRAM buffers to a verified unused island in Bank `$7E`
(e.g. `$7EF800..$7EFAFF`).
**Prevention.** Scan Bank 00/01 code for references to candidate addresses before claiming
an island is free. `$7F` is not free.

---

### 2. Random single characters blank out or swap mid-word (especially when the CPU uses items)

**Cause.** The main thread and the NMI VBlank handler shared the same 16-bit scratch address,
or Pool A's `slot_ptr` reset/wrap hit stale cache entries.
**Fix.** Give NMI its own private scratch address (`$7E1DF6`), and clear **only** Pool A's
cache table (`$FFFF`) on a new box init — never reset `slot_ptr`.
**Prevention.** Any variable written by both the main loop and the NMI handler needs its own
storage. Write down the ownership of every scratch byte.

---

### 3. Item names mutate into other items' glyphs when 9+ items are on screen

**Cause.** Pool B had fewer slots (28) than the number of unique CJK characters visible
simultaneously (33-34). The allocator wrapped and reused live slots.
**Fix.** Audit unused non-digit, non-icon BG3 tiles across all dumps and expand Pool B to
**33+ slots**.
**Prevention.** Size each pool against the worst-case *simultaneous unique* character count
of its screen, not the average.

---

### 4. Naming screen 50-on kana (e.g. オカキク) or the `(A)` button icon turns garbled

**Cause.** Player/CPU labels or default names were printed through Pool B and overwrote the
50-on tiles, or Pool C included the `(A)` button icon tile `0x1D0`.
**Fix.** Set an explicit Naming Screen flag (`$7E1DFA`) on Naming Screen init, route both the
label printer and the name printer to Pool C (high non-50-on tiles, excluding `0x1D0`), and
clear the flag on dialogue/scene transition **after saving the Chinese high byte**.
**Prevention.** Never infer a screen type from a "probably updated by now" state variable.
Set an explicit flag in that screen's own init routine.

---

### 5. All dialogue Chinese characters turn into blank spaces (only punctuation visible)

**Cause.** Clearing a flag with `LDA #$00` at the top of the glyph handler clobbered `A`,
which carried the Chinese high byte, before the `0xD4` subtraction.
**Fix.** Always save the high byte (`STA $7E1D08`) **before** loading `#$00` to clear a flag.
**Prevention.** In 65c816, `LDA` destroys `A`. Order matters: save first, then reload.

---

### 6. Overworld cloud shadows, animated icons, money digits or big rank digits turn into Chinese fragments

**Cause.** The dynamic tile pool included BG3 tiles the game reserves for weather
(`0x000..0x03F`), animations (`0x100..0x10F`), money digits (`0x168..0x187`) or rank digits
(`0x1D4..0x1FB`).
**Fix.** Use a table-driven slot list in ROM that explicitly excludes all reserved ranges.
**Prevention.** Audit BG3 VRAM across **all** gameplay states, later stages and overlays —
not just the intro cutscene.

---

### 7. Switching tabs (e.g. Shop Buy/Sell/Leave) or entering a screen reverts headers to garbled Japanese

**Cause.** The hook was placed on one sub-state instead of the unified tilemap DMA / redraw
routine, or ran before the MVN that copies the original Japanese tilemap.
**Fix.** Hook immediately **after** the background MVN and on the unified screen DMA exit;
restore `DBR=$00` before calling Bank `$C1` printers after `MVN $7E,$7E`.
**Prevention.** Find the single routine every screen funnels through. One hook there beats
dozens of per-screen hooks.

---

### 8. Yes/No choices turn into status-bar characters (任/務), or the game hangs on shortened menu items

**Cause.** Pool B wrapped around when the status bar and the Yes/No choice shared too few
slots, or the `$20` loop counter underflowed when a string was shortened.
**Fix.** Expand Pool B to 33+ slots, update the immediate length bytes at all
highlight/redraw callers, and guard `$20 >= 2` before decrementing.
**Prevention.** When you change a string's length, grep for every caller that hardcodes the
old length as an immediate operand.

---

### 9. Entering a newly hooked screen immediately crashes or hangs

**Cause.** The JSL hook (5-6 bytes) was off by one byte and overwrote an adjacent
instruction, or a `PLB`/`RTS`/`RTL`.
**Fix.** Verify the exact disassembly bytes before and after every hook offset and **assert
the exact replacement byte length** in the builder script.
**Prevention.** Any patcher that searches for a byte pattern must verify the match count and
the patch length, and fail loudly otherwise.

---

### 10. Buttons act wrong on one specific menu (e.g. ABXY all behave like A in the Item Menu, or A does nothing in a mini-game)

**Cause.** Emulator / 2P key-binding overlap makes the raw hardware register `$4218`/`$4219`
(`$7E044C`/`$7E044D`) report `0xC0` (A|X or B|Y simultaneously), tripping the game's
confirm-before-cancel checks.
**Fix.** Inspect `$7E044C..$7E045B` in a held-button WRAM dump and reproduce in a second
emulator (e.g. Snes9x) before touching any ROM input code.
**Prevention.** When an input bug appears in one build only, suspect the **host input layer**
before the ROM. Check the raw register, not the key event.

---

### 11. Glyph data looks like noise ("floral screens") and the vision model insists the text is fine

**Cause.** The 2bpp packing code combined plane 0 of row 0 with plane 0 of row 1 into one
16-bit word, instead of plane 0 of row 0 with plane 1 of row 0.
**Fix.** `lo = plane0[row]; hi = plane1[row]; word = lo | (hi << 8)` — plane interleaving is
per **row**, not per row-pair.
**Prevention.** Print the raw bits as ASCII before trusting downstream execution. Never
prompt a vision model with the expected output; it will hallucinate the expected text over
mangled pixels. The owner spotting a "vertical line" where "!" should be is what proved the
data was reaching VRAM, just scrambled.

---

### 12. CJK glyphs render fragmented (missing bottom or right half)

**Cause.** A character code was mapped onto a TID the game's text engine treats as a
"small character" (ゃ, ゅ, ょ) — for those, the engine deliberately skips writing the
bottom tile, so the lower quarter is never drawn.
**Fix.** Only hijack codes whose top tile `T` and bottom tile `T+1` are strictly unique and
conflict with no other code, so the engine treats them as normal full-height characters.
**Prevention.** Scan the whole ROM and map out all used tiles before choosing codes. Verify
the bottom row of the live WRAM tilemap buffer actually receives tiles.

---

### 13. A patched ROM appears to have no effect at all

**Cause.** The launcher caches the last ROM path in `rom.cfg` next to the executable and
reloads the original ROM, or the modified ROM fails the launcher's checksum/identity
validation.
**Fix.** Always launch with `--no-launcher --rom "<path>"`; delete `rom.cfg`; and update the
expected ROM identity/checksum when the ROM changes.
**Prevention.** Prove a static patch works with a **headless script run** and compare
WRAM/tilemap bytes — never conclude from a screenshot.
