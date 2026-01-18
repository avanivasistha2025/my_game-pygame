import pygame
import sys
import math
import random


pygame.init()

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
SCREEN = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))

pygame.display.set_caption("Arena of the Void")
CLOCK = pygame.time.Clock()
FPS = 60


DARK_SPACE = (10, 10, 25)        
DEEP_PURPLE = (40, 20, 50)      
CRIMSON = (220, 50, 80)          
ENERGETIC_BLUE = (80, 180, 255)  
BRIGHT_YELLOW = (255, 255, 120)  
DARK_GREY = (30, 30, 45)        
HEALTH_GREEN = (80, 255, 120)    
ENGINE_ORANGE = (255, 100, 0)    
NEON_CYAN = (0, 255, 255)        
SHADOW_COLOR = (10, 10, 15)      

STARS = [(random.randint(0, SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT), random.randint(1, 3)) for _ in range(100)]

try:
    FONT_PATH = "assets/Montserrat-Bold.ttf"
    FONT_LARGE = pygame.font.Font(FONT_PATH if sys.platform.startswith('win') else None, 74)
    FONT_MEDIUM = pygame.font.Font(FONT_PATH if sys.platform.startswith('win') else None, 36)
    FONT_SMALL = pygame.font.Font(FONT_PATH if sys.platform.startswith('win') else None, 24)
except Exception:
    FONT_LARGE = pygame.font.Font(None, 74)
    FONT_MEDIUM = pygame.font.Font(None, 36)
    FONT_SMALL = pygame.font.Font(None, 24)

class Button:
    def __init__(self, x, y, width, height, text, action=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.action = action
        self.color_normal = DEEP_PURPLE
        self.color_hover = (60, 60, 80)
        self.color_text_normal = BRIGHT_YELLOW
        self.color_text_hover = NEON_CYAN  
        self.is_hovered = False


    def draw(self, surface, enabled=True):
        mouse_pos = pygame.mouse.get_pos()
        self.is_hovered = self.rect.collidepoint(mouse_pos)
       
        if not enabled:
            current_color = DARK_GREY
            text_color = (100, 100, 100)
        elif self.is_hovered:
            current_color = self.color_hover
            text_color = self.color_text_hover
        else:
            current_color = self.color_normal
            text_color = self.color_text_normal
           
        pygame.draw.rect(surface, current_color, self.rect, border_radius=5)
       
        if enabled and self.is_hovered:
            pygame.draw.rect(surface, ENERGETIC_BLUE, self.rect, 3, border_radius=5)

        text_surface = FONT_MEDIUM.render(self.text, True, text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)
       
    
        shadow_surface = FONT_MEDIUM.render(self.text, True, SHADOW_COLOR)
        surface.blit(shadow_surface, (text_rect.x + 2, text_rect.y + 2))
       
    
        surface.blit(text_surface, text_rect)


    def handle_event(self, event, enabled=True):
        if enabled and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.is_hovered and self.action:
                self.action()
                return True
        return False


class InputBox:
    def __init__(self, x, y, w, h, text=''):
        self.rect = pygame.Rect(x, y, w, h)
        self.color_inactive = DARK_GREY
        self.color_active = ENERGETIC_BLUE
        self.color = self.color_inactive
        self.text = text
        self.txt_surface = FONT_MEDIUM.render(text, True, NEON_CYAN)
        self.active = False
        self.max_length = 15


    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.active = True
            else:
                self.active = False
            self.color = self.color_active if self.active else self.color_inactive
       
        if event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_RETURN:
                self.active = False
            elif event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif len(self.text) < self.max_length:
                self.text += event.unicode
               
            self.txt_surface = FONT_MEDIUM.render(self.text, True, NEON_CYAN)


    def draw(self, surface):
        pygame.draw.rect(surface, DARK_GREY, self.rect, border_radius=5)
       
        surface.blit(self.txt_surface, (self.rect.x + 10, self.rect.y + 10))
        pygame.draw.rect(surface, self.color, self.rect, 3, border_radius=5)
       
        if self.active and pygame.time.get_ticks() % 1000 < 500:
            cursor_x = self.rect.x + 10 + self.txt_surface.get_width()
            pygame.draw.line(surface, NEON_CYAN, (cursor_x, self.rect.y + 10), (cursor_x, self.rect.y + self.rect.height - 10), 2)

class Player:
    def __init__(self, name="Starhawk"):
        self.name = name
        self.rect = pygame.Rect(SCREEN_WIDTH // 2 - 25, SCREEN_HEIGHT - 70, 50, 50)
        self.color = ENERGETIC_BLUE
        self.speed = 6
        self.max_health = 100
        self.health = self.max_health
        self.is_alive = True
       
        self.invulnerable_timer = 0
        self.invulnerable_duration = 60
        self.projectile_damage = 20


    def move(self, keys, boss_rect):
        if self.is_alive:
            horizon = boss_rect.bottom + 10
           
            if keys[pygame.K_LEFT] and self.rect.left > 20:
                self.rect.x -= self.speed
            if keys[pygame.K_RIGHT] and self.rect.right < SCREEN_WIDTH - 20:
                self.rect.x += self.speed
           
            if keys[pygame.K_UP]:
                new_y = self.rect.y - self.speed
                if new_y >= horizon:
                    self.rect.y = new_y
                else:
                    self.rect.top = horizon
           
            if keys[pygame.K_DOWN] and self.rect.bottom < SCREEN_HEIGHT - 20:
                self.rect.y += self.speed
   
    def take_damage(self, amount):
        if self.is_alive and self.invulnerable_timer == 0:
            self.health -= amount
            self.invulnerable_timer = self.invulnerable_duration
            if self.health <= 0:
                self.is_alive = False


    def update(self):
        if self.invulnerable_timer > 0:
            self.invulnerable_timer -= 1


    def draw(self, surface):
        if self.is_alive:
            if self.invulnerable_timer > 0 and self.invulnerable_timer % 10 < 5:
                ship_color = (255, 255, 255)
            else:
                ship_color = self.color


            cx, cy = self.rect.center
            w, h = self.rect.width, self.rect.height
           
            # 1. Engine Glow
            engine_pulse = 5 + 5 * math.sin(pygame.time.get_ticks() / 100)
            engine_height = 10 + engine_pulse
           
            engine_points = [
                (cx - w // 4, cy + h // 2),
                (cx + w // 4, cy + h // 2),
                (cx, cy + h // 2 + engine_height)
            ]
            pygame.draw.polygon(surface, ENGINE_ORANGE, engine_points)
           
            # 2.ship's body
            hull_points = [
                (cx, cy - h // 2),        
                (cx - w // 2, cy + h // 3),
                (cx - w // 4, cy + h // 2),
                (cx + w // 4, cy + h // 2),
                (cx + w // 2, cy + h // 3),
            ]
            pygame.draw.polygon(surface, ship_color, hull_points)
           
            # 3. Cockpit
            canopy_rect = pygame.Rect(cx - w // 8, cy - h // 4, w // 4, h // 4)
            pygame.draw.rect(surface, (10, 10, 20), canopy_rect, border_radius=2)
           
            self.draw_health_bar(surface)


    def draw_health_bar(self, surface):
        bar_x = 30
        bar_y = SCREEN_HEIGHT - 40
        bar_width = 150
        bar_height = 10
       
        pygame.draw.rect(surface, ENERGETIC_BLUE, (bar_x - 3, bar_y - 3, bar_width + 6, bar_height + 6), 2, 3)
        pygame.draw.rect(surface, DARK_GREY, (bar_x, bar_y, bar_width, bar_height), border_radius=3)


        current_health_width = (self.health / self.max_health) * bar_width
        pygame.draw.rect(surface, HEALTH_GREEN, (bar_x, bar_y, current_health_width, bar_height), border_radius=3)
       
        # Player Health Text
        name_text = FONT_SMALL.render(f"Ship: {self.name}", True, NEON_CYAN)
        surface.blit(FONT_SMALL.render(f"Ship: {self.name}", True, SHADOW_COLOR), (bar_x + 1, bar_y - 40 + 1))
        surface.blit(name_text, (bar_x, bar_y - 40))
       
        health_text = FONT_SMALL.render(f"HP: {self.health}", True, NEON_CYAN)
        surface.blit(health_text, (bar_x, bar_y - 25))

class Boss:
    def __init__(self):
        self.width = 180
        self.height = 70
        self.x = SCREEN_WIDTH // 2
        self.y = 100
        self.rect = pygame.Rect(self.x - self.width // 2, self.y - self.height // 2, self.width, self.height)
        self.color = CRIMSON
        self.max_health = 1000
        self.health = self.max_health
        self.is_alive = True
        self.shoot_timer = 0
        self.shoot_cooldown = 45
        self.contact_damage = 25


    def update(self):
        if self.is_alive:
            self.shoot_timer += 1


    def shoot(self, target_rect):
        if self.is_alive and self.shoot_timer >= self.shoot_cooldown:
            dx = target_rect.centerx - self.x
            dy = target_rect.centery - self.y
            distance = math.sqrt(dx**2 + dy**2)
           
            if distance > 0:
                speed = 6
                velocity_x = (dx / distance) * speed
                velocity_y = (dy / distance) * speed
                self.shoot_timer = 0
                return Projectile(self.x, self.y, velocity_x, velocity_y, color=CRIMSON, radius=12, damage=15)
        return None


    def draw(self, surface):
        if self.is_alive:
            cx, cy = self.x, self.y
            w, h = self.width, self.height
           
        
            hull_points = [
                (cx - w // 2, cy - h // 3),    
                (cx - w // 3, cy - h // 2),    
                (cx + w // 3, cy - h // 2),    
                (cx + w // 2, cy - h // 3),    
                (cx + w // 2, cy + h // 2),    
                (cx - w // 2, cy + h // 2)      
            ]
            pygame.draw.polygon(surface, DARK_GREY, hull_points)
           
            engine_h = 15 + 10 * math.sin(pygame.time.get_ticks() / 150)
            engine_glow = ENGINE_ORANGE
           
            pygame.draw.polygon(surface, engine_glow, [
                (cx - w // 3, cy + h // 2),
                (cx - w // 4, cy + h // 2),
                (cx - w // 4, cy + h // 2 + engine_h),
                (cx - w // 3, cy + h // 2 + engine_h),
            ])
            
            pygame.draw.polygon(surface, engine_glow, [
                (cx + w // 4, cy + h // 2),
                (cx + w // 3, cy + h // 2),
                (cx + w // 3, cy + h // 2 + engine_h),
                (cx + w // 4, cy + h // 2 + engine_h),
            ])
           
            cockpit_rect = pygame.Rect(cx - w // 4, cy - h // 2, w // 2, h // 4)
            pygame.draw.rect(surface, SHADOW_COLOR, cockpit_rect, border_radius=2)
           
            core_pulse = 20 + 5 * math.sin(pygame.time.get_ticks() / 150)
            pygame.draw.circle(surface, CRIMSON, (cx, cy + 5), int(core_pulse))
            pygame.draw.circle(surface, (255, 0, 0), (cx, cy + 5), 5)
           
            pygame.draw.polygon(surface, CRIMSON, hull_points, 2)
           
            self.draw_health_bar(surface)
       
    def draw_health_bar(self, surface):
        bar_x = SCREEN_WIDTH // 2 - 250
        bar_y = 20
        bar_width = 500
        bar_height = 25
       
        pygame.draw.rect(surface, CRIMSON, (bar_x - 3, bar_y - 3, bar_width + 6, bar_height + 6), 2, 5)
        pygame.draw.rect(surface, DARK_GREY, (bar_x, bar_y, bar_width, bar_height), border_radius=3)
       
        current_health_width = (self.health / self.max_health) * bar_width
        pygame.draw.rect(surface, HEALTH_GREEN, (bar_x, bar_y, current_health_width, bar_height), border_radius=3)
       
        # Add shadow to text
        text_shadow = FONT_SMALL.render(f"BOSS: VOID-SHIP ({self.health}/{self.max_health})", True, SHADOW_COLOR)
        surface.blit(text_shadow, (SCREEN_WIDTH // 2 - text_shadow.get_width() // 2 + 1, bar_y + bar_height // 2 - text_shadow.get_height() // 2 + 1))
       
        health_text = FONT_SMALL.render(f"BOSS: VOID-SHIP ({self.health}/{self.max_health})", True, BRIGHT_YELLOW)
        text_rect = health_text.get_rect(center=(SCREEN_WIDTH // 2, bar_y + bar_height // 2))
        surface.blit(health_text, text_rect)


class Projectile:
    def __init__(self, x, y, vx, vy, color, radius, damage):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.radius = radius
        self.damage = damage
        self.rect = pygame.Rect(x - radius, y - radius, radius * 2, radius * 2)


    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.rect.center = (int(self.x), int(self.y))
       
    def draw(self, surface):
        # glow
        glow_radius = self.radius + 5
        glow_color = tuple(min(255, c + 50) for c in self.color)
        temp_surface = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(temp_surface, glow_color + (100,), (glow_radius, glow_radius), glow_radius)
        surface.blit(temp_surface, (int(self.x) - glow_radius, int(self.y) - glow_radius))


        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius)
       
    def is_off_screen(self):
        return (self.x < -self.radius or self.x > SCREEN_WIDTH + self.radius or
                self.y < -self.radius or self.y > SCREEN_HEIGHT + self.radius)


def draw_stars(surface, stars):
    for x, y, size in stars:
        if size == 3:
            color = (150, 150, 150)
        elif size == 2:
            color = (100, 100, 100)
        else:
            color = (50, 50, 50)
       
        surface.set_at((x, y), color)


def draw_scan_lines(surface):
    line_spacing = 8
    line_y = (pygame.time.get_ticks() // 10) % line_spacing
    alpha = 40 + 20 * math.sin(pygame.time.get_ticks() / 200)
   
    scan_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
   
    for y in range(int(line_y), SCREEN_HEIGHT, line_spacing):
        pygame.draw.line(scan_surface, (NEON_CYAN[0], NEON_CYAN[1], NEON_CYAN[2], int(alpha)), (0, y), (SCREEN_WIDTH, y), 1)
   
    surface.blit(scan_surface, (0, 0))


def reset_game(player_name):
    return Player(name=player_name), Boss(), [], [], "RUNNING"


def draw_arena_border(surface):
    BORDER_COLOR = (15, 15, 15)
    BORDER_WIDTH = 20
   
    pygame.draw.rect(surface, DEEP_PURPLE, (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT), BORDER_WIDTH)
   
    pygame.draw.rect(surface, BORDER_COLOR, (BORDER_WIDTH, BORDER_WIDTH, SCREEN_WIDTH - 2 * BORDER_WIDTH, SCREEN_HEIGHT - 2 * BORDER_WIDTH), 5)


def game_loop():
    player, boss, player_projectiles, boss_projectiles = None, None, [], []
    game_state = "START"
   
    
    name_input_box = InputBox(SCREEN_WIDTH // 2 - 150, SCREEN_HEIGHT // 2 + 50, 300, 50, 'Starhawk')
   
    def start_game_action():
        nonlocal player, boss, player_projectiles, boss_projectiles, game_state
        if name_input_box.text.strip():
            player, boss, player_projectiles, boss_projectiles, game_state = reset_game(name_input_box.text.strip())


    start_button = Button(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 + 150, 200, 50, "BEGIN MISSION", start_game_action)
   
    def restart_action():
        nonlocal game_state
        game_state = "START"

    quit_action = lambda: pygame.quit() or sys.exit()


    restart_button = Button(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 + 50, 200, 50, "RESTART", restart_action)
    quit_button = Button(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 + 120, 200, 50, "QUIT", quit_action)
   
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
           
            if game_state == "START":
                name_input_box.handle_event(event)
                start_button.handle_event(event, enabled=bool(name_input_box.text.strip()))
           
            elif game_state == "RUNNING" and event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    p_shot = Projectile(player.rect.centerx, player.rect.top, 0, -15, BRIGHT_YELLOW, 6, player.projectile_damage)
                    player_projectiles.append(p_shot)
           
            elif game_state in ["WIN", "LOSE"]:
                restart_button.handle_event(event)
                quit_button.handle_event(event)

        if game_state == "RUNNING":
           
            keys = pygame.key.get_pressed()
            player.move(keys, boss.rect)
            player.update()

            boss.update()
            new_boss_shot = boss.shoot(player.rect)
            if new_boss_shot:
                boss_projectiles.append(new_boss_shot)


            player_projectiles_to_keep = []
            for p in player_projectiles:
                p.update()
                if boss.is_alive and p.rect.colliderect(boss.rect):
                    boss.health -= p.damage
                elif not p.is_off_screen():
                    player_projectiles_to_keep.append(p)
            player_projectiles = player_projectiles_to_keep


            boss_projectiles_to_keep = []
            for b in boss_projectiles:
                b.update()
                if player.is_alive and b.rect.colliderect(player.rect):
                    player.take_damage(b.damage)
                elif not b.is_off_screen():
                    boss_projectiles_to_keep.append(b)
            boss_projectiles = boss_projectiles_to_keep
           
            if player.is_alive and boss.is_alive and player.rect.colliderect(boss.rect):
                player.take_damage(boss.contact_damage)


            if player.health <= 0:
                player.health = 0
                player.is_alive = False
                game_state = "LOSE"
            if boss.health <= 0:
                boss.health = 0
                boss.is_alive = False
                game_state = "WIN"

        
        SCREEN.fill(DARK_SPACE)
        draw_stars(SCREEN, STARS)
       
        if game_state == "START":
            
            title_text = FONT_LARGE.render("ARENA OF THE VOID", True, ENERGETIC_BLUE)
            title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 100))
            SCREEN.blit(title_text, title_rect)
            pygame.draw.rect(SCREEN, NEON_CYAN, (title_rect.x - 10, title_rect.y - 10, title_rect.width + 20, title_rect.height + 20), 2, border_radius=5)
           
            pygame.draw.line(SCREEN, CRIMSON, (SCREEN_WIDTH // 2 - 200, 200), (SCREEN_WIDTH // 2 + 200, 200), 1)
            pygame.draw.line(SCREEN, CRIMSON, (SCREEN_WIDTH // 2 - 200, 480), (SCREEN_WIDTH // 2 + 200, 480), 1)


            prompt_text = FONT_MEDIUM.render("INPUT SHIP ID:", True, BRIGHT_YELLOW)
            prompt_rect = prompt_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 20))
            SCREEN.blit(prompt_text, prompt_rect)
           
            name_input_box.draw(SCREEN)
            start_button.draw(SCREEN, enabled=bool(name_input_box.text.strip()))


        elif game_state == "RUNNING" or game_state in ["WIN", "LOSE"]:
            
            draw_arena_border(SCREEN)


            for p in player_projectiles:
                p.draw(SCREEN)
            for b in boss_projectiles:
                b.draw(SCREEN)
               
            boss.draw(SCREEN)
            player.draw(SCREEN)
           
            draw_scan_lines(SCREEN)
           
            if game_state in ["WIN", "LOSE"]:
                
                overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 180))
                SCREEN.blit(overlay, (0, 0))


                message = "VICTORY ACHIEVED" if game_state == "WIN" else "DEFEAT"
                color = HEALTH_GREEN if game_state == "WIN" else CRIMSON
               
                text_surface = FONT_LARGE.render(message, True, color)
                text_rect = text_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
                SCREEN.blit(text_surface, text_rect)
               
                restart_button.draw(SCREEN)
                quit_button.draw(SCREEN)


        pygame.display.flip()
        CLOCK.tick(FPS)


    pygame.quit()
    sys.exit()
if __name__ == "__main__":
    game_loop()