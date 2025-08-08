Minesweeper — Perplexity Edition (Pygame) 🎮🧩
A modern, polished Minesweeper built with Python and Pygame:

🌑 Perplexity-inspired dark theme

🧭 Responsive top bar (wraps on small windows)

🧠 Difficulty selector: Easy / Medium / Hard

✅ First-click safety

⏱️ Timer, 🚩 flags counter, 🔁 restart

✨ Hover/press feedback, clean visuals, win/loss banner

🚀 Quick Start
Check Python version

bash
python --version
Create and activate a virtual environment (recommended)

Windows:

bash
python -m venv .venv
.venv\Scripts\activate
macOS/Linux:

bash
python3 -m venv .venv
source .venv/bin/activate
Install dependency

bash
pip install pygame
Save the game file

Save the provided script as: minesweeper_px_responsive.py

Run the game

Windows:

bash
python minesweeper_px_responsive.py
macOS/Linux:

bash
python3 minesweeper_px_responsive.py
🕹️ How to Play
👆 Left-click: Reveal a cell

👉 Right-click: Place/remove a flag

📉 Difficulty: Click “Difficulty: …” → choose Easy / Medium / Hard

🔁 New Game / Play Again: Restart with the current difficulty

💡 First click is always safe (mines are placed after your first reveal)

🧩 UI Details
Top bar shows:

🚩 Flags remaining

⏱️ Elapsed time (seconds)

🎛️ Difficulty dropdown (auto-flips up/down based on space)

🔁 New Game / Play Again button

Board visuals:

🪨 Hidden cells: Slate tone

✨ Hovered cell: Slightly lighter

🌌 Revealed cells: Deep navy

🔢 Numbers: Distinct colors 1–8

🚩 Flags: Amber marker

💣 Mines: Red circle (revealed on loss)

Responsive layout:

The top controls wrap to a new row on narrow windows

Dropdown renders above the board and never gets hidden

⚙️ Configuration
Difficulty presets (edit at the top of the file):

python
DIFFICULTIES = {
    "Easy":   {"rows": 9,  "cols": 9,  "mines": 10},
    "Medium": {"rows": 16, "cols": 16, "mines": 40},
    "Hard":   {"rows": 16, "cols": 30, "mines": 99},
}
Layout sizing:

python
CELL = 42      # Cell size in pixels (reduce if the board is too big)
PADDING = 16   # Outer padding
Theme (Perplexity-inspired palette):

python
COLORS = {
    "bg": (11, 15, 25),
    "board": (17, 24, 39),
    "hidden": (31, 41, 55),
    "hidden_hover": (39, 51, 72),
    "revealed": (11, 18, 32),
    "border": (55, 65, 81),
    "accent": (99, 102, 241),
    "accent_hover": (129, 140, 248),
    "mine": (239, 68, 68),
    "flag": (245, 158, 11),
    "txt": (229, 231, 235),
    "muted": (156, 163, 175),
}
🧰 Troubleshooting
“ModuleNotFoundError: No module named ‘pygame’”

bash
pip install pygame
Make sure your virtual environment is activated.

Window too large for your screen

python
CELL = 36  # or 32
Reduce the cell size to fit more on screen.

Right-click not working on macOS trackpad
Enable secondary click in System Settings, or use Ctrl + click to simulate right-click.

Dropdown arrows look odd
Replace arrow characters with simple “v” and “^” in the code.

📁 Suggested Structure
text
/your-folder
  ├─ minesweeper_px_responsive.py
  └─ README.md
📢 License
Personal/educational use. Feel free to modify and share.

✨ Credits
Built with Python and Pygame.

Theme inspired by Perplexity’s design aesthetic.
