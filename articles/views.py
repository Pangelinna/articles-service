import json
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.csrf import csrf_exempt

from .forms import ArticleForm
from .models import Article


# 1. Список статей: /articles
def article_list(request):
    articles = Article.objects.all().order_by('-created_at')
    return render(request, 'articles/list.html', {'articles': articles})


# 2. Создание статьи: /articles/create
def article_create(request):
    if request.method == 'POST':
        form = ArticleForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('article_list')
    else:
        form = ArticleForm()
    return render(request, 'articles/form.html', {'form': form, 'title': 'Создать статью'})

# 3. Редактирование статьи: /articles/<id>/edit
def article_edit(request, id):
    article = get_object_or_404(Article, id=id)
    if request.method == 'POST':
        form = ArticleForm(request.POST, instance=article)
        if form.is_valid():
            form.save()
            return redirect('article_list')
    else:
        form = ArticleForm(instance=article)
    return render(request, 'articles/form.html', {'form': form, 'title': 'Редактировать статью'})
#  API (список и создание): /api/articles/
@csrf_exempt
def api_articles(request):
    if request.method == 'GET':
        data = list(Article.objects.values('id', 'title', 'content', 'created_at'))
        return JsonResponse(data, safe=False, json_dumps_params={'ensure_ascii': False})

    if request.method == 'POST':
        try:
            body = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Некорректный JSON'}, status=400)

        title = body.get('title', '').strip()
        content = body.get('content', '').strip()
        if not title or not content:
            return JsonResponse({'error': 'Поля title и content обязательны'}, status=400)

        article = Article.objects.create(title=title, content=content)
        return JsonResponse(
            {'id': article.id, 'title': article.title, 'content': article.content},
            status=201,
            json_dumps_params={'ensure_ascii': False},
        )

    return JsonResponse({'error': 'Метод не поддерживается'}, status=405)


# API (просмотр и редактирование одной статьи): /api/articles/<id>/
@csrf_exempt
def api_article_detail(request, id):
    article = get_object_or_404(Article, id=id)

    if request.method == 'GET':
        return JsonResponse(
            {'id': article.id, 'title': article.title, 'content': article.content},
            json_dumps_params={'ensure_ascii': False},
        )

    if request.method in ('PUT', 'PATCH'):
        try:
            body = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Некорректный JSON'}, status=400)

        if 'title' in body:
            article.title = body['title']
        if 'content' in body:
            article.content = body['content']
        article.save()
        return JsonResponse(
            {'id': article.id, 'title': article.title, 'content': article.content},
            json_dumps_params={'ensure_ascii': False},
        )

    return JsonResponse({'error': 'Метод не поддерживается'}, status=405)

