import pygame
import random

class Coin:
 def init(self):
  self.rect = pygame.Rect(
random.randint(10, 570), 0, 25, 25
)



def move(self):
    self.rect.y += 5

def draw(self, screen):
    pygame.draw.ellipse(
        screen, (255, 220, 0), self.rect
    )