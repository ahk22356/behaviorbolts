from flask_wtf import FlaskForm
from wtforms import (
    DateField,
    FloatField,
    IntegerField,
    SelectField,
    StringField,
    TextAreaField,
    TimeField,
)
from wtforms.validators import DataRequired, Email, NumberRange, Optional


# ---------------------------------------------------------------------------
# Staff
# ---------------------------------------------------------------------------
class StaffForm(FlaskForm):
    first_name = StringField("First Name", validators=[DataRequired()])
    last_name = StringField("Last Name", validators=[DataRequired()])
    credential = SelectField(
        "Credential",
        choices=[("RBT", "RBT"), ("BCaBA", "BCaBA"), ("BCBA", "BCBA"), ("BCBA-D", "BCBA-D")],
        validators=[DataRequired()],
    )
    credential_number = StringField("Credential Number", validators=[DataRequired()])
    credential_expiry = DateField("Credential Expiry", validators=[DataRequired()])
    email = StringField("Email", validators=[DataRequired(), Email()])


# ---------------------------------------------------------------------------
# Client
# ---------------------------------------------------------------------------
class ClientForm(FlaskForm):
    first_name = StringField("First Name", validators=[DataRequired()])
    last_name = StringField("Last Name", validators=[DataRequired()])
    date_of_birth = DateField("Date of Birth", validators=[DataRequired()])
    insurance_id = StringField("Insurance ID", validators=[Optional()])
    diagnosis_codes = StringField("Diagnosis Codes (ICD-10)", validators=[Optional()])
    authorization_number = StringField("Authorization Number", validators=[Optional()])
    authorized_hours_per_week = FloatField(
        "Authorized Hours/Week", validators=[Optional(), NumberRange(min=0)]
    )


# ---------------------------------------------------------------------------
# Supervision Plan
# ---------------------------------------------------------------------------
class SupervisionPlanForm(FlaskForm):
    supervisor_id = SelectField("Supervisor (BCBA)", validators=[DataRequired()])
    rbt_id = SelectField("RBT", validators=[DataRequired()])
    client_id = SelectField("Client", validators=[DataRequired()])
    plan_period_start = DateField("Plan Start Date", validators=[DataRequired()])
    plan_period_end = DateField("Plan End Date", validators=[DataRequired()])
    supervision_frequency = SelectField(
        "Supervision Frequency",
        choices=[
            ("Weekly", "Weekly"),
            ("Biweekly", "Biweekly"),
            ("Monthly", "Monthly"),
        ],
        validators=[DataRequired()],
    )
    min_supervision_percent = FloatField(
        "Minimum Supervision %",
        default=5.0,
        validators=[DataRequired(), NumberRange(min=1, max=100)],
    )
    goals = TextAreaField("Supervision Goals", validators=[DataRequired()])
    methods = TextAreaField(
        "Supervision Methods (direct observation, modeling, etc.)",
        validators=[DataRequired()],
    )
    supervisor_signature = StringField("Supervisor Signature", validators=[Optional()])
    supervisor_signed_date = DateField("Supervisor Signed Date", validators=[Optional()])
    rbt_signature = StringField("RBT Signature", validators=[Optional()])
    rbt_signed_date = DateField("RBT Signed Date", validators=[Optional()])


# ---------------------------------------------------------------------------
# Supervision Session
# ---------------------------------------------------------------------------
class SupervisionSessionForm(FlaskForm):
    plan_id = SelectField("Supervision Plan", validators=[DataRequired()])
    session_date = DateField("Session Date", validators=[DataRequired()])
    start_time = TimeField("Start Time", validators=[DataRequired()])
    end_time = TimeField("End Time", validators=[DataRequired()])
    duration_minutes = IntegerField(
        "Duration (minutes)", validators=[DataRequired(), NumberRange(min=1)]
    )
    supervision_type = SelectField(
        "Supervision Type",
        choices=[
            ("direct_observation", "Direct Observation"),
            ("indirect", "Indirect"),
            ("group", "Group"),
            ("individual", "Individual"),
        ],
        validators=[DataRequired()],
    )
    observation_setting = SelectField(
        "Setting",
        choices=[
            ("clinic", "Clinic"),
            ("home", "Home"),
            ("school", "School"),
            ("telehealth", "Telehealth"),
            ("community", "Community"),
        ],
        validators=[DataRequired()],
    )
    service_code = SelectField(
        "Service/CPT Code",
        choices=[
            ("97155", "97155 - Adaptive behavior treatment with protocol modification"),
            ("97156", "97156 - Family adaptive behavior treatment guidance"),
        ],
        validators=[DataRequired()],
    )
    rbt_direct_hours_this_period = FloatField(
        "RBT Direct Hours This Period", validators=[Optional(), NumberRange(min=0)]
    )
    competency_areas = TextAreaField(
        "BACB Competency Areas Observed", validators=[DataRequired()]
    )
    performance_feedback = TextAreaField(
        "Performance Feedback", validators=[DataRequired()]
    )
    corrective_action = TextAreaField("Corrective Action Needed", validators=[Optional()])
    goals_reviewed = TextAreaField("Goals Reviewed", validators=[Optional()])
    next_steps = TextAreaField("Next Steps", validators=[Optional()])
    client_progress_notes = TextAreaField("Client Progress Notes", validators=[Optional()])
    treatment_integrity_percent = FloatField(
        "Treatment Integrity %", validators=[Optional(), NumberRange(min=0, max=100)]
    )
    supervisor_signature = StringField("Supervisor Signature", validators=[Optional()])
    rbt_signature = StringField("RBT Signature", validators=[Optional()])


# ---------------------------------------------------------------------------
# Client Training Session
# ---------------------------------------------------------------------------
class ClientTrainingSessionForm(FlaskForm):
    client_id = SelectField("Client", validators=[DataRequired()])
    provider_id = SelectField("Provider (RBT)", validators=[DataRequired()])
    supervisor_id = SelectField("Supervising BCBA", validators=[Optional()])
    session_date = DateField("Session Date", validators=[DataRequired()])
    start_time = TimeField("Start Time", validators=[DataRequired()])
    end_time = TimeField("End Time", validators=[DataRequired()])
    duration_minutes = IntegerField(
        "Duration (minutes)", validators=[DataRequired(), NumberRange(min=1)]
    )
    service_code = SelectField(
        "Service/CPT Code",
        choices=[
            ("97153", "97153 - Adaptive behavior treatment by protocol"),
            ("97155", "97155 - Adaptive behavior treatment with protocol modification"),
        ],
        validators=[DataRequired()],
    )
    units_billed = IntegerField(
        "Units Billed (15-min)", validators=[DataRequired(), NumberRange(min=1)]
    )
    place_of_service = SelectField(
        "Place of Service",
        choices=[
            ("home", "Home"),
            ("clinic", "Clinic"),
            ("school", "School"),
            ("telehealth", "Telehealth"),
            ("community", "Community"),
        ],
        validators=[DataRequired()],
    )
    treatment_goals_addressed = TextAreaField(
        "Treatment Goals Addressed", validators=[DataRequired()]
    )
    interventions_used = TextAreaField("Interventions Used", validators=[DataRequired()])
    behavior_data_summary = TextAreaField(
        "Behavior Data Summary", validators=[DataRequired()]
    )
    client_response = TextAreaField("Client Response", validators=[DataRequired()])
    progress_toward_goals = SelectField(
        "Progress Toward Goals",
        choices=[
            ("mastered", "Mastered"),
            ("progressing", "Progressing"),
            ("emerging", "Emerging"),
            ("regression", "Regression"),
            ("maintenance", "Maintenance"),
        ],
        validators=[DataRequired()],
    )
    maladaptive_behaviors = TextAreaField("Maladaptive Behaviors", validators=[Optional()])
    reinforcers_used = TextAreaField("Reinforcers Used", validators=[Optional()])
    modifications_made = TextAreaField("Modifications Made", validators=[Optional()])
    next_session_plan = TextAreaField("Next Session Plan", validators=[Optional()])
    provider_signature = StringField("Provider Signature", validators=[Optional()])


# ---------------------------------------------------------------------------
# Parent / Caregiver Training Session
# ---------------------------------------------------------------------------
class ParentTrainingSessionForm(FlaskForm):
    client_id = SelectField("Client", validators=[DataRequired()])
    provider_id = SelectField("Provider (BCBA)", validators=[DataRequired()])
    caregiver_name = StringField("Caregiver Name", validators=[DataRequired()])
    caregiver_relationship = SelectField(
        "Relationship to Client",
        choices=[
            ("parent", "Parent"),
            ("guardian", "Legal Guardian"),
            ("grandparent", "Grandparent"),
            ("foster_parent", "Foster Parent"),
            ("other", "Other Family Member"),
        ],
        validators=[DataRequired()],
    )
    session_date = DateField("Session Date", validators=[DataRequired()])
    start_time = TimeField("Start Time", validators=[DataRequired()])
    end_time = TimeField("End Time", validators=[DataRequired()])
    duration_minutes = IntegerField(
        "Duration (minutes)", validators=[DataRequired(), NumberRange(min=1)]
    )
    service_code = StringField("CPT Code", default="97156", validators=[DataRequired()])
    units_billed = IntegerField(
        "Units Billed (15-min)", validators=[DataRequired(), NumberRange(min=1)]
    )
    delivery_method = SelectField(
        "Delivery Method",
        choices=[("in-person", "In-Person"), ("telehealth", "Telehealth")],
        validators=[DataRequired()],
    )
    treatment_goals_addressed = TextAreaField(
        "Treatment Goals Addressed", validators=[DataRequired()]
    )
    skills_taught = TextAreaField("Skills Taught to Caregiver", validators=[DataRequired()])
    training_methods = TextAreaField(
        "Training Methods (BST, modeling, role-play, feedback)",
        validators=[DataRequired()],
    )
    caregiver_demonstration = TextAreaField(
        "Caregiver Demonstration of Competency", validators=[DataRequired()]
    )
    caregiver_competency_rating = SelectField(
        "Caregiver Competency Rating",
        choices=[
            ("independent", "Independent"),
            ("emerging", "Emerging"),
            ("needs_support", "Needs Support"),
        ],
        validators=[DataRequired()],
    )
    barriers_identified = TextAreaField("Barriers Identified", validators=[Optional()])
    homework_assigned = TextAreaField("Homework Assigned", validators=[Optional()])
    next_session_plan = TextAreaField("Next Session Plan", validators=[Optional()])
    provider_signature = StringField("Provider Signature", validators=[Optional()])
    caregiver_signature = StringField("Caregiver Signature", validators=[Optional()])
