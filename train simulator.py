import pygame
import math
import random
import sys

pygame.init()
WIDTH, HEIGHT = 1280, 720
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Train Simulator 2D")
clock = pygame.time.Clock()
font = pygame.font.SysFont("arial", 22, bold=True)
btn_font = pygame.font.SysFont("arial", 16, bold=True)
speedo_font = pygame.font.SysFont("arial", 11, bold=True)

current_speed = 0.0
target_speed = 0.0
MAX_SPEED = 9.99e109
MAX_SPEED_STR = "99999999999e9999999"
distance_km = 0.0
emergency_brake = False
in_stratosphere = False

day_time = 0.25
weathers = ["clear", "rain", "snow"]
current_weather = "clear"
weather_timer = 0.0

particles = [[random.uniform(0, WIDTH), random.uniform(0, HEIGHT), random.uniform(300, 600)] for _ in range(200)]
stars = [(random.randint(0, WIDTH), random.randint(0, 500)) for _ in range(100)]

far_mountain_offset = 0.0
near_mountain_offset = 0.0
FAR_MOUNTAIN_STEP = 320.0
NEAR_MOUNTAIN_STEP = 220.0

track_curve_offset = 0.0
curve_phase = 0.0
sleeper_offset = 0.0
train_altitude = 0.0

slider_rect = pygame.Rect(50, 650, 400, 10)
knob_x = 50.0
knob_radius = 15
dragging_slider = False
brake_btn = pygame.Rect(500, 630, 220, 50)

running = True
while running:
    dt = min(clock.tick(60) / 1000.0, 0.1)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            if math.hypot(mx - knob_x, my - 655) <= knob_radius + 5 or slider_rect.collidepoint(mx, my):
                dragging_slider = True
                emergency_brake = False
            elif brake_btn.collidepoint(mx, my):
                emergency_brake = True
                target_speed = 0.0
                knob_x = 50.0
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            dragging_slider = False

    if dragging_slider:
        mx = pygame.mouse.get_pos()[0]
        knob_x = max(50.0, min(450.0, float(mx)))
        ratio = (knob_x - 50.0) / 400.0
        target_speed = 0.0 if ratio <= 0.001 else min(MAX_SPEED, (10.0 ** (ratio * 110.0)) - 1.0)

    if emergency_brake:
        current_speed *= 0.02
        if current_speed < 1.0:
            current_speed = 0.0
            emergency_brake = False
    else:
        if current_speed < target_speed:
            current_speed = min(target_speed, current_speed + ((target_speed - current_speed) * 0.8 + 15.0) * dt)
        elif current_speed > target_speed:
            current_speed = max(target_speed, current_speed - ((current_speed - target_speed) * 0.8 + 25.0) * dt)

    distance_km += (current_speed / 3600.0) * dt
    slider_ratio = (knob_x - 50.0) / 400.0

    if slider_ratio > 0.98 and current_speed >= MAX_SPEED * 0.9:
        in_stratosphere = True
        train_altitude = min(450.0, train_altitude + 250.0 * dt)
    else:
        in_stratosphere = False
        train_altitude = max(0.0, train_altitude - 300.0 * dt)
    day_time = (day_time + 0.02 * dt) % 1.0
    sun_factor = max(0.0, math.sin(day_time * math.pi))

    weather_timer += dt
    if weather_timer > 10.0:
        weather_timer = 0.0
        current_weather = random.choice(weathers)

    visual_speed = min(current_speed, 1500.0)
    sleeper_offset = (sleeper_offset - visual_speed * dt * 2.0) % 40.0
    far_mountain_offset = (far_mountain_offset - visual_speed * dt * 0.25) % FAR_MOUNTAIN_STEP
    near_mountain_offset = (near_mountain_offset - visual_speed * dt * 0.65) % NEAR_MOUNTAIN_STEP

    if current_speed > 1.0 and not in_stratosphere:
        curve_phase += 0.6 * dt
        track_curve_offset = math.sin(curve_phase) * 25.0
    else:
        track_curve_offset *= 0.95

    space_factor = train_altitude / 450.0
    sky_r = max(0, min(255, int((100 * sun_factor + 10) * (1.0 - space_factor))))
    sky_g = max(0, min(255, int((180 * sun_factor + 15) * (1.0 - space_factor))))
    sky_b = max(0, min(255, int((255 * sun_factor + 35) * (1.0 - space_factor * 0.8))))
    screen.fill((sky_r, sky_g, sky_b))

    if sun_factor < 0.4 or space_factor > 0.3:
        for sx, sy in stars:
            pygame.draw.circle(screen, (255, 255, 255), (sx, sy), 2)

    ground_y = int(500.0 + train_altitude * 1.5)
    if ground_y < HEIGHT + 300:
        far_color = (max(0, min(255, int(65 * sun_factor + 20))), max(0, min(255, int(75 * sun_factor + 25))), max(0, min(255, int(105 * sun_factor + 40))))
        snow_color = (max(0, min(255, int(235 * sun_factor + 20))), max(0, min(255, int(240 * sun_factor + 20))), max(0, min(255, int(250 * sun_factor + 25))))
        fx = far_mountain_offset - FAR_MOUNTAIN_STEP
        while fx < WIDTH + FAR_MOUNTAIN_STEP:
            px, py, lx, rx = int(fx + FAR_MOUNTAIN_STEP * 0.5), int(ground_y - 240), int(fx - 40), int(fx + FAR_MOUNTAIN_STEP + 40)
            pygame.draw.polygon(screen, far_color, [(lx, ground_y), (px, py), (rx, ground_y)])
            pygame.draw.polygon(screen, snow_color, [(int(px - (px - lx) * 0.28), int(py + 67)), (px, py), (int(px + (rx - px) * 0.28), int(py + 67))])
            fx += FAR_MOUNTAIN_STEP

        near_color = (max(0, min(255, int(45 * sun_factor + 15))), max(0, min(255, int(65 * sun_factor + 20))), max(0, min(255, int(80 * sun_factor + 25))))
        nx = near_mountain_offset - NEAR_MOUNTAIN_STEP
        while nx < WIDTH + NEAR_MOUNTAIN_STEP:
            px, py, lx, rx = int(nx + NEAR_MOUNTAIN_STEP * 0.5), int(ground_y - 135), int(nx - 30), int(nx + NEAR_MOUNTAIN_STEP + 30)
            pygame.draw.polygon(screen, near_color, [(lx, ground_y), (px, py), (rx, ground_y)])
            nx += NEAR_MOUNTAIN_STEP

    if ground_y < HEIGHT:
        pygame.draw.rect(screen, (35, int(110 * sun_factor + 25), 35), (0, ground_y, WIDTH, HEIGHT - ground_y))
        pygame.draw.polygon(screen, (160, 160, 170), [(0, ground_y), (WIDTH, int(ground_y + track_curve_offset)), (WIDTH, int(ground_y + 12 + track_curve_offset)), (0, ground_y + 12)])
        x = sleeper_offset - 40.0
        while x < WIDTH:
            pygame.draw.rect(screen, (80, 50, 30), (int(x), int(ground_y + 10 + (x / WIDTH) * track_curve_offset), 18, 8))
            x += 40.0

    train_x, train_y = 350, int(415.0 - train_altitude + (track_curve_offset * 0.35))
    pygame.draw.rect(screen, (215, 220, 225), (train_x, train_y, 420, 80))
    pygame.draw.polygon(screen, (40, 45, 50), [(train_x + 420, train_y), (train_x + 465, train_y + 35), (train_x + 465, train_y + 80), (train_x + 420, train_y + 80)])
    pygame.draw.rect(screen, (225, 45, 35), (train_x, train_y + 52, 465, 14))
    win_color = (255, 230, 150) if sun_factor < 0.3 else (50, 70, 90)
    for i in range(6):
        pygame.draw.rect(screen, win_color, (train_x + 25 + i * 62, train_y + 15, 38, 26))
    pygame.draw.polygon(screen, (30, 180, 230), [(train_x + 422, train_y + 6), (train_x + 455, train_y + 33), (train_x + 422, train_y + 33)])
    for wx in (45, 95, 340, 390):
        pygame.draw.circle(screen, (50, 50, 55), (train_x + wx, train_y + 86), 11)

    if not in_stratosphere and current_weather != "clear":
        for p in particles:
            p[1] = 0.0 if p[1] + p[2] * dt > HEIGHT else p[1] + p[2] * dt
            p[0] = float(WIDTH) if p[0] - (visual_speed * 0.5 + 50.0) * dt < 0 else p[0] - (visual_speed * 0.5 + 50.0) * dt
            if current_weather == "rain":
                pygame.draw.rect(screen, (150, 200, 255), (int(p[0]), int(p[1]), 2, 14))
            else:
                pygame.draw.circle(screen, (255, 255, 255), (int(p[0]), int(p[1])), 3)

    speedo_center = (1150, 620)
    pygame.draw.circle(screen, (25, 25, 30), speedo_center, 75)
    pygame.draw.circle(screen, (180, 180, 180), speedo_center, 75, 4)
    for i, label in enumerate(["0", "10", "1e20", "1e40", "1e60", "1e80", "1e100", "MAX"]):
        angle = math.radians(-225 + (i / 7.0) * 270)
        pygame.draw.line(screen, (200, 200, 200), (int(speedo_center[0] + math.cos(angle) * 65), int(speedo_center[1] + math.sin(angle) * 65)), (int(speedo_center[0] + math.cos(angle) * 72), int(speedo_center[1] + math.sin(angle) * 72)), 2)
        ts = speedo_font.render(label, True, (230, 230, 230))
        screen.blit(ts, ts.get_rect(center=(int(speedo_center[0] + math.cos(angle) * 48), int(speedo_center[1] + math.sin(angle) * 48))))

    needle_angle = math.radians(-225 + (0.0 if current_speed <= 0 else min(1.0, math.log10(current_speed + 1.0) / 110.0)) * 270)
    pygame.draw.line(screen, (255, 60, 60), speedo_center, (int(speedo_center[0] + math.cos(needle_angle) * 62), int(speedo_center[1] + math.sin(needle_angle) * 62)), 4)
    pygame.draw.circle(screen, (255, 60, 60), speedo_center, 6)

    pygame.draw.rect(screen, (100, 100, 100), slider_rect, border_radius=5)
    pygame.draw.circle(screen, (220, 50, 50), (int(knob_x), 655), knob_radius)
    pygame.draw.rect(screen, (180, 20, 20), brake_btn, border_radius=8)

    speed_str = f"Скорость: {MAX_SPEED_STR} км/ч (СТРАТОСФЕРА!)" if (slider_ratio > 0.98 and current_speed >= MAX_SPEED * 0.9) else f"Скорость: {current_speed:.2e} км/ч"
    dist_str = f"Пройдено: {distance_km:.2e} км" if distance_km > 1e6 else f"Пройдено: {distance_km:.2f} км"
    screen.blit(font.render(speed_str, True, (255, 255, 255)), (30, 20))
    screen.blit(font.render(dist_str, True, (255, 255, 255)), (30, 50))
    screen.blit(btn_font.render("ЭКСТРЕННЫЙ ТОРМОЗ", True, (255, 255, 255)), (518, 645))
    pygame.display.flip()

pygame.quit()
sys.exit()
