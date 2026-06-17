"""
第 4 课：加重力

目标：小鸟受重力影响会自然下落
新概念：加速度、速度累加、边界检测

运行方法：pgzrun lesson_04_加重力.py

课后挑战：
  1. 改 GRAVITY 的数字，试试"月球重力"（小数字）和"超重"（大数字）
  2. 加一个 MAX_FALL_SPEED，限制小鸟不能掉太快
"""

# === 窗口大小 ===
WIDTH = 480
HEIGHT = 640
TITLE = "第 4 课：加重力"

# === 地面位置 ===
GROUND_HEIGHT = 100
GROUND_Y = HEIGHT - GROUND_HEIGHT

# === 颜色 ===
SKY_TOP = (118, 198, 255)
SKY_BOTTOM = (209, 237, 255)
GROUND_COLOR = (225, 196, 124)
GROUND_SHADE = (192, 158, 92)

# === 小鸟 ===
BIRD_X = 140
BIRD_Y = 288

# === 小鸟速度和重力 ===
bird_vy = 0.0
FLAP_VELOCITY = -360.0    # 拍翅膀的速度（向上）

# 【新概念】加速度：让速度慢慢变化
# 重力是向下的加速度，让小鸟的速度越来越正（越来越快地往下掉）
GRAVITY = 1600.0          # 重力大小（数字越大，掉得越快）


# === 小鸟往上飞 ===
def on_key_down(key):
    global bird_vy

    if key == keys.SPACE:
        bird_vy = FLAP_VELOCITY


# === 更新画面 ===
def update(dt):
    global bird_vy, BIRD_Y

    # 【新概念】速度累加：每过一小段时间，速度就变快一点
    # 重力让小鸟的速度越来越正（往下掉得越来越快）
    bird_vy = bird_vy + GRAVITY * dt

    # 根据速度移动小鸟
    BIRD_Y = BIRD_Y + bird_vy * dt

    # === 边界检测 ===
    # 【新概念】条件判断：如果小鸟飞出屏幕顶部，就把它拉回来
    if BIRD_Y < 0:
        BIRD_Y = 0
        bird_vy = 0   # 碰到顶部时速度清零


# === 画画面 ===
def draw():
    screen.clear()

    # 画天空
    screen.draw.filled_rect(Rect(0, 0, WIDTH, HEIGHT // 2), SKY_TOP)
    screen.draw.filled_rect(Rect(0, HEIGHT // 2, WIDTH, HEIGHT // 2), SKY_BOTTOM)

    # 画地面
    screen.draw.filled_rect(Rect(0, GROUND_Y, WIDTH, GROUND_HEIGHT), GROUND_COLOR)

    # 画小鸟
    bird_img = images.fly_1
    left = BIRD_X - bird_img.get_width() // 2
    top = int(BIRD_Y) - bird_img.get_height() // 2
    screen.blit(bird_img, (left, top))


# === 启动游戏 ===
if __name__ == "__main__":
    import pgzrun
    pgzrun.go()
