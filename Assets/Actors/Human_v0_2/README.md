# Human v0.2: original beta character assets

Original, stylized, clothed male/female development models for Appeal/Bananas. They improve on the v0.1 block fixtures but are still beta mannequins for engine and customization work. They are not finished anatomical characters. No downloaded geometry or textures were used. The original geometry, rig, clips, morphs and generator are dedicated under CC0 1.0; see LICENSE.txt.

## Files

- Exports/Male_v0_2.glb and Exports/Female_v0_2.glb: editable through Blender's glTF importer, each with the complete rig, materials, morphs and clips embedded.
- Generate_Humans.py: reproducible original geometry/rig/clip authoring source; Python standard library only.
- manifest.json: joint names, exact parents/rest positions, material slots, morphs, clip durations, measured bounds/counts and limits.
- Validate_Humans.py and validation.json: structural checks, finite values, normalized weights/normals, index and morph consistency, hashes and byte-reproducible rebuilding.
- Validate_And_Preview.cpp and Preview_In_Appeal.py: asset-only validator and actual runtime preview runner. These read existing engine code; they do not change it.
- Previews/: front, side, three-quarter, wave and walk-deformation images captured from Appeal, plus a two-second 24-FPS lossless wave preview. Images are actual engine renders, not concept illustrations.

## Contract

Meters; +Y up, facing +Z; ground-centered origin. Both variants are 1.859 meters tall including hair and use the identical 19-joint rest skeleton. Male: 2,845 exported vertices / 5,452 triangles. Female: 2,987 exported vertices / 5,732 triangles. Each has 314 vertices with multiple active bone influences. The exported 4-weight format is normalized; these assets use no more than three nonzero influences.

Material slots: 0 Skin, 1 Tunic, 2 Trousers, 3 Boots, 4 Hair, 5 Eye_White, 6 Iris, 7 Belt. UVs are per-surface, with overlapping ranges and a wrap seam, appropriate to simple materials and future development. This is not a unified human-skin or wardrobe atlas. No raster textures are included or claimed UV-matched. The current renderer can recolor slots independently.

Morphs: Body_Build, Shoulder_Width, Head_Width. Position and normal deltas exist on all material primitives. They are bounded development controls, not a facial creation system or a clothing fit solution. Use weights 0..1.

Clips: Idle (2 seconds), Wave (2 seconds), Walk_InPlace (1 second). Clips use identical channels and key values across variants. Walk_InPlace is a deformation demonstration: foot contacts, floor penetration, gait, arm clearance and locomotion timing are not approved for finished gameplay. No root translation for world movement is provided.

The rig retains earlier attachment names (including Right_Hand) and adds explicit spine, neck, shoulder, forearm and lower-leg nodes. Read exact parentage from manifest.json. Do not substitute these GLBs for v0.1 fixtures without a versioned integration step.

## Validation performed on 2026-12-05

Both final GLBs were loaded by the current Appeal actor importer. Every skin palette was identity at bind pose within tolerance; rig names/parents/rest translations matched across variants. Weight and normal normalization, finite transforms, deformation bounds, all three clips at multiple times, and all three morphs were checked. Both variants rendered in the actual modern OpenGL plugin, and all five preview views were inspected. Deterministic regeneration matched the exported GLB bytes. The current FFmpeg plugin recorded the wave preview from rendered frames.

The preview scene rotates each actor 180 degrees for the front view because Appeal's current camera convention looks along world +Z; the asset itself retains the documented glTF +Z-facing orientation. Do not “fix” that by reversing the asset coordinate contract. This observation is also recorded in the shared handoff document.

Microsoft Store Blender 5.3 was located after Billy clarified the installation source. Native/Male_v0_2.blend and Native/Female_v0_2.blend were imported from the delivered GLBs, saved and reopened successfully. Each retains 19 bones, eight materials, Idle/Wave/Walk_InPlace actions and Body_Build/Shoulder_Width/Head_Width shape keys. See Native/Blender_Validation.json. This verifies native saving and reopening, not visual approval or a GLB re-export round trip. No model change is needed. Import_To_Blender.py reproduces the conversion.

## Regenerate and inspect

```text
python Assets/Actors/Human_v0_2/Generate_Humans.py
python Assets/Actors/Human_v0_2/Validate_Humans.py
python Assets/Actors/Human_v0_2/Preview_In_Appeal.py
```

The preview command requires g++, current built runtime DLLs and their dependencies on Windows. It builds only the asset validator in a temporary folder. Non-Windows operation currently runs CPU checks only and has not been exercised here. Structural validation does not itself re-run native/runtime checks; validation.json describes the separately recorded session result.

For runtime loading, Codex should copy/version the desired GLBs into the owning app's Graphics/Meshes/Actors folder, then use Graphics Load_Actor with the corresponding relative filename. Keep this authoring directory and the v0.1 regression fixtures intact.

## Known visual/deformation limits

Separate surfaces overlap at the torso/shoulders, hips and cuffs. Shoulder caps improve coverage but do not make unified anatomical topology; seams and intersections remain visible in some poses. Hands have no fingers, the face has no expression morphs, hair is simple cap/bun geometry, and feet are basic forms. Body morphs need review with future clothing. The models need Blender refinement before promotion to finished Kingdoms Unknown characters. Runtime screenshots verify rendering, not artistic acceptance, perfect deformations or a clean installation.

## Microsoft Store Blender

The supported app alias is `%LOCALAPPDATA%\Microsoft\WindowsApps\blender-launcher.exe`.
This installation's protected executable is at
`C:\Program Files\WindowsApps\BlenderFoundation.Blender_5.3.0.0_x64__ppwjx1n5r4v9t\Blender\blender.exe`.
Direct execution from the protected directory was denied; the Store launcher works.
Prefer the alias/package discovery because package version paths change on update.

To regenerate native files, run the launcher with `--background --python` pointing
to Import_To_Blender.py, followed by `--`, the absolute Human_v0_2 folder path,
and its Native output folder path. Existing native files at those target names
will be replaced; preserve manual Blender edits before regenerating.

## Updated importer and Blender round-trip verification

The delivered source GLBs and Blender re-exports both passed the hardened
2026-12-05 actor importer and real OpenGL checks. The asset-only preview helper
now binds a retained color/depth framebuffer, rejects blank captures, and reads
that color attachment. It no longer relies on GL_FRONT after a window swap.
The 48-frame, 24-FPS wave preview is decoded again: frames at 0 and 1 second
match the submitted RGBA bytes exactly, and those frames differ from one another.
This validates asset rendering and native frame submission/encoding/decoding.
It does not validate the engine's default-window Video Record_Frame capture hook,
which remains an engineering follow-up.

Previews/Runtime_Validation.json records the current runtime DLL hash and source
asset hashes. Validate_Humans.py remains structural-only. To repeat the complete
Blender export check, run:

```text
python Assets/Actors/Human_v0_2/Preview_In_Appeal.py
python Assets/Actors/Human_v0_2/Validate_Blender_RoundTrip.py
```

The second command uses the Store Blender launcher (or --blender PATH), opens
copies of the existing native files, exports GLBs into a temporary directory,
checks bone name/parent and material-slot/clip/morph contracts, runs the hardened
importer and retained-framebuffer render/record checks, and compares five views
against the source-GLB previews. Existing native files and Exports/ are not changed.
Its result copies are kept under Validation/Blender_RoundTrip/. These are verification
fixtures, not replacements for the source exports. Export_From_Blender.py is the
Blender-side script. The observed mean RGB-byte differences in the five sampled
views were below 0.001 on a 0..255 scale. Bone hierarchy, material slot names and
all three clip/morph names were preserved. This is sampled compatibility evidence,
not a guarantee for future manual topology or rig edits.

The runtime previews have been regenerated using the retained framebuffer and
visually checked. Character art limitations and the unapproved walk gait remain.
