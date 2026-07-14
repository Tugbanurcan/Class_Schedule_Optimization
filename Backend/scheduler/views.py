from rest_framework.decorators import api_view
from rest_framework.response import Response
from .algorithm.customSolver import SolverFailureException

from .serializers import (
    DatabaseDataResponseSerializer,
    ConstraintConfigSerializer,
    CourseSerializer,
    DEFAULT_CONSTRAINTS,
    GenerateScheduleRequestSerializer,
    SchoolClassSerializer,
    TeacherSerializer,
)

from .models import Teacher, Course, Room, SchoolClass, ConstraintConfig
from .services import ScheduleGenerationService

@api_view(['POST'])
def generate_schedule_view(request):
    try:
        request_serializer = GenerateScheduleRequestSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)
        data = request_serializer.validated_data
        payload = ScheduleGenerationService.generate(data)
        return Response(payload)
    except SolverFailureException:
        return Response({
            "success": False,
            "message": "Ders programı oluşturulamadı.Kısıtlar yada öğretmen izinleri nedeniyle geçerli bir ders programı bulunamadı. Lütfen kısıtları gözden geçirin ve tekrar deneyin."
        }, status=400)
    except ValueError as e:
        return Response({"success": False, "message": str(e)}, status=400)
    except Exception as e:
        return Response({"success": False, "message": f"Sistem hatası oluştu: {str(e)}"}, status=500)


@api_view(['GET'])
def get_database_data(request):
    """Veritabanındaki mevcut kayıtları ve kısıtları JSON formatında getirir"""
    db_teachers = Teacher.objects.all()
    db_courses = Course.objects.all()
    db_rooms = Room.objects.all()
    db_classes = SchoolClass.objects.all()
    db_constraints = ConstraintConfig.objects.first()
    
    constraints_data = ConstraintConfigSerializer(db_constraints).data if db_constraints else DEFAULT_CONSTRAINTS
        
    courses_list = CourseSerializer(db_courses, many=True).data
    teachers_list = TeacherSerializer(db_teachers, many=True).data
    classes_list = SchoolClassSerializer(db_classes, many=True).data
        
    lab_count = 0
    class_count = 0
    for room in db_rooms:
        if room.room_type == "laboratuvar":
            lab_count += 1
        else:
            class_count += 1
            
    data = {
        "courses": courses_list,
        "teachers": teachers_list,
        "classes": classes_list,
        "rooms": {
            "lab_count": lab_count,
            "class_count": class_count
        },
        "daily_hours": db_constraints.daily_hours if db_constraints else 8,
        "working_days": db_constraints.working_days if db_constraints else ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma"],
        "constraints": constraints_data
    }

    response_serializer = DatabaseDataResponseSerializer({
        "success": True,
        "data": data
    })

    return Response(response_serializer.data)

