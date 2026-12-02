from datetime import datetime
from urllib.parse import urlparse

from pydantic import BaseModel, ConfigDict, Field, field_validator

from .extractor import parse_price


class Book(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1)
    product_url: str
    price_text: str = Field(min_length=1)
    price_gbp: float = Field(ge=0)
    availability_text: str = Field(min_length=1)
    rating_text: str = Field(pattern=r"^(One|Two|Three|Four|Five)$")
    description: str | None = None
    source_page: str
    fetched_at: str

    @field_validator("product_url")
    @classmethod
    def check_url(cls, value):
        parsed = urlparse(value)
        if parsed.scheme != "https" or parsed.netloc != "books.toscrape.com":
            raise ValueError("Invalid product URL host or scheme")
        if not parsed.path.startswith("/catalogue/") or not parsed.path.endswith("/index.html"):
            raise ValueError("Invalid product URL path")
        return value

    @field_validator("price_gbp")
    @classmethod
    def check_price(cls, value, info):
        text = info.data.get("price_text")
        if text and abs(value - parse_price(text)) > 0.001:
            raise ValueError("price_gbp does not match price_text")
        return value

    @field_validator("fetched_at")
    @classmethod
    def check_timestamp(cls, value):
        datetime.fromisoformat(value.replace("Z", "+00:00"))
        return value
