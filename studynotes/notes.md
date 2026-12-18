# Related knowledge
## 1 python project management: virtual environments and dependency management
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
## 2 Git Initialization and Github Integration
1. terminal command
```bash
# type "history | grep git" to show the following commands

git init
git add .
git commit -m "Initialize project structure"
git branch -M main

# type "github new repository" in Google
# creage a new repository, whose default name is origin, and its branch is main

git remote add origin https://github.com/huangyichao1208/financial_app_version1.git
git push -u origin main
```
---

## 3 pathlib — Path Class

```python
from pathlib import Path

path = Path("data/gapstocks/gapstock_20260630.json")
```

| Property / Method | Type | Description |
|---|---|---|
| `path.parent` | Property | Returns the parent directory. |
| `path.stem` | Property | Returns the file name without its final extension. |
| `path.suffix` | Property | Returns the final file extension. |
| `path.glob(pattern)` | Method | Finds paths matching the specified pattern. |
| `path.write_text()` | Method | Writes a string to a file. |

1. Notes:
- Properties are accessed without parentheses.
- Methods are called with parentheses.
- `.parent`, `.name`, `.stem`, and `.suffix` work even if the file does not exist.

---
## 4 Git — Switching to a Historical Version
```bash
# 1. View commit history
git log --oneline

# 2. Temporarily save uncommitted changes, including untracked files
git stash push -u -m "Work in progress"

# 3. Switch to a historical commit
git switch --detach <commit_id>

# 4. Return to the main branch
git switch main

# 5. Restore stashed changes
git stash pop
```
---

## 5 HTML Elements — Stock List Page

| Element | Purpose |
|---|---|
| `<form>` | Collect and submit user input |
| `<label>` | Describe a form control |
| `<select>` | Create a dropdown menu |
| `<option>` | Define an option in a dropdown menu |
| `<button>` | Create a clickable button |
| `<table>` | Display tabular data |
| `<thead>` | Group table header rows |
| `<tbody>` | Group table body rows |
| `<tr>` | Define a table row |
| `<th>` | Define a table header cell |
| `<td>` | Define a table data cell |

### Important HTML Attributes

| Attribute | Purpose |
|---|---|
| `class` | Assign CSS classes to an element |
| `id` | Uniquely identify an element |
| `name` | Define the form parameter name |
| `value` | Define the form parameter value |
| `selected` | Specify the initially selected option |
| `method="get"` | Submit form data through the URL query string |
| `action="/"` | Specify the form submission destination |
| `type="submit"` | Trigger form submission |

---

## 6 Flask — Query Parameters and Default Values

```python
date = "20260630"

year = request.args.get("year", date[:4])
quarter = request.args.get("quarter", date[4:])
```
- Workflow

```text
User clicks Apply (type="submit")
        ↓
Browser submits form (method="get")
        ↓
Browser constructs query string
        ↓
HTTP GET /?year=2025&quarter=0630
        ↓
Flask creates Request Object
        ↓
Flask calls index()
        ↓
request.args.get(key, default)
        ↓
Load the corresponding JSON file
        ↓
render_template() generates HTML
        ↓
Browser displays the updated webpage
```
- Why Default Values? \
When the user first opens the webpage, the URL contains no query
parameters. Default values allow the application to display the
configured reporting period instead of receiving None.
---

## some codes comment
```html
<!-- <option value="{{ year }}">{{ year }}</option> -->
<!-- Without the if condition, the dropdown defaults to the first option. -->
<option value="{{ year }}"{% if year == selected_year %} selected{% endif %}>{{ year }}</option>
```

