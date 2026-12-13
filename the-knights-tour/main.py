"""Antarmuka desktop untuk menjalankan serta menelusuri rute kuda."""

import tkinter as tk
from tkinter import ttk

from algorithm import BOARD_SIZE, SQUARE_COUNT, Tour, find_knights_tour, square_name


BACKGROUND = "#111c19"
SURFACE = "#1a2a24"
CONTROL = "#283d34"
BORDER = "#41594e"
TEXT = "#f5f4e8"
MUTED = "#becdc3"
AMBER = "#f5cf80"
LIGHT_SQUARE = "#dedfc4"
DARK_SQUARE = "#91a88e"
ROUTE = "#224039"
SQUARE_NAMES = tuple(square_name(square) for square in range(SQUARE_COUNT))
SPEEDS = {"Lambat": 480, "Normal": 220, "Cepat": 80}


class KnightsTourApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.tour: Tour | None = None
        self.step = 1
        self.cursor_square = SQUARE_NAMES.index("a1")
        self.timer: str | None = None
        self.start = tk.StringVar(value="a1")
        self.mode = tk.StringVar(value="open")
        self.speed = tk.StringVar(value="Normal")
        self.show_numbers = tk.BooleanVar(value=True)
        self.slider_position = tk.DoubleVar(value=1)
        self.progress = tk.StringVar()
        self.summary = tk.StringVar()
        self.mode_hint = tk.StringVar()

        root.title("The Knight’s Tour | Praktikum Teori Graf")
        root.geometry("1080x790")
        root.configure(bg=BACKGROUND)
        self.configure_style()
        self.build_layout()
        self.solve()
        root.update_idletasks()
        root.minsize(860, max(690, root.winfo_reqheight()))

    def configure_style(self) -> None:
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure(".", font=("Segoe UI", 10), foreground=TEXT, background=SURFACE,
                        bordercolor=BORDER, focuscolor=AMBER)
        style.configure("TButton", padding=(10, 7), background=CONTROL)
        style.map("TButton", background=[("active", BORDER)], foreground=[("disabled", "#83918a")])
        style.configure("Play.TButton", background=AMBER, foreground=BACKGROUND,
                        focuscolor=BACKGROUND)
        style.map("Play.TButton", background=[("active", "#ffe0a4")])
        style.configure("TCombobox", padding=4, arrowcolor=TEXT)
        style.map("TCombobox", fieldbackground=[("readonly", CONTROL)],
                  selectbackground=[("readonly", CONTROL)], selectforeground=[("readonly", TEXT)])
        style.configure("TCheckbutton", indicatorcolor=CONTROL, padding=(0, 4))
        style.configure("TRadiobutton", indicatorcolor=CONTROL, padding=(0, 4))
        for name in ("TCheckbutton", "TRadiobutton"):
            style.map(name, indicatorcolor=[("selected", AMBER)], background=[("active", CONTROL)])
        style.configure("TScale", troughcolor=CONTROL, background=AMBER)
        style.configure("TScrollbar", troughcolor=CONTROL, background=BORDER, arrowcolor=TEXT)
        self.root.option_add("*TCombobox*Listbox.background", CONTROL)
        self.root.option_add("*TCombobox*Listbox.foreground", TEXT)

    def build_layout(self) -> None:
        header = tk.Frame(self.root, bg=BACKGROUND, padx=24, pady=13)
        header.pack(fill="x")
        tk.Label(header, text="TEORI GRAF  /  PRAKTIKUM", bg=BACKGROUND, fg=AMBER,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w")
        tk.Label(header, text="The Knight’s Tour", bg=BACKGROUND, fg=TEXT,
                 font=("Georgia", 28, "bold")).pack(anchor="w")
        tk.Label(header, text="Kunjungi 64 petak dengan gerakan kuda, satu kali per petak.",
                 bg=BACKGROUND, fg=MUTED, font=("Segoe UI", 10)).pack(anchor="w", pady=(2, 0))

        content = tk.Frame(self.root, bg=BACKGROUND, padx=18, pady=8)
        content.pack(fill="both", expand=True, pady=(0, 10))
        content.grid_columnconfigure(0, weight=1)
        content.grid_rowconfigure(0, weight=1)

        board_panel = tk.Frame(content, bg=SURFACE, highlightbackground=BORDER,
                               highlightthickness=1, padx=12, pady=9)
        board_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        self.board = tk.Canvas(board_panel, width=1, height=1, bg=SURFACE,
                               highlightthickness=0, takefocus=True, cursor="hand2")
        self.board.pack(fill="both", expand=True)
        self.board.bind("<Configure>", self.draw_board)
        self.board.bind("<Button-1>", self.select_board_square)
        self.board.bind("<FocusIn>", self.draw_board)
        self.board.bind("<FocusOut>", self.draw_board)
        self.board.bind("<KeyPress>", self.use_board_keys)
        tk.Label(board_panel, text="Klik petak awal atau gunakan tombol panah lalu Enter.",
                 bg=SURFACE, fg=MUTED, font=("Segoe UI", 10)).pack(pady=(4, 2))

        controls = tk.Frame(content, bg=SURFACE, highlightbackground=BORDER,
                            highlightthickness=1, padx=14, pady=12)
        controls.grid(row=0, column=1, sticky="nsew")
        self.build_controls(controls)

    def build_controls(self, panel: tk.Frame) -> None:
        tk.Label(panel, text="Pengaturan tur", bg=SURFACE, fg=TEXT,
                 font=("Segoe UI", 15, "bold")).pack(anchor="w")
        settings = tk.Frame(panel, bg=SURFACE)
        settings.pack(fill="x", pady=(6, 2))
        tk.Label(settings, text="Petak awal", bg=SURFACE, fg=MUTED,
                 font=("Segoe UI", 10)).pack(side="left")
        start_picker = ttk.Combobox(settings, values=SQUARE_NAMES, textvariable=self.start,
                                    width=6, state="readonly")
        start_picker.pack(side="right")
        start_picker.bind("<<ComboboxSelected>>", self.solve)

        modes = tk.Frame(panel, bg=SURFACE)
        modes.pack(fill="x")
        for option in ("open", "closed"):
            ttk.Radiobutton(modes, text=f"{option.title()} tour", value=option,
                            variable=self.mode, command=self.solve).pack(side="left", padx=(0, 12))
        tk.Label(panel, textvariable=self.mode_hint, bg=SURFACE, fg=MUTED, wraplength=298,
                 justify="left", font=("Segoe UI", 9)).pack(fill="x", pady=(2, 6))
        ttk.Checkbutton(panel, text="Tampilkan nomor kunjungan", variable=self.show_numbers,
                        command=self.draw_board).pack(anchor="w")

        ttk.Separator(panel).pack(fill="x", pady=8)
        tk.Label(panel, textvariable=self.progress, bg=SURFACE, fg=AMBER,
                 font=("Segoe UI", 15, "bold")).pack(anchor="w")
        self.slider = ttk.Scale(panel, from_=1, to=SQUARE_COUNT, variable=self.slider_position,
                                command=self.scrub, length=296)
        self.slider.pack(fill="x", pady=(4, 7))
        playback = tk.Frame(panel, bg=SURFACE)
        playback.pack(fill="x")
        self.previous_button = ttk.Button(playback, text="Sebelumnya", command=lambda: self.move(-1))
        self.previous_button.pack(side="left")
        self.play_button = ttk.Button(playback, text="Putar", style="Play.TButton",
                                      command=self.toggle_playback, width=6)
        self.play_button.pack(side="left", expand=True, fill="x", padx=5)
        self.next_button = ttk.Button(playback, text="Berikutnya", command=lambda: self.move(1))
        self.next_button.pack(side="right")

        speed_picker = tk.Frame(panel, bg=SURFACE)
        speed_picker.pack(fill="x", pady=(8, 0))
        tk.Label(speed_picker, text="Kecepatan", bg=SURFACE, fg=MUTED,
                 font=("Segoe UI", 10)).pack(side="left")
        ttk.Combobox(speed_picker, values=tuple(SPEEDS), textvariable=self.speed,
                     width=8, state="readonly").pack(side="right")

        ttk.Separator(panel).pack(fill="x", pady=8)
        tk.Label(panel, text="Urutan petak", bg=SURFACE, fg=TEXT,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w")
        tk.Label(panel, textvariable=self.summary, bg=SURFACE, fg=MUTED, wraplength=298,
                 justify="left", font=("Segoe UI", 9)).pack(anchor="w", pady=(3, 6))

        route_box = tk.Frame(panel, bg=SURFACE)
        route_box.pack(fill="both", expand=True)
        self.route_text = tk.Text(route_box, width=30, height=3, wrap="word", bg=BACKGROUND, fg=TEXT,
                                  selectbackground=BORDER, state="disabled", padx=7, pady=6,
                                  relief="flat", highlightthickness=1, highlightbackground=BORDER,
                                  highlightcolor=AMBER, font=("Consolas", 10))
        scrollbar = ttk.Scrollbar(route_box, command=self.route_text.yview)
        self.route_text.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.route_text.pack(side="left", fill="both", expand=True)

    def solve(self, _event: tk.Event | None = None) -> None:
        self.stop_playback()
        start_square = SQUARE_NAMES.index(self.start.get())
        self.cursor_square = start_square
        mode = self.mode.get()
        self.tour = find_knights_tour(start_square, mode)
        if mode == "closed":
            self.mode_hint.set("Garis putus-putus menandai lompatan kembali ke petak awal.")
        else:
            self.mode_hint.set("Petak awal dan akhir tidak terhubung oleh satu lompatan kuda.")

        self.route_text.configure(state="normal")
        self.route_text.delete("1.0", "end")
        if self.tour:
            path = self.tour.path
            self.summary.set(
                f"{square_name(path[0])} → {square_name(path[-1])}  ·  "
                f"{self.tour.explored} keadaan diperiksa"
            )
            self.route_text.insert("1.0", " → ".join(map(square_name, path)))
            self.slider.state(["!disabled"])
            self.play_button.state(["!disabled"])
            self.set_step(len(path))
        else:
            self.summary.set("Rute tidak ditemukan.")
            self.progress.set("0 dari 64 petak")
            for control in (self.slider, self.play_button, self.previous_button, self.next_button):
                control.state(["disabled"])
            self.draw_board()
        self.route_text.configure(state="disabled")

    def set_step(self, step: int, sync_slider: bool = True) -> None:
        if self.tour is None:
            return
        count = len(self.tour.path)
        self.step = max(1, min(count, step))
        if sync_slider:
            self.slider_position.set(self.step)
        square = square_name(self.tour.path[self.step - 1])
        self.progress.set(f"{self.step} / {count}  ·  {square}")
        self.previous_button.state(["disabled" if self.step == 1 else "!disabled"])
        self.next_button.state(["disabled" if self.step == count else "!disabled"])
        self.draw_board()

    def scrub(self, value: str) -> None:
        self.stop_playback()
        self.set_step(round(float(value)), sync_slider=False)

    def move(self, delta: int) -> None:
        self.stop_playback()
        self.set_step(self.step + delta)

    def toggle_playback(self) -> None:
        if self.timer is not None:
            self.stop_playback()
            return
        if self.step == SQUARE_COUNT:
            self.set_step(1)
        self.play_button.configure(text="Jeda")
        self.timer = self.root.after(SPEEDS[self.speed.get()], self.advance)

    def advance(self) -> None:
        self.timer = None
        self.set_step(self.step + 1)
        if self.step < SQUARE_COUNT:
            self.timer = self.root.after(SPEEDS[self.speed.get()], self.advance)
        else:
            self.play_button.configure(text="Putar")

    def stop_playback(self) -> None:
        if self.timer is not None:
            self.root.after_cancel(self.timer)
            self.timer = None
        self.play_button.configure(text="Putar")

    def board_area(self) -> tuple[float, float, float]:
        width, height = self.board.winfo_width(), self.board.winfo_height()
        size = min(width - 32, height - 32)
        return (width - size) / 2, (height - size) / 2 - 4, size / BOARD_SIZE

    def select_board_square(self, event: tk.Event) -> None:
        left, top, cell = self.board_area()
        column, row = int((event.x - left) // cell), int((event.y - top) // cell)
        if 0 <= column < BOARD_SIZE and 0 <= row < BOARD_SIZE:
            self.board.focus_set()
            self.start.set(square_name(row * BOARD_SIZE + column))
            self.solve()

    def use_board_keys(self, event: tk.Event) -> str | None:
        directions = {"Up": (-1, 0), "Down": (1, 0), "Left": (0, -1), "Right": (0, 1)}
        if event.keysym in directions:
            row, column = divmod(self.cursor_square, BOARD_SIZE)
            dr, dc = directions[event.keysym]
            if 0 <= row + dr < BOARD_SIZE and 0 <= column + dc < BOARD_SIZE:
                self.cursor_square = (row + dr) * BOARD_SIZE + column + dc
                self.draw_board()
            return "break"
        if event.keysym in ("Return", "space"):
            self.start.set(square_name(self.cursor_square))
            self.solve()
            return "break"
        return None

    def draw_board(self, _event: tk.Event | None = None) -> None:
        board = self.board
        board.delete("all")
        left, top, cell = self.board_area()
        if cell < 8:
            return

        def center(square: int) -> tuple[float, float]:
            row, column = divmod(square, BOARD_SIZE)
            return left + (column + 0.5) * cell, top + (row + 0.5) * cell

        for row in range(BOARD_SIZE):
            for column in range(BOARD_SIZE):
                x, y = left + column * cell, top + row * cell
                color = LIGHT_SQUARE if (row + column) % 2 == 0 else DARK_SQUARE
                board.create_rectangle(x, y, x + cell, y + cell, fill=color, width=0)
            board.create_text(left - 10, top + (row + 0.5) * cell, text=str(BOARD_SIZE - row),
                              fill=MUTED, font=("Consolas", 10))
        for column, letter in enumerate("abcdefgh"):
            board.create_text(left + (column + 0.5) * cell, top + BOARD_SIZE * cell + 11,
                              text=letter, fill=MUTED, font=("Consolas", 10))

        if self.tour:
            points = [center(square) for square in self.tour.path[:self.step]]
            self.draw_path(points, cell)
        if board.focus_get() == board:
            x, y = center(self.cursor_square)
            inset = cell / 2 - 3
            board.create_rectangle(x - inset, y - inset, x + inset, y + inset,
                                   outline=BACKGROUND, width=2, dash=(4, 3))

    def draw_path(self, points: list[tuple[float, float]], cell: float) -> None:
        board = self.board
        if len(points) > 1:
            board.create_line(*points, fill="#f7f6dc", width=4, joinstyle="round")
            board.create_line(*points, fill=ROUTE, width=2, joinstyle="round")
        if self.mode.get() == "closed" and self.step == SQUARE_COUNT:
            board.create_line(points[-1], points[0], fill=BACKGROUND, width=5, dash=(7, 4))
            board.create_line(points[-1], points[0], fill=AMBER, width=3, dash=(7, 4))

        show_numbers = self.show_numbers.get()
        for number, (x, y) in enumerate(points, start=1):
            is_endpoint = number in (1, self.step)
            radius = min(13, cell * 0.24) if show_numbers or is_endpoint else 2.5
            background = AMBER if number == self.step else ROUTE
            foreground = BACKGROUND if number == self.step else TEXT
            board.create_oval(x - radius, y - radius, x + radius, y + radius, fill=background,
                              outline=BACKGROUND if is_endpoint else "", width=2 if is_endpoint else 0)
            if show_numbers:
                board.create_text(x, y, text=str(number), fill=foreground,
                                  font=("Consolas", max(8, min(10, int(cell / 5))), "bold"))


if __name__ == "__main__":
    window = tk.Tk()
    KnightsTourApp(window)
    window.mainloop()
