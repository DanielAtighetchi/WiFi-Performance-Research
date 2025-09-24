import colorsys

def hex_to_rgb(hex_color: str):
    """Convert hex color to RGB tuple (0-1 range)."""
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16)/255.0 for i in (0, 2, 4))

def rgb_to_hex(rgb: tuple):
    """Convert RGB tuple (0-1 range) to hex color."""
    return "#{:02x}{:02x}{:02x}".format(
        int(rgb[0] * 255),
        int(rgb[1] * 255),
        int(rgb[2] * 255)
    )

def change_saturation(hex_color: str, factor: float):
    """
    Change saturation by multiplying it with `factor`.
    - factor = 1.0 → no change
    - factor < 1.0 → less saturated (closer to gray)
    - factor > 1.0 → more saturated (up to max 1.0)
    """
    r, g, b = hex_to_rgb(hex_color)
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    s = max(0, min(1, s * factor))  # clamp to [0,1]
    r, g, b = colorsys.hls_to_rgb(h, l, s)
    return rgb_to_hex((r, g, b))

def change_lightness(hex_color: str, factor: float):
    """
    Adjust lightness of a hex color.
    - factor < 1 → darker
    - factor = 1 → unchanged
    - factor > 1 → lighter
    """
    r, g, b = hex_to_rgb(hex_color)
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    l = max(0, min(1, l * factor))  # clamp between 0–1
    r, g, b = colorsys.hls_to_rgb(h, l, s)
    return rgb_to_hex((r, g, b))