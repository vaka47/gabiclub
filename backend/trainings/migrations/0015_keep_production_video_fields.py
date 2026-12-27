import django.core.validators
from django.db import migrations, models


class AddVideoField(migrations.AddField):
    """The live SQLite installation already had some video fields outside the migration graph."""

    def database_forwards(self, app_label, schema_editor, from_state, to_state):
        model = to_state.apps.get_model(app_label, self.model_name)
        table = model._meta.db_table
        field = model._meta.get_field(self.name)
        connection = schema_editor.connection
        with connection.cursor() as cursor:
            columns = connection.introspection.get_table_description(cursor, table)
        if any(c.name == field.column for c in columns):
            return
        if connection.vendor == "sqlite":
            quote = schema_editor.quote_name
            schema_editor.execute(
                f"ALTER TABLE {quote(table)} ADD COLUMN {quote(field.column)} "
                f"{field.db_type(connection)} NOT NULL DEFAULT ''"
            )
        else:
            super().database_forwards(app_label, schema_editor, from_state, to_state)


class Migration(migrations.Migration):

    dependencies = [
        ('trainings', '0014_scoped_direction_tariffs'),
    ]

    operations = [
        AddVideoField(
            model_name='sessiontariff',
            name='video_cover_image',
            field=models.ImageField(blank=True, help_text='Необязательно. Показывается перед запуском видео поверх кнопки play.', upload_to='trainings/session-tariffs/video-covers/', verbose_name='Обложка видео'),
        ),
        AddVideoField(
            model_name='sessiontariff',
            name='video_file',
            field=models.FileField(blank=True, help_text='Необязательно. Поддерживаются MP4, WebM, MOV и M4V.', upload_to='trainings/session-tariffs/videos/', validators=[django.core.validators.FileExtensionValidator(allowed_extensions=['mp4', 'webm', 'mov', 'm4v'])], verbose_name='Видео файл'),
        ),
        AddVideoField(
            model_name='sessiontariff',
            name='video_vk_embed_url',
            field=models.URLField(blank=True, help_text='Необязательно. Вставьте embed-ссылку VK Видео. Если заполнены и ссылка, и файл, на сайте будет показано VK-видео.', verbose_name='Ссылка на VK Видео'),
        ),
        AddVideoField(
            model_name='trainingplan',
            name='video_cover_image',
            field=models.ImageField(blank=True, help_text='Необязательно. Показывается перед запуском видео поверх кнопки play.', upload_to='trainings/plans/video-covers/', verbose_name='Обложка видео'),
        ),
        AddVideoField(
            model_name='trainingplan',
            name='video_file',
            field=models.FileField(blank=True, help_text='Необязательно. Поддерживаются MP4, WebM, MOV и M4V.', upload_to='trainings/plans/videos/', validators=[django.core.validators.FileExtensionValidator(allowed_extensions=['mp4', 'webm', 'mov', 'm4v'])], verbose_name='Видео файл'),
        ),
        AddVideoField(
            model_name='trainingplan',
            name='video_vk_embed_url',
            field=models.URLField(blank=True, help_text='Необязательно. Вставьте embed-ссылку VK Видео. Если заполнены и ссылка, и файл, на сайте будет показано VK-видео.', verbose_name='Ссылка на VK Видео'),
        ),
    ]
