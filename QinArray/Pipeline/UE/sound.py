"""Import the composed and interactive stereo mixes as resident audio assets."""
import unreal as u,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from common import *
import os
for key in ['Alert','Cloth','Stone','Tap','Seal','Order','Wind','Court','Tianshu','Epoch','River']:
    if os.environ.get('QIN_SOUND_ONLY',key)!=key:continue
    filename=work/'Art/Sound'/f'SW_{key}.wav'
    assert filename.exists()
    wave=task(filename,'Audio',factory=u.SoundFactory())
    assert isinstance(wave,u.SoundWave)
    wave.set_sound_asset_compression_type(u.SoundAssetCompressionType.PCM)
    prop(wave,looping=key=='Court',loading_behavior=u.SoundWaveLoadingBehavior.FORCE_INLINE)
    save(wave)
    print('QIN_SOUND',wave.get_path_name(),wave.get_editor_property('looping'),wave.get_editor_property('loading_behavior'),wave.get_editor_property('sound_asset_compression_type'))

