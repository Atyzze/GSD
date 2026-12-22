from __future__ import annotations

import os
from pathlib import Path

import numpy as np
import pytest

from graph_scale_dynamics.operations import film_thumbnails as T
from graph_scale_dynamics.operations import films
from graph_scale_dynamics.research import film as F
from tools import film_covers

SHADES = (20, 90, 160, 230)
NAME = "knot_d2.014_334e~03cad673~cdca_N1024_random_seed15.mp4"


@pytest.fixture(autouse=True)
def store(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path / "cache"))
    (tmp_path / "cache" / "thumbnails").mkdir(parents=True)
    return tmp_path / "cache" / "thumbnails"


def _film(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    F.encode((np.full((F.HEIGHT, F.WIDTH, 3), shade, dtype=np.uint8) for shade in SHADES for _ in range(20)), path)
    return path


def _thumbnail(film: Path, size: str) -> np.ndarray:
    from matplotlib.image import imread
    return imread(T.thumbnail_of(T.addresses(film)[0], size))[:, :, :3] * 255


@pytest.mark.parametrize("path, address", [
    ("/data/GSD/195/main/video/" + NAME, "file:///data/GSD/195/main/video/" + NAME),
    ("/a/x y#z?.mp4", "file:///a/x%20y%23z%3F.mp4"),
    ("/a/(b)[c]'d'&e,f;g=h!@$*+:.mp4", "file:///a/(b)%5Bc%5D'd'&e,f;g=h!@$*+:.mp4"),
    ("/a/%é日.mp4", "file:///a/%25%C3%A9%E6%97%A5.mp4")])
def test_a_film_s_address_is_written_as_the_file_manager_writes_it(path, address):
    assert T.addresses(Path(path))[0] == address


def test_every_size_of_the_store_holds_the_last_frame_named_for_the_film_as_it_stands(tmp_path, store):
    film = _film(tmp_path / "video" / NAME)
    before, was = F.pictures_hash(film), film.stat()
    assert not T.is_shown(film) and T.kept_before(film) == "none kept"
    assert T.shown(film) and T.is_shown(film)
    now = film.stat()
    assert now.st_mtime_ns == was.st_mtime_ns + T.SECOND and now.st_size == was.st_size and F.pictures_hash(film) == before, (
        "its time moves by a second, so an open window reads its thumbnail again; the film does not change")
    for size, side in T.SIZES.items():
        picture = _thumbnail(film, size)
        assert max(picture.shape[:2]) == side and abs(picture.mean() - SHADES[-1]) < 4, size
        said = T.said_in(T.thumbnail_of(T.addresses(film)[0], size))
        assert said == {"Thumb::URI": T.addresses(film)[0], "Thumb::MTime": str(int(now.st_mtime)), "Thumb::Size": str(now.st_size),
                        "Thumb::Mimetype": "video/mp4", "Software": T.MADE_BY}
        assert T.thumbnail_of(T.addresses(film)[0], size).stat().st_mode & 0o777 == 0o600
    assert not T.shown(film) and film.stat().st_mtime_ns == now.st_mtime_ns, "asked again it changes nothing"
    assert sorted(path.name for path in store.iterdir()) == sorted(T.SIZES) and all(len(list((store / size).iterdir())) == 1 for size in T.SIZES)


def test_a_film_renamed_or_changed_gets_its_thumbnail_again(tmp_path):
    film = _film(tmp_path / "video" / NAME)
    T.shown(film)
    renamed = film.rename(film.with_name("ring_" + NAME))
    assert not T.is_shown(renamed) and T.shown(renamed) and T.is_shown(renamed)
    os.utime(renamed, (1_700_000_000, 1_700_000_000))
    assert T.kept_before(renamed) == f"{T.MADE_BY}, out of date" and T.shown(renamed) and T.is_shown(renamed)


def test_the_tool_gives_a_film_that_has_its_cover_its_thumbnail_too(tmp_path, capsys):
    film = _film(tmp_path / "video" / NAME)
    F.cover(film)
    assert film_covers.main([str(film.parent)]) == 0
    said = capsys.readouterr().out
    assert "had a cover; its last frame is now its thumbnail too" in said and "1 thumbnail kept in" in said and "there before: 1 none kept" in said
    assert T.is_shown(film) and [path.name for path in film.parent.iterdir()] == [NAME]
    assert film_covers.main([str(film.parent)]) == 0 and "had a cover, left as it is" in capsys.readouterr().out


def test_the_fleet_s_film_is_never_seen_before_its_thumbnail_is_there(tmp_path, monkeypatch):
    source, seen, keep = _film(tmp_path / "blob.mp4"), [], T.keep
    monkeypatch.setattr(T, "keep", lambda film, read, changed: (seen.append(Path(film).exists()), keep(film, read, changed)))
    assert films.kept_in(tmp_path / "video", NAME, source) == {}
    film = tmp_path / "video" / NAME
    assert seen == [False] and T.is_shown(film) and film.read_bytes() == source.read_bytes()


def test_a_thumbnail_that_cannot_be_made_costs_no_film_and_is_said(tmp_path):
    source = tmp_path / "blob"
    source.write_bytes(b"no film")
    noted = films.kept_in(tmp_path / "video", NAME, source)
    assert noted["thumbnail_error"].startswith("ValueError: ffmpeg") and (tmp_path / "video" / NAME).read_bytes() == b"no film"
    assert [path.name for path in (tmp_path / "video").iterdir()] == [NAME]


def test_a_host_with_no_desktop_s_store_is_given_none(tmp_path, store):
    source = _film(tmp_path / "blob.mp4")
    store.rmdir()
    assert films.kept_in(tmp_path / "video", NAME, source) == {} and films.pictured(tmp_path / "video" / NAME) == {}
    assert not store.exists() and (tmp_path / "video" / NAME).is_file()
