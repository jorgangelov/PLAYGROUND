"""Grafische Benutzeroberfläche (Tkinter) für den Taschenrechner."""

from __future__ import annotations

try:
    import tkinter as tk
except ImportError:  # pragma: no cover - headless environments without Tk
    tk = None  # type: ignore[assignment]
from calculator import calculate
from sound_effects import SoundPlayer


def _format_number(value: float) -> str:
    """Formatiert ganze Zahlen ohne '.0', ansonsten kompakt."""
    if value.is_integer():
        return str(int(value))
    return f"{value:.10g}"


class CalculatorEngine:
    """Zustandslogik für die Taschenrechner-GUI (ohne Tkinter-Abhängigkeit testbar)."""

    def __init__(self) -> None:
        self.display: str = "0"
        self._first_operand: float | None = None
        self._operator: str | None = None
        self._reset_next: bool = False
        self._has_error: bool = False

    def press_digit(self, digit: str) -> str:
        if self._has_error:
            self.clear()
        if self._reset_next or self.display == "0":
            self.display = digit
            self._reset_next = False
        else:
            self.display += digit
        return self.display

    def press_decimal(self) -> str:
        if self._has_error:
            self.clear()
        if self._reset_next:
            self.display = "0."
            self._reset_next = False
        elif "." not in self.display:
            self.display += "."
        return self.display

    def press_operator(self, op: str) -> str:
        if self._has_error:
            self.clear()
        if self._operator is not None and not self._reset_next:
            self.press_equals()
            if self._has_error:
                return self.display
        self._first_operand = float(self.display)
        self._operator = op
        self._reset_next = True
        return self.display

    def press_equals(self) -> str:
        if self._has_error or self._operator is None or self._first_operand is None:
            return self.display
        try:
            second = float(self.display)
            result = calculate(self._first_operand, self._operator, second)
            self.display = _format_number(result)
            self._first_operand = None
            self._operator = None
            self._reset_next = True
        except ValueError:
            self.display = "Fehler"
            self._first_operand = None
            self._operator = None
            self._reset_next = True
            self._has_error = True
        return self.display

    def press_backspace(self) -> str:
        if self._has_error or self._reset_next:
            return self.clear()
        self.display = self.display[:-1] if len(self.display) > 1 else "0"
        return self.display

    def clear(self) -> str:
        self.display = "0"
        self._first_operand = None
        self._operator = None
        self._reset_next = False
        self._has_error = False
        return self.display


class CalculatorApp:
    """Tkinter-Fenster für den Taschenrechner."""

    def __init__(
        self,
        root: tk.Tk,
        sound_player: SoundPlayer | None = None,
    ) -> None:
        self.root = root
        self.root.title("Taschenrechner")
        self.root.resizable(False, False)
        self.root.configure(bg="#1e1e2e")

        self.engine = CalculatorEngine()
        self.sound_player = sound_player if sound_player is not None else SoundPlayer()
        self.display_var = tk.StringVar(value=self.engine.display)

        display_label = tk.Label(
            root,
            textvariable=self.display_var,
            font=("Segoe UI", 28, "bold"),
            bg="#181825",
            fg="#cdd6f4",
            anchor="e",
            padx=16,
            pady=18,
            width=12,
        )
        display_label.grid(row=0, column=0, columnspan=4, padx=10, pady=(12, 8), sticky="nsew")

        buttons = [
            ("C", 1, 0, "#f38ba8", "#1e1e2e", self._on_clear),
            ("⌫", 1, 1, "#45475a", "#cdd6f4", self._on_backspace),
            ("/", 1, 2, "#89b4fa", "#1e1e2e", lambda: self._on_op("/")),
            ("*", 1, 3, "#89b4fa", "#1e1e2e", lambda: self._on_op("*")),
            ("7", 2, 0, "#313244", "#cdd6f4", lambda: self._on_digit("7")),
            ("8", 2, 1, "#313244", "#cdd6f4", lambda: self._on_digit("8")),
            ("9", 2, 2, "#313244", "#cdd6f4", lambda: self._on_digit("9")),
            ("-", 2, 3, "#89b4fa", "#1e1e2e", lambda: self._on_op("-")),
            ("4", 3, 0, "#313244", "#cdd6f4", lambda: self._on_digit("4")),
            ("5", 3, 1, "#313244", "#cdd6f4", lambda: self._on_digit("5")),
            ("6", 3, 2, "#313244", "#cdd6f4", lambda: self._on_digit("6")),
            ("+", 3, 3, "#89b4fa", "#1e1e2e", lambda: self._on_op("+")),
            ("1", 4, 0, "#313244", "#cdd6f4", lambda: self._on_digit("1")),
            ("2", 4, 1, "#313244", "#cdd6f4", lambda: self._on_digit("2")),
            ("3", 4, 2, "#313244", "#cdd6f4", lambda: self._on_digit("3")),
            ("=", 4, 3, "#a6e3a1", "#1e1e2e", self._on_equals),
            ("0", 5, 0, "#313244", "#cdd6f4", lambda: self._on_digit("0")),
            (".", 5, 2, "#313244", "#cdd6f4", self._on_decimal),
        ]

        for text, row, col, bg, fg, cmd in buttons:
            colspan = 2 if text == "0" else 1
            rowspan = 2 if text == "=" else 1
            btn = tk.Button(
                root,
                text=text,
                font=("Segoe UI", 16, "bold"),
                bg=bg,
                fg=fg,
                activebackground="#585b70",
                activeforeground="#ffffff",
                bd=0,
                padx=12,
                pady=12,
                command=cmd,
            )
            btn.grid(
                row=row,
                column=col,
                columnspan=colspan,
                rowspan=rowspan,
                padx=4,
                pady=4,
                sticky="nsew",
            )

        for i in range(4):
            root.grid_columnconfigure(i, weight=1, minsize=68)
        for i in range(1, 6):
            root.grid_rowconfigure(i, weight=1, minsize=56)

        root.bind("<Key>", self._on_key)

    def _on_digit(self, d: str) -> None:
        self.sound_player.play_key(d)
        self.display_var.set(self.engine.press_digit(d))

    def _on_decimal(self) -> None:
        self.sound_player.play_key(".")
        self.display_var.set(self.engine.press_decimal())

    def _on_op(self, op: str) -> None:
        self.sound_player.play_key(op)
        self.display_var.set(self.engine.press_operator(op))

    def _on_equals(self) -> None:
        self.sound_player.play_key("=")
        self.display_var.set(self.engine.press_equals())

    def _on_clear(self) -> None:
        self.sound_player.play_key("C")
        self.display_var.set(self.engine.clear())

    def _on_backspace(self) -> None:
        self.sound_player.play_key("⌫")
        self.display_var.set(self.engine.press_backspace())

    def _on_key(self, event: tk.Event) -> None:
        char = event.char
        if char in "0123456789":
            self._on_digit(char)
        elif char in {".", ","}:
            self._on_decimal()
        elif char in {"+", "-", "*", "/"}:
            self._on_op(char)
        elif event.keysym in {"Return", "KP_Enter"} or char == "=":
            self._on_equals()
        elif event.keysym == "BackSpace":
            self._on_backspace()
        elif event.keysym in {"Escape", "c", "C"}:
            self._on_clear()


def launch_gui() -> None:
    """Startet das Taschenrechner-Fenster."""
    root = tk.Tk()
    CalculatorApp(root)
    root.mainloop()


if __name__ == "__main__":
    launch_gui()
