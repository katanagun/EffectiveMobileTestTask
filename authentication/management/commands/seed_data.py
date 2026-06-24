from django.core.management.base import BaseCommand
from authentication.models import Action, Resource, Role, User, Permission


class Command(BaseCommand):
    def handle(self, *args, **options):
        Permission.objects.all().delete()
        User.objects.all().delete()
        Role.objects.all().delete()
        Resource.objects.all().delete()
        Action.objects.all().delete()

        action_read = Action.objects.create(code='read')
        action_create = Action.objects.create(code='create')

        resource_docs = Resource.objects.create(code='documents')

        role_admin = Role.objects.create(name='admin')
        role_manager = Role.objects.create(name='manager')

        Permission.objects.create(role=role_admin, resource=resource_docs, action=action_read)
        Permission.objects.create(role=role_admin, resource=resource_docs, action=action_create)

        Permission.objects.create(role=role_manager, resource=resource_docs, action=action_read)

        user_admin = User.objects.create_user(
            email='admin@gmail.com',
            password='admin',
            first_name='Иван',
            last_name='Самойлов'
        )
        user_admin.roles.add(role_admin)

        user_manager = User.objects.create_user(
            email='manager@gmail.com',
            password='manager',
            first_name='Виктор',
            last_name='Ермолаев'
        )
        user_manager.roles.add(role_manager)

        print("База данных успешно заполнена.")