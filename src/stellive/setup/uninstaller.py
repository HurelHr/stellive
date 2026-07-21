from shutil import rmtree
from stellive.utils.path import MODULE_DATA_PATH

def uninstall_all():
    uninstall_module_default()
    uninstall_user_create()

def uninstall_module_default():
    if MODULE_DATA_PATH.exists():
        rmtree(MODULE_DATA_PATH.absolute())

def uninstall_user_create():
    pass