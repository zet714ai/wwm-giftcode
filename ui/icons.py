from PIL import Image, ImageDraw, ImageTk


def create_ui_icon(name, color, master, size=18):
    canvas_size = 64
    image = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    width = 5

    if name == "globe":
        draw.ellipse((7, 7, 57, 57), outline=color, width=width)
        draw.ellipse((21, 7, 43, 57), outline=color, width=width)
        draw.line((9, 32, 55, 32), fill=color, width=width)
    elif name == "file":
        draw.rounded_rectangle((13, 6, 51, 58), radius=5, outline=color, width=width)
        draw.line((21, 20, 42, 20), fill=color, width=width)
        draw.line((21, 29, 42, 29), fill=color, width=width)
        draw.line((21, 38, 34, 38), fill=color, width=width)
        draw.line((40, 43, 40, 54), fill=color, width=width)
        draw.line((34, 49, 40, 55, 46, 49), fill=color, width=width)
    elif name == "link":
        draw.rounded_rectangle((5, 18, 36, 46), radius=13, outline=color, width=width)
        draw.rounded_rectangle((28, 18, 59, 46), radius=13, outline=color, width=width)
        draw.line((22, 32, 42, 32), fill=color, width=width)
    elif name == "grid":
        for left, top in ((8, 8), (36, 8), (8, 36), (36, 36)):
            draw.rounded_rectangle(
                (left, top, left + 20, top + 20),
                radius=3,
                outline=color,
                width=width,
            )
    elif name == "import":
        draw.line((32, 7, 32, 39), fill=color, width=width)
        draw.line((20, 28, 32, 40, 44, 28), fill=color, width=width)
        draw.line((10, 43, 10, 56, 54, 56, 54, 43), fill=color, width=width)
    elif name == "play":
        draw.polygon(((19, 9), (55, 32), (19, 55)), fill=color)
    elif name == "sliders":
        draw.line((9, 17, 55, 17), fill=color, width=width)
        draw.line((9, 32, 55, 32), fill=color, width=width)
        draw.line((9, 47, 55, 47), fill=color, width=width)
        for center in ((24, 17), (42, 32), (19, 47)):
            x, y = center
            draw.ellipse((x - 6, y - 6, x + 6, y + 6), fill=color)

    image = image.resize((size, size), Image.Resampling.LANCZOS)
    return ImageTk.PhotoImage(image, master=master)
