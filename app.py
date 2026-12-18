import tkinter
from tkinter import filedialog
import pygame

from visuals.maze_renderer import MazeRenderer
from maze_utils.maze import Maze
from visuals.fire_vfx import FireVfx
from settings import *
from visuals.ui import UI
from PIL import Image
from collections.abc import Callable


class App:
    def __init__(self):
        pygame.init()

        self.generation = None
        self.generation_timer: float = 0.0
        self.generation_delay: float = 0.005
        self.generating: bool = False

        self.clock = pygame.time.Clock()

        self.screen = pygame.display.set_mode(RES)
        pygame.display.set_caption("Maze Generator/Solver")

        self.maze: Maze = Maze()
        self.renderer: MazeRenderer = MazeRenderer(self.screen, self.maze)

        self.show_path: bool = False
        self.show_fire: bool = False
        self.running: bool = True

        self.delta_time = 0

        self.fire = FireVfx(self)

        self.ui = UI(
            self.screen,
            self.generate_maze,
            self.toggle_path,
            self.save_image,
            self.toggle_fire,
        )

    def generate_maze(self, bound_x: int, bound_y: int):
        self.generation = self.maze.generate_maze(bound_x, bound_y)
        self.generation_timer = 0.0
        self.generating = True

        self.show_path = False
        self.ui.set_generation_active(True)

    def toggle_path(self):
        if self.generating:
            return

        self.show_path = not self.show_path

    def toggle_fire(self):
        if self.generating:
            return

        self.show_fire = not self.show_fire

    def save_image(self, draw_maze_func: Callable | None = None,
                   draw_solution_func: Callable | None = None,
                   screen_maze_rect: pygame.Rect | None = None):
        if self.generating:
            return

        if screen_maze_rect is None:
            screen_maze_rect = self.renderer.maze_rect
        if draw_maze_func is None:
            draw_maze_func = self.renderer.draw
        if draw_solution_func is None:
            draw_solution_func = self.renderer.draw_path

        root = tkinter.Tk()
        root.withdraw()
        file_path = filedialog.asksaveasfilename(
            defaultextension='.pdf',
            filetypes=[("PDF Document", "*.pdf")],
            title="Export Maze & Solution PDF"
        )
        if not file_path:
            return

        def surface_to_pil(surf: pygame.Surface):
            img_str = pygame.image.tobytes(surf, 'RGB')
            return Image.frombytes("RGB", surf.get_size(), img_str)

        self.screen.fill(BLACK)
        draw_maze_func()
        maze_surface_clean = self.screen.subsurface(screen_maze_rect).copy()
        pil_unsolved = surface_to_pil(maze_surface_clean)

        draw_solution_func()
        maze_surface_solved = self.screen.subsurface(screen_maze_rect).copy()
        pil_solved = surface_to_pil(maze_surface_solved)

        pil_unsolved.save(
            file_path,
            "PDF",
            save_all=True,
            append_images=[pil_solved],
            resolution=100.0
        )

    def process_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT or \
                (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                self.running = False

            self.ui.process_events(event)

    def update_generation(self):
        if not self.generating:
            return

        self.generation_timer += self.delta_time

        while self.generation_timer >= self.generation_delay:
            self.generation_timer -= self.generation_delay

            try:
                next(self.generation)
            except StopIteration:
                self.finish_generation()
                break

            if self.maze.visible_cell_count >= self.maze.bound_x * self.maze.bound_y:
                self.finish_generation()
                break

    def finish_generation(self):
        self.generating = False
        self.generation = None
        self.generation_timer = 0.0
        self.ui.set_generation_active(False)

    def update(self):
        self.delta_time = self.clock.tick(MAX_FPS) / 1000

        if self.show_fire: self.fire.update()

        self.update_generation()

        self.ui.update(self.delta_time)

        pygame.display.set_caption(f"{self.clock.get_fps() :.1f}")

    def draw(self):
        self.screen.fill(BLACK)

        if self.show_fire: self.fire.draw()

        self.renderer.draw()

        if self.show_path:
            self.renderer.draw_path()

        self.ui.draw()

        pygame.display.flip()

    def run(self):
        self.generate_maze(INIT_MAZE_BOUND_X, INIT_MAZE_BOUND_Y)

        while self.running:
            self.process_events()
            self.update()
            self.draw()

        pygame.quit()