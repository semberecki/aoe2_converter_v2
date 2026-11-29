"""Shared by the tests."""
import numpy as np


def is_colour(picture, colour):
    """(h, w) bool: where a picture has exactly this colour."""
    return (picture == colour).all(axis=2)


def grown(pixels, by):
    """A bool picture with every set pixel spread ``by`` pixels in all directions."""
    height, width = pixels.shape
    padded = np.pad(pixels, by)
    out = np.zeros_like(pixels)
    for down in range(2 * by + 1):
        for right in range(2 * by + 1):
            out |= padded[down:down + height, right:right + width]
    return out
