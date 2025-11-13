from django.shortcuts import render
from django.views import View

from shop.models import Product
from django.db.models import Q

class Searchview(View):
    def get(self,request):
        query=request.GET.get('q')
        if query:
            p=Product.objects.filter(Q(name__icontains=query)|Q(description__icontains=query)|Q(price__icontains=query))
            context={'products':p}
            return render(request,'search.html',context)
        else:
            return render(request, 'search.html',)

