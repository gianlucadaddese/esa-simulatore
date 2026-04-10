import pygame
from pygame.locals import *

def main():

    # Initialize system
    pygame.init()
    window_width = 800
    window_height = 600
    window = pygame.display.set_mode((window_width, window_height))
    pygame.display.set_caption("2D CAD Program")

    # Initialize the font

    running = True
    drawing = False
    polygon_points = []

    while running:
        for event in pygame.event.get():
            if event.type == QUIT:
                running = False

            elif event.type == MOUSEBUTTONDOWN:
                if event.button == 1:  # Left mouse button
                    drawing = True
                    polygon_points.append(event.pos)

            elif event.type == MOUSEBUTTONUP:
                if event.button == 1:  # Left mouse button
                    drawing = False

            elif event.type == MOUSEMOTION:
                if drawing:# Add code to update the polygon points while dragging the mouse
                    pass

        # Clear the screen
        window.fill((255, 255, 255))

        # Draw the polygon
        if len(polygon_points) >= 2:
            pygame.draw.lines(window, (255, 0, 0), False, polygon_points)

        # Draw metric quotes
        for i in range(len(polygon_points) - 1):
            # Draw length quote
            point1 = polygon_points[i]
            point2 = polygon_points[i + 1]
            length = ((point2[0] - point1[0]) ** 2 + (point2[1] - point1[1]) ** 2) ** 0.5
            length_text = font.render(f"{length:.2f}", True, (0, 0, 0))
            length_text_rect = length_text.get_rect(
                center=((point1[0] + point2[0]) // 2, (point1[1] + point2[1]) // 2))
            window.blit(length_text, length_text_rect)

            """# Draw angle quote (if there are at least three points)
            if len(polygon_points) >= 3 and i < len(polygon_points) - 2:
                point3 = polygon_points[i + 2]
                angle = calculate_angle(point1, point2, point3)
                angle_text = font.render(f"{angle:.2f}°", True, (0, 0, 0))
                angle_text_rect = angle_text.get_rect(center=point2)
                window.blit(angle_text, angle_text_rect)"""

        # Update the display
        pygame.display.flip()

    pygame.quit()

if __name__ == '__main__':
    main()
