# Mac speed test for a small research project

Thank you for helping! This runs a speed test of small AI models on your Mac.
It takes **about 1–2 hours**, mostly waiting, and you need to be at the computer only for the first 5 minutes.

## What it does (and doesn't do)

- It measures **how fast your Mac runs three small, open AI models** (Qwen3 1.7B, 4B and 8B, from Hugging Face).
- It records your **chip name, memory size, GPU core count and macOS version**. Nothing else.
- It does **not** read your files, collect personal information, or upload anything. The only internet use is downloading the AI models (about 8 GB).
- Everything is saved into **one small file**, `device_results.json`, in this folder. You send that file back.
- It doesn't install anything system-wide. It creates a private Python environment **inside this folder**.

## What you need

- A Mac with an **Apple chip (M1, M2, M3, M4 or M5)**. Check via  → About This Mac → "Chip".
- About **12 GB of free disk space**.
- The Mac **plugged in**, with the lid open, for 1–2 hours.
- **Python 3.10 or newer.** The script checks this and tells you if you need to install it from python.org.

## How to run it

1. Unzip the folder you were sent and put it somewhere easy, for example your **Desktop**.
2. Open **Terminal** (press Cmd + Space, type `Terminal`, press Enter).
3. Type `cd ` (with a space after it), **drag the folder from Finder into the Terminal window**, and press **Enter**.
4. Paste this and press **Enter**:
   ```
   bash run_kit.sh
   ```
5. Wait for the first lines to appear:
   ```
   Device: Apple M2 Pro, 16.0 GB memory, ...
   Probe 1/2: memory speed ...
   ```
   After that you can leave it. Use the Mac lightly or not at all (no videos or games), since heavy use slows down the measurements.
6. When it prints **`ALL DONE.`**, send back the file **`device_results.json`** from this folder.

## If something goes wrong

- **The Mac slept or you closed Terminal:** run `bash run_kit.sh` again. It continues where it stopped.
- **A "download interrupted" message:** it retries automatically.
- **Any red error text:** take a screenshot and send it.
- **You need your Mac back:** press **Ctrl + C**, and run `bash run_kit.sh` again later.

## Cleaning up afterwards (optional)

- Delete this folder.
- Delete the downloaded AI models: in Finder, press **Cmd + Shift + G**, type `~/.cache/huggingface`, and delete that folder (about 8 GB).
  Only do this if you don't use Hugging Face models yourself.
