from django.db import migrations


def create_teacher_group(apps, schema_editor):

    Group = apps.get_model("auth", "Group")

    Group.objects.using(
        schema_editor.connection.alias
    ).get_or_create(
        name="Teacher"
    )


class Migration(migrations.Migration):

    dependencies = [
        ("accounts", "0002_alter_profile_avatar"),
    ]

    operations = [
        migrations.RunPython(
            create_teacher_group,
            migrations.RunPython.noop
        ),
    ]