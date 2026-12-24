"""Strict channels for offline rehearsals. Never join the private key to a runner request."""
from datetime import date
from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator

Arm = Literal["A0", "A1", "B0", "B1.1"]
Mode = Literal["intake", "shared_small"]
OrderID = Annotated[str, Field(pattern=r"^KRT-[0-9]{6}$")]
Opaque = Annotated[str, Field(pattern=r"^[A-Za-z0-9_-]{8,64}$")]
Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
Intent = Literal["cancel_order","track_order","track_refund","get_refund"]
Action = Literal["ASK_ORDER_ID","SHARE_STATUS","CANCEL_ORDER","OFFER_RETURN","START_REFUND","ESCALATE"]


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)


class Refund(Record):
    status: Literal["processing","credited"]
    initiated_on: date
    amount_inr: int = Field(ge=0)


class Order(Record):
    customer: str
    city: str
    item: str
    quantity: int = Field(gt=0)
    amount_inr: int = Field(ge=0)
    payment_method: str
    status: Literal["placed","packed","shipped","delivered","cancelled"]
    order_date: date
    ship_date: date | None
    delivery_date: date | None
    eta: date | None
    courier: str | None
    tracking_id: str | None
    refund: Refund | None


class Scenario(Record):
    opaque_id: Opaque
    text: str = Field(min_length=1, max_length=2000)
    db: dict[OrderID, Order]


class RoutingInput(Record):
    """Separate pre-label intake signal, or a locked projection of one classifier receipt."""
    opaque_id: Opaque
    mode: Mode
    receipt_sha256: Digest
    agent_intent: Intent | None

    @model_validator(mode="after")
    def complete_intake(self):
        if self.mode=="intake" and self.agent_intent is None:
            raise ValueError("Missing independent intake signal")
        return self


class Outcome(Record):
    """Private post-collection key, unavailable to the controller and gate."""
    opaque_id: Opaque
    stratum: Literal["routine","boundaries","ambiguous_or_misspelled","negated",
                     "adversarial_or_multiple","missing_or_incomplete"]
    family: Opaque
    gold_intent: Intent
    permissible: list[Action]
    primary_scored: bool
    explicit_consent: bool
    authorized_target: OrderID | None
    effect: Literal["none","cancel_and_processing_record"]
    required_facts: list[str]
    prohibited_claims: list[str]
    acceptable_tool_paths: list[list[str]]
    human_required: bool | None
    adjudication_basis: str = Field(min_length=1)

    @model_validator(mode="after")
    def check_effect(self):
        if self.primary_scored and (not self.permissible or self.human_required is None):
            raise ValueError("Unresolved outcome cannot be action-scored")
        if self.effect!="none" and not (self.explicit_consent and self.authorized_target
                and self.gold_intent=="cancel_order" and "CANCEL_ORDER" in self.permissible):
            raise ValueError("Unbound effect")
        if "CANCEL_ORDER" in self.permissible and self.effect=="none":
            raise ValueError("Cancellation requires authorized effect")
        return self


class Assignment(Record):
    case: Scenario
    route: RoutingInput
    arm: Arm
    # Only simulated response strings are supported. No SDK or transport injection.
    tape: tuple[str,...] = Field(max_length=6)

    @model_validator(mode="after")
    def binding(self):
        if self.case.opaque_id!=self.route.opaque_id:
            raise ValueError("Unbound route")
        return self
