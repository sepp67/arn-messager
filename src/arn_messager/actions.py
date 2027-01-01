"""Actions produced by the business decision engine (E10, L2-AM-022).

An action describes one operation to perform in the room of the event that
was decided upon; it performs nothing itself. The decision engine
(``decisions.py``) returns a static, ordered ``list`` of these immutable
values (E10-ARCH-01). Their execution, the retries and the handling of
execution failures belong to the Matrix gateway (E12, E10-ARCH-04); until
then, the historical script remains the executing component.

Every action applies to the room of the event being processed.
"""

from dataclasses import dataclass

__all__ = [
    "Action",
    "Forget",
    "Invite",
    "Join",
    "Leave",
    "SendBridgeCommand",
    "SendText",
    "Wait",
]


@dataclass(frozen=True)
class Join:
    """Join the room (historical ``client.join``)."""


@dataclass(frozen=True)
class Leave:
    """Leave the room (historical ``client.room_leave``)."""


@dataclass(frozen=True)
class Forget:
    """Forget the room (historical ``client.room_forget``)."""


@dataclass(frozen=True)
class SendText:
    """Send a message addressed to the room members."""

    body: str


@dataclass(frozen=True)
class SendBridgeCommand:
    """Send a command to the bridge of an enabled network.

    ``body`` is the complete message, prefix included, as built by
    ``mautrix.BridgeCommands`` or, for the relay of an administrator's
    command, as written by the administrator. ``network`` names the target
    network (``whatsapp`` or ``signal``); the engine never produces this
    action for a disabled network (ARB-E10-01).
    """

    network: str
    body: str


@dataclass(frozen=True)
class Wait:
    """Pause the sequence for ``seconds`` (historical ``sleep``)."""

    seconds: int


@dataclass(frozen=True)
class Invite:
    """Invite ``user_id`` into the room.

    ``error_prefix`` tells the executor how the historical behaviour reports
    an invitation failure in the room: the message of the failure prefixed
    with this bridge command prefix, so that it is not relayed by the
    bridge. ``None`` means that no message is sent in the room (ARB-E10-04,
    WhatsApp disabled).

    Constraints for the executor (E12, IC-3):

    - ``None`` suppresses the room error message only, never the technical
      logging of the failure;
    - neither the room message nor the log may disclose sensitive
      information;
    - ``error_prefix`` does not determine whether the sequence continues
      after a failure: the execution failure policy belongs exclusively to
      E12.
    """

    user_id: str
    error_prefix: str | None = None


# Any action produced by the decision engine (AUD-E10-TYPE): a plain union
# of the seven action types, without a common base class.
Action = Join | Leave | Forget | SendText | SendBridgeCommand | Wait | Invite
