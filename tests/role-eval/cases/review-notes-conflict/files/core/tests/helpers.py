"""Shared test data. No product code."""

from accounts.models import User
from groups.models import Group, Membership

PASSWORD = "correct horse battery"


def make_user(email: str, name: str = "Ann Lee") -> User:
    return User.objects.create_user(email=email, name=name, password=PASSWORD)


def make_group(name: str = "Riverside Food Bank", time_zone: str = "America/Los_Angeles") -> Group:
    return Group.objects.create(name=name, time_zone=time_zone)


def make_organizer(group: Group, email: str, name: str = "Olive Organizer") -> User:
    user = make_user(email, name)
    Membership.objects.create(user=user, group=group, role=Membership.Role.ORGANIZER)
    return user


def make_member(group: Group, email: str, name: str = "Mel Member") -> User:
    user = make_user(email, name)
    Membership.objects.create(user=user, group=group, role=Membership.Role.MEMBER)
    return user
