
from itertools import product
import razorpay
from django.db.transaction import commit
from django.shortcuts import render, redirect
from django.utils.decorators import method_decorator
from django.views import View
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from shop.models import Product
from cart.models import Cart,Order,Order_items
from cart.forms import OrderForm
from django.contrib.auth.models import User
from django.contrib.auth import login

class AddtoCart(View):
    def get(self,request,i):
        p=Product.objects.get(id=i)
        u=request.user
        try:
            c=Cart.objects.get(user=u,product=p)   #checks whether thr product already placed by the current user
            c.quantity+=1                          #or checks whether the products is there in the cart table
            c.save()                               #if yes increments the quantity by 1
        except:
            c=Cart.objects.create(user=u,product=p,quantity=1)   #else creates a new cart record inside cart table
            c.save()
        return redirect('cart:cartview')


class Cartview(View):
    def get(self,request):
        u=request.user
        c=Cart.objects.filter(user=u)   #filter the cart items selected by current user
        total=0
        for i in c:
            total+=i.product.price*i.quantity
        context={'cart':c,'total':total}
        return render(request,'cart.html',context)


class Reduceitem(View):
    def get(self,request,i):
        u=request.user
        p=Product.objects.get(id=i)
        try:
            c=Cart.objects.get(user=u,product=p)
            if c.quantity > 1:
                c.quantity -= 1
                c.save()
            else:
                c.delete()
        except:
            pass
        return redirect('cart:cartview')


class Remove(View):
    def get(self,request,i):
        u=request.user
        p=Product.objects.get(id=i)
        try:
            c=Cart.objects.get(user=u,product=p)
            c.delete()
        except:
            pass
        return redirect('cart:cartview')

import uuid

def checkstock(c):
    stock=True
    for i in c:
        if i.product.stock<i.quantity:
            stock=False
        else:
            stock=True
        return stock


class Checkout(View):
    def post(self,request):
        form_instance=OrderForm(request.POST)
        if form_instance.is_valid():
            o=form_instance.save(commit=False)

            u=request.user   #current user
            o.user=u

            c=Cart.objects.filter(user=u)
            total=0
            for i in c:
                total+=i.product.price*i.quantity
            o.amount=total
            o.save()
            if(o.payment_method=="online"):
                #razopay client connection
                client=razorpay.Client(auth=('rzp_test_Rdv3rVSEa3wgY3','Kethdg6hi30rXcjG4AWrA5xm'))
                print(client)
                #place order
                response_payment=client.order.create(dict(amount=total*100,currency='INR'))
                print(response_payment)
                id=response_payment['id']
                o.order_id=id
                o.save()
                context={'payment':response_payment}
                return render(request, 'payment.html',context)

            else:
                o.is_ordered=True
                uid=uuid.uuid4().hex[:14]
                id='order_COD'+uid
                o.order_id=id
                o.save()

                for i in c:
                    items=Order_items.objects.create(order=o,product=i.product,quantity=i.quantity)
                    items.save()
                    items.product.stock-=items.quantity
                    items.product.save()

                c.delete()
                return render(request, 'payment.html')


    def get(self,request):
        u=request.user
        c=Cart.objects.filter(user=u)
        stock=checkstock(c)
        if stock:
            form_instance=OrderForm()
            context={'form':form_instance}
            return render(request,'checkout.html',context)
        else:
            messages.error(request,"Currently Items not Available,can't place order")
            return render(request,'checkout.html')

#csrf_exempt
from django.views.decorators.csrf import csrf_exempt
@method_decorator(csrf_exempt,name="dispatch")

class Paymentsuccess(View):
    def post(self,request,i):
        u=User.objects.get(username=i)
        login(request,u)

        response=request.POST     #after payment razorpay send payment details into success  view response
        print(response)

        id=response['razorpay_order_id']
        print(id)

        order=Order.objects.get(order_id=id)
        order.is_ordered=True           #after successful completion of order
        order.save()

        c=Cart.objects.filter(user=u)
        for i in c:
            o=Order_items.objects.create(order=order,product=i.product,quantity=i.quantity)
            o.save()
            o.product.stock-=o.quantity
            o.product.save()

            c.delete()    #delete cart

        return render(request,'paymentsuccess.html')


class Orders(View):
    def get(self,request):
        u=request.user
        o=Order.objects.filter(user=u,is_ordered=True)
        context={'orders':o}
        return render(request,'orders.html',context)