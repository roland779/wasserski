import pygame
import random
import sys
import math
import array

pygame.init()

WIDTH, HEIGHT = 900, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Surfer - 90s Tropical Ride")
clock = pygame.time.Clock()

pygame.mixer.init(frequency=44100, size=-16, channels=2)

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

SUN_TOP = (255, 200, 50)
SUN_BOTTOM = (255, 120, 0)
SKY_TOP = (255, 100, 50)
SKY_MID = (255, 180, 100)
SKY_BOTTOM = (255, 220, 150)
OCEAN_DARK = (20, 60, 120)
OCEAN_MID = (30, 100, 180)
OCEAN_LIGHT = (60, 150, 220)
FOAM = (240, 250, 255)

RED = (220, 50, 50)
ORANGE = (255, 140, 0)
YELLOW = (255, 220, 0)
PINK = (255, 150, 200)
PURPLE = (180, 100, 200)
GREEN = (50, 180, 50)
DARK_GREEN = (30, 120, 30)
CYAN = (0, 200, 220)
BLUE = (50, 150, 255)

font = pygame.font.Font(None, 48)
big_font = pygame.font.Font(None, 80)
small_font = pygame.font.Font(None, 28)

surfer_width, surfer_height = 80, 120
surfer_x = 150
surfer_y = HEIGHT - 200
surfer_speed = 8

obstacles = []
particles = []
spray_particles = []
stars = []
wave_foams = []

lives = 3
score = 0
game_over = False
won = False
game_started = False

obstacle_speed = 5
spawn_timer = 0
spawn_rate = 50
difficulty_level = 1

wave_time = 0
game_time = 0

def create_retro_sound():
    try:
        duration = 0.15
        frequency = 440
        sample_rate = 44100
        n_samples = int(duration * sample_rate)
        
        buf = array.array('h', [0] * n_samples)
        for i in range(n_samples):
            t = float(i) / sample_rate
            envelope = 1.0 - (float(i) / n_samples)
            envelope = envelope ** 2
            value = int(16000 * envelope * math.sin(2 * math.pi * frequency * t))
            value += int(8000 * envelope * math.sin(4 * math.pi * frequency * t))
            value += int(4000 * envelope * math.sin(8 * math.pi * frequency * t))
            buf[i] = max(-32768, min(32767, value))
        
        return pygame.mixer.Sound(buffer=buf)
    except:
        return None

def create_collect_sound():
    try:
        duration = 0.1
        frequency = 880
        sample_rate = 44100
        n_samples = int(duration * sample_rate)
        
        buf = array.array('h', [0] * n_samples)
        for i in range(n_samples):
            t = float(i) / sample_rate
            envelope = 1.0 - (float(i) / n_samples)
            value = int(12000 * envelope * math.sin(2 * math.pi * frequency * t))
            value += int(6000 * envelope * math.sin(4 * math.pi * frequency * t))
            buf[i] = max(-32768, min(32767, value))
        
        return pygame.mixer.Sound(buffer=buf)
    except:
        return None

def create_crash_sound():
    try:
        duration = 0.3
        sample_rate = 44100
        n_samples = int(duration * sample_rate)
        
        buf = array.array('h', [0] * n_samples)
        for i in range(n_samples):
            t = float(i) / sample_rate
            envelope = 1.0 - (float(i) / n_samples)
            value = int(8000 * envelope * (math.sin(2 * math.pi * 100 * t) + 
                                            0.5 * math.sin(2 * math.pi * 150 * t * t * 10) +
                                            0.3 * math.sin(2 * math.pi * 80 * t)))
            buf[i] = max(-32768, min(32767, value))
        
        return pygame.mixer.Sound(buffer=buf)
    except:
        return None

def create_background_music():
    try:
        duration = 2.0
        sample_rate = 44100
        n_samples = int(duration * sample_rate)
        
        buf = array.array('h', [0] * n_samples * 2)
        
        bass_notes = [65.41, 82.41, 98.00, 82.41]
        lead_notes = [261.63, 329.63, 392.00, 329.63, 293.66, 349.23, 392.00, 440.00]
        
        for i in range(n_samples):
            t = float(i) / sample_rate
            
            beat = int(t * 2) % 4
            bass_env = 1.0 if (t * 2) % 1 < 0.3 else 0.0
            bass_freq = bass_notes[beat]
            bass = int(4000 * bass_env * math.sin(2 * math.pi * bass_freq * t))
            
            lead_phase = int(t * 4) % 8
            lead_env = 1.0 if (t * 4) % 0.5 < 0.2 else 0.0
            lead = int(2000 * lead_env * math.sin(2 * math.pi * lead_notes[lead_phase] * t))
            
            hi_hat = int(500 * (1 if (t * 16) % 1 < 0.1 else 0) * math.sin(2 * math.pi * 2000 * t))
            
            combined = bass + lead + hi_hat
            combined = max(-32768, min(32767, combined))
            
            buf[i * 2] = combined
            buf[i * 2 + 1] = combined
        
        return pygame.mixer.Sound(buffer=buf)
    except:
        return None

collect_sound = create_collect_sound()
crash_sound = create_crash_sound()
bg_music = create_background_music()

def init_environment():
    global stars, wave_foams
    
    stars.clear()
    for _ in range(50):
        stars.append({
            'x': random.randint(0, WIDTH),
            'y': random.randint(0, HEIGHT // 2),
            'size': random.randint(1, 3),
            'twinkle': random.uniform(0, 6.28)
        })
    
    wave_foams.clear()
    for _ in range(20):
        wave_foams.append({
            'x': random.randint(0, WIDTH),
            'y': random.randint(HEIGHT - 150, HEIGHT - 30),
            'width': random.randint(30, 80),
            'speed': random.uniform(1, 3),
            'phase': random.uniform(0, 6.28)
        })

def draw_sky():
    for y in range(HEIGHT // 2):
        ratio = y / (HEIGHT // 2)
        if ratio < 0.5:
            color = (
                int(SKY_TOP[0] + (SKY_MID[0] - SKY_TOP[0]) * ratio * 2),
                int(SKY_TOP[1] + (SKY_MID[1] - SKY_TOP[1]) * ratio * 2),
                int(SKY_TOP[2] + (SKY_MID[2] - SKY_TOP[2]) * ratio * 2)
            )
        else:
            color = (
                int(SKY_MID[0] + (SKY_BOTTOM[0] - SKY_MID[0]) * (ratio - 0.5) * 2),
                int(SKY_MID[1] + (SKY_BOTTOM[1] - SKY_MID[1]) * (ratio - 0.5) * 2),
                int(SKY_MID[2] + (SKY_BOTTOM[2] - SKY_MID[2]) * (ratio - 0.5) * 2)
            )
        pygame.draw.line(screen, color, (0, y), (WIDTH, y))
    
    sun_x, sun_y = WIDTH - 150, 120
    pygame.draw.circle(screen, (255, 100, 0), (sun_x, sun_y), 70)
    pygame.draw.circle(screen, (255, 180, 50), (sun_x, sun_y), 55)
    pygame.draw.circle(screen, (255, 255, 150), (sun_x, sun_y), 40)
    
    for ray in range(12):
        angle = ray * 0.5 + wave_time * 0.5
        start = (sun_x + math.cos(angle) * 45, sun_y + math.sin(angle) * 45)
        end = (sun_x + math.cos(angle) * 120, sun_y + math.sin(angle) * 120)
        pygame.draw.line(screen, (255, 200, 50, 100), start, end, 8)
    
    global stars
    for star in stars:
        star['twinkle'] += 0.1
        alpha = int(150 + 100 * math.sin(star['twinkle']))
        if alpha > 255:
            alpha = 255
        star_surf = pygame.Surface((star['size'] * 2, star['size'] * 2), pygame.SRCALPHA)
        pygame.draw.circle(star_surf, (255, 255, 200, alpha), (star['size'], star['size']), star['size'])
        screen.blit(star_surf, (star['x'], star['y']))

def draw_ocean():
    global wave_time
    
    ocean_gradient = pygame.Surface((WIDTH, HEIGHT // 2 + 50))
    for y in range(HEIGHT // 2 + 50):
        ratio = y / (HEIGHT // 2 + 50)
        color = (
            int(OCEAN_DARK[0] + (OCEAN_MID[0] - OCEAN_DARK[0]) * ratio),
            int(OCEAN_DARK[1] + (OCEAN_MID[1] - OCEAN_DARK[1]) * ratio),
            int(OCEAN_DARK[2] + (OCEAN_MID[2] - OCEAN_DARK[2]) * ratio)
        )
        pygame.draw.line(ocean_gradient, color, (0, y), (WIDTH, y))
    screen.blit(ocean_gradient, (0, HEIGHT // 2 - 50))
    
    for layer in range(6):
        y_base = HEIGHT // 2 + layer * 25 + 50
        amplitude = 8 + layer * 3
        frequency = 0.012 - layer * 0.001
        speed = 2 + layer * 0.5
        
        points = []
        for x in range(-20, WIDTH + 40, 8):
            y = y_base + math.sin(x * frequency + wave_time * speed + layer * 0.5) * amplitude
            points.append((x, y))
        
        brightness = 100 + layer * 20
        color = (30, brightness - 20, brightness + 30)
        if layer >= 4:
            color = (40, 130, 180)
        
        pygame.draw.lines(screen, color, False, points, 3)
    
    for foam in wave_foams:
        foam['x'] -= foam['speed']
        if foam['x'] < -foam['width']:
            foam['x'] = WIDTH + random.randint(50, 200)
        foam['phase'] += 0.1
        foam_y = foam['y'] + math.sin(foam['phase']) * 5
        
        alpha = int(150 + 100 * math.sin(foam['phase']))
        foam_surf = pygame.Surface((foam['width'], 15), pygame.SRCALPHA)
        pygame.draw.ellipse(foam_surf, (255, 255, 255, alpha), (0, 0, foam['width'], 15))
        screen.blit(foam_surf, (foam['x'], foam_y))

def draw_surfer(x, y):
    shadow = pygame.Surface((surfer_width + 40, 30), pygame.SRCALPHA)
    pygame.draw.ellipse(shadow, (0, 0, 0, 60), (0, 0, surfer_width + 40, 30))
    screen.blit(shadow, (x - 20, y + surfer_height - 15))
    
    board_x = x - 10
    board_y = y + surfer_height - 45
    
    board_surf = pygame.Surface((surfer_width + 20, 25), pygame.SRCALPHA)
    pygame.draw.ellipse(board_surf, (30, 30, 30), (0, 0, surfer_width + 20, 25))
    
    stripe_colors = [RED, WHITE, YELLOW]
    for i, stripe_color in enumerate(stripe_colors):
        stripe_y = 5 + i * 7
        pygame.draw.ellipse(board_surf, stripe_color, (5, stripe_y, surfer_width + 10, 8))
    
    screen.blit(board_surf, (board_x, board_y))
    
    body_sway = math.sin(wave_time * 3) * 5
    
    pygame.draw.line(screen, (220, 180, 150), (x + 40 + body_sway, y + 75), (x + 40 + body_sway, y + 110), 14)
    pygame.draw.line(screen, (220, 180, 150), (x + 40 - body_sway, y + 75), (x + 40 + body_sway * 0.5, y + 110), 14)
    
    pygame.draw.ellipse(screen, (255, 200, 100), (x + 20 + body_sway, y + 45, 40, 35))
    
    pygame.draw.ellipse(screen, (40, 40, 40), (x + 15 + body_sway, y + 50, 20, 15))
    pygame.draw.ellipse(screen, (40, 40, 40), (x + 45 + body_sway, y + 50, 20, 15))
    
    head_x = x + 40 + body_sway
    head_y = y + 20
    
    hair_surf = pygame.Surface((50, 40), pygame.SRCALPHA)
    pygame.draw.circle(hair_surf, (60, 30, 10), (25, 15), 20)
    pygame.draw.circle(hair_surf, (60, 30, 10), (15, 25), 12)
    pygame.draw.circle(hair_surf, (60, 30, 10), (35, 25), 12)
    screen.blit(hair_surf, (head_x - 25, head_y - 10))
    
    pygame.draw.circle(screen, (255, 220, 180), (head_x, head_y + 10), 18)
    
    eye_y = head_y + 8
    for ex in [head_x - 7, head_x + 7]:
        pygame.draw.circle(screen, WHITE, (ex, eye_y), 5)
        pygame.draw.circle(screen, (30, 30, 30), (ex + 1, eye_y + 1), 3)
    
    smile_y = head_y + 18
    pygame.draw.arc(screen, (200, 100, 80), (head_x - 8, smile_y, 16, 10), 0, 3.14, 2)
    
    arm_angle = math.sin(wave_time * 2) * 20
    
    pygame.draw.line(screen, (255, 200, 150), (x + 30 + body_sway, y + 50), 
                    (x + 60 + body_sway + arm_angle, y + 65 + arm_angle * 0.5), 10)
    pygame.draw.circle(screen, (255, 200, 150), (int(x + 62 + body_sway + arm_angle), int(y + 67 + arm_angle * 0.5)), 6)
    
    pygame.draw.line(screen, (255, 200, 150), (x + 50 + body_sway, y + 50), 
                    (x + 20 + body_sway - arm_angle * 0.5, y + 60 + arm_angle * 0.3), 10)
    pygame.draw.circle(screen, (255, 200, 150), (int(x + 18 + body_sway - arm_angle * 0.5), int(y + 62 + arm_angle * 0.3)), 6)
    
    if random.random() < 0.3:
        add_spray_particle(x + surfer_width // 2, y + surfer_height - 30)

def add_spray_particle(x, y):
    for _ in range(3):
        spray_particles.append({
            'x': x + random.randint(-20, 20),
            'y': y,
            'vx': random.uniform(-4, 4),
            'vy': random.uniform(-6, -2),
            'life': 25,
            'size': random.randint(3, 8)
        })

def draw_spray():
    for p in spray_particles[:]:
        p['x'] += p['vx']
        p['y'] += p['vy']
        p['vy'] += 0.2
        p['life'] -= 1
        
        if p['life'] > 0:
            alpha = int(p['life'] / 25 * 200)
            surf = pygame.Surface((int(p['size'] * 2), int(p['size'] * 2)), pygame.SRCALPHA)
            pygame.draw.circle(surf, (255, 255, 255, alpha), (int(p['size']), int(p['size'])), int(p['size']))
            screen.blit(surf, (int(p['x'] - p['size']), int(p['y'] - p['size'])))
        else:
            spray_particles.remove(p)

def draw_obstacle(obs):
    obs_type = obs['type']
    x, y = obs['y'], obs['x']
    w, h = obs['width'], obs['height']
    
    shadow = pygame.Surface((w + 10, h // 2 + 5), pygame.SRCALPHA)
    pygame.draw.ellipse(shadow, (0, 0, 0, 40), (0, 0, w + 10, h // 2 + 5))
    screen.blit(shadow, (x - 5, y + h - 5))
    
    if obs_type == 'boat':
        pygame.draw.ellipse(screen, WHITE, (x, y + h // 3, w, h // 2))
        pygame.draw.ellipse(screen, (200, 200, 200), (x + 5, y + h // 3 + 5, w - 10, h // 2 - 10))
        
        pygame.draw.polygon(screen, RED, [
            (x + w // 2, y),
            (x + w // 2, y - 25),
            (x + w // 2 + 8, y - 5)
        ])
        
        pygame.draw.circle(screen, (30, 30, 30), (x + w // 2, y + h // 2), 6)
        
        pygame.draw.rect(screen, (50, 50, 50), (x + w // 2 - 15, y - 20, 30, 20))
        
    elif obs_type == ' buoy':
        pygame.draw.circle(screen, RED, (x + w // 2, y + h // 2), w // 2)
        pygame.draw.circle(screen, WHITE, (x + w // 2, y + h // 2), w // 3)
        pygame.draw.circle(screen, RED, (x + w // 2, y + h // 2), w // 5)
        
    elif obs_type == 'rock':
        pygame.draw.ellipse(screen, (60, 60, 70), (x, y, w, h))
        pygame.draw.ellipse(screen, (80, 80, 90), (x + 5, y + 5, w - 10, h - 10))
        
    elif obs_type == 'log':
        pygame.draw.rect(screen, (100, 60, 20), (x, y, w, h), border_radius=8)
        pygame.draw.rect(screen, (70, 40, 10), (x + 5, y + 5, w - 10, h - 10), border_radius=6)
        
    elif obs_type == 'shark':
        body_points = [
            (x + w, y + h // 2),
            (x + 2 * w // 3, y),
            (x, y + h // 3),
            (x, y + 2 * h // 3),
            (x + 2 * w // 3, y + h)
        ]
        pygame.draw.polygon(screen, (80, 90, 100), body_points)
        
        pygame.draw.polygon(screen, (100, 110, 120), [
            (x + w, y + h // 2),
            (x + 2 * w // 3, y + h // 3),
            (x + w // 2, y + h // 2),
            (x + 2 * w // 3, y + 2 * h // 3)
        ])
        
        fin_points = [(x + w // 2, y - 8), (x + w // 2 + 15, y + 8), (x + w // 2 - 8, y + 8)]
        pygame.draw.polygon(screen, (80, 90, 100), fin_points)
        
        pygame.draw.circle(screen, BLACK, (x + 15, y + h // 3), 4)

def draw_particles():
    for p in particles[:]:
        p['x'] += p['vx']
        p['y'] += p['vy']
        p['vy'] += 0.15
        p['life'] -= 1
        
        if p['life'] > 0:
            fade = p['life'] / p['max_life']
            color = (
                min(255, int(p['color'][0] * fade)),
                min(255, int(p['color'][1] * fade)),
                min(255, int(p['color'][2] * fade))
            )
            pygame.draw.circle(screen, color, (int(p['x']), int(p['y'])), int(p['size'] * fade))
        else:
            particles.remove(p)

def add_collision_particles(x, y):
    for _ in range(30):
        particles.append({
            'x': x,
            'y': y,
            'vx': random.uniform(-8, 8),
            'vy': random.uniform(-8, -2),
            'life': 40,
            'max_life': 40,
            'size': random.randint(6, 14),
            'color': random.choice([RED, ORANGE, YELLOW, WHITE, CYAN])
        })

def draw_hearts():
    heart_size = 30
    for i in range(lives):
        x = 15 + i * (heart_size + 15)
        y = 15
        
        color = RED if i < lives else (100, 100, 100)
        pygame.draw.circle(screen, color, (x + heart_size // 2, y + heart_size // 3), heart_size // 3)
        pygame.draw.circle(screen, color, (x + heart_size - heart_size // 2, y + heart_size // 3), heart_size // 3)
        pygame.draw.polygon(screen, color, [
            (x, y + heart_size // 3),
            (x + heart_size // 2, y + heart_size),
            (x + heart_size, y + heart_size // 3)
        ])

def draw_start_screen():
    draw_sky()
    draw_ocean()
    
    title = big_font.render("SURFER", True, YELLOW)
    title_outline = big_font.render("SURFER", True, BLACK)
    
    box = pygame.Surface((450, 400), pygame.SRCALPHA)
    pygame.draw.rect(box, (0, 30, 80, 200), box.get_rect(), border_radius=25)
    screen.blit(box, (WIDTH // 2 - 225, HEIGHT // 2 - 200))
    
    pygame.draw.rect(screen, YELLOW, (WIDTH // 2 - 225, HEIGHT // 2 - 200, 450, 400), 4, border_radius=25)
    
    for ox, oy in [(4, 4), (-4, -4), (4, -4), (-4, 4)]:
        screen.blit(title_outline, (WIDTH // 2 - title.get_width() // 2 + ox, HEIGHT // 2 - 160 + oy))
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 2 - 160))
    
    subtitle = font.render("90s Tropical Ride", True, PINK)
    screen.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, HEIGHT // 2 - 90))
    
    instructions = [
        "Pfeiltasten HOCH/UNTEN zum Bewegen",
        "Weiche den Gegenständen aus!",
        "Sammle 1000 Punkte um zu gewinnen",
        "",
        "Drücke ENTER zum Starten"
    ]
    
    for i, text in enumerate(instructions):
        color = YELLOW if i == len(instructions) - 1 else WHITE
        inst = font.render(text, True, color)
        screen.blit(inst, (WIDTH // 2 - inst.get_width() // 2, HEIGHT // 2 - 30 + i * 40))

def get_difficulty():
    global difficulty_level
    if score < 150:
        difficulty_level = 1
        return 4.0, 55
    elif score < 350:
        difficulty_level = 2
        return 5.0, 50
    elif score < 550:
        difficulty_level = 3
        return 6.5, 42
    elif score < 750:
        difficulty_level = 4
        return 8.0, 35
    elif score < 900:
        difficulty_level = 5
        return 10.0, 28
    else:
        difficulty_level = 6
        return 12.0, 20

def reset_game():
    global surfer_x, surfer_y, obstacles, lives, score, game_over, won, spawn_timer, particles, spray_particles, game_time
    surfer_x = 150
    surfer_y = HEIGHT // 2 + 100
    obstacles = []
    lives = 3
    score = 0
    game_over = False
    won = False
    spawn_timer = 0
    particles = []
    spray_particles = []
    game_time = 0
    init_environment()

init_environment()

running = True
music_playing = False

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_q:
                running = False
            if event.key == pygame.K_r and (game_over or won):
                reset_game()
            if event.key == pygame.K_RETURN and not game_started:
                game_started = True
                if bg_music and not music_playing:
                    bg_music.play(-1)
                    music_playing = True
    
    wave_time += 0.05
    game_time += 1
    
    if not game_started:
        draw_start_screen()
    else:
        draw_sky()
        draw_ocean()
        
        if not game_over and not won:
            keys = pygame.key.get_pressed()
            if keys[pygame.K_UP] and surfer_y > HEIGHT // 2 + 50:
                surfer_y -= surfer_speed
            if keys[pygame.K_DOWN] and surfer_y < HEIGHT - 80:
                surfer_y += surfer_speed
            
            speed_mult, spawn_rate_current = get_difficulty()
            
            spawn_timer += 1
            if spawn_timer >= spawn_rate_current:
                spawn_timer = 0
                
                obs_types = ['boat', ' buoy', 'rock', 'log']
                if difficulty_level >= 2:
                    obs_types.append('shark')
                
                obs_type = random.choice(obs_types)
                
                sizes = {
                    'boat': (80, 45),
                    ' buoy': (35, 35),
                    'rock': (50, 35),
                    'log': (55, 25),
                    'shark': (65, 30)
                }
                w, h = sizes.get(obs_type, (40, 40))
                
                obstacles.append({
                    'x': WIDTH + 50,
                    'y': random.randint(HEIGHT // 2 + 80, HEIGHT - 100),
                    'width': w,
                    'height': h,
                    'type': obs_type,
                    'speed': speed_mult * random.uniform(0.9, 1.1)
                })
            
            for obs in obstacles[:]:
                obs['x'] -= obs['speed']
                
                if obs['x'] < -100:
                    obstacles.remove(obs)
                    score += 10
            
            surfer_rect = pygame.Rect(surfer_x + 15, surfer_y + 20, surfer_width - 30, surfer_height - 50)
            
            for obs in obstacles[:]:
                obs_rect = pygame.Rect(obs['y'] + 8, obs['x'] + 8, obs['width'] - 16, obs['height'] - 16)
                
                if surfer_rect.colliderect(obs_rect):
                    add_collision_particles(surfer_x + surfer_width // 2, surfer_y + surfer_height // 2)
                    lives -= 1
                    obstacles.remove(obs)
                    
                    if crash_sound:
                        crash_sound.play()
                    
                    if lives <= 0:
                        game_over = True
            
            if score >= 1000:
                won = True
        
        draw_spray()
        
        for obs in obstacles:
            draw_obstacle(obs)
        
        draw_surfer(surfer_x, surfer_y)
        draw_particles()
        
        draw_hearts()
        
        score_text = font.render(f"{score}", True, WHITE)
        score_label = small_font.render("PUNKTE", True, WHITE)
        
        pygame.draw.rect(screen, (0, 0, 0, 150), (WIDTH - 140, 8, 130, 55), border_radius=12)
        pygame.draw.rect(screen, YELLOW, (WIDTH - 140, 8, 130, 55), 3, border_radius=12)
        
        screen.blit(score_text, (WIDTH - 75 - score_text.get_width() // 2, 15))
        screen.blit(score_label, (WIDTH - 75 - score_label.get_width() // 2, 48))
        
        diff_colors = [WHITE, GREEN, YELLOW, ORANGE, RED, (255, 0, 100)]
        diff_color = diff_colors[min(difficulty_level - 1, 5)]
        diff_text = small_font.render(f"STUFE {difficulty_level}", True, diff_color)
        screen.blit(diff_text, (WIDTH - 115, 72))
        
        if game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 170))
            screen.blit(overlay, (0, 0))
            
            over_text = big_font.render("WIPEOUT!", True, RED)
            score_final = font.render(f"Endpunktzahl: {score}", True, WHITE)
            restart_text = font.render("Drücke R für Neustart oder Q zum Beenden", True, YELLOW)
            
            screen.blit(over_text, (WIDTH // 2 - over_text.get_width() // 2, HEIGHT // 2 - 70))
            screen.blit(score_final, (WIDTH // 2 - score_final.get_width() // 2, HEIGHT // 2 + 10))
            screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 70))
        
        if won:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 100))
            screen.blit(overlay, (0, 0))
            
            for _ in range(60):
                rx = random.randint(0, WIDTH)
                ry = random.randint(0, HEIGHT)
                pygame.draw.circle(screen, random.choice([YELLOW, WHITE, ORANGE, PINK, CYAN]), 
                                 (rx, ry), random.randint(2, 10))
            
            win_text = big_font.render("AWESOME!", True, YELLOW)
            win_outline = big_font.render("AWESOME!", True, BLACK)
            
            screen.blit(win_outline, (WIDTH // 2 - win_text.get_width() // 2 + 4, HEIGHT // 2 - 70 + 4))
            screen.blit(win_text, (WIDTH // 2 - win_text.get_width() // 2, HEIGHT // 2 - 70))
            
            score_final = font.render(f"Punktzahl: {score}", True, WHITE)
            restart_text = font.render("Drücke R für Neustart oder Q zum Beenden", True, WHITE)
            
            screen.blit(score_final, (WIDTH // 2 - score_final.get_width() // 2, HEIGHT // 2 + 10))
            screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 70))
    
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
