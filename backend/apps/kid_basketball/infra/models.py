from sqlalchemy import Column, String, Integer, DateTime, Float, JSON, Boolean, Date, ForeignKey, Text, UniqueConstraint
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime
import enum

Base = declarative_base()

class GenderEnum(str, enum.Enum):
    MALE = "male"
    FEMALE = "female"

class VipStatusEnum(str, enum.Enum):
    INACTIVE = "inactive"
    ACTIVE = "active"
    EXPIRED = "expired"

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    phone = Column(String(20), unique=True, index=True, nullable=True)
    password_hash = Column(String(255), nullable=True)
    wechat_openid = Column(String(100), unique=True, index=True, nullable=True)
    nickname = Column(String(50), nullable=True)
    avatar_url = Column(String(500), nullable=True)
    vip_status = Column(String(20), default=VipStatusEnum.INACTIVE.value)
    vip_expire_date = Column(Date, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, onupdate=datetime.utcnow)

    children = relationship("Child", back_populates="user")
    orders = relationship("Order", back_populates="user")
    vip_member = relationship("VipMember", back_populates="user", uselist=False)
    family_memberships = relationship("FamilyMember", back_populates="user")

class Child(Base):
    __tablename__ = "children"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    nickname = Column(String(50), nullable=False)
    name = Column(String(50), nullable=True)
    gender = Column(String(10), nullable=True)
    birthday = Column(Date, nullable=True)
    height_cm = Column(Integer, nullable=True)
    level = Column(String(20), default="L0")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="children")
    lessons = relationship("TrainingLesson", back_populates="child")
    assessments = relationship("Assessment", back_populates="child")

class TrainingItem(Base):
    __tablename__ = "training_items"
    id = Column(Integer, primary_key=True)
    item_id = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(100), nullable=False)
    category = Column(String(50), nullable=False)
    sub_category = Column(String(50), nullable=True)
    level = Column(String(10), default="L0")
    template_type = Column(String(10), nullable=True)
    target_params = Column(JSON, nullable=True)
    intro_script = Column(Text, nullable=True)
    safety_tip = Column(Text, nullable=True)
    version = Column(String(20), default="1.0")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, onupdate=datetime.utcnow)

class TrainingLesson(Base):
    __tablename__ = "training_lessons"
    id = Column(Integer, primary_key=True)
    child_id = Column(Integer, ForeignKey("children.id"), index=True)
    lesson_date = Column(Date, nullable=False)
    status = Column(String(20), default="draft")
    total_duration = Column(Integer, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, onupdate=datetime.utcnow)

    child = relationship("Child", back_populates="lessons")
    sessions = relationship("TrainingSession", back_populates="lesson")

class TrainingSession(Base):
    __tablename__ = "training_sessions"
    id = Column(Integer, primary_key=True)
    lesson_id = Column(Integer, ForeignKey("training_lessons.id"), index=True)
    item_id = Column(String(50), ForeignKey("training_items.item_id"), index=True)
    group_type = Column(String(20), nullable=True)
    repeat_target = Column(Integer, default=3)
    repeat_completed = Column(Integer, default=0)
    level_before = Column(String(10), nullable=True)
    level_after = Column(String(10), nullable=True)
    status = Column(String(20), default="pending")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, onupdate=datetime.utcnow)

    lesson = relationship("TrainingLesson", back_populates="sessions")
    metrics = relationship("SessionItemMetric", back_populates="session")

class SessionItemMetric(Base):
    __tablename__ = "session_item_metrics"
    id = Column(Integer, primary_key=True)
    session_id = Column(Integer, ForeignKey("training_sessions.id"), index=True)
    score = Column(Integer, nullable=True)
    star_level = Column(Integer, nullable=True)
    metrics = Column(JSON, nullable=True)
    evaluation_payload = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    session = relationship("TrainingSession", back_populates="metrics")

class Assessment(Base):
    __tablename__ = "assessments"
    id = Column(Integer, primary_key=True)
    child_id = Column(Integer, ForeignKey("children.id"), index=True)
    status = Column(String(20), default="pending")
    radar_physical = Column(JSON, nullable=True)
    radar_basketball = Column(JSON, nullable=True)
    star_level_by_item = Column(JSON, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, onupdate=datetime.utcnow)

    child = relationship("Child", back_populates="assessments")


class Video(Base):
    __tablename__ = "videos"
    id = Column(Integer, primary_key=True)
    child_id = Column(Integer, ForeignKey("children.id"), index=True)
    session_id = Column(Integer, ForeignKey("training_sessions.id"), nullable=True)
    item_id = Column(String(50), nullable=True)
    storage_key = Column(String(500), nullable=True)
    duration_seconds = Column(Integer, nullable=True)
    thumbnail_key = Column(String(500), nullable=True)
    is_private = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, onupdate=datetime.utcnow)

    child = relationship("Child")


class Highlight(Base):
    __tablename__ = "highlights"
    id = Column(Integer, primary_key=True)
    child_id = Column(Integer, ForeignKey("children.id"), index=True)
    highlight_id = Column(String(100), unique=True, nullable=False, index=True)
    title = Column(String(200), nullable=True)
    date = Column(String(20), nullable=True)
    video_ids = Column(JSON, nullable=True)
    storage_key = Column(String(500), nullable=True)
    thumbnail_key = Column(String(500), nullable=True)
    status = Column(String(20), default="pending")
    duration_seconds = Column(Integer, nullable=True)
    share_token = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, onupdate=datetime.utcnow)


class VipMember(Base):
    __tablename__ = "vip_members"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    product_id = Column(String(50), nullable=True)
    status = Column(String(20), default="active")
    start_date = Column(Date, nullable=False)
    expire_date = Column(Date, nullable=False)
    auto_renew = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="vip_member")


class FamilyMember(Base):
    __tablename__ = "family_members"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    child_id = Column(Integer, ForeignKey("children.id"), nullable=False, index=True)
    name = Column(String(50), nullable=False)
    role = Column(String(20), default="parent")
    permission = Column(String(20), default="viewer")
    phone = Column(String(20), nullable=True)
    avatar_url = Column(String(500), nullable=True)
    is_owner = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="family_memberships")


class FamilyInvite(Base):
    __tablename__ = "family_invites"
    id = Column(Integer, primary_key=True)
    invite_code = Column(String(64), unique=True, nullable=False, index=True)
    child_id = Column(Integer, ForeignKey("children.id"), nullable=False, index=True)
    phone = Column(String(20), nullable=False)
    permission = Column(String(20), default="viewer")
    expires_at = Column(DateTime, nullable=False)
    verified_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class VisitRecord(Base):
    __tablename__ = "visit_records"
    id = Column(Integer, primary_key=True)
    member_id = Column(Integer, ForeignKey("family_members.id"), nullable=False, index=True)
    child_id = Column(Integer, ForeignKey("children.id"), nullable=False, index=True)
    action = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class UserPreference(Base):
    __tablename__ = "user_preferences"
    __table_args__ = (UniqueConstraint("user_id", name="uq_user_preference"),)
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    reminder_enabled = Column(Boolean, default=True)
    reminder_days = Column(JSON, default=list)
    reminder_time = Column(String(10), default="18:00")
    growth_animation_enabled = Column(Boolean, default=True)
    graduation_reminder_enabled = Column(Boolean, default=True)
    video_visibility = Column(String(20), default="private")
    video_retention_days = Column(Integer, default=30)
    privacy_policy_version = Column(String(20), default="1.0")
    agreed_to_privacy_policy = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, onupdate=datetime.utcnow)

# --- 规范要求的核心模型 ---

class Event(Base):
    __tablename__ = "events"
    id = Column(Integer, primary_key=True)
    app_id = Column(String, nullable=False)
    user_id = Column(Integer, nullable=True)
    anonymous_id = Column(String, nullable=True)
    event_name = Column(String, nullable=False)
    event_time = Column(DateTime, default=datetime.utcnow)
    properties = Column(JSON, default={})
    session_id = Column(String, nullable=True)
    trace_id = Column(String, nullable=True)

class AIUsage(Base):
    __tablename__ = "ai_usage"
    id = Column(Integer, primary_key=True)
    app_id = Column(String, nullable=False)
    user_id = Column(Integer, nullable=True)
    request_time = Column(DateTime, default=datetime.utcnow)
    provider = Column(String, nullable=False)
    model = Column(String, nullable=False)
    prompt_id = Column(String, nullable=False)
    prompt_version = Column(String, nullable=False)
    input_tokens = Column(Integer, default=0)
    output_tokens = Column(Integer, default=0)
    total_tokens = Column(Integer, default=0)
    cost_amount = Column(Float, default=0.0)
    currency = Column(String, default="CNY")
    latency_ms = Column(Integer, nullable=True)
    status = Column(String, nullable=False)
    error_code = Column(String, nullable=True)
    trace_id = Column(String, nullable=True)

class ExternalAPIUsage(Base):
    __tablename__ = "external_api_usage"
    id = Column(Integer, primary_key=True)
    app_id = Column(String, nullable=False)
    user_id = Column(Integer, nullable=True)
    api_name = Column(String, nullable=False)
    request_time = Column(DateTime, default=datetime.utcnow)
    units = Column(Integer, default=1)
    unit_type = Column(String, nullable=True)
    unit_price = Column(Float, default=0.0)
    cost_amount = Column(Float, default=0.0)
    status = Column(String, nullable=False)
    trace_id = Column(String, nullable=True)

class Order(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True)
    order_no = Column(String, unique=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    amount = Column(Float, nullable=False)
    currency = Column(String, default="CNY")
    status = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    paid_at = Column(DateTime, nullable=True)
    order_type = Column(String, nullable=False) # FIRST_PAY / RENEWAL

    user = relationship("User", back_populates="orders")
    transactions = relationship("PaymentTransaction", back_populates="order")

class PaymentTransaction(Base):
    __tablename__ = "payment_transactions"
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    channel = Column(String, nullable=False) # wechat / alipay
    out_trade_no = Column(String, unique=True, nullable=False)
    channel_transaction_id = Column(String, unique=True, nullable=True)
    status = Column(String, nullable=False)
    amount = Column(Float, nullable=False)
    request_payload = Column(JSON, nullable=True)
    notify_payload = Column(JSON, nullable=True)
    verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, onupdate=datetime.utcnow)

    order = relationship("Order", back_populates="transactions")

class DailyMetric(Base):
    __tablename__ = "daily_metrics"
    id = Column(Integer, primary_key=True)
    app_id = Column(String, nullable=False)
    metric_date = Column(Date, nullable=False)
    metrics_version = Column(String, nullable=False)
    registrations = Column(Integer, default=0)
    dau = Column(Integer, default=0)
    paid_users = Column(Integer, default=0)
    order_count = Column(Integer, default=0)
    gmv_gross = Column(Float, default=0.0)
    gmv_net = Column(Float, default=0.0)
    ai_token_cost = Column(Float, default=0.0)
    external_api_cost = Column(Float, default=0.0)
    total_cost = Column(Float, default=0.0)
    generated_at = Column(DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        UniqueConstraint('app_id', 'metric_date', 'metrics_version', name='uix_app_date_version'),
    )


class PlatformApplication(Base):
    __tablename__ = "platform_applications"
    id = Column(Integer, primary_key=True)
    app_id = Column(String(50), unique=True, index=True, nullable=False)
    name = Column(String(100), nullable=False)
    schema_name = Column(String(100), nullable=False, default="public")
    domain = Column(String(255), nullable=True)
    status = Column(String(20), nullable=False, default="active")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, onupdate=datetime.utcnow)


class PlatformCapability(Base):
    __tablename__ = "platform_capabilities"
    __table_args__ = (UniqueConstraint("application_id", "capability_key", name="uq_app_capability"),)
    id = Column(Integer, primary_key=True)
    application_id = Column(Integer, ForeignKey("platform_applications.id"), index=True, nullable=False)
    capability_key = Column(String(50), nullable=False)
    is_enabled = Column(Boolean, nullable=False, default=False)
    config = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, onupdate=datetime.utcnow)


class PlatformAuditLog(Base):
    __tablename__ = "platform_audit_logs"
    id = Column(Integer, primary_key=True)
    request_id = Column(String(50), index=True, nullable=False)
    app_id = Column(String(50), index=True, nullable=True)
    method = Column(String(10), nullable=False)
    path = Column(String(255), nullable=False)
    status_code = Column(Integer, nullable=False)
    event_type = Column(String(50), nullable=False)
    detail = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class PlatformUserMapping(Base):
    __tablename__ = "platform_user_mappings"
    __table_args__ = (UniqueConstraint("application_id", "user_id", name="uq_app_user_mapping"),)
    id = Column(Integer, primary_key=True)
    application_id = Column(Integer, ForeignKey("platform_applications.id"), index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    app_user_id = Column(String(100), nullable=False, index=True)
    status = Column(String(20), nullable=False, default="active")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, onupdate=datetime.utcnow)


class RefreshToken(Base):
    __tablename__ = "refresh_tokens"
    id = Column(Integer, primary_key=True)
    token_id = Column(String(64), nullable=False, unique=True, index=True)
    token_hash = Column(String(64), nullable=False, unique=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    application_id = Column(Integer, ForeignKey("platform_applications.id"), index=True, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    revoked_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class PlatformAgreementConfig(Base):
    __tablename__ = "platform_agreement_configs"
    __table_args__ = (UniqueConstraint("application_id", name="uq_agreement_config_app"),)
    id = Column(Integer, primary_key=True)
    application_id = Column(Integer, ForeignKey("platform_applications.id"), index=True, nullable=False)
    agreement_version = Column(String(50), nullable=False)
    is_enabled = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, onupdate=datetime.utcnow)


class UserAgreementConsent(Base):
    __tablename__ = "user_agreement_consents"
    __table_args__ = (
        UniqueConstraint(
            "application_id",
            "user_id",
            "agreement_type",
            "agreement_version",
            name="uq_user_agreement_consent",
        ),
    )
    id = Column(Integer, primary_key=True)
    application_id = Column(Integer, ForeignKey("platform_applications.id"), index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    agreement_type = Column(String(50), nullable=False, default="user_terms_privacy")
    agreement_version = Column(String(50), nullable=False)
    consented_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    client_ip = Column(String(64), nullable=True)
    user_agent = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
