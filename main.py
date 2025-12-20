import pygame
import random
import sys
import asyncio
import math
from array import array

# Initialize Pygame and Mixer
pygame.init()
pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)

# Get screen resolution for centering
info = pygame.display.Info()
SCREEN_WIDTH, SCREEN_HEIGHT = info.current_w, info.current_h

# Constants
GRID_SIZE = 4
TILE_SIZE = 100
TILE_MARGIN = 12
GRID_TOTAL_SIZE = (GRID_SIZE * TILE_SIZE) + ((GRID_SIZE + 1) * TILE_MARGIN)
START_X = (SCREEN_WIDTH - GRID_TOTAL_SIZE) // 2
START_Y = (SCREEN_HEIGHT - GRID_TOTAL_SIZE) // 2 + 40

# Colors
BG_COLOR = (250, 248, 239)
GRID_BG = (187, 173, 160)
TEXT_DARK = (119, 110, 101)
TEXT_LIGHT = (249, 246, 242)
GOLD = (255, 215, 0)
BTN_COLOR = (143, 122, 102)
BTN_HOVER = (165, 142, 120)

TILE_COLORS = {
    0: (205, 193, 180), 2: (238, 228, 218), 4: (237, 224, 200),
    8: (242, 177, 121), 16: (245, 149, 99), 32: (246, 124, 95),
    64: (246, 94, 59), 128: (237, 207, 114), 256: (237, 204, 97),
    512: (237, 200, 80), 1024: (237, 197, 63), 2048: (237, 194, 46),
    4096: (60, 58, 50), 8192: (60, 58, 50)
}

class SoundManager:
    """Enhanced sound manager with better audio generation"""
    
    @staticmethod
    def generate_tone(frequency, duration, volume=0.3):
        """Generate a clean sine wave tone"""
        sample_rate = 22050
        n_samples = int(sample_rate * duration)
        buf = array('h', [int(32767 * volume * math.sin(2 * math.pi * frequency * i / sample_rate)) 
                          for i in range(n_samples)])
        return pygame.mixer.Sound(buffer=buf)
    
    @staticmethod
    def play_move():
        """Play sound for tile movement"""
        try:
            sound = SoundManager.generate_tone(300, 0.08, 0.15)
            sound.play()
        except: pass

    @staticmethod
    def play_merge():
        """Play sound for tile merging"""
        try:
            sound = SoundManager.generate_tone(600, 0.12, 0.2)
            sound.play()
        except: pass
    
    @staticmethod
    def play_win():
        """Play victory sound"""
        try:
            for freq in [523, 659, 784]:
                sound = SoundManager.generate_tone(freq, 0.15, 0.25)
                sound.play()
                pygame.time.wait(100)
        except: pass
    
    @staticmethod
    def play_lose():
        """Play game over sound"""
        try:
            sound = SoundManager.generate_tone(200, 0.4, 0.2)
            sound.play()
        except: pass
    
    @staticmethod
    def play_click():
        """Play button click sound"""
        try:
            sound = SoundManager.generate_tone(800, 0.05, 0.15)
            sound.play()
        except: pass

class Tile:
    def __init__(self, value, x, y):
        self.value = value
        self.x, self.y = x, y 
        self.old_x, self.old_y = x, y 
        self.anim_progress = 1.0 
        self.scale = 0.0 
        self.is_new = True

class Game2048:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.FULLSCREEN)
        pygame.display.set_caption("2048 Game")
        self.clock = pygame.time.Clock()
        
        # Fonts
        self.font_title = pygame.font.SysFont('arial', 90, bold=True)
        self.font_big = pygame.font.SysFont('arial', 70, bold=True)
        self.font_score = pygame.font.SysFont('arial', 35, bold=True)
        self.font_medium = pygame.font.SysFont('arial', 28, bold=True)
        self.font_small = pygame.font.SysFont('arial', 22, bold=True)
        
        # Game state
        self.scene = "HOME"  # HOME, GAME
        self.high_score = 0
        self.won_2048 = False
        self.reset_game()

    def reset_game(self):
        self.grid = [[None] * GRID_SIZE for _ in range(GRID_SIZE)]
        self.score = 0
        self.game_over = False
        self.won_2048 = False
        self.move_count = 0
        self.add_new_tile()
        self.add_new_tile()

    def add_new_tile(self):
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
        
        if direction == "UP": 
            dr, rows = -1, range(1, GRID_SIZE)
        elif direction == "DOWN": 
            dr, rows = 1, range(GRID_SIZE - 2, -1, -1)
        elif direction == "LEFT": 
            dc, cols = -1, range(1, GRID_SIZE)
        elif direction == "RIGHT": 
            dc, cols = 1, range(GRID_SIZE - 2, -1, -1)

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
                        target.scale = 0.0  # Reset scale for pop animation
                        self.grid[curr_r][curr_c] = None
                        merged_pos.add((next_r, next_c))
                        moved = True
                        SoundManager.play_merge()
                        
                        # Check for 2048 win
                        if target.value == 2048 and not self.won_2048:
                            self.won_2048 = True
                            SoundManager.play_win()
                        break
                    else: 
                        break

        if moved:
            self.move_count += 1
            if not merged_pos: 
                SoundManager.play_move()
            self.add_new_tile()
            if not self.can_move(): 
                self.game_over = True
                if self.score > self.high_score:
                    self.high_score = self.score
                SoundManager.play_lose()

    def can_move(self):
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                if not self.grid[r][c]: return True
                val = self.grid[r][c].value
                if r < GRID_SIZE-1 and self.grid[r+1][c] and self.grid[r+1][c].value == val: return True
                if c < GRID_SIZE-1 and self.grid[r][c+1] and self.grid[r][c+1].value == val: return True
        return False

    def draw_button(self, text, x, y, w, h, mouse_pos):
        """Draw a button and return if hovered"""
        mx, my = mouse_pos
        hovered = x <= mx <= x + w and y <= my <= y + h
        
        color = BTN_HOVER if hovered else BTN_COLOR
        pygame.draw.rect(self.screen, color, (x, y, w, h), border_radius=10)
        
        txt = self.font_medium.render(text, True, TEXT_LIGHT)
        txt_rect = txt.get_rect(center=(x + w//2, y + h//2))
        self.screen.blit(txt, txt_rect)
        
        return hovered

    def draw_home(self, mouse_pos):
        """Draw home screen"""
        self.screen.fill(BG_COLOR)
        
        # Title
        title = self.font_title.render("2048", True, TEXT_DARK)
        title_rect = title.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//3 - 50))
        self.screen.blit(title, title_rect)
        
        # Subtitle
        subtitle = self.font_small.render("Join the tiles, get to 2048!", True, TEXT_DARK)
        sub_rect = subtitle.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//3 + 20))
        self.screen.blit(subtitle, sub_rect)
        
        # High Score
        if self.high_score > 0:
            hs_text = self.font_score.render(f"🏆 High Score: {self.high_score}", True, GOLD)
            hs_rect = hs_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 40))
            self.screen.blit(hs_text, hs_rect)
        
        # Play Button
        btn_w, btn_h = 300, 70
        btn_x = SCREEN_WIDTH//2 - btn_w//2
        btn_y = SCREEN_HEIGHT//2 + 40
        play_hovered = self.draw_button("PLAY GAME", btn_x, btn_y, btn_w, btn_h, mouse_pos)
        
        # Instructions
        inst_y = SCREEN_HEIGHT - 150
        instructions = [
            "Use Arrow Keys or Swipe to move tiles",
            "Tiles with same number merge into one",
            "Press ESC to exit"
        ]
        for i, inst in enumerate(instructions):
            txt = self.font_small.render(inst, True, TEXT_DARK)
            txt_rect = txt.get_rect(center=(SCREEN_WIDTH//2, inst_y + i * 30))
            self.screen.blit(txt, txt_rect)
        
        return play_hovered

    def draw_game(self, mouse_pos):
        """Draw game screen"""
        self.screen.fill(BG_COLOR)
        
        # Score Panel
        score_panel_y = START_Y - 100
        
        # Current Score
        score_txt = self.font_score.render(f"Score: {self.score}", True, TEXT_DARK)
        self.screen.blit(score_txt, (START_X, score_panel_y))
        
        # High Score
        hs_txt = self.font_medium.render(f"Best: {self.high_score}", True, TEXT_DARK)
        self.screen.blit(hs_txt, (START_X + GRID_TOTAL_SIZE - hs_txt.get_width(), score_panel_y))
        
        # Move Counter
        moves_txt = self.font_small.render(f"Moves: {self.move_count}", True, TEXT_DARK)
        self.screen.blit(moves_txt, (START_X, score_panel_y + 45))
        
        # Back Button (top right corner)
        back_btn_w, back_btn_h = 120, 50
        back_btn_x = SCREEN_WIDTH - back_btn_w - 30
        back_btn_y = 30
        back_hovered = self.draw_button("← HOME", back_btn_x, back_btn_y, back_btn_w, back_btn_h, mouse_pos)

        # Grid Background
        pygame.draw.rect(self.screen, GRID_BG, 
                        (START_X, START_Y, GRID_TOTAL_SIZE, GRID_TOTAL_SIZE), 
                        border_radius=10)

        # Draw Tiles
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                # Empty slot
                ex = START_X + TILE_MARGIN + c * (TILE_SIZE + TILE_MARGIN)
                ey = START_Y + TILE_MARGIN + r * (TILE_SIZE + TILE_MARGIN)
                pygame.draw.rect(self.screen, TILE_COLORS[0], 
                               (ex, ey, TILE_SIZE, TILE_SIZE), border_radius=5)
                
                tile = self.grid[r][c]
                if tile:
                    # Animation updates
                    if tile.anim_progress < 1.0: 
                        tile.anim_progress = min(1.0, tile.anim_progress + 0.2)
                    if tile.scale < 1.0: 
                        tile.scale = min(1.0, tile.scale + 0.2)

                    # Calculate animated position
                    vx = tile.old_x + (tile.x - tile.old_x) * tile.anim_progress
                    vy = tile.old_y + (tile.y - tile.old_y) * tile.anim_progress
                    
                    sx = START_X + TILE_MARGIN + vx * (TILE_SIZE + TILE_MARGIN)
                    sy = START_Y + TILE_MARGIN + vy * (TILE_SIZE + TILE_MARGIN)

                    # Scale animation (for new and merged tiles)
                    s_size = int(TILE_SIZE * tile.scale)
                    off = (TILE_SIZE - s_size) // 2
                    
                    # Draw tile
                    color = TILE_COLORS.get(tile.value, TILE_COLORS[2048])
                    pygame.draw.rect(self.screen, color, 
                                   (sx+off, sy+off, s_size, s_size), border_radius=5)
                    
                    # Draw number
                    if tile.scale > 0.5:
                        font = self.font_score if tile.value < 1000 else self.font_medium
                        txt_color = TEXT_LIGHT if tile.value > 4 else TEXT_DARK
                        txt = font.render(str(tile.value), True, txt_color)
                        txt_rect = txt.get_rect(center=(sx+TILE_SIZE//2, sy+TILE_SIZE//2))
                        self.screen.blit(txt, txt_rect)

        # Win Message (2048 reached)
        if self.won_2048 and not self.game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((237, 194, 46, 150))
            self.screen.blit(overlay, (0, 0))
            
            win_txt = self.font_big.render("You Win! 🎉", True, TEXT_LIGHT)
            win_rect = win_txt.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 40))
            self.screen.blit(win_txt, win_rect)
            
            cont_txt = self.font_medium.render("Keep playing or press ESC", True, TEXT_LIGHT)
            cont_rect = cont_txt.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 20))
            self.screen.blit(cont_txt, cont_rect)

        # Game Over Overlay
        if self.game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((238, 228, 218, 200))
            self.screen.blit(overlay, (0, 0))
            
            msg = self.font_big.render("Game Over!", True, TEXT_DARK)
            msg_rect = msg.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 80))
            self.screen.blit(msg, msg_rect)
            
            final_score = self.font_score.render(f"Final Score: {self.score}", True, TEXT_DARK)
            score_rect = final_score.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 20))
            self.screen.blit(final_score, score_rect)
            
            if self.score == self.high_score and self.score > 0:
                new_hs = self.font_medium.render("🏆 New High Score!", True, GOLD)
                hs_rect = new_hs.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 30))
                self.screen.blit(new_hs, hs_rect)
            
            restart_txt = self.font_small.render("Tap to Restart or ESC for Menu", True, TEXT_DARK)
            restart_rect = restart_txt.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 80))
            self.screen.blit(restart_txt, restart_rect)
        
        return back_hovered

    async def run(self):
        touch_start = None
        
        while True:
            mouse_pos = pygame.mouse.get_pos()
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if self.scene == "GAME":
                            self.scene = "HOME"
                            SoundManager.play_click()
                        else:
                            pygame.quit()
                            sys.exit()
                    
                    # Arrow key controls
                    if self.scene == "GAME":
                        if event.key == pygame.K_UP:
                            self.handle_move("UP")
                        elif event.key == pygame.K_DOWN:
                            self.handle_move("DOWN")
                        elif event.key == pygame.K_LEFT:
                            self.handle_move("LEFT")
                        elif event.key == pygame.K_RIGHT:
                            self.handle_move("RIGHT")
                
                # Touch/Mouse controls
                if event.type == pygame.FINGERDOWN or event.type == pygame.MOUSEBUTTONDOWN:
                    mx = event.x * SCREEN_WIDTH if event.type == pygame.FINGERDOWN else event.pos[0]
                    my = event.y * SCREEN_HEIGHT if event.type == pygame.FINGERDOWN else event.pos[1]
                    
                    if self.scene == "HOME":
                        # Check play button
                        btn_w, btn_h = 300, 70
                        btn_x = SCREEN_WIDTH//2 - btn_w//2
                        btn_y = SCREEN_HEIGHT//2 + 40
                        
                        if btn_x <= mx <= btn_x + btn_w and btn_y <= my <= btn_y + btn_h:
                            self.scene = "GAME"
                            self.reset_game()
                            SoundManager.play_click()
                    
                    elif self.scene == "GAME":
                        # Check back button
                        back_btn_w, back_btn_h = 120, 50
                        back_btn_x = SCREEN_WIDTH - back_btn_w - 30
                        back_btn_y = 30
                        
                        if back_btn_x <= mx <= back_btn_x + back_btn_w and back_btn_y <= my <= back_btn_y + back_btn_h:
                            self.scene = "HOME"
                            SoundManager.play_click()
                        elif self.game_over:
                            self.reset_game()
                            SoundManager.play_click()
                    
                    if event.type == pygame.FINGERDOWN:
                        touch_start = (event.x, event.y)
                
                if event.type == pygame.FINGERUP and touch_start and self.scene == "GAME":
                    dx, dy = event.x - touch_start[0], event.y - touch_start[1]
                    if abs(dx) > abs(dy) and abs(dx) > 0.05:
                        self.handle_move("RIGHT" if dx > 0 else "LEFT")
                    elif abs(dy) > 0.05:
                        self.handle_move("DOWN" if dy > 0 else "UP")
                    touch_start = None

            # Draw current scene
            if self.scene == "HOME":
                self.draw_home(mouse_pos)
            elif self.scene == "GAME":
                self.draw_game(mouse_pos)

            pygame.display.flip()
            self.clock.tick(60)
            await asyncio.sleep(0)

if __name__ == "__main__":
    asyncio.run(Game2048().run())
