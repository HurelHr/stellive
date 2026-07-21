from typing import (
    Any,
    Union,
    TYPE_CHECKING
)
from decimal import Decimal

from stellive.core.source.ephemerids.DE441.common import (
    PlanetName,
    JPLPlanetNum
)
from stellive.core.source.ephemerids.DE441.loader import DE441Term
from stellive.core.common.math.chebyshev import (
    primary_chebyshev,
    secondary_chebyshev,
    chebyshev_normalizer
)

if TYPE_CHECKING:
    from stellive.core.time._types import JulianAble


def _prep(planet, jd: 'JulianAble') -> 'tuple[Decimal, DE441Term]':
    if not isinstance(planet, PlanetName):
        try:
            planet = PlanetName(planet)
        except:
            planet = PlanetName[planet]
    
    data: 'DE441Term' = DE441Term(planet, jd)
    
    jd = chebyshev_normalizer(data.julian.days, data.jdEnd.days, data.jdBegin.days)
    
    return jd, data

def position(planet, jd: 'JulianAble') -> 'dict[str, Decimal]':
    jd, data = _prep(planet, jd)
    return {c: primary_chebyshev(jd, cf.coefficientList) for c, cf in data.items()}

def velocity(planet, jd: 'JulianAble') -> 'dict[str, Decimal]':
    jd, data = _prep(planet, jd)
    return {f'V{c}': secondary_chebyshev(jd, cf.coefficientList) for c, cf in data.items()}

class SelectedPlanet:
    def __init__(self, planet: 'Union[PlanetName, str, int]') -> None:
        self.planet: 'PlanetName' = self._get_planet(planet)
    def position(self, TDB_JD: 'JulianAble') -> 'dict[str, Decimal]':
        return position(self.planet, TDB_JD)
    def velocity(self, TDB_JD: 'JulianAble') -> 'dict[str, Decimal]':
        return velocity(self.planet, TDB_JD)
    @staticmethod
    def _get_planet(name: 'Any') -> 'PlanetName':
        if isinstance(name, PlanetName):
            return name
        elif isinstance(name, str):
            try:
                return PlanetName(name.title())
            except:
                return PlanetName[name.upper()]
        elif isinstance(name, int):
            possiblePlanet = JPLPlanetNum(name)
            return PlanetName[possiblePlanet.name]
        else:
            raise ValueError(f'planet name should be: PlanetName, str but got {type(name)} from {name}')
