import random
from kivy.app import App
from kivy.clock import Clock
from kivy.graphics import Color, Ellipse, Rectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.widget import Widget

COLS = 20
ROWS = 20
SPEED = 0.14


class SnakeBoard(Widget):
    def __init__(self, on_score, on_game_over, **kwargs):
        super().__init__(**kwargs)
        self.on_score = on_score
        self.on_game_over = on_game_over
        self.event = None
        self.reset()

    def reset(self):
        if self.event:
            self.event.cancel()
        self.snake = [
            (COLS // 2, ROWS // 2),
            (COLS // 2 - 1, ROWS // 2),
            (COLS // 2 - 2, ROWS // 2),
        ]
        self.direction = (1, 0)
        self.next_direction = (1, 0)
        self.score = 0
        self.game_over = False
        self.food = self.new_food()
        self.on_score(self.score)
        self.draw()
        self.event = Clock.schedule_interval(self.tick, SPEED)

    def new_food(self):
        empty = [
            (x, y)
            for x in range(COLS)
            for y in range(ROWS)
            if (x, y) not in self.snake
        ]
        return random.choice(empty)

    def set_direction(self, dx, dy):
        if not self.game_over and (dx, dy) != (-self.direction[0], -self.direction[1]):
            self.next_direction = (dx, dy)

    def tick(self, dt):
        if self.game_over:
            return False

        self.direction = self.next_direction
        hx, hy = self.snake[0]
        dx, dy = self.direction
        head = (hx + dx, hy + dy)
        eating = head == self.food

        body_to_check = self.snake if eating else self.snake[:-1]
        if (
            head[0] < 0
            or head[0] >= COLS
            or head[1] < 0
            or head[1] >= ROWS
            or head in body_to_check
        ):
            self.game_over = True
            self.draw()
            self.on_game_over()
            return False

        self.snake.insert(0, head)
        if eating:
            self.score += 10
            self.on_score(self.score)
            self.food = self.new_food()
        else:
            self.snake.pop()

        self.draw()
        return True

    def draw(self):
        self.canvas.clear()
        size = min(self.width / COLS, self.height / ROWS)
        offset_x = self.x + (self.width - size * COLS) / 2
        offset_y = self.y + (self.height - size * ROWS) / 2

        with self.canvas:
            Color(0.07, 0.09, 0.15, 1)
            Rectangle(pos=(offset_x, offset_y), size=(size * COLS, size * ROWS))

            fx, fy = self.food
            Color(0.94, 0.27, 0.27, 1)
            Ellipse(
                pos=(offset_x + fx * size + 2, offset_y + fy * size + 2),
                size=(size - 4, size - 4),
            )

            for i, (x, y) in enumerate(self.snake):
                if i == 0:
                    Color(0.53, 0.94, 0.67, 1)
                else:
                    Color(0.13, 0.77, 0.37, 1)
                Rectangle(
                    pos=(offset_x + x * size + 1, offset_y + y * size + 1),
                    size=(size - 2, size - 2),
                )

    def on_size(self, *args):
        self.draw()

    def on_pos(self, *args):
        self.draw()


class SnakeApp(App):
    def build(self):
        root = BoxLayout(orientation="vertical", padding=10, spacing=8)

        self.status_label = Label(
            text="Score: 0", size_hint_y=None, height=48, font_size="22sp"
        )
        root.add_widget(self.status_label)

        self.board = SnakeBoard(
            on_score=self.update_score, on_game_over=self.show_game_over
        )
        root.add_widget(self.board)

        pad = GridLayout(cols=3, size_hint_y=None, height=150, spacing=6)
        pad.add_widget(Widget())
        up_btn = Button(text="UP", font_size="20sp")
        up_btn.bind(on_press=lambda *_: self.board.set_direction(0, 1))
        pad.add_widget(up_btn)
        pad.add_widget(Widget())

        left_btn = Button(text="LEFT", font_size="20sp")
        left_btn.bind(on_press=lambda *_: self.board.set_direction(-1, 0))
        pad.add_widget(left_btn)

        down_btn = Button(text="DOWN", font_size="20sp")
        down_btn.bind(on_press=lambda *_: self.board.set_direction(0, -1))
        pad.add_widget(down_btn)

        right_btn = Button(text="RIGHT", font_size="20sp")
        right_btn.bind(on_press=lambda *_: self.board.set_direction(1, 0))
        pad.add_widget(right_btn)
        root.add_widget(pad)

        restart_btn = Button(
            text="RESTART GAME", size_hint_y=None, height=56, font_size="20sp"
        )
        restart_btn.bind(on_press=lambda *_: self.board.reset())
        root.add_widget(restart_btn)

        return root

    def update_score(self, score):
        self.status_label.text = f"Score: {score}"

    def show_game_over(self):
        self.status_label.text = f"{self.status_label.text}  |  GAME OVER"


if __name__ == "__main__":
    SnakeApp().run()
    
