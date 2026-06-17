"""
第 1 课：画背景

目标：用 pgzero 画出天空和地面
新概念：draw() 函数、颜色

运行方法：pgzrun lesson_01_画背景.py

课后挑战：
  1. 试着改 SKY_TOP 和 SKY_BOTTOM 的数字，看看颜色怎么变
  2. 在天空和地面之间加一条绿色的"远山"色带
"""

# === 窗口大小 ===
# 【新概念】变量：就像一个贴了标签的盒子，可以装数字
WIDTH = 480           # 窗口宽度（从左到右 480 个像素）
HEIGHT = 640          # 窗口高度（从上到下 640 个像素）
TITLE = "第 1 课：画背景"

# === 地面位置 ===
GROUND_HEIGHT = 100   # 地面高度（从下往上 100 个像素）
GROUND_Y = HEIGHT - GROUND_HEIGHT   # 地面的顶部位置（从顶部算起）

# === 颜色 ===
# 【新概念】颜色三元组：(红, 绿, 蓝)，每个数字 0~255
# 数字越大，那个颜色越亮
SKY_TOP = (118, 198, 255)       # 天空上半部分：浅蓝色
SKY_BOTTOM = (209, 237, 255)    # 天空下半部分：更浅的蓝色
GROUND_COLOR = (225, 196, 124)  # 地面：土黄色
GROUND_SHADE = (192, 158, 92)   # 地面条纹：深一点的土黄色


# === 画画面 ===
# pgzero 会自动反复调用 draw() 来画画面
def draw():
    screen.clear()   # 先清空屏幕

    # 画天空上半部分
    screen.draw.filled_rect(
        Rect(0, 0, WIDTH, HEIGHT // 2),   # 从左上角开始，占窗口上半部分
        SKY_TOP
    )

    # 画天空下半部分
    screen.draw.filled_rect(
        Rect(0, HEIGHT // 2, WIDTH, HEIGHT // 2),   # 从中间开始，占窗口下半部分
        SKY_BOTTOM
    )

    # 画地面
    screen.draw.filled_rect(
        Rect(0, GROUND_Y, WIDTH, GROUND_HEIGHT),   # 从 GROUND_Y 开始，高度 100
        GROUND_COLOR
    )


# === 启动游戏 ===
# 这两行让 pgzero 开始运行
if __name__ == "__main__":
    import pgzrun
    pgzrun.go()
