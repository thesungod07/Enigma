# Enigma Machine Simulator

A terminal-based Python simulation of the Wehrmacht/Luftwaffe 3-rotor Enigma machine, featuring historically accurate rotor wiring, plugboard, configurable reflector presets, and a fully interactive CLI.

```
  ███████╗███╗   ██╗██╗ ██████╗ ███╗   ███╗ █████╗
  ██╔════╝████╗  ██║██║██╔════╝ ████╗ ████║██╔══██╗
  █████╗  ██╔██╗ ██║██║██║  ███╗██╔████╔██║███████║
  ██╔══╝  ██║╚██╗██║██║██║   ██║██║╚██╔╝██║██╔══██║
  ███████╗██║ ╚████║██║╚██████╔╝██║ ╚═╝ ██║██║  ██║
  ╚══════╝╚═╝  ╚═══╝╚═╝ ╚═════╝ ╚═╝     ╚═╝╚═╝  ╚═╝
```

---

## Table of Contents

- [How the Enigma Machine Works](#how-the-enigma-machine-works)
- [Project Structure](#project-structure)
- [Setup Instructions](#setup-instructions)
- [Running the Program](#running-the-program)
- [Using the CLI](#using-the-cli)
- [Settings Reference](#settings-reference)
- [Encryption and Decryption](#encryption-and-decryption)
- [Module API Reference](#module-api-reference)
- [Differences from the Historical Machine](#differences-from-the-historical-machine)

---

## How the Enigma Machine Works

The Enigma machine is a polyalphabetic substitution cipher. Every keypress sends an electrical signal through a series of components that each scramble it, producing a different output letter each time — even if the same input letter is pressed repeatedly.

### Signal Path

```
Keyboard
   │
   ▼
Plugboard (inbound swap)
   │
   ▼
Right Rotor  ──►  Middle Rotor  ──►  Left Rotor
   │
   ▼
Reflector  (bounces signal back)
   │
   ▼
Left Rotor  ──►  Middle Rotor  ──►  Right Rotor
   │
   ▼
Plugboard (outbound swap)
   │
   ▼
Lampboard (output letter lights up)
```

### The Plugboard (Steckerbrett)

Before and after the rotors, up to 10 letter pairs can be swapped. Cabling A↔M means pressing A sends M into the rotors, and a signal returning as A exits as M. Unpaired letters pass through unchanged.

### The Rotors

Each rotor is a disc with 26 internal wire connections that substitute one letter for another. Three rotors are stacked in series, so a signal passes through three independent substitutions on its way in and three more on its way back.

**Stepping mechanism:**
- The right rotor advances one position on every keypress.
- When the right rotor reaches its notch position, the middle rotor also advances on the next keypress.
- When the middle rotor reaches its notch, the left rotor advances.
- A quirk of the mechanical pawl system causes a **double-step**: when the middle rotor is already at its notch, it advances a second time on the following keypress along with the left rotor.

**Ring setting (Ringstellung):** Each rotor has an inner alphabet ring that can be offset by 1–26 positions relative to the outer wiring. This shifts the wiring without changing the start position visible in the window, effectively changing which substitutions occur at every position.

### The Reflector (Umkehrwalze)

After passing through all three rotors, the signal hits the reflector — a fixed set of 13 letter pairs that bounces it back. Crucially:
- The reflector is an involution: if A reflects to M, then M reflects to A.
- No letter ever reflects to itself.

This is what makes Enigma **reciprocal** — the same machine with the same settings encrypts and decrypts without any mode switch.

---

## Project Structure

```
enigma/
├── main.py          # Entry point — interactive CLI
├── plugboard.py     # Plugboard class
├── reflector.py     # Reflector class with historical presets
├── rotors.py        # Rotor class, stepping logic, encryption engine
└── README.md
```

### File Responsibilities

| File | Purpose |
|---|---|
| `main.py` | CLI menus, display, user input loop |
| `plugboard.py` | Parses and validates plugboard pairs, performs letter swaps |
| `reflector.py` | Loads preset or custom reflector wiring, validates involution |
| `rotors.py` | Rotor wiring, stepping, forward/backward signal passes, full message encryption |

---

## Setup Instructions

### Requirements

- Python 3.7 or higher
- No third-party packages required — only the standard library (`collections.deque`)

### Installation

1. Download or clone all four files into the same directory:

```
plugboard.py
reflector.py
rotors.py
main.py
```

2. Verify your Python version:

```bash
python3 --version
```

3. No virtual environment or `pip install` needed.

---

## Running the Program

```bash
python3 main.py
```

On Windows:

```bash
python main.py
```

The main menu will appear with the ASCII machine diagram showing current settings.

---

## Using the CLI

### Main Menu

```
  1. Encrypt / Decrypt a message
  2. Configure settings
  3. View current settings
  4. Exit
```

### Encrypt / Decrypt

Select option 1, then type your message at the prompt. Letters are the only valid characters — non-alpha characters pass through unchanged. Output is displayed in groups of 5 for readability, matching historical Enigma operator practice.

```
  Enter message: HELLO WORLD

  Input   :  HELLO WORLD
  Output  :  QHHHQ TFZLR
```

After encryption, the final rotor positions are shown, then all rotors are automatically reset to their starting positions for the next operation.

### Configure Settings

Navigate to **option 2** from the main menu to access:

**Plugboard** — enter space-separated pairs:
```
  Pairs: ab cd ef gh ij
```
Leave blank to clear all pairs. Up to 10 pairs maximum.

**Reflector** — choose a historical preset or enter 13 custom pairs:
```
  1. UKW-A (historical)
  2. UKW-B (historical, default)
  3. UKW-C (historical)
  4. Custom
```
Custom pairs must cover all 26 letters exactly once (13 pairs, no letter repeated, no letter paired with itself).

**Rotors** — configure each of the three rotor slots individually:
```
  Rotor preset    : I  (choose from I, II, III, IV, V)
  Start position  : A  (letter A–Z shown in the window)
  Ring setting    : 1  (offset 1–26, shifts internal wiring)
```

---

## Settings Reference

### Rotor Presets

| Rotor | Wiring | Notch |
|---|---|---|
| I | EKMFLGDQVZNTOWYHXUSPAIBRCJ | Q |
| II | AJDKSIRUXBLHWTMCQGZNPYFVOE | E |
| III | BDFHJLCPRTXVZNYEIWGAKMUSQO | V |
| IV | ESOVPZJAYQUIRHXLNFTGKDCMWB | J |
| V | VZBRGITYUPSDNHLXAWMJQOFECK | Z |

The notch is the position at which that rotor causes the rotor to its left to step.

### Reflector Presets

| Name | Description |
|---|---|
| UKW-A | Early Wehrmacht reflector |
| UKW-B | Most common — used in the majority of historical Enigma traffic |
| UKW-C | Later variant used in some naval and diplomatic machines |

### Default Settings

| Setting | Default |
|---|---|
| Left rotor | III, position A, ring 1 |
| Middle rotor | II, position A, ring 1 |
| Right rotor | I, position A, ring 1 |
| Reflector | UKW-B |
| Plugboard | Empty (no swaps) |

---

## Encryption and Decryption

Enigma is **reciprocal** — the same operation encrypts and decrypts.

To decrypt a message, configure the machine with **exactly the same settings** used to encrypt it (same rotor order, same start positions, same ring settings, same reflector, same plugboard), then feed in the ciphertext. You get the plaintext back.

```python
# Encrypt
cipher = encrypt_message("HELLO", left, middle, right, reflector.board, plugboard.board)
# → "QHHHQ"

# Reset rotors to start positions
left.reset(); middle.reset(); right.reset()

# Decrypt
plain = encrypt_message("QHHHQ", left, middle, right, reflector.board, plugboard.board)
# → "HELLO"
```

**Important:** The rotor start positions define where the keystream begins. If a sender encrypts a 50-letter message starting at position AAA, a receiver must also start at AAA — not wherever the rotors ended up after encrypting.

---

## Module API Reference

### `plugboard.py`

```python
from plugboard import Plugboard

pb = Plugboard("ab cd ef")   # parse pairs
pb = Plugboard()             # empty — no swaps

pb.swap(0)                   # int 0–25 → int 0–25
pb.display_pairs()           # → "AB  CD  EF"
```

### `reflector.py`

```python
from reflector import Reflector

ref = Reflector(preset="UKW-B")                      # historical preset
ref = Reflector(input_str="aj bk cl dm en fo gp hq ir st uw vx yz")  # custom

ref.swap(0)      # int 0–25 → int 0–25
ref.is_valid()   # True if board is a proper involution
```

### `rotors.py`

```python
from rotors import Rotor, from_preset, step_rotors, encrypt_signal, encrypt_message

# Build from preset
r = from_preset("I", position="A", ring=1)

# Build from custom wiring
r = Rotor("EKMFLGDQVZNTOWYHXUSPAIBRCJ", notch_char="Q", position="A", ring=1)

r.step()              # advance one position
r.at_notch()          # True if at notch position
r.forward_pass(sig)   # int → int, right-to-left pass
r.backward_pass(sig)  # int → int, left-to-right pass
r.reset()             # return to starting position
r.get_position()      # → "A"

# Step three rotors with double-step logic
step_rotors(left, middle, right)

# Encrypt one character (steps rotors first)
result = encrypt_signal(signal, left, middle, right, reflector.board, plugboard.board)

# Encrypt a full message
cipher = encrypt_message("HELLO WORLD", left, middle, right, reflector.board, plugboard.board)
```

---

## Differences from the Historical Machine

This simulator extends the historical Wehrmacht Enigma in two deliberate ways to increase security:

**Configurable reflector** — the original UKW was a fixed, never-changing component. Making it selectable (or fully custom) means two parties can agree on a non-standard reflector, removing a known constant that cryptanalysts historically exploited.

**Custom rotor wiring** — the `Rotor` class accepts any valid 26-letter wiring string, not just the five historical presets. This allows the creation of non-standard rotors unknown to an adversary.

Everything else — the stepping mechanism including the double-step anomaly, ring settings, plugboard logic, and the signal path — matches the historical machine exactly.
