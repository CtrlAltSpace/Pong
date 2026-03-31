import pygame
import random

# --- INIT ---
pygame.init()

# --- WINDOW ---
WIDTH, HEIGHT = 800, 500
window = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pong")

# --- COLORS ---
back = (0, 0, 0,)
WHITE = (255, 255, 255)

# --- COURT STYLE (ATARI-ISH) ---
LINE_THICKNESS = 4
DASH_LENGTH = 16
DASH_GAP = 12
PIXEL_GRID = 4  # larger = chunkier, more retro

# --- FONT ---
font = pygame.font.SysFont(None, 60)

# --- PADDLES ---
PADDLE_WIDTH, PADDLE_HEIGHT = 10, 100
PADDLE_SPEED = 6

left_paddle = pygame.Rect(20, HEIGHT//2 - 50, PADDLE_WIDTH, PADDLE_HEIGHT)
right_paddle = pygame.Rect(WIDTH - 30, HEIGHT//2 - 50, PADDLE_WIDTH, PADDLE_HEIGHT)

# --- BALL ---
ball = pygame.Rect(WIDTH//2 - 10, HEIGHT//2 - 10, 20, 20)

# velocity (float for smoother physics)
ball_vel_x = random.choice([-5, 5])
ball_vel_y = random.uniform(-3, 3)

ACCELERATION = 1.05  # speed multiplier on hit

# --- SCORE ---
left_score = 0
right_score = 0
WIN_SCORE = 5

# --- CLOCK ---
clock = pygame.time.Clock()
FPS = 60

# --- GAME STATE ---
game_over = False
winner_text = ""

# --- HELPERS ---
def snap(value, grid=PIXEL_GRID):
    return int(round(value / grid) * grid)

# --- GAME LOOP ---
running = True
while running:
    clock.tick(FPS)

    # --- EVENTS ---
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # Restart
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r and game_over:
                left_score = 0
                right_score = 0
                game_over = False
                ball.center = (WIDTH//2, HEIGHT//2)
                ball_vel_x = random.choice([-5, 5])
                ball_vel_y = random.uniform(-3, 3)

    keys = pygame.key.get_pressed()

    if not game_over:
        # --- CONTROLS ---
        if keys[pygame.K_w] and left_paddle.top > LINE_THICKNESS:
            left_paddle.y -= PADDLE_SPEED
        if keys[pygame.K_s] and left_paddle.bottom < HEIGHT - LINE_THICKNESS:
            left_paddle.y += PADDLE_SPEED

        if keys[pygame.K_UP] and right_paddle.top > LINE_THICKNESS:
            right_paddle.y -= PADDLE_SPEED
        if keys[pygame.K_DOWN] and right_paddle.bottom < HEIGHT - LINE_THICKNESS:
            right_paddle.y += PADDLE_SPEED

        # --- BALL MOVEMENT ---
        ball.x += int(ball_vel_x)
        ball.y += int(ball_vel_y)

        # Pixel snap for retro, chunky movement
        left_paddle.y = snap(left_paddle.y)
        right_paddle.y = snap(right_paddle.y)
        ball.x = snap(ball.x)
        ball.y = snap(ball.y)

        # Wall bounce
        if ball.top <= LINE_THICKNESS or ball.bottom >= HEIGHT - LINE_THICKNESS:
            ball_vel_y *= -1

        # --- PADDLE COLLISION WITH ANGLE ---
        if ball.colliderect(left_paddle):
            offset = (ball.centery - left_paddle.centery) / (PADDLE_HEIGHT / 2)
            ball_vel_x = abs(ball_vel_x)  # always go right
            ball_vel_y = offset * 5       # angle based on hit
            ball_vel_x *= ACCELERATION
            ball_vel_y *= ACCELERATION

        if ball.colliderect(right_paddle):
            offset = (ball.centery - right_paddle.centery) / (PADDLE_HEIGHT / 2)
            ball_vel_x = -abs(ball_vel_x)  # always go left
            ball_vel_y = offset * 5
            ball_vel_x *= ACCELERATION
            ball_vel_y *= ACCELERATION

        # --- SCORING ---
        if ball.left <= 0:
            right_score += 1
            ball.center = (WIDTH//2, HEIGHT//2)
            ball_vel_x = random.choice([-5, 5])
            ball_vel_y = random.uniform(-3, 3)

        if ball.right >= WIDTH:
            left_score += 1
            ball.center = (WIDTH//2, HEIGHT//2)
            ball_vel_x = random.choice([-5, 5])
            ball_vel_y = random.uniform(-3, 3)

        # --- WIN CHECK ---
        if left_score >= WIN_SCORE:
            game_over = True
            winner_text = "LEFT WINS"

        if right_score >= WIN_SCORE:
            game_over = True
            winner_text = "RIGHT WINS"

    # --- DRAW ---
    window.fill(back)

    # Court border (side lines + top/bottom)
    pygame.draw.rect(
        window,
        WHITE,
        (LINE_THICKNESS // 2, LINE_THICKNESS // 2, WIDTH - LINE_THICKNESS, HEIGHT - LINE_THICKNESS),
        LINE_THICKNESS,
    )

    if not game_over:
        # Center dashed line
        x = WIDTH // 2 - LINE_THICKNESS // 2
        y = LINE_THICKNESS
        while y < HEIGHT - LINE_THICKNESS:
            pygame.draw.rect(window, WHITE, (x, y, LINE_THICKNESS, DASH_LENGTH))
            y += DASH_LENGTH + DASH_GAP

        pygame.draw.rect(window, WHITE, left_paddle)
        pygame.draw.rect(window, WHITE, right_paddle)
        pygame.draw.ellipse(window, WHITE, ball)

    # Score
    score_text = font.render(f"{left_score}   {right_score}", True, WHITE)
    window.blit(score_text, (WIDTH//2 - score_text.get_width()//2, 20))

    # Win screen
    if game_over:
        text = font.render(winner_text, True, WHITE)
        window.blit(text, (WIDTH//2 - text.get_width()//2, HEIGHT//2 - 30))

        restart_text = font.render("Press R to Restart", True, WHITE)
        window.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, HEIGHT//2 + 40))

    pygame.display.update()

pygame.quit()
