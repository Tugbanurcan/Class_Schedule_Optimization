from django.db import models

class Course(models.Model):
    name = models.CharField(max_length=100, unique=True)
    required_room_type = models.CharField(max_length=50, default='normal')

    def __str__(self):
        return self.name

class Teacher(models.Model):
    name = models.CharField(max_length=100, unique=True)
    skills = models.JSONField(default=list)    
    off_days = models.JSONField(default=list)  
    max_weekly_hours = models.IntegerField(default=20) 
    allowed_classes = models.JSONField(default=list, blank=True) 
    def __str__(self):
        return self.name

class Room(models.Model):
    name = models.CharField(max_length=50, unique=True)
    room_type = models.CharField(max_length=50, default='normal')

    def __str__(self):
        return self.name

class SchoolClass(models.Model):
    name = models.CharField(max_length=50, unique=True)
    requirements = models.JSONField(default=dict) 

    def __str__(self):
        return self.name

class ConstraintConfig(models.Model):
    teacher_conflict = models.BooleanField(default=True)
    class_conflict = models.BooleanField(default=True)
    room_conflict = models.BooleanField(default=True)
    lab_requirement = models.BooleanField(default=True)
    teacher_off_day = models.BooleanField(default=True)
    no_all_teachers_same_day_off = models.BooleanField(default=True)
    
   
    teacher_max_hours_check = models.BooleanField(default=True)      
    teacher_class_check = models.BooleanField(default=True)          
    prevent_course_piling = models.BooleanField(default=True)        
    lunch_break_enabled = models.BooleanField(default=True)          
    max_daily_hours_enabled = models.BooleanField(default=True)      
    max_daily_hours_limit = models.IntegerField(default=6)
    
        
    daily_hours = models.IntegerField(default=8) 
    working_days = models.JSONField(default=list) 
    
    max_consecutive_hours = models.IntegerField(default=4)
    consecutive_hours_mode = models.CharField(
        max_length=20, 
        default='soft',
        choices=[('disabled', 'Pasif'), ('soft', 'Esnek Kısıt'), ('hard', 'Katı Kısıt')]
    )
    consecutive_hours_penalty = models.IntegerField(default=10)

    custom_constraints = models.JSONField(default=dict, blank=True)

    def __str__(self):
        return "Kısıt Ayarları"

class Schedule(models.Model):
    name = models.CharField(max_length=100, default="Ders Programı")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.created_at.strftime('%Y-%m-%d %H:%M')}"

class ScheduleEntry(models.Model):
    schedule = models.ForeignKey(Schedule, on_delete=models.CASCADE, related_name='entries')
    school_class = models.ForeignKey(SchoolClass, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)
    room = models.ForeignKey(Room, on_delete=models.CASCADE)
    day = models.CharField(max_length=20)  
    hour = models.IntegerField()            

    def __str__(self):
        return f"{self.school_class.name} - {self.course.name} ({self.day} - Saat {self.hour})"
