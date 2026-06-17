"""
Flappy Bird 完整版

这是 8 节课学完后的最终版本。
包含所有功能：小鸟飞行、重力、管道、碰撞、计分、难度递增、重新开始。

运行方法：pgzrun final_game.py
"""

import random

# === 窗口大小 ===
WIDTH = 480
HEIGHT = 640
TITLE = "Flappy Bird"

# === 地面位置 ===
GROUND_HEIGHT = 100
GROUND_Y = HEIGHT - GROUND_HEIGHT

# === 颜色 ===
SKY_TOP = (118, 198, 255)
SKY_BOTTOM = (209, 237, 255)
MOUNTAIN = (166, 208, 168)
GROUND_COLOR = (225, 196, 124)
GROUND_SHADE = (192, 158, 92)
PIPE_COLOR = (94, 184, 86)
PIPE_EDGE = (66, 138, 61)
TEXT_DARK = (52, 64, 78)
WHITE = (255, 255, 255)

# === 游戏状态 ===
START = "START"
PLAYING = "PLAYING"
GAME_OVER = "GAME_OVER"
state = START

# === 小鸟 ===
BIRD_X = 140
BIRD_START_Y = int(HEIGHT * 0.45)
bird_y = BIRD_START_Y
bird_vy = 0.0
bird_flapping = False
flap_anim_timer = 0.0
FLAP_VELOCITY = -360.0
GRAVITY = 1600.0
MAX_FALL_SPEED = 520.0
MAX_RISE_SPEED = -420.0
COLLISION_W = 34
COLLISION_H = 24
FLAP_ANIM_DURATION = 0.2

# === 管道参数 ===
PIPE_WIDTH = 72
PIPE_SPEED_BASE = 150.0
PIPE_SPEED_MAX = 190.0
PIPE_INTERVAL_BASE = 1.35
GAP_SIZE_BASE = 170
GAP_SIZE_MIN = 145
GAP_CENTER_MIN = 180
GAP_CENTER_MAX = 440
MAX_PIPE_PAIRS = 4
MAX_GAP_CENTER_DELTA = 120
OFFSCREEN_RECYCLE_PADDING = 80

# === 难度 ===
TIER_2_SCORE = 10
TIER_3_SCORE = 20

# === 运行时数据 ===
pipes = []
pipe_timer = 0.0
play_elapsed = 0.0
score = 0
best_score = 0
world_time = 0.0
ground_scroll = 0.0


def clamp(value, low, high):
    return max(low, min(high, value))


def get_difficulty(current_score):
    pipe_speed = PIPE_SPEED_BASE
    pipe_interval = PIPE_INTERVAL_BASE
    gap_size = GAP_SIZE_BASE
    if current_score >= TIER_2_SCORE:
        pipe_speed += 10
        gap_size -= 10
    if current_score >= TIER_3_SCORE:
        pipe_speed += 10
        pipe_interval -= 0.1
    pipe_speed = clamp(pipe_speed, PIPE_SPEED_BASE, PIPE_SPEED_MAX)
    gap_size = max(gap_size, GAP_SIZE_MIN)
    return pipe_speed, pipe_interval, gap_size


def reset_game():
    global bird_y, bird_vy, bird_flapping, flap_anim_timer
    global pipes, pipe_timer, play_elapsed, score, ground_scroll
    bird_y = BIRD_START_Y
    bird_vy = 0.0
    bird_flapping = False
    flap_anim_timer = 0.0
    score = 0
    pipes = []
    pipe_timer = 0.0
    play_elapsed = 0.0
    ground_scroll = 0.0


def start_game():
    global state
    reset_game()
    state = PLAYING


def end_game():
    global state, best_score
    state = GAME_OVER
    best_score = max(best_score, score)


def get_bird_rect():
    return Rect(
        int(BIRD_X - COLLISION_W // 2),
        int(bird_y - COLLISION_H // 2),
        COLLISION_W,
        COLLISION_H,
    )


def spawn_pipe():
    _, _, gap_size = get_difficulty(score)
    if pipes:
        last_gap_y = pipes[-1]["gap_y"]
        next_gap = random.randint(GAP_CENTER_MIN, GAP_CENTER_MAX)
        next_gap = clamp(next_gap, last_gap_y - MAX_GAP_CENTER_DELTA, last_gap_y + MAX_GAP_CENTER_DELTA)
        gap_y = int(clamp(next_gap, GAP_CENTER_MIN, GAP_CENTER_MAX))
    else:
        gap_y = random.randint(GAP_CENTER_MIN, GAP_CENTER_MAX)
    pipes.append({
        "x": float(WIDTH + 40),
        "gap_y": float(gap_y),
        "gap_size": float(gap_size),
        "passed": False,
    })


def trigger_flap():
    global bird_vy, bird_flapping, flap_anim_timer
    bird_vy = FLAP_VELOCITY
    bird_flapping = True
    flap_anim_timer = FLAP_ANIM_DURATION


def update_bird(dt):
    global bird_y, bird_vy
    bird_vy += GRAVITY * dt
    bird_vy = clamp(bird_vy, MAX_RISE_SPEED, MAX_FALL_SPEED)
    bird_y += bird_vy * dt
    if bird_y - COLLISION_H // 2 <= 0:
        bird_y = COLLISION_H // 2
        bird_vy = max(0.0, bird_vy)


def update_pipes(dt):
    global pipes, pipe_timer, play_elapsed, score
    pipe_speed, pipe_interval, _ = get_difficulty(score)
    play_elapsed += dt
    if play_elapsed >= 1.0 and len(pipes) < MAX_PIPE_PAIRS:
        pipe_timer += dt
        if pipe_timer >= pipe_interval:
            pipe_timer -= pipe_interval
            spawn_pipe()
    for p in pipes:
        p["x"] -= pipe_speed * dt
        if not p["passed"] and p["x"] + PIPE_WIDTH / 2 < BIRD_X:
            p["passed"] = True
            score += 1
    pipes = [p for p in pipes if p["x"] + PIPE_WIDTH > -OFFSCREEN_RECYCLE_PADDING]


def get_pipe_rects(pipe):
    x = int(pipe["x"])
    gap_y = pipe["gap_y"]
    gap_size = pipe["gap_size"]
    top_h = int(max(0, gap_y - gap_size / 2))
    bottom_y = int(gap_y + gap_size / 2)
    bottom_h = int(max(0, GROUND_Y - bottom_y))
    return Rect(x, 0, PIPE_WIDTH, top_h), Rect(x, bottom_y, PIPE_WIDTH, bottom_h)


def check_collisions():
    bird = get_bird_rect()
    if bird.bottom >= GROUND_Y:
        return True
    for pipe in pipes:
        top, bottom = get_pipe_rects(pipe)
        if bird.colliderect(top) or bird.colliderect(bottom):
            return True
    return False


def update(dt):
    global world_time, ground_scroll, bird_flapping, flap_anim_timer
    world_time += dt
    if flap_anim_timer > 0:
        flap_anim_timer -= dt
        if flap_anim_timer <= 0:
            bird_flapping = False
    if state == PLAYING:
        update_bird(dt)
        update_pipes(dt)
        pipe_speed, _, _ = get_difficulty(score)
        ground_scroll = (ground_scroll + pipe_speed * dt) % 64
        if check_collisions():
            end_game()


def draw_sky():
    screen.draw.filled_rect(Rect(0, 0, WIDTH, HEIGHT // 2), SKY_TOP)
    screen.draw.filled_rect(Rect(0, HEIGHT // 2, WIDTH, HEIGHT // 2), SKY_BOTTOM)
    screen.draw.filled_rect(Rect(0, GROUND_Y - 70, WIDTH, 70), MOUNTAIN)


def draw_ground():
    screen.draw.filled_rect(Rect(0, GROUND_Y, WIDTH, GROUND_HEIGHT), GROUND_COLOR)
    stripe_w = 64
    x = -int(ground_scroll)
    while x < WIDTH + stripe_w:
        screen.draw.filled_rect(Rect(x, GROUND_Y + 55, stripe_w - 10, 45), GROUND_SHADE)
        x += stripe_w


def draw_pipe(pipe):
    top, bottom = get_pipe_rects(pipe)
    if top.height > 0:
        screen.draw.filled_rect(top, PIPE_COLOR)
        screen.draw.rect(top, PIPE_EDGE)
    if bottom.height > 0:
        screen.draw.filled_rect(bottom, PIPE_COLOR)
        screen.draw.rect(bottom, PIPE_EDGE)


def draw_bird(y_offset=0.0):
    img = images.fly_2 if bird_flapping else images.fly_1
    cx = int(BIRD_X)
    cy = int(bird_y + y_offset)
    screen.blit(img, (cx - img.get_width() // 2, cy - img.get_height() // 2))


def draw_hud():
    screen.draw.text(
        f"Score: {score}",
        topleft=(18, 20),
        fontsize=46,
        color=WHITE,
        owidth=1.2,
        ocolor=TEXT_DARK,
    )


def draw_start_overlay():
    screen.draw.text("FLAPPY BIRD", center=(WIDTH // 2, 170), fontsize=72, color=WHITE, owidth=1.4, ocolor=TEXT_DARK)
    screen.draw.text("Press SPACE or Click", center=(WIDTH // 2, 255), fontsize=34, color=WHITE, owidth=1.2, ocolor=TEXT_DARK)
    screen.draw.text("Fly through gaps!", center=(WIDTH // 2, 295), fontsize=30, color=WHITE, owidth=1.0, ocolor=TEXT_DARK)


def draw_game_over_overlay():
    panel = Rect(60, 155, WIDTH - 120, 280)
    screen.draw.filled_rect(panel, (248, 244, 226))
    screen.draw.rect(panel, (176, 157, 118))
    screen.draw.text("GAME OVER", center=(WIDTH // 2, 220), fontsize=60, color=TEXT_DARK)
    screen.draw.text(f"Score: {score}", center=(WIDTH // 2, 285), fontsize=42, color=TEXT_DARK)
    screen.draw.text(f"Best: {best_score}", center=(WIDTH // 2, 335), fontsize=34, color=TEXT_DARK)
    screen.draw.text("Press SPACE to restart", center=(WIDTH // 2, 395), fontsize=28, color=TEXT_DARK)


def draw():
    screen.clear()
    draw_sky()
    for p in pipes:
        draw_pipe(p)
    if state == START:
        idle_offset = (world_time * 2.4 % 6.28) * 7 - 3.5
        draw_bird(idle_offset)
        draw_start_overlay()
    else:
        draw_bird()
        draw_hud()
        if state == GAME_OVER:
            draw_game_over_overlay()
    draw_ground()


def on_key_down(key):
    if key == keys.ESCAPE:
        raise SystemExit
    if key == keys.SPACE:
        if state == PLAYING:
            trigger_flap()
        else:
            start_game()


def on_mouse_down(button):
    if button != mouse.LEFT:
        return
    if state == PLAYING:
        trigger_flap()
    else:
        start_game()


if __name__ == "__main__":
    import pgzrun
    pgzrun.go()
