from typing import TYPE_CHECKING
from decimal import Decimal

from stellive.core.time.format.formats import FormatConversion
from stellive.core.source.times.nasa.loader import (
    NASA_Delta_T_Model,
    NASA_Polynomial_Model
)

if TYPE_CHECKING:
    from stellive.core.time.format.formats import Gregorian

TT_TAI_OFFSET: 'Decimal' = Decimal('32.184')

def nasa_delta_t(UT1time: 'Gregorian', usePolynomial: 'bool') -> 'Decimal':
    dT: 'Decimal' =  NASA_Polynomial_Model.get_delta_t(UT1time.year, UT1time.month) if usePolynomial else NASA_Delta_T_Model.get_delta_t(UT1time.year)
    return dT / FormatConversion.DAY_IN_SECONDS

class NASA_DELTA_T_OPTION:
    USE_NASA_POLYNOMIAL_DELTA_T: 'bool' = True