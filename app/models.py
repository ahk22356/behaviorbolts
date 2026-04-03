"""
Database models for BehaviorBolts — RBT Supervision & Audit Tool.

Designed for OIG audit compliance in ABA therapy settings.
Key compliance areas:
  - BACB supervision requirements (minimum 5% of RBT hours supervised)
  - Documented direct observation with feedback
  - Timestamped, immutable audit trail for all record changes
  - Client and parent/caregiver training documentation
"""

import uuid
from datetime import datetime, timezone

from app import db


def _utcnow():
    return datetime.now(timezone.utc)


def _uuid():
    return str(uuid.uuid4())


# ---------------------------------------------------------------------------
# Staff / Personnel
# ---------------------------------------------------------------------------
class Staff(db.Model):
    __tablename__ = "staff"

    id = db.Column(db.String(36), primary_key=True, default=_uuid)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    credential = db.Column(
        db.String(20), nullable=False
    )  # RBT, BCaBA, BCBA, BCBA-D
    credential_number = db.Column(db.String(50), nullable=False)
    credential_expiry = db.Column(db.Date, nullable=False)
    email = db.Column(db.String(200), nullable=False, unique=True)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=_utcnow)

    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    def __repr__(self):
        return f"<Staff {self.full_name()} ({self.credential})>"


# ---------------------------------------------------------------------------
# Client
# ---------------------------------------------------------------------------
class Client(db.Model):
    __tablename__ = "client"

    id = db.Column(db.String(36), primary_key=True, default=_uuid)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    date_of_birth = db.Column(db.Date, nullable=False)
    insurance_id = db.Column(db.String(100))
    diagnosis_codes = db.Column(db.String(200))  # comma-separated ICD-10
    authorization_number = db.Column(db.String(100))
    authorized_hours_per_week = db.Column(db.Float)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=_utcnow)

    def full_name(self):
        return f"{self.first_name} {self.last_name}"


# ---------------------------------------------------------------------------
# Supervision Plan  (BACB / OIG requirement)
# ---------------------------------------------------------------------------
class SupervisionPlan(db.Model):
    """
    The overarching supervision plan linking a BCBA supervisor to an RBT.
    OIG audits verify that every RBT has a current, signed supervision plan
    with defined goals and supervision schedule.
    """

    __tablename__ = "supervision_plan"

    id = db.Column(db.String(36), primary_key=True, default=_uuid)
    supervisor_id = db.Column(
        db.String(36), db.ForeignKey("staff.id"), nullable=False
    )
    rbt_id = db.Column(
        db.String(36), db.ForeignKey("staff.id"), nullable=False
    )
    client_id = db.Column(
        db.String(36), db.ForeignKey("client.id"), nullable=False
    )

    # Plan details
    plan_period_start = db.Column(db.Date, nullable=False)
    plan_period_end = db.Column(db.Date, nullable=False)
    supervision_frequency = db.Column(
        db.String(100), nullable=False
    )  # e.g. "Biweekly"
    min_supervision_percent = db.Column(
        db.Float, nullable=False, default=5.0
    )  # BACB minimum 5%
    goals = db.Column(db.Text, nullable=False)  # supervision goals
    methods = db.Column(
        db.Text, nullable=False
    )  # direct observation, review, modeling, etc.

    # Signatures / attestation
    supervisor_signature = db.Column(db.String(200))
    supervisor_signed_date = db.Column(db.Date)
    rbt_signature = db.Column(db.String(200))
    rbt_signed_date = db.Column(db.Date)

    status = db.Column(
        db.String(20), default="active"
    )  # active, expired, terminated
    created_at = db.Column(db.DateTime, default=_utcnow)
    updated_at = db.Column(db.DateTime, default=_utcnow, onupdate=_utcnow)

    supervisor = db.relationship(
        "Staff", foreign_keys=[supervisor_id], backref="plans_as_supervisor"
    )
    rbt = db.relationship(
        "Staff", foreign_keys=[rbt_id], backref="plans_as_rbt"
    )
    client = db.relationship("Client", backref="supervision_plans")


# ---------------------------------------------------------------------------
# Supervision Session Log  (individual supervision encounters)
# ---------------------------------------------------------------------------
class SupervisionSession(db.Model):
    """
    Each supervision encounter between a BCBA and RBT.
    OIG looks for: date, duration, type of observation, feedback given,
    competency areas addressed, and signatures.
    """

    __tablename__ = "supervision_session"

    id = db.Column(db.String(36), primary_key=True, default=_uuid)
    plan_id = db.Column(
        db.String(36), db.ForeignKey("supervision_plan.id"), nullable=False
    )
    session_date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    duration_minutes = db.Column(db.Integer, nullable=False)

    # Supervision type
    supervision_type = db.Column(
        db.String(50), nullable=False
    )  # direct_observation, indirect, group, individual
    observation_setting = db.Column(
        db.String(100)
    )  # clinic, home, school, telehealth
    service_code = db.Column(db.String(20))  # CPT code e.g. 97155, 97156

    # Content
    rbt_direct_hours_this_period = db.Column(db.Float)
    competency_areas = db.Column(
        db.Text, nullable=False
    )  # BACB task list areas observed
    performance_feedback = db.Column(db.Text, nullable=False)
    corrective_action = db.Column(db.Text)
    goals_reviewed = db.Column(db.Text)
    next_steps = db.Column(db.Text)

    # Client-specific observations
    client_progress_notes = db.Column(db.Text)
    treatment_integrity_percent = db.Column(db.Float)  # fidelity check

    # Attestation
    supervisor_signature = db.Column(db.String(200))
    supervisor_signed_date = db.Column(db.Date)
    rbt_signature = db.Column(db.String(200))
    rbt_signed_date = db.Column(db.Date)

    created_at = db.Column(db.DateTime, default=_utcnow)
    updated_at = db.Column(db.DateTime, default=_utcnow, onupdate=_utcnow)

    plan = db.relationship("SupervisionPlan", backref="sessions")


# ---------------------------------------------------------------------------
# Client Training Session  (direct ABA therapy sessions)
# ---------------------------------------------------------------------------
class ClientTrainingSession(db.Model):
    """
    Documents each direct client therapy session.
    OIG audits check for: medical necessity, treatment plan alignment,
    session notes, data collection, and proper billing codes.
    """

    __tablename__ = "client_training_session"

    id = db.Column(db.String(36), primary_key=True, default=_uuid)
    client_id = db.Column(
        db.String(36), db.ForeignKey("client.id"), nullable=False
    )
    provider_id = db.Column(
        db.String(36), db.ForeignKey("staff.id"), nullable=False
    )
    supervisor_id = db.Column(
        db.String(36), db.ForeignKey("staff.id"), nullable=True
    )

    session_date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    duration_minutes = db.Column(db.Integer, nullable=False)
    service_code = db.Column(
        db.String(20), nullable=False
    )  # CPT: 97153 (adaptive behavior treatment)
    units_billed = db.Column(db.Integer, nullable=False)  # 15-min units
    place_of_service = db.Column(
        db.String(100), nullable=False
    )  # home, clinic, school, telehealth

    # Clinical content — OIG requires evidence of medical necessity
    treatment_goals_addressed = db.Column(db.Text, nullable=False)
    interventions_used = db.Column(db.Text, nullable=False)
    behavior_data_summary = db.Column(
        db.Text, nullable=False
    )  # trial data, frequency counts, etc.
    client_response = db.Column(db.Text, nullable=False)
    progress_toward_goals = db.Column(
        db.String(50), nullable=False
    )  # mastered, progressing, regression, emerging
    maladaptive_behaviors = db.Column(db.Text)
    reinforcers_used = db.Column(db.Text)
    modifications_made = db.Column(db.Text)
    next_session_plan = db.Column(db.Text)

    # Attestation
    provider_signature = db.Column(db.String(200))
    provider_signed_date = db.Column(db.Date)

    created_at = db.Column(db.DateTime, default=_utcnow)
    updated_at = db.Column(db.DateTime, default=_utcnow, onupdate=_utcnow)

    client = db.relationship("Client", backref="training_sessions")
    provider = db.relationship(
        "Staff", foreign_keys=[provider_id], backref="provided_sessions"
    )
    supervisor = db.relationship(
        "Staff", foreign_keys=[supervisor_id], backref="supervised_sessions"
    )


# ---------------------------------------------------------------------------
# Parent / Caregiver Training Session
# ---------------------------------------------------------------------------
class ParentTrainingSession(db.Model):
    """
    Documents caregiver/parent training sessions (CPT 97156).
    OIG requires: who was trained, skills taught, caregiver demonstration
    of competency, and connection to the treatment plan.
    """

    __tablename__ = "parent_training_session"

    id = db.Column(db.String(36), primary_key=True, default=_uuid)
    client_id = db.Column(
        db.String(36), db.ForeignKey("client.id"), nullable=False
    )
    provider_id = db.Column(
        db.String(36), db.ForeignKey("staff.id"), nullable=False
    )
    caregiver_name = db.Column(db.String(200), nullable=False)
    caregiver_relationship = db.Column(
        db.String(100), nullable=False
    )  # parent, guardian, grandparent, etc.

    session_date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    duration_minutes = db.Column(db.Integer, nullable=False)
    service_code = db.Column(
        db.String(20), nullable=False, default="97156"
    )  # family adaptive behavior guidance
    units_billed = db.Column(db.Integer, nullable=False)
    delivery_method = db.Column(
        db.String(50), nullable=False
    )  # in-person, telehealth

    # Training content — OIG checks these for specificity
    treatment_goals_addressed = db.Column(db.Text, nullable=False)
    skills_taught = db.Column(
        db.Text, nullable=False
    )  # specific techniques demonstrated
    training_methods = db.Column(
        db.Text, nullable=False
    )  # BST, modeling, role-play, feedback
    caregiver_demonstration = db.Column(
        db.Text, nullable=False
    )  # how caregiver showed competency
    caregiver_competency_rating = db.Column(
        db.String(50), nullable=False
    )  # independent, emerging, needs_support
    barriers_identified = db.Column(db.Text)
    homework_assigned = db.Column(db.Text)
    next_session_plan = db.Column(db.Text)

    # Attestation
    provider_signature = db.Column(db.String(200))
    provider_signed_date = db.Column(db.Date)
    caregiver_signature = db.Column(db.String(200))
    caregiver_signed_date = db.Column(db.Date)

    created_at = db.Column(db.DateTime, default=_utcnow)
    updated_at = db.Column(db.DateTime, default=_utcnow, onupdate=_utcnow)

    client = db.relationship("Client", backref="parent_training_sessions")
    provider = db.relationship("Staff", backref="parent_trainings_provided")


# ---------------------------------------------------------------------------
# Audit Log  (immutable trail for OIG compliance)
# ---------------------------------------------------------------------------
class AuditLog(db.Model):
    """
    Immutable audit trail. Every create, update, or delete on clinical
    records is logged here. OIG auditors expect to see who changed what,
    when, and the before/after values.
    """

    __tablename__ = "audit_log"

    id = db.Column(db.String(36), primary_key=True, default=_uuid)
    timestamp = db.Column(db.DateTime, nullable=False, default=_utcnow)
    user_id = db.Column(db.String(36), db.ForeignKey("staff.id"))
    user_name = db.Column(db.String(200))
    action = db.Column(
        db.String(20), nullable=False
    )  # CREATE, UPDATE, DELETE, VIEW, EXPORT
    table_name = db.Column(db.String(100), nullable=False)
    record_id = db.Column(db.String(36), nullable=False)
    field_changed = db.Column(db.String(100))
    old_value = db.Column(db.Text)
    new_value = db.Column(db.Text)
    ip_address = db.Column(db.String(45))
    description = db.Column(db.Text)

    user = db.relationship("Staff", backref="audit_entries")
