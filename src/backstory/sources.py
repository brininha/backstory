from pydantic import AwareDatetime, BaseModel


class Article(BaseModel):
    link: str
    source: str
    title: str
    summary: str | None = None
    publication_date: AwareDatetime
    author: str | None = None
