from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import UserCreationForm
from .models import Resource


def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            raw_password = form.cleaned_data.get('password1')
            user = authenticate(username=username, password=raw_password)
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            return redirect('resource_list')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})


def home(request):
    return render(request, 'home.html')


def resource_list(request):
    qs = Resource.objects.all().order_by('-created_at')
    paginator = Paginator(qs, 10)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'resources_list.html', {'page_obj': page_obj})


@login_required
def share_resource(request, id):
    resource = get_object_or_404(Resource, id=id)

    if request.method == 'POST':
        recipient = request.POST['email']
        message = request.POST.get('message', '').strip()
        body = f"{message}\n\nПосилання: {resource.url}" if message else resource.url

        send_mail(
            subject=f"Поділилися ресурсом: {resource.title}",
            message=body,
            from_email='no-reply@example.com',
            recipient_list=[recipient],
            fail_silently=False,
        )
        return redirect('resource_list')

    return render(request, 'share.html', {'resource': resource})