from dataclasses import dataclass, field
from typing import List, Union

@dataclass
class Teacher:
    name: str
    skills: List[str]
    off_day: Union[str, List[str]]
    max_weekly_hours: int = 20
    allowed_classes: List[str] = field(default_factory=list)

    def can_teach(self, course_name: str) -> bool:
        return course_name in self.skills

    def is_available_on(self, day: str) -> bool:
        if isinstance(self.off_day, list):
            return day not in self.off_day
        return day != self.off_day

    def is_allowed_for_class(self, class_name: str) -> bool:

        if not self.allowed_classes:
            return True
        return class_name in self.allowed_classes

    def __repr__(self):
        return f"Teacher({self.name}, izin={self.off_day})"
    
@dataclass
class Course:
    name: str
    required_room_type: str = 'normal'

@dataclass
class SchoolClass:
    name: str
    requirements: dict

    def total_hours(self) -> int:
        return sum(int(v or 0) for v in self.requirements.values())
    
@dataclass
class Room:
    name: str
    room_type: str = 'normal'
    
    def is_suitable_for(self, course: "Course") -> bool:
        return self.room_type == course.required_room_type

@dataclass(frozen=True)
class TimeSlot:
    day: str
    hour: int

    def __str__(self):
        return f"{self.day} - Saat {self.hour}"
    
@dataclass
class Lesson:
    school_class: SchoolClass
    course: Course

@dataclass
class ScheduleEntry:
    school_class: SchoolClass
    course: Course
    teacher: Teacher
    room: Room
    time_slot: TimeSlot

@dataclass
class Schedule:
    entries: List[ScheduleEntry] = field(default_factory=list)
 
    def add_entry(self, entry: ScheduleEntry):
        self.entries.append(entry)
 
    def remove_entry(self, entry: ScheduleEntry):
        if entry in self.entries:
            self.entries.remove(entry)
 
    def get_by_day(self, day: str) -> List[ScheduleEntry]:
        return [e for e in self.entries if e.time_slot.day == day]
 
    def get_by_class(self, class_name: str) -> List[ScheduleEntry]:
        return [e for e in self.entries if e.school_class.name == class_name]
 
    def get_by_teacher(self, teacher_name: str) -> List[ScheduleEntry]:
        return [e for e in self.entries if e.teacher.name == teacher_name]
 
    def total_assigned(self) -> int:
        return len(self.entries)
