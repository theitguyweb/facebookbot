# Installation

## Create and activate venv

Windows PowerShell:

```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

## Install dependencies

```
pip install -r facebookbot/facebookbot/requirements.txt
```

## Initialize database

```
python -m facebookbot.facebookbot.init_db
```

## Run development server

```
uvicorn facebookbot.facebookbot.main:app --reload
```