"""
=====================================================================
 SMART PARKING SYSTEM  (with Reserved / Yellow slot concept)
=====================================================================

WHAT PROBLEM DOES THIS SOLVE?
------------------------------
A normal smart parking display only shows two states:
    GREEN = slot is empty
    RED   = slot is occupied

Problem: If two people both see the same GREEN slot on their phone/
screen, both of them might walk towards it at the same time -> only
one can actually park -> the other person wastes time.

OUR IDEA (3-state system):
---------------------------
    GREEN  -> slot is free, anyone can reserve it
    YELLOW -> slot has been RESERVED by one person (walking towards it).
              While it is yellow, nobody else can take it.
    RED    -> the person has ARRIVED and parked. Slot is occupied.

    If the person who reserved a slot never turns up within a fixed
    time limit (we use 5 seconds here for demo purposes; in real life
    this would be 5 minutes), the slot automatically goes back to
    GREEN so it isn't wasted.

HOW THE STATES CHANGE (this is the whole logic of the project):

        FREE  --(someone reserves it)-->  RESERVED
        RESERVED --(person arrives in time)--> OCCUPIED
        RESERVED --(timer runs out, nobody arrived)--> FREE
        OCCUPIED --(car leaves)--> FREE

This file builds a small GUI (graphical window) using Python's
built-in "tkinter" library so the 3 colors can actually be SEEN and
clicked, instead of just printed as text.
=====================================================================
"""

import tkinter as tk
from tkinter import font as tkfont
import time


# =====================================================================
# SECTION 1: SETTINGS YOU CAN EASILY CHANGE
# =====================================================================
# Keeping all the "tunable" values together at the top makes the code
# easy to explain: "if you want more slots, just change this one number."

NUM_SLOTS = 9                 # how many parking slots to simulate
RESERVATION_TIMEOUT = 5       # seconds a reservation is held before it expires
                              # (use 300 for a real 5-minute timeout)

SLOT_WIDTH_PX = 140           # width of each slot box, in pixels
SLOT_HEIGHT_PX = 100          # height of each slot box, in pixels
GRID_COLUMNS = 3              # slots per row (3 columns -> 3x3 grid for 9 slots)

# Background window color
WINDOW_BG = "#1e1e2f"

# Colors for each of the 3 states (feel free to change these hex codes)
SLOT_COLOR = {
    "free": "#2ecc71",        # green  = free
    "reserved": "#f1c40f",    # yellow = reserved
    "occupied": "#e74c3c",    # red    = occupied
}

# Text color used on top of each slot color (dark text on light colors)
TEXT_COLOR = {
    "free": "#0b3d1f",
    "reserved": "#5c4a00",
    "occupied": "#4a0d0d",
}

# Word shown on the slot for each state
STATUS_LABEL = {
    "free": "FREE",
    "reserved": "RESERVED",
    "occupied": "OCCUPIED",
}

# Fonts used across the app
FONT_FAMILY = "Trebuchet MS"


# =====================================================================
# SECTION 2: THE "ParkingSlot" CLASS
# =====================================================================
# This class simply stores everything about ONE slot:
#   - its ID number
#   - its current status (free / reserved / occupied)
#   - a reference to its on-screen box and timer text
# Keeping this separate from the GUI code makes the logic easy to
# explain on its own, without talking about tkinter at all.

class ParkingSlot:
    def __init__(self, slot_id, box_widget, timer_widget):
        self.slot_id = slot_id
        self.status = "free"          # always starts empty
        self.box_widget = box_widget       # the on-screen colored box
        self.timer_widget = timer_widget   # the small countdown text under it
        self.seconds_left = 0
        self.scheduled_job = None      # tkinter's handle to cancel a pending timer

    def redraw(self):
        """Update the box's color and text to match its current status."""
        self.box_widget.config(
            bg=SLOT_COLOR[self.status],
            fg=TEXT_COLOR[self.status],
            text=f"Slot {self.slot_id}\n{STATUS_LABEL[self.status]}",
        )
        # Only show the countdown while the slot is reserved
        if self.status != "reserved":
            self.timer_widget.config(text="")


# =====================================================================
# SECTION 3: THE MAIN APPLICATION (builds the window + handles clicks)
# =====================================================================

class SmartParkingApp:
    def __init__(self, root):
        self.root = root
        self.slots = {}          # will hold slot_id -> ParkingSlot object

        self._build_window()
        self._build_slot_grid()
        self._build_event_log()

    # -----------------------------------------------------------------
    # 3.1 WINDOW SETUP (title, heading, instructions)
    # -----------------------------------------------------------------
    def _build_window(self):
        self.root.title("Smart Parking System")
        self.root.configure(bg=WINDOW_BG)

        self.title_font = tkfont.Font(family=FONT_FAMILY, size=20, weight="bold")
        self.text_font = tkfont.Font(family=FONT_FAMILY, size=11)
        self.slot_font = tkfont.Font(family=FONT_FAMILY, size=13, weight="bold")

        tk.Label(
            self.root, text="Smart Parking System", font=self.title_font,
            bg=WINDOW_BG, fg="white"
        ).pack(pady=(15, 5))

        tk.Label(
            self.root,
            text=(
                "GREEN = free    |    YELLOW = reserved (expires in "
                f"{RESERVATION_TIMEOUT}s)    |    RED = occupied\n"
                "Click a GREEN slot to reserve  ->  click YELLOW to confirm arrival  ->  click RED to leave"
            ),
            font=self.text_font, bg=WINDOW_BG, fg="#cccccc", justify="center"
        ).pack(pady=(0, 15))

    # -----------------------------------------------------------------
    # 3.2 BUILD THE GRID OF PARKING SLOT BOXES
    # -----------------------------------------------------------------
    def _build_slot_grid(self):
        grid_frame = tk.Frame(self.root, bg=WINDOW_BG)
        grid_frame.pack(padx=20, pady=5)

        for i in range(1, NUM_SLOTS + 1):
            row, col = divmod(i - 1, GRID_COLUMNS)

            # A fixed-pixel-size container so every box is exactly the
            # same size regardless of the text/font inside it.
            container = tk.Frame(
                grid_frame, width=SLOT_WIDTH_PX, height=SLOT_HEIGHT_PX,
                bg=WINDOW_BG
            )
            container.grid(row=row, column=col, padx=12, pady=12)
            container.pack_propagate(False)   # stop it shrinking to fit contents

            box = tk.Button(
                container, font=self.slot_font, relief="flat", bd=0,
                cursor="hand2", highlightthickness=0
            )
            box.pack(fill="both", expand=True)

            timer_text = tk.Label(
                grid_frame, text="", font=self.text_font, bg=WINDOW_BG, fg="#ffcc00"
            )
            timer_text.grid(row=row, column=col, sticky="s")

            slot = ParkingSlot(i, box, timer_text)
            # lambda with default arg (s=slot) avoids the classic "late
            # binding" bug where every button would end up controlling
            # the LAST slot created.
            box.config(command=lambda s=slot: self.on_slot_clicked(s))

            self.slots[i] = slot
            slot.redraw()

    # -----------------------------------------------------------------
    # 3.3 EVENT LOG PANEL (shows a running history of what happened)
    # -----------------------------------------------------------------
    def _build_event_log(self):
        tk.Label(
            self.root, text="Event Log", font=self.text_font,
            bg=WINDOW_BG, fg="white"
        ).pack(pady=(15, 0))

        self.log_list = tk.Listbox(
            self.root, width=62, height=8, bg="#111122", fg="#00ff90",
            font=("Consolas", 9), highlightthickness=0, bd=0
        )
        self.log_list.pack(padx=20, pady=(5, 15))

    def log_event(self, message):
        timestamp = time.strftime("%H:%M:%S")
        self.log_list.insert(0, f"[{timestamp}] {message}")   # newest on top

    # =====================================================================
    # SECTION 4: THE CORE LOGIC  -- what happens when a slot is clicked
    # =====================================================================
    # This single function decides what a click means, based on the
    # slot's CURRENT status. This is the heart of the whole project.

    def on_slot_clicked(self, slot: ParkingSlot):
        if slot.status == "free":
            self.reserve(slot)
        elif slot.status == "reserved":
            self.confirm_arrival(slot)
        elif slot.status == "occupied":
            self.vacate(slot)

    # ---- FREE -> RESERVED --------------------------------------------
    def reserve(self, slot: ParkingSlot):
        slot.status = "reserved"
        slot.seconds_left = RESERVATION_TIMEOUT
        slot.redraw()
        self.log_event(f"Slot {slot.slot_id}: RESERVED (has {RESERVATION_TIMEOUT}s to arrive)")
        self._run_countdown(slot)

    # ---- Countdown timer for a reserved slot --------------------------
    def _run_countdown(self, slot: ParkingSlot):
        # If something already changed this slot's state (e.g. the
        # person arrived early), stop the countdown - don't keep ticking.
        if slot.status != "reserved":
            return

        slot.timer_widget.config(text=f"Expires in {slot.seconds_left}s")

        if slot.seconds_left <= 0:
            self._expire_reservation(slot)
            return

        slot.seconds_left -= 1
        # root.after(1000, ...) = "call this function again after 1000ms"
        # This is tkinter's built-in way of running a timer without
        # freezing the rest of the app.
        slot.scheduled_job = self.root.after(1000, lambda: self._run_countdown(slot))

    # ---- RESERVED -> FREE  (timeout expired, person never arrived) ----
    def _expire_reservation(self, slot: ParkingSlot):
        slot.status = "free"
        slot.redraw()
        self.log_event(f"Slot {slot.slot_id}: reservation EXPIRED -> back to FREE")

    # ---- RESERVED -> OCCUPIED  (person arrived in time) ---------------
    def confirm_arrival(self, slot: ParkingSlot):
        if slot.scheduled_job is not None:
            self.root.after_cancel(slot.scheduled_job)   # stop the countdown
            slot.scheduled_job = None
        slot.status = "occupied"
        slot.redraw()
        self.log_event(f"Slot {slot.slot_id}: ARRIVAL confirmed -> now OCCUPIED")

    # ---- OCCUPIED -> FREE  (car leaves) --------------------------------
    def vacate(self, slot: ParkingSlot):
        slot.status = "free"
        slot.redraw()
        self.log_event(f"Slot {slot.slot_id}: car left -> now FREE")


# =====================================================================
# SECTION 5: PROGRAM ENTRY POINT
# =====================================================================
# Everything below only runs when you execute this file directly
# (not when it's imported elsewhere).

if __name__ == "__main__":
    root = tk.Tk()
    app = SmartParkingApp(root)
    root.mainloop()   # keeps the window open and listening for clicks