"""
Routes for BehaviorBolts — RBT Supervision & OIG Audit Tool.
"""

import csv
import io
from datetime import date, datetime, timezone

from flask import Blueprint, flash, redirect, render_template, request, Response, url_for

from app import db
from app.audit import log_create, log_export, log_update
from app.forms import (
    ClientForm,
    ClientTrainingSessionForm,
    ParentTrainingSessionForm,
    StaffForm,
    SupervisionPlanForm,
    SupervisionSessionForm,
)
from app.models import (
    AuditLog,
    Client,
    ClientTrainingSession,
    ParentTrainingSession,
    Staff,
    SupervisionPlan,
    SupervisionSession,
)

main_bp = Blueprint("main", __name__)


# ── Helpers ───────────────────────────────────────────────────────────────
def _staff_choices(credential_filter=None):
    q = Staff.query.filter_by(is_active=True)
    if credential_filter:
        q = q.filter(Staff.credential.in_(credential_filter))
    return [(s.id, f"{s.full_name()} ({s.credential})") for s in q.all()]


def _client_choices():
    return [(c.id, c.full_name()) for c in Client.query.filter_by(is_active=True).all()]


def _plan_choices():
    plans = SupervisionPlan.query.filter_by(status="active").all()
    return [
        (p.id, f"{p.supervisor.full_name()} → {p.rbt.full_name()} | {p.client.full_name()}")
        for p in plans
    ]


# ── Dashboard ─────────────────────────────────────────────────────────────
@main_bp.route("/")
def dashboard():
    stats = {
        "staff_count": Staff.query.filter_by(is_active=True).count(),
        "client_count": Client.query.filter_by(is_active=True).count(),
        "active_plans": SupervisionPlan.query.filter_by(status="active").count(),
        "supervision_sessions": SupervisionSession.query.count(),
        "client_sessions": ClientTrainingSession.query.count(),
        "parent_sessions": ParentTrainingSession.query.count(),
        "audit_entries": AuditLog.query.count(),
    }

    # Compliance alerts
    alerts = []
    active_plans = SupervisionPlan.query.filter_by(status="active").all()
    for plan in active_plans:
        if plan.plan_period_end < date.today():
            alerts.append(
                f"Supervision plan for {plan.rbt.full_name()} expired on {plan.plan_period_end}"
            )
        if not plan.supervisor_signature or not plan.rbt_signature:
            alerts.append(
                f"Supervision plan for {plan.rbt.full_name()} is missing signatures"
            )
        # Check supervision percentage
        sessions = SupervisionSession.query.filter_by(plan_id=plan.id).all()
        total_sup_mins = sum(s.duration_minutes for s in sessions)
        if sessions and sessions[-1].rbt_direct_hours_this_period:
            direct_mins = sessions[-1].rbt_direct_hours_this_period * 60
            if direct_mins > 0:
                pct = (total_sup_mins / direct_mins) * 100
                if pct < plan.min_supervision_percent:
                    alerts.append(
                        f"RBT {plan.rbt.full_name()} supervision at {pct:.1f}% "
                        f"(minimum {plan.min_supervision_percent}%)"
                    )

    unsigned_client = ClientTrainingSession.query.filter(
        ClientTrainingSession.provider_signature.is_(None)
    ).count()
    if unsigned_client:
        alerts.append(f"{unsigned_client} client session(s) missing provider signature")

    unsigned_parent = ParentTrainingSession.query.filter(
        ParentTrainingSession.provider_signature.is_(None)
    ).count()
    if unsigned_parent:
        alerts.append(f"{unsigned_parent} parent training session(s) missing provider signature")

    recent_audit = AuditLog.query.order_by(AuditLog.timestamp.desc()).limit(10).all()

    return render_template(
        "dashboard.html", stats=stats, alerts=alerts, recent_audit=recent_audit
    )


# ── Staff CRUD ────────────────────────────────────────────────────────────
@main_bp.route("/staff")
def staff_list():
    staff = Staff.query.order_by(Staff.last_name).all()
    return render_template("staff_list.html", staff=staff)


@main_bp.route("/staff/new", methods=["GET", "POST"])
def staff_new():
    form = StaffForm()
    if form.validate_on_submit():
        s = Staff(
            first_name=form.first_name.data,
            last_name=form.last_name.data,
            credential=form.credential.data,
            credential_number=form.credential_number.data,
            credential_expiry=form.credential_expiry.data,
            email=form.email.data,
        )
        db.session.add(s)
        log_create("staff", s.id, f"Created staff {s.full_name()}", user_name="admin")
        db.session.commit()
        flash(f"Staff member {s.full_name()} added.", "success")
        return redirect(url_for("main.staff_list"))
    return render_template("staff_form.html", form=form, title="Add Staff Member")


@main_bp.route("/staff/<staff_id>/edit", methods=["GET", "POST"])
def staff_edit(staff_id):
    s = Staff.query.get_or_404(staff_id)
    form = StaffForm(obj=s)
    if form.validate_on_submit():
        for field in ["first_name", "last_name", "credential", "credential_number", "credential_expiry", "email"]:
            old = getattr(s, field)
            new = getattr(form, field).data
            if str(old) != str(new):
                log_update("staff", s.id, field, old, new, user_name="admin")
                setattr(s, field, new)
        db.session.commit()
        flash(f"Staff member {s.full_name()} updated.", "success")
        return redirect(url_for("main.staff_list"))
    return render_template("staff_form.html", form=form, title="Edit Staff Member")


# ── Client CRUD ───────────────────────────────────────────────────────────
@main_bp.route("/clients")
def client_list():
    clients = Client.query.order_by(Client.last_name).all()
    return render_template("client_list.html", clients=clients)


@main_bp.route("/clients/new", methods=["GET", "POST"])
def client_new():
    form = ClientForm()
    if form.validate_on_submit():
        c = Client(
            first_name=form.first_name.data,
            last_name=form.last_name.data,
            date_of_birth=form.date_of_birth.data,
            insurance_id=form.insurance_id.data,
            diagnosis_codes=form.diagnosis_codes.data,
            authorization_number=form.authorization_number.data,
            authorized_hours_per_week=form.authorized_hours_per_week.data,
        )
        db.session.add(c)
        log_create("client", c.id, f"Created client {c.full_name()}", user_name="admin")
        db.session.commit()
        flash(f"Client {c.full_name()} added.", "success")
        return redirect(url_for("main.client_list"))
    return render_template("client_form.html", form=form, title="Add Client")


@main_bp.route("/clients/<client_id>/edit", methods=["GET", "POST"])
def client_edit(client_id):
    c = Client.query.get_or_404(client_id)
    form = ClientForm(obj=c)
    if form.validate_on_submit():
        for field in ["first_name", "last_name", "date_of_birth", "insurance_id",
                       "diagnosis_codes", "authorization_number", "authorized_hours_per_week"]:
            old = getattr(c, field)
            new = getattr(form, field).data
            if str(old) != str(new):
                log_update("client", c.id, field, old, new, user_name="admin")
                setattr(c, field, new)
        db.session.commit()
        flash(f"Client {c.full_name()} updated.", "success")
        return redirect(url_for("main.client_list"))
    return render_template("client_form.html", form=form, title="Edit Client")


# ── Supervision Plans ─────────────────────────────────────────────────────
@main_bp.route("/supervision/plans")
def supervision_plan_list():
    plans = SupervisionPlan.query.order_by(SupervisionPlan.plan_period_start.desc()).all()
    return render_template("supervision_plan_list.html", plans=plans)


@main_bp.route("/supervision/plans/new", methods=["GET", "POST"])
def supervision_plan_new():
    form = SupervisionPlanForm()
    form.supervisor_id.choices = _staff_choices(["BCBA", "BCBA-D", "BCaBA"])
    form.rbt_id.choices = _staff_choices(["RBT"])
    form.client_id.choices = _client_choices()
    if form.validate_on_submit():
        p = SupervisionPlan(
            supervisor_id=form.supervisor_id.data,
            rbt_id=form.rbt_id.data,
            client_id=form.client_id.data,
            plan_period_start=form.plan_period_start.data,
            plan_period_end=form.plan_period_end.data,
            supervision_frequency=form.supervision_frequency.data,
            min_supervision_percent=form.min_supervision_percent.data,
            goals=form.goals.data,
            methods=form.methods.data,
            supervisor_signature=form.supervisor_signature.data,
            supervisor_signed_date=form.supervisor_signed_date.data,
            rbt_signature=form.rbt_signature.data,
            rbt_signed_date=form.rbt_signed_date.data,
        )
        db.session.add(p)
        log_create("supervision_plan", p.id, "Created supervision plan", user_name="admin")
        db.session.commit()
        flash("Supervision plan created.", "success")
        return redirect(url_for("main.supervision_plan_list"))
    return render_template("supervision_plan_form.html", form=form, title="New Supervision Plan")


@main_bp.route("/supervision/plans/<plan_id>")
def supervision_plan_detail(plan_id):
    plan = SupervisionPlan.query.get_or_404(plan_id)
    sessions = (
        SupervisionSession.query.filter_by(plan_id=plan_id)
        .order_by(SupervisionSession.session_date.desc())
        .all()
    )
    # Calculate supervision percentage
    total_sup_mins = sum(s.duration_minutes for s in sessions)
    sup_pct = None
    if sessions and sessions[0].rbt_direct_hours_this_period:
        direct_mins = sessions[0].rbt_direct_hours_this_period * 60
        if direct_mins > 0:
            sup_pct = (total_sup_mins / direct_mins) * 100
    return render_template(
        "supervision_plan_detail.html",
        plan=plan, sessions=sessions, sup_pct=sup_pct, total_sup_mins=total_sup_mins,
    )


# ── Supervision Sessions ──────────────────────────────────────────────────
@main_bp.route("/supervision/sessions")
def supervision_session_list():
    sessions = SupervisionSession.query.order_by(
        SupervisionSession.session_date.desc()
    ).all()
    return render_template("supervision_session_list.html", sessions=sessions)


@main_bp.route("/supervision/sessions/new", methods=["GET", "POST"])
def supervision_session_new():
    form = SupervisionSessionForm()
    form.plan_id.choices = _plan_choices()
    if form.validate_on_submit():
        s = SupervisionSession(
            plan_id=form.plan_id.data,
            session_date=form.session_date.data,
            start_time=form.start_time.data,
            end_time=form.end_time.data,
            duration_minutes=form.duration_minutes.data,
            supervision_type=form.supervision_type.data,
            observation_setting=form.observation_setting.data,
            service_code=form.service_code.data,
            rbt_direct_hours_this_period=form.rbt_direct_hours_this_period.data,
            competency_areas=form.competency_areas.data,
            performance_feedback=form.performance_feedback.data,
            corrective_action=form.corrective_action.data,
            goals_reviewed=form.goals_reviewed.data,
            next_steps=form.next_steps.data,
            client_progress_notes=form.client_progress_notes.data,
            treatment_integrity_percent=form.treatment_integrity_percent.data,
            supervisor_signature=form.supervisor_signature.data,
            rbt_signature=form.rbt_signature.data,
            supervisor_signed_date=date.today() if form.supervisor_signature.data else None,
            rbt_signed_date=date.today() if form.rbt_signature.data else None,
        )
        db.session.add(s)
        log_create("supervision_session", s.id, "Logged supervision session", user_name="admin")
        db.session.commit()
        flash("Supervision session logged.", "success")
        return redirect(url_for("main.supervision_session_list"))
    return render_template(
        "supervision_session_form.html", form=form, title="Log Supervision Session"
    )


# ── Client Training Sessions ─────────────────────────────────────────────
@main_bp.route("/client-training")
def client_training_list():
    sessions = ClientTrainingSession.query.order_by(
        ClientTrainingSession.session_date.desc()
    ).all()
    return render_template("client_training_list.html", sessions=sessions)


@main_bp.route("/client-training/new", methods=["GET", "POST"])
def client_training_new():
    form = ClientTrainingSessionForm()
    form.client_id.choices = _client_choices()
    form.provider_id.choices = _staff_choices(["RBT"])
    form.supervisor_id.choices = [("", "-- None --")] + _staff_choices(["BCBA", "BCBA-D"])
    if form.validate_on_submit():
        s = ClientTrainingSession(
            client_id=form.client_id.data,
            provider_id=form.provider_id.data,
            supervisor_id=form.supervisor_id.data or None,
            session_date=form.session_date.data,
            start_time=form.start_time.data,
            end_time=form.end_time.data,
            duration_minutes=form.duration_minutes.data,
            service_code=form.service_code.data,
            units_billed=form.units_billed.data,
            place_of_service=form.place_of_service.data,
            treatment_goals_addressed=form.treatment_goals_addressed.data,
            interventions_used=form.interventions_used.data,
            behavior_data_summary=form.behavior_data_summary.data,
            client_response=form.client_response.data,
            progress_toward_goals=form.progress_toward_goals.data,
            maladaptive_behaviors=form.maladaptive_behaviors.data,
            reinforcers_used=form.reinforcers_used.data,
            modifications_made=form.modifications_made.data,
            next_session_plan=form.next_session_plan.data,
            provider_signature=form.provider_signature.data,
            provider_signed_date=date.today() if form.provider_signature.data else None,
        )
        db.session.add(s)
        log_create("client_training_session", s.id, "Logged client training session", user_name="admin")
        db.session.commit()
        flash("Client training session logged.", "success")
        return redirect(url_for("main.client_training_list"))
    return render_template(
        "client_training_form.html", form=form, title="Log Client Training Session"
    )


# ── Parent Training Sessions ─────────────────────────────────────────────
@main_bp.route("/parent-training")
def parent_training_list():
    sessions = ParentTrainingSession.query.order_by(
        ParentTrainingSession.session_date.desc()
    ).all()
    return render_template("parent_training_list.html", sessions=sessions)


@main_bp.route("/parent-training/new", methods=["GET", "POST"])
def parent_training_new():
    form = ParentTrainingSessionForm()
    form.client_id.choices = _client_choices()
    form.provider_id.choices = _staff_choices(["BCBA", "BCBA-D", "BCaBA"])
    if form.validate_on_submit():
        s = ParentTrainingSession(
            client_id=form.client_id.data,
            provider_id=form.provider_id.data,
            caregiver_name=form.caregiver_name.data,
            caregiver_relationship=form.caregiver_relationship.data,
            session_date=form.session_date.data,
            start_time=form.start_time.data,
            end_time=form.end_time.data,
            duration_minutes=form.duration_minutes.data,
            service_code=form.service_code.data,
            units_billed=form.units_billed.data,
            delivery_method=form.delivery_method.data,
            treatment_goals_addressed=form.treatment_goals_addressed.data,
            skills_taught=form.skills_taught.data,
            training_methods=form.training_methods.data,
            caregiver_demonstration=form.caregiver_demonstration.data,
            caregiver_competency_rating=form.caregiver_competency_rating.data,
            barriers_identified=form.barriers_identified.data,
            homework_assigned=form.homework_assigned.data,
            next_session_plan=form.next_session_plan.data,
            provider_signature=form.provider_signature.data,
            provider_signed_date=date.today() if form.provider_signature.data else None,
            caregiver_signature=form.caregiver_signature.data,
            caregiver_signed_date=date.today() if form.caregiver_signature.data else None,
        )
        db.session.add(s)
        log_create("parent_training_session", s.id, "Logged parent training session", user_name="admin")
        db.session.commit()
        flash("Parent training session logged.", "success")
        return redirect(url_for("main.parent_training_list"))
    return render_template(
        "parent_training_form.html", form=form, title="Log Parent Training Session"
    )


# ── Audit Log & Compliance Reports ───────────────────────────────────────
@main_bp.route("/audit")
def audit_log():
    page = request.args.get("page", 1, type=int)
    table_filter = request.args.get("table", "")
    action_filter = request.args.get("action", "")
    date_from = request.args.get("date_from", "")
    date_to = request.args.get("date_to", "")

    q = AuditLog.query
    if table_filter:
        q = q.filter_by(table_name=table_filter)
    if action_filter:
        q = q.filter_by(action=action_filter)
    if date_from:
        q = q.filter(AuditLog.timestamp >= datetime.strptime(date_from, "%Y-%m-%d"))
    if date_to:
        q = q.filter(
            AuditLog.timestamp
            <= datetime.strptime(date_to, "%Y-%m-%d").replace(hour=23, minute=59, second=59)
        )

    entries = q.order_by(AuditLog.timestamp.desc()).paginate(page=page, per_page=50)
    return render_template("audit_log.html", entries=entries,
                           table_filter=table_filter, action_filter=action_filter,
                           date_from=date_from, date_to=date_to)


@main_bp.route("/audit/export")
def audit_export():
    """Export audit log as CSV for OIG auditors."""
    entries = AuditLog.query.order_by(AuditLog.timestamp.desc()).all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Timestamp", "User", "Action", "Table", "Record ID",
        "Field Changed", "Old Value", "New Value", "IP Address", "Description",
    ])
    for e in entries:
        writer.writerow([
            e.timestamp.isoformat(), e.user_name, e.action, e.table_name,
            e.record_id, e.field_changed, e.old_value, e.new_value,
            e.ip_address, e.description,
        ])

    log_export("audit_log", "all", "Exported full audit log", user_name="admin")
    db.session.commit()

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=audit_log_export.csv"},
    )


@main_bp.route("/compliance")
def compliance_report():
    """OIG Compliance dashboard — flags issues auditors would catch."""
    issues = []

    # 1. Expired supervision plans
    expired = SupervisionPlan.query.filter(
        SupervisionPlan.status == "active",
        SupervisionPlan.plan_period_end < date.today(),
    ).all()
    for p in expired:
        issues.append({
            "severity": "high",
            "category": "Supervision Plan",
            "detail": f"Plan for RBT {p.rbt.full_name()} expired {p.plan_period_end}",
            "recommendation": "Renew the supervision plan immediately.",
        })

    # 2. Missing signatures on supervision plans
    unsigned_plans = SupervisionPlan.query.filter(
        SupervisionPlan.status == "active",
        db.or_(
            SupervisionPlan.supervisor_signature.is_(None),
            SupervisionPlan.supervisor_signature == "",
            SupervisionPlan.rbt_signature.is_(None),
            SupervisionPlan.rbt_signature == "",
        ),
    ).all()
    for p in unsigned_plans:
        issues.append({
            "severity": "high",
            "category": "Supervision Plan",
            "detail": f"Plan for {p.rbt.full_name()} missing signatures",
            "recommendation": "Obtain all required signatures.",
        })

    # 3. Supervision percentage below minimum
    for plan in SupervisionPlan.query.filter_by(status="active").all():
        sessions = SupervisionSession.query.filter_by(plan_id=plan.id).all()
        total_sup_mins = sum(s.duration_minutes for s in sessions)
        if sessions and sessions[-1].rbt_direct_hours_this_period:
            direct_mins = sessions[-1].rbt_direct_hours_this_period * 60
            if direct_mins > 0:
                pct = (total_sup_mins / direct_mins) * 100
                if pct < plan.min_supervision_percent:
                    issues.append({
                        "severity": "high",
                        "category": "Supervision Hours",
                        "detail": (
                            f"RBT {plan.rbt.full_name()}: {pct:.1f}% supervised "
                            f"(requires {plan.min_supervision_percent}%)"
                        ),
                        "recommendation": "Schedule additional supervision sessions.",
                    })

    # 4. Unsigned client sessions
    unsigned_client = ClientTrainingSession.query.filter(
        db.or_(
            ClientTrainingSession.provider_signature.is_(None),
            ClientTrainingSession.provider_signature == "",
        )
    ).all()
    for s in unsigned_client:
        issues.append({
            "severity": "medium",
            "category": "Client Session",
            "detail": f"Session {s.session_date} for {s.client.full_name()} unsigned",
            "recommendation": "Provider must sign session notes.",
        })

    # 5. Unsigned parent training sessions
    unsigned_parent = ParentTrainingSession.query.filter(
        db.or_(
            ParentTrainingSession.provider_signature.is_(None),
            ParentTrainingSession.provider_signature == "",
        )
    ).all()
    for s in unsigned_parent:
        issues.append({
            "severity": "medium",
            "category": "Parent Training",
            "detail": f"Session {s.session_date} for {s.client.full_name()} unsigned",
            "recommendation": "Provider and caregiver must sign session notes.",
        })

    # 6. Expired staff credentials
    expired_staff = Staff.query.filter(
        Staff.is_active.is_(True),
        Staff.credential_expiry < date.today(),
    ).all()
    for s in expired_staff:
        issues.append({
            "severity": "high",
            "category": "Credentials",
            "detail": f"{s.full_name()} ({s.credential}) expired {s.credential_expiry}",
            "recommendation": "Renew credential immediately. Services may not be billed.",
        })

    # 7. Client sessions with billing > authorized hours
    for c in Client.query.filter_by(is_active=True).all():
        if c.authorized_hours_per_week:
            # Check last 7 days of sessions
            from datetime import timedelta
            week_ago = date.today() - timedelta(days=7)
            week_sessions = ClientTrainingSession.query.filter(
                ClientTrainingSession.client_id == c.id,
                ClientTrainingSession.session_date >= week_ago,
            ).all()
            total_mins = sum(s.duration_minutes for s in week_sessions)
            total_hours = total_mins / 60
            if total_hours > c.authorized_hours_per_week:
                issues.append({
                    "severity": "high",
                    "category": "Authorization",
                    "detail": (
                        f"{c.full_name()}: {total_hours:.1f}h billed this week, "
                        f"authorized {c.authorized_hours_per_week}h"
                    ),
                    "recommendation": "Review billing. Over-authorization billing is a fraud risk.",
                })

    # Sort by severity
    severity_order = {"high": 0, "medium": 1, "low": 2}
    issues.sort(key=lambda x: severity_order.get(x["severity"], 99))

    return render_template("compliance_report.html", issues=issues)
