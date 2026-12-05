"""Игра «Змейка» на Pygame."""

from random import choice

import pygame

SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)
KEY_DIRECTIONS = {
    pygame.K_UP: UP,
    pygame.K_DOWN: DOWN,
    pygame.K_LEFT: LEFT,
    pygame.K_RIGHT: RIGHT,
}

BOARD_BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (93, 216, 228)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)
SPEED = 20

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)
pygame.display.set_caption('Змейка')
clock = pygame.time.Clock()


class GameObject:
    """Базовый объект игрового поля."""

    def __init__(self, body_color=None):
        """Задать цвет и начальную позицию в центре поля."""
        self.position = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.body_color = body_color

    def draw(self):
        """Отрисовать объект способом, заданным в подклассе."""
        pass

    def _draw_cell(self, position):
        """Закрасить клетку цветом объекта и обвести её границу."""
        rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Apple(GameObject):
    """Яблоко, которое появляется в случайной свободной клетке."""

    def __init__(self, occupied=()):
        """Задать цвет яблока и выбрать начальную клетку."""
        super().__init__(APPLE_COLOR)
        self.randomize_position(occupied)

    def randomize_position(self, occupied=()):
        """Выбрать свободную клетку или убрать яблоко с полного поля."""
        occupied = set(occupied)
        free_positions = [
            (column * GRID_SIZE, row * GRID_SIZE)
            for row in range(GRID_HEIGHT)
            for column in range(GRID_WIDTH)
            if (column * GRID_SIZE, row * GRID_SIZE) not in occupied
        ]
        self.position = choice(free_positions) if free_positions else None

    def draw(self):
        """Отрисовать яблоко, если для него нашлась клетка."""
        if self.position is not None:
            self._draw_cell(self.position)


class Snake(GameObject):
    """Змейка, сегменты которой хранятся от головы к хвосту."""

    def __init__(self):
        """Задать цвет змейки и восстановить начальное состояние."""
        super().__init__(SNAKE_COLOR)
        self.reset()

    def update_direction(self):
        """Применить подготовленный поворот перед очередным шагом."""
        if self.next_direction is not None:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self, apple_position=None):
        """Сдвинуть змейку на клетку и сохранить хвост при росте."""
        head_x, head_y = self.get_head_position()
        dx, dy = self.direction
        self.position = (
            (head_x + dx * GRID_SIZE) % SCREEN_WIDTH,
            (head_y + dy * GRID_SIZE) % SCREEN_HEIGHT,
        )
        self.positions.insert(0, self.position)
        if self.position == apple_position:
            self.length += 1
        self.last = None
        if len(self.positions) > self.length:
            self.last = self.positions.pop()

    def draw(self):
        """Отрисовать сегменты и очистить клетку, оставленную хвостом."""
        for position in self.positions:
            self._draw_cell(position)
        if self.last is not None and self.last not in self.positions:
            rect = pygame.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR, rect)

    def get_head_position(self):
        """Вернуть координаты головы змейки."""
        return self.positions[0]

    def reset(self):
        """Вернуть змейку в центр поля и направить вправо."""
        self.position = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.length = 1
        self.positions = [self.position]
        self.direction = RIGHT
        self.next_direction = None
        self.last = None


def handle_keys(game_object):
    """Прочитать события окна и подготовить допустимый поворот."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit
        if event.type == pygame.KEYDOWN:
            direction = KEY_DIRECTIONS.get(event.key)
            dx, dy = game_object.direction
            if direction is not None and direction != (-dx, -dy):
                game_object.next_direction = direction


def main():
    """Запустить игру и обновлять поле до закрытия окна."""
    pygame.init()
    snake = Snake()
    apple = Apple(snake.positions)
    screen.fill(BOARD_BACKGROUND_COLOR)

    while True:
        clock.tick(SPEED)
        handle_keys(snake)
        snake.update_direction()
        snake.move(apple.position)
        head = snake.get_head_position()

        if head in snake.positions[1:]:
            snake.reset()
            apple.randomize_position(snake.positions)
            screen.fill(BOARD_BACKGROUND_COLOR)
        elif head == apple.position:
            apple.randomize_position(snake.positions)

        snake.draw()
        apple.draw()
        pygame.display.update()


if __name__ == '__main__':
    main()
