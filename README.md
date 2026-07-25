# 🚗 Smart Parking System (Green / Yellow / Red)

A small GUI simulation of a smarter parking-slot display system, built with Python's built-in `tkinter` library.

## 💡 The Idea

Most smart parking displays only show two states:

- 🟢 **Green** — slot is free
- 🔴 **Red** — slot is occupied

**Problem:** if two people both see the same green slot at the same time, they might both walk towards it — but only one of them can actually park there.

**This project adds a third state:**

- 🟡 **Yellow** — one person has *reserved* the slot and is walking towards it. No one else can take it while it's yellow.

If the person who reserved the slot doesn't arrive within a set time limit, it automatically reverts to green so it isn't wasted.

## 🔄 How a Slot Changes State

```
FREE  ──(someone reserves it)──▶  RESERVED
RESERVED ──(person arrives in time)──▶ OCCUPIED
RESERVED ──(timer runs out, no one arrived)──▶ FREE
OCCUPIED ──(car leaves)──▶ FREE
```

## ▶️ How to Run

No installation needed — this only uses Python's standard library (`tkinter`), no external packages.

```bash
python smart_parking_system.py
```

> **Note:** on some Linux systems, `tkinter` isn't installed by default. If you get a `ModuleNotFoundError`, install it with:
> ```bash
> sudo apt-get install python3-tk
> ```

## 🖱️ How to Use It

| Slot color | Click it to... |
|---|---|
| 🟢 Green (Free) | Reserve the slot — it turns yellow with a countdown |
| 🟡 Yellow (Reserved) | Confirm arrival — it turns red (occupied) |
| 🔴 Red (Occupied) | Simulate the car leaving — it turns back to green |

If a yellow slot's countdown reaches 0 before you click it, it automatically goes back to green on its own.

An **event log** at the bottom of the window records every action with a timestamp, so you can see the full history of what happened during a demo.

## ⚙️ Settings You Can Change

All the tunable values are at the top of `smart_parking_system.py`, under `SECTION 1: SETTINGS`:

| Setting | What it controls |
|---|---|
| `NUM_SLOTS` | Total number of parking slots shown |
| `RESERVATION_TIMEOUT` | Seconds before an unclaimed reservation expires (set to `5` for demo purposes — use `300` for a real 5-minute timeout) |
| `SLOT_WIDTH_PX` / `SLOT_HEIGHT_PX` | Size of each slot box in pixels |
| `GRID_COLUMNS` | How many slots appear per row |
| `SLOT_COLOR` / `TEXT_COLOR` | Colors used for each state |

## 🛠️ Built With

- Python 3
- `tkinter` (built into Python's standard library — no extra install needed)

## 📌 Notes

- This started as a hackathon idea, first built as a first-year student using ChatGPT, and later refined/documented with the help of Claude (Anthropic's AI assistant).
- This is a simulation/demo, not a production-ready IoT system. In a real deployment, slot occupancy would come from physical sensors (ultrasonic/IR sensors, cameras, etc.) rather than manual clicks.

