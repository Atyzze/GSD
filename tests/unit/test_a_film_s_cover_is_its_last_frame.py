from __future__ import annotations

import numpy as np
import pytest

from graph_scale_dynamics.research import film as F
from tools import film_covers

SHADES = (20, 90, 160, 230)


@pytest.fixture(autouse=True)
def _a_store_of_its_own(tmp_path_factory, monkeypatch):
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path_factory.mktemp("cache")))


def _film(path):
    F.encode((np.full((F.HEIGHT, F.WIDTH, 3), shade, dtype=np.uint8) for shade in SHADES for _ in range(20)), path)
    return path


def _picture(path, stream: str, tmp_path) -> np.ndarray:
    from matplotlib.image import imread
    F._ffmpeg("-i", path, "-map", stream, "-frames:v", 1, tmp_path / "seen.png")
    return imread(tmp_path / "seen.png")[:, :, :3] * 255


def test_the_cover_is_the_last_frame_and_no_picture_of_the_film_changes(tmp_path):
    film = _film(tmp_path / "a~b.mp4")
    before = F.pictures_hash(film)
    assert not F.has_cover(film)
    F.cover(film)
    assert F.has_cover(film) and F.pictures_hash(film) == before
    assert abs(_picture(film, "0:v:1", tmp_path).mean() - SHADES[-1]) < 4 and abs(_picture(film, "0:v:0", tmp_path).mean() - SHADES[0]) < 4
    F.cover(film)
    assert F.pictures_hash(film) == before, "a cover made again replaces the first"
    assert sorted(path.name for path in tmp_path.iterdir()) == ["a~b.mp4", "seen.png"], "nothing is left beside it"


def _boxes(path) -> list[str]:
    read, at, found = path.read_bytes(), 0, []
    while at < len(read):
        size = int.from_bytes(read[at:at + 4], "big")
        size = int.from_bytes(read[at + 8:at + 16], "big") if size == 1 else size or len(read) - at
        found.append(read[at + 4:at + 8].decode("latin-1"))
        at += size
    return found


def test_a_film_s_index_stands_before_its_pictures_so_it_begins_before_its_end_has_come(tmp_path, monkeypatch):
    monkeypatch.delenv("IMAGEIO_FFMPEG_EXE", raising=False)
    film = _film(tmp_path / "a.mp4")
    assert (made := _boxes(film)).index("mdat") < made.index("moov"), "as the package's own ffmpeg writes it"
    F.cover(film)
    boxes = _boxes(film)
    assert boxes.index("moov") < boxes.index("mdat"), boxes


def test_the_films_of_a_folder_get_their_covers_once_and_keep_their_order(tmp_path, capsys):
    films = [_film(tmp_path / name) for name in ("knot_d2.013_x.mp4", "y.mp4")]
    times = [film.stat().st_mtime for film in films]
    (tmp_path / "broken.mp4").write_bytes(b"no film")
    assert film_covers.main([str(tmp_path)]) == 1, "one of the three is no film"
    said = capsys.readouterr()
    assert said.out.count("its last frame is its cover") == 2 and "broken.mp4: left as it was" in said.err
    assert (tmp_path / "broken.mp4").read_bytes() == b"no film"
    assert [film.stat().st_mtime for film in films] == [pytest.approx(was + 1) for was in times], (
        "a second later: a file manager makes its thumbnail again and the films keep their order")
    (tmp_path / "broken.mp4").unlink()
    assert film_covers.main([str(tmp_path)]) == 0 and capsys.readouterr().out.count("had a cover, left as it is") == 2


def test_a_film_whose_pictures_would_change_is_left_as_it_was(tmp_path, monkeypatch):
    film = _film(tmp_path / "a.mp4")
    held, hashes = film.read_bytes(), iter(("one", "another"))
    monkeypatch.setattr(F, "pictures_hash", lambda _path: next(hashes))
    with pytest.raises(ValueError, match="left as it was"):
        F.cover(film)
    assert film.read_bytes() == held
