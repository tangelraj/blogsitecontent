from django.shortcuts import render
from django.db.models import Q
from django.core.paginator import Paginator
from .models import Post, Category

def post_list(request):
    # Read query params
    q = request.GET.get('q', '').strip()
    category_name = request.GET.get('category', '').strip()
    page_number = request.GET.get('page', 1)

    # Base queryset
    queryset = Post.objects.select_related('category').all()

    # Search by title/content
    if q:
        queryset = queryset.filter(
            Q(title__icontains=q) | Q(content__icontains=q)
        )

    # Filter by category using Q(category__name=...)
    if category_name:
        queryset = queryset.filter(Q(category__name__iexact=category_name))

    # Pagination (5 per page)
    paginator = Paginator(queryset, 5)
    page_obj = paginator.get_page(page_number)

    # Preserve search/filter parameters in pagination (exclude 'page')
    params = request.GET.copy()
    params.pop('page', None)
    preserved = params.urlencode()  # e.g., "q=django&category=Tutorials"

    categories = Category.objects.all()

    context = {
        'page_obj': page_obj,
        'q': q,
        'category_name': category_name,
        'categories': categories,
        'preserved': preserved,
        'total_results': queryset.count(),
    }
    return render(request, 'blog/post_list.html', context)
