import pygame
import random
import sys
import asyncio
import math

# Initialize Pygame and Mixer
pygame.init()
pygame.mixer.init()

# Get screen resolution for centering
info = pygame.display.Info()
SCREEN_WIDTH, SCREEN_HEIGHT = info.current_w, info.current_h

# Constants
GRID_SIZE = 4
TILE_SIZE = 100
TILE_MARGIN = 12
GRID_TOTAL_SIZE = (GRID_SIZE * TILE_SIZE) + ((GRID_SIZE + 1) * TILE_MARGIN)
START_X = (SCREEN_WIDTH - GRID_TOTAL_SIZE) // 2
START_Y = (SCREEN_HEIGHT - GRID_TOTAL_SIZE) // 2

# Colors
BG_COLOR = (250, 248, 239)
GRID_BG = (187, 173, 160)
TEXT_DARK = (119, 110, 101)
TEXT_LIGHT = (249, 246, 242)

TILE_COLORS = {
    0: (205, 193, 180), 2: (238, 228, 218), 4: (237, 224, 200),
    8: (242, 177, 121), 16: (245, 149, 99), 32: (246, 124, 95),
    64: (246, 94, 59), 128: (237, 207, 114), 256: (237, 204, 97),
    512: (237, 200, 80), 1024: (237, 197, 63), 2048: (237, 194, 46)
}

class SoundManager:
    @staticmethod
    def play_move():
        try:
            s = pygame.mixer.Sound(buffer=bytes([128 + int(10 * math.sin(i/2)) for i in range(1000)]))
            s.set_volume(0.1)
            s.play()
        except: pass

    @staticmethod
    def play_merge():
        try:
            s = pygame.mixer.Sound(buffer=bytes([128 + int(20 * math.sin(i/1.5)) for i in range(1500)]))
            s.set_volume(0.2)
            s.play()
        except: pass

class Tile:
    def __init__(self, value, x, y):
        self.value = value
        self.x, self.y = x, y 
        self.old_x, self.old_y = x, y 
        self.anim_progress = 1.0 
        self.scale = 0.0 

class Game2048:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.FULLSCREEN)
        self.clock = pygame.time.Clock()
        self.font_big = pygame.font.SysFont('arial', 70, bold=True)
        self.font_score = pygame.font.SysFont('arial', 35, bold=True)
        self.font_small = pygame.font.SysFont('arial', 25, bold=True)
        self.reset_game()

    def reset_game(self):
        self.grid = [[None] * GRID_SIZE for _ in range(GRID_SIZE)]
        self.score = 0
        self.game_over = False
        self.add_new_tile()
        self.add_new_tile()

    def add_new_tile(self):
        # FIXED: used 'c' consistently in the comprehension
        empty = [(r, c) for r in range(GRID_SIZE) for c in range(GRID_SIZE) if self.grid[r][c] is None]
        if empty:
            r, c = random.choice(empty)
            val = 2 if random.random() < 0.9 else 4
            self.grid[r][c] = Tile(val, c, r)

    def handle_move(self, direction):
        if self.game_over: return
        moved = False
        merged_pos = set()
        
        dr, dc = 0, 0
        rows = range(GRID_SIZE)
        cols = range(GRID_SIZE)
        
        if direction == "UP": dr, rows = -1, range(1, GRID_SIZE)
        elif direction == "DOWN": dr, rows = 1, range(GRID_SIZE - 2, -1, -1)
        elif direction == "LEFT": dc, cols = -1, range(1, GRID_SIZE)
        elif direction == "RIGHT": dc, cols = 1, range(GRID_SIZE - 2, -1, -1)

        for r in rows:
            for c in cols:
                tile = self.grid[r][c]
                if not tile: continue
                
                curr_r, curr_c = r, c
                while 0 <= curr_r + dr < GRID_SIZE and 0 <= curr_c + dc < GRID_SIZE:
                    next_r, next_c = curr_r + dr, curr_c + dc
                    target = self.grid[next_r][next_c]
                    
                    if not target:
                        self.grid[next_r][next_c] = tile
                        self.grid[curr_r][curr_c] = None
                        tile.old_x, tile.old_y = tile.x, tile.y
                        tile.x, tile.y = next_c, next_r
                        tile.anim_progress = 0.0
                        curr_r, curr_c = next_r, next_c
                        moved = True
                    elif target.value == tile.value and (next_r, next_c) not in merged_pos:
                        self.score += tile.value * 2
                        target.value *= 2
                        self.grid[curr_r][curr_c] = None
                        tile.x, tile.y = next_c, next_r
                        tile.anim_progress = 0.0
                        merged_pos.add((next_r, next_c))
                        moved = True
                        SoundManager.play_merge()
                        break
                    else: break

        if moved:
            if not merged_pos: SoundManager.play_move()
            self.add_new_tile()
            if not self.can_move(): self.game_over = True

    def can_move(self):
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                if not self.grid[r][c]: return True
                val = self.grid[r][c].value
                if r < GRID_SIZE-1 and self.grid[r+1][c] and self.grid[r+1][c].value == val: return True
                if c < GRID_SIZE-1 and self.grid[r][c+1] and self.grid[r][c+1].value == val: return True
        return False

    def draw(self):
        self.screen.fill(BG_COLOR)
        
        # UI
        score_txt = self.font_score.render(f"Score: {self.score}", True, TEXT_DARK)
        self.screen.blit(score_txt, (START_X, START_Y - 60))

        # Grid BG
        pygame.draw.rect(self.screen, GRID_BG, (START_X, START_Y, GRID_TOTAL_SIZE, GRID_TOTAL_SIZE), border_radius=10)

        # Tiles
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                # Empty slot
                ex = START_X + TILE_MARGIN + c * (TILE_SIZE + TILE_MARGIN)
                ey = START_Y + TILE_MARGIN + r * (TILE_SIZE + TILE_MARGIN)
                pygame.draw.rect(self.screen, TILE_COLORS[0], (ex, ey, TILE_SIZE, TILE_SIZE), border_radius=5)
                
                tile = self.grid[r][c]
                if tile:
                    if tile.anim_progress < 1.0: tile.anim_progress = min(1.0, tile.anim_progress + 0.15)
                    if tile.scale < 1.0: tile.scale = min(1.0, tile.scale + 0.15)

                    vx = tile.old_x + (tile.x - tile.old_x) * tile.anim_progress
                    vy = tile.old_y + (tile.y - tile.old_y) * tile.anim_progress
                    
                    sx = START_X + TILE_MARGIN + vx * (TILE_SIZE + TILE_MARGIN)
                    sy = START_Y + TILE_MARGIN + vy * (TILE_SIZE + TILE_MARGIN)

                    s_size = int(TILE_SIZE * tile.scale)
                    off = (TILE_SIZE - s_size) // 2
                    
                    pygame.draw.rect(self.screen, TILE_COLORS.get(tile.value, TILE_COLORS[2048]), 
                                     (sx+off, sy+off, s_size, s_size), border_radius=5)
                    if tile.scale > 0.6:
                        txt = self.font_score.render(str(tile.value), True, TEXT_LIGHT if tile.value > 4 else TEXT_DARK)
                        self.screen.blit(txt, txt.get_rect(center=(sx+TILE_SIZE//2, sy+TILE_SIZE//2)))

        if self.game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((238, 228, 218, 200))
            self.screen.blit(overlay, (0, 0))
            msg = self.font_big.render("Game Over!", True, TEXT_DARK)
            self.screen.blit(msg, msg.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 40)))
            sub = self.font_small.render("Tap to Restart", True, TEXT_DARK)
            self.screen.blit(sub, sub.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 50)))

        pygame.display.flip()

    async def run(self):
        touch_start = None
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                    pygame.quit(); sys.exit()
                
                if self.game_over and (event.type == pygame.FINGERUP or event.type == pygame.MOUSEBUTTONUP):
                    self.reset_game()
                
                if event.type == pygame.FINGERDOWN: touch_start = (event.x, event.y)
                if event.type == pygame.FINGERUP and touch_start:
                    dx, dy = event.x - touch_start[0], event.y - touch_start[1]
                    if abs(dx) > abs(dy) and abs(dx) > 0.05: self.handle_move("RIGHT" if dx > 0 else "LEFT")
                    elif abs(dy) > 0.05: self.handle_move("DOWN" if dy > 0 else "UP")
                    touch_start = None

            self.draw()
            await asyncio.sleep(0)
            self.clock.tick(60)

if __name__ == "__main__":
    asyncio.run(Game2048().run())
