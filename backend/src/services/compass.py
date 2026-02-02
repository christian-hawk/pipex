"""Compass business logic for creating and managing compass reports."""

from uuid import UUID


class ActivityNotFoundError(Exception):

    def __init__(self, activity_id: UUID) -> None:
        self.activity_id = activity_id
        super().__init__(f"Activity not found: {activity_id}")


class CompassAlreadyExistsError(Exception):

    def __init__(self, meeting_id: UUID) -> None:
        self.meeting_id = meeting_id
        super().__init__(f"Compass already exists for meeting: {meeting_id}")


class ActivityHasNoHouseholdError(Exception):

    def __init__(self, activity_id: UUID) -> None:
        self.activity_id = activity_id
        super().__init__(f"Activity has no household: {activity_id}")
