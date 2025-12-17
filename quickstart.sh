#!/bin/bash

cd "$(dirname "$0")"

echo "====================================="
echo "Hacker News Parser - Quick Start"
echo "====================================="
echo ""

source venv/bin/activate

echo "1. Creating superuser (if needed)..."
echo "   Skip if you already have one created"
echo ""
python manage.py createsuperuser

echo ""
echo "2. Creating initial parse task via shell..."
python manage.py shell <<EOF
from parser_app.models import ParseTask

if not ParseTask.objects.filter(name="Hacker News Main").exists():
    task = ParseTask.objects.create(
        name="Hacker News Main",
        source_url="https://news.ycombinator.com/",
        is_active=True,
        max_pages=1,
        request_delay=2.0
    )
    print(f"✓ Created parse task: {task.name}")
else:
    print("✓ Parse task already exists")
EOF

echo ""
echo "3. Running parser..."
python manage.py runparser --all

echo ""
echo "====================================="
echo "Setup complete!"
echo "====================================="
echo ""
echo "To start the server:"
echo "  python manage.py runserver"
echo ""
echo "Then visit:"
echo "  - Homepage: http://127.0.0.1:8000/"
echo "  - Admin: http://127.0.0.1:8000/admin/"
echo "  - API: http://127.0.0.1:8000/api/"
echo ""
