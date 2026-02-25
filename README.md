# my_py_project

A Python project managed with [pipenv](https://pipenv.pypa.io/).

## Setup

```bash
pipenv install --dev
pipenv shell
```

## Run

```bash
pipenv run python -m my_py_project.main
```

## Test

```bash
pipenv run pytest
```

## Example executions

### 25 top posts of the week
```bash
pipenv run python -m my_py_project.main worldnews -n 25 -t week -s posts.json
```
### 10 Python posts of the week
```bash
pipenv run python -m my_py_project.main Python
```
