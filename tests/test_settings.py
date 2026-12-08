from recallwatch.settings import Settings

def test_settings_defaults():
    settings = Settings()

    assert settings.app_name == "RecallWatch"
    assert settings.data_dir == "data"
    assert settings.database_path == "data/recallwatch.db"