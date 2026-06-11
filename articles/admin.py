from django.contrib import admin
from django.contrib import messages
from .models import Article, Section, ArticleSection

class ArticleSectionInline(admin.TabularInline):
    model = ArticleSection
    extra = 1
    fields = ('section', 'is_main')

class ArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'published_at', 'has_main_section_display')
    inlines = [ArticleSectionInline]

    def has_main_section_display(self, obj):
        return obj.has_valid_main_section()
    has_main_section_display.short_description = 'Есть основной раздел'
    has_main_section_display.boolean = True

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        # После сохранения проверяем наличие основного раздела
        if not obj.has_valid_main_section():
            messages.warning(
                request,
                "Внимание: У статьи нет основного раздела! "
                "Пожалуйста, укажите основной раздел."
            )

class SectionAdmin(admin.ModelAdmin):
    list_display = ('name',)

admin.site.register(Article, ArticleAdmin)
admin.site.register(Section, SectionAdmin)