import pygame
import sys
import math
import random

pygame.init()

WIDTH, HEIGHT = 600, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Шарики с оружием")

# Пастельные цвета
PASTEL_WHITE = (245, 245, 245)
PASTEL_RED = (255, 182, 193)
PASTEL_GREEN = (152, 251, 152)
PASTEL_BLUE = (173, 216, 230)
PASTEL_YELLOW = (255, 255, 204)
PASTEL_BLACK = (50, 50, 50)

# Обновляем цвета
WHITE = PASTEL_WHITE
RED = PASTEL_RED
GREEN = PASTEL_GREEN
BLUE = PASTEL_BLUE
YELLOW = PASTEL_YELLOW
BLACK = PASTEL_BLACK

GRAVITY = 0.3
BOUNCE_Y = -18
BOUNCE_X = -1

clock = pygame.time.Clock()
hit_effects = []

class HitEffect:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.timer = 8

    def draw(self):
        if self.timer > 0:
            pygame.draw.circle(screen, YELLOW, (int(self.x), int(self.y)), 8)
            self.timer -= 1

class Weapon:
    def __init__(self, name, damage, size, weight):
        self.name = name
        self.damage = damage
        self.size = size
        self.weight = weight

    def draw(self, x, y, angle, ball_radius=30):
        start_x = x + math.cos(math.radians(angle)) * ball_radius
        start_y = y + math.sin(math.radians(angle)) * ball_radius

        # Вытянутое оружие
        end_x = start_x + math.cos(math.radians(angle)) * self.size
        end_y = start_y + math.sin(math.radians(angle)) * self.size
        pygame.draw.line(screen, (180,180,180), (start_x, start_y), (end_x, end_y), 6)

class Ball:
    def __init__(self, x, y, color, weapon):
        self.x = x
        self.y = y
        self.radius = 30
        self.color = color
        self.weapon = weapon
        self.health = 100
        self.speed_x = random.uniform(-4, 4)
        self.speed_y = random.uniform(-4, 4)
        self.angle = random.uniform(0, 360)
        self.rotation_speed = random.choice([-1, 1]) * (max(1, 10 - self.weapon.weight) if self.weapon else 1)

    def move(self):
        self.speed_y += GRAVITY
        self.x += self.speed_x
        self.y += self.speed_y

        # Прыжки
        if self.y + self.radius > HEIGHT:
            self.y = HEIGHT - self.radius
            self.speed_y = BOUNCE_Y
        if self.y - self.radius < 0:
            self.y = self.radius
            self.speed_y *= -1
        if self.x - self.radius < 0:
            self.x = self.radius
            self.speed_x *= BOUNCE_X
        if self.x + self.radius > WIDTH:
            self.x = WIDTH - self.radius
            self.speed_x *= BOUNCE_X

        self.angle += self.rotation_speed
        if self.angle >= 360:
            self.angle -= 360

    def draw(self):
        # Рисуем шар
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)
        
        # Рисуем оружие, если оно есть
        if self.weapon:
            self.weapon.draw(self.x, self.y, self.angle, self.radius)
        
        # Горизонтальная полоска здоровья
        pygame.draw.rect(screen, RED, (self.x - 30, self.y - 50, 60, 10))
        pygame.draw.rect(screen, GREEN, (self.x - 30, self.y - 50, int(60 * (self.health / 100)), 10))
        
        # Счетчик здоровья в центре шара (увеличенный текст и черный цвет)
        font = pygame.font.SysFont(None, 36)  # Увеличенный шрифт
        health_text = font.render(str(int(self.health)), True, BLACK)  # Черный цвет текста
        text_rect = health_text.get_rect(center=(int(self.x), int(self.y)))
        screen.blit(health_text, text_rect)

def handle_ball_collision(ball1, ball2):
    dist = math.hypot(ball1.x - ball2.x, ball1.y - ball2.y)
    if dist < ball1.radius + ball2.radius:
        nx = (ball2.x - ball1.x) / dist
        ny = (ball2.y - ball1.y) / dist

        # Обмен скоростями по нормали
        p1 = ball1.speed_x * nx + ball1.speed_y * ny
        p2 = ball2.speed_x * nx + ball2.speed_y * ny

        ball1.speed_x += (p2 - p1) * nx
        ball1.speed_y += (p2 - p1) * ny
        ball2.speed_x += (p1 - p2) * nx
        ball2.speed_y += (p1 - p2) * ny

        # Раздвигаем шары
        overlap = ball1.radius + ball2.radius - dist
        ball1.x -= nx * overlap / 2
        ball1.y -= ny * overlap / 2
        ball2.x += nx * overlap / 2
        ball2.y += ny * overlap / 2


def apply_weapon_damage(ball1, ball2):
    if ball1.weapon:
        # Вычисляем координаты конца оружия
        weapon_tip_x = ball1.x + math.cos(math.radians(ball1.angle)) * ball1.weapon.size
        weapon_tip_y = ball1.y + math.sin(math.radians(ball1.angle)) * ball1.weapon.size
        # Вычисляем расстояние от конца оружия до центра второго шарика
        dist = math.hypot(weapon_tip_x - ball2.x, weapon_tip_y - ball2.y)
        if dist < ball2.radius:
            # Наносим урон
            ball2.health -= ball1.weapon.damage * 0.1
            hit_effects.append(HitEffect(ball2.x, ball2.y))

def draw_menu():
    screen.fill(WHITE)
    font = pygame.font.SysFont(None, 60)
    title = font.render("Выберите режим игры", True, BLACK)
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 4))

    font = pygame.font.SysFont(None, 40)
    option1 = font.render("1. Обычный режим", True, BLUE)
    option2 = font.render("2. Режим с оружием", True, RED)
    screen.blit(option1, (WIDTH // 2 - option1.get_width() // 2, HEIGHT // 2 - 50))
    screen.blit(option2, (WIDTH // 2 - option2.get_width() // 2, HEIGHT // 2 + 50))

    pygame.display.flip()

def menu():
    while True:
        draw_menu()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    return "normal"
                if event.key == pygame.K_2:
                    return "weapon"

# Основной код
game_mode = menu()  # Показываем меню и получаем выбранный режим

if game_mode == "normal":
    balls = [
        Ball(150, 100, BLUE, None),
        Ball(450, 100, RED, None)
    ]
elif game_mode == "weapon":
    sword = Weapon("Sword", 20, 60, 5)
    spear = Weapon("Spear", 25, 80, 7)
    balls = [
        Ball(150, 100, BLUE, sword),
        Ball(450, 100, RED, spear)
    ]

# Основной цикл
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    for ball in balls:
        ball.move()

    # Коллизия между шарами (физика)
    for i in range(len(balls)):
        for j in range(i + 1, len(balls)):
            handle_ball_collision(balls[i], balls[j])

    # Урон от оружия (только в режиме с оружием)
    if game_mode == "weapon":
        for i in range(len(balls)):
            for j in range(len(balls)):
                if i != j:
                    apply_weapon_damage(balls[i], balls[j])

    # Убираем мертвые шары
    balls = [b for b in balls if b.health > 0]

    # Отрисовка
    screen.fill(PASTEL_WHITE)  # Заливаем фон пастельным белым цветом

    # Рисуем рамку вокруг игрового поля
    pygame.draw.rect(screen, PASTEL_BLACK, (0, 0, WIDTH, HEIGHT - 100), 3)

    # Рисуем шары
    for ball in balls:
        ball.draw()

    # Рисуем текст с информацией о здоровье и уроне
    font = pygame.font.SysFont(None, 30)
    y_offset = HEIGHT - 90  # Начальная позиция текста под игровым полем
    for i, ball in enumerate(balls):
        # Цвет текста соответствует цвету шара
        text_color = ball.color
        text = f"Шар {i + 1} - Здоровье: {int(ball.health)}"
        if ball.weapon:
            text += f", Урон: {ball.weapon.damage}"
        text_surface = font.render(text, True, text_color)
        screen.blit(text_surface, (10, y_offset))
        y_offset += 30  # Смещаем текст вниз для следующего шара

    # Отрисовка эффектов
    for effect in hit_effects[:]:
        effect.draw()
        if effect.timer <= 0:
            hit_effects.remove(effect)

    pygame.display.flip()
    clock.tick(60)
