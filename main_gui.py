import pygame
import sys
import random
import math


from models.character import Character, create_character
from models.enemy import create_enemy
from models.item import ItemType
from game.dungeon import Dungeon
from game.combat import Combat, SKILLS


# INICJALIZACJA

pygame.init()

WIDTH, HEIGHT = 1280, 720
FPS = 60
TILE_SIZE = 48

SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Dungeon Crawler ")
clock = pygame.time.Clock()


BG_COLOR = (16, 19, 27)
DARK_STONE = (25, 30, 42)
STONE = (43, 51, 67)
LIGHT_STONE = (68, 79, 102)
WALL_TOP = (52, 60, 78)
WALL_FRONT = (32, 37, 50)
FLOOR_1 = (24, 28, 38)
FLOOR_2 = (28, 33, 45)
FOG_EXPLORED = (12, 14, 20, 150)

GOLD = (232, 201, 129)
DARK_GOLD = (143, 111, 61)
WHITE = (228, 232, 240)
MUTED = (150, 164, 188)
RED = (210, 65, 75)
GREEN = (75, 185, 110)
BLUE = (70, 145, 225)
PURPLE = (165, 95, 215)

# Czcionki
FONT_TITLE = pygame.font.SysFont("consolas", 68, bold=True)
FONT_HEADING = pygame.font.SysFont("consolas", 28, bold=True)
FONT_BUTTON = pygame.font.SysFont("consolas", 24, bold=True)
FONT_TEXT = pygame.font.SysFont("consolas", 19)
FONT_SMALL = pygame.font.SysFont("consolas", 15)


# ==================================================
# GENERATOR PIXELARTÓW
# ==================================================
def create_pixel_sprite(pattern: list[str], palette: dict[str, tuple], scale: int = 3) -> pygame.Surface:
    h = len(pattern)
    w = len(pattern[0])
    surf = pygame.Surface((w * scale, h * scale), pygame.SRCALPHA)
    for y, row in enumerate(pattern):
        for x, ch in enumerate(row):
            if ch in palette:
                pygame.draw.rect(surf, palette[ch], (x * scale, y * scale, scale, scale))
    return surf


SPRITES = {
    "player": create_pixel_sprite([
        "....HHHH....",
        "...HHHHHH...",
        "...HSSSS....",
        "...HSEESH...",
        "....SSSS....",
        "..BBBBBBBB..",
        ".BBBBBBBBBB.",
        ".SS.BBBB.SS.",
        "....BBBB....",
        "...LL..LL...",
        "...LL..LL...",
        "..BB....BB..",
    ], {"H": (180, 130, 70), "S": (235, 195, 155), "E": (30, 35, 50), "B": (65, 125, 200), "L": (45, 55, 80)}, scale=3),

    "enemy": create_pixel_sprite([
        "............",
        "..GG....GG..",
        "...GGGGGG...",
        "..GGRGGRGG..",
        "..GGGGGGGG..",
        "...GWWWWG...",
        "..DDDDDDDD..",
        ".G.DDDDDD.G.",
        "...DDDDDD...",
        "...GG..GG...",
        "..DD....DD..",
        "............",
    ], {"G": (85, 165, 75), "R": (230, 50, 50), "W": (240, 240, 220), "D": (95, 65, 45)}, scale=3),

    "chest_closed": create_pixel_sprite([
        "............",
        "............",
        "..WWWWWWWW..",
        ".WGGGGGGGGW.",
        ".WGGGGGGGGW.",
        ".WWWWLLWWWW.",
        ".WGGGLLGGGW.",
        ".WGGGGGGGGW.",
        ".WGGGGGGGGW.",
        "..WWWWWWWW..",
        "............",
        "............",
    ], {"W": (125, 75, 38), "G": (165, 105, 52), "L": (232, 201, 129)}, scale=3),

    "chest_open": create_pixel_sprite([
        "............",
        "..WWWWWWWW..",
        ".WDDDDDDDDW.",
        "............",
        ".WWWWWWWWWW.",
        ".WDDDDDDDDW.",
        ".WDDDDDDDDW.",
        ".WDDDDDDDDW.",
        ".WDDDDDDDDW.",
        "..WWWWWWWW..",
        "............",
        "............",
    ], {"W": (105, 65, 35), "D": (35, 25, 20)}, scale=3),

    "stairs": create_pixel_sprite([
        ".SSSSSSSSSS.",
        ".S........S.",
        ".S.LLLLLL.S.",
        ".S........S.",
        ".S.MMMMMM.S.",
        ".S........S.",
        ".S.DDDDDD.S.",
        ".S........S.",
        ".S.KKKKKK.S.",
        ".SSSSSSSSSS.",
        "............",
        "............",
    ], {"S": (110, 120, 140), "L": (160, 170, 190), "M": (115, 125, 145), "D": (70, 78, 92), "K": (30, 34, 42)}, scale=3),
}


# UI

def draw_pixel_panel(surface: pygame.Surface, rect: pygame.Rect, border_color=DARK_GOLD, bg_color=DARK_STONE):
    pygame.draw.rect(surface, bg_color, rect)
    pygame.draw.rect(surface, border_color, rect, 3)
    c = GOLD if border_color == DARK_GOLD else border_color
    for cx, cy in [(rect.left, rect.top), (rect.right - 6, rect.top),
                   (rect.left, rect.bottom - 6), (rect.right - 6, rect.bottom - 6)]:
        pygame.draw.rect(surface, c, (cx, cy, 6, 6))


def draw_bar(surface: pygame.Surface, x: int, y: int, w: int, h: int, val: int, max_val: int, color: tuple, label: str):
    pygame.draw.rect(surface, (15, 18, 25), (x, y, w, h))
    ratio = max(0.0, min(1.0, val / max_val)) if max_val > 0 else 0
    fill_w = int((w - 4) * ratio)
    if fill_w > 0:
        pygame.draw.rect(surface, color, (x + 2, y + 2, fill_w, h - 4))
    pygame.draw.rect(surface, LIGHT_STONE, (x, y, w, h), 2)
    txt = FONT_SMALL.render(f"{label}: {val}/{max_val}", True, WHITE)
    surface.blit(txt, (x + 8, y + (h - txt.get_height()) // 2))


class Button:
    def __init__(self, text: str, x: int, y: int, w: int, h: int, action_id: str, enabled: bool = True):
        self.text = text
        self.rect = pygame.Rect(x, y, w, h)
        self.action_id = action_id
        self.enabled = enabled
        self.hovered = False
        self.selected = False

    def update(self, mouse_pos: tuple[int, int]):
        self.hovered = self.enabled and self.rect.collidepoint(mouse_pos)

    def draw(self, surface: pygame.Surface):
        if not self.enabled:
            bg, border, fg = (20, 24, 34), STONE, MUTED
        elif self.hovered or self.selected:
            bg, border, fg = STONE, GOLD, GOLD
        else:
            bg, border, fg = DARK_STONE, DARK_GOLD, WHITE

        pygame.draw.rect(surface, bg, self.rect)
        pygame.draw.rect(surface, border, self.rect, 3)

        if (self.hovered or self.selected) and self.enabled:
            pygame.draw.polygon(surface, GOLD, [
                (self.rect.left + 12, self.rect.centery - 6),
                (self.rect.left + 20, self.rect.centery),
                (self.rect.left + 12, self.rect.centery + 6),
            ])

        txt = FONT_BUTTON.render(self.text, True, fg)
        surface.blit(txt, txt.get_rect(center=self.rect.center))

    def is_clicked(self, pos: tuple[int, int]) -> bool:
        return self.enabled and self.rect.collidepoint(pos)


# PYGAME

class DungeonCrawlerApp:
    def __init__(self):
        self.state = "MENU"
        self.player: Character | None = None
        self.dungeon: Dungeon | None = None
        self.combat: Combat | None = None
        self.combat_enemy_index: int | None = None
        self.message = "Witaj w Otchłani."


        self.map_dirty = True
        self.hud_dirty = True
        self.map_cache: pygame.Surface | None = None
        self.hud_cache: pygame.Surface | None = None

        # Animacje
        self.anim_time = 0.0
        self.visual_player_pos = [0.0, 0.0]
        self.enemy_turn_timer = 0.0
        self.waiting_for_enemy = False
        self.hit_flash_timer = 0.0
        self.shake_timer = 0.0

        self.input_name = "Wędrowiec"
        self.classes = ["Wojownik", "Mag", "Łotrzyk"]
        self.class_descriptions = {
            "Wojownik": "Wytrzymały wojownik (Dużo HP i Obrony)",
            "Mag": "Potężne zaklęcia (Dużo MP i obrażeń magicznych)",
            "Łotrzyk": "Szybkość i precyzja (Zawsze zaczyna walkę)",
        }
        self.selected_class_idx = 0
        self.selected_inv_idx = 0
        self.menu_selected_idx = 0

        self._init_ui_buttons()

    def _init_ui_buttons(self):
        cx = WIDTH // 2
        self.menu_buttons = [
            Button("NOWA GRA", cx - 160, 380, 320, 60, "new_game"),
            Button("WYJDŹ Z GRY", cx - 160, 460, 320, 60, "exit"),
        ]

        self.create_buttons = [
            Button("<", cx - 220, 340, 50, 50, "prev_class"),
            Button(">", cx + 170, 340, 50, 50, "next_class"),
            Button("ROZPOCZNIJ PRZYGODĘ", cx - 180, 490, 360, 60, "start_game"),
            Button("POWRÓT", cx - 180, 565, 360, 50, "back_menu"),
        ]

        self.explore_buttons = [
            Button("INTERAKCJA [E]", 930, 520, 310, 45, "interact"),
            Button("EKWIPUNEK [I]", 930, 575, 310, 45, "inventory"),
            Button("MENU GŁÓWNE [ESC]", 930, 630, 310, 45, "menu"),
        ]

        self.combat_buttons = [
            Button("ZWYKŁY ATAK", 60, 530, 270, 55, "attack"),
            Button("UMIEJĘTNOŚCI", 350, 530, 270, 55, "skills"),
            Button("UŻYJ MIKSTURY", 640, 530, 270, 55, "potions"),
            Button("WRÓĆ DO LOCHU", 930, 530, 290, 55, "finish_combat", enabled=False),
        ]

        self.gameover_buttons = [
            Button("NOWA WYPRAWA", cx - 170, 470, 340, 55, "retry"),
            Button("MENU GŁÓWNE", cx - 170, 540, 340, 55, "menu"),
        ]


    def start_new_game(self):
        chosen_class = self.classes[self.selected_class_idx]
        self.player = create_character(self.input_name, chosen_class)
        self.dungeon = Dungeon()
        self.combat = None
        self.combat_enemy_index = None
        self.message = f"Witaj, {self.player.name}! Znajdź skrzynię i pokonaj przeciwników."

        self.visual_player_pos = [float(self.dungeon.player_position[0]), float(self.dungeon.player_position[1])]
        self.map_dirty = True
        self.hud_dirty = True
        self.state = "EXPLORE"

    def try_move_player(self, dx: int, dy: int):
        if self.dungeon.move_player(dx, dy):
            self.message = "Przemieszczasz się po lochu."
            self.map_dirty = True
        else:
            self.message = "Nie można przejść na to pole."
            self.shake_timer = 0.12
        self.hud_dirty = True

    def trigger_interaction(self):
        result = self.dungeon.interact()
        if result == "ENEMY":
            self.combat_enemy_index = self.dungeon.target_enemy_index
            self.combat = Combat(self.player, create_enemy())
            self.waiting_for_enemy = not self.combat.player_turn
            self.enemy_turn_timer = 0.7 if self.waiting_for_enemy else 0.0
            self.state = "COMBAT"
            return

        if result == "CHEST_OPENED":
            gold_amount = random.randrange(5, 25)
            self.player.gold += gold_amount
            self.message = f"Otwierasz skrzynię! Zdobywasz {gold_amount} złota."
            self.map_dirty = True
        elif result == "STAIRS":
            self.dungeon.next_floor()
            self.visual_player_pos = [float(self.dungeon.player_position[0]), float(self.dungeon.player_position[1])]
            self.message = f"Schodzisz na piętro {self.dungeon.floor}. Przed Tobą kolejny loch."
            self.map_dirty = True
        else:
            self.message = result

        self.hud_dirty = True

    def handle_events(self):
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()


            if self.state == "MENU":
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s):
                        self.menu_selected_idx = 1 - self.menu_selected_idx
                    elif event.key == pygame.K_RETURN:
                        if self.menu_selected_idx == 0:
                            self.state = "CHAR_CREATE"
                        else:
                            pygame.quit()
                            sys.exit()
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    for btn in self.menu_buttons:
                        if btn.is_clicked(mouse_pos):
                            if btn.action_id == "new_game":
                                self.state = "CHAR_CREATE"
                            elif btn.action_id == "exit":
                                pygame.quit()
                                sys.exit()


            elif self.state == "CHAR_CREATE":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.state = "MENU"
                    elif event.key == pygame.K_LEFT:
                        self.selected_class_idx = (self.selected_class_idx - 1) % len(self.classes)
                    elif event.key == pygame.K_RIGHT:
                        self.selected_class_idx = (self.selected_class_idx + 1) % len(self.classes)
                    elif event.key == pygame.K_RETURN:
                        self.start_new_game()
                    elif event.key == pygame.K_BACKSPACE:
                        self.input_name = self.input_name[:-1]
                    else:
                        if len(self.input_name) < 16 and event.unicode.isprintable():
                            self.input_name += event.unicode
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    for btn in self.create_buttons:
                        if btn.is_clicked(mouse_pos):
                            if btn.action_id == "prev_class":
                                self.selected_class_idx = (self.selected_class_idx - 1) % len(self.classes)
                            elif btn.action_id == "next_class":
                                self.selected_class_idx = (self.selected_class_idx + 1) % len(self.classes)
                            elif btn.action_id == "start_game":
                                self.start_new_game()
                            elif btn.action_id == "back_menu":
                                self.state = "MENU"


            elif self.state == "EXPLORE":
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_UP, pygame.K_w):
                        self.try_move_player(0, -1)
                    elif event.key in (pygame.K_DOWN, pygame.K_s):
                        self.try_move_player(0, 1)
                    elif event.key in (pygame.K_LEFT, pygame.K_a):
                        self.try_move_player(-1, 0)
                    elif event.key in (pygame.K_RIGHT, pygame.K_d):
                        self.try_move_player(1, 0)
                    elif event.key == pygame.K_e:
                        self.trigger_interaction()
                    elif event.key == pygame.K_i:
                        self.selected_inv_idx = 0
                        self.state = "INVENTORY"
                    elif event.key == pygame.K_ESCAPE:
                        self.state = "MENU"
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    for btn in self.explore_buttons:
                        if btn.is_clicked(mouse_pos):
                            if btn.action_id == "interact":
                                self.trigger_interaction()
                            elif btn.action_id == "inventory":
                                self.selected_inv_idx = 0
                                self.state = "INVENTORY"
                            elif btn.action_id == "menu":
                                self.state = "MENU"

            elif self.state == "COMBAT":
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    for btn in self.combat_buttons:
                        if btn.is_clicked(mouse_pos):
                            self._handle_combat_action(btn.action_id)
                elif event.type == pygame.KEYDOWN:
                    if self.combat.finished and event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE):
                        self._handle_combat_action("finish_combat")
                    elif not self.waiting_for_enemy and not self.combat.finished:
                        if event.key == pygame.K_1:
                            self._handle_combat_action("attack")
                        elif event.key == pygame.K_2:
                            self._handle_combat_action("skills")
                        elif event.key == pygame.K_3:
                            self._handle_combat_action("potions")

            elif self.state == "SKILLS":
                skills = self._get_player_skills()
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.state = "COMBAT"
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if pygame.Rect(WIDTH // 2 - 150, 560, 300, 50).collidepoint(mouse_pos):
                        self.state = "COMBAT"
                    for i, sk in enumerate(skills):
                        rect = pygame.Rect(WIDTH // 2 - 280, 210 + i * 75, 560, 62)
                        if rect.collidepoint(mouse_pos):
                            if self.player.mp >= sk["cost"]:
                                self.combat.use_skill(sk["name"])
                                self.hit_flash_timer = 0.2
                                self.state = "COMBAT"
                                if not self.combat.finished:
                                    self.waiting_for_enemy = True
                                    self.enemy_turn_timer = 0.7
                            else:
                                self.combat.log.append(f"Za mało many na {sk['name']}!")
                                self.state = "COMBAT"

            elif self.state == "POTIONS":
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.state = "COMBAT"
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if pygame.Rect(WIDTH // 2 - 150, 540, 300, 50).collidepoint(mouse_pos):
                        self.state = "COMBAT"
                    potions = [(i, it) for i, it in enumerate(self.player.inventory) if it.item_type == ItemType.CONSUMABLE]
                    for row_idx, (inv_idx, item) in enumerate(potions):
                        rect = pygame.Rect(WIDTH // 2 - 260, 220 + row_idx * 65, 520, 52)
                        if rect.collidepoint(mouse_pos):
                            msg = self.combat.use_potion(inv_idx)
                            self.combat.log.append(msg)
                            self.state = "COMBAT"
                            if msg.startswith("Użyto:") and not self.combat.finished:
                                self.waiting_for_enemy = True
                                self.enemy_turn_timer = 0.7
                            break

            elif self.state == "INVENTORY":
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_ESCAPE, pygame.K_i):
                        self.hud_dirty = True
                        self.state = "EXPLORE"
                    elif event.key in (pygame.K_UP, pygame.K_w) and self.player.inventory:
                        self.selected_inv_idx = (self.selected_inv_idx - 1) % len(self.player.inventory)
                    elif event.key in (pygame.K_DOWN, pygame.K_s) and self.player.inventory:
                        self.selected_inv_idx = (self.selected_inv_idx + 1) % len(self.player.inventory)
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    for i in range(len(self.player.inventory)):
                        r = pygame.Rect(140, 230 + i * 44, 620, 38)
                        if r.collidepoint(mouse_pos):
                            self.selected_inv_idx = i
                    if pygame.Rect(800, 250, 320, 50).collidepoint(mouse_pos) and self.player.inventory:
                        self.message = self.player.equip_item(self.selected_inv_idx)
                        self.selected_inv_idx = max(0, min(self.selected_inv_idx, len(self.player.inventory) - 1))
                        self.hud_dirty = True
                    elif pygame.Rect(800, 320, 320, 50).collidepoint(mouse_pos) and self.player.inventory:
                        self.message = self.player.use_item(self.selected_inv_idx)
                        self.selected_inv_idx = max(0, min(self.selected_inv_idx, len(self.player.inventory) - 1))
                        self.hud_dirty = True
                    elif pygame.Rect(800, 440, 320, 50).collidepoint(mouse_pos):
                        self.hud_dirty = True
                        self.state = "EXPLORE"

            elif self.state == "GAME_OVER":
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    for btn in self.gameover_buttons:
                        if btn.is_clicked(mouse_pos):
                            if btn.action_id == "retry":
                                self.start_new_game()
                            elif btn.action_id == "menu":
                                self.state = "MENU"

    def _handle_combat_action(self, action_id: str):
        if action_id == "finish_combat" and self.combat.finished:
            if self.combat.victory:
                self.dungeon.defeated_enemies.add(self.combat_enemy_index)
                self.combat_enemy_index = None
                self.message = "Zwycięstwo! Możesz kontynuować eksplorację."
                self.map_dirty = True
                self.hud_dirty = True
                self.state = "EXPLORE"
            else:
                self.state = "GAME_OVER"
            return

        if self.waiting_for_enemy or self.combat.finished:
            return

        if action_id == "attack":
            self.combat.attack()
            self.hit_flash_timer = 0.2
            if not self.combat.finished:
                self.waiting_for_enemy = True
                self.enemy_turn_timer = 0.7
        elif action_id == "skills":
            self.state = "SKILLS"
        elif action_id == "potions":
            self.state = "POTIONS"

    def _get_player_skills(self):
        if self.player.character_class == "Mag":
            return SKILLS["mag"]
        elif self.player.character_class == "Łotrzyk":
            return SKILLS["lotrzyk"]
        return [
            {"id": "heavy_strike", "name": "Potężne cięcie", "cost": 15, "description": "Zadaje podwójne obrażenia."},
            {"id": "guard", "name": "Postawa obronna", "cost": 10, "description": "Zmniejsza obrażenia z następnego ataku."},
        ]


    def update(self, dt: float):
        self.anim_time += dt
        mouse_pos = pygame.mouse.get_pos()

        if self.hit_flash_timer > 0:
            self.hit_flash_timer = max(0.0, self.hit_flash_timer - dt)
        if self.shake_timer > 0:
            self.shake_timer = max(0.0, self.shake_timer - dt)

        if self.state == "MENU":
            for i, btn in enumerate(self.menu_buttons):
                btn.update(mouse_pos)
                if btn.hovered:
                    self.menu_selected_idx = i
                btn.selected = (i == self.menu_selected_idx)

        elif self.state == "CHAR_CREATE":
            for btn in self.create_buttons:
                btn.update(mouse_pos)

        elif self.state == "EXPLORE":
            for btn in self.explore_buttons:
                btn.update(mouse_pos)
            tx, ty = self.dungeon.player_position
            lerp_speed = min(1.0, dt * 16.0)
            self.visual_player_pos[0] += (tx - self.visual_player_pos[0]) * lerp_speed
            self.visual_player_pos[1] += (ty - self.visual_player_pos[1]) * lerp_speed

        elif self.state == "COMBAT":
            finished = self.combat.finished
            for btn in self.combat_buttons:
                if btn.action_id == "finish_combat":
                    btn.enabled = finished
                else:
                    btn.enabled = (not finished and not self.waiting_for_enemy)
                btn.update(mouse_pos)

            if self.waiting_for_enemy and not finished:
                self.enemy_turn_timer -= dt
                if self.enemy_turn_timer <= 0:
                    msg = self.combat.enemy_turn()
                    if msg:
                        self.combat.log.append(msg)
                    self.shake_timer = 0.25
                    self.waiting_for_enemy = False

        elif self.state == "GAME_OVER":
            for btn in self.gameover_buttons:
                btn.update(mouse_pos)


    def _rebuild_map_cache(self):
        w_px = self.dungeon.WIDTH * TILE_SIZE
        h_px = self.dungeon.HEIGHT * TILE_SIZE
        self.map_cache = pygame.Surface((w_px, h_px))
        self.map_cache.fill(BG_COLOR)

        for y in range(self.dungeon.HEIGHT):
            for x in range(self.dungeon.WIDTH):
                if (x, y) not in self.dungeon.explored:
                    continue

                rect = pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                tile = self.dungeon.grid[y][x]

                if tile == "#":
                    pygame.draw.rect(self.map_cache, WALL_TOP, rect)
                    pygame.draw.rect(self.map_cache, WALL_FRONT, (rect.x, rect.bottom - 12, TILE_SIZE, 12))
                    pygame.draw.rect(self.map_cache, (20, 24, 34), rect, 1)
                else:
                    c = FLOOR_1 if (x + y) % 2 == 0 else FLOOR_2
                    pygame.draw.rect(self.map_cache, c, rect)
                    pygame.draw.rect(self.map_cache, (19, 22, 30), rect, 1)

        cx, cy = self.dungeon.chest_position
        if (cx, cy) in self.dungeon.explored:
            spr = SPRITES["chest_open"] if self.dungeon.chest_opened else SPRITES["chest_closed"]
            self.map_cache.blit(spr, (cx * TILE_SIZE + 6, cy * TILE_SIZE + 6))

        sx, sy = self.dungeon.stairs_position
        if (sx, sy) in self.dungeon.explored:
            self.map_cache.blit(SPRITES["stairs"], (sx * TILE_SIZE + 6, sy * TILE_SIZE + 6))

        self.map_dirty = False

    def _rebuild_hud_cache(self):
        self.hud_cache = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

        stats_rect = pygame.Rect(910, 20, 350, 680)
        draw_pixel_panel(self.hud_cache, stats_rect, border_color=DARK_GOLD)

        p = self.player
        self.hud_cache.blit(FONT_HEADING.render("BOHATER", True, GOLD), (930, 35))
        self.hud_cache.blit(FONT_BUTTON.render(p.name.upper(), True, WHITE), (930, 72))
        self.hud_cache.blit(FONT_SMALL.render(f"{p.character_class}  |  Poziom {p.level}  |  Piętro {self.dungeon.floor}", True, MUTED), (930, 102))

        draw_bar(self.hud_cache, 930, 135, 310, 26, p.hp, p.max_hp, RED, "HP")
        draw_bar(self.hud_cache, 930, 170, 310, 26, p.mp, p.max_mp, BLUE, "MP")
        draw_bar(self.hud_cache, 930, 205, 310, 26, p.experience, p.level * 100, PURPLE, "EXP")

        stats_lines = [
            f"Atak (ATK):   {p.total_attack}",
            f"Obrona (DEF): {p.total_defense}",
            f"Szybkość:     {p.speed}",
            f"Złoto:        {p.gold}",
            "",
            f"Broń:   {p.weapon.name if p.weapon else 'Brak'}",
            f"Zbroja: {p.armor.name if p.armor else 'Brak'}",
        ]
        for idx, line in enumerate(stats_lines):
            col = GOLD if "Złoto" in line else WHITE
            self.hud_cache.blit(FONT_TEXT.render(line, True, col), (930, 250 + idx * 28))

        log_rect = pygame.Rect(20, 560, 870, 140)
        draw_pixel_panel(self.hud_cache, log_rect, border_color=LIGHT_STONE)
        self.hud_cache.blit(FONT_HEADING.render("DZIENNIK WYPRAWY", True, GOLD), (40, 575))
        self.hud_cache.blit(FONT_TEXT.render(self.message, True, WHITE), (40, 615))
        self.hud_cache.blit(FONT_SMALL.render("Sterowanie: WASD / Strzałki — Ruch   |   E — Interakcja   |   I — Ekwipunek", True, MUTED), (40, 660))

        self.hud_dirty = False


    def draw_torch(self, x: int, y: int):
        flicker = math.sin(self.anim_time * 12 + x) * 3
        pygame.draw.circle(SCREEN, (95, 58, 25), (x, y - 10), int(36 + flicker))
        pygame.draw.circle(SCREEN, (185, 112, 42), (x, y - 10), int(20 + flicker * 0.5))
        pygame.draw.rect(SCREEN, (240, 151, 51), (x - 6, y - 23 - int(flicker * 0.4), 12, 22))
        pygame.draw.rect(SCREEN, (255, 215, 100), (x - 3, y - 18, 6, 12))
        pygame.draw.rect(SCREEN, (105, 65, 38), (x - 5, y, 10, 35))

    def draw(self):
        SCREEN.fill(BG_COLOR)

        if self.state == "MENU":
            self._draw_menu()
        elif self.state == "CHAR_CREATE":
            self._draw_char_create()
        elif self.state == "EXPLORE":
            self._draw_explore()
        elif self.state in ("COMBAT", "SKILLS", "POTIONS"):
            self._draw_combat()
            if self.state == "SKILLS":
                self._draw_skills_modal()
            elif self.state == "POTIONS":
                self._draw_potions_modal()
        elif self.state == "INVENTORY":
            self._draw_explore()
            self._draw_inventory_modal()
        elif self.state == "GAME_OVER":
            self._draw_game_over()

        pygame.display.flip()

    def _draw_menu(self):
        pygame.draw.rect(SCREEN, DARK_GOLD, (25, 25, WIDTH - 50, HEIGHT - 50), 2)
        self.draw_torch(180, 210)
        self.draw_torch(WIDTH - 180, 210)

        panel = pygame.Rect(WIDTH // 2 - 380, 110, 760, 200)
        draw_pixel_panel(SCREEN, panel, border_color=DARK_GOLD)

        title = FONT_TITLE.render("DUNGEON CRAWLER", True, GOLD)
        sub = FONT_TEXT.render("PIXEL TOP-DOWN EDITION  —  ZAPOMNIANE LOCHY", True, MUTED)
        SCREEN.blit(title, title.get_rect(center=(WIDTH // 2, 185)))
        SCREEN.blit(sub, sub.get_rect(center=(WIDTH // 2, 255)))

        for btn in self.menu_buttons:
            btn.draw(SCREEN)

        hint = FONT_SMALL.render("MYSZKA LUB KLAWIATURA (W/S + ENTER)", True, MUTED)
        SCREEN.blit(hint, hint.get_rect(center=(WIDTH // 2, 620)))

    def _draw_char_create(self):
        panel = pygame.Rect(WIDTH // 2 - 360, 80, 720, 560)
        draw_pixel_panel(SCREEN, panel, border_color=DARK_GOLD)

        head = FONT_HEADING.render("STWÓRZ SWOJEGO BOHATERA", True, GOLD)
        SCREEN.blit(head, head.get_rect(center=(WIDTH // 2, 130)))

        SCREEN.blit(FONT_TEXT.render("Imię bohatera (wpisz z klawiatury):", True, MUTED), (WIDTH // 2 - 220, 190))
        name_box = pygame.Rect(WIDTH // 2 - 220, 225, 440, 48)
        draw_pixel_panel(SCREEN, name_box, border_color=GOLD, bg_color=BG_COLOR)
        cursor = "_" if int(self.anim_time * 2) % 2 == 0 else ""
        SCREEN.blit(FONT_BUTTON.render(self.input_name + cursor, True, WHITE), (name_box.x + 15, name_box.y + 11))

        SCREEN.blit(FONT_TEXT.render("Wybierz klasę postaci:", True, MUTED), (WIDTH // 2 - 220, 305))
        cls_name = self.classes[self.selected_class_idx]
        cls_box = pygame.Rect(WIDTH // 2 - 155, 340, 310, 50)
        draw_pixel_panel(SCREEN, cls_box, border_color=LIGHT_STONE, bg_color=BG_COLOR)
        cls_txt = FONT_BUTTON.render(cls_name.upper(), True, GOLD)
        SCREEN.blit(cls_txt, cls_txt.get_rect(center=cls_box.center))

        desc = FONT_SMALL.render(self.class_descriptions[cls_name], True, WHITE)
        SCREEN.blit(desc, desc.get_rect(center=(WIDTH // 2, 425)))

        for btn in self.create_buttons:
            btn.draw(SCREEN)

    def _draw_explore(self):
        if self.map_dirty or self.map_cache is None:
            self._rebuild_map_cache()
        if self.hud_dirty or self.hud_cache is None:
            self._rebuild_hud_cache()

        view_rect = pygame.Rect(20, 20, 870, 520)
        draw_pixel_panel(SCREEN, view_rect, border_color=LIGHT_STONE)

        inner_rect = view_rect.inflate(-6, -6)
        camera_surf = pygame.Surface((inner_rect.width, inner_rect.height))
        camera_surf.fill(BG_COLOR)

        cam_x = int(self.visual_player_pos[0] * TILE_SIZE + TILE_SIZE // 2 - inner_rect.width // 2)
        cam_y = int(self.visual_player_pos[1] * TILE_SIZE + TILE_SIZE // 2 - inner_rect.height // 2)

        if self.shake_timer > 0:
            cam_x += random.randint(-4, 4)
            cam_y += random.randint(-4, 4)

        camera_surf.blit(self.map_cache, (-cam_x, -cam_y))

        px, py = self.dungeon.player_position
        bob_offset = int(math.sin(self.anim_time * 6) * 2)

        for idx, (ex, ey) in enumerate(self.dungeon.enemy_positions):
            if idx in self.dungeon.defeated_enemies:
                continue
            dist = abs(px - ex) + abs(py - ey)
            if dist <= self.dungeon.VIEW_RADIUS:
                screen_ex = ex * TILE_SIZE - cam_x + 6
                screen_ey = ey * TILE_SIZE - cam_y + 6 - bob_offset
                camera_surf.blit(SPRITES["enemy"], (screen_ex, screen_ey))

        hero_sx = int(self.visual_player_pos[0] * TILE_SIZE) - cam_x + 6
        hero_sy = int(self.visual_player_pos[1] * TILE_SIZE) - cam_y + 6 + bob_offset
        camera_surf.blit(SPRITES["player"], (hero_sx, hero_sy))

        for y in range(max(0, py - 12), min(self.dungeon.HEIGHT, py + 13)):
            for x in range(max(0, px - 15), min(self.dungeon.WIDTH, px + 16)):
                if (x, y) in self.dungeon.explored and (abs(px - x) + abs(py - y) > self.dungeon.VIEW_RADIUS):
                    fog = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
                    fog.fill(FOG_EXPLORED)
                    camera_surf.blit(fog, (x * TILE_SIZE - cam_x, y * TILE_SIZE - cam_y))

        SCREEN.blit(camera_surf, inner_rect.topleft)

        SCREEN.blit(self.hud_cache, (0, 0))
        for btn in self.explore_buttons:
            btn.draw(SCREEN)

    def _draw_combat(self):
        arena_rect = pygame.Rect(40, 30, 1200, 310)
        draw_pixel_panel(SCREEN, arena_rect, border_color=DARK_GOLD)

        self.draw_torch(110, 120)
        self.draw_torch(WIDTH - 110, 120)

        p = self.combat.player
        e = self.combat.enemy

        p_card = pygame.Rect(180, 65, 340, 240)
        draw_pixel_panel(SCREEN, p_card, border_color=BLUE, bg_color=BG_COLOR)
        SCREEN.blit(FONT_HEADING.render(p.name, True, WHITE), (200, 80))
        SCREEN.blit(FONT_SMALL.render(f"{p.character_class} | Poz. {p.level}", True, MUTED), (200, 112))
        draw_bar(SCREEN, 200, 145, 300, 26, p.hp, p.max_hp, RED, "HP")
        draw_bar(SCREEN, 200, 180, 300, 26, p.mp, p.max_mp, BLUE, "MP")
        hero_big = pygame.transform.scale(SPRITES["player"], (72, 72))
        SCREEN.blit(hero_big, (315, 220))

        e_card = pygame.Rect(760, 65, 340, 240)
        if self.shake_timer > 0:
            e_card.x += random.randint(-5, 5)
        border_e = WHITE if self.hit_flash_timer > 0 else RED
        draw_pixel_panel(SCREEN, e_card, border_color=border_e, bg_color=BG_COLOR)
        SCREEN.blit(FONT_HEADING.render(e.name, True, RED), (e_card.x + 20, 80))
        SCREEN.blit(FONT_SMALL.render(f"ATK: {e.attack} | DEF: {e.defense} | SPD: {e.speed}", True, MUTED), (e_card.x + 20, 112))
        draw_bar(SCREEN, e_card.x + 20, 145, 300, 26, e.hp, e.max_hp, RED, "HP")

        enemy_big = pygame.transform.scale(SPRITES["enemy"], (72, 72))
        bob = int(math.sin(self.anim_time * 8) * 3)
        SCREEN.blit(enemy_big, (e_card.x + 135, 215 + bob))

        status_txt = "KONIEC WALKI!" if self.combat.finished else ("RUCH PRZECIWNIKA..." if self.waiting_for_enemy else "TWOJA TURA")
        st_surf = FONT_HEADING.render(status_txt, True, GOLD)
        SCREEN.blit(st_surf, st_surf.get_rect(center=(WIDTH // 2, 185)))

        log_rect = pygame.Rect(40, 355, 1200, 155)
        draw_pixel_panel(SCREEN, log_rect, border_color=LIGHT_STONE)
        for i, line in enumerate(self.combat.log[-4:]):
            col = GOLD if "Zwycięstwo" in line or "AWANS" in line else WHITE
            SCREEN.blit(FONT_TEXT.render(f"> {line}", True, col), (65, 372 + i * 32))

        for btn in self.combat_buttons:
            btn.draw(SCREEN)

    def _draw_skills_modal(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((5, 7, 13, 185))
        SCREEN.blit(overlay, (0, 0))

        modal = pygame.Rect(WIDTH // 2 - 320, 120, 640, 510)
        draw_pixel_panel(SCREEN, modal, border_color=GOLD)
        head = FONT_HEADING.render(f"UMIEJĘTNOŚCI (MP: {self.player.mp}/{self.player.max_mp})", True, GOLD)
        SCREEN.blit(head, head.get_rect(center=(WIDTH // 2, 160)))

        mouse_pos = pygame.mouse.get_pos()
        for i, sk in enumerate(self._get_player_skills()):
            r = pygame.Rect(WIDTH // 2 - 280, 210 + i * 75, 560, 62)
            can_afford = self.player.mp >= sk["cost"]
            hovered = r.collidepoint(mouse_pos) and can_afford
            draw_pixel_panel(SCREEN, r, border_color=GOLD if hovered else LIGHT_STONE, bg_color=STONE if hovered else BG_COLOR)
            title_c = WHITE if can_afford else MUTED
            SCREEN.blit(FONT_BUTTON.render(f"{sk['name']} ({sk['cost']} MP)", True, title_c), (r.x + 15, r.y + 8))
            SCREEN.blit(FONT_SMALL.render(sk["description"], True, MUTED), (r.x + 15, r.y + 38))

        back_rect = pygame.Rect(WIDTH // 2 - 150, 560, 300, 50)
        draw_pixel_panel(SCREEN, back_rect, border_color=DARK_GOLD)
        b_txt = FONT_BUTTON.render("WRÓĆ DO WALKI", True, WHITE)
        SCREEN.blit(b_txt, b_txt.get_rect(center=back_rect.center))

    def _draw_potions_modal(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((5, 7, 13, 185))
        SCREEN.blit(overlay, (0, 0))

        modal = pygame.Rect(WIDTH // 2 - 300, 140, 600, 470)
        draw_pixel_panel(SCREEN, modal, border_color=GOLD)
        head = FONT_HEADING.render("WYBIERZ MIKSTURĘ", True, GOLD)
        SCREEN.blit(head, head.get_rect(center=(WIDTH // 2, 180)))

        potions = [(i, it) for i, it in enumerate(self.player.inventory) if it.item_type == ItemType.CONSUMABLE]
        if not potions:
            empty = FONT_TEXT.render("Brak mikstur w ekwipunku!", True, MUTED)
            SCREEN.blit(empty, empty.get_rect(center=(WIDTH // 2, 320)))
        else:
            mouse_pos = pygame.mouse.get_pos()
            for row_idx, (_, item) in enumerate(potions):
                r = pygame.Rect(WIDTH // 2 - 260, 220 + row_idx * 65, 520, 52)
                hov = r.collidepoint(mouse_pos)
                draw_pixel_panel(SCREEN, r, border_color=GOLD if hov else LIGHT_STONE, bg_color=STONE if hov else BG_COLOR)
                SCREEN.blit(FONT_TEXT.render(f"{item.name} — {item.description}", True, WHITE), (r.x + 15, r.y + 15))

        back_rect = pygame.Rect(WIDTH // 2 - 150, 540, 300, 50)
        draw_pixel_panel(SCREEN, back_rect, border_color=DARK_GOLD)
        b_txt = FONT_BUTTON.render("POWRÓT", True, WHITE)
        SCREEN.blit(b_txt, b_txt.get_rect(center=back_rect.center))

    def _draw_inventory_modal(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((5, 7, 13, 185))
        SCREEN.blit(overlay, (0, 0))

        modal = pygame.Rect(100, 90, 1080, 540)
        draw_pixel_panel(SCREEN, modal, border_color=GOLD)
        SCREEN.blit(FONT_HEADING.render("EKWIPUNEK BOHATERA", True, GOLD), (140, 120))

        w_name = self.player.weapon.name if self.player.weapon else "Brak"
        a_name = self.player.armor.name if self.player.armor else "Brak"
        SCREEN.blit(FONT_TEXT.render(f"Założona broń: {w_name}   |   Założona zbroja: {a_name}", True, WHITE), (140, 165))

        if not self.player.inventory:
            SCREEN.blit(FONT_TEXT.render("Twój plecak jest pusty.", True, MUTED), (140, 240))
        else:
            for i, item in enumerate(self.player.inventory):
                r = pygame.Rect(140, 230 + i * 44, 620, 38)
                sel = (i == self.selected_inv_idx)
                draw_pixel_panel(SCREEN, r, border_color=GOLD if sel else STONE, bg_color=STONE if sel else BG_COLOR)
                SCREEN.blit(FONT_TEXT.render(f"{i + 1}. {item.name} — {item.description}", True, GOLD if sel else WHITE), (r.x + 12, r.y + 8))

        for rect, label in [
            (pygame.Rect(800, 250, 320, 50), "ZAŁÓŻ PRZEDMIOT"),
            (pygame.Rect(800, 320, 320, 50), "UŻYJ MIKSTURY"),
            (pygame.Rect(800, 440, 320, 50), "ZAMKNIJ [ESC]"),
        ]:
            draw_pixel_panel(SCREEN, rect, border_color=DARK_GOLD)
            t = FONT_BUTTON.render(label, True, WHITE)
            SCREEN.blit(t, t.get_rect(center=rect.center))

    def _draw_game_over(self):
        panel = pygame.Rect(WIDTH // 2 - 340, 110, 680, 500)
        draw_pixel_panel(SCREEN, panel, border_color=RED)

        title = FONT_TITLE.render("KONIEC WYPRAWY", True, RED)
        SCREEN.blit(title, title.get_rect(center=(WIDTH // 2, 180)))

        p = self.player
        stats = [
            f"Bohater: {p.name} ({p.character_class})",
            f"Osiągnięty poziom: {p.level}  |  EXP: {p.experience}",
            f"Zebrane złoto: {p.gold}  |  Piętro lochu: {self.dungeon.floor}",
        ]
        for i, line in enumerate(stats):
            s = FONT_TEXT.render(line, True, WHITE)
            SCREEN.blit(s, s.get_rect(center=(WIDTH // 2, 270 + i * 38)))

        for btn in self.gameover_buttons:
            btn.draw(SCREEN)


    def run(self):
        while True:
            dt = clock.tick(FPS) / 1000.0
            self.handle_events()
            self.update(dt)
            self.draw()


if __name__ == "__main__":
    app = DungeonCrawlerApp()
    app.run()