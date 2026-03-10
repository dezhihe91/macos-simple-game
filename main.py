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

class Game:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Dodger")
        self.root.resizable(False, False)

        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="#10151a", highlightthickness=0)
        self.canvas.pack()

        self.score = 0
        self.lives = 3
        self.running = True

        self.keys = set()

        # Player
        self.player_x = (WIDTH - PLAYER_SIZE) // 2
        self.player_y = HEIGHT - PLAYER_SIZE - 12
        self.player = self.canvas.create_rectangle(
            self.player_x,
            self.player_y,
            self.player_x + PLAYER_SIZE,
            self.player_y + PLAYER_SIZE,
            fill="#4bc6b9",
            outline=""
        )

        self.items = []  # list of tuples: (id, kind, vx, vy)

        self.hud = self.canvas.create_text(
            10, 10, anchor="nw", fill="#e6edf3",
            font=("Helvetica", 14, "bold"),
            text="Score: 0   Lives: 3"
        )

        self.message = self.canvas.create_text(
            WIDTH // 2, HEIGHT // 2, fill="#f2cc8f",
            font=("Helvetica", 22, "bold"),
            text=""
        )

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
        self.running = True
        self.keys.clear()

        self.player_x = (WIDTH - PLAYER_SIZE) // 2
        self.player_y = HEIGHT - PLAYER_SIZE - 12
        self.player = self.canvas.create_rectangle(
            self.player_x,
            self.player_y,
            self.player_x + PLAYER_SIZE,
            self.player_y + PLAYER_SIZE,
            fill="#4bc6b9",
            outline=""
        )

        self.items = []
        self.hud = self.canvas.create_text(
            10, 10, anchor="nw", fill="#e6edf3",
            font=("Helvetica", 14, "bold"),
            text="Score: 0   Lives: 3"
        )
        self.message = self.canvas.create_text(
            WIDTH // 2, HEIGHT // 2, fill="#f2cc8f",
            font=("Helvetica", 22, "bold"),
            text=""
        )

    def spawn_coin(self) -> None:
        if self.running:
            x = random.randint(10, WIDTH - ITEM_SIZE - 10)
            y = -ITEM_SIZE
            vx = random.choice([-1, 1]) * random.uniform(0.2, 0.8)
            vy = random.uniform(2.0, 3.5)
            item_id = self.canvas.create_oval(
                x, y, x + ITEM_SIZE, y + ITEM_SIZE,
                fill="#f2cc8f", outline=""
            )
            self.items.append((item_id, "coin", vx, vy))
        self.root.after(COIN_SPAWN_MS, self.spawn_coin)

    def spawn_bomb(self) -> None:
        if self.running:
            x = random.randint(10, WIDTH - ITEM_SIZE - 10)
            y = -ITEM_SIZE
            vx = random.choice([-1, 1]) * random.uniform(0.3, 1.0)
            vy = random.uniform(2.5, 4.0)
            item_id = self.canvas.create_oval(
                x, y, x + ITEM_SIZE, y + ITEM_SIZE,
                fill="#e63946", outline=""
            )
            self.items.append((item_id, "bomb", vx, vy))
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

    def tick(self) -> None:
        if not self.running:
            return

        self.move_player()

        player_bbox = self.canvas.bbox(self.player)
        if not player_bbox:
            self.root.after(TICK_MS, self.tick)
            return

        new_items = []
        for item_id, kind, vx, vy in self.items:
            self.canvas.move(item_id, vx, vy)
            bbox = self.canvas.bbox(item_id)
            if not bbox:
                continue

            # Off screen
            if bbox[1] > HEIGHT:
                self.canvas.delete(item_id)
                continue

            # Collision
            if self.overlap(player_bbox, bbox):
                self.canvas.delete(item_id)
                if kind == "coin":
                    self.score += 1
                else:
                    self.lives -= 1
                    if self.lives <= 0:
                        self.game_over()
                        return
                continue

            new_items.append((item_id, kind, vx, vy))

        self.items = new_items
        self.canvas.itemconfigure(self.hud, text=f"Score: {self.score}   Lives: {self.lives}")
        self.root.after(TICK_MS, self.tick)

    @staticmethod
    def overlap(a, b) -> bool:
        return not (a[2] < b[0] or a[0] > b[2] or a[3] < b[1] or a[1] > b[3])

    def game_over(self) -> None:
        self.running = False
        self.canvas.itemconfigure(self.message, text="Game Over\nPress R to Restart")


def main() -> None:
    root = tk.Tk()
    Game(root)
    root.mainloop()


if __name__ == "__main__":
    main()
