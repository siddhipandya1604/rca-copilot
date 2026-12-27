# email_parser.py
"""RFC 822 (.eml) parser — keeps key headers plus the readable body."""

import re
from email import message_from_bytes, policy
from email.message import EmailMessage

from app.exceptions import DocumentParseError
from app.ingestion.base import DocumentParser

_HEADERS = ("From", "To", "Date", "Subject")
_TAG_RE = re.compile(r"<[^>]+>")


class EmailParser(DocumentParser):
    """Extracts From/To/Date/Subject and the plain (or de-tagged HTML) body."""

    mime_type = "message/rfc822"

    def parse(self, data: bytes) -> str:
        message = message_from_bytes(data, policy=policy.default)
        if not isinstance(message, EmailMessage):
            raise DocumentParseError("The email could not be read.")
        body_part = message.get_body(preferencelist=("plain", "html"))
        body = body_part.get_content() if body_part is not None else ""
        if body_part is not None and body_part.get_content_subtype() == "html":
            body = _TAG_RE.sub(" ", body)
        header_lines = [f"{name}: {message[name]}" for name in _HEADERS if message[name]]
        text = "\n".join(header_lines + ["", body.strip()]).strip()
        if not body.strip():
            raise DocumentParseError("The email has no readable body.")
        return text
