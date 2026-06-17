"""
第 2 课：加小鸟

目标：在画面上显示小鸟图片
新概念：变量（位置）、screen.blit 加载图片

运行方法：pgzrun lesson_02_加小鸟.py

课后挑战：
  1. 改 BIRD_X 和 BIRD_Y 的数字，把小鸟放到不同位置
  2. 把 images.fly_1 换成 images.fly_2，看看小鸟长什么样
"""

# === 窗口大小 ===
WIDTH = 480
HEIGHT = 640
TITLE = "第 2 课：加小鸟"

# === 地面位置 ===
GROUND_HEIGHT = 100
GROUND_Y = HEIGHT - GROUND_HEIGHT

# === 颜色 ===
SKY_TOP = (118, 198, 255)
SKY_BOTTOM = (209, 237, 255)
GROUND_COLOR = (225, 196, 124)
GROUND_SHADE = (192, 158, 92)

# === 小鸟位置 ===
# 【新概念】变量：就像一个贴了标签的盒子
# bird_x 装的是小鸟的左右位置，bird_y 装的是上下位置
BIRD_X = 140          # 小鸟在屏幕上的左右位置（从左往右数 140 个像素）
BIRD_Y = 288          # 小鸟在屏幕上的上下位置（大约屏幕中间）


# === 画画面 ===
def draw():
    screen.clear()

    # 画天空
    screen.draw.filled_rect(Rect(0, 0, WIDTH, HEIGHT // 2), SKY_TOP)
    screen.draw.filled_rect(Rect(0, HEIGHT // 2, WIDTH, HEIGHT // 2), SKY_BOTTOM)

    # 画地面
    screen.draw.filled_rect(Rect(0, GROUND_Y, WIDTH, GROUND_HEIGHT), GROUND_COLOR)

    # === 画小鸟 ===
    # 【新概念】screen.blit：把图片贴到屏幕上
    # images.fly_1 会自动加载 images 文件夹里的 fly_1.png
    bird_img = images.fly_1

    # 计算图片左上角的位置，让小鸟的中心对准 (BIRD_X, BIRD_Y)
    left = BIRD_X - bird_img.get_width() // 2     # 往左移半个图片宽度
    top = BIRD_Y - bird_img.get_height() // 2     # 往上移半个图片高度

    screen.blit(bird_img, (left, top))   # 把小鸟图片贴到屏幕上


# === 启动游戏 ===
if __name__ == "__main__":
    import pgzrun
    pgzrun.go()
