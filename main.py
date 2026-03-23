import os
from plugboard import Plugboard
from reflector import Reflector, REFLECTOR_PRESETS
from rotors   import from_preset, Rotor, encrypt_message

# ──────────────────────────────────────────────────────────────────────────────
# ASCII Art
# ──────────────────────────────────────────────────────────────────────────────

TITLE = r"""
  ███████╗███╗   ██╗██╗ ██████╗ ███╗   ███╗ █████╗
  ██╔════╝████╗  ██║██║██╔════╝ ████╗ ████║██╔══██╗
  █████╗  ██╔██╗ ██║██║██║  ███╗██╔████╔██║███████║
  ██╔══╝  ██║╚██╗██║██║██║   ██║██║╚██╔╝██║██╔══██║
  ███████╗██║ ╚████║██║╚██████╔╝██║ ╚═╝ ██║██║  ██║
  ╚══════╝╚═╝  ╚═══╝╚═╝ ╚═════╝ ╚═╝     ╚═╝╚═╝  ╚═╝
             W E H R M A C H T   S I M U L A T O R
"""

MACHINE_ART = """
  ╔══════════════════════════════════════════════════════════╗
  ║                                                          ║
  ║   REFLECTOR        LEFT       MIDDLE      RIGHT          ║
  ║  ┌──────────┐    ┌──────┐   ┌──────┐   ┌──────┐        ║
  ║  │  {refl:<8}│◄──►│ {l_n:<4} │◄──►│ {m_n:<4} │◄──►│ {r_n:<4} │        ║
  ║  │          │    │ {l_p:<4} │   │ {m_p:<4} │   │ {r_p:<4} │        ║
  ║  └──────────┘    └──────┘   └──────┘   └──────┘        ║
  ║                                                          ║
  ║  ┌──────────────────────────────────────────────────┐   ║
  ║  │  PLUGBOARD :  {plug:<36}│   ║
  ║  └──────────────────────────────────────────────────┘   ║
  ╚══════════════════════════════════════════════════════════╝
"""

# ──────────────────────────────────────────────────────────────────────────────
# Default settings state
# ──────────────────────────────────────────────────────────────────────────────

settings = {
    # Each rotor: (preset_name, start_position, ring_setting)
    "rotors": [("III", "A", 1), ("II", "A", 1), ("I", "A", 1)],

    # Reflector: either use a preset name or supply custom pairs string
    "reflector_type":   "preset",   # "preset" or "custom"
    "reflector_preset": "UKW-B",
    "reflector_custom": "",

    # Plugboard: space-separated pairs string
    "plugboard_str": "",
}

ROTOR_PRESETS_AVAILABLE = ["I", "II", "III", "IV", "V"]

# ──────────────────────────────────────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────────────────────────────────────

def clear():
    os.system('cls' if os.name == 'nt' else 'clear')


def print_title():
    print(TITLE)


def build_components():
    """Build Plugboard, Reflector, and three Rotor objects from current settings."""
    plugboard = Plugboard(settings["plugboard_str"])

    if settings["reflector_type"] == "preset":
        reflector = Reflector(preset=settings["reflector_preset"])
    else:
        reflector = Reflector(input_str=settings["reflector_custom"])

    l_name, l_pos, l_ring = settings["rotors"][0]
    m_name, m_pos, m_ring = settings["rotors"][1]
    r_name, r_pos, r_ring = settings["rotors"][2]

    left   = from_preset(l_name, position=l_pos, ring=l_ring)
    middle = from_preset(m_name, position=m_pos, ring=m_ring)
    right  = from_preset(r_name, position=r_pos, ring=r_ring)

    return plugboard, reflector, left, middle, right


def print_machine(plugboard=None):
    """Print the ASCII machine diagram with current settings filled in."""
    l_name, l_pos, l_ring = settings["rotors"][0]
    m_name, m_pos, m_ring = settings["rotors"][1]
    r_name, r_pos, r_ring = settings["rotors"][2]

    refl = (settings["reflector_preset"]
            if settings["reflector_type"] == "preset"
            else "Custom")

    plug_str = (plugboard.display_pairs()
                if plugboard
                else Plugboard(settings["plugboard_str"]).display_pairs())

    print(MACHINE_ART.format(
        refl=refl,
        l_n=l_name, l_p=l_pos,
        m_n=m_name, m_p=m_pos,
        r_n=r_name, r_p=r_pos,
        plug=plug_str,
    ))


def divider(char="─", width=62):
    print(f"  {''.join([char] * width)}")


def prompt(msg, default=None):
    """Get input from user, returning default if empty."""
    suffix = f" [{default}]" if default is not None else ""
    val = input(f"  {msg}{suffix}: ").strip()
    return val if val else default


def pause():
    input("\n  Press Enter to continue...")

# ──────────────────────────────────────────────────────────────────────────────
# Settings menus
# ──────────────────────────────────────────────────────────────────────────────

def configure_plugboard():
    clear()
    print_title()
    divider()
    print("  CONFIGURE PLUGBOARD")
    divider()
    print(f"\n  Current pairs : {Plugboard(settings['plugboard_str']).display_pairs()}")
    print("\n  Enter space-separated pairs  e.g.  ab cd ef gh")
    print("  Leave blank to clear all pairs.\n")

    while True:
        raw = input("  Pairs: ").strip()
        try:
            pb = Plugboard(raw)
            settings["plugboard_str"] = raw
            print(f"\n  Plugboard set  →  {pb.display_pairs()}")
            pause()
            return
        except ValueError as e:
            print(f"\n  Error: {e}\n  Try again.\n")


def configure_reflector():
    clear()
    print_title()
    divider()
    print("  CONFIGURE REFLECTOR")
    divider()
    print(f"\n  Current : {settings['reflector_preset'] if settings['reflector_type'] == 'preset' else 'Custom'}\n")
    print("  Options:")
    print("    1. UKW-A (historical)")
    print("    2. UKW-B (historical, default)")
    print("    3. UKW-C (historical)")
    print("    4. Custom (enter 13 pairs manually)\n")

    choice = prompt("Choice", "2")

    preset_map = {"1": "UKW-A", "2": "UKW-B", "3": "UKW-C"}

    if choice in preset_map:
        settings["reflector_type"]   = "preset"
        settings["reflector_preset"] = preset_map[choice]
        print(f"\n  Reflector set to {preset_map[choice]}")
        pause()
        return

    if choice == "4":
        print("\n  Enter all 13 pairs  e.g.  aj bk cl dm en fo gp hq ir st uw vx yz")
        print("  Every letter A–Z must appear exactly once.\n")
        while True:
            raw = input("  Pairs: ").strip()
            try:
                ref = Reflector(input_str=raw)
                settings["reflector_type"]   = "custom"
                settings["reflector_custom"] = raw
                print(f"\n  Custom reflector set and validated.")
                pause()
                return
            except ValueError as e:
                print(f"\n  Error: {e}\n  Try again.\n")

    print("\n  Invalid choice. Reflector unchanged.")
    pause()


def configure_single_rotor(slot_index):
    slot_name = ["Left", "Middle", "Right"][slot_index]
    name, pos, ring = settings["rotors"][slot_index]

    clear()
    print_title()
    divider()
    print(f"  CONFIGURE {slot_name.upper()} ROTOR")
    divider()
    print(f"\n  Available presets: {', '.join(ROTOR_PRESETS_AVAILABLE)}\n")

    while True:
        new_name = prompt("Rotor preset", name).upper()
        if new_name in ROTOR_PRESETS_AVAILABLE:
            break
        print(f"  Unknown preset '{new_name}'. Choose from {ROTOR_PRESETS_AVAILABLE}.")

    while True:
        new_pos = prompt("Start position (A–Z)", pos).upper()
        if len(new_pos) == 1 and new_pos.isalpha():
            break
        print("  Must be a single letter A–Z.")

    while True:
        raw_ring = prompt("Ring setting (1–26)", str(ring))
        try:
            new_ring = int(raw_ring)
            if 1 <= new_ring <= 26:
                break
            print("  Must be between 1 and 26.")
        except ValueError:
            print("  Must be an integer.")

    settings["rotors"][slot_index] = (new_name, new_pos, new_ring)
    print(f"\n  {slot_name} rotor set  →  {new_name}  pos={new_pos}  ring={new_ring}")
    pause()


def configure_rotors():
    while True:
        clear()
        print_title()
        divider()
        print("  CONFIGURE ROTORS")
        divider()

        for i, (slot, (name, pos, ring)) in enumerate(
            zip(["Left", "Middle", "Right"], settings["rotors"])
        ):
            print(f"  {i+1}. {slot:<8} →  Rotor {name}   pos={pos}   ring={ring}")

        print("\n  4. Back\n")
        choice = prompt("Choice", "4")

        if choice in ("1", "2", "3"):
            configure_single_rotor(int(choice) - 1)
        elif choice == "4":
            return
        else:
            print("  Invalid choice.")
            pause()


def configure_settings():
    while True:
        clear()
        print_title()
        print_machine()
        divider()
        print("  SETTINGS")
        divider()
        print("  1. Configure plugboard")
        print("  2. Configure reflector")
        print("  3. Configure rotors")
        print("  4. Back to main menu\n")

        choice = prompt("Choice", "4")

        if choice == "1":
            configure_plugboard()
        elif choice == "2":
            configure_reflector()
        elif choice == "3":
            configure_rotors()
        elif choice == "4":
            return
        else:
            print("  Invalid choice.")
            pause()

# ──────────────────────────────────────────────────────────────────────────────
# Encrypt / Decrypt
# ──────────────────────────────────────────────────────────────────────────────

def run_cipher():
    clear()
    print_title()
    print_machine()
    divider()
    print("  ENCRYPT / DECRYPT")
    divider()
    print("\n  Since Enigma is reciprocal, the same operation encrypts and decrypts.")
    print("  Use identical settings and start positions for both ends.\n")

    message = input("  Enter message: ").strip()
    if not message:
        print("\n  No message entered.")
        pause()
        return

    try:
        plugboard, reflector, left, middle, right = build_components()
    except ValueError as e:
        print(f"\n  Configuration error: {e}")
        pause()
        return

    try:
        result = encrypt_message(
            message,
            left, middle, right,
            reflector.board,
            plugboard.board,
        )
    except Exception as e:
        print(f"\n  Encryption error: {e}")
        pause()
        return

    # Group output into blocks of 5 for readability
    grouped = " ".join(result[i:i+5] for i in range(0, len(result), 5))

    divider()
    print(f"\n  Input   :  {message.upper()}")
    print(f"  Output  :  {grouped}")
    divider()

    # Show rotor positions after encryption
    l_name, _, _ = settings["rotors"][0]
    m_name, _, _ = settings["rotors"][1]
    r_name, _, _ = settings["rotors"][2]
    print(f"\n  Rotor positions after encryption:")
    print(f"    Left({l_name})={left.get_position()}   "
          f"Middle({m_name})={middle.get_position()}   "
          f"Right({r_name})={right.get_position()}")
    print("\n  (Rotors reset to start position for the next operation)\n")

    pause()

# ──────────────────────────────────────────────────────────────────────────────
# View settings
# ──────────────────────────────────────────────────────────────────────────────

def view_settings():
    clear()
    print_title()
    print_machine()
    divider()
    print("  CURRENT SETTINGS")
    divider()

    for slot, (name, pos, ring) in zip(["Left  ", "Middle", "Right "], settings["rotors"]):
        print(f"  Rotor {slot}  →  preset={name:<4}  start={pos}  ring={ring}")

    refl = (settings["reflector_preset"]
            if settings["reflector_type"] == "preset"
            else "Custom")
    print(f"\n  Reflector       →  {refl}")

    pb = Plugboard(settings["plugboard_str"])
    print(f"  Plugboard       →  {pb.display_pairs()}")

    divider()
    pause()

# ──────────────────────────────────────────────────────────────────────────────
# Main menu
# ──────────────────────────────────────────────────────────────────────────────

def main():
    while True:
        clear()
        print_title()
        print_machine()
        divider()
        print("  MAIN MENU")
        divider()
        print("  1. Encrypt / Decrypt a message")
        print("  2. Configure settings")
        print("  3. View current settings")
        print("  4. Exit\n")

        choice = prompt("Choice", "1")

        if choice == "1":
            run_cipher()
        elif choice == "2":
            configure_settings()
        elif choice == "3":
            view_settings()
        elif choice == "4":
            clear()
            print(TITLE)
            print("  Goodbye.\n")
            break
        else:
            print("\n  Invalid choice.")
            pause()


if __name__ == "__main__":
    main()