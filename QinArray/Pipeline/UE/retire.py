"""Retire only the local test import after replacing it with SM_Bearer."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from common import *
tmp='/Game/Qin/Geometry/SM_Vanguard'
if els.does_asset_exist(tmp):
    assert els.does_asset_exist('/Game/Qin/Geometry/SM_Bearer')
    assert not list(els.find_package_referencers_for_asset(tmp,True))
    assert 'SM_Vanguard' not in ''.join(p.read_text(encoding='utf-8-sig')for p in (project/'Source').rglob('*.cpp'))
    # Keep the earlier import in the workspace outside the always-cooked directory.
    assert els.rename_asset(tmp,'/Game/Archive/SM_Vanguard')
    print('QIN_BACKUP',tmp)

