"""
art_generator.py - Procedural High-Resolution Graphic Generator for The Accurate Pizza.
Uses Pillow to create custom imagery (Pizza art, Mathematical Pi Emblem, Formula Badges).
"""

import math
import os
from PIL import Image, ImageDraw, ImageFont


class ArtGenerator:
    """Generates high-DPI raster graphics dynamically for UI components."""

    @staticmethod
    def generate_pizza_image(filepath: str, size: int = 360) -> str:
        """Draws a mouthwatering, detailed 'Accurate Pizza' with Pi toppings."""
        img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        cx, cy = size // 2, size // 2
        r_crust = size // 2 - 12
        r_sauce = r_crust - 18
        r_cheese = r_sauce - 8

        # 1. Golden Crust (with outer bake shadow)
        draw.ellipse((cx - r_crust, cy - r_crust, cx + r_crust, cy + r_crust), fill=(217, 131, 36, 255), outline=(150, 75, 15, 255), width=4)
        # Crust texture bumps / sesame spots
        for angle in range(0, 360, 15):
            rad = math.radians(angle)
            spot_r = r_crust - 8
            sx = cx + spot_r * math.cos(rad)
            sy = cy + spot_r * math.sin(rad)
            draw.circle((sx, sy), 4, fill=(180, 95, 20, 220))

        # 2. Rich Tomato Sauce
        draw.ellipse((cx - r_sauce, cy - r_sauce, cx + r_sauce, cy + r_sauce), fill=(195, 35, 25, 255))

        # 3. Melted Mozzarella Cheese Layer
        draw.ellipse((cx - r_cheese, cy - r_cheese, cx + r_cheese, cy + r_cheese), fill=(255, 215, 65, 255))
        # Cheese toast patches
        for dx, dy, pr in [(-50, -40, 18), (60, 20, 22), (20, -70, 16), (-40, 55, 20), (35, 60, 18)]:
            draw.ellipse((cx + dx - pr, cy + dy - pr, cx + dx + pr, cy + dy + pr), fill=(245, 185, 45, 220))

        # 4. Slices: Cut lines radiating outward (8 slices = pi/4 radians per slice)
        for i in range(4):
            angle = i * (math.pi / 4)
            x1 = cx + (r_crust - 2) * math.cos(angle)
            y1 = cy + (r_crust - 2) * math.sin(angle)
            x2 = cx - (r_crust - 2) * math.cos(angle)
            y2 = cy - (r_crust - 2) * math.sin(angle)
            draw.line((x1, y1, x2, y2), fill=(140, 60, 15, 200), width=2)

        # 5. Savory Pepperoni Slices (with dark borders and herb flecks)
        pep_coords = [
            (cx - 75, cy - 25), (cx - 20, cy - 80), (cx + 65, cy - 60),
            (cx + 80, cy + 15), (cx + 35, cy + 80), (cx - 45, cy + 70),
            (cx - 90, cy + 30), (cx + 10, cy - 10), (cx - 15, cy + 35)
        ]
        pep_r = 20
        for px, py in pep_coords:
            draw.ellipse((px - pep_r, py - pep_r, px + pep_r, py + pep_r), fill=(185, 30, 25, 255), outline=(130, 20, 15, 255), width=2)
            # Specular fat glint
            draw.ellipse((px - pep_r + 4, py - pep_r + 4, px - pep_r + 10, py - pep_r + 10), fill=(230, 90, 80, 240))
            # Pepper flecks
            draw.point((px + 5, py - 3), fill=(60, 10, 10, 255))
            draw.point((px - 2, py + 7), fill=(60, 10, 10, 255))

        # 6. Fresh Green Basil Leaves
        basil_coords = [(cx - 40, cy - 65), (cx + 50, cy - 20), (cx - 25, cy + 50), (cx + 50, cy + 45)]
        for bx, by in basil_coords:
            draw.ellipse((bx - 12, by - 6, bx + 12, by + 6), fill=(34, 150, 60, 240))
            draw.line((bx - 10, by, bx + 10, by), fill=(20, 100, 35, 255), width=1)

        # 7. Centerpiece Golden Pi Symbol Emblem
        emblem_r = 38
        draw.ellipse((cx - emblem_r, cy - emblem_r, cx + emblem_r, cy + emblem_r), fill=(15, 23, 42, 230), outline=(245, 158, 11, 255), width=3)

        # Draw Pi character in center
        # Top bar
        draw.line((cx - 22, cy - 12, cx + 22, cy - 12), fill=(245, 158, 11, 255), width=5)
        # Left leg (with curl)
        draw.line((cx - 12, cy - 12, cx - 12, cy + 16), fill=(245, 158, 11, 255), width=5)
        # Right leg (with curved foot)
        draw.line((cx + 12, cy - 12, cx + 12, cy + 12), fill=(245, 158, 11, 255), width=5)
        draw.arc((cx + 10, cy + 6, cx + 22, cy + 18), start=0, end=140, fill=(245, 158, 11, 255), width=5)

        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        img.save(filepath, "PNG")
        return filepath

    @staticmethod
    def generate_pi_emblem(filepath: str, size: int = 240) -> str:
        """Creates illuminated mathematical Pi badge."""
        img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        cx, cy = size // 2, size // 2
        r = size // 2 - 8

        # Radial glowing disc
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(15, 23, 42, 255), outline=(6, 182, 212, 255), width=4)
        draw.ellipse((cx - r + 8, cy - r + 8, cx + r - 8, cy + r - 8), outline=(245, 158, 11, 160), width=2)

        # Draw decorative Pi digits in outer ring
        digits_ring = "3.14159265358979323846264338327950288419716939937510"
        n = len(digits_ring)
        ring_r = r - 18
        for i, ch in enumerate(digits_ring):
            angle = i * (2 * math.pi / n) - math.pi / 2
            dx = cx + ring_r * math.cos(angle)
            dy = cy + ring_r * math.sin(angle)
            draw.text((dx - 3, dy - 6), ch, fill=(148, 163, 184, 200))

        # Central Golden Pi
        scale = size / 240.0
        top_y = cy - int(32 * scale)
        bot_y = cy + int(32 * scale)
        left_x = cx - int(28 * scale)
        right_x = cx + int(28 * scale)
        w = int(10 * scale)

        # Crossbar
        draw.line((cx - int(48 * scale), top_y, cx + int(48 * scale), top_y), fill=(245, 158, 11, 255), width=w)
        # Left leg
        draw.line((left_x, top_y, left_x, bot_y), fill=(245, 158, 11, 255), width=w)
        # Right leg with hook
        draw.line((right_x, top_y, right_x, bot_y - int(10 * scale)), fill=(245, 158, 11, 255), width=w)
        draw.arc((right_x - 4, bot_y - 20, right_x + 24, bot_y + 4), start=0, end=140, fill=(245, 158, 11, 255), width=w)

        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        img.save(filepath, "PNG")
        return filepath
