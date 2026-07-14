from django.db import transaction

from .algorithm.customSolver import CustomerSolver
from .dataclasses import (
    Lesson as DCLesson,
    TimeSlot as DCTimeSlot,
    Teacher as DCTeacher,
    Room as DCRoom,
    Course as DCCourse,
    SchoolClass as DCSchoolClass,
)
from .models import Teacher, Course, Room, SchoolClass, ConstraintConfig, Schedule, ScheduleEntry


class ScheduleGenerationService:
    @staticmethod
    def generate(data):
        should_update_db = bool(data.get("courses") or data.get("teachers"))

        with transaction.atomic():
            if should_update_db:
                ScheduleGenerationService._replace_database_input(data)

            constraints_obj = ConstraintConfig.objects.first()
            if not constraints_obj:
                raise ValueError(
                    "Veritabanında kısıt yapılandırması bulunamadı! Lütfen veri girişi panelinden verileri kaydedin."
                )

            daily_hours = constraints_obj.daily_hours
            working_days = constraints_obj.working_days

            db_courses = {
                c.name: DCCourse(name=c.name, required_room_type=c.required_room_type)
                for c in Course.objects.all()
            }

            db_teachers = {
                t.name: DCTeacher(
                    name=t.name,
                    skills=t.skills,
                    off_day=t.off_days,
                    max_weekly_hours=t.max_weekly_hours,
                    allowed_classes=t.allowed_classes,
                )
                for t in Teacher.objects.all()
            }

            db_rooms = {r.name: DCRoom(name=r.name, room_type=r.room_type) for r in Room.objects.all()}
            db_classes = {
                sc.name: DCSchoolClass(name=sc.name, requirements=sc.requirements)
                for sc in SchoolClass.objects.all()
            }

            time_slots = [DCTimeSlot(day=d, hour=h) for d in working_days for h in range(1, daily_hours + 1)]

            lessons = []
            for sc in db_classes.values():
                for course_name, hours in sc.requirements.items():
                    if course_name in db_courses:
                        try:
                            int_hours = int(hours or 0)
                        except (ValueError, TypeError):
                            int_hours = 0
                        for _ in range(int_hours):
                            lessons.append(DCLesson(school_class=sc, course=db_courses[course_name]))

            ScheduleGenerationService._prevalidate(
                constraints_obj=constraints_obj,
                working_days=working_days,
                daily_hours=daily_hours,
                db_courses=db_courses,
                db_teachers=db_teachers,
                db_classes=db_classes,
            )

            solver = CustomerSolver(
                lessons=lessons,
                teachers=list(db_teachers.values()),
                rooms=list(db_rooms.values()),
                time_slots=time_slots,
                constraints=constraints_obj,
            )

            solution = solver.solve()

            if solution is None:
                raise ValueError("Çözücü geçersiz sonuç döndürdü. Lütfen tekrar deneyin.")

            new_schedule = Schedule.objects.create(name="Dinamik Ders Programı")

            for dc_lesson, dc_slot, dc_teacher, dc_room in solution:
                db_class_obj = SchoolClass.objects.get(name=dc_lesson.school_class.name)
                db_course_obj = Course.objects.get(name=dc_lesson.course.name)
                db_teacher_obj = Teacher.objects.get(name=dc_teacher.name)
                db_room_obj = Room.objects.get(name=dc_room.name)

                ScheduleEntry.objects.create(
                    schedule=new_schedule,
                    school_class=db_class_obj,
                    course=db_course_obj,
                    teacher=db_teacher_obj,
                    room=db_room_obj,
                    day=dc_slot.day,
                    hour=dc_slot.hour,
                )

            result = []
            for entry in new_schedule.entries.all():
                result.append(
                    {
                        "course": entry.course.name,
                        "teacher": entry.teacher.name,
                        "room": entry.room.name,
                        "day": entry.day,
                        "time": f"{entry.day} - Saat {entry.hour}",
                        "class": entry.school_class.name,
                    }
                )

            return {
                "success": True,
                "message": "Ders programı başarıyla oluşturuldu ve veritabanına kaydedildi.",
                "schedule": result,
            }

    @staticmethod
    def _replace_database_input(data):
        Course.objects.all().delete()
        Teacher.objects.all().delete()
        Room.objects.all().delete()
        SchoolClass.objects.all().delete()
        ConstraintConfig.objects.all().delete()
        Schedule.objects.all().delete()

        for c in data.get("courses", []):
            Course.objects.create(
                name=c["name"],
                required_room_type="laboratuvar" if c.get("is_lab_required") else "normal",
            )

        for t in data.get("teachers", []):
            try:
                max_wh = int(t.get("max_weekly_hours") or 20)
            except (ValueError, TypeError):
                max_wh = 20

            Teacher.objects.create(
                name=t["name"],
                skills=t["skills"],
                off_days=t.get("off_day", []),
                max_weekly_hours=max_wh,
                allowed_classes=t.get("allowed_classes", []),
            )

        rooms_data = data.get("rooms", {})
        try:
            lab_count = int(rooms_data.get("lab_count") or 0)
        except (ValueError, TypeError):
            lab_count = 0
        try:
            class_count = int(rooms_data.get("class_count") or 0)
        except (ValueError, TypeError):
            class_count = 0

        for i in range(1, lab_count + 1):
            Room.objects.create(name=f"Lab {i}", room_type="laboratuvar")
        for i in range(1, class_count + 1):
            Room.objects.create(name=f"Sınıf {i}", room_type="normal")

        for sc in data.get("classes", []):
            cleaned_reqs = {}
            for course_name, hours in sc.get("requirements", {}).items():
                try:
                    cleaned_reqs[course_name] = int(hours or 0)
                except (ValueError, TypeError):
                    cleaned_reqs[course_name] = 0
            SchoolClass.objects.create(name=sc["name"], requirements=cleaned_reqs)

        cons_data = data.get("constraints", {})
        try:
            daily_hours = int(data.get("daily_hours") or 8)
        except (ValueError, TypeError):
            daily_hours = 8
        try:
            working_days = data.get("working_days", ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma"])
        except Exception:
            working_days = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma"]

        try:
            max_consec = int(cons_data.get("max_consecutive_hours") or 4)
        except (ValueError, TypeError):
            max_consec = 4
        try:
            consec_penalty = int(cons_data.get("consecutive_hours_penalty") or 10)
        except (ValueError, TypeError):
            consec_penalty = 10
        try:
            max_daily_lim = int(cons_data.get("max_daily_hours_limit") or 6)
        except (ValueError, TypeError):
            max_daily_lim = 6

        ConstraintConfig.objects.create(
            teacher_conflict=cons_data.get("teacher_conflict", True),
            class_conflict=cons_data.get("class_conflict", True),
            room_conflict=cons_data.get("room_conflict", True),
            lab_requirement=cons_data.get("lab_requirement", True),
            teacher_off_day=cons_data.get("teacher_off_day", True),
            no_all_teachers_same_day_off=cons_data.get("no_all_teachers_same_day_off", True),
            teacher_max_hours_check=cons_data.get("teacher_max_hours_check", True),
            teacher_class_check=cons_data.get("teacher_class_check", True),
            prevent_course_piling=cons_data.get("prevent_course_piling", True),
            lunch_break_enabled=cons_data.get("lunch_break_enabled", True),
            max_daily_hours_enabled=cons_data.get("max_daily_hours_enabled", True),
            max_daily_hours_limit=max_daily_lim,
            daily_hours=daily_hours,
            working_days=working_days,
            max_consecutive_hours=max_consec,
            consecutive_hours_mode=cons_data.get("consecutive_hours_mode", "soft"),
            consecutive_hours_penalty=consec_penalty,
        )

    @staticmethod
    def _prevalidate(constraints_obj, working_days, daily_hours, db_courses, db_teachers, db_classes):
        total_working_days = len(working_days)
        effective_daily_hours = daily_hours - (1 if (constraints_obj.lunch_break_enabled and daily_hours > 5) else 0)
        max_class_slots = total_working_days * effective_daily_hours

        for sc in db_classes.values():
            class_required_hours = sum(int(h or 0) for h in sc.requirements.values())
            if class_required_hours > max_class_slots:
                raise ValueError(
                    f"'{sc.name}' sınıfının toplam haftalık ders saati ({class_required_hours}), "
                    f"kullanılabilir maksimum haftalık limit olan {max_class_slots} saati aşıyor! "
                    f"Öneri: Bu sınıfın derslerini azaltın veya günlük ders saatini artırın."
                )

        for course_name in db_courses.keys():
            required_hours = sum(int(sc.requirements.get(course_name) or 0) for sc in db_classes.values())
            if required_hours == 0:
                continue

            qualified_teachers = [t for t in db_teachers.values() if course_name in t.skills]
            if not qualified_teachers:
                raise ValueError(
                    f"'{course_name}' dersini verebilecek hiçbir öğretmen tanımlanmamış! "
                    f"Lütfen en az bir öğretmene bu dersin uzmanlığını tanımlayın."
                )

            total_capacity = 0
            for t in qualified_teachers:
                if constraints_obj.teacher_off_day:
                    active_off_days = [d for d in t.off_day if d in working_days]
                    available_days = total_working_days - len(active_off_days)
                else:
                    available_days = total_working_days

                total_capacity += available_days * effective_daily_hours

            if required_hours > total_capacity:
                raise ValueError(
                    f"'{course_name}' branşındaki öğretmenlerin izin günleri çok fazla veya öğretmen sayısı yetersiz! "
                    f"Sınıfların toplam talebi {required_hours} saat iken, öğretmenlerin verebileceği maksimum kapasite {total_capacity} saattir. "
                    f"Ders programının oluşturulması matematiksel olarak imkansızdır!"
                )

        teacher_sole_demands = {t.name: 0 for t in db_teachers.values()}
        for course_name in db_courses.keys():
            required_hours = sum(int(sc.requirements.get(course_name) or 0) for sc in db_classes.values())
            if required_hours == 0:
                continue

            qualified_teachers = [t for t in db_teachers.values() if course_name in t.skills]
            if len(qualified_teachers) == 1:
                teacher_sole_demands[qualified_teachers[0].name] += required_hours

        for t in db_teachers.values():
            if constraints_obj.teacher_off_day:
                active_off_days = [d for d in t.off_day if d in working_days]
                available_days = total_working_days - len(active_off_days)
            else:
                available_days = total_working_days

            t_capacity = available_days * effective_daily_hours
            sole_demand = teacher_sole_demands[t.name]
            if sole_demand > t_capacity:
                off_day_info = f" (İzin günleri: {', '.join(t.off_day)})" if (constraints_obj.teacher_off_day and t.off_day) else ""
                raise ValueError(
                    f"'{t.name}' öğretmenine uzman olduğu branşlardan (tek yetkili olduğu derslerden) dolayı "
                    f"toplamda en az {sole_demand} saat ders yükü düşüyor! "
                    f"Ancak öğretmen izin kısıtlamaları{off_day_info} nedeniyle öğretmenin maksimum ders verebileceği net kapasite {t_capacity} saattir. "
                    f"Ders programının oluşturulması matematiksel olarak imkansızdır! "
                    f"Öneri: Bu öğretmen üzerindeki ders saat yükünü azaltın veya yeni bir öğretmen ekleyerek branşı paylaşın."
                )