from datetime import datetime
from typing import Self

from django.conf import settings
from django.db import models, transaction
from django.db.models import Count, Q
from django.utils import timezone

from core.errors import Refused
from groups.models import Group


class ShiftQuerySet(models.QuerySet["Shift"]):
    def upcoming(self) -> Self:
        """Shifts that have not ended, earliest start first, each with its count of claims (R-15)."""
        return (
            self.filter(ends_at__gt=timezone.now())
            .annotate(filled=Count("claims"))
            .order_by("starts_at", "pk")
        )

    def with_names(self) -> list["Shift"]:
        """The shifts, each with `names`: the names of the people on it, in the order they
        claimed. Names only, never the people, so a member's card has no email to show (R-10)."""
        shifts: list[Shift] = list(self)
        names: dict[int, list[str]] = {shift.pk: [] for shift in shifts}
        claims = (
            Claim.objects.filter(shift__in=shifts)
            .order_by("created_at", "pk")
            .values_list("shift_id", "user__name")
        )
        for shift_id, name in claims:
            names[shift_id].append(name)
        for shift in shifts:
            shift.names = names[shift.pk]
        return shifts


class Shift(models.Model):
    """One shift of a group. Its times are stored in UTC; the form reads them in the group's zone
    and core/formats.py shows them there (R-1, R-11)."""

    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name="shifts")
    title = models.CharField(max_length=80)
    location = models.CharField(max_length=120, blank=True)
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    slots = models.PositiveSmallIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    objects = ShiftQuerySet.as_manager()

    names: list[str]  # set by ShiftQuerySet.with_names()

    class Meta:
        indexes = [models.Index(fields=["group", "ends_at"])]
        constraints = [
            models.CheckConstraint(
                condition=Q(slots__gte=1) & Q(slots__lte=200), name="slots_from_1_to_200"
            ),
            models.CheckConstraint(
                condition=Q(ends_at__gt=models.F("starts_at")), name="ends_after_start"
            ),
        ]

    def __str__(self) -> str:
        return self.title

    @classmethod
    def create_in(
        cls,
        group: Group,
        *,
        title: str,
        location: str,
        starts_at: datetime,
        ends_at: datetime,
        slots: int,
    ) -> "Shift":
        """New shift (R-11). A start that has already passed is refused."""
        if starts_at <= timezone.now():
            raise Refused("Start time has already passed.")
        with transaction.atomic():
            return cls.objects.create(
                group=group,
                title=title,
                location=location,
                starts_at=starts_at,
                ends_at=ends_at,
                slots=slots,
            )

    @property
    def has_started(self) -> bool:
        return self.starts_at <= timezone.now()


class Claim(models.Model):
    """One member's one slot on one shift (R-16). Claiming itself arrives in S-8."""

    shift = models.ForeignKey(Shift, on_delete=models.CASCADE, related_name="claims")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="claims"
    )
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["shift", "user"], name="one_claim_per_member"),
        ]

    def __str__(self) -> str:
        return f"{self.user_id} on {self.shift_id}"
