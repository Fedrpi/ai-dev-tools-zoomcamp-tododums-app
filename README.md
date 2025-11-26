# TODO Application

A minimalistic todo application built with Django and Tailwind CSS.

## Features

1. **Create Task** - Add new tasks with name and description
2. **Update Task** - Edit existing tasks
3. **Delete Task** - Remove tasks
4. **Complete Task** - Mark tasks as completed
5. **Undo Complete** - Mark completed tasks as incomplete
6. **Move Tasks** - Reorder tasks using up/down arrows
7. **Smart Ordering** - Completed tasks automatically appear at the bottom of the list

## Installation

1. Create and activate virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run migrations:
```bash
python manage.py migrate
```

4. Start the development server:
```bash
python manage.py runserver
```

5. Open your browser and navigate to: `http://127.0.0.1:8000/`

## Usage

- Click **"+ New Task"** to create a new task
- Click the **checkbox** to mark a task as complete/incomplete
- Use **up/down arrows** to reorder tasks
- Click the **edit icon** to modify a task
- Click the **trash icon** to delete a task

Completed tasks will automatically move to the bottom of the list with a strikethrough style.
