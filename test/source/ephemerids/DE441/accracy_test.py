"""
*******************************************************************************
Ephemeris / WWW_USER Mon Jun 15 20:17:25 2026 Pasadena, USA      / Horizons
*******************************************************************************
Target body name: Sun (10)                        {source: DE441}
Center body name: Solar System Barycenter (0)     {source: DE441}
Center-site name: BODY CENTER
*******************************************************************************
Start time      : A.D. 2000-Jan-01 12:00:00.0000 TDB
Stop  time      : A.D. 2100-Oct-13 18:00:00.0000 TDB
Step-size       : DISCRETE TIME-LIST
*******************************************************************************
Center geodetic : 0.0, 0.0, 0.0                   {E-lon(deg),Lat(deg),Alt(km)}
Center cylindric: 0.0, 0.0, 0.0                   {E-lon(deg),Dxy(km),Dz(km)}
Center radii    : (undefined)
Output units    : KM-D
Calendar mode   : Mixed Julian/Gregorian
Output type     : GEOMETRIC cartesian states
Output format   : 2 (position and velocity)
Reference frame : ICRF
*******************************************************************************
            JDTDB,            Calendar Date (TDB),                      X,                      Y,                      Z,                     VX,                     VY,                     VZ,
**************************************************************************************************************************************************************************************************
  Symbol meaning [1 day=86400.0 s]:

    JDTDB    Julian Day Number, Barycentric Dynamical Time
      X      X-component of position vector (km)
      Y      Y-component of position vector (km)
      Z      Z-component of position vector (km)
      VX     X-component of velocity vector (km/day)                           
      VY     Y-component of velocity vector (km/day)                           
      VZ     Z-component of velocity vector (km/day)     
"""

JPL_HORIZONS_RESULT = """
2451545.000000000, A.D. 2000-Jan-01 12:00:00.0000, -1.067706805380953E+06, -3.960361847959462E+05, -1.380651842868809E+05,  8.046062144513687E+02, -1.011010129474554E+03, -4.537094001293108E+02,
2459061.500000000, A.D. 2020-Jul-31 00:00:00.0000, -8.269364100396611E+05,  9.269751978355519E+05,  4.136210241664048E+05, -1.168194585614994E+03, -6.097434997997443E+02, -2.274781387540410E+02,
2466303.705178359, A.D. 2040-May-29 04:55:27.4102,  1.051520873380285E+06, -1.064739343459571E+05, -7.773729247869991E+04, -1.723707946383833E+01,  1.157353069070046E+03,  4.939591791132252E+02,
2488355.250000000, A.D. 2100-Oct-13 18:00:00.0000,  1.136093401241766E+06,  4.644190223441289E+05,  1.607970122338855E+05, -6.178945586166114E+02,  9.879228329236405E+02,  4.365319276165252E+02,
"""

dates = [
'2451545.000000000',
'2459061.500000000',
'2466303.705178359',
'2488355.250000000'
]

from decimal import Decimal

JPL_RESULTS = []
for line in [li for li in JPL_HORIZONS_RESULT.split('\n') if li]:
    JPL_RESULTS.append([Decimal(d) for d in [c for c in line.split(",") if c][2:]])

from stellive.core.source.ephemerids.DE441.loader import DE441Term, PlanetName
from stellive.core.common.math.chebyshev import primary_chebyshev, secondary_chebyshev, chebyshev_normalizer

from test.reporter import Reporter

local_result: 'list[list[Decimal]]' = []

for date in dates:
    tm = DE441Term(PlanetName.SUN, date)
    nt = chebyshev_normalizer(tm.julian.days, tm.jdEnd.days, tm.jdBegin.days)
    pos = [primary_chebyshev(nt, c.coefficientList) for c in tm.coefficients]
    vel = [secondary_chebyshev(nt, c.coefficientList) for c in tm.coefficients]
    vel = [v * 2/(tm.jdEnd.days-tm.jdBegin.days) for v in vel]
    print(f'{date}, {",".join(str(p) for p in pos)}, {",".join(str(v) for v in vel)}')
    
    local_result.append(pos+vel)

for dt, jpl, loc in zip(dates, JPL_RESULTS, local_result):
    cmp = [abs(j-l) <= 1e-4 for j, l in zip(jpl, loc)]
    diffs = [(j-l) for j, l in zip(jpl, loc)]
    print(f'{dt}: {cmp}\n\t- {diffs}')