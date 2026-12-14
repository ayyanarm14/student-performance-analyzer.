"""models.py - Part 2: functions, lambda/map/filter and OOP."""


def calculate_grade(marks, pass_mark=40):
    """Letter grade from an average mark; below pass_mark is always F."""
    if marks < pass_mark:
        return "F"
    for cutoff, grade in ((80, "A"), (70, "B"), (60, "C"), (50, "D")):
        if marks >= cutoff:
            return grade
    return "E"


def average(*marks):
    """Mean of any number of marks (*args). Returns 0 for no input."""
    return sum(marks) / len(marks) if marks else 0


# lambda + map + filter examples
add_grace = lambda m, grace=5: min(m + grace, 100)


def demo_lambda(marks):
    boosted = list(map(add_grace, marks))
    passed = list(filter(lambda m: m >= 40, marks))
    return boosted, passed


class Student:
    """A student with a private marks dictionary."""

    def __init__(self, student_id, name, department, marks):
        self.student_id = student_id
        self.name = name.strip().title()
        self.department = department
        self._marks = dict(marks)          # private by convention

    def get_marks(self):
        return dict(self._marks)

    def total(self):
        return sum(self._marks.values())

    def average(self):
        return average(*self._marks.values())

    def grade(self):
        return calculate_grade(self.average())

    def get_remark(self):
        return "Passed" if self.grade() != "F" else "Needs improvement"

    def __str__(self):
        return (f"{self.student_id} {self.name} ({self.department}) "
                f"avg={self.average():.1f} grade={self.grade()}")


class TopperStudent(Student):
    """Inherits Student and overrides get_remark() (polymorphism)."""

    def get_remark(self):
        return f"Topper! Outstanding average of {self.average():.1f}"


def build_students(records, topper_cutoff=75, subjects=("Math", "Python", "Statistics", "DBMS", "English")):
    """Create Student / TopperStudent objects from dict records."""
    out = []
    for r in records:
        marks = {s: r[s] for s in subjects}
        cls = TopperStudent if average(*marks.values()) >= topper_cutoff else Student
        out.append(cls(r["Student_ID"], r["Name"], r["Department"], marks))
    return out


if __name__ == "__main__":
    print(calculate_grade(85), calculate_grade(35), calculate_grade(55, pass_mark=50))
    print(average(70, 80, 90))
    print(demo_lambda([30, 60, 98]))
    for s in (Student("S1", " asha ", "CS", {"Math": 60, "Python": 70}),
              TopperStudent("S2", "ravi", "IT", {"Math": 90, "Python": 95})):
        print(s, "->", s.get_remark())
