import pygame

class Player:
 def init(self): 
    self.rect = pygame.Rect(270, 430, 60, 40)



def move(self):
    keys = pygame.key.get_pressed()

    if keys[pygame.K_LEFT] and self.rect.left > 0:
        self.rect.x -= 6

    if keys[pygame.K_RIGHT] and self.rect.right < 600:
        self.rect.x += 6

def draw(self, screen):
    pygame.draw.rect(screen, (50, 150, 255), self.rect)