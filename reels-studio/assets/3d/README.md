# 3D Assets (Blender Lightweight Pipeline)

Do **not** commit large `.glb` or rendered `.png` frames into Git.  
Generate lightweight chemistry props on demand using:

```bash
blender --background --python reels-studio/templates/blender/generate_chemistry_assets.py -- \
  --asset h2o --output reels-studio/build/3d/h2o.png --glb reels-studio/build/3d/h2o.glb
```

Supported assets: `h2o`, `beaker`, `atom`.
