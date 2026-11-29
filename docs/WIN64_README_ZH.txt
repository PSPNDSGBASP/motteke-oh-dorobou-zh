Motteke! Oh! Dorobou — 中文 PC 版（Windows x64）
================================================

原生 Windows PC 版 SNESRecomp port，內置**三個中文語言版本**，開機時可以自己揀。

  [1] 繁體中文    繁體中文版（台港用語，保留原文細節）
  [2] 簡體中文    简体中文版
  [3] 粵語（香港）粵語書面語版（香港用語，語氣較潦草）

建置日期：2026-11-29
編譯器：MinGW-w64 (x86_64-mingw32-g++ 13.2.0)，SDL3 靜態連結

── 怎樣開始玩 ───────────────────────────────────────────
**雙擊 `開始遊戲.bat`**（= 直接入遊戲），或者雙擊 exe 再自己揀語言。

第一次啟動會彈出「選擇語言版本」視窗，揀一次就得。
之後會記住你嘅選擇（`lang.cfg`），下次直接開機入遊戲。

想改返語言版本：
  1. 刪除同目錄嘅 `lang.cfg`，再行一次 exe；或者
  2. 命令行行 `MottekeOhDorobouSNESRecomp.exe --lang`（強制彈選擇畫面）

亦可以直接用命令行指定 ROM（跳過選擇畫面）：
  MottekeOhDorobouSNESRecomp.exe --no-launcher --rom roms\motteke_simp.sfc

── 網戰（netplay）★ 正確用法 ───────────────────────────
⚠️ **網戰掣只喺「開機 launcher」入面先有。**
遊戲入面按 Ctrl+L 開嘅係「遊戲內 launcher」，嗰個係 in-session 狀態，
框架刻意唔畀 NETPLAY 掣（因為一開房就會令行緊嘅 session 斷）。

正確步驟：
  1. 雙擊 **`網戰（開大廳）.bat`**（= `MottekeOhDorobouSNESRecomp.exe --launcher`）
     → 先彈語言選擇視窗 → 揀完就會開「開機 launcher」
  2. 喺 launcher 主畫面按右邊 **NETPLAY** 掣
  3. 三種玩法：
       * **Host Lobby**  → 開房（房名 / 密碼 / port，預設 7777 / 公開定私人）
       * **Join Lobby**  → 睇公開房列表，揀房加入（經 lobby server）
       * **Join Direct** → 直接打對方 IP:port（**同一個 router 局域網最穩**）
  4. 第一次會問你玩家名，之後記落 `config.ini` → `[Netplay] PlayerName`

其他注意：
  * ⚠️ **網戰雙方必須用同一個語言版本**（ROM digest 唔同就 desync / 开唔到局）
  * 局域網記得放行 Windows 防火牆 UDP 7777（第一次會彈提示，撳「允許」）
  * 預設 delay-sync；想用 rollback 就在大廳把 "Disable Rollback" 關咗
    （或環境變數 `SNES_NET_MODE=rollback`）
  * 呢個 build **冇 ICE**（冇 libjuice NAT 穿透），跨網絡靠 lobby server 嘅
    SFU relay；同一屋企 / 同一 router 一定得
  * 想改延遲 / port：`SNES_NET_DELAY`、`SNES_NET_BIND`、`SNES_NET_PEER`

── 內容 ────────────────────────────────────────────────
  開始遊戲.bat                     直接入遊戲（跳過 launcher）
  網戰（開大廳）.bat               開機 launcher（有 NETPLAY 掣，用嚟網戰）
  MottekeOhDorobouSNESRecomp.exe   主程式（13 MB，PE32+ x86-64）
  roms\motteke_trad.sfc            繁體中文 ROM（16 Mbit, 2,097,152 bytes）
  roms\motteke_simp.sfc            簡體中文 ROM
  roms\motteke_canto.sfc           粵語（香港）ROM
  config.ini                       設定（SkipLauncher = 1 = 跳過啟動器）
  assets/ mods/                    資源 + 模組目錄
  saves/                           存檔、SRAM、rewind（第一次執行自動生成）
  lang.cfg                         記住咗嘅語言選擇（第一次揀完自動生成）

**唔需要安裝任何 runtime**（MinGW runtime 已靜態連結，只依賴 Windows 系統 DLL）。
需要：Windows 10/11 x64

── 遊戲內 launcher（Ctrl+L）────────────────────────────
* 遊戲內按 **Ctrl + L** 可以叫出「遊戲內 launcher」
* 入面有 MODS / SAVES / SETTINGS 等頁面
* ⚠️ 呢個入面 **冇 NETPLAY**（in-session 限制），網戰要用開機 launcher

── 鍵位（常用）────────────────────────────────────────
  方向鍵 / WASD      移動
  Z                  確認、對話
  X / Esc            取消、選單
  A / S              跑步 / 互動
  Shift + 方向鍵     衝刺
  Ctrl + L           遊戲內 launcher（MODS / SAVES / SETTINGS）
  F1                 說明 / 狀態畫面

── 已知限制 ───────────────────────────────────────────
* 三個語言版本共用同一個執行檔，但每個 ROM 嘅引擎碼唔完全相同，
  唔支援中途轉版本（要重開遊戲）。
* 繁體版引擎 code 同之前驗證過嘅版本一致；粵語版改咗引擎，
  第一次行如果見到怪聲／畫面唔對，請回報。
* 網戰單 peer 只得 2 個座位（SNES 只有 2 個 controller port）。
  想要 4-8 人要 Super Multitap（框架有 emulate，但遊戲本身唔支援讀多過
  2 個手掣，所以實際上冇用）。

（本次 build 包含 netplay delay-sync + rollback 支援、開機 / 遊戲內 launcher、
 三語 ROM 選擇器、ROM digest 嚴格校驗。）
