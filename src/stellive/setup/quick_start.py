
# installation
def install_de441():
    from stellive.core.source.ephemerids.DE441 import (
        manager,
        parser
    )
    manager.DE441_Manager.fetch_files()
    parser.DE441Parser.parse()

def install_vsop87():
    from stellive.core.source.ephemerids.VSOP87 import (
        manager,
        parser
    )
    manager.VSOP87_Manager.fetch_files()
    parser.VSOP87DataParser.parse()

def install_elp82b():
    from stellive.core.source.ephemerids.ELP82B import manager
    manager.ELP82B_Manager.fetch_files()

def install_iers():
    from stellive.core.source.times.iers import (
        bulletinA_manager,
        bulletinC_manager
    )
    bulletinA_manager.IERS_IAU1980_Manager.fetch_files()
    bulletinA_manager.IERS_IAU2000_Manager.fetch_files()
    bulletinC_manager.IERS_BulletinC_Manager.fetch_files()
    
def install_de440t():
    from stellive.core.source.times.de440t import (
        manager,
        parser
    )
    manager.__name__
    parser.__name__