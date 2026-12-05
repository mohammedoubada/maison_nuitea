from django.db import migrations, models


def copy_variant_names(apps, schema_editor):
    ProductVariant = apps.get_model('inventory', 'ProductVariant')
    for variant in ProductVariant.objects.all().iterator():
        if hasattr(variant, 'color_id'):
            color = apps.get_model('products', 'Color').objects.filter(pk=variant.color_id).first()
            variant.color_text = color.name if color else ''
        if hasattr(variant, 'size_id'):
            size = apps.get_model('products', 'Size').objects.filter(pk=variant.size_id).first()
            variant.size_text = size.name if size else ''
        variant.save(update_fields=['color_text', 'size_text'])


class Migration(migrations.Migration):
    dependencies = [
        ('inventory', '0001_initial'),
        ('products', '0001_initial'),
    ]

    operations = [
        migrations.RemoveConstraint(
            model_name='productvariant',
            name='unique_product_variant',
        ),
        migrations.RemoveIndex(
            model_name='productvariant',
            name='inventory_p_product_75248d_idx',
        ),
        migrations.AddField(
            model_name='productvariant',
            name='color_text',
            field=models.CharField(default='', max_length=60, verbose_name='Couleur'),
        ),
        migrations.AddField(
            model_name='productvariant',
            name='size_text',
            field=models.CharField(default='', max_length=30, verbose_name='Taille'),
        ),
        migrations.RunPython(copy_variant_names, migrations.RunPython.noop),
        migrations.RemoveField(model_name='productvariant', name='color'),
        migrations.RemoveField(model_name='productvariant', name='size'),
        migrations.RenameField(model_name='productvariant', old_name='color_text', new_name='color'),
        migrations.RenameField(model_name='productvariant', old_name='size_text', new_name='size'),
        migrations.AddIndex(
            model_name='productvariant',
            index=models.Index(fields=['product', 'color', 'size'], name='inventory_p_product_free_idx'),
        ),
        migrations.AddConstraint(
            model_name='productvariant',
            constraint=models.UniqueConstraint(fields=('product', 'color', 'size'), name='unique_product_variant'),
        ),
    ]
