# Motteke Oh! Dorobou — 中文漢化補丁 (Chinese translation patches)

《盆栽 / Motteke Oh! Dorobou》(SNES, 1991) 三個中文版本嘅 **IPS 補丁**。
每個補丁都由**乾淨日文原版 ROM** 逐 byte 生成，並經過 round-trip 驗證
（apply 完之後同出廠 ROM **byte-identical**）。

| 版本 | 補丁 | 輸出 ROM CRC32 | 輸出 ROM SHA256 |
|---|---|---|---|
| 繁體中文（台港用語） | `patches/motteke_zh_trad_v1.ips` | `814184c3` | `13045ae870194022bdc3546e4a3afa553969a6d158d68ec7f017c32534757918` |
| 简体中文 | `patches/motteke_zh_simp_v1.ips` | `56811bf8` | `64309b6599911aea70e9fae07fae13085786859e5f5c9f8477b61d5d5bdf9574` |
| 粵語（香港，書面語／較潦草口語） | `patches/motteke_zh_canto_v1.ips` | `d7142152` | `1b3bd9c2dd6bdf1bce65226276ee3bcf8da36ab12a3e5b77a54690454e33310a` |

---

## 1. 必需嘅原版 ROM（Base ROM）

三個補丁**只適用於**下面呢一個乾淨日文原版 dump。版本唔對就唔會 patch 成功。

| 欄位 | 值 |
|---|---|
| 檔案大小 | **1,572,864 bytes**（12 Mbit，HiROM） |
| CRC32 | **`843506bb`** |
| MD5 | `3db3ee440a5667474bab8779bde5b89b` |
| SHA1 | `1c3ecdd32de0a5aa1604a1bcede99eda35d7fa4a` |
| SHA256 | `43a66d688f027a2df276a824bec5a4bab281304c4052b992c5b728885748288f` |

**校驗方法（任何一個都得）：**

```bash
# CRC32
crc32 MottekeOhDorobou.sfc          # Windows: certutil -hashfile <file> CRC32
# SHA256
sha256sum MottekeOhDorobou.sfc      # Windows: certutil -hashfile <file> SHA256
```

**兩件事要留意：**

1. **唔好連 512-byte SMC copier header 一齊計。** 好多人由 goodsite 落載嘅 dump 係
   `1,573,376 bytes`（header + data）。請先自己剝走頭 512 bytes，令檔案啱啱好係
   `1,572,864 bytes`，再 patch（部分 patch 工具會自動剝 header）。
2. **唔好用已經 patch 過嘅 ROM 做 base。** 三個漢化版之間唔可以互相 patch。

---

## 2. 點樣 patch

**方法 A — ROM Patcher JS（網頁版，最簡單）**
1. 開 ROM Patcher JS → `Apply Patch` → 揀 `.ips` 檔
2. 揀你嘅原版 ROM（`MottekeOhDorobou.sfc`）
3. 輸出檔名（例如 `motteke_trad.sfc`）→ 開始
4. 做完用下面嘅 CRC32 對一次，應該完全一致

**方法 B — Flips / Lunar IPS（Windows / Linux）**
將 `.ips` 拖落原版 ROM 上面。

💡 呢啲 `.ips` 用**標準 IPS 格式**（`PATCH` + 記錄 + `EOF`，offset 係 24-bit
big-endian **絕對位置**），所以 ROM Patcher JS、Flips、Lunar IPS、Mednafen、
fceugx、mGBA/VBA 全部可以直接用，唔使轉格式。

**方法 C — 自己行（冇 patch 工具）**

```bash
python3 tools/ips_tool.py apply MottekeOhDorobou.sfc \
        patches/motteke_zh_trad_v1.ips motteke_trad.sfc
```

`tools/ips_tool.py` 亦有 `encode` / `verify` 兩個模式，可以自己重現呢三個補丁。

**⚠️ 輸出 ROM 會由 12 Mbit 變 16 Mbit**（`1,572,864` → `2,097,152 bytes`）。
呢個係正常嘅：漢化版嘅 65c816 動態字型引擎同 16x16 中文點陣要一個 expanded ROM bank
（字型 blob 喺 `0x188000–0x1A0000`），所以原版 ROM 被擴展咗。

---

## 3. 補丁檔案校驗（SHA256）

```
motteke_zh_trad_v1.ips   2,460,001 bytes
  crc32   5578bb36
  sha256  98bae8231aa492b76d064bb6bfc1c76c8bed89200d594dd022731eff7776aea7

motteke_zh_simp_v1.ips   2,445,200 bytes
  crc32   a36328df
  sha256  bf5f535868c891984f09081e84fe5d2e2ac91dc4720dcce37267d1ff5c40c351

motteke_zh_canto_v1.ips  2,474,834 bytes
  crc32   d3c464d1
  sha256  c0f5928e71a304cc5b6da733a86092cef2b5722df9df19355da62822ed95e652
```

---

## 4. 三個版本嘅分別

* **繁體中文**：台港用語譯本，保留原文細節；動態字型引擎同早期驗證版本一致，最穩。
* **简体中文**：簡體字版，同一套引擎。
* **粵語（香港）**：香港書面語，語氣較潦草；引擎碼同繁體版**唔完全相同**
  （粵語版嘅引擎區塊有差異）。

**三個版本唔可以互換**：每個版本嘅引擎碼 + 譯文 + 字型都係綁埋一齊，
用錯版本會出怪聲或者畫面錯。

---

## 5. 網戰（Netplay）

如果你用 SNESRecomp PC 版（Motteke Oh! Dorobou 中文 PC 版）上網：
**網戰雙方必須用同一個語言版本**（引擎碼唔同會 desync，rollback 會直接開唔到局）。
詳情見 `docs/WIN64_README_ZH.txt`。

---

## 6. Repo 內容

```
patches/            三個 IPS 補丁
tools/ips_tool.py   IPS encoder / applier（無 dependency，python3 就得）
translation/        劇本中文譯文 + 術語表（source of truth）
docs/               引擎技術筆記（動態字型引擎）+ PC 版說明
```

`docs/engine.md` 講緊呢套 65c816 動態字型引擎點樣做（VRAM pool、safe-slot 表、
VBlank DMA、2bpp planar 排版），有興趣自己 port 去其他 SNES 遊戲嘅可以睇。

---

## 7. 關於版權

* 呢個 repo **只包含補丁、譯文同工具**，**唔包含任何原版 ROM 檔案**。
  原版 ROM 屬 Konami / 對應版權方所有，請自行合法取得。
* 補丁內含嘅翻譯文字同 16x16 中文字型由 **Ashley Yan** 創作，以 CC BY-NC-SA 4.0 授權。
* 遊戲本體《Motteke Oh! Dorobou》之權利屬原版權方，本 repo 與其無關聯，
  亦無任何官方認可。

## 8. Windows PC 版（無 ROM 打包）

Release 有一個 **Windows x64 原生 PC 版**（SNESRecomp port，三語可選 + 網戰）。
壓縮包 **唔含任何 ROM**，用家要自己 patch 原版再放落 `roms\\`：

1. 準備乾淨原版 ROM（校驗值見上面第 1 節）
2. 用 `patches/` 入面嘅 `.ips` 打 patch（ROM Patcher JS / Flips / Lunar IPS 拖放，或用 `tools/ips_tool.py`）
3. patch 好嘅 ROM **改名**後放入 `roms\\motteke_trad.sfc` / `motteke_simp.sfc` / `motteke_canto.sfc`
4. 雙擊 `開始遊戲.bat` → 彈語言選擇 → 開始遊戲

網戰用 `網戰（開大廳）.bat`（開機 launcher 入面有 NETPLAY 掣；遊戲內 Ctrl+L launcher 冇）。
⚠️ 網戰雙方必須用同一個語言版本。詳情見 `docs/WIN64_README_ZH.txt`。

## 9. 畫面預覽（漢化效果）

同一個 frame index、同一場景，三個語言版本並排：

![繁 / 簡 / 粵 三語對照](docs/screenshots/compare_three_langs.png)

| 繁體中文 | 简体中文 | 粵語（香港） |
|---|---|---|
| ![繁體](docs/screenshots/shot_trad.png) | ![简体](docs/screenshots/shot_simp.png) | ![粵語](docs/screenshots/shot_canto.png) |

> 對白氣泡 = 漢化文字（16x16 中文點陣 + 65c816 動態字型引擎）。
> 遊戲內建嘅五十音輸入表等 UI 輔助面板維持日文原文（係玩家輸入角色名用嘅）。

## 10. Credit

* 原作：Konami（*Motteke Oh! Dorobou* / 盆栽, SNES）
* 中文翻譯、字型引擎、補丁工具：**Ashley Yan**（CC BY-NC-SA 4.0）
