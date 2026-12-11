from django.contrib import admin
from django.urls import include, path
from articles import views as article_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('articles/', include('articles.urls')),
    path('api/articles/', article_views.api_articles, name='api_articles'),
    path('api/articles/<int:id>/', article_views.api_article_detail, name='api_article_detail'),
]
