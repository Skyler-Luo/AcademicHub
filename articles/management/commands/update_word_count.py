"""更新所有文章的字数统计"""
from django.core.management.base import BaseCommand
from articles.models import Article


class Command(BaseCommand):
    help = '更新所有文章的字数统计'

    def handle(self, *args, **options):
        articles = Article.objects.all()
        total = articles.count()
        
        self.stdout.write(f'开始更新 {total} 篇文章的字数统计...')
        
        updated = 0
        for article in articles:
            old_count = article.word_count
            article.word_count = article.calculate_word_count()
            article.save(update_fields=['word_count'])
            updated += 1
            
            if updated % 10 == 0:
                self.stdout.write(f'已更新 {updated}/{total} 篇文章')
        
        self.stdout.write(
            self.style.SUCCESS(f'成功更新 {updated} 篇文章的字数统计')
        )
