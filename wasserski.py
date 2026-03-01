"""
SURFER - 90s Tropical Ride
A fun, colorful surfing game built with Pygame.

The player controls a surfer navigating waves while dodging dangerous ocean obstacles.
Dodge fast sharks, colorful jellyfish, speedy boats, and massive tankers to survive!
The game features progressive difficulty levels, procedural sound generation, and 
fully multilingual support (English, German, Spanish).

Obstacles:
    - 🦈 Sharks: Fast and aggressive hunters of the ocean
    - 🪼 Jellyfish: Colorful but dangerous with floating tentacles
    - ⛴️ Boats: Classic maritime obstacles with sails
    - 🚢 Tankers: Extra‑large, highly detailed cargo behemoths with containers, railings and smokestacks

Features:
    - Dynamic obstacle spawning with difficulty scaling
    - 6 difficulty levels with increasing speed and challenges
    - Procedurally generated music and authentic 90s sound effects
    - Particle systems for water spray and collision effects
    - Fully multilingual GUI (English, German, Spanish)
    - 90s tropical aesthetic with gradient effects and animations

Author: Game Developer
Version: 1.1
"""

import pygame
import random
import sys
import math
import array
import os
from typing import Dict, List, Tuple, Optional

pygame.init()
pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)

# ============================================================================
# MULTILINGUAL TRANSLATION SYSTEM
# ============================================================================

TRANSLATIONS: Dict[str, Dict[str, str]] = {
    'en': {  # English
        'arrow_keys': 'Arrow keys to move',
        'dodge_objects': 'Dodge the obstacles!',
        'win_condition': 'Collect 1000 points to win',
        'press_enter': 'Press ENTER to start',
        'level': 'LEVEL',
        'points': 'POINTS',
        'final_score': 'Final score:',
        'score': 'Score:',
        'wipeout': 'WIPEOUT!',
        'awesome': 'AWESOME!',
        'restart_prompt': 'Press R to restart or Q to quit',
        'select_language': 'SELECT LANGUAGE',
        'start_game': 'START GAME',
    },
    'de': {  # German
        'arrow_keys': 'Pfeiltasten zum Bewegen',
        'dodge_objects': 'Weiche den Gegenständen aus!',
        'win_condition': 'Sammle 1000 Punkte um zu gewinnen',
        'press_enter': 'Drücke ENTER zum Starten',
        'level': 'STUFE',
        'points': 'PUNKTE',
        'final_score': 'Endpunktzahl:',
        'score': 'Punktzahl:',
        'wipeout': 'WIPEOUT!',
        'awesome': 'AWESOME!',
        'restart_prompt': 'Drücke R für Neustart oder Q zum Beenden',
        'select_language': 'SPRACHE WÄHLEN',
        'start_game': 'SPIEL STARTEN',
    },
    'es': {  # Spanish
        'arrow_keys': 'Teclas de flecha para mover',
        'dodge_objects': '¡Esquiva los obstáculos!',
        'win_condition': 'Reúne 1000 puntos para ganar',
        'press_enter': 'Presiona ENTER para comenzar',
        'level': 'NIVEL',
        'points': 'PUNTOS',
        'final_score': 'Puntuación final:',
        'score': 'Puntuación:',
        'wipeout': '¡CAÍDA!',
        'awesome': '¡INCREÍBLE!',
        'restart_prompt': 'Presiona R para reiniciar o Q para salir',
        'select_language': 'SELECCIONA IDIOMA',
        'start_game': 'INICIAR JUEGO',
    }
}

# Global language setting (mutable)
CURRENT_LANGUAGE = ['de']  # Use list to make it mutable across functions

def translate(key: str) -> str:
    """
    Get translated string for given key in current language.
    
    Args:
        key: Translation key to look up
        
    Returns:
        Translated string, or key itself if not found
    """
    return TRANSLATIONS.get(CURRENT_LANGUAGE[0], {}).get(key, key)

# ============================================================================
# GAME CONSTANTS
# ============================================================================

WIDTH, HEIGHT = 900, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Surfer - 90s Tropical Ride")
clock = pygame.time.Clock()

# ============================================================================
# COLOR PALETTE
# ============================================================================

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# Sky and sun colors
SUN_TOP = (255, 200, 50)
SUN_BOTTOM = (255, 120, 0)
SKY_TOP = (255, 100, 50)
SKY_MID = (255, 180, 100)
SKY_BOTTOM = (255, 220, 150)

# Ocean colors
OCEAN_DARK = (20, 60, 120)
OCEAN_MID = (30, 100, 180)
OCEAN_LIGHT = (60, 150, 220)
FOAM = (240, 250, 255)

# Accent colors (used for obstacles, particles, UI)
RED = (220, 50, 50)
ORANGE = (255, 140, 0)
YELLOW = (255, 220, 0)
PINK = (255, 150, 200)
PURPLE = (180, 100, 200)
GREEN = (50, 180, 50)
DARK_GREEN = (30, 120, 30)
CYAN = (0, 200, 220)
BLUE = (50, 150, 255)

# ============================================================================
# FONTS
# ============================================================================

font = pygame.font.Font(None, 48)
big_font = pygame.font.Font(None, 80)
small_font = pygame.font.Font(None, 28)

# ============================================================================
# SURFER AND GAME STATE
# ============================================================================

surfer_width, surfer_height = 80, 120
surfer_x = 150
surfer_y = HEIGHT - 200
surfer_speed = 8  # Pixels per frame

# Obstacle and particle lists
obstacles: List[Dict] = []  # Active obstacles on screen
particles: List[Dict] = []  # Collision particles
spray_particles: List[Dict] = []  # Water spray from surfer
stars: List[Dict] = []  # Twinkling stars
wave_foams: List[Dict] = []  # Animated foam on waves

# Game state flags
lives = 3
score = 0
game_over = False
won = False
game_started = False
demo_mode = False  # Auto-pilot mode where AI steers the surfer
language_selected = False  # Added for language selection screen

# Difficulty and spawning
obstacle_speed = 5
spawn_timer = 0
spawn_rate = 50
difficulty_level = 1

# Animation timers
wave_time = 0
game_time = 0

# ============================================================================
# SOUND GENERATION FUNCTIONS
# ============================================================================

def create_crash_sound() -> Optional[pygame.mixer.Sound]:
    """
    Procedurally generate a crash/collision sound effect.
    
    Creates a descending frequency sound with noise for a realistic crash effect.
    Uses a quadratic envelope to fade out the sound smoothly.
    
    Returns:
        pygame.mixer.Sound: Generated crash sound, or None if generation fails
    """
    try:
        duration = 0.5
        sample_rate = 22050
        n_samples = int(duration * sample_rate)
        
        buf = array.array('h', [0] * n_samples)
        for i in range(n_samples):
            t = float(i) / sample_rate
            envelope = (1.0 - t / duration) ** 2
            
            low_freq = 80 * (1 + 2 * t)
            noise = (random.random() * 2 - 1) * 0.3
            
            value = int(15000 * envelope * (
                math.sin(2 * math.pi * low_freq * t) * 0.5 +
                math.sin(2 * math.pi * low_freq * 1.5 * t) * 0.3 +
                noise
            ))
            buf[i] = max(-32768, min(32767, value))
        
        sound = pygame.mixer.Sound(buffer=buf)
        sound.set_volume(0.7)
        return sound
    except Exception as e:
        print(f"Sound error: {e}")
        return None

def create_background_music() -> Optional[pygame.mixer.Sound]:
    """
    Procedurally generate loopable background music.
    
    Creates a 3-second tropical-themed tune with:
    - Bass line with set note sequence
    - Melody with bright tones
    - Kick drum pattern
    - Hi-hat percussion
    
    Returns:
        pygame.mixer.Sound: Generated music, or None if generation fails
    """
    try:
        duration = 3.0
        sample_rate = 22050
        n_samples = int(duration * sample_rate)
        
        buf = array.array('h', [0] * n_samples)
        
        bass_seq = [55, 55, 73, 73, 82, 82, 73, 55]
        melody_seq = [220, 277, 330, 330, 294, 330, 370, 440]
        
        for i in range(n_samples):
            t = float(i) / sample_rate
            
            beat_idx = int(t * 1.5) % 8
            beat_pos = (t * 1.5) % 1
            
            bass_env = math.exp(-beat_pos * 8)
            bass = int(2500 * bass_env * math.sin(2 * math.pi * bass_seq[beat_idx] * t))
            
            mel_env = math.exp(-beat_pos * 12) * 0.4
            mel = int(1200 * mel_env * math.sin(2 * math.pi * melody_seq[beat_idx] * t))
            mel += int(800 * mel_env * math.sin(2 * math.pi * melody_seq[beat_idx] * 2 * t))
            
            kick_pos = (t * 2) % 1
            kick_env = math.exp(-kick_pos * 20)
            kick = int(4000 * kick_env * math.sin(2 * math.pi * 55 * t))
            
            hihat_pos = (t * 8) % 1
            hihat = int(300 * math.exp(-hihat_pos * 30) * (1 if random.random() > 0.3 else 0))
            
            combined = bass + mel + kick + hihat
            combined = max(-32768, min(32767, combined))
            
            buf[i] = combined
        
        music_sound = pygame.mixer.Sound(buffer=buf)
        music_sound.set_volume(0.6)
        return music_sound
    except Exception as e:
        print(f"Sound error: {e}")
        return None

collect_sound = None
crash_sound = create_crash_sound()
bg_music = create_background_music()

def create_dodge_sound() -> Optional[pygame.mixer.Sound]:
    """
    Procedurally generate a positive 'dodge' sound effect.
    
    Creates a rising frequency tone with harmonics for a pleasant,
    rewarding sound when successfully dodging an obstacle.
    
    Returns:
        pygame.mixer.Sound: Generated dodge sound, or None if generation fails
    """
    try:
        duration = 0.25
        sample_rate = 22050
        n_samples = int(duration * sample_rate)
        
        buf = array.array('h', [0] * n_samples)
        for i in range(n_samples):
            t = float(i) / sample_rate
            envelope = (1.0 - t / duration) ** 1.5
            
            freq_start = 600
            freq_end = 1200
            freq = freq_start + (freq_end - freq_start) * (t / duration)
            
            value = int(10000 * envelope * (
                math.sin(2 * math.pi * freq * t) +
                0.5 * math.sin(4 * math.pi * freq * t) +
                0.25 * math.sin(8 * math.pi * freq * t)
            ))
            buf[i] = max(-32768, min(32767, value))
        
        sound = pygame.mixer.Sound(buffer=buf)
        sound.set_volume(0.5)
        return sound
    except Exception as e:
        print(f"Sound error: {e}")
        return None

dodge_sound = create_dodge_sound()

def create_powerup_sound() -> Optional[pygame.mixer.Sound]:
    """
    Procedurally generate a retro 90s powerup sound.
    
    Creates an ascending chord-like sound effect typical of 90s games.
    
    Returns:
        pygame.mixer.Sound: Generated powerup sound, or None if generation fails
    """
    try:
        duration = 0.5
        sample_rate = 22050
        n_samples = int(duration * sample_rate)
        
        buf = array.array('h', [0] * n_samples)
        freqs = [440, 550, 660]  # A major chord
        
        for i in range(n_samples):
            t = float(i) / sample_rate
            envelope = (1.0 - t / duration) ** 1.2
            
            value = 0
            for idx, freq in enumerate(freqs):
                phase = t * (1 + idx * 0.2)
                value += int(8000 * envelope * math.sin(2 * math.pi * freq * phase))
            
            buf[i] = max(-32768, min(32767, value // len(freqs)))
        
        sound = pygame.mixer.Sound(buffer=buf)
        sound.set_volume(0.6)
        return sound
    except Exception as e:
        print(f"Sound error: {e}")
        return None

def create_menu_select_sound() -> Optional[pygame.mixer.Sound]:
    """
    Procedurally generate a menu selection sound (blip).
    
    Creates a short blip sound typical of retro video game menus.
    
    Returns:
        pygame.mixer.Sound: Generated menu sound, or None if generation fails
    """
    try:
        duration = 0.15
        sample_rate = 22050
        n_samples = int(duration * sample_rate)
        
        buf = array.array('h', [0] * n_samples)
        
        for i in range(n_samples):
            t = float(i) / sample_rate
            envelope = (1.0 - t / duration) ** 2
            
            value = int(8000 * envelope * math.sin(2 * math.pi * 880 * t))
            buf[i] = max(-32768, min(32767, value))
        
        sound = pygame.mixer.Sound(buffer=buf)
        sound.set_volume(0.5)
        return sound
    except Exception as e:
        print(f"Sound error: {e}")
        return None

def create_point_sound() -> Optional[pygame.mixer.Sound]:
    """
    Procedurally generate a point collection sound (upwards sweep).
    
    Creates a classic arcade point collection sound.
    
    Returns:
        pygame.mixer.Sound: Generated point sound, or None if generation fails
    """
    try:
        duration = 0.3
        sample_rate = 22050
        n_samples = int(duration * sample_rate)
        
        buf = array.array('h', [0] * n_samples)
        
        for i in range(n_samples):
            t = float(i) / sample_rate
            envelope = (1.0 - t / duration) ** 1.5
            
            freq_start = 400
            freq_end = 1200
            freq = freq_start + (freq_end - freq_start) * (t / duration)
            
            value = int(6000 * envelope * math.sin(2 * math.pi * freq * t))
            buf[i] = max(-32768, min(32767, value))
        
        sound = pygame.mixer.Sound(buffer=buf)
        sound.set_volume(0.4)
        return sound
    except Exception as e:
        print(f"Sound error: {e}")
        return None

powerup_sound = create_powerup_sound()
menu_select_sound = create_menu_select_sound()
point_sound = create_point_sound()

def init_environment() -> None:
    """
    Initialize static environment elements (stars and wave foam).
    
    Creates random star positions for twinkling effect and foam particles
    that animate on the water surface.
    """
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

# ============================================================================
# RENDERING FUNCTIONS - ENVIRONMENT
# ============================================================================

def draw_sky() -> None:
    """
    Render the sky with gradient colors and animated sun.
    
    Creates a multi-layered sky:
    1. Vertical color gradient from sky_top to sky_bottom
    2. Animated sun with rays rotating based on wave_time
    3. Twinkling stars in the upper half
    """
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
    
    # Draw sun with concentric circles
    sun_x, sun_y = WIDTH - 150, 120
    pygame.draw.circle(screen, (255, 100, 0), (sun_x, sun_y), 70)
    pygame.draw.circle(screen, (255, 180, 50), (sun_x, sun_y), 55)
    pygame.draw.circle(screen, (255, 255, 150), (sun_x, sun_y), 40)
    
    # Draw rotating sun rays
    for ray in range(12):
        angle = ray * 0.5 + wave_time * 0.5
        start = (sun_x + math.cos(angle) * 45, sun_y + math.sin(angle) * 45)
        end = (sun_x + math.cos(angle) * 120, sun_y + math.sin(angle) * 120)
        pygame.draw.line(screen, (255, 200, 50, 100), start, end, 8)
    
    # Draw twinkling stars
    global stars
    for star in stars:
        star['twinkle'] += 0.1
        alpha = int(150 + 100 * math.sin(star['twinkle']))
        if alpha > 255:
            alpha = 255
        size = max(1, star['size'])
        star_surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
        pygame.draw.circle(star_surf, (255, 255, 200), (size, size), size)
        star_surf.set_alpha(alpha)
        screen.blit(star_surf, (star['x'], star['y']))

def draw_ocean() -> None:
    """
    Render the ocean with animated waves and foam particles.
    
    Creates:
    1. Vertical ocean color gradient (dark to light)
    2. Multiple wave layers with sine wave patterns
    3. Animated foam particles that drift across the water
    """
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
    
    # Draw animated wave layers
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
    
    # Draw animated foam particles
    for foam in wave_foams:
        foam['x'] -= foam['speed']
        if foam['x'] < -foam['width']:
            foam['x'] = WIDTH + random.randint(50, 200)
        foam['phase'] += 0.1
        foam_y = foam['y'] + math.sin(foam['phase']) * 5
        
        alpha = int(150 + 100 * math.sin(foam['phase']))
        foam_surf = pygame.Surface((foam['width'], 15), pygame.SRCALPHA)
        pygame.draw.ellipse(foam_surf, (255, 255, 255), (0, 0, foam['width'], 15))
        foam_surf.set_alpha(alpha)
        screen.blit(foam_surf, (foam['x'], foam_y))

def draw_surfer(x: int, y: int) -> None:
    """
    Render the player character (surfer with surfboard).
    
    Draws a detailed surfer character consisting of:
    - Surfboard with colored stripes
    - Body with arms animated based on wave motion
    - Head with hair, eyes, smile, and blush
    - Water spray particles behind the surfer
    
    Args:
        x: Screen X coordinate for surfer position
        y: Screen Y coordinate for surfer position
    """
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
        pygame.draw.circle(screen, WHITE, (ex + 1, eye_y), 1)
    
    # Draw an animated, cheerful smile
    smile_y = head_y + 18
    smile_animation = math.sin(wave_time * 2.5) * 0.15 + 0.85  # Pulsing smile effect
    
    # Draw outer lip (bottom of smile)
    smile_points = []
    for i in range(0, 21):
        angle = (i / 20) * math.pi
        curve = math.sin(angle) ** 1.5
        mouth_x = head_x - 10 + (i / 20) * 20
        mouth_y = smile_y + curve * 10 * smile_animation
        smile_points.append((mouth_x, mouth_y))
    
    pygame.draw.lines(screen, (220, 80, 80), False, smile_points, 3)
    
    # Draw upper lip line
    pygame.draw.line(screen, (200, 60, 60), (head_x - 10, smile_y), (head_x + 10, smile_y), 2)
    
    # Draw teeth/tooth details (subtle)
    teeth_gap = 20 / 4
    for tooth in range(4):
        tooth_x = head_x - 8 + tooth * (teeth_gap / 1.5)
        pygame.draw.line(screen, (240, 240, 240), (tooth_x, smile_y + 1), (tooth_x, smile_y + 4), 1)
    
    # Enhanced cheek blush (bigger and more rosy)
    blush_y = head_y + 14
    pygame.draw.ellipse(screen, (255, 160, 160), (head_x - 18, blush_y, 14, 10))
    pygame.draw.ellipse(screen, (255, 180, 180), (head_x - 16, blush_y + 1, 11, 8))
    pygame.draw.ellipse(screen, (255, 160, 160), (head_x + 4, blush_y, 14, 10))
    pygame.draw.ellipse(screen, (255, 180, 180), (head_x + 6, blush_y + 1, 11, 8))
    
    arm_angle = math.sin(wave_time * 2) * 20
    
    pygame.draw.line(screen, (255, 200, 150), (x + 30 + body_sway, y + 50), 
                    (x + 60 + body_sway + arm_angle, y + 65 + arm_angle * 0.5), 10)
    pygame.draw.circle(screen, (255, 200, 150), (int(x + 62 + body_sway + arm_angle), int(y + 67 + arm_angle * 0.5)), 6)
    
    pygame.draw.line(screen, (255, 200, 150), (x + 50 + body_sway, y + 50), 
                    (x + 20 + body_sway - arm_angle * 0.5, y + 60 + arm_angle * 0.3), 10)
    pygame.draw.circle(screen, (255, 200, 150), (int(x + 18 + body_sway - arm_angle * 0.5), int(y + 62 + arm_angle * 0.3)), 6)
    
    if random.random() < 0.3:
        add_spray_particle(x + surfer_width // 2, y + surfer_height - 30)

# ============================================================================
# RENDERING FUNCTIONS - PARTICLES
# ============================================================================

def add_spray_particle(x: int, y: int) -> None:
    """
    Create water spray particles at the given position.
    
    Used for the continuous spray from the surfer's board as they move.
    
    Args:
        x: X coordinate to spawn spray
        y: Y coordinate to spawn spray
    """
    for _ in range(3):
        spray_particles.append({
            'x': x + random.randint(-20, 20),
            'y': y,
            'vx': random.uniform(-4, 4),
            'vy': random.uniform(-6, -2),
            'life': 25,
            'size': random.randint(3, 8)
        })

def add_dodge_splash(x: int, y: int) -> None:
    """
    Create a larger splash effect when successfully dodging an obstacle.
    
    Args:
        x: X coordinate for splash center
        y: Y coordinate for splash center
    """
    for _ in range(12):
        spray_particles.append({
            'x': x + random.randint(-30, 30),
            'y': y,
            'vx': random.uniform(-6, 6),
            'vy': random.uniform(-10, -3),
            'life': 35,
            'size': random.randint(5, 12)
        })

def draw_spray() -> None:
    """
    Update and render all spray particles on screen.
    
    Particles fall with gravity and fade out over time with alpha blending.
    """
    for p in spray_particles[:]:
        p['x'] += p['vx']
        p['y'] += p['vy']
        p['vy'] += 0.2
        p['life'] -= 1
        
        if p['life'] > 0:
            size = max(1, int(p['size']))
            alpha = int(p['life'] / 25 * 200)
            surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(surf, (255, 255, 255), (size, size), size)
            surf.set_alpha(alpha)
            screen.blit(surf, (int(p['x'] - size), int(p['y'] - size)))
        else:
            spray_particles.remove(p)

def draw_obstacle(obs: Dict) -> None:
    """
    Render an obstacle on screen.
    
    Draws different visual representations based on obstacle type:
    - 'boat': White/gray boat hull with sail and cabin
    - 'jellyfish': Pink dome body with purple tentacles and eyes
    - 'tanker': Massive cargo ship with containers and bridge (now larger)
    - 'shark': Dark fish shape with dorsal fin and eye
    
    Args:
        obs: Obstacle dictionary with 'type', 'x', 'y', 'width', 'height' keys.

    Note:
        The obstacle's ``x`` and ``y`` positions are updated by subtracting
        floating-point speed values during gameplay.  To ensure that all
        drawing operations and Python ``range`` calls receive integer values,
        the coordinates are cast to ``int`` here before use.  ``w`` and ``h``
        remain integers, but intermediate computations (e.g. container spacing)
        may produce floats, so those are converted as needed below.
    """
    obs_type = obs['type']
    # cast moving coordinates to ints for drawing routines that expect them
    x = int(obs['x'])
    y = int(obs['y'])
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
        
    elif obs_type == 'jellyfish':
        # Draw jellyfish bell (dome)
        pygame.draw.ellipse(screen, (255, 100, 200), (x, y, w, h // 2))
        pygame.draw.ellipse(screen, (255, 150, 220), (x + 5, y + 5, w - 10, h // 2 - 10))
        
        # Draw tentacles
        tentacle_color = (200, 100, 180)
        for i in range(5):
            tentacle_x = x + w // 5 + i * (w // 5)
            pygame.draw.line(screen, tentacle_color, (tentacle_x, y + h // 2), (tentacle_x + random.randint(-10, 10), y + h), 3)
        
        # Draw eyes
        eye_y = y + h // 4
        for eye_x in [x + w // 3, x + 2 * w // 3]:
            pygame.draw.circle(screen, (50, 50, 50), (eye_x, eye_y), 4)
        
    elif obs_type == 'tanker':
        # Draw tanker hull
        pygame.draw.rect(screen, (40, 40, 40), (x, y + h // 2, w, h // 2))
        pygame.draw.rect(screen, (60, 60, 60), (x + 5, y + h // 2 + 5, w - 10, h // 2 - 10))
        
        # Draw cargo containers/tanks
        for i in range(4):
            container_x = int(x + 5 + i * (w / 4.5))
            pygame.draw.rect(screen, (100, 100, 120), (container_x, y + 8, w // 5, h // 2 - 12), border_radius=4)
            pygame.draw.rect(screen, (120, 120, 140), (container_x + 2, y + 10, w // 5 - 4, h // 2 - 16), border_radius=3)
            # Add container labels/hatches
            pygame.draw.line(screen, (80, 80, 100), (container_x + 2, y + 20), (container_x + w // 5 - 2, y + 20), 1)
        
        # Draw deck railings
        pygame.draw.line(screen, (150, 150, 150), (x + 5, y + h // 2 - 2), (x + w - 5, y + h // 2 - 2), 2)
        for rail_x in range(int(x + 10), int(x + w - 10), 15):
            pygame.draw.line(screen, (150, 150, 150), (rail_x, y + h // 2 - 2), (rail_x, y + h // 2 + 3), 1)
        
        # Draw portholes on hull
        for port_x in [x + w // 6, x + w // 2.5, x + 4 * w // 5]:
            pygame.draw.circle(screen, (50, 50, 50), (port_x, y + 3 * h // 4), 4)
            pygame.draw.circle(screen, (80, 80, 100), (port_x, y + 3 * h // 4), 3)
        
        # Draw bridge/cabin
        pygame.draw.rect(screen, (50, 50, 50), (x + 3 * w // 4 - 15, y, 35, h // 2 + 5))
        pygame.draw.rect(screen, (100, 100, 100), (x + 3 * w // 4 - 13, y + 2, 31, h // 2 + 1))
        
        # Draw large window on bridge
        pygame.draw.rect(screen, (150, 180, 220), (x + 3 * w // 4 - 10, y + 6, 12, 12), border_radius=2)
        pygame.draw.rect(screen, (100, 100, 100), (x + 3 * w // 4 - 10, y + 6, 12, 12), border_radius=2, width=1)
        
        # Draw second window
        pygame.draw.rect(screen, (150, 180, 220), (x + 3 * w // 4 + 5, y + 8, 8, 8), border_radius=1)
        pygame.draw.rect(screen, (100, 100, 100), (x + 3 * w // 4 + 5, y + 8, 8, 8), border_radius=1, width=1)
        
        # Draw smokestacks/funnels
        pygame.draw.rect(screen, (60, 60, 60), (x + 3 * w // 4 - 12, y - 10, 6, 10))
        pygame.draw.rect(screen, (80, 80, 80), (x + 3 * w // 4 + 2, y - 8, 5, 8))
        # Smokestack tops
        pygame.draw.circle(screen, (90, 90, 90), (x + 3 * w // 4 - 9, y - 10), 4)
        pygame.draw.circle(screen, (90, 90, 90), (x + 3 * w // 4 + 4, y - 8), 3)
        
        # Draw anchor
        pygame.draw.line(screen, (100, 100, 100), (x + 15, y + h // 2), (x + 15, y + h // 2 + 8), 2)
        pygame.draw.polygon(screen, (100, 100, 100), [(x + 12, y + h // 2 + 8), (x + 18, y + h // 2 + 8), (x + 15, y + h // 2 + 13)])
        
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

def draw_particles() -> None:
    """
    Update and render collision particles.
    
    Particles fall with gravity, fade out with alpha blending, and
    are removed when their life reaches zero.
    """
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

def add_collision_particles(x: int, y: int) -> None:
    """
    Create explosion-like particles for collision effects.
    
    Generates colorful particles that burst outward from impact point.
    
    Args:
        x: X coordinate for collision
        y: Y coordinate for collision
    """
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

def draw_hearts() -> None:
    """
    Render life hearts in the top-left corner of the screen.
    
    Each red heart represents one remaining life.
    """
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

# ============================================================================
# RENDERING FUNCTIONS - SCREENS AND UI
# ============================================================================

def draw_start_screen() -> None:
    """
    Render the game start/title screen.
    
    Displays title, instructions (in current language), and menu options
    to either PLAY or watch a DEMO with auto-pilot.
    """
    draw_sky()
    draw_ocean()
    
    title = big_font.render("SURFER", True, YELLOW)
    title_outline = big_font.render("SURFER", True, BLACK)
    
    box = pygame.Surface((450, 450), pygame.SRCALPHA)
    pygame.draw.rect(box, (0, 30, 80, 200), box.get_rect(), border_radius=25)
    screen.blit(box, (WIDTH // 2 - 225, HEIGHT // 2 - 225))
    
    pygame.draw.rect(screen, YELLOW, (WIDTH // 2 - 225, HEIGHT // 2 - 225, 450, 450), 4, border_radius=25)
    
    for ox, oy in [(4, 4), (-4, -4), (4, -4), (-4, 4)]:
        screen.blit(title_outline, (WIDTH // 2 - title.get_width() // 2 + ox, HEIGHT // 2 - 160 + oy))
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 2 - 160))
    
    subtitle = font.render("90s Tropical Ride", True, PINK)
    screen.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, HEIGHT // 2 - 90))
    
    # Menu options: PLAY and DEMO
    menu_options = [
        ('start_game', 'PLAY'),
        ('demo_mode', 'DEMO AUTO-PILOT')
    ]
    
    for i, (key, label) in enumerate(menu_options):
        color = ORANGE if start_menu_idx == i else WHITE
        opt_text = font.render(label, True, color)
        screen.blit(opt_text, (WIDTH // 2 - opt_text.get_width() // 2, HEIGHT // 2 + 30 + i * 50))
        
        if start_menu_idx == i:
            pointer = font.render("►", True, YELLOW)
            screen.blit(pointer, (WIDTH // 2 - opt_text.get_width() // 2 - 50, HEIGHT // 2 + 40 + i * 50))

# ============================================================================
# GAME LOGIC FUNCTIONS
# ============================================================================

def get_difficulty() -> Tuple[float, int]:
    """
    Calculate current difficulty based on score.
    
    Progressively increases obstacle speed and spawn rate as player
    accumulates points. Returns a tuple of (speed_multiplier, spawn_rate).
    
    Returns:
        Tuple[float, int]: (obstacle_speed_multiplier, spawn_interval)
    """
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

def reset_game() -> None:
    """
    Reset all game state for a new game.
    
    Clears obstacles, resets player position, lives, and score.
    Re-initializes the environment effects.
    """
    global surfer_x, surfer_y, obstacles, lives, score, game_over, won, spawn_timer, particles, spray_particles, game_time, game_started, demo_mode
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
    game_started = False
    demo_mode = False
    init_environment()

def get_ai_input() -> Tuple[bool, bool, bool, bool]:
    """
    Calculate AI steering input for demo mode auto-pilot.
    
    The AI scans for obstacles ahead and steers to avoid them.
    Returns a tuple of (up, down, left, right) movement flags.
    
    Returns:
        Tuple[bool, bool, bool, bool]: (move_up, move_down, move_left, move_right)
    """
    move_up = False
    move_down = False
    move_left = False
    move_right = False
    
    # Look ahead for obstacles in the flight path
    surfer_rect = pygame.Rect(surfer_x + 15, surfer_y + 20, surfer_width - 30, surfer_height - 50)
    
    # Find the closest obstacle
    closest_obs = None
    closest_dist = float('inf')
    
    for obs in obstacles:
        # Only consider obstacles ahead (to the right)
        if obs['x'] > surfer_x - 100:
            dist = obs['x'] - surfer_x
            if dist < closest_dist:
                closest_dist = dist
                closest_obs = obs
    
    # Predict collision and steer to avoid
    if closest_obs and closest_dist < 300:
        obs_center_y = closest_obs['y'] + closest_obs['height'] // 2
        surfer_center_y = surfer_y + surfer_height // 2
        
        # Create a danger zone
        obs_top = closest_obs['y'] - 20
        obs_bottom = closest_obs['y'] + closest_obs['height'] + 20
        
        # Steer away from obstacle
        if surfer_center_y < obs_top:
            move_up = True
        elif surfer_center_y > obs_bottom:
            move_down = True
        else:
            # Try to navigate around it horizontally
            if obs_center_y > surfer_center_y:
                move_up = True
            else:
                move_down = True
    else:
        # Keep surfer in middle of screen when no immediate threat
        center_y = HEIGHT // 2 + 100
        if surfer_y > center_y + 30:
            move_up = True
        elif surfer_y < center_y - 30:
            move_down = True
    
    return move_up, move_down, move_left, move_right

# ============================================================================
# MAIN GAME LOOP
# ============================================================================

init_environment()

# Language selection screen before game starts
selected_language_idx = 1  # Default to German
start_menu_idx = 0  # 0=PLAY, 1=DEMO
languages_list = [('en', 'English'), ('de', 'Deutsch'), ('es', 'Español')]

running = True
music_playing = False
language_selection_done = False

# Language selection loop
while not language_selection_done and running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            language_selection_done = True
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_q:
                running = False
                language_selection_done = True
            if event.key == pygame.K_UP:
                selected_language_idx = (selected_language_idx - 1) % 3
                if menu_select_sound:
                    menu_select_sound.play()
            if event.key == pygame.K_DOWN:
                selected_language_idx = (selected_language_idx + 1) % 3
                if menu_select_sound:
                    menu_select_sound.play()
            if event.key == pygame.K_RETURN:
                CURRENT_LANGUAGE[0] = languages_list[selected_language_idx][0]
                if menu_select_sound:
                    menu_select_sound.play()
                language_selection_done = True
    
    # Draw language selection screen
    draw_sky()
    draw_ocean()
    
    title = big_font.render(translate('select_language'), True, YELLOW)
    title_outline = big_font.render(translate('select_language'), True, BLACK)
    
    box = pygame.Surface((500, 350), pygame.SRCALPHA)
    pygame.draw.rect(box, (0, 30, 80, 200), box.get_rect(), border_radius=25)
    screen.blit(box, (WIDTH // 2 - 250, HEIGHT // 2 - 175))
    
    pygame.draw.rect(screen, YELLOW, (WIDTH // 2 - 250, HEIGHT // 2 - 175, 500, 350), 4, border_radius=25)
    
    for ox, oy in [(4, 4), (-4, -4), (4, -4), (-4, 4)]:
        screen.blit(title_outline, (WIDTH // 2 - title.get_width() // 2 + ox, HEIGHT // 2 - 120 + oy))
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 2 - 120))
    
    for i, (lang_code, lang_name) in enumerate(languages_list):
        color = ORANGE if i == selected_language_idx else WHITE
        y_pos = HEIGHT // 2 - 20 + i * 60
        lang_text = big_font.render(lang_name, True, color)
        screen.blit(lang_text, (WIDTH // 2 - lang_text.get_width() // 2, y_pos))
        
        if i == selected_language_idx:
            pointer = font.render("►", True, YELLOW)
            screen.blit(pointer, (WIDTH // 2 - lang_text.get_width() // 2 - 50, y_pos + 15))
    
    pygame.display.flip()
    clock.tick(60)

# Main game loop
while running:
    """
    Main game loop processes:
    1. Event handling (quit, start, restart, input)
    2. Game logic (movement, obstacle spawning, collision detection)
    3. Difficulty scaling (based on score)
    4. Rendering (all game elements and UI)
    5. Frame timing (60 FPS)
    """
    # Handle input events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_q:
                running = False
            if event.key == pygame.K_r and (game_over or won):
                reset_game()
            if event.key == pygame.K_RETURN and not game_started:
                # Start selected mode
                if start_menu_idx == 0:
                    demo_mode = False
                else:
                    demo_mode = True
                game_started = True
                if bg_music and not music_playing:
                    bg_music.play(-1)
                    music_playing = True
            # Menu navigation
            if event.key == pygame.K_UP and not game_started:
                start_menu_idx = (start_menu_idx - 1) % 2
                if menu_select_sound:
                    menu_select_sound.play()
            if event.key == pygame.K_DOWN and not game_started:
                start_menu_idx = (start_menu_idx + 1) % 2
                if menu_select_sound:
                    menu_select_sound.play()
    
    wave_time += 0.05
    game_time += 1
    
    # Render start screen or game
    if not game_started:
        draw_start_screen()
    else:
        draw_sky()
        draw_ocean()
        
        # Active gameplay
        if not game_over and not won:
            # Player movement
            if demo_mode:
                # Use AI auto-pilot steering
                move_up, move_down, move_left, move_right = get_ai_input()
            else:
                # Use keyboard input
                keys = pygame.key.get_pressed()
                move_up = keys[pygame.K_UP]
                move_down = keys[pygame.K_DOWN]
                move_left = keys[pygame.K_LEFT]
                move_right = keys[pygame.K_RIGHT]
            
            # Apply movement
            if move_up and surfer_y > HEIGHT // 2 + 50:
                surfer_y -= surfer_speed
            if move_down and surfer_y < HEIGHT - 80:
                surfer_y += surfer_speed
            if move_left and surfer_x > 0:
                surfer_x -= surfer_speed
            if move_right and surfer_x < WIDTH - surfer_width:
                surfer_x += surfer_speed
            
            # Get current difficulty settings
            speed_mult, spawn_rate_current = get_difficulty()
            
            # Spawn new obstacles
            spawn_timer += 1
            if spawn_timer >= spawn_rate_current:
                spawn_timer = 0
                
                obs_types = ['boat', 'shark', 'jellyfish', 'tanker']
                obs_type = random.choice(obs_types)
                
                sizes = {
                    'boat': (80, 45),
                    'shark': (65, 30),
                    'jellyfish': (45, 50),
                    'tanker': (140, 70)
                }
                w, h = sizes.get(obs_type, (40, 40))
                
                spawn_y = random.randint(HEIGHT // 2 + 80, HEIGHT - 100)
                obstacles.append({
                    'x': WIDTH + 50,
                    'y': spawn_y,
                    'initial_y': spawn_y,
                    'width': w,
                    'height': h,
                    'type': obs_type,
                    'speed': speed_mult * random.uniform(0.9, 1.1)
                })
            
            # Update obstacles
            for obs in obstacles[:]:
                obs['x'] -= obs['speed']
                
                # Level 6: Add lateral (seitlich) movement with sine wave oscillation
                if difficulty_level >= 6:
                    distance_traveled = (WIDTH + 50) - obs['x']
                    oscillation = math.sin(distance_traveled * 0.02) * 40
                    obs['y'] = obs['initial_y'] + oscillation
                    # Keep obstacle within playable vertical bounds
                    obs['y'] = max(HEIGHT // 2 + 80, min(HEIGHT - 100, obs['y']))
                
                if obs['x'] < -100:
                    obstacles.remove(obs)
                    score += 10
                    if dodge_sound:
                        dodge_sound.play()
                    add_dodge_splash(surfer_x + surfer_width // 2, surfer_y + surfer_height - 20)
            
            # Collision detection
            surfer_rect = pygame.Rect(surfer_x + 15, surfer_y + 20, surfer_width - 30, surfer_height - 50)
            
            for obs in obstacles[:]:
                obs_rect = pygame.Rect(obs['x'] + 8, obs['y'] + 8, obs['width'] - 16, obs['height'] - 16)
                
                if surfer_rect.colliderect(obs_rect):
                    add_collision_particles(surfer_x + surfer_width // 2, surfer_y + surfer_height // 2)
                    lives -= 1
                    obstacles.remove(obs)
                    
                    if crash_sound:
                        crash_sound.play()
                    
                    if lives <= 0:
                        game_over = True
            
            # Check win condition
            if score >= 1000:
                won = True
        
        # Render game elements
        draw_spray()
        
        for obs in obstacles:
            draw_obstacle(obs)
        
        draw_surfer(surfer_x, surfer_y)
        draw_particles()
        
        draw_hearts()
        
        # Render score display
        score_text = font.render(f"{score}", True, WHITE)
        score_label = small_font.render(translate('points'), True, WHITE)
        
        pygame.draw.rect(screen, (0, 0, 0, 150), (WIDTH - 140, 8, 130, 55), border_radius=12)
        pygame.draw.rect(screen, YELLOW, (WIDTH - 140, 8, 130, 55), 3, border_radius=12)
        
        screen.blit(score_text, (WIDTH - 75 - score_text.get_width() // 2, 15))
        screen.blit(score_label, (WIDTH - 75 - score_label.get_width() // 2, 48))
        
        # Render difficulty level
        diff_colors = [WHITE, GREEN, YELLOW, ORANGE, RED, (255, 0, 100)]
        diff_color = diff_colors[min(difficulty_level - 1, 5)]
        diff_text = small_font.render(f"{translate('level')} {difficulty_level}", True, diff_color)
        screen.blit(diff_text, (WIDTH - 115, 72))
        
        # Show demo mode indicator
        if demo_mode:
            demo_text = small_font.render("AUTO-PILOT", True, CYAN)
            screen.blit(demo_text, (10, 72))
        if game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 170))
            screen.blit(overlay, (0, 0))
            
            over_text = big_font.render(translate('wipeout'), True, RED)
            score_final = font.render(f"{translate('final_score')} {score}", True, WHITE)
            restart_text = font.render(translate('restart_prompt'), True, YELLOW)
            
            screen.blit(over_text, (WIDTH // 2 - over_text.get_width() // 2, HEIGHT // 2 - 70))
            screen.blit(score_final, (WIDTH // 2 - score_final.get_width() // 2, HEIGHT // 2 + 10))
            screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 70))
        
        # Victory screen
        if won:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 100))
            screen.blit(overlay, (0, 0))
            
            for _ in range(60):
                rx = random.randint(0, WIDTH)
                ry = random.randint(0, HEIGHT)
                pygame.draw.circle(screen, random.choice([YELLOW, WHITE, ORANGE, PINK, CYAN]), 
                                 (rx, ry), random.randint(2, 10))
            
            win_text = big_font.render(translate('awesome'), True, YELLOW)
            win_outline = big_font.render(translate('awesome'), True, BLACK)
            
            screen.blit(win_outline, (WIDTH // 2 - win_text.get_width() // 2 + 4, HEIGHT // 2 - 70 + 4))
            screen.blit(win_text, (WIDTH // 2 - win_text.get_width() // 2, HEIGHT // 2 - 70))
            
            score_final = font.render(f"{translate('score')} {score}", True, WHITE)
            restart_text = font.render(translate('restart_prompt'), True, WHITE)
            
            screen.blit(score_final, (WIDTH // 2 - score_final.get_width() // 2, HEIGHT // 2 + 10))
            screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 70))
    
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
