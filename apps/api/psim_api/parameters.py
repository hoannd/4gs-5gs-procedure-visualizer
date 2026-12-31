"""Values that several endpoints take."""

from typing import Annotated

from pydantic import Field

# It becomes a part of a path, so no other character is possible.
ContentRev = Annotated[str, Field(pattern=r"^[A-Za-z0-9_-]{1,64}$")]
