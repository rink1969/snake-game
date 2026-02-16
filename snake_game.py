"""
贪吃蛇游戏 - 手机版
使用 Pygame 编写，可以在手机上通过 Pydroid 3 或 Pythonista 运行

操作方式：
- 点击屏幕上半部分：向上
- 点击屏幕下半部分：向下  
- 点击屏幕左半部分：向左
- 点击屏幕右半部分：向右
"""

import pygame
import random
import sys

# 初始化 Pygame
pygame.init()

# 屏幕设置 - 适合手机的尺寸
SCREEN_WIDTH = 360
SCREEN_HEIGHT = 640
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# 颜色定义
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
DARK_GREEN = (0, 200, 0)
RED = (255, 0, 0)
WHITE = (255, 255, 255)
GRAY = (40, 40, 40)

# 方向
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

class Snake:
    def __init__(self):
        self.reset()
    
    def reset(self):
        self.body = [(GRID_WIDTH // 2, GRID_HEIGHT // 2)]
        self.direction = RIGHT
        self.grow = False
    
    def move(self):
        head_x, head_y = self.body[0]
        dir_x, dir_y = self.direction
        new_head = ((head_x + dir_x) % GRID_WIDTH, (head_y + dir_y) % GRID_HEIGHT)
        
        # 检查是否撞到自己
        if new_head in self.body:
            return False
        
        self.body.insert(0, new_head)
        
        if not self.grow:
            self.body.pop()
        else:
            self.grow = False
        
        return True
    
    def grow_snake(self):
        self.grow = True
    
    def draw(self, screen):
        for i, segment in enumerate(self.body):
            color = GREEN if i == 0 else DARK_GREEN
            rect = pygame.Rect(segment[0] * GRID_SIZE, segment[1] * GRID_SIZE, GRID_SIZE - 2, GRID_SIZE - 2)
            pygame.draw.rect(screen, color, rect)

class Food:
    def __init__(self):
        self.position = (0, 0)
        self.randomize()
    
    def randomize(self, snake_body=None):
        while True:
            pos = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
            if snake_body is None or pos not in snake_body:
                self.position = pos
                break
    
    def draw(self, screen):
        rect = pygame.Rect(self.position[0] * GRID_SIZE, self.position[1] * GRID_SIZE, GRID_SIZE - 2, GRID_SIZE - 2)
        pygame.draw.rect(screen, RED, rect)

def draw_grid(screen):
    for x in range(0, SCREEN_WIDTH, GRID_SIZE):
        pygame.draw.line(screen, GRAY, (x, 0), (x, SCREEN_HEIGHT))
    for y in range(0, SCREEN_HEIGHT, GRID_SIZE):
        pygame.draw.line(screen, GRAY, (0, y), (SCREEN_WIDTH, y))

def draw_text(screen, text, size, color, x, y, center=True):
    font = pygame.font.SysFont(None, size)
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect()
    if center:
        text_rect.center = (x, y)
    else:
        text_rect.topleft = (x, y)
    screen.blit(text_surface, text_rect)

def get_direction_from_touch(pos):
    """根据触摸位置返回方向"""
    x, y = pos
    center_x = SCREEN_WIDTH // 2
    center_y = SCREEN_HEIGHT // 2
    
    # 判断是在上半部分还是下半部分，左半部分还是右半部分
    if abs(x - center_x) > abs(y - center_y):
        # 水平方向移动
        if x < center_x:
            return LEFT
        else:
            return RIGHT
    else:
        # 垂直方向移动
        if y < center_y:
            return UP
        else:
            return DOWN

def main():
    # 创建屏幕
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("贪吃蛇 🐍")
    clock = pygame.time.Clock()
    
    snake = Snake()
    food = Food()
    score = 0
    high_score = 0
    game_over = False
    
    # 游戏速度
    speed = 8
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP and snake.direction != DOWN:
                    snake.direction = UP
                elif event.key == pygame.K_DOWN and snake.direction != UP:
                    snake.direction = DOWN
                elif event.key == pygame.K_LEFT and snake.direction != RIGHT:
                    snake.direction = LEFT
                elif event.key == pygame.K_RIGHT and snake.direction != LEFT:
                    snake.direction = RIGHT
                elif event.key == pygame.K_SPACE and game_over:
                    # 重新开始
                    snake.reset()
                    food.randomize()
                    score = 0
                    speed = 8
                    game_over = False
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if game_over:
                    # 点击屏幕重新开始
                    snake.reset()
                    food.randomize()
                    score = 0
                    speed = 8
                    game_over = False
                else:
                    # 根据点击位置改变方向
                    new_direction = get_direction_from_touch(event.pos)
                    # 防止反向移动
                    if (new_direction == UP and snake.direction != DOWN) or \
                       (new_direction == DOWN and snake.direction != UP) or \
                       (new_direction == LEFT and snake.direction != RIGHT) or \
                       (new_direction == RIGHT and snake.direction != LEFT):
                        snake.direction = new_direction
        
        if not game_over:
            # 移动蛇
            if not snake.move():
                game_over = True
                if score > high_score:
                    high_score = score
            
            # 检查是否吃到食物
            if snake.body[0] == food.position:
                snake.grow_snake()
                score += 10
                speed = min(8 + score // 50, 20)  # 速度逐渐加快
                food.randomize(snake.body)
        
        # 绘制
        screen.fill(BLACK)
        draw_grid(screen)
        
        snake.draw(screen)
        food.draw(screen)
        
        # 显示分数
        draw_text(screen, f"分数: {score}", 36, WHITE, SCREEN_WIDTH // 2, 30)
        draw_text(screen, f"最高分: {high_score}", 24, GRAY, SCREEN_WIDTH // 2, 60)
        
        # 显示操作提示
        draw_text(screen, "点击屏幕控制方向", 20, GRAY, SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30)
        
        if game_over:
            # 游戏结束画面
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(180)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))
            
            draw_text(screen, "游戏结束!", 48, RED, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 60)
            draw_text(screen, f"最终得分: {score}", 36, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
            draw_text(screen, "点击屏幕重新开始", 28, GREEN, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60)
        
        pygame.display.flip()
        clock.tick(speed)
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
