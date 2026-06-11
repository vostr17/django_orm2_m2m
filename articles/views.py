
from django.shortcuts import render
from .models import Article

def articles_list(request):
    template = 'articles/news.html'
    articles = Article.objects.prefetch_related(
        'articlesection_set__section'
    ).all()

    context = {
        'object_list': articles
    }
    return render(request, template, context)