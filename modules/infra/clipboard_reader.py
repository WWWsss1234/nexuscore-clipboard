from pathlib import Path
from PIL import ImageGrab

from core.models import ImageData
from core.result import Result

class ClipboardImageReader:
    def __init__(self, out_dir: str = "out") -> None:
        self._out_dir = Path(out_dir)
        self._out_dir.mkdir(parents=True, exist_ok=True)

    def has_image(self) -> bool:
        img = ImageGrab.grabclipboard()
        return img is not None and not isinstance(img, list)

    def read_image(self) -> Result[ImageData]:
        img = ImageGrab.grabclipboard()
        if img is None:
            return Result.fail("В буфере обмена нет изображения")
        if isinstance(img, list):
            return Result.fail("В буфере список файлов, а не изображение")

        path = self._out_dir / "clipboard.png"
        img.save(path)
        return Result.ok(ImageData(width=img.width, height=img.height, path=str(path)))