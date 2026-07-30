from PIL import Image

from tools.align_assets import center_on_canvas


def test_centers_visible_pixels() -> None:
    image = Image.new("RGBA", (10, 10), (0, 0, 0, 0))
    image.putpixel((0, 0), (255, 0, 0, 255))
    result = center_on_canvas(image, (5, 5))
    assert result.size == (5, 5)
    assert result.getpixel((2, 2)) == (255, 0, 0, 255)


def test_empty_image_stays_transparent() -> None:
    result = center_on_canvas(Image.new("RGBA", (4, 4)), (8, 8))
    assert result.getbbox() is None
