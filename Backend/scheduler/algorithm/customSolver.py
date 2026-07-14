from collections import defaultdict

class SolverFailureException(Exception):
    """Çözücü başarısız olduğunda fırlatılır; içinde failure_reasons sayaçları taşır."""
    def __init__(self, message, failure_reasons=None):
        super().__init__(message)
        self.failure_reasons = failure_reasons or {}

class CustomerSolver:
    def __init__(self, lessons, teachers, rooms, time_slots, constraints):
        self.lessons = lessons
        self.teachers = teachers
        self.rooms = rooms
        self.time_slots = time_slots
        self.constraints = constraints

        self.best_schedule = None # bulunan en iyi program tutar
        self.min_penalty = float('inf') # en düşük ceza puanı
        self.search_steps = 0
        self.max_steps = max(5000, len(self.lessons) * 300)

        #çakışma takibi
        self.class_slot_occupied = defaultdict(dict)
        self.teacher_slot_occupied = defaultdict(dict)
        self.room_slot_occupied = defaultdict(dict)

        self.teacher_weekly_hours = defaultdict(int)
        self.class_day_total_hours = defaultdict(lambda: defaultdict(int)) 

        self.class_course_day_hours = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))

        self.class_course_teacher = {}

        # Her geri adımda nedenini sayıyoruz
        self.failure_reasons = defaultdict(int)


    def solve(self):
        if True:
            unique_days = list(set(i.day for i in self.time_slots))
            for day in unique_days:
               off_count = 0
               for teacher in self.teachers:
                    if isinstance(teacher.off_day, list):
                        if day in teacher.off_day:
                            off_count += 1
                    else:
                        if day == teacher.off_day:
                            off_count += 1
                    
                    total_teachers = len(self.teachers)
                    if total_teachers > 0 and off_count == total_teachers:
                        raise ValueError(f"Hata: Tüm öğretmenler {day} günü izinlidir. Program oluşturulamaz.")
    
        def lesson_priority(lesson):
            qualified_teachers = [t for t in self.teachers if lesson.course.name in t.skills]   #nitekli öğretmenler
            teacher_count = len(qualified_teachers)
        
            unique_days = list(set(slot.day for slot in self.time_slots))
            total_working_days = len(unique_days)
            
            def get_work_days(t):     #öğretmen kaç gün çalışır
                if not t.off_day:
                    return total_working_days
                if isinstance(t.off_day, list):
                    return total_working_days - len(t.off_day)
                return total_working_days - 1
            

            min_teacher_work_days = min((get_work_days(t) for t in qualified_teachers), default=total_working_days)
            
            room_priority = 1 if lesson.course.required_room_type == "normal" else 0
            
            class_total_hours = -lesson.school_class.total_hours()
            
            return (teacher_count, min_teacher_work_days, room_priority, class_total_hours)


        self.lessons.sort(key=lesson_priority)

        class_course_pairs = {}
        class_course_hours = {}
        for lesson in self.lessons:
            pair = (lesson.school_class.name, lesson.course.name)
            class_course_hours[pair] = class_course_hours.get(pair, 0) + 1
            if pair not in class_course_pairs:
                candidates = [t for t in self.teachers if lesson.course.name in t.skills]
                class_course_pairs[pair] = candidates

        pairs_list = list(class_course_pairs.keys())
        unique_days = list(set(slot.day for slot in self.time_slots))
        max_hour = max((slot.hour for slot in self.time_slots), default=8)
        lunch_deducted = 1 if (self.constraints.lunch_break_enabled and max_hour > 5) else 0
        effective_daily_hours = max_hour - lunch_deducted

        teacher_available_days = {}
        for t in self.teachers:
            if not self.constraints.teacher_off_day or not t.off_day:
                off_count = 0
            elif isinstance(t.off_day, list):
                off_count = len([d for d in t.off_day if d in unique_days])
            else:
                off_count = 1 if t.off_day in unique_days else 0
            teacher_available_days[t.name] = max(0, len(unique_days) - off_count)

        def assign_teachers(idx, current_assignment, teacher_load):
            """Her (sınıf,ders) çiftine sırayla öğretmen atayan fonksiyon."""
            if idx == len(pairs_list):
                yield dict(current_assignment)
                return
            pair = pairs_list[idx]
            candidates = class_course_pairs[pair]
            pair_hours = class_course_hours[pair]
            
            sorted_candidates = sorted(candidates, key=lambda t: teacher_load[t.name])
            for teacher in sorted_candidates:
                t_available_days = teacher_available_days.get(teacher.name, len(unique_days))
                t_capacity = t_available_days * effective_daily_hours
                
                if teacher_load[teacher.name] + pair_hours > t_capacity:
                    continue  
                    
                current_assignment[pair] = teacher.name
                teacher_load[teacher.name] += pair_hours
                
                yield from assign_teachers(idx + 1, current_assignment, teacher_load)
                
                teacher_load[teacher.name] -= pair_hours
                del current_assignment[pair]

        
        unique_days_sorted = sorted(list(set(slot.day for slot in self.time_slots)))
        max_hour = max((slot.hour for slot in self.time_slots), default=8)
        slot_lookup = {(slot.day, slot.hour): slot for slot in self.time_slots}

        ordered_slots = []
        for hour in range(1, max_hour + 1):
            for day in unique_days_sorted:
                slot = slot_lookup.get((day, hour))
                if slot:
                    ordered_slots.append(slot)

    
        teacher_load_init = {t.name: 0 for t in self.teachers}
        generator = assign_teachers(0, {}, teacher_load_init)
        
        for assignment_idx, pre_assignment in enumerate(generator):
            if assignment_idx >= 50:
                break
                
            self.class_course_teacher = pre_assignment


            self.lesson_teachers = []
            self.lesson_rooms = []
            for lesson in self.lessons:
                pair = (lesson.school_class.name, lesson.course.name)
                assigned_teacher_name = self.class_course_teacher.get(pair)
                if assigned_teacher_name:
                    t_list = [t for t in self.teachers if t.name == assigned_teacher_name]
                else:
                    t_list = [t for t in self.teachers if lesson.course.name in t.skills]
                self.lesson_teachers.append(t_list)
                self.lesson_rooms.append([r for r in self.rooms if r.room_type == lesson.course.required_room_type])

            self.search_steps = 0
            self.class_slot_occupied = defaultdict(dict)
            self.teacher_slot_occupied = defaultdict(dict)
            self.room_slot_occupied = defaultdict(dict)
            self.teacher_weekly_hours = defaultdict(int)
            self.class_day_total_hours = defaultdict(lambda: defaultdict(int))
            self.class_course_day_hours = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
            self.best_schedule = None
            self.min_penalty = float('inf')

            
            class_course_repeat_counters = defaultdict(int)
            unique_courses = sorted(list(set(l.course.name for l in self.lessons)))
            
            lesson_opts = []
            for i, lesson in enumerate(self.lessons):
                cls_name = lesson.school_class.name
                c_name = lesson.course.name
                
                # Sınıf bazında dersin kaçıncı kez tekrarlandığı
                repeat_idx = class_course_repeat_counters[(cls_name, c_name)]
                class_course_repeat_counters[(cls_name, c_name)] += 1
                
                # Dersin matristeki sırası (homojen dağılım için)
                course_idx = unique_courses.index(c_name) if c_name in unique_courses else 0
                
                valid_teachers = self.lesson_teachers[i]
                options = 0
                for slot in ordered_slots:
                    if self.constraints.lunch_break_enabled and self.constraints.daily_hours > 5 and slot.hour == 4:
                        continue
                    teacher_ok = False
                    for t in valid_teachers:
                        if self.constraints.teacher_off_day and not t.is_available_on(slot.day):
                            continue
                        teacher_ok = True
                        break
                    if teacher_ok:
                        options += 1
                
                # Sıralama önceliği:
                # 1. Seçenek sayısı az olan (options)
                # 2. Sınıfın toplam ders saati çok olan (-total_hours)
                # 3. Dersin kaçıncı tekrar saati olduğu (repeat_idx)
                # 4. Ders branş indeksi (course_idx)
                # 5. Sınıf adı (cls_name)
                # 6. Orijinal indeks (i)
                lesson_opts.append((options, -lesson.school_class.total_hours(), repeat_idx, course_idx, cls_name, i))

            orig_lessons = list(self.lessons)
            orig_teachers = list(self.lesson_teachers)
            orig_rooms = list(self.lesson_rooms)

            lesson_opts.sort()

            # Listeleri yeni sıralamaya göre yeniden oluşturdum
            sorted_lessons = []
            sorted_teachers = []
            sorted_rooms = []
            for item in lesson_opts:
                old_idx = item[5]
                sorted_lessons.append(orig_lessons[old_idx])
                sorted_teachers.append(orig_teachers[old_idx])
                sorted_rooms.append(orig_rooms[old_idx])

            self.lessons = sorted_lessons
            self.lesson_teachers = sorted_teachers
            self.lesson_rooms = sorted_rooms

            current_assignment = [None] * len(self.lessons)
            success = self._backtrack(0, 0, current_assignment, ordered_slots)
            
            if success and self.best_schedule:
                return self.best_schedule
                
            self.lessons = orig_lessons

        
        raise SolverFailureException(
            "Ders programı oluşturulamadı! Öğretmenlerin izin günleri ile sınıfların ders saatleri çakışıyor olabilir. "
            "Lütfen ders saatlerini veya öğretmen izin günlerini azaltmayı deneyin.",
            failure_reasons=dict(self.failure_reasons)
        )    


    def _backtrack(self, idx, current_penalty, assignment, ordered_slots):
        self.search_steps += 1
        if self.search_steps > self.max_steps:
            return False 

        if idx == len(self.lessons):
            if current_penalty < self.min_penalty:
                self.min_penalty = current_penalty
                self.best_schedule = list(assignment)
            return True  

        lesson = self.lessons[idx]
        valid_teachers = self.lesson_teachers[idx]
        valid_rooms = self.lesson_rooms[idx]

        for slot in ordered_slots:
            
            if self.constraints.lunch_break_enabled and self.constraints.daily_hours > 5 and slot.hour == 4:
                self.failure_reasons["lunch_break"] += 1
                continue
            if self.class_slot_occupied[lesson.school_class.name].get(slot):
                self.failure_reasons["class_busy"] += 1
                continue

            for teacher in valid_teachers:
                if self.constraints.teacher_off_day and not teacher.is_available_on(slot.day):
                    self.failure_reasons["teacher_off_day"] += 1
                    continue
                if self.teacher_slot_occupied[teacher.name].get(slot):
                    self.failure_reasons["teacher_busy"] += 1
                    continue

                # KISIT: Aynı Dersin Aynı Güne Yığılması (Maksimum ardışık saat limitine göre sınırlandırılır)
                if self.constraints.consecutive_hours_mode != 'disabled':
                    if len(self.class_course_day_hours[lesson.school_class.name][lesson.course.name][slot.day]) >= self.constraints.max_consecutive_hours:
                        self.failure_reasons["consecutive_limit"] += 1
                        continue

                # Oda Seçimi: Sadece ilk boş olan odayı seç ve dallanmayı kır! (Oda dallanmasını engelleyerek milyarlarca adımı önler)
                found_room = None
                for room in valid_rooms:
                    if not self.room_slot_occupied[room.name].get(slot):
                        found_room = room
                        break

                if not found_room:
                    self.failure_reasons["no_room"] += 1
                    continue  

                room = found_room

                # ARDIŞIK DERS VE CEZA HESAPLAMA
                assigned_hours = self.class_course_day_hours[lesson.school_class.name][lesson.course.name][slot.day]
                assigned_hours.append(slot.hour)
                
                max_consec = self._calculate_max_consecutive(assigned_hours)
                
                # Ardışık ders katı kısıt modundaysa
                if self.constraints.consecutive_hours_mode == 'hard' and max_consec > self.constraints.max_consecutive_hours:
                    assigned_hours.pop()
                    self.failure_reasons["consecutive_hard"] += 1
                    continue
                
                # Esnek moddaysak ceza puanını hesaplıyoruz
                penalty_diff = 0
                if self.constraints.consecutive_hours_mode == 'soft':
                    old_penalty = self._get_consec_penalty(assigned_hours[:-1])
                    new_penalty = self._get_consec_penalty(assigned_hours)
                    penalty_diff = new_penalty - old_penalty

                if current_penalty + penalty_diff >= self.min_penalty:
                    assigned_hours.pop()
                    self.failure_reasons["pruned"] += 1
                    continue


                self.class_slot_occupied[lesson.school_class.name][slot] = True
                self.teacher_slot_occupied[teacher.name][slot] = True
                self.room_slot_occupied[room.name][slot] = True
                self.teacher_weekly_hours[teacher.name] += 1
                self.class_day_total_hours[lesson.school_class.name][slot.day] += 1
                
                assignment[idx] = (lesson, slot, teacher, room)

                
                if self._backtrack(idx + 1, current_penalty + penalty_diff, assignment, ordered_slots):
                    return True

                #atamayı geri al
                self.class_slot_occupied[lesson.school_class.name][slot] = False
                self.teacher_slot_occupied[teacher.name][slot] = False
                self.room_slot_occupied[room.name][slot] = False
                self.teacher_weekly_hours[teacher.name] -= 1
                self.class_day_total_hours[lesson.school_class.name][slot.day] -= 1
                
                assigned_hours.pop()
                assignment[idx] = None

        return False  
    

    def _calculate_max_consecutive(self, hours):
        """Listedeki saatlerin maksimum kaç saat ardışık olduğunu hesaplar."""
        if not hours: return 0
        sorted_h = sorted(hours)
        max_c = 0
        curr_c = 0
        prev = None
        for h in sorted_h:
            if prev is None: curr_c = 1
            elif h == prev + 1: curr_c += 1
            else:
                max_c = max(max_c, curr_c)
                curr_c = 1
            prev = h
        return max(max_c, curr_c)

    def _get_consec_penalty(self, hours):
        """Ardışık saat aşımından gelen ceza puanını hesaplar."""
        max_c = self._calculate_max_consecutive(hours)
        limit = self.constraints.max_consecutive_hours
        if max_c > limit:
            return (max_c - limit) * self.constraints.consecutive_hours_penalty
        return 0
