"""Локальная игра «Изгиб Питона» на pygame-ce."""

import random

CELL = 24
GRID_WIDTH = 24
GRID_HEIGHT = 20
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)


class GameObject:
    def __init__(self, position: tuple[int, int], color: tuple) -> None:
        self.position = position
        self.color = color

    def draw(self, screen) -> None:
        import pygame

        x, y = self.position
        pygame.draw.rect(
            screen,
            self.color,
            (x * CELL + 1, y * CELL + 1, CELL - 2, CELL - 2),
        )


class Apple(GameObject):
    def __init__(self, occupied=()) -> None:
        super().__init__((0, 0), (218, 100, 64))
        self.randomize_position(occupied)

    def randomize_position(self, occupied=()) -> None:
        free = [
            (x, y)
            for x in range(GRID_WIDTH)
            for y in range(GRID_HEIGHT)
            if (x, y) not in occupied
        ]
        if not free:
            raise ValueError("Игровое поле заполнено.")
        self.position = random.choice(free)


class Snake(GameObject):
    def __init__(self) -> None:
        super().__init__((GRID_WIDTH // 2, GRID_HEIGHT // 2), (50, 130, 90))
        self.positions = [self.position]
        self.direction = RIGHT

    def update_direction(self, direction: tuple[int, int]) -> None:
        opposite = (-self.direction[0], -self.direction[1])
        if direction in (UP, DOWN, LEFT, RIGHT) and direction != opposite:
            self.direction = direction

    def move(self, grow: bool = False) -> bool:
        x, y = self.positions[0]
        dx, dy = self.direction
        head = ((x + dx) % GRID_WIDTH, (y + dy) % GRID_HEIGHT)
        occupied = self.positions if grow else self.positions[:-1]
        if head in occupied:
            return False
        self.positions.insert(0, head)
        if not grow:
            self.positions.pop()
        self.position = head
        return True

    def draw(self, screen) -> None:
        import pygame

        for x, y in self.positions:
            pygame.draw.rect(
                screen,
                self.color,
                (x * CELL + 1, y * CELL + 1, CELL - 2, CELL - 2),
            )


def main() -> None:
    import pygame

    pygame.init()
    screen = pygame.display.set_mode((GRID_WIDTH * CELL, GRID_HEIGHT * CELL))
    pygame.display.set_caption("Изгиб Питона — локальный учебный проект")
    clock = pygame.time.Clock()
    snake = Snake()
    apple = Apple(snake.positions)
    running = True
    while running:
        changed = False
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                keys = {
                    pygame.K_UP: UP,
                    pygame.K_DOWN: DOWN,
                    pygame.K_LEFT: LEFT,
                    pygame.K_RIGHT: RIGHT,
                }
                if event.key in keys and not changed:
                    snake.update_direction(keys[event.key])
                    changed = True
                if event.key == pygame.K_ESCAPE:
                    running = False
        x, y = snake.positions[0]
        dx, dy = snake.direction
        next_head = ((x + dx) % GRID_WIDTH, (y + dy) % GRID_HEIGHT)
        grow = next_head == apple.position
        if not snake.move(grow):
            snake = Snake()
            apple = Apple(snake.positions)
        elif grow:
            if len(snake.positions) == GRID_WIDTH * GRID_HEIGHT:
                snake = Snake()
            apple.randomize_position(snake.positions)
        screen.fill((242, 245, 237))
        apple.draw(screen)
        snake.draw(screen)
        pygame.display.flip()
        clock.tick(10)
    pygame.quit()


if __name__ == "__main__":
    main()
