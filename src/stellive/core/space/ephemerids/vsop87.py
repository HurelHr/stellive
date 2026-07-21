
from stellive.core.source.ephemerids.VSOP87.loader import VSOP87DataLoader
from stellive.core.source.ephemerids.VSOP87.common import (
    VSOP87BodyName,
    VSOP87VariableName,
    VSOP87VersionName
)

def _version_selector(
    center,
    j2000,
    coordinateSystem
):
    match coordinateSystem:
        # elliptic
        case 'elliptic':
            return VSOP87VersionName.VSOP87
        # cartesian
        case 'cartesian'|'rectangular':
            if center == 'heliocentric':
                return VSOP87VersionName.VSOP87A if j2000 else VSOP87VersionName.VSOP87C
            else:
                return VSOP87VersionName.VSOP87E
        # spherical
        case 'spherical':
            return VSOP87VersionName.VSOP87B if j2000 else VSOP87VersionName.VSOP87D