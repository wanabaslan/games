import pygame
import sys
import random

# Инициализация Pygame
pygame.init()

# Размер окна
WIDTH, HEIGHT = 600, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Игра: шарики и шипы")

# Цвета
WHITE = (255, 255, 255)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
PINK = (255, 100, 150)

# Гравитация
GRAVITY = 0.15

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
        self.has_spike = False

    def move(self):
        self.x += self.speed_x
        self.y += self.speed_y
        self.speed_y += GRAVITY

        # Отскок от стен
        if self.x - self.radius < 0 or self.x + self.radius > WIDTH:
            self.speed_x *= -1
        if self.y - self.radius < 0 or self.y + self.radius > HEIGHT:
            self.speed_y *= -1

    def draw(self):
        pygame.draw.circle(screen, self.color, (self.x, self.y), self.radius)
        if self.has_spike:
            for angle in range(0, 360, 30):
                spike_pos = pygame.math.Vector2(self.radius + 10, 0).rotate(angle)
                spike_x = int(self.x + spike_pos.x)
                spike_y = int(self.y + spike_pos.y)
                pygame.draw.polygon(screen, BLACK, [
                    (spike_x, spike_y),
                    (spike_x + 5, spike_y + 5),
                    (spike_x - 5, spike_y + 5)
                ])
        pygame.draw.rect(screen, RED, (self.x - 30, self.y - 50, 60, 10))
        pygame.draw.rect(screen, GREEN, (self.x - 30, self.y - 50, int(60 * (self.health / 100)), 10))

# Класс шипа
class Spike:
    def __init__(self):
        self.x = random.randint(50, WIDTH - 50)
        self.y = random.randint(50, HEIGHT - 50)
        self.size = 15
        self.color = BLACK

    def draw(self):
        pygame.draw.line(screen, self.color, (self.x - self.size, self.y), (self.x + self.size, self.y), 3)
        pygame.draw.line(screen, self.color, (self.x, self.y - self.size), (self.x, self.y + self.size), 3)
        pygame.draw.line(screen, self.color,
                         (self.x - self.size // 2, self.y - self.size // 2),
                         (self.x + self.size // 2, self.y + self.size // 2), 2)
        pygame.draw.line(screen, self.color,
                         (self.x - self.size // 2, self.y + self.size // 2),
                         (self.x + self.size // 2, self.y - self.size // 2), 2)

# Класс сердца
class Heart:
    def __init__(self):
        self.x = random.randint(50, WIDTH - 50)
        self.y = random.randint(50, HEIGHT - 50)
        self.radius = 12
        self.color = PINK

    def draw(self):
        pygame.draw.circle(screen, self.color, (self.x - 6, self.y - 4), 6)
        pygame.draw.circle(screen, self.color, (self.x + 6, self.y - 4), 6)
        pygame.draw.polygon(screen, self.color, [
            (self.x - 12, self.y - 2),
            (self.x + 12, self.y - 2),
            (self.x, self.y + 12)
        ])

# Проверка столкновения
def check_collision(ball, obj_x, obj_y, obj_radius):
    return (ball.x - obj_x) ** 2 + (ball.y - obj_y) ** 2 < (ball.radius + obj_radius) ** 2

# Функция обработки столкновения шаров с физическим отскоком
def handle_ball_collision(ball1, ball2):
    dist = ((ball1.x - ball2.x) ** 2 + (ball1.y - ball2.y) ** 2) ** 0.5
    if dist < ball1.radius + ball2.radius:
        # Нормализуем вектор столкновения
        nx = (ball2.x - ball1.x) / dist
        ny = (ball2.y - ball1.y) / dist

        # Проекция скоростей на нормаль
        p1 = ball1.speed_x * nx + ball1.speed_y * ny
        p2 = ball2.speed_x * nx + ball2.speed_y * ny

        # Обмен проекциями скоростей
        ball1.speed_x += (p2 - p1) * nx
        ball1.speed_y += (p2 - p1) * ny
        ball2.speed_x += (p1 - p2) * nx
        ball2.speed_y += (p1 - p2) * ny

        # Раздвигаем шары, чтобы избежать залипания
        overlap = ball1.radius + ball2.radius - dist
        ball1.x -= nx * overlap / 2
        ball1.y -= ny * overlap / 2
        ball2.x += nx * overlap / 2
        ball2.y += ny * overlap / 2

# Создание объектов
ball1 = Ball(100, 100, BLUE)
ball2 = Ball(500, 100, RED)
spikes = []
hearts = []

# Таймеры спавна
SPAWN_SPIKE_EVENT = pygame.USEREVENT + 1
SPAWN_HEART_EVENT = pygame.USEREVENT + 2
pygame.time.set_timer(SPAWN_SPIKE_EVENT, 3000)
pygame.time.set_timer(SPAWN_HEART_EVENT, 5000)

clock = pygame.time.Clock()
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == SPAWN_SPIKE_EVENT:
            if not ball1.has_spike and not ball2.has_spike:
                spikes.append(Spike())
        if event.type == SPAWN_HEART_EVENT:
            if not hearts:  # спавн только если на поле нет сердечек
                hearts.append(Heart())

    # Движение
    ball1.move()
    ball2.move()

    # Подбор шипов
    for spike in spikes[:]:
        if check_collision(ball1, spike.x, spike.y, 20):
            ball1.has_spike = True
            spikes.remove(spike)
        elif check_collision(ball2, spike.x, spike.y, 20):
            ball2.has_spike = True
            spikes.remove(spike)

    # Подбор сердец
    for heart in hearts[:]:
        if check_collision(ball1, heart.x, heart.y, 15):
            ball1.health = min(100, ball1.health + 20)
            hearts.remove(heart)
        elif check_collision(ball2, heart.x, heart.y, 15):
            ball2.health = min(100, ball2.health + 20)
            hearts.remove(heart)

    # Столкновение шаров через шипы (физически не отталкиваются)
    if check_collision(ball1, ball2.x, ball2.y, ball2.radius):
        if ball1.has_spike:
            ball2.health -= 20
            ball1.has_spike = False
        if ball2.has_spike:
            ball1.health -= 20
            ball2.has_spike = False

    # Обработка столкновения шаров с физическим отскоком
    handle_ball_collision(ball1, ball2)

    # Отрисовка
    screen.fill(WHITE)
    ball1.draw()
    ball2.draw()
    for spike in spikes:
        spike.draw()
    for heart in hearts:
        heart.draw()

    pygame.display.flip()
    clock.tick(60)
