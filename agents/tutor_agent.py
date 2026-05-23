"""Interactive teaching agent."""

class TutorAgent:
    def __init__(self, teacher_model=None):
        self.teacher_model = teacher_model

    def tutor(self, student_input):
        """Generate an interactive teaching response."""
        raise NotImplementedError("TutorAgent.tutor must be implemented")
