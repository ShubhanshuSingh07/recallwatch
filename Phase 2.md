

Create  init.py files inside the recallwatch and subsequent directories to make sure those directories are treated as packages


pyproject.toml -> project's instructions sheet for python tooling

tells the python version, where the source code lives and the dependencies

for our case the dependencies are: 

httpx
pydantic
pandas
pyarrow
pypdf
fastapi
pytest
pydantic-settings

basic pyproject.toml:
[build-system]
requires = ["setuptools>=61"]  //use setuptools to build/install project
build-backend = "setuptools.build_meta"

[project]
name = "recallwatch" -> project name
version = "0.1.0" -> current version
requires-python = ">=3.10" -> requried python version
dependencies = [] -> list of project dependencies -> important so that other developers can install dependencies from the environment itself

[tool.setuptools.packages.find]
where = ["src"] -> tells that my setup tools are at src

[tool.pytest.ini_options]
pythonpath = ["src"] -> tells pytest where to look for the source code


enter the venv -> .\.venv\Scripts\Activate.ps1
after adding the dependencies, we need to run **python -m pip install -e .** in the virtual environment


Environment variables:

we need to define API settings, database locations, data directories, LLM API keys -> should not be directly added to the python code.

we need .env file -> never commit to git 
.env.example wil be used instead


Environment variables are fundamentally strings -> but in python we would want to know what each setting is supposed to be


we can use pydantic to validate

we create setting.py in src/recallwatch


from pydantic_settings import BaseSettings, SettingsConfigDict

  
  

class Settings(BaseSettings): -> base class that helps to read config from environment variables

    app_name: str = "RecallWatch" -> name, type and default value

    data_dir: str = "data"

    database_path: str = "data/recallwatch.db"

  

    model_config = SettingsConfigDict(

        env_file = ".env",

        env_file_encoding = "utf-8"

    )-> asks the models to look at .env file for configuration


testing: 

tests/test_settings.py:

from recallwatch.settings import Settings


def test_settings_defaults():
    settings = Settings()

    assert settings.app_name == "RecallWatch"
    assert settings.data_dir == "data"
    assert settings.database_path == "data/recallwatch.db"
checks if we have expected values or not


Final Smoke Test: 
Does the basic system start and perform one simple operation:

just verify that python can import our recallwatch package, load our settings create a basic Settings object sucessfully

from recallwatch.settings import Settings


def test_recallwatch_smoke():
    settings = Settings()

    assert settings.app_name == "RecallWatch"