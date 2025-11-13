from django.contrib.auth import authenticate, logout
from django.shortcuts import render, redirect
from django.views import View
from django.contrib import messages
from shop.models import Category,Product
from shop.forms import RegisterForm,LoginForm,CategoryForm,ProductForm,StockForm
from django.contrib.auth import login

class Categories(View):
    def get(self,request):
        c=Category.objects.all()
        context={'categories':c}
        return render(request,'categories.html',context)


class Products(View):
    def get(self,request,i):
        c=Category.objects.get(id=i)
        context={'categories':c}
        return render(request,'products.html',context)


class Productdetails(View):
    def get(self,request,i):
        p=Product.objects.get(id=i)
        context={'products':p}
        return render(request,'productdetails.html',context)

class Register(View):
    def post(self,request):
        form_instance=RegisterForm(request.POST)
        if form_instance.is_valid():
            form_instance.save()
            return redirect('shop:login')
        else:
            return render(request,'register.html',{'form':form_instance})
    def get(self,request):
        form_instance=RegisterForm()
        context={'form':form_instance}
        return render(request,'register.html',context)


class Userlogin(View):
    def post(self,request):
        form_instance=LoginForm(request.POST)
        if form_instance.is_valid():
            u=form_instance.cleaned_data['username']
            p=form_instance.cleaned_data['password']
            user=authenticate(username=u,password=p)
            if user and user.is_superuser==True:
                login(request,user)
                return redirect('shop:categories')
            elif user and user.is_superuser==False:
                login(request, user)
                return redirect('shop:categories')
            else:
                messages.error(request,'invalid user credentials')
                return render(request,'login.html',{'form':form_instance})

    def get(self,request):
        form_instance=LoginForm()
        context={'form':form_instance}
        return render(request,'login.html',context)

class Userlogout(View):
    def get(self,request):
        logout(request)
        return redirect('shop:login')

class Addcategories(View):
    def post(self,request):
        form_instance=CategoryForm(request.POST,request.FILES)
        if form_instance.is_valid():
            form_instance.save()
            return redirect('shop:addcategories')
        else:
            return render(request,'addcategories.html',{'form':form_instance})

    def get(self,request):
        form_instance=CategoryForm()
        context={'form':form_instance}
        return render(request,'addcategories.html',context)

class Addproducts(View):
    def post(self,request):
        form_instance=ProductForm(request.POST,request.FILES)
        if form_instance.is_valid():
            form_instance.save()
            return redirect('shop:addproducts')
        else:
            return render(request,'addproducts.html',{'form':form_instance})
    def get(self,request):
        form_instance=ProductForm()
        context={'form':form_instance}
        return render(request,'addproducts.html',context)

class Updatestock(View):
    def post(self,request,i):
        p=Product.objects.get(id=i)
        form_instance=StockForm(request.POST,instance=p)
        if form_instance.is_valid():
            form_instance.save()
            return redirect('shop:categories')
        else:
            print('error')
            return render(request,'stock.html',{'form':form_instance})
    def get(self,request,i):
        p = Product.objects.get(id=i)
        form_instance=StockForm(instance=p)
        context={'form':form_instance}
        return render(request,'stock.html',context)


