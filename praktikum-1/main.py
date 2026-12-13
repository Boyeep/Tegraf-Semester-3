"""Antarmuka desktop Praktikum 1."""

import tkinter as tk
from tkinter import ttk

from algorithm import INPUT_LIMIT, LISResult, longest_increasing_subsequence, parse_sequence


BACKGROUND = "#edf2fa"
SURFACE = "#ffffff"
INK = "#162442"
MUTED = "#516382"
BLUE = "#234fc9"
PALE_BLUE = "#e9efff"
BORDER = "#d4deef"
ERROR = "#9d2535"

EXAMPLES = {
    "Campuran": "8, 2, 6, 3, 5, 7, 4, 9, 1, 10",
    "Negatif dan duplikat": "4, -3, -3, 0, 2, 2, -1, 5",
    "Urutan menurun": "12, 9, 7, 4, 1",
}


def axis_label(value: int) -> str:
    digits = str(abs(value))
    if len(digits) <= 7:
        return str(value)
    sign = "−" if value < 0 else ""
    return f"{sign}{digits[0]}.{digits[1:3]}e{len(digits) - 1}"


class LISApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.values: list[int] = []
        self.result: LISResult | None = None
        self.result_text = tk.StringVar()
        self.length_text = tk.StringVar(value="-")
        self.input_status = tk.StringVar()
        self.total = tk.StringVar()

        root.title("Praktikum 1 | Subsekuens Naik Terpanjang")
        root.geometry("1080x760")
        root.configure(bg=BACKGROUND)

        self.configure_style()
        self.build_layout()
        root.bind("<Control-Return>", self.solve_shortcut)
        self.load_example()
        root.update_idletasks()
        root.minsize(820, max(660, root.winfo_reqheight()))

    def configure_style(self) -> None:
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure(".", font=("Segoe UI", 10), foreground=INK)
        style.configure("TButton", padding=(12, 8), background=PALE_BLUE, focuscolor=BLUE)
        style.map("TButton", background=[("active", BORDER)])
        style.configure("Primary.TButton", foreground=SURFACE, background=BLUE, focuscolor=SURFACE)
        style.map("Primary.TButton", background=[("active", "#173c9e")])
        style.configure("TCombobox", padding=5)
        style.configure("Treeview", rowheight=26, fieldbackground=SURFACE, bordercolor=BORDER)
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"), background=PALE_BLUE)
        style.map("Treeview", background=[("selected", BLUE)], foreground=[("selected", SURFACE)])

    def build_layout(self) -> None:
        header = tk.Frame(self.root, bg=INK, padx=26, pady=11)
        header.pack(fill="x")
        tk.Label(header, text="TEORI GRAF  /  PRAKTIKUM 1", bg=INK, fg="#a8bef4",
                 font=("Segoe UI", 9, "bold")).pack(anchor="w")
        tk.Label(header, text="Subsekuens Naik Terpanjang", bg=INK, fg=SURFACE,
                 font=("Segoe UI", 25, "bold")).pack(anchor="w")
        tk.Label(header, text="Pilih bilangan yang terus naik sambil mempertahankan urutan awal.",
                 bg=INK, fg="#d8e3ff", font=("Segoe UI", 10)).pack(anchor="w")

        content = tk.Frame(self.root, bg=BACKGROUND, padx=18, pady=12)
        content.pack(fill="both", expand=True)
        content.grid_columnconfigure(0, minsize=300)
        content.grid_columnconfigure(1, weight=1)
        content.grid_rowconfigure(0, weight=1)

        form = tk.Frame(content, bg=SURFACE, padx=16, pady=14, highlightthickness=1,
                        highlightbackground=BORDER)
        form.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        self.build_form(form)

        analysis = tk.Frame(content, bg=SURFACE, padx=16, pady=14, highlightthickness=1,
                            highlightbackground=BORDER)
        analysis.grid(row=0, column=1, sticky="nsew")
        self.build_analysis(analysis)

    def build_form(self, form: tk.Frame) -> None:
        tk.Label(form, text="Deret bilangan", bg=SURFACE, fg=INK,
                 font=("Segoe UI", 15, "bold")).pack(anchor="w")
        tk.Label(form, text=f"Pisahkan dengan spasi, koma, atau titik koma. Maksimal {INPUT_LIMIT} bilangan.",
                 wraplength=250, justify="left", bg=SURFACE, fg=MUTED,
                 font=("Segoe UI", 10)).pack(anchor="w", pady=(3, 8))

        self.entry = tk.Text(form, width=25, height=3, wrap="word", undo=True,
                             bg="#f7f9fe", fg=INK, insertbackground=INK,
                             highlightthickness=1, highlightbackground=BORDER,
                             highlightcolor=BLUE, relief="flat", padx=8, pady=7,
                             font=("Consolas", 11))
        self.entry.pack(fill="x")
        tk.Label(form, textvariable=self.input_status, bg=SURFACE, fg=ERROR, wraplength=250,
                 justify="left", font=("Segoe UI", 9)).pack(anchor="w", pady=(3, 6))
        tk.Label(form, text="Contoh deret", bg=SURFACE, fg=INK,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.examples = ttk.Combobox(form, values=tuple(EXAMPLES), state="readonly")
        self.examples.current(0)
        self.examples.pack(fill="x", pady=(3, 10))
        self.examples.bind("<<ComboboxSelected>>", self.load_example)
        ttk.Button(form, text="Hitung LIS", style="Primary.TButton",
                   command=self.solve).pack(fill="x")

        ttk.Separator(form).pack(fill="x", pady=12)
        result_header = tk.Frame(form, bg=SURFACE)
        result_header.pack(fill="x")
        tk.Label(result_header, textvariable=self.length_text, bg=SURFACE, fg=BLUE,
                 font=("Segoe UI", 24, "bold")).pack(side="left")
        tk.Label(result_header, text="Panjang LIS", bg=SURFACE, fg=MUTED,
                 font=("Segoe UI", 10, "bold")).pack(side="left", padx=7)
        self.copy_button = ttk.Button(result_header, text="Salin hasil", command=self.copy_result)
        self.copy_button.pack(side="right")
        tk.Label(form, text="Subsekuens terpilih", bg=SURFACE, fg=INK,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(4, 3))
        self.result_entry = ttk.Entry(form, textvariable=self.result_text, state="readonly")
        self.result_entry.pack(fill="x", ipady=4)

    def build_analysis(self, panel: tk.Frame) -> None:
        chart_header = tk.Frame(panel, bg=SURFACE)
        chart_header.pack(fill="x")
        tk.Label(chart_header, text="Grafik nilai", bg=SURFACE, fg=INK,
                 font=("Segoe UI", 15, "bold")).pack(side="left")
        tk.Label(chart_header, textvariable=self.total, bg=SURFACE, fg=MUTED,
                 font=("Segoe UI", 10)).pack(side="right")
        tk.Label(panel, text="Titik terhubung membentuk LIS. Posisi dihitung mulai dari 1.",
                 bg=SURFACE, fg=MUTED, font=("Segoe UI", 10)).pack(anchor="w", pady=(2, 6))

        self.chart = tk.Canvas(panel, width=1, height=140, bg=SURFACE, highlightthickness=0)
        self.chart.pack(fill="both", expand=True, pady=(0, 8))
        self.chart.bind("<Configure>", self.draw_chart)

        tk.Label(panel, text="Jejak per posisi", bg=SURFACE, fg=INK,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(6, 4))
        table = tk.Frame(panel, bg=SURFACE)
        table.pack(fill="x")
        columns = (
            ("position", "Posisi", 55), ("value", "Nilai", 86), ("length", "Panjang di sini", 110),
            ("previous", "Posisi asal", 90), ("chosen", "Dalam LIS", 74),
        )
        self.table = ttk.Treeview(table, columns=[key for key, _, _ in columns],
                                  show="headings", height=5, selectmode="browse")
        for key, label, width in columns:
            self.table.heading(key, text=label)
            self.table.column(key, width=width, minwidth=width, anchor="center")
        self.table.tag_configure("lis", foreground=BLUE, background=PALE_BLUE)
        scrollbar = ttk.Scrollbar(table, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.table.pack(side="left", fill="x", expand=True)

    def load_example(self, _event: tk.Event | None = None) -> None:
        self.entry.delete("1.0", "end")
        self.entry.insert("1.0", EXAMPLES[self.examples.get()])
        self.solve()

    def solve_shortcut(self, _event: tk.Event) -> str:
        self.solve()
        return "break"

    def solve(self) -> None:
        raw = self.entry.get("1.0", "end")
        try:
            self.values = parse_sequence(raw)
        except ValueError as error:
            self.values = []
            self.result = None
            self.length_text.set("-")
            self.result_text.set("")
            self.total.set("")
            self.input_status.set(str(error))
            self.copy_button.configure(state="disabled")
            self.table.delete(*self.table.get_children())
            self.draw_chart()
            self.entry.focus_set()
            return

        self.result = longest_increasing_subsequence(self.values)
        self.length_text.set(str(len(self.result.indices)))
        self.result_text.set(", ".join(str(self.values[index]) for index in self.result.indices))
        self.total.set(f"{len(self.values)} bilangan")
        self.input_status.set("")
        self.copy_button.configure(text="Salin hasil", state="normal")
        self.fill_table(self.result)
        self.draw_chart()

    def fill_table(self, result: LISResult) -> None:
        self.table.delete(*self.table.get_children())
        chosen = set(result.indices)
        for index, value in enumerate(self.values):
            previous = result.predecessors[index]
            included = index in chosen
            self.table.insert("", "end", values=(
                index + 1, value, result.lengths[index],
                previous + 1 if previous is not None else "-", "Ya" if included else "-",
            ), tags=("lis",) if included else ())

    def copy_result(self) -> None:
        self.root.clipboard_clear()
        self.root.clipboard_append(self.result_text.get())
        self.copy_button.configure(text="Hasil tersalin")

    def draw_chart(self, _event: tk.Event | None = None) -> None:
        canvas = self.chart
        canvas.delete("all")
        width, height = canvas.winfo_width(), canvas.winfo_height()
        if width < 100 or height < 100:
            return
        if self.result is None:
            canvas.create_text(width / 2, height / 2, text="Grafik muncul setelah deret valid dihitung.",
                               fill=MUTED, font=("Segoe UI", 10))
            return

        left, top, right, bottom = 76, 14, width - 18, height - 46
        low, high = min(self.values), max(self.values)

        def x_at(index: int) -> float:
            return left + (right - left) * index / max(1, len(self.values) - 1)

        def y_at(value: int) -> float:
            if high == low:
                return (top + bottom) / 2
            return bottom - (bottom - top) * ((value - low) / (high - low))

        ticks = min(4, high - low)
        for tick in range(ticks + 1):
            value = low + (high - low) * tick // max(1, ticks)
            y = y_at(value)
            canvas.create_line(left, y, right, y, fill=BORDER)
            canvas.create_text(left - 8, y, text=axis_label(value), anchor="e",
                               fill=MUTED, font=("Consolas", 9))

        count = len(self.values)
        x_ticks = min(7, count)
        for tick in range(x_ticks):
            index = tick * (count - 1) // max(1, x_ticks - 1)
            canvas.create_text(x_at(index), bottom + 13, text=str(index + 1),
                               fill=MUTED, font=("Consolas", 9))
        canvas.create_text((left + right) / 2, bottom + 32, text="Posisi input",
                           fill=MUTED, font=("Segoe UI", 9))

        points = [(x_at(index), y_at(value)) for index, value in enumerate(self.values)]
        selected = [points[index] for index in self.result.indices]
        if len(selected) > 1:
            canvas.create_line(*selected, fill=BLUE, width=3)
        radius = 3.5 if count <= 100 else 2
        for x, y in points:
            canvas.create_oval(x - radius, y - radius, x + radius, y + radius,
                               fill="#64799d", outline="")
        for x, y in selected:
            canvas.create_oval(x - 5, y - 5, x + 5, y + 5, fill=BLUE, outline=SURFACE, width=1)


if __name__ == "__main__":
    window = tk.Tk()
    LISApp(window)
    window.mainloop()
