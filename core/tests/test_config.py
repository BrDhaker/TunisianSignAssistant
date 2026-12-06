from tsl_core import config


def test_project_root_holds_project_instructions():
    assert (config.PROJECT_ROOT / "CLAUDE.md").is_file()


def test_data_paths_live_under_data_dir():
    for path in (config.RAW_DIR, config.KEYPOINTS_DIR, config.LEXICON_MEDIA_DIR, config.REPORTS_DIR, config.MODELS_DIR):
        assert path.parent == config.DATA_DIR
