import arcade
import random
import math

from pyglet.graphics import Batch

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
SCREEN_TITLE = "Fly Hunt"
BIRD_SPEED = 4
FLY_SPEED = 2
FLY_COUNT = 10
FLY_CHANGE_DIRECTION_CHANCE = 0.02


class Fly(arcade.Sprite):
    def __init__(self, filename, scale=1.0):
        super().__init__(filename, scale)

        self.texture = arcade.load_texture(filename)
        self.scale = scale
        self.set_random_direction()
        self.center_x = random.randint(int(self.width), int(SCREEN_WIDTH - self.width))
        self.center_y = random.randint(int(self.height), int(SCREEN_HEIGHT - self.height))

    def set_random_direction(self):
        """ Set a random movement direction for the fly """
        angle = random.uniform(0, 2 * math.pi)
        self.change_x = math.cos(angle) * FLY_SPEED
        self.change_y = math.sin(angle) * FLY_SPEED

    def update(self, delta_time):
        """ Move the fly and randomly change direction occasionally """
        self.center_x += self.change_x
        self.center_y += self.change_y

        if self.left < 0:
            self.left = 0
            self.change_x *= -1

        elif self.right > SCREEN_WIDTH:
            self.right = SCREEN_WIDTH
            self.change_x *= -1

        if self.bottom < 0:
            self.bottom = 0
            self.change_y *= -1

        elif self.top > SCREEN_HEIGHT:
            self.top = SCREEN_HEIGHT
            self.change_y *= -1

        # Random direction change
        if random.random() < FLY_CHANGE_DIRECTION_CHANCE:
            self.set_random_direction()


class Bird(arcade.Sprite):
    def __init__(self, filename, x, y, scale=1.0, controls="arrows"):
        super().__init__(filename, scale)
        self.score = 0
        self.controls = controls  # "arrows" or "wasd"

        self.scale = scale
        self.texture = arcade.load_texture(filename)
        self.center_x = x
        self.center_y = y

    def update_movement(self, keys):
        """ Update movement based on pressed keys """
        x, y = self.center_x, self.center_y

        if self.controls == 'wasd':
            if arcade.key.W in keys:
                self.center_y += BIRD_SPEED
            if arcade.key.A in keys:
                self.center_x -= BIRD_SPEED
            if arcade.key.S in keys:
                self.center_y -= BIRD_SPEED
            if arcade.key.D in keys:
                self.center_x += BIRD_SPEED

        else:
            if arcade.key.UP in keys:
                self.center_y += BIRD_SPEED
            if arcade.key.LEFT in keys:
                self.center_x -= BIRD_SPEED
            if arcade.key.DOWN in keys:
                self.center_y -= BIRD_SPEED
            if arcade.key.RIGHT in keys:
                self.center_x += BIRD_SPEED

        if self.left < 0:
            self.left = 0
        if self.right > SCREEN_WIDTH:
            self.right = SCREEN_WIDTH
        if self.bottom < 0:
            self.bottom = 0
        if self.top > SCREEN_HEIGHT:
            self.top = SCREEN_HEIGHT


class GameWindow(arcade.Window):
    def __init__(self, width, height, title):
        super().__init__(width, height, title)
        arcade.set_background_color(arcade.color.SKY_BLUE)

        self.bite_sound = arcade.load_sound('assets/sounds/bite.wav')
        self.restart_sound = arcade.load_sound('assets/sounds/restart.wav')

    def setup(self):
        """ Set up the game and initialize the variables """
        self.bird_list = arcade.SpriteList()
        self.fly_list = arcade.SpriteList()
        self.batch = Batch()
        self.key_set = set()

        for _ in range(8):
            fly = Fly('assets/imgs/fly.png', scale=0.1)
            self.fly_list.append(fly)

        self.bird1 = Bird('assets/imgs/bird1.png', SCREEN_WIDTH / 4, SCREEN_HEIGHT / 2,
                          scale=0.3, controls='wasd')
        self.bird_list.append(self.bird1)

        self.bird2 = Bird('assets/imgs/bird2.png', SCREEN_WIDTH / 4 * 3, SCREEN_HEIGHT / 2, scale=0.4)
        self.bird_list.append(self.bird2)

        self.bird1_score = 0
        self.bird2_score = 0

        self.text1 = arcade.Text(
            text=f'Player 1: {self.bird1_score}',
            x=30,
            y=30,
            color=arcade.color.RED,
            font_size=30,
            width=50,
            batch=self.batch
        )

        self.text2 = arcade.Text(
            text=f'Player 2: {self.bird2_score}',
            x=SCREEN_WIDTH - 200,
            y=30,
            color=arcade.color.BLUE,
            font_size=30,
            width=50,
            batch=self.batch
        )

    def on_draw(self):
        """ Render the screen """
        self.clear()

        self.fly_list.draw()
        self.bird_list.draw()

        # Draw texts
        self.text1 = arcade.Text(
            text=f'Player 1: {self.bird1_score}',
            x=30,
            y=30,
            color=arcade.color.RED,
            font_size=30,
            width=50,
            batch=self.batch
        )
        self.text2 = arcade.Text(
            text=f'Player 2: {self.bird2_score}',
            x=SCREEN_WIDTH - 200,
            y=30,
            color=arcade.color.BLUE,
            font_size=30,
            width=50,
            batch=self.batch
        )

        if self.bird1_score + self.bird2_score == 8:
            self.finish_text = arcade.Text(
                text='Game is over. PRESS SPACE to restart.',
                x=43,
                y=SCREEN_HEIGHT / 2,
                color=arcade.color.WHITE,
                font_size=36,
                width=400,
                batch=self.batch
            )

        self.batch.draw()

    def on_update(self, delta_time):
        """ Game logic """
        self.fly_list.update(delta_time=delta_time)
        self.bird_list.update(delta_time=delta_time)

        if self.bird1_score + self.bird2_score != 8:
            self.bird1.update_movement(self.key_set)
            self.bird2.update_movement(self.key_set)

        bird1_flies_collision = arcade.check_for_collision_with_list(self.bird1, self.fly_list)
        for fly in bird1_flies_collision:
            self.bite_sound.play()
            self.bird1_score += 1
            fly.remove_from_sprite_lists()

        bird2_flies_collision = arcade.check_for_collision_with_list(self.bird2, self.fly_list)
        for fly in bird2_flies_collision:
            self.bite_sound.play()
            self.bird2_score += 1
            fly.remove_from_sprite_lists()


    def on_key_press(self, key, modifiers):
        """ Handle key presses """
        if key == arcade.key.SPACE and self.bird2_score + self.bird1_score == 8:
            self.restart_sound.play()
            self.setup()

        self.key_set.add(key)

    def on_key_release(self, key, modifiers):
        """ Handle key releases """
        if key in self.key_set:
            self.key_set.remove(key)


def setup_game(width=800, height=600, title="Fly Hunt"):
    game = GameWindow(width, height, title)
    game.setup()
    return game


def main():
    setup_game(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
    arcade.run()


if __name__ == "__main__":
    main()