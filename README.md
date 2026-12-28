# mt5cli — MetaTrader 5 CLI wrapper / installer

Wine-based wrapper approach for running MetaTrader 5 on Linux (Ubuntu 24.04).
The Runners MQL5 EA (`SidecarExecutor.mq5`) targets a real MT5 terminal — under Wine it runs unchanged against real tick data, spreads, and order execution.

## Repo layout

```
mt5cli/
  install.py      # pip-style installer: downloads mt5setup.exe from official server
  install.sh      # shell one-liner convenience wrapper
  README.md
  downloads/      # downloaded installers (gitignored)
  prefix/         # default Wine prefix (gitignored)
```

## How it works

1. `install.py` downloads the official MetaTrader 5 web installer from MetaQuotes' CDN:
   `https://download.mql5.com/cdn/web/metaquotes.software.corp/mt5/mt5setup.exe` (~23 MB)

2. Installs under Wine into a dedicated prefix.

3. Post-install, `terminal64.exe` lives under `<prefix>/drive_c/Program Files/MetaTrader 5/terminal64.exe`.

4. Drop `src/mql5/SidecarExecutor.mq5` (from the `Runners` repo) into that terminal's `MQL5/Experts/` folder, compile with MetaEditor, attach to a chart.

## Run

```bash
# requires wine (wine64) on PATH — see README in mt4cli for Ubuntu install steps
python3 mt5cli/install.py
```

Official server URL (pulled live at install time — no binaries stored in this repo):
```
https://download.mql5.com/cdn/web/metaquotes.software.corp/mt5/mt5setup.exe
```

## Reverse engineering?

Not recommended for v0.1-beta. MT4/MT5 are closed-source Windows PE binaries with a proprietary broker protocol. Under Wine the real terminal gives us real order execution, slippage, spread, and broker connectivity for free. Reverse engineering only makes sense if Wine fails for a specific broker's terminal/DLL.

## Next step after this repo

Move to `https://github.com/ProjectTradeSLM/Data` for the web-scraper/Data collection layer (Apify-backed, writes JSONL → Redis context cache).