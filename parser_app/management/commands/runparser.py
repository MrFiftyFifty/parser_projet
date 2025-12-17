import logging

from django.core.management.base import BaseCommand, CommandError
from parser_app.models import ParseTask
from parser_app.services import HackerNewsParser


logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Run parser for active parse tasks'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--task-id',
            type=int,
            help='Run specific parse task by ID',
        )
        parser.add_argument(
            '--task-name',
            type=str,
            help='Run specific parse task by name',
        )
        parser.add_argument(
            '--all',
            action='store_true',
            help='Run all active parse tasks',
        )
    
    def handle(self, *args, **options):
        task_id = options.get('task_id')
        task_name = options.get('task_name')
        run_all = options.get('all')
        
        if task_id:
            tasks = ParseTask.objects.filter(id=task_id)
            if not tasks.exists():
                raise CommandError(f'ParseTask with ID {task_id} does not exist')
        elif task_name:
            tasks = ParseTask.objects.filter(name=task_name)
            if not tasks.exists():
                raise CommandError(f'ParseTask with name "{task_name}" does not exist')
        elif run_all:
            tasks = ParseTask.objects.filter(is_active=True)
            if not tasks.exists():
                self.stdout.write(self.style.WARNING('No active parse tasks found'))
                return
        else:
            tasks = ParseTask.objects.filter(is_active=True).first()
            if not tasks:
                self.stdout.write(self.style.WARNING('No active parse tasks found'))
                self.stdout.write('Use --all flag to run all active tasks')
                return
            tasks = [tasks]
        
        for task in tasks:
            self.stdout.write(f'Running parser for: {task.name}')
            
            try:
                parser = HackerNewsParser(task)
                stats = parser.run()
                
                self.stdout.write(
                    self.style.SUCCESS(
                        f'Completed: {task.name}\n'
                        f'  Parsed: {stats["parsed"]} articles\n'
                        f'  Saved: {stats["saved"]} articles\n'
                        f'  Errors: {stats["errors"]}'
                    )
                )
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'Error running parser for {task.name}: {str(e)}')
                )
                logger.exception(f'Parser error for task {task.name}')
