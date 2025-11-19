from django import forms
from django.forms import BaseInlineFormSet, inlineformset_factory

from .models import Category, File, FileAttachment, FileImage, FileReview


class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class FileForm(forms.ModelForm):
    """فرم ایجاد/ویرایش فایل با چند دسته، تگ و گالری"""

    MAX_CATEGORIES = 5
    MAX_TAGS = 10
    ALLOWED_IMAGE_TYPES = {'image/jpeg', 'image/png', 'image/webp'}

    tags_input = forms.CharField(
        required=False,
        label='تگ‌ها',
        help_text='تگ‌ها را با ویرگول جدا کنید (حداکثر ۱۰ تگ).',
        widget=forms.TextInput(attrs={'class': 'form-control d-none', 'placeholder': 'مثال: پایتون, هوش مصنوعی'})
    )
    gallery_images = forms.FileField(
        required=False,
        label='تصاویر محصول',
        widget=MultipleFileInput(attrs={'class': 'd-none', 'accept': 'image/*', 'multiple': True}),
        help_text='حداقل یک تصویر انتخاب کنید. اولین تصویر به‌عنوان تصویر شاخص در نظر گرفته می‌شود.'
    )
    class Meta:
        model = File
        fields = ['title', 'description', 'price', 'categories']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'categories': forms.SelectMultiple(attrs={'class': 'form-control d-none'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['title'].label = 'عنوان'
        self.fields['description'].label = 'توضیحات'
        self.fields['price'].label = 'قیمت (تومان)'
        self.fields['categories'].label = 'دسته‌بندی‌ها'
        self.fields['categories'].help_text = 'حداکثر ۵ دسته را انتخاب کنید.'
        self.fields['categories'].queryset = Category.objects.order_by('name')

        if self.instance.pk:
            tags_qs = self.instance.tags.order_by('name').values_list('name', flat=True)
            self.fields['tags_input'].initial = ', '.join(tags_qs)

    def clean_categories(self):
        categories = self.cleaned_data.get('categories')
        if not categories:
            raise forms.ValidationError('حداقل یک دسته‌بندی را انتخاب کنید.')
        if categories.count() > self.MAX_CATEGORIES:
            raise forms.ValidationError(f'انتخاب بیش از {self.MAX_CATEGORIES} دسته مجاز نیست.')
        return categories

    def clean_tags_input(self):
        raw_tags = self.cleaned_data.get('tags_input', '')
        if not raw_tags:
            return []

        tags = []
        for tag in raw_tags.split(','):
            label = tag.strip()
            if not label:
                continue
            if len(label) > 50:
                raise forms.ValidationError('طول هر تگ نباید بیش از ۵۰ کاراکتر باشد.')
            if label not in tags:
                tags.append(label)

        if len(tags) > self.MAX_TAGS:
            raise forms.ValidationError(f'حداکثر {self.MAX_TAGS} تگ قابل ثبت است.')

        return tags

class FileAttachmentForm(forms.ModelForm):
    class Meta:
        model = FileAttachment
        fields = ['title', 'asset', 'is_free']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'asset': forms.FileInput(attrs={'class': 'd-none attachment-file-input'}),
            'is_free': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        labels = {
            'title': 'عنوان فایل',
            'asset': 'فایل',
            'is_free': 'دسترسی رایگان',
        }


class RequiredAttachmentFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()
        attachments_count = 0
        for form in self.forms:
            if form.cleaned_data.get('DELETE'):
                continue
            if form.cleaned_data.get('asset'):
                attachments_count += 1

        if attachments_count == 0:
            raise forms.ValidationError('حداقل یک فایل ضمیمه باید بارگذاری شود.')
        if attachments_count > 5:
            raise forms.ValidationError('حداکثر ۵ فایل ضمیمه می‌توانید اضافه کنید.')


FileAttachmentFormSet = inlineformset_factory(
    File,
    FileAttachment,
    form=FileAttachmentForm,
    formset=RequiredAttachmentFormSet,
    extra=5,
    can_delete=True,
)


class FileImageForm(forms.ModelForm):
    class Meta:
        model = FileImage
        fields = ['image', 'alt_text']
        widgets = {
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'alt_text': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'متن جایگزین'}),
        }
        labels = {
            'image': 'تصویر',
            'alt_text': 'متن جایگزین',
        }


class RequiredImageFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()
        images_count = 0
        for form in self.forms:
            if form.cleaned_data.get('DELETE'):
                continue
            if form.cleaned_data.get('image') or (form.instance.pk and not form.cleaned_data.get('DELETE')):
                images_count += 1

        if images_count == 0:
            raise forms.ValidationError('حداقل یک تصویر باید بارگذاری شود.')
        if images_count > 5:
            raise forms.ValidationError('حداکثر ۵ تصویر مجاز است.')


FileImageFormSet = inlineformset_factory(
    File,
    FileImage,
    form=FileImageForm,
    formset=RequiredImageFormSet,
    extra=3,
    can_delete=True,
)


class FileReviewForm(forms.ModelForm):
    """فرم نظر دادن به فایل"""

    class Meta:
        model = FileReview
        fields = ['rating', 'comment']
        widgets = {
            'rating': forms.Select(attrs={'class': 'form-control'}),
            'comment': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['rating'].label = 'امتیاز'
        self.fields['comment'].label = 'نظر'

    def save(self, commit=True):
        review = super().save(commit=False)
        if commit:
            review.save()
        return review