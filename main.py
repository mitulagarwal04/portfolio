import pygame
import asyncio
import webbrowser
import math
import random

# --- CONFIGURATION ---
WIDTH, HEIGHT = 960, 540
FPS = 60
GRAVITY = 0.8
LEVEL_LENGTH = 5000

# --- COLORS ---
# Defined palettes for Backgrounds
ZONE_COLORS = {
    "uni":   {"sky": (135, 206, 235), "ground": (34, 139, 34)},  # Blue Sky, Green Grass
    "mines": {"sky": (20, 20, 30),    "ground": (100, 100, 100)},# Dark Cave, Grey Stone
    "peaks": {"sky": (200, 230, 255), "ground": (255, 255, 255)},# Icy Blue, White Snow
    "castle":{"sky": (40, 0, 0),      "ground": (80, 40, 40)}    # Dark Red, Brick
}

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GOLD = (255, 215, 0)
GREEN = (0, 200, 0)
PIPE_HIGHLIGHT = (100, 230, 100)
PIPE_SHADOW = (0, 100, 0)
RED = (255, 0, 0)
BLUE_UI = (0, 0, 150)
LINK_BLUE = (100, 200, 255)

# --- CONTENT DATA ---
# Format: (Title, Description, Tech Stack, URL)
PROJECTS = {
    "bit": ("BIT Mesra", "Graduated with 8.15 CGPA. Focused on Data Structures, Algorithms, and Calculus.", "Education / C++", "https://bitmesra.ac.in"),
    "maxlife": ("MaxLife Internship", "Automated 40+ hours of manual Excel reporting using Python scripts.", "Python, SQL", "https://linkedin.com/in/mitulagarwal04"),
    "medanta_int": ("Medanta Intern", "Created Costing Dashboard identifying 12% savings in inventory.", "PowerBI, SQL", "https://github.com/mitulagarwal04"),
    "medanta_job": ("Medanta DS Role", "Fine-tuned Llama-3.2-3B on medical data achieving 95% accuracy.", "Llama-3, DeepSpeed", "https://huggingface.co/mitulagarwal04"),
    "ocr": ("Vision OCR Pipeline", "Built a pipeline using Llama-3.2-Vision to read handwritten prescriptions.", "Computer Vision", "https://github.com/mitulagarwal04"),
    "llm_scratch": ("LLMs From Scratch", "Designed Qwen3 & Gemma3 architectures from scratch. Implemented MoE.", "PyTorch, vLLM", "https://github.com/mitulagarwal04"),
    "agentic": ("Agentic AI Tools", "Built autonomous agents with memory (VectorDB) that execute Python code.", "LangChain, ChromaDB", "https://github.com/mitulagarwal04"),
}

LINKS = {
    "github": "https://github.com/mitulagarwal04",
    "linkedin": "https://linkedin.com/in/mitulagarwal04",
    "email": "mailto:mitulagarwal47@gmail.com",
    "resume": "https://your-resume-link.com" 
}

CHALLENGES = [
    "Fixed a Memory Leak!",
    "Solved Gradient Explosion.",
    "Debugged Race Condition.",
    "Optimized SQL Query.",
    "Handled Class Imbalance."
]

# --- ASSET GENERATOR ---
def create_block_sprite(type_name):
    s = pygame.Surface((40, 40))
    if type_name == "ground":
        s.fill((100, 60, 20)) # Dirt
        pygame.draw.rect(s, (34, 139, 34), (0,0,40,10)) # Grass top
    elif type_name == "stone":
        s.fill((100, 100, 100))
        pygame.draw.rect(s, (80, 80, 80), (0,0,40,40), 4)
    elif type_name == "snow":
        s.fill(WHITE)
        pygame.draw.rect(s, (200, 200, 255), (0,25,40,15))
    elif type_name == "q_block":
        s.fill(GOLD)
        pygame.draw.rect(s, (255, 230, 100), (0,0,40,40), 4)
        pygame.draw.circle(s, (200, 150, 0), (5,5), 2)
        pygame.draw.circle(s, (200, 150, 0), (35,5), 2)
        pygame.draw.circle(s, (200, 150, 0), (5,35), 2)
        pygame.draw.circle(s, (200, 150, 0), (35,35), 2)
        font = pygame.font.SysFont("monospace", 30, bold=True)
        s.blit(font.render("?", True, WHITE), (12, 2))
    elif type_name == "q_block_empty":
        s.fill((140, 90, 40))
        pygame.draw.rect(s, BLACK, (0,0,40,40), 2)
    elif type_name == "barrier": 
        s.fill((255, 0, 255))
        s.set_alpha(0) 
    return s

def create_player_sprite(color):
    s = pygame.Surface((32, 40), pygame.SRCALPHA)
    pygame.draw.rect(s, (0,0,200), (4, 20, 24, 20)) 
    pygame.draw.rect(s, color, (0, 20, 32, 10)) 
    pygame.draw.rect(s, (255, 200, 180), (6, 4, 20, 16)) 
    pygame.draw.rect(s, color, (4, 0, 24, 6)) 
    return s

def create_pipe_sprite(label, is_boring=False):
    s = pygame.Surface((60, 80))
    base_c = RED if is_boring else GREEN
    high_c = (255, 100, 100) if is_boring else PIPE_HIGHLIGHT
    shad_c = (100, 0, 0) if is_boring else PIPE_SHADOW
    
    s.fill(base_c)
    # Cylinder Effect
    pygame.draw.rect(s, high_c, (5, 0, 10, 80)) # Highlight
    pygame.draw.rect(s, shad_c, (45, 0, 15, 80)) # Shadow
    
    # Top Cap
    pygame.draw.rect(s, base_c, (0,0,60,25))
    pygame.draw.rect(s, high_c, (5,0,10,25))
    pygame.draw.rect(s, shad_c, (45,0,15,25))
    pygame.draw.rect(s, BLACK, (0,0,60,80), 2)
    pygame.draw.rect(s, BLACK, (0,25,60,2), 2)
    
    # Text on Pipe
    font = pygame.font.SysFont("monospace", 14, bold=True)
    txt = font.render(label, True, BLACK)
    # Rotate text vertically
    txt = pygame.transform.rotate(txt, 90)
    # Center text
    s.blit(txt, (20, 15))
    return s

def create_cloud_sprite():
    s = pygame.Surface((100, 60), pygame.SRCALPHA)
    pygame.draw.circle(s, (255, 255, 255, 240), (30, 30), 25)
    pygame.draw.circle(s, (255, 255, 255, 240), (50, 20), 30)
    pygame.draw.circle(s, (255, 255, 255, 240), (70, 30), 25)
    pygame.draw.rect(s, BLACK, (40, 25, 4, 8))
    pygame.draw.rect(s, BLACK, (55, 25, 4, 8))
    return s

def create_decor_sprite(type_name):
    # Background non-interactive elements
    s = pygame.Surface((100, 100), pygame.SRCALPHA)
    if type_name == "tree":
        pygame.draw.rect(s, (139, 69, 19), (40, 60, 20, 40)) # Trunk
        pygame.draw.circle(s, (34, 100, 34), (50, 50), 30) # Leaves
    elif type_name == "mountain":
        pygame.draw.polygon(s, (100, 100, 120), [(0, 100), (50, 0), (100, 100)])
        pygame.draw.polygon(s, WHITE, [(35, 30), (50, 0), (65, 30)]) # Snow cap
    elif type_name == "pillar":
        pygame.draw.rect(s, (60, 60, 60), (30, 10, 40, 90))
        pygame.draw.rect(s, (40, 40, 40), (25, 10, 50, 10)) # Cap
    return s

def wrap_text(text, font, max_width):
    words = text.split(' ')
    lines = []
    current_line = []
    for word in words:
        test_line = ' '.join(current_line + [word])
        if font.size(test_line)[0] < max_width:
            current_line.append(word)
        else:
            lines.append(' '.join(current_line))
            current_line = [word]
    lines.append(' '.join(current_line))
    return lines

# --- CLASSES ---

class GameState:
    START = 0
    PLAYING = 1
    MODAL = 2
    CHATTING = 3
    DYING = 4

class Camera:
    def __init__(self):
        self.offset_x = 0
    def update(self, target_x):
        self.offset_x = target_x - WIDTH // 3
        if self.offset_x < 0: self.offset_x = 0
        if self.offset_x > LEVEL_LENGTH - WIDTH: self.offset_x = LEVEL_LENGTH - WIDTH

class Decor(pygame.sprite.Sprite):
    def __init__(self, x, y, type_name):
        super().__init__()
        self.image = create_decor_sprite(type_name)
        self.rect = self.image.get_rect(bottomleft=(x, y))

class ChatCloud(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = create_cloud_sprite()
        self.rect = self.image.get_rect()
        self.rect.y = 50
        self.target_x = 100
        self.response = "Hi! Press 'T' to chat."
        self.user_input = ""
        self.is_active = False

    def update(self, player_rect, camera_offset):
        screen_x = player_rect.centerx - camera_offset
        screen_x = max(100, min(WIDTH - 150, screen_x))
        
        self.target_x = screen_x
        self.rect.centerx += (self.target_x - self.rect.centerx) * 0.1
        self.rect.y = 50 + math.sin(pygame.time.get_ticks() * 0.005) * 5

    def ask_llm(self):
        q = self.user_input.lower()
        if "skill" in q or "stack" in q: self.response = "Mitul knows Python, SQL, PyTorch, DeepSpeed & RAG."
        elif "work" in q: self.response = "He is a Data Scientist at Medanta."
        elif "llm" in q: self.response = "He builds LLMs from scratch (Qwen3) and fine-tunes Llama-3."
        elif "boring" in q: self.response = "Jump in the 'BORING' pipe to see the Resume!"
        else: self.response = "He is an AI Engineer. Ask about his Stack or Experience!"
        self.user_input = ""

class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image_normal = create_player_sprite((200, 0, 0))
        self.image_die = pygame.transform.flip(self.image_normal, False, True) 
        self.image = self.image_normal
        self.rect = self.image.get_rect(topleft=(x, y))
        self.vel_x = 0
        self.vel_y = 0
        self.speed = 6
        self.jump_power = -15
        self.on_ground = False
        self.last_safe_pos = (x, y)
        self.standing_on_pipe = None
        
        self.last_input_time = pygame.time.get_ticks()
        self.is_ghost = False
        self.ghost_timer = 0

    def trigger_death(self):
        self.image = self.image_die
        self.vel_y = -12
        self.on_ground = False

    def respawn(self):
        self.image = self.image_normal
        self.rect.topleft = self.last_safe_pos
        self.rect.y -= 40
        self.vel_y = 0
        self.vel_x = 0
        self.is_ghost = False

    def update(self, platforms, blocks, pipes, manual_ghost_toggle):
        current_time = pygame.time.get_ticks()
        keys = pygame.key.get_pressed()
        
        if manual_ghost_toggle:
            self.is_ghost = not self.is_ghost
            self.last_input_time = current_time

        input_x = 0
        jump_cmd = False
        
        if keys[pygame.K_LEFT] or keys[pygame.K_RIGHT] or keys[pygame.K_SPACE]:
            self.last_input_time = current_time
            if not manual_ghost_toggle: self.is_ghost = False
        
        if current_time - self.last_input_time > 5000:
            self.is_ghost = True

        if not self.is_ghost:
            if keys[pygame.K_LEFT]: input_x = -1
            if keys[pygame.K_RIGHT]: input_x = 1
            if keys[pygame.K_SPACE]: jump_cmd = True
        else:
            input_x = 1
            self.ghost_timer += 1
            if self.ghost_timer > 40:
                if random.random() > 0.65: jump_cmd = True
                self.ghost_timer = 0
        
        self.vel_x = input_x * self.speed
        self.rect.x += int(self.vel_x)
        
        if self.rect.x < 0: self.rect.x = 0
        if self.rect.x > LEVEL_LENGTH - 32: self.rect.x = LEVEL_LENGTH - 32

        hits = pygame.sprite.spritecollide(self, platforms, False)
        hits.extend(pygame.sprite.spritecollide(self, blocks, False))
        hits.extend(pygame.sprite.spritecollide(self, pipes, False))
        for hit in hits:
            if self.vel_x > 0: self.rect.right = hit.rect.left
            elif self.vel_x < 0: self.rect.left = hit.rect.right
        
        if jump_cmd and self.on_ground:
            self.vel_y = self.jump_power
            self.on_ground = False
        
        self.vel_y += GRAVITY
        self.rect.y += int(self.vel_y)
        
        self.on_ground = False
        self.standing_on_pipe = None
        
        hits = pygame.sprite.spritecollide(self, platforms, False)
        hits.extend(pygame.sprite.spritecollide(self, pipes, False))
        block_hits = pygame.sprite.spritecollide(self, blocks, False)
        all_hits = hits + block_hits
        
        for hit in all_hits:
            if self.vel_y > 0:
                if self.rect.bottom <= hit.rect.bottom:
                    self.rect.bottom = hit.rect.top
                    self.vel_y = 0
                    self.on_ground = True
                    self.last_safe_pos = (self.rect.x, self.rect.y - 10)
                    if hit in pipes: self.standing_on_pipe = hit
                        
            elif self.vel_y < 0:
                if self.rect.top >= hit.rect.top:
                    self.rect.top = hit.rect.bottom
                    self.vel_y = 0
                    if hasattr(hit, 'bump'): return hit.bump()
        return None

class Block(pygame.sprite.Sprite):
    def __init__(self, x, y, data_key):
        super().__init__()
        self.image_full = create_block_sprite("q_block")
        self.image_empty = create_block_sprite("q_block_empty")
        self.image = self.image_full
        self.rect = self.image.get_rect(topleft=(x, y))
        self.data_key = data_key
        self.is_empty = False
    
    def bump(self):
        if not self.is_empty:
            self.is_empty = True
            self.image = self.image_empty
            return PROJECTS.get(self.data_key)
        return None

class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((32,32), pygame.SRCALPHA)
        pygame.draw.circle(self.image, (150, 50, 50), (16,16), 16)
        pygame.draw.rect(self.image, BLACK, (8, 8, 4, 8))
        pygame.draw.rect(self.image, BLACK, (20, 8, 4, 8))
        self.rect = self.image.get_rect(topleft=(x, y))
        self.vel_x = -2
        self.vel_y = 0
        self.challenge_text = random.choice(CHALLENGES)
    
    def update(self, platforms, pipes, barriers):
        self.vel_y += GRAVITY
        self.rect.y += int(self.vel_y)
        
        hits = pygame.sprite.spritecollide(self, platforms, False)
        for hit in hits:
            if self.vel_y > 0:
                self.rect.bottom = hit.rect.top
                self.vel_y = 0

        self.rect.x += self.vel_x
        hits = pygame.sprite.spritecollide(self, platforms, False)
        hits.extend(pygame.sprite.spritecollide(self, pipes, False))
        hits.extend(pygame.sprite.spritecollide(self, barriers, False))
        
        if hits or self.rect.x < 0:
            self.vel_x *= -1
            self.rect.x += self.vel_x * 2

class Pipe(pygame.sprite.Sprite):
    def __init__(self, x, y, label, url, is_boring=False):
        super().__init__()
        self.image = create_pipe_sprite(label, is_boring)
        self.rect = self.image.get_rect()
        self.rect.bottom = y
        self.rect.x = x
        self.url = url
        self.label = label

class Barrier(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = create_block_sprite("barrier")
        self.rect = self.image.get_rect(topleft=(x, y))

# --- LEVEL GENERATION ---
def generate_level():
    all_sprites = pygame.sprite.Group()
    platforms = pygame.sprite.Group()
    blocks = pygame.sprite.Group()
    enemies = pygame.sprite.Group()
    pipes = pygame.sprite.Group()
    barriers = pygame.sprite.Group()
    decor = pygame.sprite.Group()
    
    ground_y = HEIGHT - 40
    
    # --- DECORATION ---
    # Zone 1 Trees
    for x in range(0, 1000, 200):
        d = Decor(x + 50, ground_y, "tree")
        decor.add(d)
    # Zone 2 Mines
    # Zone 3 Mountains
    for x in range(2400, 3600, 400):
        d = Decor(x, ground_y + 20, "mountain")
        decor.add(d)
    # Zone 4 Pillars
    for x in range(3600, 4800, 300):
        d = Decor(x, ground_y, "pillar")
        decor.add(d)

    # --- PIPES AT START ---
    pipes.add(Pipe(150, ground_y, "BORING", LINKS["resume"], is_boring=True))
    pipes.add(Pipe(250, ground_y, "GITHUB", LINKS["github"]))
    pipes.add(Pipe(350, ground_y, "LINKEDIN", LINKS["linkedin"]))
    pipes.add(Pipe(450, ground_y, "EMAIL", LINKS["email"]))

    # --- ZONES ---
    create_platform(platforms, all_sprites, barriers, 0, ground_y, 30, "ground") 
    create_platform(platforms, all_sprites, barriers, 1300, ground_y, 30, "stone")
    create_platform(platforms, all_sprites, barriers, 2600, ground_y, 5, "snow")
    create_platform(platforms, all_sprites, barriers, 3600, ground_y, 40, "ground")
    
    # --- OBJECTS ---
    blocks.add(Block(600, ground_y - 120, "bit"))
    blocks.add(Block(800, ground_y - 120, "maxlife"))
    
    blocks.add(Block(1500, ground_y - 120, "medanta_int"))
    enemies.add(Enemy(1700, ground_y - 60))

    # Peaks (Reachable Stairs)
    base_x = 2800
    create_platform(platforms, all_sprites, barriers, base_x, ground_y - 100, 4, "snow")
    blocks.add(Block(base_x + 40, ground_y - 250, "medanta_job"))
    
    create_platform(platforms, all_sprites, barriers, base_x + 220, ground_y - 200, 4, "snow")
    blocks.add(Block(base_x + 260, ground_y - 350, "ocr"))

    create_platform(platforms, all_sprites, barriers, base_x + 440, ground_y - 300, 4, "snow")
    blocks.add(Block(base_x + 480, ground_y - 450, "llm_scratch"))

    # Castle
    blocks.add(Block(4000, ground_y - 120, "agentic"))
    enemies.add(Enemy(3800, ground_y - 60))

    # Add everything to all_sprites (Order matters for layering)
    for s in decor: all_sprites.add(s)
    for g in [blocks, enemies, pipes, barriers]:
        for s in g: all_sprites.add(s)
    
    return all_sprites, platforms, blocks, enemies, pipes, barriers

def create_platform(grp, all_grp, bar_grp, x, y, count, type_n):
    b_left = Barrier(x - 40, y - 40)
    bar_grp.add(b_left)
    all_grp.add(b_left)
    for i in range(count):
        p = pygame.sprite.Sprite()
        p.image = create_block_sprite(type_n)
        p.rect = p.image.get_rect(topleft=(x + i*40, y))
        grp.add(p)
        all_grp.add(p)
    b_right = Barrier(x + (count * 40), y - 40)
    bar_grp.add(b_right)
    all_grp.add(b_right)

# --- UI DRAWING ---
def draw_modal(screen, data):
    title, desc, stack, url = data
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 150))
    screen.blit(overlay, (0, 0))
    
    bw, bh = 700, 350
    bx, by = (WIDTH - bw)//2, (HEIGHT - bh)//2
    
    pygame.draw.rect(screen, WHITE, (bx-4, by-4, bw+8, bh+8))
    pygame.draw.rect(screen, BLUE_UI, (bx, by, bw, bh))
    
    font_t = pygame.font.SysFont("monospace", 28, bold=True)
    font_d = pygame.font.SysFont("monospace", 18)
    
    screen.blit(font_t.render(f"> {title}", True, GOLD), (bx+30, by+30))
    
    lines = wrap_text(desc, font_d, bw - 60)
    cy = by + 80
    for line in lines:
        screen.blit(font_d.render(line, True, WHITE), (bx+30, cy))
        cy += 25
    
    cy += 20
    screen.blit(font_d.render(f"DETAILS: {stack}", True, GREEN), (bx+30, cy))
    
    if url:
        cy += 40
        screen.blit(font_d.render(f"LINK: {url}", True, LINK_BLUE), (bx+30, cy))
    
    hint = font_d.render("[SPACE] Close", True, (200, 200, 200))
    screen.blit(hint, (bx + bw - hint.get_width() - 20, by + bh - 30))

def draw_chat(screen, chat_cloud):
    # Bubble renders BELOW the cloud now
    cloud_rect = chat_cloud.rect
    
    font = pygame.font.SysFont("arial", 16)
    
    # Calculate box content
    display_text = ""
    if chat_cloud.is_active:
        cursor = "_" if (pygame.time.get_ticks() // 500) % 2 == 0 else ""
        display_text = f"You: {chat_cloud.user_input}{cursor}"
    else:
        display_text = chat_cloud.response

    # Dynamic sizing
    lines = wrap_text(display_text, font, 280)
    box_h = max(60, len(lines) * 20 + 30)
    box_w = 300
    
    cx = cloud_rect.centerx - box_w // 2
    # Ensure box stays on screen
    cx = max(10, min(WIDTH - box_w - 10, cx))
    
    cy = cloud_rect.bottom + 10 # Draw BELOW cloud
    
    # Draw Bubble
    pygame.draw.rect(screen, WHITE, (cx, cy, box_w, box_h), border_radius=10)
    pygame.draw.rect(screen, BLACK, (cx, cy, box_w, box_h), 2, border_radius=10)
    # Triangle pointer up
    pygame.draw.polygon(screen, WHITE, [(cloud_rect.centerx, cy), (cloud_rect.centerx - 10, cy+10), (cloud_rect.centerx + 10, cy+10)])
    
    y_off = 10
    for line in lines:
        col = BLUE_UI if chat_cloud.is_active else BLACK
        screen.blit(font.render(line, True, col), (cx+10, cy+y_off))
        y_off += 20

# --- MAIN ---
async def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.SCALED | pygame.RESIZABLE)
    pygame.display.set_caption("Mitul's AI Portfolio")
    clock = pygame.time.Clock()
    
    all_sprites, platforms, blocks, enemies, pipes, barriers = generate_level()
    player = Player(100, HEIGHT-150)
    all_sprites.add(player)
    
    lakitu = ChatCloud()
    camera = Camera()
    state = GameState.START
    modal_data = None
    
    font_l = pygame.font.SysFont("monospace", 40, bold=True)
    
    running = True
    while running:
        toggle_ghost = False
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.KEYDOWN:
                if state == GameState.START and event.key == pygame.K_RETURN:
                    state = GameState.PLAYING
                
                elif state == GameState.CHATTING:
                    if event.key == pygame.K_RETURN:
                        lakitu.ask_llm()
                        # state = GameState.PLAYING # Optional: Keep chat open or close?
                    elif event.key == pygame.K_BACKSPACE:
                        lakitu.user_input = lakitu.user_input[:-1]
                    elif event.key == pygame.K_ESCAPE:
                        state = GameState.PLAYING
                        lakitu.is_active = False
                    else:
                        lakitu.user_input += event.unicode
                
                elif state == GameState.MODAL:
                    if event.key == pygame.K_SPACE:
                        state = GameState.PLAYING
                    elif event.key == pygame.K_l:
                        if modal_data[3]: webbrowser.open(modal_data[3])

                elif state == GameState.PLAYING:
                    if event.key == pygame.K_DOWN:
                        if player.standing_on_pipe:
                            webbrowser.open(player.standing_on_pipe.url)
                    elif event.key == pygame.K_r:
                        toggle_ghost = True
                    elif event.key == pygame.K_t:
                        state = GameState.CHATTING
                        lakitu.is_active = True
                        lakitu.user_input = ""

        if state == GameState.PLAYING:
            if player.rect.y > HEIGHT + 100:
                state = GameState.DYING
                player.trigger_death()
            
            if state != GameState.DYING:
                # Fix: Don't unpack inside main loop assignment to avoid the 5-item crash
                block_data = player.update(platforms, blocks, pipes, toggle_ghost)
                if block_data:
                    state = GameState.MODAL
                    modal_data = block_data # block_data is already (Title, Desc, Tech, URL)
                
                enemies.update(platforms, pipes, barriers)
                
                if not player.is_ghost:
                    e_hits = pygame.sprite.spritecollide(player, enemies, False)
                    for e in e_hits:
                        if player.vel_y > 0 and player.rect.bottom < e.rect.centery + 15:
                            player.vel_y = -10
                            e.kill()
                            state = GameState.MODAL
                            # Ensure 4 items passed here
                            modal_data = ("CHALLENGE BEATEN!", e.challenge_text, "Skill: Debugging", "")
                        else:
                            state = GameState.DYING
                            player.trigger_death()
                
                camera.update(player.rect.centerx)
        
        elif state == GameState.DYING:
            player.rect.y += int(player.vel_y)
            player.vel_y += GRAVITY
            if player.rect.y > HEIGHT + 200:
                player.respawn()
                state = GameState.PLAYING
        
        lakitu.update(player.rect, camera.offset_x)

        # DRAW
        px = player.rect.centerx
        zone = "uni"
        if 1300 < px <= 2600: zone = "mines"
        elif 2600 < px <= 3600: zone = "peaks"
        elif px > 3600: zone = "castle"
        screen.fill(ZONE_COLORS[zone]["sky"])

        if state == GameState.START:
            screen.fill(BLACK)
            t = font_l.render("MITUL'S AI PORTFOLIO", True, WHITE)
            s = font_l.render("PRESS ENTER", True, GOLD)
            screen.blit(t, (WIDTH//2 - t.get_width()//2, HEIGHT//2 - 50))
            screen.blit(s, (WIDTH//2 - s.get_width()//2, HEIGHT//2 + 20))
        else:
            for s in all_sprites:
                if s != lakitu:
                    screen.blit(s.image, s.rect.move(-camera.offset_x, 0))
            
            screen.blit(lakitu.image, (lakitu.rect.x, lakitu.rect.y))
            draw_chat(screen, lakitu)
            
            info = pygame.font.SysFont("monospace", 16, bold=True).render(
                "[R] Toggle AI | [T] Chat | Stand on Pipe + [DOWN]", True, BLACK)
            screen.blit(info, (20, 20))
            
            if player.is_ghost:
                g_txt = pygame.font.SysFont("monospace", 20, bold=True).render("AI AUTOPILOT ON", True, RED)
                screen.blit(g_txt, (20, HEIGHT-40))

            if state == GameState.MODAL:
                draw_modal(screen, modal_data)

        pygame.display.flip()
        clock.tick(FPS)
        await asyncio.sleep(0)

if __name__ == "__main__":
    asyncio.run(main())