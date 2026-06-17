"""
第 5 课：加管道

目标：管道从右边生成，向左移动
新概念：列表、for 循环、随机数、字典

运行方法：pgzrun lesson_05_加管道.py

课后挑战：
  1. 改 PIPE_INTERVAL 的数字，让管道生成得更频繁或更稀疏
  2. 改 GAP_SIZE 的数字，让缝隙变大（更容易）或变小（更难）
"""

import random

# === 窗口大小 ===
WIDTH = 480
HEIGHT = 640
TITLE = "第 5 课：加管道"

# === 地面位置 ===
GROUND_HEIGHT = 100
GROUND_Y = HEIGHT - GROUND_HEIGHT

# === 颜色 ===
SKY_TOP = (118, 198, 255)
SKY_BOTTOM = (209, 237, 255)
GROUND_COLOR = (225, 196, 124)
GROUND_SHADE = (192, 158, 92)
PIPE_COLOR = (94, 184, 86)      # 管道颜色：绿色
PIPE_EDGE = (66, 138, 61)       # 管道边框：深绿色

# === 小鸟 ===
BIRD_X = 140
BIRD_Y = 288
bird_vy = 0.0
FLAP_VELOCITY = -360.0
GRAVITY = 1600.0

# === 管道参数 ===
PIPE_WIDTH = 72              # 管道宽度
PIPE_SPEED = 150.0           # 管道向左移动的速度
PIPE_INTERVAL = 1.35         # 每隔多少秒生成一组新管道
GAP_SIZE = 170               # 上下管道之间的缝隙高度
GAP_CENTER_MIN = 180         # 缝隙中心最低位置
GAP_CENTER_MAX = 440         # 缝隙中心最高位置

# === 管道列表 ===
# 【新概念】列表：一排盒子，每个盒子里装一根管道的信息
# 【新概念】字典：一个有很多标签的盒子
# 每根管道是一个字典，有 x（位置）、gap_y（缝隙中心）、gap_size（缝隙大小）
pipes = []
pipe_timer = 0.0   # 计时器，用来决定什么时候生成新管道


# === 小鸟往上飞 ===
def on_key_down(key):
    global bird_vy
    if key == keys.SPACE:
        bird_vy = FLAP_VELOCITY


# === 生成一组新管道 ===
def spawn_pipe():
    # 【新概念】random.randint：随机选一个整数
    gap_y = random.randint(GAP_CENTER_MIN, GAP_CENTER_MAX)   # 随机决定缝隙中心在哪

    # 把新管道加到列表末尾
    pipes.append({
        "x": WIDTH + 40,        # 从屏幕右边外面开始
        "gap_y": gap_y,         # 缝隙中心位置
        "gap_size": GAP_SIZE,   # 缝隙高度
    })


# === 更新画面 ===
def update(dt):
    global bird_vy, BIRD_Y, pipe_timer

    # 小鸟物理
    bird_vy = bird_vy + GRAVITY * dt
    BIRD_Y = BIRD_Y + bird_vy * dt
    if BIRD_Y < 0:
        BIRD_Y = 0
        bird_vy = 0

    # === 定时生成管道 ===
    pipe_timer = pipe_timer + dt
    if pipe_timer >= PIPE_INTERVAL:       # 如果过了 1.35 秒
        pipe_timer = 0                    # 重置计时器
        spawn_pipe()                      # 生成一组新管道

    # === 移动管道 ===
    # 【新概念】for 循环：对列表里的每一根管道做同样的事
    for pipe in pipes:
        pipe["x"] = pipe["x"] - PIPE_SPEED * dt   # 每根管道向左移动


# === 画一根管道 ===
def draw_pipe(pipe):
    x = int(pipe["x"])
    gap_y = pipe["gap_y"]
    gap_size = pipe["gap_size"]

    # 上管道：从屏幕顶部到缝隙上方
    top_height = int(gap_y - gap_size / 2)
    if top_height > 0:
        screen.draw.filled_rect(Rect(x, 0, PIPE_WIDTH, top_height), PIPE_COLOR)
        screen.draw.rect(Rect(x, 0, PIPE_WIDTH, top_height), PIPE_EDGE)

    # 下管道：从缝隙下方到地面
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

    # 画地面（最后画，盖住管道底部）
    screen.draw.filled_rect(Rect(0, GROUND_Y, WIDTH, GROUND_HEIGHT), GROUND_COLOR)


# === 启动游戏 ===
if __name__ == "__main__":
    import pgzrun
    pgzrun.go()
