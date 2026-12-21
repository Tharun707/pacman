from array import array
from math import sin, tau

import pygame


def tune(notes, duration, volume):

    samples = array("h")

    rate = pygame.mixer.get_init()[0]
    length = int(rate * duration)

    for note in notes:

        for i in range(length):

            wave = sin(tau * note * i / rate)
            fade = min(1, i / 100) * (1 - i / length)

            value = int(volume * wave * fade)
            samples.append(value)

    return pygame.mixer.Sound(buffer=samples)


class Audio:

    def __init__(self):

        self.enabled = False

        if not pygame.mixer.get_init():
            return

        self.effects = {
            "dot": tune([880], 0.045, 2600),
            "freeze": tune([392, 587, 784], 0.09, 4800),
            "tag": tune([988, 1319], 0.07, 3600),
            "hit": tune([294, 196, 110], 0.14, 6000),
            "clear": tune([330, 494, 659, 784, 988], 0.12, 4500)
        }

        notes = [
            147, 294, 440, 0,
            220, 330, 494, 330,
            196, 392, 587, 0,
            165, 330, 247, 220
        ]

        self.music = tune(notes, 0.21, 1300)

        self.toggle()

    def toggle(self):

        if pygame.mixer.get_init():

            self.enabled = not self.enabled

            if self.enabled:
                self.music.play(-1)
            else:
                pygame.mixer.stop()

    def play(self, name):

        if self.enabled:
            self.effects[name].play()