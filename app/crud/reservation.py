from .base import CRUDBase
from ..models.reservation import Reservation
from ..schemas.base import ReservationCreate, ReservationBase


class CRUDReservation(CRUDBase[Reservation, ReservationCreate, ReservationBase]):
    pass


reservation = CRUDReservation(Reservation)
