from PIL import Image

from tools.upscale import upscale_image


def test_upscale_preserves_alpha() -> None:
    image = Image.new("RGBA", (2, 3), (10, 20, 30, 0))
    result = upscale_image(image, 2)
    assert result.mode == "RGBA"
    assert result.size == (4, 6)
    assert result.getpixel((0, 0))[3] == 0


def test_upscale_rejects_invalid_scale() -> None:
    image = Image.new("RGBA", (1, 1))
    try:
        upscale_image(image, 0)
    except ValueError:
        pass
    else:
        raise AssertionError("Expected ValueError")
