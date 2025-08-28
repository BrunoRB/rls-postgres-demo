from .base import CRUDBase
from ..models.guest import Guest
from ..schemas.base import GuestCreate, GuestBase


class CRUDGuest(CRUDBase[Guest, GuestCreate, GuestBase]):
    pass


guest = CRUDGuest(Guest)
