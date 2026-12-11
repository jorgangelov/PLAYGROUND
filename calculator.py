"""Einfacher Taschenrechner für Grundrechenarten."""


def add(a: float, b: float) -> float:
    """Addiert zwei Zahlen."""
    return a + b


def subtract(a: float, b: float) -> float:
    """Subtrahiert b von a."""
    return a - b


def multiply(a: float, b: float) -> float:
    """Multipliziert zwei Zahlen."""
    return a * b


def divide(a: float, b: float) -> float:
    """Dividiert a durch b. Wirft ValueError bei Division durch 0."""
    if b == 0:
        raise ValueError("Division durch 0 ist nicht erlaubt.")
    return a / b


OPERATIONS = {
    "+": add,
    "-": subtract,
    "*": multiply,
    "/": divide,
}


def calculate(a: float, op: str, b: float) -> float:
    """Führt eine Berechnung anhand des Operator-Symbols aus."""
    if op not in OPERATIONS:
        raise ValueError(f"Unbekannter Operator: {op}")
    return OPERATIONS[op](a, b)


def main() -> None:
    """Interaktive CLI für den Taschenrechner."""
    print("Kleiner Taschenrechner (+, -, *, /) – 'q' zum Beenden")
    while True:
        raw = input("Eingabe (z. B. 4 + 5): ").strip()
        if raw.lower() in {"q", "quit", "exit"}:
            break
        parts = raw.split()
        if len(parts) != 3:
            print("Bitte im Format: <Zahl> <Operator> <Zahl> eingeben.")
            continue
        try:
            a, op, b = float(parts[0]), parts[1], float(parts[2])
            print(f"= {calculate(a, op, b)}")
        except ValueError as exc:
            print(f"Fehler: {exc}")


if __name__ == "__main__":
    main()
