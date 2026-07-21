from decimal import Decimal

from stellive.core.common.math.trigonal import (
    sin,
    cos,
    acos,
    atan2
)
from stellive.core.space.frame.geometry.cartesian import Cartesian
from stellive.core.space.frame.geometry.spherical import Spherical
from stellive.core.space.frame.geometry.elliptic import Elliptic
from stellive.core.space.frame.geometry.ellipsoid import Ellipsoid

def cartesian_to_spherical(frame: 'Cartesian') -> 'Spherical':
    if frame.dimension != 3:
        raise ValueError(f'given frame is not 3-dimension. got {frame.dimension}')
    r: 'Decimal' = frame.length
    phi: 'Decimal' = atan2(frame.y, frame.x)
    theta: 'Decimal' = acos(frame.z/r)
    return Spherical(radius=r, longitude=theta, latitude=phi)

def spherical_to_cartesian(frame: 'Spherical') -> 'Cartesian':
    xRatio: 'Decimal' = sin(frame.theta)
    x: 'Decimal' = frame.R * xRatio * cos(frame.phi)
    y: 'Decimal' = frame.R * xRatio * sin(frame.phi)
    z: 'Decimal' = frame.R * cos(frame.theta)

    return Cartesian(x = x, y = y, z = z)

def elliptic_to_cartesian(frame: 'Elliptic') -> 'Cartesian':
    return Cartesian(0,0,0)

def ellipsoid_to_cartesian(frame: 'Ellipsoid') -> 'Cartesian':
    return Cartesian(0,0,0)