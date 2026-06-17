"""
第 3 课：让小鸟飞

目标：按空格键让小鸟向上飞
新概念：条件判断（if）、速度变量、on_key_down 事件

运行方法：pgzrun lesson_03_让小鸟飞.py

课后挑战：
  1. 改 FLAP_VELOCITY 的数字，让小鸟飞得更高或更低
  2. 试试加一个 MAX_RISE_SPEED，限制小鸟不能飞太快
"""

# === 窗口大小 ===
WIDTH = 480
HEIGHT = 640
TITLE = "第 3 课：让小鸟飞"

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

# === 小鸟速度 ===
# 【新概念】速度变量：正数表示向下，负数表示向上
bird_vy = 0           # 一开始小鸟不动，速度是 0
FLAP_VELOCITY = -360  # 拍翅膀时的速度（负数 = 向上飞）


# === 小鸟往上飞 ===
# 【新概念】on_key_down：当有人按下键盘时，pgzero 会自动调用这个函数
# 【新概念】条件判断：如果...就...
def on_key_down(key):
    global bird_vy   # 告诉 Python：我要修改外面的 bird_vy 变量

    if key == keys.SPACE:       # 如果按下了空格键
        bird_vy = FLAP_VELOCITY # 让小鸟获得一个向上的速度


# === 更新画面 ===
# 【新概念】update(dt)：pgzero 每秒钟会调用这个函数大约 60 次
# dt 是两次调用之间的时间间隔（很短，大约 0.016 秒）
def update(dt):
    global bird_vy, BIRD_Y

    # 根据速度移动小鸟
    # 速度是负数 → 小鸟往上移；速度是正数 → 小鸟往下移
    BIRD_Y = BIRD_Y + bird_vy * dt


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
