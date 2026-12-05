from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ('products', '0001_initial'),
        ('inventory', '0002_free_text_variant_fields'),
    ]

    operations = [
        migrations.DeleteModel(name='Size'),
        migrations.DeleteModel(name='Color'),
    ]
