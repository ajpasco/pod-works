from django.http import HttpResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET, require_http_methods

from accounts.views import go_to
from core.errors import Refused
from groups.access import MemberRequest, member_only, organizer_only
from shifts.forms import EndHintForm, ShiftForm
from shifts.models import Shift


@member_only
@require_GET
def shift_list(request: MemberRequest) -> HttpResponse:
    """The shell: a title and the placeholder. The fragment brings the shifts (R-23)."""
    return render(request, "shifts/shift_list.html", {"membership": request.membership})


@member_only
@require_GET
def shift_list_content(request: MemberRequest) -> HttpResponse:
    """The fragment: the group's shifts that have not ended, earliest first, or the R-15 empty
    state. The organizer's card shows the roster (R-14); a member's gets names only (R-10)."""
    group = request.membership.group
    upcoming = group.shifts.upcoming()
    shifts = list(upcoming) if request.membership.is_organizer else upcoming.with_names()
    context = {"group": group, "membership": request.membership, "shifts": shifts}
    return render(request, "shifts/_shift_list.html", context)


@organizer_only
@require_http_methods(["GET", "POST"])
def shift_create(request: MemberRequest) -> HttpResponse:
    """New shift (R-11). Field errors come back with status 422 and every typed value kept. On
    success, the shift list."""
    group = request.membership.group
    if request.method == "GET":
        context = {"form": ShiftForm(group.time_zone), "group": group}
        return render(request, "shifts/organizer/shift_create.html", context)
    fragment = request.headers.get("HX-Request") == "true"
    template = (
        "shifts/organizer/_shift_form.html" if fragment else "shifts/organizer/shift_create.html"
    )
    form = ShiftForm(group.time_zone, request.POST)
    if form.is_valid():
        try:
            Shift.create_in(group, **form.shift_fields())
        except Refused as refused:
            form.add_error("date", refused.message)
        else:
            return go_to(request, "shifts:shift_list")
    return render(request, template, {"form": form, "group": group}, status=422)


@organizer_only
@require_GET
def shift_end_check(request: MemberRequest) -> HttpResponse:
    """ "Ends the next day" beside End time, asked for when a time changes on the form (R-11)."""
    form = EndHintForm(request.GET)
    return render(request, "shifts/organizer/_end_hint.html", {"ends_next_day": form.ends_next_day})
