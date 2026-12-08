from recallwatch.settings import Settings


def test_recallwatch_smoke():
    settings = Settings()

    assert settings.app_name == "RecallWatch"