from dataclasses import dataclass
from random import randint

import arcade


@dataclass
class Particle:
    x: int
    y: int


class ParticleSim(arcade.View):
    def __init__(self):
        super().__init__()

        self.particles = [
            Particle(randint(0, 800), randint(0, 600)) for _ in range(100)
        ]

        self.background_color = arcade.color.BLACK

    def on_draw(self):
        self.clear()
        for particle in self.particles:
            arcade.draw_circle_filled(particle.x, particle.y, 2, arcade.color.WHITE)

    def on_update(self, delta_time):
        pass


def main():
    window = arcade.Window(800, 600, "Particle Life")
    sim = ParticleSim()
    window.show_view(sim)
    arcade.run()


if __name__ == "__main__":
    main()
