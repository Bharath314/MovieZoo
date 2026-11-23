from sqlmodel import Field, SQLModel


class VenueBase(SQLModel):
    name: str = Field(min_length=1, max_length=255)
    capacity: int = Field(gt=1)
    city: str = Field(min_length=1, max_length=255)


class VenuePublic(VenueBase):
    id: int


class VenuesPublic(SQLModel):
    data: list[VenuePublic]
    count: int


class VenueCreate(VenueBase):
    pass


class VenueUpdate(SQLModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    capacity: int | None = Field(default=None, gt=1)
    city: str | None = Field(default=None, min_length=1, max_length=255)
