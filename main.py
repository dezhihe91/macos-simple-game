import random
import tkinter as tk

WIDTH = 640
HEIGHT = 480
PLAYER_SIZE = 32
ITEM_SIZE = 20
PLAYER_SPEED = 8
TICK_MS = 16  # ~60 FPS

COIN_SPAWN_MS = 900
BOMB_SPAWN_MS = 1500

BG_TOP = "#0b1220"
BG_BOTTOM = "#18253a"
GROUND_COLOR = "#0c1017"
HUD_BG = "#1b2433"
HUD_BORDER = "#263248"
HUD_TEXT = "#e6edf3"
ACCENT = "#4bc6b9"
COIN_COLOR = "#f2cc8f"
COIN_HIGHLIGHT = "#fff1c1"
BOMB_COLOR = "#e63946"
BOMB_DARK = "#b02a37"
BOMB_HIGHLIGHT = "#f0777f"
STAR_COLOR = "#9fb3c8"

class Game:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Dodger")
        self.root.resizable(False, False)

        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="#10151a", highlightthickness=0)
        self.canvas.pack()

        self.score = 0
        self.lives = 3
        self.last_lives = self.lives
        self.running = True

        self.keys = set()
        self.item_seq = 0

        self.items = []  # list of dicts: {"tag": str, "kind": str, "vx": float, "vy": float}
        self.life_icons = []

        self.setup_scene()
        self.create_player()
        self.create_message()

        self.root.bind("<KeyPress>", self.on_key_press)
        self.root.bind("<KeyRelease>", self.on_key_release)

        self.root.after(COIN_SPAWN_MS, self.spawn_coin)
        self.root.after(BOMB_SPAWN_MS, self.spawn_bomb)
        self.root.after(TICK_MS, self.tick)

    def on_key_press(self, event: tk.Event) -> None:
        if event.keysym == "r":
            if not self.running:
                self.reset()
            return
        self.keys.add(event.keysym)

    def on_key_release(self, event: tk.Event) -> None:
        if event.keysym in self.keys:
            self.keys.remove(event.keysym)

    def reset(self) -> None:
        self.canvas.delete("all")

        self.score = 0
        self.lives = 3
        self.last_lives = self.lives
        self.running = True
        self.keys.clear()

        self.items = []
        self.life_icons = []

        self.setup_scene()
        self.create_player()
        self.create_message()

    def spawn_coin(self) -> None:
        if self.running:
            x = random.randint(10, WIDTH - ITEM_SIZE - 10)
            y = -ITEM_SIZE
            vx = random.choice([-1, 1]) * random.uniform(0.2, 0.8)
            vy = random.uniform(2.0, 3.5)
            tag = self.next_item_tag()
            self.canvas.create_oval(
                x, y, x + ITEM_SIZE, y + ITEM_SIZE,
                fill=COIN_COLOR, outline="", tags=(tag, "item")
            )
            self.canvas.create_oval(
                x + 4, y + 3, x + 9, y + 8,
                fill=COIN_HIGHLIGHT, outline="", tags=(tag, "item")
            )
            self.items.append({"tag": tag, "kind": "coin", "vx": vx, "vy": vy})
        self.root.after(COIN_SPAWN_MS, self.spawn_coin)

    def spawn_bomb(self) -> None:
        if self.running:
            x = random.randint(10, WIDTH - ITEM_SIZE - 10)
            y = -ITEM_SIZE
            vx = random.choice([-1, 1]) * random.uniform(0.3, 1.0)
            vy = random.uniform(2.5, 4.0)
            tag = self.next_item_tag()
            self.canvas.create_oval(
                x, y, x + ITEM_SIZE, y + ITEM_SIZE,
                fill=BOMB_COLOR, outline="", tags=(tag, "item")
            )
            self.canvas.create_oval(
                x + 5, y + 5, x + 11, y + 11,
                fill=BOMB_DARK, outline="", tags=(tag, "item")
            )
            self.canvas.create_line(
                x + 12, y + 3, x + 18, y - 2,
                fill=BOMB_HIGHLIGHT, width=2, tags=(tag, "item")
            )
            self.items.append({"tag": tag, "kind": "bomb", "vx": vx, "vy": vy})
        self.root.after(BOMB_SPAWN_MS, self.spawn_bomb)

    def move_player(self) -> None:
        dx = 0
        if "Left" in self.keys or "a" in self.keys:
            dx -= PLAYER_SPEED
        if "Right" in self.keys or "d" in self.keys:
            dx += PLAYER_SPEED

        if dx != 0:
            new_x = self.player_x + dx
            new_x = max(0, min(WIDTH - PLAYER_SIZE, new_x))
            dx = new_x - self.player_x
            self.player_x = new_x
            self.canvas.move(self.player, dx, 0)
            self.canvas.move(self.player_shadow, dx, 0)

    def tick(self) -> None:
        if not self.running:
            return

        self.move_player()

        player_bbox = self.canvas.bbox(self.player)
        if not player_bbox:
            self.root.after(TICK_MS, self.tick)
            return

        new_items = []
        for item in self.items:
            self.canvas.move(item["tag"], item["vx"], item["vy"])
            bbox = self.canvas.bbox(item["tag"])
            if not bbox:
                continue

            # Off screen
            if bbox[1] > HEIGHT:
                self.canvas.delete(item["tag"])
                continue

            # Collision
            if self.overlap(player_bbox, bbox):
                self.canvas.delete(item["tag"])
                if item["kind"] == "coin":
                    self.score += 1
                else:
                    self.lives -= 1
                    if self.lives <= 0:
                        self.game_over()
                        return
                continue

            new_items.append(item)

        self.items = new_items
        self.update_hud()
        self.root.after(TICK_MS, self.tick)

    @staticmethod
    def overlap(a, b) -> bool:
        return not (a[2] < b[0] or a[0] > b[2] or a[3] < b[1] or a[1] > b[3])

    def game_over(self) -> None:
        self.running = False
        self.canvas.itemconfigure(self.overlay, state="normal")
        self.canvas.itemconfigure(self.message, state="normal")
        self.canvas.itemconfigure(self.message, text="Game Over\nPress R to Restart")

    def next_item_tag(self) -> str:
        tag = f"item_{self.item_seq}"
        self.item_seq += 1
        return tag

    def setup_scene(self) -> None:
        self.draw_gradient()
        self.draw_stars(60)
        self.draw_ground()
        self.create_hud()

    def draw_gradient(self) -> None:
        steps = 16
        for i in range(steps):
            t = i / (steps - 1)
            color = self.lerp_color(BG_TOP, BG_BOTTOM, t)
            y0 = int(HEIGHT * i / steps)
            y1 = int(HEIGHT * (i + 1) / steps)
            self.canvas.create_rectangle(0, y0, WIDTH, y1, fill=color, outline="", tags=("bg",))

    def draw_stars(self, count: int) -> None:
        for _ in range(count):
            x = random.randint(8, WIDTH - 8)
            y = random.randint(8, HEIGHT - 120)
            r = random.choice([1, 1, 2])
            self.canvas.create_oval(x - r, y - r, x + r, y + r, fill=STAR_COLOR, outline="", tags=("bg",))

    def draw_ground(self) -> None:
        self.canvas.create_rectangle(0, HEIGHT - 60, WIDTH, HEIGHT, fill=GROUND_COLOR, outline="", tags=("bg",))
        self.canvas.create_line(0, HEIGHT - 60, WIDTH, HEIGHT - 60, fill="#1d2736", width=2, tags=("bg",))
        for x in range(0, WIDTH, 24):
            self.canvas.create_line(x, HEIGHT - 60, x + 12, HEIGHT, fill="#111823", width=1, tags=("bg",))

    def create_hud(self) -> None:
        self.hud_panel = self.canvas.create_rectangle(
            10, 10, 250, 48, fill=HUD_BG, outline=HUD_BORDER, width=2, tags=("hud",)
        )
        self.score_text = self.canvas.create_text(
            20, 18, anchor="nw", fill=HUD_TEXT, font=("Helvetica", 14, "bold"), text="Score: 0", tags=("hud",)
        )
        self.lives_label = self.canvas.create_text(
            150, 20, anchor="nw", fill=HUD_TEXT, font=("Helvetica", 10, "bold"), text="Lives", tags=("hud",)
        )
        self.help_text = self.canvas.create_text(
            WIDTH - 12, 20, anchor="ne", fill="#b6c2d1", font=("Helvetica", 10),
            text="Move: A/D or Left/Right  Restart: R", tags=("hud",)
        )
        self.render_lives()

    def render_lives(self) -> None:
        for life_id in self.life_icons:
            self.canvas.delete(life_id)
        self.life_icons.clear()
        start_x = 195
        for i in range(self.lives):
            x = start_x + i * 14
            life_id = self.canvas.create_oval(
                x, 23, x + 10, 33, fill=BOMB_COLOR, outline="", tags=("hud",)
            )
            self.life_icons.append(life_id)
        self.last_lives = self.lives

    def update_hud(self) -> None:
        self.canvas.itemconfigure(self.score_text, text=f"Score: {self.score}")
        if self.lives != self.last_lives:
            self.render_lives()

    def create_player(self) -> None:
        self.player_x = (WIDTH - PLAYER_SIZE) // 2
        self.player_y = HEIGHT - PLAYER_SIZE - 18
        self.player_shadow = self.canvas.create_oval(
            self.player_x + 4,
            self.player_y + PLAYER_SIZE + 8,
            self.player_x + PLAYER_SIZE - 4,
            self.player_y + PLAYER_SIZE + 14,
            fill="#0a0f15",
            outline="",
            tags=("player",)
        )
        self.player = self.canvas.create_polygon(
            self.player_x + PLAYER_SIZE // 2,
            self.player_y,
            self.player_x + PLAYER_SIZE,
            self.player_y + PLAYER_SIZE,
            self.player_x,
            self.player_y + PLAYER_SIZE,
            fill=ACCENT,
            outline="",
            tags=("player",)
        )

    def create_message(self) -> None:
        self.overlay = self.canvas.create_rectangle(
            0, 0, WIDTH, HEIGHT, fill="#0b0f16", stipple="gray50", outline="", state="hidden", tags=("overlay",)
        )
        self.message = self.canvas.create_text(
            WIDTH // 2, HEIGHT // 2, fill=COIN_COLOR,
            font=("Helvetica", 22, "bold"),
            text="",
            state="hidden",
            tags=("overlay",)
        )

    @staticmethod
    def lerp_color(color_a: str, color_b: str, t: float) -> str:
        def to_rgb(value: str):
            value = value.lstrip("#")
            return int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16)

        def lerp(a: int, b: int) -> int:
            return int(a + (b - a) * t)

        a_r, a_g, a_b = to_rgb(color_a)
        b_r, b_g, b_b = to_rgb(color_b)
        return f"#{lerp(a_r, b_r):02x}{lerp(a_g, b_g):02x}{lerp(a_b, b_b):02x}"


def main() -> None:
    root = tk.Tk()
    Game(root)
    root.mainloop()


if __name__ == "__main__":
    main()
