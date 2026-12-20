import pygame
import math
import random
import sys

pygame.init()
WIDTH, HEIGHT = 1280, 720
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Train Simulator 2D")
clock = pygame.time.Clock()
font = pygame.font.SysFont("arial", 20, bold=True)
title_font = pygame.font.SysFont("arial", 32, bold=True)
btn_font = pygame.font.SysFont("arial", 13, bold=True)
speedo_font = pygame.font.SysFont("arial", 11, bold=True)

TRAINS = [
    {"id": "ep2dm", "name": "ЭП2ДМ", "desc": "Пригородный (ЦППК)"},
    {"id": "ivolga", "name": "Иволга 2.0", "desc": "Экспресс МЦД"},
    {"id": "sapsan", "name": "Сапсан", "desc": "Скоростной (РЖД)"},
    {"id": "ice3", "name": "ICE 3", "desc": "Скоростной (DB)"},
    {"id": "lastochka", "name": "Ласточка", "desc": "ЭС1 / ЭС2Г (РЖД)"},
    {"id": "finist", "name": "Финист", "desc": "ЭС104 (Уральские лок.)"},
    {"id": "er9t", "name": "ЭР9Т", "desc": "Классика (РВЗ)"},
    {"id": "msk2020", "name": "Москва-2020", "desc": "81-775 (Метро)"},
    {"id": "msk2024", "name": "Москва-2024", "desc": "81-775.2 (Метро)"},
    {"id": "baltiets", "name": "Балтиец", "desc": "81-725.1 (СПб Метро)"},
    {"id": "yubileiny", "name": "Юбилейный", "desc": "81-722 (СПб Метро)"},
    {"id": "nomernoy", "name": "Номерной", "desc": "81-717 (Классика)"},
]
METRO_TRAINS = {"msk2020", "msk2024", "baltiets", "yubileiny", "nomernoy"}

game_state, selected_train = "menu", "ep2dm"
current_speed, target_speed, distance_km = 0.0, 0.0, 0.0
MAX_SPEED, MAX_SPEED_STR = 9.99e109, "99999999999e9999999"
emergency_brake, in_stratosphere = False, False

day_time, weather_timer = 0.25, 0.0
weathers = ["clear", "rain", "snow"]
current_weather = "snow"

particles = [[random.uniform(0, WIDTH), random.uniform(0, HEIGHT), random.uniform(250, 550), random.randint(2, 5)] for _ in range(250)]
stars = [(random.randint(0, WIDTH), random.randint(0, 500)) for _ in range(100)]
far_mountain_offset, near_mountain_offset = 0.0, 0.0
FAR_MOUNTAIN_STEP, NEAR_MOUNTAIN_STEP = 320.0, 220.0
track_curve_offset, curve_phase, sleeper_offset, pole_offset, train_altitude = 0.0, 0.0, 0.0, 0.0, 0.0

slider_rect = pygame.Rect(50, 650, 400, 10)
knob_x, knob_radius, dragging_slider = 50.0, 15, False
brake_btn = pygame.Rect(500, 630, 220, 50)
menu_btn = pygame.Rect(1080, 20, 170, 40)

def draw_pantograph(surf, px, py, s):
    bx, by = int(px), int(py)
    kx, ky = bx - int(22 * s), by - int(18 * s)
    tx, ty = bx + int(8 * s), by - int(34 * s)
    pygame.draw.line(surf, (190, 40, 40), (bx, by), (kx, ky), max(2, int(3 * s)))
    pygame.draw.line(surf, (190, 40, 40), (kx, ky), (tx, ty), max(2, int(3 * s)))
    pygame.draw.line(surf, (75, 80, 90), (tx - int(16 * s), ty), (tx + int(16 * s), ty), max(2, int(3 * s)))

def draw_train(surf, t_type, x, y, sun_f, s=1.0, cars=1, angle=0.0):
    w, h = int(420 * s), int(80 * s)
    gap = int(14 * s)
    step = w + gap
    nose_len = 75 if t_type in ("sapsan", "ice3") else (55 if t_type in ("lastochka", "finist") else 50)
    pad_top = int(45 * s)
    total_w = (cars - 1) * step + w + int(nose_len * s) + 10
    total_h = h + pad_top + int(20 * s)

    # Рисуем состав на отдельном прозрачном холсте, чтобы плавно наклонять его целиком
    t_surf = pygame.Surface((total_w, total_h), pygame.SRCALPHA)
    ox = (cars - 1) * step
    oy = pad_top

    win_c = (255, 230, 150) if sun_f < 0.3 else (45, 65, 85)
    body_c, nose_c, stripe_c, stripe2_c = (215, 220, 225), (40, 45, 50), (225, 45, 35), None
    n_len, slope_y = 45, 35

    if t_type == "ivolga":
        body_c, nose_c, stripe_c, n_len, slope_y = (245, 247, 250), (235, 65, 55), (235, 65, 55), 50, 45
    elif t_type == "sapsan":
        body_c, nose_c, stripe_c, stripe2_c, n_len, slope_y = (240, 242, 245), (240, 242, 245), (210, 30, 40), (50, 55, 65), 75, 55
    elif t_type == "ice3":
        body_c, nose_c, stripe_c, n_len, slope_y = (248, 250, 252), (248, 250, 252), (220, 20, 30), 75, 55
    elif t_type == "lastochka":
        body_c, nose_c, stripe_c, stripe2_c, n_len, slope_y = (235, 238, 242), (225, 35, 40), (225, 35, 40), (110, 115, 120), 55, 48
    elif t_type == "finist":
        body_c, nose_c, stripe_c, stripe2_c, n_len, slope_y = (242, 245, 248), (20, 35, 55), (230, 50, 40), (30, 150, 210), 55, 48
    elif t_type == "er9t":
        body_c, nose_c, stripe_c, stripe2_c, n_len, slope_y = (35, 115, 65), (35, 115, 65), (235, 200, 40), (220, 50, 40), 15, 12
    elif t_type == "msk2020":
        body_c, nose_c, stripe_c, stripe2_c, n_len, slope_y = (225, 228, 232), (25, 28, 35), (225, 35, 45), (30, 130, 220), 25, 22
    elif t_type == "msk2024":
        body_c, nose_c, stripe_c, stripe2_c, n_len, slope_y = (235, 238, 242), (20, 22, 28), (230, 40, 45), (140, 145, 155), 32, 30
    elif t_type == "baltiets":
        body_c, nose_c, stripe_c, stripe2_c, n_len, slope_y = (220, 224, 230), (210, 35, 40), (210, 35, 40), (45, 50, 55), 25, 25
    elif t_type == "yubileiny":
        body_c, nose_c, stripe_c, stripe2_c, n_len, slope_y = (205, 30, 35), (185, 25, 30), (50, 55, 60), None, 18, 18
    elif t_type == "nomernoy":
        body_c, nose_c, stripe_c, stripe2_c, n_len, slope_y = (30, 95, 175), (25, 30, 35), (240, 242, 245), (220, 45, 40), 12, 8

    has_panto = t_type not in METRO_TRAINS

    for c in range(1, cars):
        cx = ox - c * step
        pygame.draw.rect(t_surf, (45, 48, 55), (cx + w, oy + int(6 * s), gap, int(70 * s)))
        pygame.draw.rect(t_surf, body_c, (cx, oy, w, h))
        if stripe2_c:
            pygame.draw.rect(t_surf, stripe2_c, (cx, oy + int(42 * s), w, int(10 * s)))
        pygame.draw.rect(t_surf, stripe_c, (cx, oy + int(54 * s), w, int(12 * s)))
        for i in range(6):
            pygame.draw.rect(t_surf, win_c, (cx + int((25 + i * 62) * s), oy + int(16 * s), int(38 * s), int(22 * s)))
        for wx in (45, 95, 325, 375):
            pygame.draw.circle(t_surf, (45, 45, 50), (cx + int(wx * s), oy + int(85 * s)), max(3, int(10 * s)))
        if has_panto and c in (1, 3):
            draw_pantograph(t_surf, cx + int(340 * s), oy, s)

    pygame.draw.rect(t_surf, body_c, (ox, oy, w, h))
    pygame.draw.polygon(t_surf, nose_c, [(ox + w, oy), (ox + int((420 + n_len) * s), oy + int(slope_y * s)), (ox + int((420 + n_len) * s), oy + h), (ox + w, oy + h)])
    if stripe2_c:
        pygame.draw.rect(t_surf, stripe2_c, (ox, oy + int(42 * s), int((420 + n_len) * s), int(10 * s)))
    pygame.draw.rect(t_surf, stripe_c, (ox, oy + int(54 * s), int((420 + n_len) * s), int(12 * s)))
    if has_panto:
        draw_pantograph(t_surf, ox + int(70 * s), oy, s)

    cab_win_c = (25, 30, 35) if t_type in ("ivolga", "sapsan", "ice3", "msk2020", "msk2024") else (30, 180, 230)
    pygame.draw.polygon(t_surf, cab_win_c, [(ox + int(422 * s), oy + int(8 * s)), (ox + int((415 + n_len) * s), oy + int((slope_y - 2) * s)), (ox + int(422 * s), oy + int((slope_y - 2) * s))])
    for i in range(6):
        pygame.draw.rect(t_surf, win_c, (ox + int((25 + i * 62) * s), oy + int(16 * s), int(38 * s), int(22 * s)))
    for wx in (45, 95, 340, 390):
        pygame.draw.circle(t_surf, (45, 45, 50), (ox + int(wx * s), oy + int(85 * s)), max(3, int(10 * s)))

    if angle != 0.0:
        rot_surf = pygame.transform.rotate(t_surf, angle)
        rect = rot_surf.get_rect(center=(x - ox + total_w // 2, y - oy + total_h // 2))
        surf.blit(rot_surf, rect.topleft)
    else:
        surf.blit(t_surf, (x - ox, y - oy))

running = True
while running:
    dt = min(clock.tick(60) / 1000.0, 0.1)
    mx, my = pygame.mouse.get_pos()

    if game_state == "menu":
        screen.fill((20, 24, 34))
        header = title_font.render("ВЫБЕРИТЕ ПОЕЗД ДЛЯ ЗАЕЗДА", True, (255, 255, 255))
        screen.blit(header, header.get_rect(center=(WIDTH // 2, 42)))
        cards = []
        for i, tr in enumerate(TRAINS):
            col, row = i % 4, i // 4
            card_rect = pygame.Rect(45 + col * 302, 82 + row * 205, 285, 190)
            cards.append((card_rect, tr["id"]))
            hovered = card_rect.collidepoint(mx, my)
            pygame.draw.rect(screen, (42, 52, 72) if hovered else (30, 36, 50), card_rect, border_radius=12)
            pygame.draw.rect(screen, (235, 70, 60) if hovered else (80, 95, 120), card_rect, 2, border_radius=12)
            draw_train(screen, tr["id"], card_rect.x + 25, card_rect.y + 42, 0.8, s=0.46)
            name_surf = font.render(tr["name"], True, (255, 255, 255))
            screen.blit(name_surf, name_surf.get_rect(center=(card_rect.centerx, card_rect.y + 122)))
            desc_surf = btn_font.render(tr["desc"], True, (175, 190, 210))
            screen.blit(desc_surf, desc_surf.get_rect(center=(card_rect.centerx, card_rect.y + 148)))
            hint_surf = btn_font.render("Выбрать", True, (120, 220, 140) if hovered else (110, 125, 145))
            screen.blit(hint_surf, hint_surf.get_rect(center=(card_rect.centerx, card_rect.y + 172)))
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for rect, t_id in cards:
                    if rect.collidepoint(event.pos):
                        selected_train = t_id
                        current_speed, target_speed, distance_km, train_altitude = 0.0, 0.0, 0.0, 0.0
                        knob_x, emergency_brake, game_state = 50.0, False, "play"
        pygame.display.flip()
        continue
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if menu_btn.collidepoint(event.pos):
                game_state = "menu"
            elif math.hypot(mx - knob_x, my - 655) <= knob_radius + 5 or slider_rect.collidepoint(event.pos):
                dragging_slider, emergency_brake = True, False
            elif brake_btn.collidepoint(event.pos):
                emergency_brake, target_speed, knob_x = True, 0.0, 50.0
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            dragging_slider = False

    if dragging_slider:
        knob_x = max(50.0, min(450.0, float(mx)))
        ratio = (knob_x - 50.0) / 400.0
        target_speed = 0.0 if ratio <= 0.001 else min(MAX_SPEED, (10.0 ** (ratio * 110.0)) - 1.0)

    if emergency_brake:
        current_speed *= 0.02
        if current_speed < 1.0:
            current_speed, emergency_brake = 0.0, False
    else:
        if current_speed < target_speed:
            current_speed = min(target_speed, current_speed + ((target_speed - current_speed) * 0.8 + 15.0) * dt)
        elif current_speed > target_speed:
            current_speed = max(target_speed, current_speed - ((current_speed - target_speed) * 0.8 + 25.0) * dt)

    distance_km += (current_speed / 3600.0) * dt
    slider_ratio = (knob_x - 50.0) / 400.0
    in_stratosphere = slider_ratio > 0.98 and current_speed >= MAX_SPEED * 0.9
    train_altitude = min(300.0, train_altitude + 250.0 * dt) if in_stratosphere else max(0.0, train_altitude - 300.0 * dt)

    day_time = (day_time + 0.02 * dt) % 1.0
    sun_factor = max(0.0, math.sin(day_time * math.pi))
    weather_timer += dt
    if weather_timer > 12.0:
        weather_timer, current_weather = 0.0, random.choice(weathers)

    visual_speed = min(current_speed, 1500.0)
    sleeper_offset = (sleeper_offset - visual_speed * dt * 2.0) % 40.0
    pole_offset = (pole_offset - visual_speed * dt * 2.0) % 360.0
    far_mountain_offset = (far_mountain_offset - visual_speed * dt * 0.25) % FAR_MOUNTAIN_STEP
    near_mountain_offset = (near_mountain_offset - visual_speed * dt * 0.65) % NEAR_MOUNTAIN_STEP
    if current_speed > 1.0 and not in_stratosphere:
        curve_phase += 0.6 * dt
        track_curve_offset = math.sin(curve_phase) * 20.0
    else:
        track_curve_offset *= 0.95

    space_factor = train_altitude / 300.0
    screen.fill((max(0, min(255, int((100 * sun_factor + 10) * (1.0 - space_factor)))), max(0, min(255, int((180 * sun_factor + 15) * (1.0 - space_factor)))), max(0, min(255, int((255 * sun_factor + 35) * (1.0 - space_factor * 0.8))))))
    if sun_factor < 0.4 or space_factor > 0.3:
        for sx, sy in stars:
            pygame.draw.circle(screen, (255, 255, 255), (sx, sy), 2)

    ground_y = int(500.0 + train_altitude * 2.5)
    if ground_y < HEIGHT + 300:
        far_c = (max(0, min(255, int(65 * sun_factor + 20))), max(0, min(255, int(75 * sun_factor + 25))), max(0, min(255, int(105 * sun_factor + 40))))
        snow_c = (max(0, min(255, int(235 * sun_factor + 20))), max(0, min(255, int(240 * sun_factor + 20))), max(0, min(255, int(250 * sun_factor + 25))))
        fx = far_mountain_offset - FAR_MOUNTAIN_STEP
        while fx < WIDTH + FAR_MOUNTAIN_STEP:
            px, py, lx, rx = int(fx + FAR_MOUNTAIN_STEP * 0.5), int(ground_y - 240), int(fx - 40), int(fx + FAR_MOUNTAIN_STEP + 40)
            pygame.draw.polygon(screen, far_c, [(lx, ground_y), (px, py), (rx, ground_y)])
            pygame.draw.polygon(screen, snow_c, [(int(px - (px - lx) * 0.28), int(py + 67)), (px, py), (int(px + (rx - px) * 0.28), int(py + 67))])
            fx += FAR_MOUNTAIN_STEP
        near_c = (max(0, min(255, int(45 * sun_factor + 15))), max(0, min(255, int(65 * sun_factor + 20))), max(0, min(255, int(80 * sun_factor + 25))))
        nx = near_mountain_offset - NEAR_MOUNTAIN_STEP
        while nx < WIDTH + NEAR_MOUNTAIN_STEP:
            px, py, lx, rx = int(nx + NEAR_MOUNTAIN_STEP * 0.5), int(ground_y - 135), int(nx - 30), int(nx + NEAR_MOUNTAIN_STEP + 30)
            pygame.draw.polygon(screen, near_c, [(lx, ground_y), (px, py), (rx, ground_y)])
            nx += NEAR_MOUNTAIN_STEP

        if ground_y < HEIGHT + 160:
         wy_l, wy_r = ground_y - 86, int(ground_y - 86 + track_curve_offset)
        pygame.draw.line(screen, (50, 55, 65), (0, wy_l - 12), (WIDTH, wy_r - 12), 1)
        pygame.draw.line(screen, (40, 45, 55), (0, wy_l), (WIDTH, wy_r), 2)
        px = pole_offset - 360.0
        while px < WIDTH + 360.0:
            slope = (px / WIDTH) * track_curve_offset
            pygame.draw.line(screen, (95, 100, 110), (int(px), int(ground_y + slope)), (int(px), int(ground_y - 105 + slope)), 5)
            pygame.draw.line(screen, (95, 100, 110), (int(px) - 18, int(ground_y - 97 + slope)), (int(px) + 25, int(ground_y - 97 + slope)), 3)
            px += 360.0

    if ground_y < HEIGHT:
        ground_c = (210, 225, 240) if current_weather == "snow" else (35, int(110 * sun_factor + 25), 35)
        pygame.draw.rect(screen, ground_c, (0, ground_y, WIDTH, HEIGHT - ground_y))
        pygame.draw.polygon(screen, (160, 160, 170), [(0, ground_y), (WIDTH, int(ground_y + track_curve_offset)), (WIDTH, int(ground_y + 12 + track_curve_offset)), (0, ground_y + 12)])
        x = sleeper_offset - 40.0
        while x < WIDTH:
            pygame.draw.rect(screen, (80, 50, 30), (int(x), int(ground_y + 10 + (x / WIDTH) * track_curve_offset), 18, 8))
            x += 40.0

    train_y = max(140, int(438.0 - train_altitude + (track_curve_offset * 0.35)))
    train_y = max(210, int(438.0 - train_altitude + (track_curve_offset * 0.35)))
    pitch_angle = (train_altitude / 300.0) * 28.0
    draw_train(screen, selected_train, 760, train_y, sun_factor, s=0.72, cars=5, angle=pitch_angle)

    if not in_stratosphere and current_weather != "clear":
        for p in particles:
            p[1] = 0.0 if p[1] + p[2] * dt > HEIGHT else p[1] + p[2] * dt
            wind = (visual_speed * 0.6 + 80.0) if current_weather == "snow" else (visual_speed * 0.5 + 50.0)
            p[0] = float(WIDTH) if p[0] - wind * dt < 0 else p[0] - wind * dt
            pygame.draw.rect(screen, (150, 200, 255), (int(p[0]), int(p[1]), 2, 14)) if current_weather == "rain" else pygame.draw.circle(screen, (255, 255, 255), (int(p[0]), int(p[1])), p[3])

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
    pygame.draw.rect(screen, (50, 65, 90), menu_btn, border_radius=8)

    speed_str = f"Скорость: {MAX_SPEED_STR} км/ч (СТРАТОСФЕРА!)" if in_stratosphere else f"Скорость: {current_speed:.2e} км/ч"
    dist_str = f"Пройдено: {distance_km:.2e} км" if distance_km > 1e6 else f"Пройдено: {distance_km:.2f} км"
    screen.blit(font.render(speed_str, True, (255, 255, 255)), (30, 20))
    screen.blit(font.render(dist_str, True, (255, 255, 255)), (30, 50))
    screen.blit(btn_font.render("ЭКСТРЕННЫЙ ТОРМОЗ", True, (255, 255, 255)), (535, 647))
    screen.blit(btn_font.render("СМЕНИТЬ ПОЕЗД", True, (255, 255, 255)), (1108, 32))
    pygame.display.flip()

pygame.quit()
sys.exit()


