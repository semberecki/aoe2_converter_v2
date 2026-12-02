"""Pixel artwork for the cart monk, drawn at the sprite's native x2 scale."""
import math

import numpy as np
from PIL import Image, ImageDraw


def shrine():
    """A gabled travelling reliquary, seen from above like the monk's cart."""
    art = Image.new("RGBA", (89, 89))
    d = ImageDraw.Draw(art)
    dark, bronze, gold, light = "#4c2b21", "#aa682e", "#e7ad4f", "#fff1ac"
    # Oak case, projecting plinth and the row of ivory arches on the long face.
    d.polygon([(7, 45), (54, 57), (54, 79), (7, 66)], fill=dark)
    d.polygon([(54, 57), (80, 41), (80, 64), (54, 79)], fill="#684222")
    for x, y in [(13, 49), (26, 53), (39, 56)]:
        d.polygon([(x, y+13), (x, y+4), (x+4, y), (x+9, y+6), (x+9, y+16)], fill=gold)
        d.polygon([(x+2, y+12), (x+2, y+5), (x+4, y+3), (x+7, y+7),
                   (x+7, y+14)], fill="#ecd7a0")
    d.polygon([(59, 57), (74, 48), (74, 61), (59, 70)], fill=bronze)
    d.polygon([(62, 57), (71, 52), (71, 60), (62, 65)], fill="#173e43")
    for x, y in [(8, 46), (51, 57), (77, 42)]:
        d.line([(x, y), (x, y+18)], gold, 3)
    d.polygon([(5, 65), (54, 78), (82, 61), (82, 66), (54, 83), (5, 70)], fill=dark)
    d.line([(5, 65), (54, 78), (81, 62)], gold, 3)
    d.line([(7, 65), (51, 77)], light, 1)
    # Steep enamel roof with gilt ribs and a shaded triangular gable.
    d.polygon([(4, 45), (25, 16), (74, 29), (54, 59)], fill=dark)
    d.polygon([(8, 43), (26, 19), (70, 30), (52, 55)], fill="#377371")
    d.polygon([(9, 43), (18, 31), (62, 43), (53, 55)], fill="#225053")
    for x in (0, 15, 31, 46):
        d.line([(7+x, 45+round(x*.27)), (26+x, 18+round(x*.27))], bronze, 4)
        d.line([(7+x, 44+round(x*.27)), (26+x, 18+round(x*.27))], light, 1)
    d.polygon([(54, 57), (74, 28), (83, 40)], fill=gold)
    d.polygon([(60, 50), (74, 33), (78, 40)], fill=dark)
    d.line([(4, 45), (54, 58), (83, 41)], gold, 3)
    d.line([(5, 44), (53, 57)], light, 1)
    d.line([(23, 16), (74, 29)], bronze, 5)
    d.line([(23, 15), (74, 28)], light, 2)
    for x, y in [(25, 15), (73, 28)]:
        d.polygon([(x, y-8), (x+3, y-3), (x, y+1), (x-3, y-3)], fill=gold)
        d.point((x-1, y-4), fill=light)
    # A little variation across the enamel panels and a warm reflection off the ridge.
    rgba = np.array(art)
    y, x = np.indices(rgba.shape[:2])
    rgb = rgba[..., :3].astype(float)
    enamel = (rgb[..., 1] > rgb[..., 0]) & (rgba[..., 3] > 0)
    reflected = 0.21 * np.exp(-((y - 0.26*x - 16) / 6)**2)
    brushed = 1 + 0.045*np.cos((x + 0.70*y)*1.3) + 0.025*np.sin(1.7*y)
    rgb[enamel] = (rgb * brushed[..., None] + reflected[..., None] * [95, 140, 123])[enamel]
    rgba[..., :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    return Image.fromarray(rgba)


def rose():
    """A garnet rose cut into facets, set inside eight chased gold rays."""
    art = Image.new("RGBA", (89, 89))
    d = ImageDraw.Draw(art)
    def point(angle, radius):
        a = math.radians(angle)
        return (round(44 + radius*math.cos(a)), round(44 + radius*math.sin(a)))

    for i in range(8):
        angle = -90 + i*45
        tip = point(angle, 39 if i % 2 == 0 else 32)
        left, right = point(angle-15, 19), point(angle+15, 19)
        ridge = point(angle, 23)
        d.polygon([left, tip, right, (44, 44)], fill="#794521")
        d.polygon([left, tip, ridge], fill="#ffdf8a")
        d.polygon([ridge, tip, right], fill="#cb8538")
        d.line([left, tip], "#fff0bc", 1)
    for radius, colour in [(23, "#613c2c"), (21, "#e7b45e"), (18, "#765032"),
                           (16, "#ffdf8d"), (14, "#703735")]:
        d.ellipse((44-radius, 44-radius, 44+radius, 44+radius), fill=colour)
    for i in range(8):
        x, y = point(22.5 + 45*i, 20)
        d.ellipse((x-1, y-1, x+1, y+1), fill="#fff1ba")
    facets = ["#ffb49a", "#e86b60", "#b54344", "#792b3b",
              "#57263a", "#833542", "#cd5356", "#f88b78"]
    outer = [point(-112.5 + i*45, 13) for i in range(8)]
    inner = [point(-112.5 + i*45, 7) for i in range(8)]
    for i, colour in enumerate(facets):
        j = (i+1) % 8
        d.polygon([outer[i], outer[j], inner[j], inner[i]], fill=colour)
    d.polygon(inner, fill="#bc4049")
    d.line([outer[7], outer[0], outer[1]], "#ffe0bb", 1)
    # Keep the facet boundaries. Light enters at upper left and catches the far edge.
    rgba = np.array(art)
    y, x = np.indices(rgba.shape[:2])
    distance = np.hypot(x-44, y-44)
    rgb = rgba[..., :3].astype(float)
    jewel = distance < 13
    red_flash = np.exp(-((x-47)/5)**2 - ((y-49)/3.3)**2)
    specular = np.exp(-((x-39)/2.8)**2 - ((y-37)/1.8)**2)
    rgb[jewel] += (red_flash[..., None] * [85, 15, 5]
                   + specular[..., None] * [160, 180, 160])[jewel]
    ring = (distance >= 15) & (distance < 23)
    polish = 0.80 + 0.26*np.cos(2*np.arctan2(y-44, x-44) - math.pi/2)
    rgb[ring] *= polish[ring, None]
    rgba[..., :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    return Image.fromarray(rgba)
