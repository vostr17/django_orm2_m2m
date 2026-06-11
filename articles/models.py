from django.db import models

class Section(models.Model):
    name = models.CharField(max_length=100, verbose_name='Название раздела')

    class Meta:
        verbose_name = 'Раздел'
        verbose_name_plural = 'Разделы'
        ordering = ['name']

    def __str__(self):
        return self.name

class Article(models.Model):
    title = models.CharField(max_length=256, verbose_name='Название')
    text = models.TextField(verbose_name='Текст')
    published_at = models.DateTimeField(
        null=True,
        verbose_name='Дата публикации'
    )
    image = models.ImageField(
        null=True,
        blank=True,
        verbose_name='Изображение'
    )

    sections = models.ManyToManyField(
        Section,
        through='ArticleSection',
        verbose_name='Разделы'
    )

    class Meta:
        verbose_name = 'Статья'
        verbose_name_plural = 'Статьи'
        ordering = ['-published_at']

    def __str__(self):
        return self.title

    def get_ordered_sections(self):
        """Возвращает разделы: сначала основной, затем остальные по алфавиту."""
        article_sections = (
            self.articlesection_set.select_related('section').all()
        )
        main = None
        others = []

        for as_obj in article_sections:
            if as_obj.is_main:
                main = as_obj.section
            else:
                others.append(as_obj.section)

        others.sort(key=lambda s: s.name)
        if main:
            return [main] + others
        return others

    def has_valid_main_section(self):
        """Проверяет, что у статьи есть ровно один основной раздел."""
        return ArticleSection.objects.filter(
            article=self, is_main=True
        ).count() == 1

class ArticleSection(models.Model):
    article = models.ForeignKey(Article, on_delete=models.CASCADE)
    section = models.ForeignKey(Section, on_delete=models.CASCADE)
    is_main = models.BooleanField(
        default=False, verbose_name='Основной раздел'
    )

    class Meta:
        unique_together = ('article', 'section')
        verbose_name = 'Связь статьи и раздела'
        verbose_name_plural = 'Связи статей и разделов'

    def save(self, *args, **kwargs):
        if self.is_main:
            ArticleSection.objects.filter(
                article=self.article,
                is_main=True
            ).exclude(pk=self.pk).update(is_main=False)
        super().save(*args, **kwargs)