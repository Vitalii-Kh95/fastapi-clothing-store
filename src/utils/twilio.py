# from twilio.rest import Client
# from twilio.base.exceptions import TwilioRestException

# client = Client("AC_account_sid", "auth_token")
# VERIFY_SID = "VA1a2b3c4d..."  # created once in Twilio console

import logging
import random

logger = logging.getLogger(__name__)

_codes: dict[str, str] = {}


class VerificationError(Exception):
    """Raised when sending or checking a verification code fails."""

    def __init__(self, message: str, code: str):
        super().__init__(message)
        self.code = code


def send_verification_code_to_client(phone_number: str) -> None:
    # try:
    #     client.verify.v2 \
    #         .services(VERIFY_SID) \
    #         .verifications \
    #         .create(to=phone_number, channel="sms")
    # except TwilioRestException as e:
    #     if e.code == 60200:
    #         raise VerificationError("Invalid phone number", "invalid_number") from e
    #     if e.code == 60203:
    #         raise VerificationError("Too many attempts, try again later", "rate_limited") from e
    #     if e.code == 60205:
    #         raise VerificationError("Cannot send SMS to this number", "undeliverable") from e
    #     raise VerificationError("SMS service error", "service_error") from e
    code = str(random.randint(100000, 999999))
    _codes[phone_number] = code
    logger.info("Phone %s — verification code: %s", phone_number, code)


def check_verification_code(phone_number: str, code: str) -> bool:
    # try:
    #     check = client.verify.v2 \
    #         .services(VERIFY_SID) \
    #         .verification_checks \
    #         .create(to=phone_number, code=code)
    #     return check.valid
    # except TwilioRestException as e:
    #     if e.code == 60202:
    #         raise VerificationError("Too many wrong attempts, request a new code", "max_check_attempts") from e
    #     if e.code == 20404:
    #         raise VerificationError("Code expired, request a new one", "code_expired") from e
    #     raise VerificationError("SMS service error", "service_error") from e
    expected = _codes.pop(phone_number, None)
    return expected is not None and expected == code


# Here's what I added. The Twilio SDK throws TwilioRestException with numeric error codes. The most plausible ones:

# For send:

# Twilio code	Meaning	Your error code
# 60200	Invalid phone number format	invalid_number
# 60203	Too many codes sent to this number	rate_limited
# 60205	SMS can't reach this number/region	undeliverable
# For check:

# Twilio code	Meaning	Your error code
# 60202	Too many wrong code attempts (5)	max_check_attempts
# 20404	Verification expired or not found	code_expired
# I also added a VerificationError exception with a code field — so your router can catch it and return appropriate HTTP responses (400, 429, etc.) without leaking Twilio internals. Dropped the unused enum import too.
