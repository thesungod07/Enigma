REFLECTOR_PRESETS = {
    "UKW-A": "EJMZALYXVBWFCRQUONTSPIKHGD",
    "UKW-B": "YRUHQSLDPXNGOKMIEBFZCWVJAT",
    "UKW-C": "FVPJIAOYEDRZXWGCTKUQSBNMHL",
}


class Reflector:
    def __init__(self, input_str=None, preset=None):
        """
        Provide exactly one of:
          preset    : "UKW-A", "UKW-B", or "UKW-C"
          input_str : 13 space-separated pairs e.g. "aj bk cl dm en fo gp hq ir st uw vx yz"

        The reflector must be a perfect involution:
          — Every letter maps to a different letter.
          — If A→M then M→A (symmetric).
          — All 26 letters covered (13 pairs, no remainder).
        """
        self.board = list(range(26))
        self.name  = None

        if preset is not None and input_str is not None:
            raise ValueError("Provide either a preset or custom pairs, not both.")
        if preset is not None:
            self._load_preset(preset)
        elif input_str is not None:
            self._parse(input_str)
        else:
            raise ValueError("Provide either a preset name or 13 letter pairs.")

    # ------------------------------------------------------------------
    # Internal builders
    # ------------------------------------------------------------------

    def _load_preset(self, name):
        name = name.strip().upper()
        if name not in REFLECTOR_PRESETS:
            raise ValueError(
                f"Unknown preset '{name}'. "
                f"Available: {', '.join(REFLECTOR_PRESETS.keys())}."
            )
        wiring     = REFLECTOR_PRESETS[name].lower()
        self.board = [ord(c) - 97 for c in wiring]
        self.name  = name

    def _parse(self, input_str):
        if not input_str.strip():
            raise ValueError("Reflector requires exactly 13 pairs, got none.")

        pairs = input_str.strip().split()

        if len(pairs) != 13:
            diff = 13 - len(pairs)
            raise ValueError(
                f"Reflector requires exactly 13 pairs, got {len(pairs)}. "
                f"{'Need ' + str(diff) + ' more.' if diff > 0 else 'Too many pairs.'}"
            )

        seen = set()

        for pair in pairs:
            pair = pair.lower()

            if len(pair) != 2:
                raise ValueError(f"Each pair must be 2 letters, got: '{pair}'")
            if not pair.isalpha():
                raise ValueError(f"Pairs must be letters only, got: '{pair}'")
            if pair[0] == pair[1]:
                raise ValueError(f"A letter can't reflect to itself: '{pair}'")

            a, b = pair[0], pair[1]

            if a in seen:
                raise ValueError(f"Letter '{a}' appears more than once.")
            if b in seen:
                raise ValueError(f"Letter '{b}' appears more than once.")

            seen.add(a)
            seen.add(b)

            idx_a = ord(a) - 97
            idx_b = ord(b) - 97

            self.board[idx_a] = idx_b
            self.board[idx_b] = idx_a

        self.name = "Custom"

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    def swap(self, signal):
        """
        Reflect a signal.
        Input  : int 0–25
        Output : int 0–25
        """
        return self.board[signal]

    def is_valid(self):
        """Verify the board is a proper involution (self-check)."""
        for i in range(26):
            if self.board[self.board[i]] != i:
                return False
            if self.board[i] == i:
                return False
        return True

    def __repr__(self):
        return f"Reflector({self.name or 'Unknown'})"