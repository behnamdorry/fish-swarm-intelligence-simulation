import pygame
import sys
import random
import math

# Initialize pygame
pygame.init()

# Get screen info - DOUBLE the window size
screen_info = pygame.display.Info()
screen_width = screen_info.current_w // 1.5  # Larger window
screen_height = screen_info.current_h // 1.5

# Make it square but larger - CONVERT TO INTEGER
window_size = int(min(screen_width, screen_height))
screen = pygame.display.set_mode((window_size, window_size))
pygame.display.set_caption("Fish Swarm Intelligence - Escape from Shark")

# Colors
WHITE = (255, 255, 255)
BLUE = (0, 100, 255)
RED = (255, 0, 0)
GREEN = (0, 200, 100)
BLACK = (0, 0, 0)
ORANGE = (255, 165, 0)
PURPLE = (180, 0, 180)
LIGHT_BLUE = (100, 150, 255)
YELLOW = (255, 255, 0)
DARK_BLUE = (0, 0, 139)

class Shark:
    def __init__(self):
        self.radius = 15  # Smaller shark size - similar to fish
        self.color = RED
        self.x = window_size // 2
        self.y = window_size // 2
        self.speed = 6  # Slightly faster for larger area
    
    def update(self, mouse_pos):
        self.x, self.y = mouse_pos
        
        # Keep shark within bounds
        self.x = max(self.radius, min(window_size - self.radius, self.x))
        self.y = max(self.radius, min(window_size - self.radius, self.y))
    
    def draw(self):
        # Draw shark as a more realistic shape but smaller
        mouse_rel = pygame.mouse.get_rel()
        if mouse_rel[0] == 0 and mouse_rel[1] == 0:
            angle = 0
        else:
            angle = math.atan2(mouse_rel[1], mouse_rel[0])
        
        # Main body - smaller
        pygame.draw.ellipse(screen, self.color, 
                           (self.x - self.radius, self.y - self.radius//2, 
                            self.radius * 2, self.radius))
        
        # Tail - smaller
        tail_points = [
            (self.x - self.radius - 8, self.y),
            (self.x - self.radius - 20, self.y - 12),
            (self.x - self.radius - 20, self.y + 12)
        ]
        pygame.draw.polygon(screen, self.color, tail_points)
        
        # Fin - smaller
        fin_points = [
            (self.x + self.radius//2, self.y - self.radius//2),
            (self.x + self.radius, self.y - self.radius),
            (self.x + self.radius//2, self.y)
        ]
        pygame.draw.polygon(screen, (200, 0, 0), fin_points)
        
        # Eye - smaller
        pygame.draw.circle(screen, WHITE, (self.x + self.radius//2, self.y - 3), 4)
        pygame.draw.circle(screen, BLACK, (self.x + self.radius//2, self.y - 3), 2)

class Fish:
    def __init__(self, fish_type):
        self.radius = 10  # Slightly smaller to prevent overcrowding
        self.type = fish_type
        self.color = BLUE if fish_type == 1 else GREEN
        self.secondary_color = LIGHT_BLUE if fish_type == 1 else YELLOW
        self.x = random.randint(self.radius, window_size - self.radius)
        self.y = random.randint(self.radius, window_size - self.radius)
        self.speed = 2.5  # Slightly faster for larger area
        self.max_speed = 4.0
        self.velocity_x = random.uniform(-1, 1)
        self.velocity_y = random.uniform(-1, 1)
        self.normalize_velocity()
        self.personal_space = 25  # Minimum distance from other fish
        
    def normalize_velocity(self):
        # Normalize velocity to maintain constant speed
        magnitude = math.sqrt(self.velocity_x**2 + self.velocity_y**2)
        if magnitude > 0:
            self.velocity_x = (self.velocity_x / magnitude) * self.speed
            self.velocity_y = (self.velocity_y / magnitude) * self.speed
    
    def distance(self, other_x, other_y):
        return math.sqrt((self.x - other_x)**2 + (self.y - other_y)**2)
    
    def avoid_shark(self, shark_x, shark_y):
        distance_to_shark = self.distance(shark_x, shark_y)
        
        if distance_to_shark < 120:  # Detection range
            # Calculate direction away from shark
            away_x = self.x - shark_x
            away_y = self.y - shark_y
            
            # Normalize
            magnitude = math.sqrt(away_x**2 + away_y**2)
            if magnitude > 0:
                away_x /= magnitude
                away_y /= magnitude
            
            # Apply avoidance force based on fish type
            if self.type == 1:
                # Type 1: Simple distance-based avoidance
                avoidance_strength = min(2.5, 100 / (distance_to_shark + 1))
                self.velocity_x += away_x * avoidance_strength
                self.velocity_y += away_y * avoidance_strength
            else:
                # Type 2: Predictive avoidance with some randomness
                avoidance_strength = min(2.0, 80 / (distance_to_shark + 1))
                # Add some perpendicular movement to make it harder to catch
                self.velocity_x += away_x * avoidance_strength + random.uniform(-0.7, 0.7)
                self.velocity_y += away_y * avoidance_strength + random.uniform(-0.7, 0.7)
    
    def stay_with_same_type(self, fishes):
        if len(fishes) <= 1:
            return
            
        avg_x, avg_y = 0, 0
        count = 0
        
        for fish in fishes:
            # Only consider fish of the same type
            if (fish != self and fish.type == self.type and 
                self.distance(fish.x, fish.y) < 120):  # Increased range
                avg_x += fish.x
                avg_y += fish.y
                count += 1
        
        if count > 0:
            avg_x /= count
            avg_y /= count
            
            # Move towards same-type group center
            towards_x = avg_x - self.x
            towards_y = avg_y - self.y
            
            magnitude = math.sqrt(towards_x**2 + towards_y**2)
            if magnitude > 0:
                cohesion_strength = 0.3 if self.type == 1 else 0.25
                self.velocity_x += (towards_x / magnitude) * cohesion_strength
                self.velocity_y += (towards_y / magnitude) * cohesion_strength
    
    def align_with_same_type(self, fishes):
        if len(fishes) <= 1:
            return
            
        avg_vel_x, avg_vel_y = 0, 0
        count = 0
        
        for fish in fishes:
            # Only align with fish of the same type
            if (fish != self and fish.type == self.type and 
                self.distance(fish.x, fish.y) < 100):  # Increased range
                avg_vel_x += fish.velocity_x
                avg_vel_y += fish.velocity_y
                count += 1
        
        if count > 0:
            avg_vel_x /= count
            avg_vel_y /= count
            
            # Align velocity with same-type group
            alignment_strength = 0.08 if self.type == 1 else 0.12
            self.velocity_x += (avg_vel_x - self.velocity_x) * alignment_strength
            self.velocity_y += (avg_vel_y - self.velocity_y) * alignment_strength
    
    def avoid_crowding(self, fishes):
        # STRONGER avoidance of crowding with all fish (both types)
        separation_force_x, separation_force_y = 0, 0
        count = 0
        
        for fish in fishes:
            distance = self.distance(fish.x, fish.y)
            if fish != self and distance < self.personal_space:
                # Strong repulsion when too close
                away_x = self.x - fish.x
                away_y = self.y - fish.y
                
                magnitude = math.sqrt(away_x**2 + away_y**2)
                if magnitude > 0:
                    # Stronger force when closer
                    force_strength = (self.personal_space - distance) / self.personal_space
                    separation_force_x += (away_x / magnitude) * force_strength * 2.0
                    separation_force_y += (away_y / magnitude) * force_strength * 2.0
                    count += 1
        
        if count > 0:
            self.velocity_x += separation_force_x
            self.velocity_y += separation_force_y
    
    def avoid_walls(self):
        margin = 60  # Increased margin for larger window
        turn_strength = 0.6
        
        if self.x < margin:
            self.velocity_x += turn_strength * (margin - self.x) / margin
        elif self.x > window_size - margin:
            self.velocity_x -= turn_strength * (self.x - (window_size - margin)) / margin
            
        if self.y < margin:
            self.velocity_y += turn_strength * (margin - self.y) / margin
        elif self.y > window_size - margin:
            self.velocity_y -= turn_strength * (self.y - (window_size - margin)) / margin
    
    def update(self, shark_x, shark_y, fishes):
        # Apply behaviors in order of priority
        self.avoid_shark(shark_x, shark_y)  # Highest priority
        self.avoid_crowding(fishes)         # Second priority - STRONG separation
        self.stay_with_same_type(fishes)    # Third priority - same type cooperation
        self.align_with_same_type(fishes)   # Fourth priority - same type alignment
        self.avoid_walls()                  # Lowest priority
        
        # Limit speed
        speed = math.sqrt(self.velocity_x**2 + self.velocity_y**2)
        if speed > self.max_speed:
            self.velocity_x = (self.velocity_x / speed) * self.max_speed
            self.velocity_y = (self.velocity_y / speed) * self.max_speed
        
        # Update position
        self.x += self.velocity_x
        self.y += self.velocity_y
        
        # Keep within bounds
        self.x = max(self.radius, min(window_size - self.radius, self.x))
        self.y = max(self.radius, min(window_size - self.radius, self.y))
        
        # Add some random movement (reduced to prevent chaotic behavior)
        self.velocity_x += random.uniform(-0.05, 0.05)
        self.velocity_y += random.uniform(-0.05, 0.05)
        self.normalize_velocity()
    
    def draw(self):
        # Draw fish as a more realistic shape
        angle = math.atan2(self.velocity_y, self.velocity_x)
        
        # Body (ellipse)
        body_length = self.radius * 2
        body_height = self.radius
        pygame.draw.ellipse(screen, self.color, 
                           (self.x - body_length//2, self.y - body_height//2, 
                            body_length, body_height))
        
        # Tail
        tail_length = self.radius
        tail_points = [
            (self.x - body_length//2 - tail_length//2, self.y),
            (self.x - body_length//2 - tail_length, self.y - body_height//2),
            (self.x - body_length//2 - tail_length, self.y + body_height//2)
        ]
        pygame.draw.polygon(screen, self.secondary_color, tail_points)
        
        # Eye
        eye_x = self.x + body_length//4
        eye_y = self.y - body_height//4
        pygame.draw.circle(screen, WHITE, (int(eye_x), int(eye_y)), 3)
        pygame.draw.circle(screen, BLACK, (int(eye_x), int(eye_y)), 1)
        
        # Fin
        fin_points = [
            (self.x, self.y - body_height//2),
            (self.x + body_length//4, self.y - body_height),
            (self.x - body_length//4, self.y - body_height//2)
        ]
        pygame.draw.polygon(screen, self.secondary_color, fin_points)

class InputBox:
    def __init__(self, x, y, w, h, text='40'):  # Default to 40 fish (DOUBLED)
        self.rect = pygame.Rect(x, y, w, h)
        self.color = BLACK
        self.text = text
        self.txt_surface = pygame.font.Font(None, 32).render(text, True, self.color)
        self.active = False
    
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(event.pos)
        if event.type == pygame.KEYDOWN:
            if self.active:
                if event.key == pygame.K_RETURN:
                    self.active = False
                elif event.key == pygame.K_BACKSPACE:
                    self.text = self.text[:-1]
                else:
                    if event.unicode.isdigit():
                        self.text += event.unicode
                self.txt_surface = pygame.font.Font(None, 32).render(self.text, True, self.color)
        return self.text if not self.active else None
    
    def draw(self):
        pygame.draw.rect(screen, WHITE, self.rect, 2)
        screen.blit(self.txt_surface, (self.rect.x + 5, self.rect.y + 5))

def main():
    clock = pygame.time.Clock()
    shark = Shark()
    
    # DOUBLE the initial number of fishes - 40 instead of 20
    num_fishes = 40
    fishes = []
    
    # Create fish groups - first half type 1, second half type 2
    for i in range(num_fishes):
        fish_type = 1 if i < num_fishes // 2 else 2
        fishes.append(Fish(fish_type))
    
    input_box = InputBox(10, 10, 100, 32, '40')
    font = pygame.font.Font(None, 36)
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            new_count = input_box.handle_event(event)
            if new_count and new_count != str(num_fishes):
                try:
                    new_num = int(new_count)
                    if new_num >= 0:
                        num_fishes = new_num
                        # Adjust fish list to new count - maintain type distribution
                        current_count = len(fishes)
                        if new_num > current_count:
                            for i in range(new_num - current_count):
                                # Alternate types for new fish
                                fish_type = 1 if (i + current_count) % 2 == 0 else 2
                                fishes.append(Fish(fish_type))
                        elif new_num < current_count:
                            fishes = fishes[:new_num]
                except ValueError:
                    pass
        
        # Update shark position from mouse
        mouse_pos = pygame.mouse.get_pos()
        shark.update(mouse_pos)
        
        # Update fishes
        for fish in fishes[:]:  # Use slice copy for safe removal during iteration
            fish.update(shark.x, shark.y, fishes)
            
            # Check collision with shark
            if fish.distance(shark.x, shark.y) < shark.radius + fish.radius - 3:  # Slightly more forgiving
                fishes.remove(fish)
        
        # Draw everything
        screen.fill(DARK_BLUE)  # Dark blue background for underwater feel
        
        # Draw fishes first
        for fish in fishes:
            fish.draw()
        
        # Draw shark on top
        shark.draw()
        
        # Draw UI
        input_box.draw()
        count_text = font.render(f"Fish: {len(fishes)}", True, WHITE)
        screen.blit(count_text, (window_size - 150, 10))
        
        # Draw legend
        type1_text = font.render("Type 1 Fish (Blue) - Cohesive", True, LIGHT_BLUE)
        type2_text = font.render("Type 2 Fish (Green) - Aligned", True, YELLOW)
        screen.blit(type1_text, (10, window_size - 60))
        screen.blit(type2_text, (10, window_size - 30))
        
        pygame.display.flip()
        clock.tick(60)
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()