class Plugboard:
    def __init__(self, input_str=''):
        """
        input_str : space-separated letter pairs e.g. "ab cd ef"
                    Empty string = no swaps (all letters pass through unchanged).
        """
        # Default: each letter maps to its own index (0–25)
        self.board = list(range(26))
        self.pairs = []

        if input_str.strip():
            self._parse(input_str)

    def _parse(self, input_str):
        pairs = input_str.strip().split()
        seen  = set()

        for pair in pairs:
            pair = pair.lower()

            if len(pair) != 2:
                raise ValueError(f"Each pair must be 2 letters, got: '{pair}'")
            if not pair.isalpha():
                raise ValueError(f"Pairs must be letters only, got: '{pair}'")
            if pair[0] == pair[1]:
                raise ValueError(f"A letter can't be paired with itself: '{pair}'")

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

            self.pairs.append((a.upper(), b.upper()))

    def swap(self, signal):
        """
        Swap a signal through the plugboard.
        Input  : int 0–25
        Output : int 0–25
        """
        return self.board[signal]

    def display_pairs(self):
        """Returns a readable string of active pairs, e.g. 'AB  CD  EF'"""
        if not self.pairs:
            return "(none)"
        return "  ".join(f"{a}{b}" for a, b in self.pairs)

    def __repr__(self):
        return f"Plugboard({self.display_pairs()})"