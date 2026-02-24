from dataclasses import dataclass, field
from math import sqrt
from random import randint, random

import arcade
from arcade import Vec2
from pyglet.math import clamp


@dataclass
class Particle:
    pos: Vec2
    vel: Vec2
    species: int

    @classmethod
    def new(cls):
        return cls(Vec2(randint(0, 800), randint(0, 600)), Vec2(0, 0), 0)


@dataclass
class Params:
    interaction_radius: float = 100
    force_softening: float = 10
    max_force: float = 500
    species_count: int = 2
    collision_radius: float = 2
    collision_strength: float = 10
    damping: float = 0.999
    max_velocity: float = 100 * 0.25
    timescale: float = 10
    interaction_matrix: list[list[float]] = field(
        default_factory=lambda: [[0.5, -0.1], [-0.5, 0.1]]
    )


class ParticleSim(arcade.View):
    def __init__(self):
        super().__init__()

        self.particles = [Particle.new() for _ in range(100)]

        self.background_color = arcade.color.BLACK

    def on_draw(self):
        self.clear()
        for particle in self.particles:
            arcade.draw_circle_filled(
                particle.pos.x, particle.pos.y, 2, arcade.color.WHITE
            )

    def on_update(self, delta_time):
        params = Params()

        # calculate particle forces
        next_particles = []
        for i, particle in enumerate(self.particles):
            force = Vec2(0, 0)
            for j, other_particle in enumerate(self.particles):
                if i != j:
                    r = other_particle.pos - particle.pos
                    dist = r.length()

                    if dist > 0.0001:
                        dir = r.normalize()
                        # Particle attraction/repulsion
                        if dist < params.interaction_radius:
                            f = params.interaction_matrix[particle.species][
                                other_particle.species
                            ]
                            force += dir * apply_force(
                                f, dist, params.force_softening, params.max_force
                            )

                        # Particle collision (with softening + clamp)
                        min_dist = params.collision_radius * 2.0
                        if dist < min_dist:
                            penetration = min_dist - dist
                            f = penetration * params.collision_strength
                            force -= dir * apply_force(
                                f, dist, params.force_softening, params.max_force
                            )

                    else:
                        # same position, so push apart in a random direction
                        dir = Vec2(random(), random()).normalize()
                        f = params.collision_strength * params.collision_radius
                        force -= dir * f
                        force -= dir * apply_force(
                            f, 0.001, params.force_softening, params.max_force
                        )

            pos = particle.pos
            vel = particle.vel

            # Integrate velocity
            vel += force * delta_time * params.timescale
            vel *= params.damping

            # Velocity clamp
            speed = vel.length()
            if speed > params.max_velocity:
                vel = vel.normalize() * params.max_velocity

            pos += vel * delta_time * params.timescale

            next_particles.append(Particle(pos, vel, particle.species))

        self.particles = next_particles


def apply_force(f, dist, softening, max_force):
    softened_dist = sqrt(dist * dist + softening * softening)
    force_mag = f / softened_dist
    return clamp(force_mag, -max_force, max_force)


def main():
    window = arcade.Window(800, 600, "Particle Life")
    sim = ParticleSim()
    window.show_view(sim)
    arcade.run()


if __name__ == "__main__":
    main()
