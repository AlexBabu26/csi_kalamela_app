import os
import shutil
import subprocess
from django.core.management.base import BaseCommand
from django.conf import settings
from datetime import datetime

class Command(BaseCommand):
    help = 'Back up the database to a file'

    def handle(self, *args, **kwargs):
        db_config = settings.DATABASES['default']
        db_engine = db_config['ENGINE']
        db_name = db_config['NAME']
        db_user = db_config.get('USER', '')
        db_password = db_config.get('PASSWORD', '')
        db_host = db_config.get('HOST', 'localhost')
        db_port = db_config.get('PORT', '')

        backup_dir = os.path.join(settings.BASE_DIR, 'backups')
        if not os.path.exists(backup_dir):
            os.makedirs(backup_dir)

        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        backup_filename = f'{db_name}_backup_{timestamp}.sql'
        backup_filepath = os.path.join(backup_dir, backup_filename)

        try:
            if 'mysql' in db_engine:
                self.backup_mysql(db_name, db_user, db_password, db_host, db_port, backup_filepath)
            elif 'postgresql' in db_engine:
                self.backup_postgresql(db_name, db_user, db_password, db_host, db_port, backup_filepath)
            elif 'sqlite' in db_engine:
                self.backup_sqlite(db_name, backup_filepath)
            else:
                self.stdout.write(self.style.ERROR('Unsupported database engine.'))
                return

            self.stdout.write(self.style.SUCCESS(f'Database backup completed: {backup_filepath}'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error creating backup: {str(e)}'))

    def backup_mysql(self, db_name, db_user, db_password, db_host, db_port, backup_filepath):
        """Create a backup of a MySQL database."""
        command = [
            'mysqldump',
            '--user=' + db_user,
            '--password=' + db_password,
            '--host=' + db_host,
            '--port=' + str(db_port),
            db_name
        ]
        with open(backup_filepath, 'w') as backup_file:
            subprocess.run(command, stdout=backup_file, check=True)

    def backup_postgresql(self, db_name, db_user, db_password, db_host, db_port, backup_filepath):
        """Create a backup of a PostgreSQL database."""
        command = [
            'pg_dump',
            '--username=' + db_user,
            '--host=' + db_host,
            '--port=' + str(db_port),
            '--file=' + backup_filepath,
            db_name
        ]
        os.environ['PGPASSWORD'] = db_password
        subprocess.run(command, check=True)

    def backup_sqlite(self, db_name, backup_filepath):
        """Create a backup of an SQLite database by copying the file."""
        shutil.copy(db_name, backup_filepath)
