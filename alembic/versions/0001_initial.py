from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    op.create_table(
        "travelers",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("phone", sa.String(40)),
        sa.Column("home_airport", sa.String(10), nullable=False),
        sa.Column("preferred_airlines", sa.JSON(), nullable=False),
        sa.Column("preferred_cabin", sa.String(30), nullable=False),
        sa.Column("seat_preference", sa.String(30)),
        sa.Column("max_layover_minutes", sa.Integer(), nullable=False),
        sa.Column("hotel_preference", sa.String(40)),
        sa.Column("max_hotel_price", sa.Float(), nullable=False),
        sa.Column("auto_rebook", sa.Boolean(), nullable=False),
        sa.Column("notification_preference", sa.String(30), nullable=False),
        sa.Column("accessibility_requirements", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_table(
        "flight_disruptions",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("event_id", sa.String(100), nullable=False, unique=True),
        sa.Column("traveler_id", sa.String(36), sa.ForeignKey("travelers.id"), nullable=False),
        sa.Column("flight_number", sa.String(30), nullable=False),
        sa.Column("origin", sa.String(10), nullable=False),
        sa.Column("destination", sa.String(10), nullable=False),
        sa.Column("disruption_type", sa.String(40), nullable=False),
        sa.Column("scheduled_departure", sa.DateTime(timezone=True), nullable=False),
        sa.Column("delay_minutes", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("details", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_table(
        "flight_inventory",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("flight_number", sa.String(30), nullable=False),
        sa.Column("airline", sa.String(10), nullable=False),
        sa.Column("origin", sa.String(10), nullable=False),
        sa.Column("destination", sa.String(10), nullable=False),
        sa.Column("departure", sa.DateTime(timezone=True), nullable=False),
        sa.Column("arrival", sa.DateTime(timezone=True), nullable=False),
        sa.Column("cabin", sa.String(30), nullable=False),
        sa.Column("layover_minutes", sa.Integer(), nullable=False),
        sa.Column("price", sa.Float(), nullable=False),
        sa.Column("available_seats", sa.Integer(), nullable=False),
    )
    op.create_table(
        "hotel_inventory",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("airport", sa.String(10), nullable=False),
        sa.Column("price_per_night", sa.Float(), nullable=False),
        sa.Column("rating", sa.Float(), nullable=False),
        sa.Column("distance_km", sa.Float(), nullable=False),
        sa.Column("available_rooms", sa.Integer(), nullable=False),
    )
    op.create_table(
        "recovery_cases",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("correlation_id", sa.String(100), nullable=False, unique=True),
        sa.Column("traveler_id", sa.String(36), sa.ForeignKey("travelers.id"), nullable=False),
        sa.Column("disruption_id", sa.String(36), sa.ForeignKey("flight_disruptions.id"), nullable=False),
        sa.Column("status", sa.String(40), nullable=False),
        sa.Column("selected_plan", sa.JSON()),
        sa.Column("validation_result", sa.JSON()),
        sa.Column("execution_result", sa.JSON()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_table(
        "recovery_actions",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("recovery_case_id", sa.String(36), sa.ForeignKey("recovery_cases.id"), nullable=False),
        sa.Column("action_type", sa.String(50), nullable=False),
        sa.Column("status", sa.String(40), nullable=False),
        sa.Column("provider_reference", sa.String(100)),
        sa.Column("details", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_table(
        "audit_logs",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("recovery_case_id", sa.String(36), sa.ForeignKey("recovery_cases.id")),
        sa.Column("event_type", sa.String(100), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("metadata", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

def downgrade():
    for table in ["audit_logs", "recovery_actions", "recovery_cases", "hotel_inventory",
                  "flight_inventory", "flight_disruptions", "travelers"]:
        op.drop_table(table)
