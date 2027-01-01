import os
from conftest import _rpy_ns


def test_save_folder_wins_over_mod_folder(tmp_path, monkeypatch):
    config = _rpy_ns["renpy"].config
    save, game = tmp_path / "save", tmp_path / "game"
    save.mkdir()
    monkeypatch.setattr(config, "savedir", str(save), raising=False)
    monkeypatch.setattr(config, "gamedir", str(game), raising=False)
    path = _rpy_ns["_tl_chapters_path"]

    assert path() == os.path.join(str(game), "renpy-chronology-mod/chapters.json")
    (save / "chapters.json").write_text("{}")
    assert path() == str(save / "chapters.json")
