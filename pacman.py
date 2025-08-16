import math
import random
import sys
from collections import deque

import pygame

# --- Config ---
TILE_SIZE = 24
MAP_STR = [
    "############################",
    "#............##............#",
    "#.####.#####.##.#####.####.#",
    "#o####.#####.##.#####.####o#",
    "#.####.#####.##.#####.####.#",
    "#..........................#",
    "#.####.##.########.##.####.#",
    "#.####.##.########.##.####.#",
    "#......##....##....##......#",
    "######.##### ## #####.######",
    "     #.##### ## #####.#     ",
    "     #.##          ##.#     ",
    "     #.## ###GG### ##.#     ",
    "######.## #      # ##.######",
    "      .   #PP  PP#   .      ",
    "######.## #      # ##.######",
    "     #.## ######## ##.#     ",
    "     #.##          ##.#     ",
    "     #.## ######## ##.#     ",
    "######.## ######## ##.######",
    "#............##............#",
    "#.####.#####.##.#####.####.#",
    "#o..##................##..o#",
    "###.##.##.########.##.##.###",
    "#......##....##....##......#",
    "#.##########.##.##########.#",
    "#..........................#",
    "############################",
]
# Legend:
# # wall, . pellet, o power pellet, space tunnel/empty, G ghost start, P pacman start

ROWS = len(MAP_STR)
COLS = len(MAP_STR[0])
WIDTH = COLS * TILE_SIZE
HEIGHT = ROWS * TILE_SIZE
FPS = 60

# Colors
BLACK = (0, 0, 0)
BLUE = (33, 33, 255)
WHITE = (255, 255, 255)
YELLOW = (255, 255, 0)
RED = (255, 0, 0)
PINK = (255, 105, 180)
CYAN = (0, 255, 255)
ORANGE = (255, 165, 0)
GREY = (70, 70, 70)

FONT = None

# Directions
DIRS = {
    'STOP': (0, 0),
    'UP': (0, -1),
    'DOWN': (0, 1),
    'LEFT': (-1, 0),
    'RIGHT': (1, 0),
}


def grid_to_pixel(pos):
    x, y = pos
    return x * TILE_SIZE + TILE_SIZE // 2, y * TILE_SIZE + TILE_SIZE // 2


def pixel_to_grid(px, py):
    return int(px // TILE_SIZE), int(py // TILE_SIZE)


def is_wall(grid, x, y):
    if x < 0 or x >= COLS or y < 0 or y >= ROWS:
        return True
    return grid[y][x] == '#'


def build_grid():
    grid = []
    pellets = set()
    power_pellets = set()
    pacman_start = (1, 1)
    ghost_starts = []
    for y, row in enumerate(MAP_STR):
        grid_row = []
        for x, ch in enumerate(row):
            grid_row.append(ch)
            if ch == '.':
                pellets.add((x, y))
            elif ch == 'o':
                power_pellets.add((x, y))
            elif ch == 'P':
                pacman_start = (x, y)
            elif ch == 'G':
                ghost_starts.append((x, y))
        grid.append(grid_row)
    # Fallbacks if not present
    if not ghost_starts:
        ghost_starts = [(COLS // 2 - 1, ROWS // 2), (COLS // 2, ROWS // 2)]
    return grid, pellets, power_pellets, pacman_start, ghost_starts


class Pacman:
    def __init__(self, pos):
        self.grid_pos = list(pos)
        self.pixel_pos = list(grid_to_pixel(pos))
        self.dir = DIRS['STOP']
        self.next_dir = DIRS['STOP']
        self.speed = 2
        self.radius = TILE_SIZE // 2 - 2
        self.alive = True

    def handle_input(self, keys):
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.next_dir = DIRS['UP']
        elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.next_dir = DIRS['DOWN']
        elif keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.next_dir = DIRS['LEFT']
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.next_dir = DIRS['RIGHT']

    def can_move(self, grid, direction):
        dx, dy = direction
        nx = self.grid_pos[0] + dx
        ny = self.grid_pos[1] + dy
        return not is_wall(grid, nx, ny)

    def update(self, grid):
        # Change direction at tile centers if possible
        if self.next_dir != self.dir:
            if self.at_center():
                if self.can_move(grid, self.next_dir):
                    self.dir = self.next_dir
        # Move if possible
        if self.can_move(grid, self.dir):
            self.pixel_pos[0] += self.dir[0] * self.speed
            self.pixel_pos[1] += self.dir[1] * self.speed
            gx, gy = pixel_to_grid(self.pixel_pos[0], self.pixel_pos[1])
            self.grid_pos = [gx, gy]
        else:
            # snap to center of current tile
            cx, cy = grid_to_pixel(self.grid_pos)
            self.pixel_pos[0], self.pixel_pos[1] = cx, cy

        # Screen wrap tunnels
        if self.grid_pos[0] <= 0 and self.dir == DIRS['LEFT']:
            self.grid_pos[0] = COLS - 1
            self.pixel_pos = list(grid_to_pixel(self.grid_pos))
        elif self.grid_pos[0] >= COLS - 1 and self.dir == DIRS['RIGHT']:
            self.grid_pos[0] = 0
            self.pixel_pos = list(grid_to_pixel(self.grid_pos))

    def at_center(self):
        cx, cy = grid_to_pixel(self.grid_pos)
        return abs(self.pixel_pos[0] - cx) < self.speed and abs(self.pixel_pos[1] - cy) < self.speed

    def draw(self, screen, mouth_phase):
        x, y = int(self.pixel_pos[0]), int(self.pixel_pos[1])
        pygame.draw.circle(screen, YELLOW, (x, y), self.radius)
        # simple mouth animation
        if self.dir != DIRS['STOP']:
            angle = 25 + 15 * math.sin(mouth_phase)
            start = 0
            if self.dir == DIRS['RIGHT']:
                start = 0
            elif self.dir == DIRS['LEFT']:
                start = 180
            elif self.dir == DIRS['UP']:
                start = 90
            elif self.dir == DIRS['DOWN']:
                start = 270
            rect = pygame.Rect(x - self.radius, y - self.radius, self.radius * 2, self.radius * 2)
            pygame.draw.arc(screen, BLACK, rect, math.radians(start - angle), math.radians(start + angle), self.radius)


class Ghost:
    def __init__(self, pos, color, role, scatter_target):
        self.grid_pos = list(pos)
        self.pixel_pos = list(grid_to_pixel(pos))
        self.start_pos = list(pos)
        self.dir = random.choice([DIRS['LEFT'], DIRS['RIGHT'], DIRS['UP'], DIRS['DOWN']])
        # base speed; will be adjusted per role below
        self.speed = 2.0
        self.radius = TILE_SIZE // 2 - 2
        self.color = color
        self.role = role  # 'blinky', 'pinky', 'inky', 'clyde'
        self.scatter_target = scatter_target
        self.frightened = False
        self.fright_timer = 0
        # per-ghost RNG to diversify choices
        self.rng = random.Random(hash((role, pos)))
        # per-ghost release delay to stagger exits
        self.release_timer = 0
        # role-based tweaks
        if self.role == 'blinky':
            self.speed = 2.2
            self.release_timer = 0
        elif self.role == 'pinky':
            self.speed = 2.0
            self.release_timer = int(FPS * 1.5)
        elif self.role == 'inky':
            self.speed = 2.0
            self.release_timer = int(FPS * 3)
        elif self.role == 'clyde':
            self.speed = 1.8
            self.release_timer = int(FPS * 4.5)

    def set_frightened(self, duration_frames=FPS * 6):
        self.frightened = True
        self.fright_timer = duration_frames

    def neighbors(self, grid, pos):
        x, y = pos
        for d in [DIRS['UP'], DIRS['DOWN'], DIRS['LEFT'], DIRS['RIGHT']]:
            nx, ny = x + d[0], y + d[1]
            if not is_wall(grid, nx, ny):
                yield (nx, ny), d

    def bfs_dir(self, grid, target):
        # Returns first step direction toward target using BFS
        start = tuple(self.grid_pos)
        if start == target:
            return self.dir
        q = deque([start])
        came = {start: None}
        while q:
            cur = q.popleft()
            if cur == target:
                break
            for (nx, ny), d in self.neighbors(grid, cur):
                if (nx, ny) not in came:
                    came[(nx, ny)] = cur
                    q.append((nx, ny))
        if target not in came:
            return random.choice([d for _, d in self.neighbors(grid, start)] or [self.dir])
        # backtrack one step
        cur = target
        prev = came[cur]
        while prev and prev != start:
            cur, prev = prev, came[prev]
        dx = cur[0] - start[0]
        dy = cur[1] - start[1]
        return (dx, dy)

    def choose_dir(self, grid, pacman, blinky_pos, mode):
        ppos = tuple(pacman.grid_pos)
        # frightened: flee farthest
        if self.frightened:
            options = [(pos, d) for pos, d in self.neighbors(grid, tuple(self.grid_pos))]
            if not options:
                return self.dir
            # allow reverse when frightened
            self.rng.shuffle(options)
            best = max(options, key=lambda nd: (nd[0][0] - ppos[0]) ** 2 + (nd[0][1] - ppos[1]) ** 2)
            return best[1]

        # scatter mode: head to corner
        if mode == 'SCATTER':
            return self._best_dir_towards(grid, self.scatter_target, allow_reverse=False, jitter=True)

        # chase mode: role-specific targets
        target = ppos
        if self.role == 'blinky':
            target = ppos
        elif self.role == 'pinky':
            dx, dy = pacman.dir
            tx = ppos[0] + 4 * dx
            ty = ppos[1] + 4 * dy
            target = (max(0, min(COLS - 1, tx)), max(0, min(ROWS - 1, ty)))
            if is_wall(grid, target[0], target[1]):
                target = ppos
        elif self.role == 'inky':
            dx, dy = pacman.dir
            p_ahead = (ppos[0] + 2 * dx, ppos[1] + 2 * dy)
            bx, by = (blinky_pos if blinky_pos is not None else ppos)
            vx, vy = p_ahead[0] - bx, p_ahead[1] - by
            target = (bx + 2 * vx, by + 2 * vy)
            target = (max(0, min(COLS - 1, target[0])), max(0, min(ROWS - 1, target[1])))
            if is_wall(grid, target[0], target[1]):
                target = ppos
        elif self.role == 'clyde':
            dist2 = (self.grid_pos[0] - ppos[0]) ** 2 + (self.grid_pos[1] - ppos[1]) ** 2
            if dist2 <= (8 * 8):
                target = self.scatter_target
            else:
                target = ppos
        return self._best_dir_towards(grid, target, allow_reverse=False, jitter=True)

    def _best_dir_towards(self, grid, target, allow_reverse=False, jitter=False):
        # Choose among neighbors minimizing manhattan distance to target
        cur = tuple(self.grid_pos)
        dirs = [DIRS['UP'], DIRS['LEFT'], DIRS['DOWN'], DIRS['RIGHT']]
        self.rng.shuffle(dirs)  # tie-break randomly per ghost
        best_dir = None
        best_dist = float('inf')
        reverse = (-self.dir[0], -self.dir[1])
        candidates = []
        for d in dirs:
            if not allow_reverse and d == reverse:
                continue
            nx, ny = cur[0] + d[0], cur[1] + d[1]
            if is_wall(grid, nx, ny):
                continue
            dist = abs(nx - target[0]) + abs(ny - target[1])
            candidates.append((dist, d))
        if not candidates:
            # dead-end, must allow reverse
            for d in dirs:
                nx, ny = cur[0] + d[0], cur[1] + d[1]
                if not is_wall(grid, nx, ny):
                    candidates.append((abs(nx - target[0]) + abs(ny - target[1]), d))
        candidates.sort(key=lambda x: x[0])
        if jitter and len(candidates) > 1 and self.rng.random() < 0.12:
            # occasionally pick 2nd best to desync paths
            return candidates[1][1]
        return candidates[0][1] if candidates else self.dir

    def update(self, grid, pacman, blinky_pos, mode):
        if self.release_timer > 0:
            self.release_timer -= 1
            return
        if self.frightened:
            self.fright_timer -= 1
            if self.fright_timer <= 0:
                self.frightened = False

        # change dir at centers
        cx, cy = grid_to_pixel(self.grid_pos)
        if abs(self.pixel_pos[0] - cx) < self.speed and abs(self.pixel_pos[1] - cy) < self.speed:
            self.dir = self.choose_dir(grid, pacman, blinky_pos, mode)

        # move
        nx = self.grid_pos[0] + self.dir[0]
        ny = self.grid_pos[1] + self.dir[1]
        if not is_wall(grid, nx, ny):
            self.pixel_pos[0] += self.dir[0] * self.speed
            self.pixel_pos[1] += self.dir[1] * self.speed
            gx, gy = pixel_to_grid(self.pixel_pos[0], self.pixel_pos[1])
            self.grid_pos = [gx, gy]
        else:
            self.dir = random.choice([DIRS['LEFT'], DIRS['RIGHT'], DIRS['UP'], DIRS['DOWN']])

        # wrap tunnels
        if self.grid_pos[0] <= 0 and self.dir == DIRS['LEFT']:
            self.grid_pos[0] = COLS - 1
            self.pixel_pos = list(grid_to_pixel(self.grid_pos))
        elif self.grid_pos[0] >= COLS - 1 and self.dir == DIRS['RIGHT']:
            self.grid_pos[0] = 0
            self.pixel_pos = list(grid_to_pixel(self.grid_pos))

    def draw(self, screen):
        x, y = int(self.pixel_pos[0]), int(self.pixel_pos[1])
        color = CYAN if self.frightened else self.color
        pygame.draw.circle(screen, color, (x, y), self.radius)
        # eyes
        eye_dx = 4 * (1 if self.dir[0] > 0 else -1 if self.dir[0] < 0 else 0)
        eye_dy = 4 * (1 if self.dir[1] > 0 else -1 if self.dir[1] < 0 else 0)
        pygame.draw.circle(screen, WHITE, (x - 5 + eye_dx, y - 5 + eye_dy), 3)
        pygame.draw.circle(screen, WHITE, (x + 5 + eye_dx, y - 5 + eye_dy), 3)


class Game:
    def __init__(self):
        pygame.init()
        global FONT
        FONT = pygame.font.SysFont('arial', 18)
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption('Pac-Man (Minimal)')
        self.clock = pygame.time.Clock()
        self.grid, self.pellets, self.power, pstart, gstarts = build_grid()
        if pstart == (1, 1):
            # use a reasonable default if 'P' not specified
            pstart = (14, 23)
        self.pacman = Pacman(pstart)
        # Create four ghosts with roles and scatter corners
        roles = ['blinky', 'pinky', 'inky', 'clyde']
        colors = {"blinky": RED, "pinky": PINK, "inky": CYAN, "clyde": ORANGE}
        corners = {
            'blinky': (COLS - 2, 1),          # top-right
            'pinky': (1, 1),                  # top-left
            'inky': (COLS - 2, ROWS - 2),     # bottom-right
            'clyde': (1, ROWS - 2),           # bottom-left
        }
        self.ghosts = []
        for i in range(min(4, max(1, len(gstarts)))):
            role = roles[i]
            start = gstarts[i % len(gstarts)]
            self.ghosts.append(Ghost(start, colors[role], role, corners[role]))
        self.score = 0
        self.lives = 3
        self.state = 'PLAY'  # PLAY, WIN, GAMEOVER
        self.mouth_phase = 0
        # global mode timer alternating scatter/chase
        self.mode = 'SCATTER'
        self.mode_timer = FPS * 7
        self._cycle = 0

    def reset_after_death(self):
        # reset positions but keep score and pellets
        _, _, _, pstart, gstarts = build_grid()
        if pstart == (1, 1):
            pstart = (14, 23)
        self.pacman = Pacman(pstart)
        for i, g in enumerate(self.ghosts):
            # return to own start position
            gs = tuple(g.start_pos)
            g.grid_pos = list(gs)
            g.pixel_pos = list(grid_to_pixel(gs))
            g.dir = random.choice([DIRS['LEFT'], DIRS['RIGHT'], DIRS['UP'], DIRS['DOWN']])
            g.frightened = False
            g.fright_timer = 0

    def handle_collisions(self):
        # pellets
        gp = tuple(self.pacman.grid_pos)
        if gp in self.pellets:
            self.pellets.remove(gp)
            self.score += 10
        if gp in self.power:
            self.power.remove(gp)
            self.score += 50
            for g in self.ghosts:
                g.set_frightened()

        # ghosts
        for g in self.ghosts:
            if tuple(g.grid_pos) == gp:
                if g.frightened:
                    # eat ghost
                    self.score += 200
                    # send back to its own start
                    gs = tuple(g.start_pos)
                    g.grid_pos = list(gs)
                    g.pixel_pos = list(grid_to_pixel(gs))
                    g.frightened = False
                    g.fright_timer = 0
                else:
                    # pacman dies
                    self.lives -= 1
                    if self.lives <= 0:
                        self.state = 'GAMEOVER'
                    else:
                        self.reset_after_death()

        if not self.pellets and not self.power:
            self.state = 'WIN'

    def draw_map(self):
        for y in range(ROWS):
            for x in range(COLS):
                if self.grid[y][x] == '#':
                    pygame.draw.rect(self.screen, BLUE, (x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE), border_radius=4)
        # pellets
        for (x, y) in self.pellets:
            px, py = grid_to_pixel((x, y))
            pygame.draw.circle(self.screen, WHITE, (px, py), 3)
        for (x, y) in self.power:
            px, py = grid_to_pixel((x, y))
            pygame.draw.circle(self.screen, WHITE, (px, py), 6)

    def draw_hud(self):
        text = FONT.render(f"Score: {self.score}   Lives: {self.lives}", True, WHITE)
        self.screen.blit(text, (10, 5))

    def draw_overlay(self):
        if self.state == 'WIN':
            msg = 'YOU WIN! Press R to restart or ESC to quit.'
        elif self.state == 'GAMEOVER':
            msg = 'GAME OVER. Press R to restart or ESC to quit.'
        else:
            return
        surf = FONT.render(msg, True, WHITE)
        rect = surf.get_rect(center=(WIDTH // 2, HEIGHT // 2))
        self.screen.blit(surf, rect)

    def restart(self):
        self.__init__()

    def update(self):
        keys = pygame.key.get_pressed()
        if self.state == 'PLAY':
            self.pacman.handle_input(keys)
            self.pacman.update(self.grid)
            # mode timer
            self.mode_timer -= 1
            if self.mode_timer <= 0:
                if self.mode == 'SCATTER':
                    self.mode = 'CHASE'
                    self.mode_timer = FPS * 20
                else:
                    self.mode = 'SCATTER'
                    self.mode_timer = FPS * 7
            blinky_pos = tuple(self.ghosts[0].grid_pos) if self.ghosts else None
            for g in self.ghosts:
                g.update(self.grid, self.pacman, blinky_pos, self.mode)
            self.handle_collisions()
            self.mouth_phase += 0.3
        else:
            if keys[pygame.K_r]:
                self.restart()

    def draw(self):
        self.screen.fill(BLACK)
        self.draw_map()
        for g in self.ghosts:
            g.draw(self.screen)
        self.pacman.draw(self.screen, self.mouth_phase)
        self.draw_hud()
        self.draw_overlay()
        pygame.display.flip()

    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

            self.update()
            self.draw()
            self.clock.tick(FPS)


if __name__ == '__main__':
    Game().run()
