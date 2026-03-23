from collections import deque


ROTOR_PRESETS = {
    "I":   {"wiring": "EKMFLGDQVZNTOWYHXUSPAIBRCJ", "notch": "Q"},
    "II":  {"wiring": "AJDKSIRUXBLHWTMCQGZNPYFVOE", "notch": "E"},
    "III": {"wiring": "BDFHJLCPRTXVZNYEIWGAKMUSQO", "notch": "V"},
    "IV":  {"wiring": "ESOVPZJAYQUIRHXLNFTGKDCMWB", "notch": "J"},
    "V":   {"wiring": "VZBRGITYUPSDNHLXAWMJQOFECK", "notch": "Z"},
}


class Rotor:
    def __init__(self, wiring_str, notch_char, position='a', ring=1):
        """
        wiring_str : 26-character string defining the rotor's internal wiring.
                     e.g. "EKMFLGDQVZNTOWYHXUSPAIBRCJ"
        notch_char : single letter at which this rotor triggers the next rotor to step.
                     e.g. "Q" for Rotor I
        position   : starting letter shown in the window. e.g. "A"
        ring       : ring setting (Ringstellung), 1–26. shifts internal wiring
                     relative to the outer alphabet ring.
        """
        wiring_str  = wiring_str.strip().lower()
        notch_char  = notch_char.strip().lower()
        position    = position.strip().lower()

        if len(wiring_str) != 26:
            raise ValueError(f"Wiring string must be exactly 26 characters, got {len(wiring_str)}.")
        if not wiring_str.isalpha():
            raise ValueError("Wiring string must contain only letters.")
        if len(set(wiring_str)) != 26:
            raise ValueError("Wiring string must contain each letter exactly once.")
        if len(notch_char) != 1 or not notch_char.isalpha():
            raise ValueError(f"Notch must be a single letter, got: '{notch_char}'.")
        if len(position) != 1 or not position.isalpha():
            raise ValueError(f"Position must be a single letter, got: '{position}'.")
        if not isinstance(ring, int) or not (1 <= ring <= 26):
            raise ValueError(f"Ring setting must be an integer between 1 and 26, got: {ring}.")

        # Build the rotor face as a deque of integers (0–25)
        wiring          = [ord(c) - 97 for c in wiring_str]
        self.rotor      = deque(wiring)

        # Apply ring setting — shifts internal wiring before position is set
        self.rotor.rotate(-(ring - 1))

        # Apply starting position
        self.start_pos  = ord(position) - 97
        self.rotor.rotate(-self.start_pos)

        # Store notch as an integer index on the outer ring
        self.notch      = ord(notch_char) - 97
        self.position   = self.start_pos

    def step(self):
        """Advance the rotor by one position (one mechanical click)."""
        self.rotor.rotate(-1)
        self.position = (self.position + 1) % 26

    def at_notch(self):
        """Returns True if the rotor is currently sitting at its notch position."""
        return self.position == self.notch

    def forward_pass(self, signal):
        """
        Signal travelling right → left (toward the reflector).
        Input  : integer 0–25
        Output : integer 0–25
        """
        return self.rotor[signal]

    def backward_pass(self, signal):
        """
        Signal travelling left → right (returning from the reflector).
        Input  : integer 0–25
        Output : integer 0–25
        """
        return self.rotor.index(signal)

    def reset(self):
        """Reset rotor back to its starting position."""
        self.rotor.rotate(-(self.start_pos - self.position))
        self.position = self.start_pos

    def get_position(self):
        """Returns the current position as a letter (e.g. 'A')."""
        return chr(self.position + 97).upper()

    def __repr__(self):
        return f"Rotor(position={self.get_position()}, notch={chr(self.notch + 97).upper()})"


def from_preset(name, position='a', ring=1):
    """
    Build a Rotor from a historical Wehrmacht/Luftwaffe preset.
    Available presets: I, II, III, IV, V

    Usage:
        rotor = from_preset("I", position='A', ring=1)
    """
    name = name.strip().upper()
    if name not in ROTOR_PRESETS:
        raise ValueError(f"Unknown preset '{name}'. Available: {list(ROTOR_PRESETS.keys())}.")
    preset = ROTOR_PRESETS[name]
    return Rotor(preset["wiring"], preset["notch"], position=position, ring=ring)


def step_rotors(left, middle, right):
    """
    Advance all three rotors following Enigma's mechanical stepping rules:
      — Right rotor steps every keypress.
      — Middle rotor steps when right is at its notch.
      — Left rotor steps when middle is at its notch.
      — Double-step: if middle is already at its notch, it steps again along
        with the left, before the right rotor's normal step.
    """
    if middle.at_notch():
        left.step()
        middle.step()
    elif right.at_notch():
        middle.step()
    right.step()


def encrypt_signal(signal, left, middle, right, reflector_board, plugboard_board):
    """
    Encrypt a single character signal through the full Enigma signal chain.

    Order of operations:
        1. Step rotors
        2. Plugboard (inbound)
        3. Right → Middle → Left rotors (forward)
        4. Reflector
        5. Left → Middle → Right rotors (backward)
        6. Plugboard (outbound)

    Parameters:
        signal          : integer 0–25 representing the input letter
        left            : Rotor instance in the left  slot
        middle          : Rotor instance in the middle slot
        right           : Rotor instance in the right slot
        reflector_board : list of 26 integers (from reflector_pairing())
        plugboard_board : list of 26 integers (from plugboard_pairing())

    Returns:
        Integer 0–25 representing the encrypted output letter.
    """
    step_rotors(left, middle, right)

    # Plugboard inbound
    signal = plugboard_board[signal]

    # Forward pass: right → middle → left
    signal = right.forward_pass(signal)
    signal = middle.forward_pass(signal)
    signal = left.forward_pass(signal)

    # Reflector
    signal = reflector_board[signal]

    # Backward pass: left → middle → right
    signal = left.backward_pass(signal)
    signal = middle.backward_pass(signal)
    signal = right.backward_pass(signal)

    # Plugboard outbound
    signal = plugboard_board[signal]

    return signal


def encrypt_message(message, left, middle, right, reflector_board, plugboard_board):
    """
    Encrypt or decrypt a full message string.
    Since Enigma is reciprocal, this function handles both.

    Non-alpha characters are skipped and passed through unchanged.

    Parameters:
        message         : plaintext or ciphertext string
        left            : Rotor instance in the left  slot
        middle          : Rotor instance in the middle slot
        right           : Rotor instance in the right slot
        reflector_board : list of 26 integers (from reflector_pairing())
        plugboard_board : list of 26 integers (from plugboard_pairing())

    Returns:
        Encrypted / decrypted string (uppercase).
    """
    output = []

    for char in message:
        if not char.isalpha():
            output.append(char)
            continue

        signal  = ord(char.lower()) - 97
        result  = encrypt_signal(signal, left, middle, right, reflector_board, plugboard_board)
        output.append(chr(result + 97).upper())

    return ''.join(output)