from enum import Enum

# =============================================================================
# NODE NAMES AND SERVICES
# =============================================================================


class NonService(str, Enum):
    FALLBACK = "fallback"
    GENERATE_RESPONSE = "generate_response"
    MERGE_RESULTS = "merge_results"

    @property
    def description(self) -> str:
        descriptions = {
            "fallback": "Fallback node for redirecting to human escalation",
            "generate_response": "Generate a response to the user",
            "merge_results": "Merge the results from the services",
        }
        return descriptions.get(self.value, "")


class Classification(str, Enum):
    INTENT = "intent"
    SERVICE = "service"

    @property
    def description(self) -> str:
        descriptions = {
            "intent": "The intent of the user",
            "service": "The service to use",
        }
        return descriptions.get(self.value, "")


class Service(str, Enum):
    FAQ = "faq"
    CV_REVIEW = "cv_review"
    COURSE_TO_CAREER = "course_to_career"
    CAREER_CONSULTANT = "consultant"

    @property
    def description(self) -> str:
        descriptions = {
            "faq": "General career FAQ questions",
            "cv_review": "CV or resume review requests",
            "course_to_career": "Mapping between courses and career paths",
            "consultant": "Appointment booking, career advisor support, or career tracking",
        }
        return descriptions.get(self.value, "")


class Intent(str, Enum):
    CAREER_RELATED = "career_related"
    CHITCHAT = "chitchat"
    OFF_TOPIC = "off_topic"
    URGENT = "urgent"
    AGGRESSIVE = "aggressive"

    @property
    def description(self) -> str:
        descriptions = {
            "career_related": "Questions about careers, jobs, skills, CVs, interviews, courses",
            "chitchat": "Small talk, greetings, casual conversation",
            "off_topic": "Not related to career (e.g., food, politics, academics)",
            "urgent": "Emergency, crisis, or requires immediate human support",
            "aggressive": "Abusive, offensive, or hostile language",
        }
        return descriptions.get(self.value, "")


# =============================================================================
# COLLECTIONS
# =============================================================================


class Collection(str, Enum):
    FAQ = "faq"
    COURSE = "course"
    RESUME = "resume"
    CONSULTANT = "consultant"


# =============================================================================
# CONSTANTS
# =============================================================================

CONFIDENCE_THRESHOLD = 0.8
