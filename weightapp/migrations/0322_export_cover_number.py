from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('weightapp', '0321_export_payer_card_set'),
    ]

    operations = [
        migrations.CreateModel(
            name='ExportDocumentCoverNumber',
            fields=[
                ('id', models.AutoField(primary_key=True, serialize=False)),
                ('month', models.DateField(verbose_name='เดือน (วันที่ 1)')),
                ('origin', models.CharField(max_length=255, verbose_name='ต้นทาง')),
                ('destination', models.CharField(max_length=255, verbose_name='ปลายทาง')),
                ('doc_no', models.CharField(blank=True, default='', max_length=100, verbose_name='ที่ (เลขที่หนังสือ)')),
                ('doc_date', models.DateField(blank=True, null=True, verbose_name='วันที่หนังสือ')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='แก้ไขเมื่อ')),
                ('updated_by', models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='export_cover_numbers', to=settings.AUTH_USER_MODEL, verbose_name='แก้ไขโดย')),
            ],
            options={
                'verbose_name': 'เลขที่ / วันที่ใบปะหน้า',
                'verbose_name_plural': 'เลขที่ / วันที่ใบปะหน้า',
                'db_table': 'export_document_cover_number',
                'unique_together': {('month', 'origin', 'destination')},
            },
        ),
    ]
