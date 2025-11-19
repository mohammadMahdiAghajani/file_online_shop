from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.text import slugify

from .forms import FileAttachmentFormSet, FileForm, FileImageFormSet, FileReviewForm
from .models import Category, File, FileImage, FileReview, Tag


def home_view(request):
    """صفحه اصلی - نمایش لیست فایل‌ها"""
    files = File.objects.filter(status='approved').prefetch_related('categories', 'tags')

    category_slug = request.GET.get('category')
    if category_slug:
        files = files.filter(categories__slug=category_slug)

    search_query = request.GET.get('search')
    if search_query:
        files = files.filter(title__icontains=search_query)

    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    if min_price:
        files = files.filter(price__gte=min_price)
    if max_price:
        files = files.filter(price__lte=max_price)

    paginator = Paginator(files.distinct(), 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    categories = Category.objects.order_by('name')

    context = {
        'page_obj': page_obj,
        'categories': categories,
    }
    return render(request, 'files/home.html', context)


def file_detail_view(request, pk):
    """جزئیات فایل"""
    file_obj = get_object_or_404(
        File.objects.prefetch_related('categories', 'tags', 'images', 'attachments'),
        pk=pk,
        status='approved',
    )
    reviews = FileReview.objects.filter(file=file_obj)

    has_purchased = False
    if request.user.is_authenticated:
        has_purchased = request.user.purchases.filter(file=file_obj).exists()

    paid_attachments = file_obj.attachments.filter(is_free=False)
    free_attachments = file_obj.attachments.filter(is_free=True)
    can_access_paid = has_purchased or request.user == file_obj.seller

    context = {
        'file': file_obj,
        'reviews': reviews,
        'has_purchased': has_purchased,
        'free_attachments': free_attachments,
        'paid_attachments': paid_attachments,
        'can_access_paid': can_access_paid,
    }
    return render(request, 'files/file_detail.html', context)


def _sync_tags(file_obj, tag_names):
    if not tag_names:
        file_obj.tags.clear()
        return

    tags = []
    for name in tag_names:
        slug = slugify(name, allow_unicode=True)
        tag, _ = Tag.objects.get_or_create(slug=slug, defaults={'name': name})
        if tag.name != name:
            tag.name = name
            tag.save(update_fields=['name'])
        tags.append(tag)
    file_obj.tags.set(tags)


@login_required
def file_upload_view(request):
    """آپلود فایل جدید"""
    placeholder_instance = File(seller=request.user)

    if request.method == 'POST':
        form = FileForm(request.POST, request.FILES)
        image_formset = FileImageFormSet(
            request.POST,
            request.FILES,
            prefix='images',
            instance=placeholder_instance,
        )
        attachment_formset = FileAttachmentFormSet(
            request.POST,
            request.FILES,
            prefix='attachments',
            instance=placeholder_instance,
        )
        forms_valid = all([form.is_valid(), image_formset.is_valid(), attachment_formset.is_valid()])
        if forms_valid:
            with transaction.atomic():
                file_obj = form.save(commit=False)
                file_obj.seller = request.user
                file_obj.save()
                form.save_m2m()

                tag_names = form.cleaned_data.get('tags_input', [])
                _sync_tags(file_obj, tag_names)

                image_formset.instance = file_obj
                image_formset.save()

                attachment_formset.instance = file_obj
                attachment_formset.save()

                first_image = file_obj.images.first()
                if first_image:
                    file_obj.thumbnail = first_image.image
                    file_obj.save(update_fields=['thumbnail'])

            messages.success(request, 'محصول شما با موفقیت ثبت شد و پس از تایید در دسترس قرار می‌گیرد.')
            return redirect('files:my_files')
    else:
        form = FileForm()
        image_formset = FileImageFormSet(prefix='images', instance=placeholder_instance)
        attachment_formset = FileAttachmentFormSet(prefix='attachments', instance=placeholder_instance)

    context = {
        'form': form,
        'image_formset': image_formset,
        'attachment_formset': attachment_formset,
        'existing_images': [],
        'mode': 'create',
        'page_title': 'افزودن محصول جدید',
        'submit_label': 'ثبت محصول',
    }
    return render(request, 'files/upload.html', context)


def file_edit_view(request, pk):
    """ویرایش محصول"""
    file_obj = get_object_or_404(File, pk=pk, seller=request.user)
    existing_images = file_obj.images.all()

    if request.method == 'POST':
        form = FileForm(request.POST, request.FILES, instance=file_obj)
        image_formset = FileImageFormSet(
            request.POST,
            request.FILES,
            prefix='images',
            instance=file_obj,
        )
        attachment_formset = FileAttachmentFormSet(
            request.POST,
            request.FILES,
            prefix='attachments',
            instance=file_obj,
        )

        forms_valid = all([form.is_valid(), image_formset.is_valid(), attachment_formset.is_valid()])
        if forms_valid:
            with transaction.atomic():
                file_obj = form.save()
                tag_names = form.cleaned_data.get('tags_input', [])
                _sync_tags(file_obj, tag_names)

                image_formset.instance = file_obj
                images = image_formset.save()

                attachment_formset.instance = file_obj
                attachment_formset.save()

                first_image = file_obj.images.first()
                if first_image:
                    file_obj.thumbnail = first_image.image
                    file_obj.save(update_fields=['thumbnail'])

            messages.success(request, 'تغییرات محصول ذخیره شد.')
            return redirect('files:my_files')
    else:
        form = FileForm(instance=file_obj)
        image_formset = FileImageFormSet(prefix='images', instance=file_obj)
        attachment_formset = FileAttachmentFormSet(prefix='attachments', instance=file_obj)

    context = {
        'form': form,
        'image_formset': image_formset,
        'attachment_formset': attachment_formset,
        'existing_images': existing_images,
        'mode': 'edit',
        'page_title': 'ویرایش محصول',
        'submit_label': 'ذخیره تغییرات',
    }
    return render(request, 'files/upload.html', context)


@login_required
def my_files_view(request):
    """فایل‌های کاربر"""
    files = File.objects.filter(seller=request.user).prefetch_related('categories', 'tags')
    context = {
        'files': files,
        'stats': {
            'total': files.count(),
            'approved': files.filter(status='approved').count(),
            'pending': files.filter(status='pending').count(),
            'rejected': files.filter(status='rejected').count(),
        },
    }
    return render(request, 'files/my_files.html', context)


@login_required
def add_review_view(request, file_id):
    """افزودن نظر به فایل"""
    file_obj = get_object_or_404(File, pk=file_id, status='approved')
    
    # بررسی اینکه کاربر فایل را خریده است
    if not request.user.purchases.filter(file=file_obj).exists():
        messages.error(request, 'شما باید این فایل را خریداری کنید تا بتوانید نظر دهید.')
        return redirect('files:file_detail', pk=file_id)
    
    if request.method == 'POST':
        form = FileReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.file = file_obj
            review.user = request.user
            review.save()
            messages.success(request, 'نظر شما با موفقیت ثبت شد.')
            return redirect('files:file_detail', pk=file_id)
    else:
        form = FileReviewForm()
    
    return render(request, 'files/add_review.html', {'form': form, 'file': file_obj})

