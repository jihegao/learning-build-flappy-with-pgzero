import math
import random

from pygame import Rect

from config import *

def clamp(value, low, high):
    return max(low, min(high, value))


def current_difficulty():
    pipe_speed = PIPE_SPEED_BASE
    pipe_interval = PIPE_INTERVAL_BASE
    gap_size = GAP_SIZE_BASE

    if score >= TIER_2_SCORE:
        pipe_speed += 10
        gap_size -= 10

    if score >= TIER_3_SCORE:
        pipe_speed += 10
        pipe_interval -= 0.1

    pipe_speed = clamp(pipe_speed, PIPE_SPEED_BASE, PIPE_SPEED_MAX)
    gap_size = max(gap_size, GAP_SIZE_MIN)
    return pipe_speed, pipe_interval, gap_size


def reset_game_data():
    global bird_x, bird_y, bird_vy, bird_angle
    global pipes, pipe_spawn_timer, play_elapsed, score, ground_scroll
    global bird_flapping, flap_anim_timer

    bird_x = BIRD_X
    bird_y = BIRD_START_Y
    bird_vy = 0.0
    bird_angle = 0.0
    bird_flapping = False
    flap_anim_timer = 0.0

    score = 0
    pipes = []
    pipe_spawn_timer = 0.0
    play_elapsed = 0.0
    ground_scroll = 0.0


def start_game():
    global state
    reset_game_data()
    state = PLAYING


def end_game():
    global state, best_score
    state = GAME_OVER
    best_score = max(best_score, score)


def get_bird_rect():
    return Rect(
        int(bird_x - BIRD_COLLISION_W // 2),
        int(bird_y - BIRD_COLLISION_H // 2),
        BIRD_COLLISION_W,
        BIRD_COLLISION_H,
    )


def spawn_pipe_pair():
    _, _, gap_size = current_difficulty()

    if pipes:
        last_gap_y = pipes[-1]["gap_y"]
        next_gap = random.randint(GAP_CENTER_MIN, GAP_CENTER_MAX)
        next_gap = clamp(next_gap, last_gap_y - MAX_GAP_CENTER_DELTA, last_gap_y + MAX_GAP_CENTER_DELTA)
        gap_y = int(clamp(next_gap, GAP_CENTER_MIN, GAP_CENTER_MAX))
    else:
        gap_y = random.randint(GAP_CENTER_MIN, GAP_CENTER_MAX)

    pipes.append(
        {
            "x": float(WIDTH + 40),
            "gap_y": float(gap_y),
            "gap_size": float(gap_size),
            "passed": False,
        }
    )


def trigger_flap():
    global bird_vy, bird_flapping, flap_anim_timer
    bird_vy = FLAP_VELOCITY
    bird_flapping = True
    flap_anim_timer = FLAP_ANIM_DURATION


def update_bird(dt):
    global bird_y, bird_vy, bird_angle

    bird_vy += GRAVITY * dt
    bird_vy = clamp(bird_vy, MAX_RISE_SPEED, MAX_FALL_SPEED)
    bird_y += bird_vy * dt

    if bird_y - BIRD_COLLISION_H // 2 <= 0:
        bird_y = BIRD_COLLISION_H // 2
        bird_vy = max(0.0, bird_vy)

    # -25deg while rising and up to 75deg while falling.
    t = (bird_vy - FLAP_VELOCITY) / (MAX_FALL_SPEED - FLAP_VELOCITY)
    t = clamp(t, 0.0, 1.0)
    bird_angle = -25 + t * 100


def update_pipes(dt):
    global pipes, pipe_spawn_timer, play_elapsed, score

    pipe_speed, pipe_interval, _ = current_difficulty()

    play_elapsed += dt
    if play_elapsed >= 1.0 and len(pipes) < MAX_PIPE_PAIRS:
        pipe_spawn_timer += dt
        if pipe_spawn_timer >= pipe_interval:
            pipe_spawn_timer -= pipe_interval
            spawn_pipe_pair()

    for p in pipes:
        p["x"] -= pipe_speed * dt

        if (not p["passed"]) and p["x"] + PIPE_WIDTH / 2 < bird_x:
            p["passed"] = True
            score += 1

    pipes = [p for p in pipes if p["x"] + PIPE_WIDTH > -OFFSCREEN_RECYCLE_PADDING]


def pipe_rects(pipe):
    x = int(pipe["x"])
    gap_y = pipe["gap_y"]
    gap_size = pipe["gap_size"]

    top_h = int(max(0, gap_y - gap_size / 2))
    bottom_y = int(gap_y + gap_size / 2)
    bottom_h = int(max(0, GROUND_Y - bottom_y))

    top = Rect(x, 0, PIPE_WIDTH, top_h)
    bottom = Rect(x, bottom_y, PIPE_WIDTH, bottom_h)
    return top, bottom


def check_collisions():
    bird = get_bird_rect()

    if bird.bottom >= GROUND_Y:
        return True

    for pipe in pipes:
        top, bottom = pipe_rects(pipe)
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
        pipe_speed, _, _ = current_difficulty()
        ground_scroll = (ground_scroll + pipe_speed * dt) % 64

        if check_collisions():
            end_game()


def draw_sky():
    # Two large bands produce a simple vertical gradient-like background.
    screen.draw.filled_rect(Rect(0, 0, WIDTH, HEIGHT // 2), SKY_TOP)
    screen.draw.filled_rect(Rect(0, HEIGHT // 2, WIDTH, HEIGHT // 2), SKY_BOTTOM)

    horizon = GROUND_Y - 70
    screen.draw.filled_rect(Rect(0, horizon, WIDTH, 70), MOUNTAIN)


def draw_ground():
    screen.draw.filled_rect(Rect(0, GROUND_Y, WIDTH, GROUND_HEIGHT), GROUND_COLOR)

    stripe_w = 64
    x = -int(ground_scroll)
    while x < WIDTH + stripe_w:
        screen.draw.filled_rect(Rect(x, GROUND_Y + 55, stripe_w - 10, 45), GROUND_SHADE)
        x += stripe_w


def draw_pipe(pipe):
    top, bottom = pipe_rects(pipe)

    if top.height > 0:
        screen.draw.filled_rect(top, PIPE_COLOR)
        screen.draw.rect(top, PIPE_EDGE)

    if bottom.height > 0:
        screen.draw.filled_rect(bottom, PIPE_COLOR)
        screen.draw.rect(bottom, PIPE_EDGE)


def draw_bird(y_offset=0.0):
    img = images.fly_2 if bird_flapping else images.fly_1
    cx = int(bird_x)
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
    title = "FLAPPY BIRD"
    tip1 = "Press SPACE or Left Click"
    tip2 = "Fly through gaps and avoid pipes"

    screen.draw.text(title, center=(WIDTH // 2, 170), fontsize=72, color=WHITE, owidth=1.4, ocolor=TEXT_DARK)
    screen.draw.text(tip1, center=(WIDTH // 2, 255), fontsize=34, color=WHITE, owidth=1.2, ocolor=TEXT_DARK)
    screen.draw.text(tip2, center=(WIDTH // 2, 295), fontsize=30, color=WHITE, owidth=1.0, ocolor=TEXT_DARK)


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
        idle_offset = math.sin(world_time * 2.4) * 7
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
    try:
        import pgzrun
    except Exception:
        print("Please run this with pgzero (pgzrun), or install it: pip install pgzero")
    else:
        pgzrun.go()
