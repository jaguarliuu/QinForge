import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from levels import *
from field import sky

sky()
prepare([])
labels={'TS | LAND / Horizon':'TSDome','TS | LOOK / Firmament':'TSSkylight'}
for a in actors.get_all_level_actors():
    if a.get_actor_label() in labels:
        name=u.Name(labels.pop(a.get_actor_label()))
        tags=list(a.get_editor_property("tags"))
        if name not in tags:prop(a,tags=tags+[name])
assert not labels
finish()
