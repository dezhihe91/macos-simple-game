import curses
import random
import time

WIDTH = 60
HEIGHT = 20
PLAYER_CHAR = "A"
COIN_CHAR = "*"
BOMB_CHAR = "X"
TICK = 0.06

COIN_RATE = 0.20  # chance per tick
BOMB_RATE = 0.10  # chance per tick


def clamp(value, lo, hi):
    return max(lo, min(hi, value))


def game(stdscr):
    curses.curs_set(0)
    stdscr.nodelay(True)
    stdscr.timeout(0)

    player_x = WIDTH // 2
    score = 0
    lives = 3

    items = []  # list of dicts: {"x": int, "y": int, "kind": "coin"|"bomb"}

    last_time = time.time()

    while True:
        now = time.time()
        if now - last_time < TICK:
            time.sleep(0.005)
            continue
        last_time = now

        # Input
        key = stdscr.getch()
        if key in (ord("q"), ord("Q")):
            break
        if key in (curses.KEY_LEFT, ord("a"), ord("A")):
            player_x -= 1
        if key in (curses.KEY_RIGHT, ord("d"), ord("D")):
            player_x += 1

        player_x = clamp(player_x, 1, WIDTH - 2)

        # Spawn items
        if random.random() < COIN_RATE:
            items.append({"x": random.randint(1, WIDTH - 2), "y": 1, "kind": "coin"})
        if random.random() < BOMB_RATE:
            items.append({"x": random.randint(1, WIDTH - 2), "y": 1, "kind": "bomb"})

        # Move items
        new_items = []
        for item in items:
            item["y"] += 1
            if item["y"] >= HEIGHT - 1:
                continue
            # Collision
            if item["y"] == HEIGHT - 2 and item["x"] == player_x:
                if item["kind"] == "coin":
                    score += 1
                else:
                    lives -= 1
                    if lives <= 0:
                        stdscr.clear()
                        stdscr.addstr(HEIGHT // 2, (WIDTH - 17) // 2, "GAME OVER - Q")
                        stdscr.refresh()
                        while True:
                            k = stdscr.getch()
                            if k in (ord("q"), ord("Q")):
                                return
                            time.sleep(0.05)
                continue
            new_items.append(item)
        items = new_items

        # Draw
        stdscr.clear()
        stdscr.border()
        stdscr.addstr(0, 2, f" Score: {score}  Lives: {lives}  (Q to quit) ")

        for item in items:
            ch = COIN_CHAR if item["kind"] == "coin" else BOMB_CHAR
            stdscr.addch(item["y"], item["x"], ch)

        stdscr.addch(HEIGHT - 2, player_x, PLAYER_CHAR)
        stdscr.refresh()


def main():
    curses.wrapper(game)


if __name__ == "__main__":
    main()
