from django.contrib import admin
from .models import Course, Teacher, Room, SchoolClass, ConstraintConfig, Schedule, ScheduleEntry

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('name', 'required_room_type')

@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ('name', 'skills', 'off_days', 'max_weekly_hours', 'allowed_classes')

@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('name', 'room_type')

@admin.register(SchoolClass)
class SchoolClassAdmin(admin.ModelAdmin):
    list_display = ('name', 'requirements')

@admin.register(ConstraintConfig)
class ConstraintConfigAdmin(admin.ModelAdmin):
    list_display = ('id', 'teacher_max_hours_check', 'teacher_class_check', 'lunch_break_enabled', 'max_daily_hours_enabled', 'consecutive_hours_mode')

class ScheduleEntryInline(admin.TabularInline):
    model = ScheduleEntry
    extra = 0

@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_at')
    inlines = [ScheduleEntryInline]
