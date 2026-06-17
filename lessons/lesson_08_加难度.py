"""
第 8 课：加难度

目标：分数越高，游戏越难
新概念：函数参数、条件分支调整参数

运行方法：pgzrun lesson_08_加难度.py

课后挑战：
  1. 设计自己的难度曲线：比如每 5 分加一次难度
  2. 加一个"重新开始"功能：游戏结束后按空格重开
"""

import random

# === 窗口大小 ===
WIDTH = 480
HEIGHT = 640
TITLE = "第 8 课：加难度"

# === 地面位置 ===
GROUND_HEIGHT = 100
GROUND_Y = HEIGHT - GROUND_HEIGHT

# === 颜色 ===
SKY_TOP = (118, 198, 255)
SKY_BOTTOM = (209, 237, 255)
GROUND_COLOR = (225, 196, 124)
GROUND_SHADE = (192, 158, 92)
PIPE_COLOR = (94, 184, 86)
PIPE_EDGE = (66, 138, 61)
TEXT_DARK = (52, 64, 78)
WHITE = (255, 255, 255)

# === 小鸟 ===
BIRD_X = 140
BIRD_Y = 288
bird_vy = 0.0
FLAP_VELOCITY = -360.0
GRAVITY = 1600.0
COLLISION_W = 34
COLLISION_H = 24

# === 管道基础参数 ===
PIPE_WIDTH = 72
PIPE_SPEED_BASE = 150.0     # 基础速度
PIPE_SPEED_MAX = 190.0      # 最快速度
PIPE_INTERVAL = 1.35
GAP_SIZE_BASE = 170         # 基础缝隙
GAP_SIZE_MIN = 145          # 最小缝隙
GAP_CENTER_MIN = 180
GAP_CENTER_MAX = 440

# === 难度分界线 ===
TIER_2_SCORE = 10   # 10 分后开始变难
TIER_3_SCORE = 20   # 20 分后更难

pipes = []
pipe_timer = 0.0
game_over = False
score = 0
best_score = 0


# === 根据分数计算当前难度 ===
# 【新概念】函数参数：把 score 传进来，函数根据 score 返回对应的难度
def get_difficulty(current_score):
    pipe_speed = PIPE_SPEED_BASE
    gap_size = GAP_SIZE_BASE

    # 10 分以上：管道变快，缝隙变小
    if current_score >= TIER_2_SCORE:
        pipe_speed = pipe_speed + 10
        gap_size = gap_size - 10

    # 20 分以上：管道再变快
    if current_score >= TIER_3_SCORE:
        pipe_speed = pipe_speed + 10

    # 限制最大值和最小值
    pipe_speed = min(pipe_speed, PIPE_SPEED_MAX)
    gap_size = max(gap_size, GAP_SIZE_MIN)

    return pipe_speed, gap_size


# === 小鸟往上飞 ===
def on_key_down(key):
    global bird_vy, game_over
    if key == keys.SPACE and not game_over:
        bird_vy = FLAP_VELOCITY


# === 生成管道 ===
def spawn_pipe():
    gap_y = random.randint(GAP_CENTER_MIN, GAP_CENTER_MAX)
    _, gap_size = get_difficulty(score)   # 用当前分数决定缝隙大小
    pipes.append({
        "x": WIDTH + 40,
        "gap_y": gap_y,
        "gap_size": gap_size,
        "passed": False,
    })


# === 碰撞检测 ===
def get_bird_rect():
    return Rect(
        int(BIRD_X - COLLISION_W // 2),
        int(BIRD_Y - COLLISION_H // 2),
        COLLISION_W,
        COLLISION_H,
    )


def get_pipe_rects(pipe):
    x = int(pipe["x"])
    gap_y = pipe["gap_y"]
    gap_size = pipe["gap_size"]
    top_h = int(gap_y - gap_size / 2)
    bottom_y = int(gap_y + gap_size / 2)
    bottom_h = GROUND_Y - bottom_y
    return Rect(x, 0, PIPE_WIDTH, max(0, top_h)), Rect(x, bottom_y, PIPE_WIDTH, max(0, bottom_h))


def check_collisions():
    bird = get_bird_rect()
    if bird.bottom >= GROUND_Y:
        return True
    for pipe in pipes:
        top, bottom = get_pipe_rects(pipe)
        if bird.colliderect(top) or bird.colliderect(bottom):
            return True
    return False


# === 更新画面 ===
def update(dt):
    global bird_vy, BIRD_Y, pipe_timer, game_over, score, best_score

    if game_over:
        return

    # 小鸟物理
    bird_vy = bird_vy + GRAVITY * dt
    BIRD_Y = BIRD_Y + bird_vy * dt
    if BIRD_Y < 0:
        BIRD_Y = 0
        bird_vy = 0

    # 获取当前难度
    pipe_speed, _ = get_difficulty(score)

    # 定时生成管道
    pipe_timer = pipe_timer + dt
    if pipe_timer >= PIPE_INTERVAL:
        pipe_timer = 0
        spawn_pipe()

    # 移动管道 + 计分
    for pipe in pipes:
        pipe["x"] = pipe["x"] - pipe_speed * dt   # 用当前难度的速度移动
        if not pipe["passed"] and pipe["x"] + PIPE_WIDTH / 2 < BIRD_X:
            pipe["passed"] = True
            score = score + 1

    # 检查碰撞
    if check_collisions():
        game_over = True
        best_score = max(best_score, score)


# === 画管道 ===
def draw_pipe(pipe):
    x = int(pipe["x"])
    gap_y = pipe["gap_y"]
    gap_size = pipe["gap_size"]
    top_height = int(gap_y - gap_size / 2)
    if top_height > 0:
        screen.draw.filled_rect(Rect(x, 0, PIPE_WIDTH, top_height), PIPE_COLOR)
        screen.draw.rect(Rect(x, 0, PIPE_WIDTH, top_height), PIPE_EDGE)
    bottom_y = int(gap_y + gap_size / 2)
    bottom_height = GROUND_Y - bottom_y
    if bottom_height > 0:
        screen.draw.filled_rect(Rect(x, bottom_y, PIPE_WIDTH, bottom_height), PIPE_COLOR)
        screen.draw.rect(Rect(x, bottom_y, PIPE_WIDTH, bottom_height), PIPE_EDGE)


# === 画画面 ===
def draw():
    screen.clear()

    # 画天空
    screen.draw.filled_rect(Rect(0, 0, WIDTH, HEIGHT // 2), SKY_TOP)
    screen.draw.filled_rect(Rect(0, HEIGHT // 2, WIDTH, HEIGHT // 2), SKY_BOTTOM)

    # 画管道
    for pipe in pipes:
        draw_pipe(pipe)

    # 画小鸟
    bird_img = images.fly_1
    left = BIRD_X - bird_img.get_width() // 2
    top = int(BIRD_Y) - bird_img.get_height() // 2
    screen.blit(bird_img, (left, top))

    # 画地面
    screen.draw.filled_rect(Rect(0, GROUND_Y, WIDTH, GROUND_HEIGHT), GROUND_COLOR)

    # 显示分数
    screen.draw.text(
        f"Score: {score}",
        topleft=(18, 20),
        fontsize=46,
        color=WHITE,
        owidth=1.2,
        ocolor=TEXT_DARK,
    )

    # 游戏结束结算画面
    if game_over:
        panel = Rect(60, 155, WIDTH - 120, 280)
        screen.draw.filled_rect(panel, (248, 244, 226))
        screen.draw.rect(panel, (176, 157, 118))

        screen.draw.text("GAME OVER", center=(WIDTH // 2, 220), fontsize=60, color=TEXT_DARK)
        screen.draw.text(f"Score: {score}", center=(WIDTH // 2, 285), fontsize=42, color=TEXT_DARK)
        screen.draw.text(f"Best: {best_score}", center=(WIDTH // 2, 335), fontsize=34, color=TEXT_DARK)


# === 启动游戏 ===
if __name__ == "__main__":
    import pgzrun
    pgzrun.go()
