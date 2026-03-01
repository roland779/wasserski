# 🏄 SURFER - 90s Tropical Ride

A fun, nostalgic arcade-style surfing game built with Pygame. Dodge obstacles, rack up points, and ride the waves in this vibrant 90s-themed adventure!

## 🎮 Features

- **🌐 Multilingual Support**: Play in English, German, or Spanish with language selection at startup
- **🎵 90s Vibes**: Procedurally generated music and authentic retro sound effects
- **📈 Dynamic Difficulty**: 6 progressive difficulty levels that increase as your score grows
- **✨ Particle Effects**: Water spray, collision explosions, and twinkling stars
- **🎨 Colorful Visuals**: Gradient skies, animated waves, and detailed character animation
- **🏆 Progressive Obstacles**: Sharks, jellyfish, boats, and massive tankers to dodge

## 📋 Requirements

- Python 3.7+
- Pygame

## 🚀 Installation

### 1. Install Python
Download and install Python from [python.org](https://www.python.org/downloads/)

### 2. Install Pygame
```bash
pip install pygame
```

### 3. Run the Game
```bash
python wasserski.py
```

## 🎮 How to Play

### Language Selection
When you start the game, you'll be presented with a language selection screen:
- Use **↑ Arrow Up** and **↓ Arrow Down** to select your language
- Press **ENTER** to confirm and proceed to the game

### Game Controls
- **↑ Arrow Up**: Move surfer up
- **↓ Arrow Down**: Move surfer down  
- **← Arrow Left**: Move surfer left
- **→ Arrow Right**: Move surfer right
- **ENTER**: Start the game (from welcome screen)
- **R**: Restart the game (from game over/victory screen)
- **Q**: Quit the game anytime

## 🎯 Game Rules

### Objective
Collect **1000 points** to win and complete your tropical surfing adventure!

### Gameplay
- Dodge incoming obstacles (boats, jellyfish, sharks, and massive tankers)
- Avoid collisions or lose a life
- Start with **3 lives**
- Points are earned by successfully dodging obstacles
- The longer you survive, the higher your score

### Obstacles

#### 🦈 Sharks
Fast, aggressive predators that move quickly through the water. One of the trickiest obstacles!

#### 🪼 Jellyfish
Colorful and mesmerizing, but dangerous! Float gracefully with trailing tentacles and searching eyes.

#### ⛴️ Boats
Classic maritime hazards with sails. Medium speed and size, great for racking up early points.

#### 🚢 Tankers
Extra‑large, detailed cargo behemoths loaded with containers, railings, smokestacks and a raised command bridge. They occupy a big portion of the screen – slow-moving but punishing if you clip one!

### Difficulty Levels
The game automatically scales in difficulty as you progress:

| Level | Score Range | Speed | Spawn Rate |
|-------|------------|-------|-----------|
| 1     | 0-150     | 4.0x  | Slow      |
| 2     | 150-350   | 5.0x  | Medium    |
| 3     | 350-550   | 6.5x  | Fast      |
| 4     | 550-750   | 8.0x  | Very Fast |
| 5     | 750-900   | 10.0x | Extreme   |
| 6     | 900+      | 12.0x | Insane    |

## 🔊 Audio Features

The game includes procedurally generated 90s-style sound effects:
- **Crash Sound**: Descending tone when you collide
- **Dodge Sound**: Upward sweep when you successfully avoid an obstacle
- **Point Sound**: Arcade-style ascending tone
- **Menu Sounds**: Classic blip sounds for menu navigation
- **Background Music**: Looping tropical-themed melody with drums and bass

## 🎨 Graphics

- **Gradient Sky**: Smooth sunset colors with animated sun rays
- **Animated Ocean**: Multi-layer wave system with foam particles
- **Detailed Character**: Character with smooth animation and movement physics
- **Twinkling Stars**: Added atmospheric effect in the sky
- **Particle Systems**: Collision effects and water spray

## 🌍 Language Support

The game is fully translated into:
- **English** (English)
- **Deutsch** (German) - Default language
- **Español** (Spanish)

All UI elements, instructions, and messages are dynamically translated based on your selection.

## 🛠️ Technical Details

### Architecture
- Built with Pygame for cross-platform compatibility
- Procedurally generated audio (no external sound files needed)
- Object-oriented particle system
- Type-hinted Python code with comprehensive documentation

### Code Structure
- ~1200 lines of well-documented Python code
- Modular design with separate functions for rendering, logic, and sound
- Multilingual translation system with dynamic language selection
- Dynamic difficulty scaling algorithm
- 4 unique obstacle types with custom graphics

## 📝 Version History

- **v1.1** (March 2026): Obstacle update with new Jellyfish and Tanker designs, language selection GUI, expanded 90s sound library
- **v1.0** (March 2026): Initial release with documentation

## 🎓 Educational Value

This game demonstrates several programming concepts:
- Procedural sound waveform generation
- Particle system implementation
- Collision detection and physics
- Game state management
- UI/UX design patterns
- Internationalization (i18n)
- Object-oriented programming

## 🤝 Contributing

Feel free to fork, modify, and enhance the game! Some ideas:
- Additional languages
- Power-up items
- High score saving
- Mobile controls
- Level progression system

## 📄 License

This project is open source and available for personal and educational use.

---

**Have fun and happy surfing! 🌊**
