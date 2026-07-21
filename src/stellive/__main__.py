__doc__ = """this module helps use stellive module in cli.

you can type following commands to your console to activate features.

> python -m stellive --help
\tyou can get help messege.
\tit shows usage of cli command.

> python -m stellive --clear-all
\tremove all file/directories that this module made.

> python -m stellive --clear [options]
\tremove specific file/directories that this module made.
\tuse option to select what file/directory to remove.

> python -m stellive --install [options]
\tdownload and parse data files.
\tuse option to select which data to download and parse.

> python -m stellive --parse [options]
\tparse data files.
\tuse option to select which data to parse.
"""

import sys

from stellive.setup.uninstaller import (
    uninstall_all,
    uninstall_module_default,
    uninstall_user_create
)

HELP: 'str' = """usage: python -m stellive [command]

[command]:
  ? | --? | --help | --h:
\tshow this messege.

  --clear-all:
\tclear all file/folder(s) that this module created.
\tit includes: ephemerids data, user-setting, parsed/chashed data

  --clear [option]:
\t[option]
\t  --b | --base | --m | --module | --d | --default
\t\tclear file/folder(s) that this module created.
\t\tremove only under user-home / stellive directory.(default directory this module use to store data.)

\t  --u | --user
\t\tclear file/folder(s) that this module created.
\t\tremove only the file/folder(s) outside of user-home / stellive directory.(default directory this module use to store data.)
\t\tremove file/folder(s) written in logfile that logging all file/folder(s) this module create.
\t\tthis work when user change the default path to other directory.

\t  "--a" | --all | --f | --factory
\t\tsame as --clear-all.

  --install [option]:
\t[option]
\t  de441
\t\tinstall DE441 ephemerids and parse it
\t  vsop87 | vsop
\t\tinstall VSOP87 ephemerids and parse it
\t  elp82b | elp82 | elp
\t\tinstall ELP82B ephemerids and parse it

  --parse [option]:
\t[option]
\t  de441
\t\tparse DE441 ephemerids
\t  vsop87 | vsop
\t\tparse VSOP87 ephemerids
"""

AVAILABLE_COMMANDS: 'list[str]' = [
    "--?", "?", "--help", "--h",
    "--clear-all",
    "--clear",
    "--install",
    "--parse"
]

if __name__ == "__main__":
    if any(arg in sys.argv for arg in ["--?", "?", "--help", "--h"]):
        print(HELP)
    elif "--clear-all" in sys.argv:
        uninstall_all()
    elif "--clear" in sys.argv:
        index: 'int' = sys.argv.index("--clear")
        try:
            match sys.argv[index + 1]:
                case "--b" | "--base" | "--m" | "--module" | "--d" | "--default":
                    uninstall_module_default()
                case "--u" | "--user":
                    uninstall_user_create()
                case "--a" | "--all" | "--f" | "--factory":
                    uninstall_all()
                case _:
                    if sys.argv[index + 1] in AVAILABLE_COMMANDS:
                        print(f'stellive: error: not enough option for --clear. use --help for available options')
                    else:
                        print(f"stellive: error: unknown argument option '{sys.argv[index + 1]}'. use --help for available command.")
        except IndexError as e:
            print(f'stellive: error: not enough option for --clear. use --help for available options.')
    elif "--install" in sys.argv:
        index = sys.argv.index("--install")
        try:
            match sys.argv[index + 1].lower():
                case "de441":
                    from stellive.setup.quick_start import install_de441
                    print('start download and parse DE441 ephemerids. this takes a lot of time.')
                    install_de441()
                    print('Done! DE441 ephemerids downloaded and parsed.')
                case "vsop87" | "vsop":
                    from stellive.setup.quick_start import install_vsop87
                    print('start download and parse VSOP87 ephemerids. this takes a lot of time.')
                    install_vsop87()
                    print('Done! VSOP87 ephemerids downloaded and parsed.')
                case "elp82b" | "elp82" | "elp":
                    from stellive.setup.quick_start import install_elp82b
                    print('start download and parse ELP82B ephemerids. this takes a lot of time.')
                    install_elp82b()
                    print('Done! ELP82B ephemerids downloaded and parsed.')
                case _:
                    if sys.argv[index + 1] in AVAILABLE_COMMANDS:
                        print(f'stellive: error: not enough option for --install. use --help for available options')
                    else:
                        print(f"stellive: error: unknown argument option '{sys.argv[index + 1]}'. use --help for available command.")
        except IndexError as e:
            print(f'stellive: error: not enough option for --clear. use --help for available options.')
    elif "--parse" in sys.argv:
        index = sys.argv.index("--parse")
        try:
            match sys.argv[index + 1].lower():
                case "de441":
                    from stellive.core.source.ephemerids.DE441.parser import DE441Parser
                    print('start parse DE441 ephemerids. this may takes a time.')
                    DE441Parser.parse()
                    print('Done! DE441 ephemerid parsed.')
                case "vsop87" | "vsop":
                    from stellive.core.source.ephemerids.VSOP87.parser import VSOP87DataParser
                    print('start parse VSOP87 ephemerids. this may takes a time.')
                    VSOP87DataParser.parse()
                    print('Done! VSOP87 ephemerid parsed.')
                case _:
                    if sys.argv[index + 1] in AVAILABLE_COMMANDS:
                        print(f'stellive: error: not enough option for --install. use --help for available options')
                    else:
                        print(f"stellive: error: unknown argument option '{sys.argv[index + 1]}'. use --help for available command.")
        except IndexError as e:
            print(f'stellive: error: not enough option for --clear. use --help for available options.')
    elif len(sys.argv) == 1:
        pass
    else:
        print(f"stellive: error: unknown argument command '{sys.argv[1]}': use --help for available command.")