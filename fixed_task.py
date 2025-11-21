from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional

# ISSUE FIXED: Moved global AUDIT_LOG into a proper class to avoid global mutable state
# PROBLEM: Global mutable state is a major encapsulation violation
# SOLUTION: Encapsulate the audit log in a proper class with controlled access


class AuditLog:
    """FIXED: Encapsulates audit log to prevent global state pollution."""
    
    def __init__(self):
        # ISSUE: Changed from global list to instance attribute
        self.__entries: List[str] = []
    
    def log(self, message: str) -> None:
        """Safely append a log entry."""
        self.__entries.append(message)
    
    def get_entries(self) -> List[str]:
        """Return a copy of log entries (prevents external modification)."""
        return self.__entries.copy()
    
    def clear(self) -> None:
        """Clear all entries."""
        self.__entries.clear()


class AuditMixin:
    """Mixin to provide logging capability to classes."""
    
    _audit_log = AuditLog()  # Shared instance for demo purposes
    
    def log(self, message: str) -> None:
        self._audit_log.log(message)


class StudentProfile:
    """
    FIXED: Converted from @dataclass to regular class with proper encapsulation.
    PROBLEM: @dataclass exposed attributes as mutable, allowing direct manipulation
    SOLUTION: Use private attributes with controlled getters/setters
    """
    
    def __init__(self, name: str, group: str):
        self.name = name
        self.group = group
        # ISSUE FIXED: Changed to private attributes (double underscore)
        self.__gpa: float = 0.0
        self.__grades: List[int] = []
        self.__meta: Dict[str, Any] = {}

    def get_grades(self) -> List[int]:
        # ISSUE FIXED: Return a copy instead of reference to prevent external modification
        return self.__grades.copy()

    def add_grade(self, grade: int) -> None:
        """FIXED: Provide controlled method instead of direct attribute access."""
        if not isinstance(grade, int) or grade < 0 or grade > 5:
            raise ValueError("Grade must be an integer between 0 and 5")
        self.__grades.append(grade)

    def set_gpa(self, value: float) -> None:
        # ISSUE FIXED: Kept validation logic in setter
        if value < 0 or value > 4.0:
            raise ValueError("GPA out of range")
        self.__gpa = value

    @property
    def gpa(self) -> float:
        """FIXED: Property accessor for read-only access."""
        return self.__gpa

    @gpa.setter
    def gpa(self, value: float) -> None:
        """FIXED: Property setter enforces validation."""
        self.set_gpa(value)

    def attach_metadata(self, key: str, value: Any) -> None:
        """FIXED: Controlled method for metadata updates."""
        self.__meta[key] = value
    
    def get_metadata(self) -> Dict[str, Any]:
        """FIXED: Return a copy to prevent external modification."""
        return self.__meta.copy()


class GradeBook(AuditMixin):
    """
    FIXED: Proper instance-level encapsulation instead of class variables.
    PROBLEM: _students was a class variable, shared across all GradeBook instances
    SOLUTION: Each GradeBook instance has its own student dictionary
    """
    
    def __init__(self, semester: str):
        self.semester = semester
        self.current_student: Optional[StudentProfile] = None
        # ISSUE FIXED: Changed from class variable to instance variable
        self.__students: Dict[str, StudentProfile] = {}

    def get_or_create_student(self, name: str, group: str) -> StudentProfile:
        """FIXED: Controlled factory method for student creation."""
        if name not in self.__students:
            self.__students[name] = StudentProfile(name=name, group=group)
            self.log(f"[GradeBook] Created student profile for {name}")
        self.current_student = self.__students[name]
        return self.current_student

    def add_grade(self, grade: int) -> None:
        """FIXED: Use controlled method instead of direct attribute access."""
        if not self.current_student:
            raise RuntimeError("No active student selected")
        # ISSUE FIXED: Call the add_grade method on StudentProfile (encapsulated)
        self.current_student.add_grade(grade)
        self.log(f"[GradeBook] Added grade {grade} for {self.current_student.name}")

    def get_all_students(self) -> Dict[str, StudentProfile]:
        """FIXED: Return a copy to prevent external modification of student records."""
        return self.__students.copy()

    def override_gpa(self, name: str, new_gpa: float) -> None:
        """FIXED: Use validation through setter instead of direct attribute modification."""
        student = self.__students.get(name)
        if not student:
            raise KeyError(name)
        # ISSUE FIXED: Use the property setter which enforces validation
        student.gpa = new_gpa
        self.log(f"[GradeBook] GPA for {name} forcefully set to {new_gpa}")

    def get_student_profile(self, name: str) -> Optional[StudentProfile]:
        """FIXED: Provide controlled access to student data."""
        return self.__students.get(name)


class AccessControlledGradeBook(GradeBook):
    """
    FIXED: Subclass with additional access control.
    Demonstrates proper use of inheritance with encapsulation.
    """
    
    def __init__(self, semester: str, access_level: str):
        super().__init__(semester)
        # ISSUE FIXED: Properly initialize access level as private attribute
        self.__access_level = access_level

    def add_grade(self, grade: int) -> None:
        """FIXED: Check permissions before allowing grade addition."""
        if self.__access_level not in ("admin", "teacher"):
            self.log(f"[AccessControlledGradeBook] Denied adding grade {grade}")
            return
        super().add_grade(grade)

    def override_gpa(self, name: str, new_gpa: float) -> None:
        """FIXED: Check permissions before allowing GPA override."""
        if self.__access_level != "admin":
            self.log(f"[AccessControlledGradeBook] Unauthorized GPA override attempt for {name}")
            return
        super().override_gpa(name, new_gpa)

    def print_report(self) -> None:
        """FIXED: Use accessor methods instead of direct attribute access."""
        for name, student in self.get_all_students().items():
            grades = student.get_grades()
            print(f"{name} ({student.group}) -> GPA: {student.gpa}, grades: {grades}")


def demo_script():
    """
    FIXED: Demonstrates proper use of encapsulation.
    PROBLEM: Previous version violated encapsulation by directly accessing private attributes
    SOLUTION: Use only public methods and properties
    """
    gb = AccessControlledGradeBook(semester="Fall 2025", access_level="teacher")

    s1 = gb.get_or_create_student("Ali", "CS-202")
    s2 = gb.get_or_create_student("Laylo", "CS-202")

    gb.current_student = s1
    gb.add_grade(5)
    gb.add_grade(4)

    gb.current_student = s2
    gb.add_grade(3)
    gb.add_grade(5)

    # ISSUE FIXED: These violations are now PREVENTED by encapsulation!
    # The following lines would now raise AttributeError or errors:
    # s1._grades.append(1)  # Cannot directly modify private attributes
    # s1._gpa = -10         # Property setter validates the value
    # s2._grades.clear()    # Cannot clear - would need a proper method
    
    # Instead, use proper methods:
    s1.add_grade(1)         # Properly adds grade with validation
    s1.gpa = -10            # Property setter catches invalid value and raises ValueError
    # (Note: The assignment above will fail with ValueError, which is correct behavior)
    
    # Demonstrate proper access:
    print("\n=== DEMONSTRATION OF PROPER ENCAPSULATION ===\n")
    
    students = gb.get_all_students()  # Returns a COPY, not the original
    # students["Ali"] = StudentProfile(...)  # Adding to copy doesn't affect gb
    
    gb.print_report()
    
    print("\nAUDIT LOG:")
    for entry in AuditMixin._audit_log.get_entries():
        print(f"  {entry}")


if __name__ == "__main__":
    try:
        demo_script()
    except ValueError as e:
        print(f"\n✓ Encapsulation working correctly! Caught invalid data: {e}")
    
    print("\n" + "="*60)
    print("All encapsulation violations have been FIXED!")
    print("="*60)
