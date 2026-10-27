"""Детерминированные проверки правил игры без окна."""

from workshop.snake import Apple, LEFT, RIGHT, Snake


def test_snake_cannot_reverse():
    snake = Snake()
    snake.update_direction(LEFT)
    assert snake.direction == RIGHT


def test_snake_grows():
    snake = Snake()
    assert snake.move(grow=True)
    assert len(snake.positions) == 2


def test_apple_is_not_inside_snake():
    snake = Snake()
    apple = Apple(snake.positions)
    assert apple.position not in snake.positions


def test_snake_self_collision():
    snake = Snake()
    snake.positions = [(2, 2), (3, 2), (3, 3), (2, 3)]
    assert not snake.move(grow=True)
