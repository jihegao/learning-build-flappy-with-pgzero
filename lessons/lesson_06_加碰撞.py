"""
第 6 课：加碰撞

目标：小鸟撞到管道或地面时游戏结束
新概念：函数（封装逻辑）、Rect 矩形碰撞检测

运行方法：pgzrun lesson_06_加碰撞.py

课后挑战：
  1. 改 COLLISION_W 和 COLLISION_H，感受"宽松判定"和"严格判定"
  2. 加一个"重新开始"功能：按 R 键重置游戏
"""

import random

# === 窗口大小 ===
WIDTH = 480
HEIGHT = 640
TITLE = "第 6 课：加碰撞"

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

# === 碰撞盒 ===
# 小鸟的碰撞盒比图片小一点，这样玩起来更公平
COLLISION_W = 34      # 碰撞盒宽度
COLLISION_H = 24      # 碰撞盒高度

# === 管道参数 ===
PIPE_WIDTH = 72
PIPE_SPEED = 150.0
PIPE_INTERVAL = 1.35
GAP_SIZE = 170
GAP_CENTER_MIN = 180
GAP_CENTER_MAX = 440

pipes = []
pipe_timer = 0.0

# === 游戏状态 ===
# 【新概念】用变量记录游戏是"正在玩"还是"结束了"
game_over = False


# === 小鸟往上飞 ===
def on_key_down(key):
    global bird_vy, game_over
    if key == keys.SPACE and not game_over:   # 只有游戏没结束时才能飞
        bird_vy = FLAP_VELOCITY


# === 生成管道 ===
def spawn_pipe():
    gap_y = random.randint(GAP_CENTER_MIN, GAP_CENTER_MAX)
    pipes.append({
        "x": WIDTH + 40,
        "gap_y": gap_y,
        "gap_size": GAP_SIZE,
    })


# === 获取小鸟的碰撞矩形 ===
# 【新概念】函数：把一段代码打包成一个工具，需要时调用
def get_bird_rect():
    return Rect(
        int(BIRD_X - COLLISION_W // 2),
        int(BIRD_Y - COLLISION_H // 2),
        COLLISION_W,
        COLLISION_H,
    )


# === 获取管道的两个矩形（上管道和下管道）===
def get_pipe_rects(pipe):
    x = int(pipe["x"])
    gap_y = pipe["gap_y"]
    gap_size = pipe["gap_size"]

    top_h = int(gap_y - gap_size / 2)
    bottom_y = int(gap_y + gap_size / 2)
    bottom_h = GROUND_Y - bottom_y

    top_rect = Rect(x, 0, PIPE_WIDTH, max(0, top_h))
    bottom_rect = Rect(x, bottom_y, PIPE_WIDTH, max(0, bottom_h))
    return top_rect, bottom_rect


# === 检查碰撞 ===
def check_collisions():
    bird = get_bird_rect()

    # 碰到地面
    if bird.bottom >= GROUND_Y:
        return True

    # 碰到管道
    for pipe in pipes:
        top, bottom = get_pipe_rects(pipe)
        # 【新概念】colliderect：检查两个矩形是否重叠
        if bird.colliderect(top) or bird.colliderect(bottom):
            return True

    return False


# === 更新画面 ===
def update(dt):
    global bird_vy, BIRD_Y, pipe_timer, game_over

    if game_over:
        return   # 游戏结束了，不再更新

    # 小鸟物理
    bird_vy = bird_vy + GRAVITY * dt
    BIRD_Y = BIRD_Y + bird_vy * dt
    if BIRD_Y < 0:
        BIRD_Y = 0
        bird_vy = 0

    # 定时生成管道
    pipe_timer = pipe_timer + dt
    if pipe_timer >= PIPE_INTERVAL:
        pipe_timer = 0
        spawn_pipe()

    # 移动管道
    for pipe in pipes:
        pipe["x"] = pipe["x"] - PIPE_SPEED * dt

    # 检查碰撞
    if check_collisions():
        game_over = True


# === 画一根管道 ===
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

    # 画所有管道
    for pipe in pipes:
        draw_pipe(pipe)

    # 画小鸟
    bird_img = images.fly_1
    left = BIRD_X - bird_img.get_width() // 2
    top = int(BIRD_Y) - bird_img.get_height() // 2
    screen.blit(bird_img, (left, top))

    # 画地面
    screen.draw.filled_rect(Rect(0, GROUND_Y, WIDTH, GROUND_HEIGHT), GROUND_COLOR)

    # 游戏结束时显示提示
    if game_over:
        screen.draw.text(
            "GAME OVER",
            center=(WIDTH // 2, HEIGHT // 2),
            fontsize=60,
            color=WHITE,
            owidth=1.4,
            ocolor=TEXT_DARK,
        )


# === 启动游戏 ===
if __name__ == "__main__":
    import pgzrun
    pgzrun.go()
