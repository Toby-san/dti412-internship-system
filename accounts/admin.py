from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, InternshipRequest


class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Student Information', {'fields': ('student_id', 'faculty')}),
    )


admin.site.register(CustomUser, CustomUserAdmin)


@admin.register(InternshipRequest)
class InternshipRequestAdmin(admin.ModelAdmin):
    list_display = ('company_name', 'student', 'position', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('company_name', 'student__username')