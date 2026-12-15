# Related knowledge
## python project management: virtual environments and dependency management
1. Modern project management
```py
# Initialize a Python project, generating pyproject.toml
uv init

# Add dependencies manually
# Installs dependencies and updates pyproject.toml and uv.lock.
uv add flask pandas

# Alternatively, import existing dependencies
uv add -r requirements.txt

# After moving to another computer
uv sync

# Run the application
uv run app.py
```

- uv.lock records exact transitive dependencies. For example, pyproject.toml lists flask, while uv.lock pins the resolved versions of both flask and its dependency jinja2. 
---
2. How to transit from the old requirements.txt to this modern method
```py
uv init --bare
uv add -r requirements.txt
rm -rf .venv
uv sync
uv run app.py
rm requirements.txt
```
---
