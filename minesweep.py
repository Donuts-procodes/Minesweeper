import pygame
import random
import sys
import time

pygame.init()

COLORS = {
    "bg": (11, 15, 25),         # #0B0F19
    "board": (17, 24, 39),      # #111827
    "hidden": (31, 41, 55),     # #1F2937
    "hidden_hover": (39, 51, 72),
    "revealed": (11, 18, 32),   # #0B1220
    "border": (55, 65, 81),     # #374151
    "accent": (99, 102, 241),   # #6366F1
    "accent_hover": (129, 140, 248), # #818CF8
    "mine": (239, 68, 68),      # #EF4444
    "flag": (245, 158, 11),     # #F59E0B
    "txt": (229, 231, 235),     # #E5E7EB
    "muted": (156, 163, 175),   # #9CA3AF
    "shadow": (0, 0, 0),
    "dropdown_bg": (24, 31, 48),
    "dropdown_border": (62, 73, 94),
    "dropdown_hover": (36, 45, 67),
}

# Number colors
NUMBER_COLORS = {
    1: (129, 140, 248),
    2: (52, 211, 153),
    3: (248, 113, 113),
    4: (96, 165, 250),
    5: (251, 191, 36),
    6: (45, 212, 191),
    7: (244, 114, 182),
    8: (156, 163, 175),
}

# --------- Fonts ---------
try:
    FONT = pygame.font.SysFont("Inter, Segoe UI, Arial", 22)
    FONT_S = pygame.font.SysFont("Inter, Segoe UI, Arial", 18)
    FONT_L = pygame.font.SysFont("Inter, Segoe UI, Arial", 32, bold=True)
except:
    FONT = pygame.font.SysFont("Arial", 22)
    FONT_S = pygame.font.SysFont("Arial", 18)
    FONT_L = pygame.font.SysFont("Arial", 32, bold=True)

# --------- Difficulty presets ---------
DIFFICULTIES = {
    "Easy":   {"rows": 9,  "cols": 9,  "mines": 10},
    "Medium": {"rows": 16, "cols": 16, "mines": 40},
    "Hard":   {"rows": 16, "cols": 30, "mines": 99},
}

# UI layout constants
CELL = 42
PADDING = 16

# --------- Game helpers ---------
def in_bounds(r, c, rows, cols):
    return 0 <= r < rows and 0 <= c < cols

def neighbors(r, c, rows, cols):
    for dr in [-1, 0, 1]:
        for dc in [-1, 0, 1]:
            if dr == 0 and dc == 0:
                continue
            nr, nc = r + dr, c + dc
            if in_bounds(nr, nc, rows, cols):
                yield nr, nc

def place_mines(rows, cols, mines, safe_cell):
    mine_positions = set()
    sr, sc = safe_cell
    forbidden = {(sr, sc)}
    forbidden.update(neighbors(sr, sc, rows, cols))
    while len(mine_positions) < mines:
        r = random.randint(0, rows - 1)
        c = random.randint(0, cols - 1)
        if (r, c) in forbidden:
            continue
        mine_positions.add((r, c))
    return mine_positions

def build_board(rows, cols, mine_positions):
    board = [[0 for _ in range(cols)] for _ in range(rows)]
    for (r, c) in mine_positions:
        board[r][c] = -1
    for r in range(rows):
        for c in range(cols):
            if board[r][c] == -1:
                continue
            count = sum(1 for (nr, nc) in neighbors(r, c, rows, cols) if board[nr][nc] == -1)
            board[r][c] = count
    return board

def flood_reveal(board, revealed, r, c, rows, cols):
    stack = [(r, c)]
    while stack:
        rr, cc = stack.pop()
        if revealed[rr][cc]:
            continue
        revealed[rr][cc] = True
        if board[rr][cc] == 0:
            for nr, nc in neighbors(rr, cc, rows, cols):
                if not revealed[nr][nc]:
                    stack.append((nr, nc))

def check_win(board, revealed, rows, cols):
    for r in range(rows):
        for c in range(cols):
            if board[r][c] != -1 and not revealed[r][c]:
                return False
    return True

# --------- Responsive top bar (flex-like) ---------
def draw_top_bar(screen, width, flags_left, elapsed, game_over, won, difficulty, dropdown_open):
    padding = PADDING
    line_gap = 8
    row_h = 36
    left_x = padding
    top_y = padding

    # Title row
    title_surf = FONT_L.render("Minesweeper", True, COLORS["txt"])
    title_rect = title_surf.get_rect(topleft=(left_x, top_y))
    # Controls nominal height is row_h, plus padding at bottom
    top_bar_height = title_rect.height + line_gap + row_h + padding
    bg_rect = pygame.Rect(0, 0, width, top_bar_height)
    pygame.draw.rect(screen, COLORS["bg"], bg_rect)

    screen.blit(title_surf, title_rect)

    # Controls row (wrap if needed)
    controls_y = title_rect.bottom + line_gap

    flags_surf = FONT.render(f"Flags: {flags_left}", True, COLORS["txt"])
    time_surf = FONT.render(f"Time: {int(elapsed)}s", True, COLORS["txt"])

    btn_w, btn_h = 140, row_h
    dd_w, dd_h = 180, row_h

    gap = 14
    x = left_x
    y = controls_y
    max_x = width - PADDING

    # Flags
    flags_pos = (x, y + (row_h - flags_surf.get_height()) // 2)
    screen.blit(flags_surf, flags_pos)
    x += flags_surf.get_width() + gap

    # Restart button anchored to right, but can move down if wrapped
    btn_rect = pygame.Rect(max_x - btn_w, controls_y, btn_w, btn_h)

    # Time (wrap if needed)
    time_w = time_surf.get_width()
    if x + time_w > max_x - (dd_w + gap + btn_w):
        x = left_x
        y += row_h + line_gap
        btn_rect.y = y  # move button to this wrapped line
        # Top bar height grows if wrapped
        top_bar_height = (y - top_y) + row_h + padding
        bg_rect.height = top_bar_height
        pygame.draw.rect(screen, COLORS["bg"], bg_rect)  # redraw bg (safe as we re-blit below)
        screen.blit(title_surf, title_rect)
        # Repaint flags on new bg (simple approach)
        screen.blit(flags_surf, flags_pos)

    time_pos = (x, y + (row_h - time_surf.get_height()) // 2)
    screen.blit(time_surf, time_pos)
    x += time_w + gap

    # Dropdown before button; wrap if needed
    if x + dd_w + gap + btn_w > max_x:
        x = left_x
        y += row_h + line_gap
        btn_rect.y = y
        top_bar_height = (y - top_y) + row_h + padding
        bg_rect.height = top_bar_height
        pygame.draw.rect(screen, COLORS["bg"], bg_rect)
        screen.blit(title_surf, title_rect)
        # Repaint flags/time
        flags_pos = (left_x, controls_y + (row_h - flags_surf.get_height()) // 2)
        screen.blit(flags_surf, flags_pos)
        time_pos = (left_x, controls_y + row_h + line_gap + (row_h - time_surf.get_height()) // 2)
        screen.blit(time_surf, time_pos)
        y = controls_y + row_h + line_gap
        x = left_x

    dd_rect = pygame.Rect(x, y, dd_w, dd_h)
    x = dd_rect.right + gap

    # Dropdown (closed)
    mouse = pygame.mouse.get_pos()
    hover_dd = dd_rect.collidepoint(mouse)
    dd_color = COLORS["dropdown_hover"] if hover_dd else COLORS["dropdown_bg"]
    pygame.draw.rect(screen, dd_color, dd_rect, border_radius=8)
    pygame.draw.rect(screen, COLORS["dropdown_border"], dd_rect, width=1, border_radius=8)

    label_surf = FONT_S.render(f"Difficulty: {difficulty}", True, COLORS["txt"])
    screen.blit(label_surf, label_surf.get_rect(midleft=(dd_rect.left + 10, dd_rect.centery)))
    arrow = "▲" if dropdown_open else "▼"
    arrow_surf = FONT_S.render(arrow, True, COLORS["txt"])
    screen.blit(arrow_surf, arrow_surf.get_rect(midright=(dd_rect.right - 10, dd_rect.centery)))

    # Restart button
    hover_btn = btn_rect.collidepoint(mouse)
    col = COLORS["accent_hover"] if hover_btn else COLORS["accent"]
    pygame.draw.rect(screen, col, btn_rect, border_radius=8)
    btn_label = "Play Again" if game_over else "New Game"
    btn_lab_surf = FONT_S.render(btn_label, True, COLORS["bg"])
    screen.blit(btn_lab_surf, btn_lab_surf.get_rect(center=btn_rect.center))

    return dd_rect, btn_rect, top_bar_height

def cell_rect(r, c, rows, cols, top_h):
    x = PADDING + c * CELL
    y = PADDING + top_h + r * CELL
    return pygame.Rect(x, y, CELL, CELL)

def draw_board(screen, board, revealed, flags, rows, cols, top_h, highlight_cell=None, pressed=False, exploded=None):
    board_rect = pygame.Rect(PADDING, PADDING + top_h, cols * CELL, rows * CELL)
    pygame.draw.rect(screen, COLORS["board"], board_rect, border_radius=10)

    for r in range(rows):
        for c in range(cols):
            rect = cell_rect(r, c, rows, cols, top_h)
            is_hidden = not revealed[r][c]
            is_flag = flags[r][c]
            over = (highlight_cell == (r, c))

            if is_hidden:
                base = COLORS["hidden_hover"] if over and not pressed else COLORS["hidden"]
                pygame.draw.rect(screen, base, rect, border_radius=6)
                if is_flag:
                    flag_w, flag_h = int(CELL * 0.35), int(CELL * 0.35)
                    flag_rect = pygame.Rect(0, 0, flag_w, flag_h)
                    flag_rect.center = rect.center
                    pygame.draw.rect(screen, COLORS["flag"], flag_rect, border_radius=4)
                pygame.draw.rect(screen, COLORS["border"], rect, width=1, border_radius=6)
            else:
                pygame.draw.rect(screen, COLORS["revealed"], rect, border_radius=6)
                if board[r][c] == -1:
                    if exploded == (r, c):
                        pygame.draw.rect(screen, (60, 8, 8), rect, border_radius=6)
                    pygame.draw.circle(screen, COLORS["mine"], rect.center, CELL // 5)
                elif board[r][c] > 0:
                    num = board[r][c]
                    num_color = NUMBER_COLORS.get(num, COLORS["txt"])
                    text = FONT.render(str(num), True, num_color)
                    screen.blit(text, text.get_rect(center=rect.center))
                pygame.draw.rect(screen, COLORS["border"], rect, width=1, border_radius=6)

def draw_dropdown_list(screen, dd_rect, items, open_down=True):
    item_h = dd_rect.height
    dd_w = dd_rect.width
    x = dd_rect.x
    y = dd_rect.bottom if open_down else dd_rect.top - item_h * len(items)
    mouse = pygame.mouse.get_pos()
    item_rects = []
    for i, name in enumerate(items):
        rect = pygame.Rect(x, y + i * item_h, dd_w, item_h)
        hover = rect.collidepoint(mouse)
        pygame.draw.rect(screen, COLORS["dropdown_hover"] if hover else COLORS["dropdown_bg"], rect, border_radius=8)
        pygame.draw.rect(screen, COLORS["dropdown_border"], rect, width=1, border_radius=8)
        name_surf = FONT_S.render(name, True, COLORS["txt"])
        screen.blit(name_surf, name_surf.get_rect(midleft=(rect.left + 10, rect.centery)))
        item_rects.append((name, rect))
    return item_rects

def new_game_state(rows, cols, mines):
    return {
        "rows": rows,
        "cols": cols,
        "mines": mines,
        "revealed": [[False] * cols for _ in range(rows)],
        "flags": [[False] * cols for _ in range(rows)],
        "flags_left": mines,
        "board": [[0] * cols for _ in range(rows)],
        "mine_positions": set(),
        "first_click_done": False,
        "game_over": False,
        "won": False,
        "exploded": None,
        "game_started": False,
        "start_time": 0.0,
        "elapsed": 0.0,
    }

def compute_window_size(rows, cols, top_bar_height):
    width = cols * CELL + PADDING * 2
    height = rows * CELL + PADDING * 2 + top_bar_height
    return width, height

def main():
    current_diff = "Easy"
    rows = DIFFICULTIES[current_diff]["rows"]
    cols = DIFFICULTIES[current_diff]["cols"]
    mines = DIFFICULTIES[current_diff]["mines"]

    # initial estimate for top bar height; will adjust dynamically each frame
    temp_top_h = 70 + PADDING
    width, height = compute_window_size(rows, cols, temp_top_h)
    screen = pygame.display.set_mode((width, height), pygame.RESIZABLE)
    pygame.display.set_caption("Minesweeper")
    clock = pygame.time.Clock()

    state = new_game_state(rows, cols, mines)
    dropdown_open = False
    dropdown_items = []

    running = True
    while running:
        clock.tick(60)
        screen.fill(COLORS["bg"])
        mouse = pygame.mouse.get_pos()
        pressed = pygame.mouse.get_pressed()[0]

        if state["game_started"] and not state["game_over"]:
            state["elapsed"] = time.time() - state["start_time"]

        # Draw top bar first to get dynamic height
        dd_rect, btn_rect, top_h = draw_top_bar(
            screen, width, state["flags_left"], state["elapsed"],
            state["game_over"], state["won"], current_diff, dropdown_open
        )

        # Hover cell based on current top_h
        hover_cell = None
        for r in range(state["rows"]):
            for c in range(state["cols"]):
                if cell_rect(r, c, state["rows"], state["cols"], top_h).collidepoint(mouse):
                    hover_cell = (r, c)
                    break
            if hover_cell:
                break

        # Board
        draw_board(
            screen,
            state["board"],
            state["revealed"],
            state["flags"],
            state["rows"],
            state["cols"],
            top_h,
            highlight_cell=hover_cell,
            pressed=pressed,
            exploded=state["exploded"],
        )

        # Dropdown list on top (z-order), auto-flip
        dropdown_items = []
        if dropdown_open:
            items = list(DIFFICULTIES.keys())
            space_below = height - dd_rect.bottom
            item_h = dd_rect.height
            open_down = space_below >= item_h * len(items) + 8
            dropdown_items = draw_dropdown_list(screen, dd_rect, items, open_down=open_down)

        # End banner
        if state["game_over"]:
            msg = "You Win!" if state["won"] else "Game Over!"
            color = (34, 197, 94) if state["won"] else COLORS["mine"]
            banner = FONT_L.render(msg, True, color)
            shadow = FONT_L.render(msg, True, COLORS["shadow"])
            center = (width // 2, PADDING + top_h // 2)
            screen.blit(shadow, shadow.get_rect(center=(center[0] + 2, center[1] + 2)))
            screen.blit(banner, banner.get_rect(center=center))

        # Events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.VIDEORESIZE:
                width, height = event.w, event.h
                screen = pygame.display.set_mode((width, height), pygame.RESIZABLE)

            if event.type == pygame.MOUSEBUTTONDOWN:
                # Toggle dropdown
                if dd_rect.collidepoint(event.pos):
                    dropdown_open = not dropdown_open
                    continue

                # Dropdown selection
                if dropdown_open and dropdown_items:
                    selected = None
                    for name, item_rect in dropdown_items:
                        if item_rect.collidepoint(event.pos):
                            selected = name
                            break
                    dropdown_open = False
                    if selected and selected != current_diff:
                        current_diff = selected
                        rows = DIFFICULTIES[current_diff]["rows"]
                        cols = DIFFICULTIES[current_diff]["cols"]
                        mines = DIFFICULTIES[current_diff]["mines"]
                        state = new_game_state(rows, cols, mines)
                        width, height = compute_window_size(rows, cols, top_h)
                        screen = pygame.display.set_mode((width, height), pygame.RESIZABLE)
                    continue

                # Restart button
                if event.button == 1 and btn_rect.collidepoint(event.pos):
                    state = new_game_state(state["rows"], state["cols"], state["mines"])
                    continue

                # Ignore board if game over
                if state["game_over"]:
                    continue

                # Board interactions
                if hover_cell:
                    r, c = hover_cell
                    # Left click: reveal
                    if event.button == 1:
                        if not state["flags"][r][c] and not state["revealed"][r][c]:
                            if not state["first_click_done"]:
                                state["mine_positions"] = place_mines(state["rows"], state["cols"], state["mines"], (r, c))
                                state["board"] = build_board(state["rows"], state["cols"], state["mine_positions"])
                                state["start_time"] = time.time()
                                state["game_started"] = True
                                state["first_click_done"] = True

                            if state["board"][r][c] == -1:
                                state["revealed"][r][c] = True
                                state["exploded"] = (r, c)
                                for (mr, mc) in state["mine_positions"]:
                                    state["revealed"][mr][mc] = True
                                state["game_over"] = True
                                state["won"] = False
                            else:
                                flood_reveal(state["board"], state["revealed"], r, c, state["rows"], state["cols"])
                                if check_win(state["board"], state["revealed"], state["rows"], state["cols"]):
                                    state["game_over"] = True
                                    state["won"] = True
                                    for (mr, mc) in state["mine_positions"]:
                                        if not state["flags"][mr][mc]:
                                            state["flags"][mr][mc] = True
                                            state["flags_left"] = max(0, state["flags_left"] - 1)

                    # Right click: toggle flag
                    elif event.button == 3:
                        if not state["revealed"][r][c]:
                            if not state["flags"][r][c]:
                                if state["flags_left"] > 0:
                                    state["flags"][r][c] = True
                                    state["flags_left"] -= 1
                            else:
                                state["flags"][r][c] = False
                                state["flags_left"] += 1

        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
