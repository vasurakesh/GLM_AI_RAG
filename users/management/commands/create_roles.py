# users/management/commands/create_roles.py
from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission

class Command(BaseCommand):
    help = 'Creates default enterprise roles for the Knowledge Management System'

    def handle(self, *args, **kwargs):
        roles_permissions = {
            'Admin': [], # Admins inherently get all permissions via is_staff/is_superuser
            'Knowledge Manager': [
                'add_document', 'change_document', 'delete_document', 'view_document',
                'add_documentchunk', 'change_documentchunk', 'delete_documentchunk', 'view_documentchunk',
                'add_imodel', 'change_imodel', 'view_imodel',
                'add_systemsetting', 'change_systemsetting', 'view_systemsetting',
            ],
            'User': [
                'view_document',
                'add_conversation', 'change_conversation', 'delete_conversation', 'view_conversation',
                'add_chatmessage', 'change_chatmessage', 'delete_chatmessage', 'view_chatmessage',
            ]
        }

        for role_name, perms in roles_permissions.items():
            group, created = Group.objects.get_or_create(name=role_name)
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created role: {role_name}'))
            
            # Clear existing perms to allow updates
            group.permissions.clear()
            
            for codename in perms:
                try:
                    # Find the permission across all installed apps
                    perm = Permission.objects.get(codename=codename)
                    group.permissions.add(perm)
                except Permission.DoesNotExist:
                    self.stdout.write(self.style.WARNING(f'Permission {codename} not found. Skipping.'))

        self.stdout.write(self.style.SUCCESS('Role synchronization complete!'))