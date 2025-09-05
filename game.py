import pygame
import sys
import random

# Инициализация Pygame
pygame.init()

# Размер окна (квадрат)
WIDTH, HEIGHT = 600, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Игра: столкновение шариков")

# Цвета
WHITE = (255, 255, 255)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)

# Гравитация
GRAVITY = 0.1

# Класс шарика
class Ball:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.radius = 30
        self.color = color
        self.health = 100
        self.speed_x = random.choice([-4, 4])
        self.speed_y = random.choice([-4, 4])
        self.has_spike = False  # Флаг, указывает, поднял ли шарик шип

    def move(self):
        self.x += self.speed_x
        self.y += self.speed_y
        self.speed_y += GRAVITY  # Применяем гравитацию

        # Отскок от стен
        if self.x - self.radius < 0 or self.x + self.radius > WIDTH:
            self.speed_x *= -1
        if self.y - self.radius < 0 or self.y + self.radius > HEIGHT:
            self.speed_y *= -1

    def draw(self):
        pygame.draw.circle(screen, self.color, (self.x, self.y), self.radius)
        # Полоска здоровья
        pygame.draw.rect(screen, RED, (self.x - 30, self.y - 50, 60, 10))
        pygame.draw.rect(screen, GREEN, (self.x - 30, self.y - 50, int(60 * (self.health / 100)), 10))

# Класс шипа
class Spike:
    def __init__(self):
        self.x = random.randint(50, WIDTH - 50)
        self.y = random.randint(50, HEIGHT - 50)
        self.radius = 10
        self.color = BLACK

    def draw(self):
        pygame.draw.circle(screen, self.color, (self.x, self.y), self.radius)

# Функция проверки столкновения и обработки отскока
def check_collision_and_bounce(ball1, ball2):
    dist = ((ball1.x - ball2.x) ** 2 + (ball1.y - ball2.y) ** 2) ** 0.5
    if dist <= ball1.radius + ball2.radius:
        # Обновляем скорости для отскока
        ball1.speed_x, ball2.speed_x = ball2.speed_x, ball1.speed_x
        ball1.speed_y, ball2.speed_y = ball2.speed_y, ball1.speed_y

        # Если один из шариков поднял шип, наносим урон другому
        if ball1.has_spike:
            ball2.health -= 20
            ball1.has_spike = False  # Шип использован
        elif ball2.has_spike:
            ball1.health -= 20
            ball2.has_spike = False  # Шип использован

        return True
    return False

# Функция проверки столкновения шарика с шипом
def check_collision_with_spike(ball, spike):
    dist = ((ball.x - spike.x) ** 2 + (ball.y - spike.y) ** 2) ** 0.5
    return dist <= ball.radius + spike.radius

# Создаем два шарика
ball1 = Ball(150, 300, BLUE)
ball2 = Ball(450, 300, RED)

# Создаем шип
spike = Spike()

# Основной цикл игры
clock = pygame.time.Clock()
running = True
font = pygame.font.SysFont(None, 40)

while running:
    screen.fill(WHITE)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    if ball1.health > 0 and ball2.health > 0:
        ball1.move()
        ball2.move()

        # Проверяем столкновение шариков с шипом
        if check_collision_with_spike(ball1, spike):
            ball1.has_spike = True  # Шарик поднимает шип
            spike = Spike()  # Спавним новый шип
        elif check_collision_with_spike(ball2, spike):
            ball2.has_spike = True  # Шарик поднимает шип
            spike = Spike()  # Спавним новый шип

        # Проверяем столкновение шариков
        check_collision_and_bounce(ball1, ball2)

        # Рисуем шары и шип
        ball1.draw()
        ball2.draw()
        spike.draw()
    else:
        text = "Игра окончена! "
        if ball1.health <= 0 and ball2.health <= 0:
            text += "Ничья"
        elif ball1.health <= 0:
            text += "Красный победил!"
        else:
            text += "Синий победил!"
        label = font.render(text, True, BLACK)
        screen.blit(label, (WIDTH // 2 - label.get_width() // 2, HEIGHT // 2))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()