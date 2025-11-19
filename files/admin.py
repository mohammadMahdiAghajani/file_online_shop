from django.contrib import admin

from .models import Category, File, FileAttachment, FileImage, FileReview, Tag


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'created_at')
    prepopulated_fields = {'slug': ('name',)}


class FileImageInline(admin.TabularInline):
    model = FileImage
    extra = 1
    fields = ('image', 'alt_text')


class FileAttachmentInline(admin.TabularInline):
    model = FileAttachment
    extra = 1
    fields = ('title', 'asset', 'is_free')


@admin.register(File)
class FileAdmin(admin.ModelAdmin):
    list_display = ('title', 'seller', 'price', 'status', 'download_count', 'created_at', 'display_categories')
    list_filter = ('status', 'categories', 'created_at')
    search_fields = ('title', 'description', 'seller__username', 'tags__name')
    readonly_fields = ('download_count', 'created_at', 'updated_at')
    filter_horizontal = ('categories', 'tags')
    inlines = [FileImageInline, FileAttachmentInline]

    def display_categories(self, obj):
        return ', '.join(obj.categories.values_list('name', flat=True))

    display_categories.short_description = 'دسته‌بندی‌ها'


@admin.register(FileReview)
class FileReviewAdmin(admin.ModelAdmin):
    list_display = ('file', 'user', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('file__title', 'user__username')


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'created_at')
    search_fields = ('name',)

