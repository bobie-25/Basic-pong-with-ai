import pygame
import sys
import math

pygame.init()

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
PADDLE_WIDTH = 15
PADDLE_HEIGHT = 90
BALL_SIZE = 15
PADDLE_SPEED = 5
BALL_SPEED = 5

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)

class Paddle:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = PADDLE_WIDTH
        self.height = PADDLE_HEIGHT
        self.speed = PADDLE_SPEED
        self.rect = pygame.Rect(x, y, self.width, self.height)
    
    def move_up(self):
        if self.y > 0:
            self.y -= self.speed
            self.rect.y = self.y
    
    def move_down(self):
        if self.y < SCREEN_HEIGHT - self.height:
            self.y += self.speed
            self.rect.y = self.y
    
    def draw(self, screen):
        pygame.draw.rect(screen, WHITE, self.rect)

class Ball:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.size = BALL_SIZE
        self.speed_x = BALL_SPEED
        self.speed_y = BALL_SPEED
        self.rect = pygame.Rect(x, y, self.size, self.size)
    
    def move(self):
        self.x += self.speed_x
        self.y += self.speed_y
        self.rect.x = self.x
        self.rect.y = self.y
        
        # Bounce off top and bottom walls
        if self.y <= 0 or self.y >= SCREEN_HEIGHT - self.size:
            self.speed_y = -self.speed_y
    
    def reset(self, direction=1):
        self.x = SCREEN_WIDTH // 2
        self.y = SCREEN_HEIGHT // 2
        self.speed_x = BALL_SPEED * direction
        self.speed_y = BALL_SPEED
        self.rect.x = self.x
        self.rect.y = self.y
    
    def bounce_off_paddle(self):
        self.speed_x = -self.speed_x
    
    def draw(self, screen):
        pygame.draw.rect(screen, WHITE, self.rect)

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Pong")
        self.clock = pygame.time.Clock()
        
        # Create paddles
        self.left_paddle = Paddle(30, SCREEN_HEIGHT // 2 - PADDLE_HEIGHT // 2)
        self.right_paddle = Paddle(SCREEN_WIDTH - 45, SCREEN_HEIGHT // 2 - PADDLE_HEIGHT // 2)
        
        # Create ball
        self.ball = Ball(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        
        # Scores
        self.left_score = 0
        self.right_score = 0
        self.font = pygame.font.Font(None, 74)
        self.small_font = pygame.font.Font(None, 36)
        
        # AI system
        self.ai_enabled = False
        self.ai_difficulty = 1  # 0=Easy, 1=Medium, 2=Hard
        self.ai_speeds = [2, 3, 5]
        self.difficulty_names = ["Easy", "Medium", "Hard"]
        
        self.running = True
    
    def update_ai(self):
        # AI logic for right paddle
        ball_center_y = self.ball.y + self.ball.size // 2
        paddle_center_y = self.right_paddle.y + self.right_paddle.height // 2
        
        ai_speed = self.ai_speeds[self.ai_difficulty]
        
        # Add some imperfection to make it beatable
        target_y = ball_center_y
        if self.ai_difficulty == 0:  # Easy mode - add more error
            target_y += (paddle_center_y - ball_center_y) * 0.3
        elif self.ai_difficulty == 1:  # Medium mode - slight error
            target_y += (paddle_center_y - ball_center_y) * 0.1
        
        # Move paddle toward target
        if paddle_center_y < target_y - 5:
            for _ in range(ai_speed):
                if self.right_paddle.y < SCREEN_HEIGHT - self.right_paddle.height:
                    self.right_paddle.y += 1
                    self.right_paddle.rect.y = self.right_paddle.y
        elif paddle_center_y > target_y + 5:
            for _ in range(ai_speed):
                if self.right_paddle.y > 0:
                    self.right_paddle.y -= 1
                    self.right_paddle.rect.y = self.right_paddle.y
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    self.ai_enabled = not self.ai_enabled
                elif event.key == pygame.K_2:
                    if self.ai_difficulty > 0:
                        self.ai_difficulty -= 1
                elif event.key == pygame.K_3:
                    if self.ai_difficulty < 2:
                        self.ai_difficulty += 1
        
        # Get pressed keys
        keys = pygame.key.get_pressed()
        
        # Left paddle controls (W/S)
        if keys[pygame.K_w]:
            self.left_paddle.move_up()
        if keys[pygame.K_s]:
            self.left_paddle.move_down()
        
        # Right paddle controls (Arrow keys) - only if AI is disabled
        if not self.ai_enabled:
            if keys[pygame.K_UP]:
                self.right_paddle.move_up()
            if keys[pygame.K_DOWN]:
                self.right_paddle.move_down()
    
    def update(self):
        self.ball.move()
        
        # AI control for right paddle
        if self.ai_enabled:
            self.update_ai()
        
        # Check paddle collisions
        if self.ball.rect.colliderect(self.left_paddle.rect):
            if self.ball.speed_x < 0:  # Ball moving left
                self.ball.rect.left = self.left_paddle.rect.right  # Position ball outside paddle
                self.ball.x = self.ball.rect.x
                self.ball.bounce_off_paddle()
        
        if self.ball.rect.colliderect(self.right_paddle.rect):
            if self.ball.speed_x > 0:  # Ball moving right
                self.ball.rect.right = self.right_paddle.rect.left  # Position ball outside paddle
                self.ball.x = self.ball.rect.x
                self.ball.bounce_off_paddle()
        
        # Check if ball goes off screen (scoring)
        if self.ball.rect.left <= 0:
            self.right_score += 1
            self.ball.reset(1)  # Ball goes right
        elif self.ball.rect.right >= SCREEN_WIDTH:
            self.left_score += 1
            self.ball.reset(-1)  # Ball goes left
    
    def draw(self):
        self.screen.fill(BLACK)
        
        # Draw center line
        for i in range(0, SCREEN_HEIGHT, 20):
            pygame.draw.rect(self.screen, WHITE, (SCREEN_WIDTH // 2 - 2, i, 4, 10))
        
        # Draw paddles and ball
        self.left_paddle.draw(self.screen)
        self.right_paddle.draw(self.screen)
        self.ball.draw(self.screen)
        
        # Draw scores
        left_text = self.font.render(str(self.left_score), True, WHITE)
        right_text = self.font.render(str(self.right_score), True, WHITE)
        self.screen.blit(left_text, (SCREEN_WIDTH // 4, 50))
        self.screen.blit(right_text, (3 * SCREEN_WIDTH // 4, 50))
        
        # Draw AI status and controls
        mode_text = "AI: ON" if self.ai_enabled else "AI: OFF"
        mode_surface = self.small_font.render(mode_text, True, GREEN if self.ai_enabled else WHITE)
        self.screen.blit(mode_surface, (10, 10))
        
        if self.ai_enabled:
            difficulty_text = f"Difficulty: {self.difficulty_names[self.ai_difficulty]}"
            diff_surface = self.small_font.render(difficulty_text, True, WHITE)
            self.screen.blit(diff_surface, (10, 45))
        
        # Draw controls
        controls_text = "[1] Toggle AI  [2] Easier  [3] Harder"
        controls_surface = self.small_font.render(controls_text, True, WHITE)
        self.screen.blit(controls_surface, (10, SCREEN_HEIGHT - 30))
        
        pygame.display.flip()
    
    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(60)  # 60 FPS
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()