"""Black-and-gold Tkinter front end for the Starlight Theater project."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox

from data import CHART, SHOWS
from theater import best_spot


BG = "#080808"
PANEL = "#151515"
GOLD = "#d6aa3a"
BRIGHT_GOLD = "#ffd76a"
TEXT = "#f6f0df"
MUTED = "#a9a18d"
OPEN = "#29261e"
TAKEN = "#5a2020"
SELECTED = "#b88622"
COUNTER_BG = "#e7c45b"
COUNTER_SURFACE = "#fff9e6"
INK = "#000000"


class MovieMarathonGUI(tk.Tk):
    """Interactive ticket counter for booking groups in the theater."""

    def __init__(self) -> None:
        super().__init__()
        self.title("ST★RLIGHT THEATER  •  New Year's Eve Marathon")
        self.configure(bg=BG)
        self.minsize(880, 650)
        self.geometry("1040x760")

        self.chart = [list(row) for row in CHART]
        self.seated: dict[str, tuple[int, int]] = {}
        self.group_sizes: dict[str, int] = {}
        self.waitlist: list[str] = []
        self.seat_buttons: dict[tuple[int, int], tk.Button] = {}
        self.highlighted: set[tuple[int, int]] = set()
        self.pulse_job: str | None = None
        self.pulse_on = False

        self.name_var = tk.StringVar()
        self.size_var = tk.StringVar(value="2")
        self.status_var = tk.StringVar(value="Welcome to the Starlight Theater ticket counter.")
        self.waitlist_var = tk.StringVar(value="Waitlist: empty")
        self.show_var = tk.StringVar(value=SHOWS[0][0])

        self._build_styles()
        self._build_header()
        self._build_content()
        self._build_footer()
        self._animate_marquee()
        self._refresh_seats()

    def _build_styles(self) -> None:
        self.option_add("*Font", "Helvetica 11")
        self.option_add("*Button.Cursor", "hand2")

    def _build_header(self) -> None:
        header = tk.Frame(self, bg=BG, height=112)
        header.pack(fill="x", padx=28, pady=(18, 5))
        header.pack_propagate(False)

        tk.Label(header, text="✦  ST★RLIGHT  ✦", bg=BG, fg=GOLD,
                 font=("Helvetica", 27, "bold")).pack(pady=(3, 0))
        self.marquee = tk.Label(header, text="NEW YEAR'S EVE  •  ONE NIGHT ONLY  •  FOUR FEATURE FILMS",
                                bg=BG, fg=MUTED, font=("Helvetica", 10, "bold"))
        self.marquee.pack(pady=(4, 0))
        tk.Frame(header, bg=GOLD, height=2).pack(fill="x", pady=(15, 0))

    def _build_content(self) -> None:
        content = tk.Frame(self, bg=BG)
        content.pack(fill="both", expand=True, padx=28, pady=10)

        self._build_theater_panel(content)
        self._build_control_panel(content)

    def _build_theater_panel(self, parent: tk.Misc) -> None:
        panel = tk.Frame(parent, bg=PANEL, padx=22, pady=18)
        panel.pack(side="left", fill="both", expand=True, padx=(0, 12))

        tk.Label(panel, text="THEATER MAP", bg=PANEL, fg=BRIGHT_GOLD,
                 font=("Helvetica", 15, "bold")).pack(anchor="w")
        tk.Label(panel, text="SCREEN", bg=GOLD, fg=BG, height=1,
                 font=("Helvetica", 10, "bold")).pack(fill="x", pady=(15, 14))

        map_frame = tk.Frame(panel, bg=PANEL)
        map_frame.pack(expand=True)
        for row_number, row in enumerate(self.chart, start=1):
            tk.Label(map_frame, text=f"{row_number}", width=2, bg=PANEL, fg=MUTED,
                     font=("Helvetica", 10, "bold")).grid(row=row_number - 1, column=0, padx=(0, 8), pady=5)
            for seat_number in range(1, len(row) + 1):
                button = tk.Button(map_frame, text=str(seat_number), width=3, height=1,
                                   relief="flat", bd=0, font=("Helvetica", 9, "bold"),
                                   command=lambda r=row_number, s=seat_number: self._seat_clicked(r, s))
                button.grid(row=row_number - 1, column=seat_number, padx=2, pady=5)
                self.seat_buttons[(row_number, seat_number)] = button

        legend = tk.Frame(panel, bg=PANEL)
        legend.pack(pady=(16, 0))
        for color, label in ((OPEN, "Open"), (TAKEN, "Taken"), (SELECTED, "Best spot")):
            tk.Label(legend, text="  ", bg=color).pack(side="left", padx=(8, 4))
            tk.Label(legend, text=label, bg=PANEL, fg=MUTED).pack(side="left")

    def _build_control_panel(self, parent: tk.Misc) -> None:
        # A light counter panel with black text keeps the controls readable and
        # gives the main actions strong contrast for low-vision users.
        panel = tk.Frame(parent, bg=COUNTER_BG, width=300, padx=20, pady=18)
        panel.pack(side="right", fill="y")
        panel.pack_propagate(False)

        tk.Label(panel, text="TICKET COUNTER", bg=COUNTER_BG, fg=INK,
                 font=("Helvetica", 15, "bold")).pack(anchor="w", pady=(0, 15))

        tk.Label(panel, text="Guest or group name", bg=COUNTER_BG, fg=INK).pack(anchor="w")
        name_entry = tk.Entry(panel, textvariable=self.name_var, bg=COUNTER_SURFACE, fg=INK,
                              insertbackground=INK, relief="flat", font=("Helvetica", 12),
                              highlightthickness=2, highlightbackground=COUNTER_BG,
                              highlightcolor=GOLD)
        name_entry.pack(fill="x", ipady=8, pady=(4, 13))

        tk.Label(panel, text="Party size", bg=COUNTER_BG, fg=INK).pack(anchor="w")
        size_menu = tk.OptionMenu(panel, self.size_var, *[str(number) for number in range(1, 10)])
        size_menu.configure(bg=COUNTER_SURFACE, fg=INK, activebackground=GOLD, activeforeground=INK,
                            relief="flat", highlightthickness=2, highlightbackground=COUNTER_BG,
                            highlightcolor=GOLD, width=8)
        size_menu["menu"].configure(bg=COUNTER_SURFACE, fg=INK,
                                     activebackground=GOLD, activeforeground=INK)
        size_menu.pack(anchor="w", pady=(4, 18))

        self._make_button(panel, "FIND BEST SEATS", self._preview_spot, GOLD, INK).pack(fill="x", pady=4)
        self._make_button(panel, "BOOK GROUP", self._book_group, GOLD, INK).pack(fill="x", pady=4)
        self._make_button(panel, "CANCEL GROUP", self._cancel_group, COUNTER_SURFACE, INK).pack(fill="x", pady=4)

        tk.Frame(panel, bg="#6e5417", height=2).pack(fill="x", pady=18)
        tk.Label(panel, text="MARATHON PLAN", bg=COUNTER_BG, fg=INK,
                 font=("Helvetica", 12, "bold")).pack(anchor="w")
        tk.Label(panel, text="Seats for every showing", bg=COUNTER_BG, fg=INK).pack(anchor="w", pady=(2, 7))
        self._make_button(panel, "SHOW MY PLAN", self._show_plan, COUNTER_SURFACE, INK).pack(fill="x", pady=4)

        tk.Frame(panel, bg="#6e5417", height=2).pack(fill="x", pady=18)
        tk.Label(panel, textvariable=self.waitlist_var, bg=COUNTER_BG, fg=INK,
                 justify="left", wraplength=255).pack(anchor="w")

    def _build_footer(self) -> None:
        footer = tk.Frame(self, bg=BG, padx=28, pady=12)
        footer.pack(fill="x")
        tk.Label(footer, textvariable=self.status_var, bg=BG, fg=GOLD,
                 anchor="w", font=("Helvetica", 10, "italic")).pack(side="left", fill="x", expand=True)
        tk.Button(footer, text="RESET NIGHT", command=self._reset, bg=BG, fg=MUTED,
                  activebackground=GOLD, activeforeground=BG, relief="flat", bd=0).pack(side="right")

    def _make_button(self, parent: tk.Misc, text: str, command, bg: str, fg: str) -> tk.Button:
        button = tk.Button(parent, text=text, command=command, bg=bg, fg=fg,
                           activebackground=BRIGHT_GOLD, activeforeground=BG,
                           relief="flat", bd=0, pady=9, font=("Helvetica", 10, "bold"))
        original = bg
        button.bind("<Enter>", lambda _event: button.configure(bg=BRIGHT_GOLD, fg=BG))
        button.bind("<Leave>", lambda _event: button.configure(bg=original, fg=fg))
        return button

    def _chart_strings(self) -> list[str]:
        return ["".join(row) for row in self.chart]

    def _refresh_seats(self) -> None:
        for (row, seat), button in self.seat_buttons.items():
            if (row, seat) in self.highlighted:
                color, label = SELECTED, "★"
            elif self.chart[row - 1][seat - 1] == "O":
                color, label = OPEN, str(seat)
            else:
                color, label = TAKEN, "×"
            button.configure(bg=color, fg=BRIGHT_GOLD if color != TAKEN else "#e8a0a0", text=label)

    def _read_request(self) -> tuple[str, int] | None:
        name = self.name_var.get().strip()
        try:
            size = int(self.size_var.get())
        except ValueError:
            size = 0
        if not name:
            messagebox.showwarning("Name needed", "Enter a guest or group name first.")
            return None
        if size < 1:
            messagebox.showwarning("Party size", "Choose a party size from 1 to 9.")
            return None
        return name, size

    def _preview_spot(self) -> None:
        request = self._read_request()
        if request is None:
            return
        name, size = request
        spot = best_spot(self._chart_strings(), size)
        if spot is None:
            self.highlighted.clear()
            self._refresh_seats()
            self.status_var.set(f"No single-row spot is available for {name}; they can join the waitlist.")
            return
        row, first_seat = spot
        self.highlighted = {(row, seat) for seat in range(first_seat, first_seat + size)}
        self._refresh_seats()
        self._start_pulse()
        self.status_var.set(f"Best spot for {name}: row {row}, seats {first_seat}–{first_seat + size - 1}.")

    def _book_group(self) -> None:
        request = self._read_request()
        if request is None:
            return
        name, size = request
        if name in self.seated or name in self.waitlist:
            messagebox.showwarning("Already listed", f"{name} is already seated or on the waitlist.")
            return
        spot = best_spot(self._chart_strings(), size)
        self.group_sizes[name] = size
        if spot is None:
            self.waitlist.append(name)
            self.status_var.set(f"{name} was added to the waitlist.")
            result_message = (
                f"{name} could not fit in one row, so they were added to the waitlist.\n\n"
                f"Current waitlist position: {len(self.waitlist)}"
            )
        else:
            row, first_seat = spot
            for seat in range(first_seat, first_seat + size):
                self.chart[row - 1][seat - 1] = "X"
            self.seated[name] = spot
            self.highlighted = {(row, seat) for seat in range(first_seat, first_seat + size)}
            self.status_var.set(f"Booked {name} in row {row}, seats {first_seat}–{first_seat + size - 1}.")
        self._refresh_seats()
        self._refresh_waitlist()
        if spot is None:
            messagebox.showinfo("Added to waitlist", result_message, parent=self)
        else:
            self._start_pulse()
            messagebox.showinfo(
                "Booking confirmed",
                f"{name} is booked!\n\nRow {row}, seats {first_seat}–{first_seat + size - 1}.\n\n"
                "The highlighted seats on the theater map show the reservation.",
                parent=self,
            )

    def _cancel_group(self) -> None:
        name = self.name_var.get().strip()
        if not name:
            messagebox.showwarning("Name needed", "Enter the name of the group to cancel.")
            return
        if name in self.seated:
            row, first_seat = self.seated.pop(name)
            for seat in range(first_seat, first_seat + self.group_sizes[name]):
                self.chart[row - 1][seat - 1] = "O"
            seated_from_waitlist = self._seat_waitlisted_groups()
            self.status_var.set(f"Cancelled {name}'s booking and checked the waitlist.")
            message = f"Cancelled {name}'s booking.\n\nRow {row}, seats {first_seat}–{first_seat + self.group_sizes[name] - 1} are open again."
            if seated_from_waitlist:
                message += "\n\nMoved from the waitlist into the theater: " + ", ".join(seated_from_waitlist) + "."
            messagebox.showinfo("Booking cancelled", message, parent=self)
        elif name in self.waitlist:
            self.waitlist.remove(name)
            self.status_var.set(f"Removed {name} from the waitlist.")
            messagebox.showinfo("Removed from waitlist", f"{name} is no longer on the waitlist.", parent=self)
        else:
            messagebox.showinfo("Not found", f"No booking or waitlist entry found for {name}.")
            return
        self._refresh_seats()
        self._refresh_waitlist()

    def _seat_waitlisted_groups(self) -> list[str]:
        remaining = []
        newly_seated = []
        for name in self.waitlist:
            size = self.group_sizes[name]
            spot = best_spot(self._chart_strings(), size)
            if spot is None:
                remaining.append(name)
                continue
            row, first_seat = spot
            for seat in range(first_seat, first_seat + size):
                self.chart[row - 1][seat - 1] = "X"
            self.seated[name] = spot
            newly_seated.append(name)
        self.waitlist = remaining
        return newly_seated

    def _show_plan(self) -> None:
        request = self._read_request()
        if request is None:
            return
        name, size = request
        plan = []
        for _time, chart in SHOWS:
            spot = best_spot(chart, size)
            if spot is None:
                messagebox.showinfo("No complete plan", f"{name} cannot fit in every showing as a group of {size}.")
                return
            plan.append(spot)
        moves = sum(plan[index] != plan[index - 1] for index in range(1, len(plan)))
        details = "\n".join(f"{time}: row {spot[0]}, seat {spot[1]}" for (time, _), spot in zip(SHOWS, plan))
        messagebox.showinfo("Marathon plan", f"{name}'s suggested plan\n\n{details}\n\nMoves: {moves}")

    def _seat_clicked(self, row: int, seat: int) -> None:
        if self.chart[row - 1][seat - 1] == "O":
            self.status_var.set(f"Row {row}, seat {seat} is open. Use FIND BEST SEATS for a group recommendation.")
        else:
            self.status_var.set(f"Row {row}, seat {seat} is already taken.")

    def _refresh_waitlist(self) -> None:
        self.waitlist_var.set("Waitlist: " + (", ".join(self.waitlist) if self.waitlist else "empty"))

    def _start_pulse(self) -> None:
        if self.pulse_job:
            self.after_cancel(self.pulse_job)
        self.pulse_on = False
        self._pulse()

    def _pulse(self) -> None:
        if not self.highlighted:
            return
        self.pulse_on = not self.pulse_on
        for location in self.highlighted:
            self.seat_buttons[location].configure(bg=BRIGHT_GOLD if self.pulse_on else SELECTED,
                                                  fg=BG if self.pulse_on else BRIGHT_GOLD)
        self.pulse_job = self.after(450, self._pulse)

    def _animate_marquee(self) -> None:
        text = self.marquee.cget("text")
        self.marquee.configure(text=text[1:] + text[0])
        self.after(180, self._animate_marquee)

    def _reset(self) -> None:
        if not messagebox.askyesno("Reset night", "Clear all bookings and restore the original theater?"):
            return
        self.chart = [list(row) for row in CHART]
        self.seated.clear()
        self.group_sizes.clear()
        self.waitlist.clear()
        self.highlighted.clear()
        self._refresh_seats()
        self._refresh_waitlist()
        self.status_var.set("The theater is ready for a new night.")


if __name__ == "__main__":
    MovieMarathonGUI().mainloop()
