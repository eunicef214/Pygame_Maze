import pygame
import random
import os
import platform
from collections import deque, defaultdict

pygame.init()

def load_emoji_font():
    system = platform.system()

    # so others can run program 
    if system == "Darwin":  # macOS
        path = "/System/Library/Fonts/Apple Color Emoji.ttc"
    elif system == "Windows":
        path = "C:\\Windows\\Fonts\\seguiemj.ttf"
    elif system == "Linux":
        path = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
    else:
        path = None

    if path and os.path.exists(path):
        try:
            return pygame.font.Font(path, CELL_SIZE)
        except Exception as e:
            print(f"Could not load emoji font: {e}")

    print("Emoji font not found. Falling back to default font.")
    return pygame.font.SysFont("Arial", CELL_SIZE)

# set up display 
CELL_SIZE = 40
MAZE_WIDTH = 20
MAZE_HEIGHT = 20
SCREEN_WIDTH = CELL_SIZE * MAZE_WIDTH
SCREEN_HEIGHT = CELL_SIZE * MAZE_HEIGHT

# adding emoji for character, depending on the program is ran on
emoji_font = load_emoji_font()


# set the colors for display 
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (0, 0, 255)
RED = (255, 0, 0)
GREEN = (0, 200, 0)
YELLOW = (255, 255, 0)


# Maze is a dict from (row, col) to [left, up, right, down]
# referenced code from class
def make_empty_maze(width, height):
    maze = {}
    for row in range(height):
        for col in range(width):
            maze[(row, col)] = [1, 1, 1, 1] 
    return maze

# Deltas for directions: L, U, R, D
DIRS = {
    0: (0, -1),  # left
    1: (-1, 0),  # up
    2: (0, 1),   # right
    3: (1, 0),   # down
}

OPPOSITE = {
    0: 2,
    1: 3,
    2: 0,
    3: 1,
}

def generate_maze_backtracker(width, height, extra_walls_to_remove=60):
    maze = make_empty_maze(width, height)
    visited = set()

    def visit(r, c):
        visited.add((r, c))
        directions = [0, 1, 2, 3]
        random.shuffle(directions)
        for d in directions:
            dr, dc = DIRS[d]
            nr, nc = r + dr, c + dc
            if 0 <= nr < height and 0 <= nc < width and (nr, nc) not in visited:
                maze[(r, c)][d] = 0               # Knock down wall to neighbor
                maze[(nr, nc)][OPPOSITE[d]] = 0   # Knock down wall from neighbor back
                visit(nr, nc)

    visit(0, 0)  # Start from top-left

    # Knock down extra random walls to create loops
    all_cells = list(maze.keys())
    for _ in range(extra_walls_to_remove):
        r, c = random.choice(all_cells)
        possible = []
        for d in range(4):
            dr, dc = DIRS[d]
            nr, nc = r + dr, c + dc
            if 0 <= nr < height and 0 <= nc < width and maze[(r, c)][d] == 1:
                possible.append((d, (nr, nc)))
        if possible:
            d, (nr, nc) = random.choice(possible)
            maze[(r, c)][d] = 0
            maze[(nr, nc)][OPPOSITE[d]] = 0

    return maze

def draw_maze(screen, maze, width, height):
    screen.fill((255, 255, 255))
    for (row, col), walls in maze.items():
        x = col * CELL_SIZE
        y = row * CELL_SIZE
        if walls[0]:  # left
            pygame.draw.line(screen, (0, 0, 0), (x, y), (x, y + CELL_SIZE), 2)
        if walls[1]:  # up
            pygame.draw.line(screen, (0, 0, 0), (x, y), (x + CELL_SIZE, y), 2)
        if walls[2]:  # right
            pygame.draw.line(screen, (0, 0, 0), (x + CELL_SIZE, y), (x + CELL_SIZE, y + CELL_SIZE), 2)
        if walls[3]:  # down
            pygame.draw.line(screen, (0, 0, 0), (x, y + CELL_SIZE), (x + CELL_SIZE, y + CELL_SIZE), 2)

    # Draw start (top-left)
    pygame.draw.rect(screen, (255, 0, 0), (5, 5, CELL_SIZE - 10, CELL_SIZE - 10))  # red

    # Draw end (bottom-right)
    end_x = (width - 1) * CELL_SIZE + 5
    end_y = (height - 1) * CELL_SIZE + 5
    pygame.draw.rect(screen, (0, 0, 0), (end_x, end_y, CELL_SIZE - 10, CELL_SIZE - 10))  # black


class MazeGame:
    def __init__(self, maze, width, height, emoji_font):
        pygame.init()
        self.maze = maze
        self.width = width
        self.height = height
        self.screen = pygame.display.set_mode((width * CELL_SIZE, height * CELL_SIZE))
        pygame.display.set_caption("Maze Game")
        self.clock = pygame.time.Clock()
        self.start = (0, 0)
        self.end = (height - 1, width - 1)
        self.player_pos = self.start
        self.path = [self.start]  # Store visited path

        # BFS shortest path stored
        self.bfs_path = []

        # store font for emoji
        self.emoji_font = emoji_font

    def draw_maze(self):
        for r in range(self.height):
            for c in range(self.width):
                x = c * CELL_SIZE
                y = r * CELL_SIZE
                cell = self.maze[(r, c)]

                # color
                rect_color = WHITE
                if (r, c) == self.start:
                    rect_color = BLUE
                elif (r, c) == self.end:
                    rect_color = RED
                elif (r, c) in self.bfs_path and (r, c) != self.start and (r, c) != self.end:
                    rect_color = YELLOW
                elif (r, c) in self.path and (r, c) != self.start:
                    rect_color = GREEN

                
                pygame.draw.rect(self.screen, rect_color, (x, y, CELL_SIZE, CELL_SIZE))
                # add details to maze
                pygame.draw.rect(self.screen, (200, 200, 200), (x, y, CELL_SIZE, CELL_SIZE), 1)  

                # Draw walls
                if cell[0]:  # Left
                    pygame.draw.line(self.screen, BLACK, (x, y), (x, y + CELL_SIZE), 2)
                if cell[1]:  # Up
                    pygame.draw.line(self.screen, BLACK, (x, y), (x + CELL_SIZE, y), 2)
                if cell[2]:  # Right
                    pygame.draw.line(self.screen, BLACK, (x + CELL_SIZE, y), (x + CELL_SIZE, y + CELL_SIZE), 2)
                if cell[3]:  # Down
                    pygame.draw.line(self.screen, BLACK, (x, y + CELL_SIZE), (x + CELL_SIZE, y + CELL_SIZE), 2)

        # Draw the player as a emoji (with shadow)
        pr, pc = self.player_pos
        px = pc * CELL_SIZE + CELL_SIZE // 2
        py = pr * CELL_SIZE + CELL_SIZE // 2


        # emoji on top
        try: 
            emoji_surface = self.emoji_font.render("👾", True, (0, 0, 0))
            emoji_surface = pygame.transform.smoothscale(emoji_surface, (int(CELL_SIZE * 0.6), int(CELL_SIZE * 0.6)))
            emoji_rect = emoji_surface.get_rect(center=(px, py))
            self.screen.blit(emoji_surface, emoji_rect)
        except: # if emoji is not able to load, use a circle
            pygame.draw.circle(self.screen, (0, 0, 0), (px, py), CELL_SIZE // 4)




    def handle_key(self, key):
        old_pos = self.player_pos
        r, c = old_pos

        if key == pygame.K_LEFT and self.maze[(r, c)][0] == 0 and c > 0:
            c -= 1
        elif key == pygame.K_UP and self.maze[(r, c)][1] == 0 and r > 0:
            r -= 1
        elif key == pygame.K_RIGHT and self.maze[(r, c)][2] == 0 and c < self.width - 1:
            c += 1
        elif key == pygame.K_DOWN and self.maze[(r, c)][3] == 0 and r < self.height - 1:
            r += 1

        new_pos = (r, c)
        if new_pos != old_pos:
            self.player_pos = new_pos
            if new_pos not in self.path:
                self.path.append(new_pos)


    # add method for BFS for shortest path, more than 1
    def bfs(self, start, goal, max_paths=50):
        queue = deque([start])
        visited = {start: 0}
        prev = defaultdict(list)
        min_path_length = None

        while queue:
            u = queue.popleft()
            if min_path_length is not None and visited[u] > min_path_length:
                break
            if u == goal:
                min_path_length = visited[u]
                continue

            r,c = u
            # check the neighbors
            dir_map = {(-1, 0): 1, (1, 0): 3, (0, -1): 0, (0, 1): 2}
            for dr, dc in dir_map:
                nr, nc = r + dr, c + dc
                v = (nr, nc)
                if 0 <= nr < self.height and 0 <= nc < self.width:
                    wall_idx = dir_map[(dr, dc)]
                    if self.maze[(r, c)][wall_idx] == 0:
                        if v not in visited:
                            visited[v] = visited[u] + 1
                            queue.append(v)
                            prev[v].append(u)
                        elif visited[v] == visited[u] + 1:
                            prev[v].append(u)

        # Reconstruct the shortest path
        all_paths = []
        path_count = 0


        def backtrack(path, node):
            nonlocal path_count
            if path_count >= max_paths:
                return
            if node == start:
                all_paths.append([start] + path[::-1])
                path_count += 1
                return
            for parent in prev[node]:
                backtrack(path + [node], parent)

        if goal in prev:
            backtrack([], goal)

        return all_paths


    def compare_paths(self):
        # Get the shortest path using BFS
        all_bfs_paths = self.bfs(self.start, self.end, max_paths=50)

        if not all_bfs_paths:
            print("No path found using BFS.")
            return "No path found."

        # store for visualization
        self.bfs_path = all_bfs_paths[0]
        
        # Compare the user's path to the BFS path
        user_path_set = set(self.path)
        bfs_path_set_list = [set(p) for p in all_bfs_paths]
        if any(user_path_set == bfs_set for bfs_set in bfs_path_set_list):
            return "You took the shortest path!"
        else:
            return "You did not take the shortest path..."
            


    def run(self):
        self.running = True
        game_over = False
        while self.running:
            if not game_over:
                self.screen.fill(WHITE)
                self.draw_maze()
                pygame.display.flip()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    if not game_over:
                        self.handle_key(event.key)

            if self.player_pos == self.end and not game_over: 
                self.show_win_screen()
                game_over = True

            self.clock.tick(60)



    def show_win_screen(self):
        # showing end message 
        result_message = self.compare_paths()
        took_shortest = "shortest" in result_message


        self.draw_maze()

        font = pygame.font.SysFont("Arial", 32)
        text = font.render("End of Maze!", True, (0, 0, 0))
        text_rect = text.get_rect(center=(self.width * CELL_SIZE // 2, self.height * CELL_SIZE // 2 - 50))
        self.screen.blit(text, text_rect)

        result_font = pygame.font.SysFont("Arial", 28)
        result_color = (0, 0, 255) if took_shortest else (200, 0, 0)
        result_text = result_font.render(result_message, True, result_color)
        result_rect = result_text.get_rect(center=(self.width * CELL_SIZE // 2, self.height * CELL_SIZE // 2))
        self.screen.blit(result_text, result_rect)


        pygame.display.flip()


        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False 
                    waiting = False
                elif event.type == pygame.KEYDOWN:
                    waiting = False
                    self.running = False


def main():
    maze = generate_maze_backtracker(MAZE_WIDTH, MAZE_HEIGHT, extra_walls_to_remove=80)
    game = MazeGame(maze, MAZE_WIDTH, MAZE_HEIGHT, emoji_font)
    game.run()


if __name__ == "__main__":
    main()
    